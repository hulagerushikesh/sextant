"""
Knowledge-base MCP server.

Exposes the ChromaDB store in `vector_search.py` as eight MCP tools over stdio:
`kb_search`, `kb_ingest`, `kb_stats`, `kb_list`, `kb_ann_benchmark`,
`kb_ann_compare`, and the self-test pair `kb_selftest_sample` and
`kb_selftest_grade` (`selftest.py`). This is a standalone server: it has no dependency on the
FastAPI app, and it is meant to be mounted by any MCP client -- Claude Desktop,
MCP Inspector, or the agent in `sextant/mcp_server/main.py`.

A ninth, `kb_forget`, is registered only when the launcher sets
`SEXTANT_REMOVAL_TOOL` -- see `_register_removal`. A mount that did not ask for
it cannot delete anything, which is the point: this server is published, and
deleting is the one tool whose availability has to be somebody's decision.

Its environment is whatever the client gave it and nothing else. Mounted by the
agent it arrives sealed (`mcp_host.kb_server`), so `sextant.settings` does not
read the repository's `.env` here: the host's allowlist is the whole of what
this process knows about the box.

Run it directly:

    python -m sextant.vector_db.server

Or drive it interactively:

    mcp dev sextant/vector_db/server.py

IMPORTANT: stdout is the JSON-RPC channel. Nothing in this process may print to
it. Logs go to stderr via the logging module; `print()` anywhere in this import
graph will corrupt the protocol stream.
"""

from __future__ import annotations

import asyncio
import functools
import inspect
import logging
import os
import sys
import threading
from collections.abc import AsyncIterator, Callable, Coroutine
from contextlib import asynccontextmanager
from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field

from sextant import __version__, settings
from sextant.vector_db import redact, selftest

# Preload FAISS before the embedder import below pulls in PyTorch. faiss-cpu and
# torch each bundle an OpenMP runtime, and on macOS whichever initialises *second*
# can segfault the process -- so the ANN benchmark's FAISS reference column would
# otherwise crash this subprocess the first time a sweep runs. Importing faiss
# first makes it the stable base (verified: faiss-then-torch coexists, the reverse
# does not). A no-op when faiss is not installed; faiss_ref guards its own import.
from sextant.vector_db.ann import faiss_ref as _faiss_preload  # noqa: F401
from sextant.vector_db.folder import FolderSync, configured
from sextant.vector_db.sharing import Library, LibraryBusy
from sextant.vector_db.vector_search import (
    DEFAULT_MIN_SCORE,
    DEFAULT_MODE,
    KnowledgeBase,
    KnowledgeBaseUnavailable,
    persist_dir,
)

logging.basicConfig(level=logging.INFO, stream=sys.stderr)
# One line per model-file request on a first start reads as a fault in a
# client's log; a failed download still raises and is reported.
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

# The folder a launcher chose (`SEXTANT_FOLDER`), indexed in the background
# once the server is up -- see `folder.py` for why this is not a tool. `None`
# for every mount that did not set it, which is every mount before 0.10.
_folder_root = configured()
_folder: FolderSync | None = (
    FolderSync(_folder_root, persist_dir()) if _folder_root is not None else None
)


# The tools by name, as defined below, for the process that has the store
# open. Every other process forwards to it (`sharing.py`).
_LOCAL: dict[str, Callable[..., Coroutine[Any, Any, dict[str, Any]]]] = {}
_library: Library | None = None
_folder_task: asyncio.Task[None] | None = None


async def _run_local(tool: str, args: dict[str, Any]) -> dict[str, Any]:
    return await _LOCAL[tool](**args)


def _start_folder() -> None:
    """Index the chosen folder, then keep it in step -- in the process that has
    the store open only.

    Two passes over one folder were how the owner's library broke: both
    processes stored all 141 files into one store at the same time.
    """
    global _folder_task
    if _folder is not None and _folder_task is None:
        _folder_task = asyncio.create_task(_folder.watch(_store))


def _routed(
    fn: Callable[..., Coroutine[Any, Any, dict[str, Any]]],
) -> Callable[..., Coroutine[Any, Any, dict[str, Any]]]:
    """Run a tool where the library is open: here, or in the process that has it."""
    _LOCAL[fn.__name__] = fn
    signature = inspect.signature(fn)

    @functools.wraps(fn)
    async def tool(*args: Any, **kwargs: Any) -> dict[str, Any]:
        # Every result leaves through `redact.result`, wherever it was
        # computed: the process that has the library sends its answer back
        # raw, and the one the assistant called hides the secrets in it.
        if _library is None:  # called directly, not served: nothing to share
            return redact.result(await fn(*args, **kwargs))
        bound = signature.bind(*args, **kwargs)
        bound.apply_defaults()
        try:
            return redact.result(await _library.call(fn.__name__, dict(bound.arguments)))
        except LibraryBusy as e:
            return {"success": False, "error": str(e)}

    return tool


@asynccontextmanager
async def _lifespan(_server: Any) -> AsyncIterator[dict[str, Any]]:
    """Take the library if no other process has it, then serve.

    The process that takes it indexes the chosen folder in the background,
    not before serving: a first run downloads the search models and embeds a
    whole folder, and a client that waits that long for `initialize` decides
    the server is broken. Tools answer meanwhile, and say the library is
    partial (`FolderSync.note`). A process that finds the library taken
    forwards every tool call to the one that has it.
    """
    global _library, _folder_task
    _library = Library(persist_dir(), _run_local, on_owner=_start_folder)
    await _library.try_own()
    try:
        yield {}
    finally:
        if _folder_task is not None:
            _folder_task.cancel()
            _folder_task = None
        await _library.close()
        _library = None


mcp = MCPServer(
    lifespan=_lifespan,
    name="knowledge-base",
    title="Knowledge Base",
    # Read, not written. This said 0.4.0 for five releases -- it is the
    # version an MCP client displays for this server, and nothing compared
    # it to the one in `pyproject.toml`. Found by launching a built wheel.
    version=__version__,
    instructions=(
        "Hybrid search over a private document collection. Use kb_search to "
        "answer questions about material the user has ingested; it will not "
        "find anything about current events or public web content. Documents "
        "are split into overlapping chunks, so results are passages rather than "
        "whole files, and each one names the page or section it came from. Call "
        "kb_stats first if you need to know whether the collection has any "
        "documents in it at all. If the user asks how well search works on their "
        "own documents, run the self-test: kb_selftest_sample, then "
        "kb_selftest_grade."
    ),
)

_kb: KnowledgeBase | None = None
_kb_lock = threading.Lock()


def _store() -> KnowledgeBase:
    """Open the collection on first use, then reuse it.

    Deferred rather than opened at import so that a broken embedding install
    surfaces as a tool error the client can read, not a crash during startup
    that leaves the client staring at a closed pipe.

    Locked because the folder pass opens it from a thread while a tool call
    may open it from the event loop: two `KnowledgeBase` objects over one
    directory would each keep their own lexical index, and one would never
    hear about the other's writes.
    """
    global _kb
    with _kb_lock:
        if _kb is None:
            _kb = KnowledgeBase()
        return _kb


def _with_folder(result: dict[str, Any]) -> dict[str, Any]:
    """Attach what the folder pass would want a reader of this result to know."""
    if _folder is not None and (note := _folder.note()):
        result["folder_note"] = note
    return result


# What each tool does to the user's library, said to the client: Claude
# Desktop and the MCP directories show a tool that only reads differently
# from one that writes, and can skip asking before a read. Nothing here
# reaches outside the machine, so no tool is "open world".
_READS = ToolAnnotations(read_only_hint=True, open_world_hint=False)
# Adding re-uses a document id to replace that document, and removing
# deletes one: both can overwrite, and doing either twice changes nothing more.
_WRITES = ToolAnnotations(
    read_only_hint=False, destructive_hint=True, idempotent_hint=True, open_world_hint=False
)


@mcp.tool(
    title="Search documents",
    annotations=_READS,
    description=(
        "Search the user's private document collection for passages relevant to "
        "a question. Runs meaning-based and keyword-based retrieval together, so "
        "it handles both paraphrase and exact terms -- an error code, a surname, "
        "a section number -- but a full question still ranks better than one or "
        "two bare keywords. Returns passages with the source and page or section "
        "they came from, suitable for citation. Each result reports how it was "
        "scored: 'cross-encoder' scores are relevance in 0-1, where anything "
        "above about 0.5 is a genuine match. Returns an empty list when the "
        "collection holds nothing relevant, which means the answer is not in the "
        "knowledge base -- say so rather than guessing. A result flagged "
        "below_floor is the same verdict with the nearest passages attached for "
        "reading: they are ordered by embedding similarity, not judged relevant. "
        "Each result also carries the newest date written in its document and "
        "the dates written in the passage (future dates such as due or expiry "
        "dates left out). When documents disagree -- an address on an identity "
        "card and another on a recent bill -- use these to say which is newer, "
        "show the options with their dates, and ask the user which is current "
        "rather than picking one silently. A user's word does not change what a "
        "document says: if the user gives a figure that a certificate or other "
        "official record contradicts (a mark, a date of birth), say what the "
        "document shows and where, and ask whether a newer document such as a "
        "revaluation result or a correction exists; do not repeat the user's "
        "figure as if a document supported it. Card numbers, CVVs, passwords, "
        "PINs, keys and tokens, and identity or bank account numbers arrive "
        "hidden, as [hidden: <what it was>]; no argument or request reveals "
        "them, so point the user to the file and page instead."
    )
)
@_routed
async def kb_search(
    query: Annotated[str, Field(description="The question or descriptive phrase to search for.")],
    limit: Annotated[int, Field(description="Maximum passages to return.", ge=1, le=25)] = 5,
    min_score: Annotated[
        float,
        Field(
            description=(
                "Drop passages the reranker scores below this, 0.0-1.0. Leave at "
                "the default unless you are getting obvious noise; it is applied "
                "only when results are cross-encoder scored."
            ),
            ge=0.0,
            le=1.0,
        ),
    ] = DEFAULT_MIN_SCORE,
    mode: Annotated[
        Literal["dense", "lexical", "rrf", "rerank"],
        Field(
            description=(
                "Retrieval pipeline to run. Leave at 'rerank', the full one. The "
                "others are ablations for benchmarking: 'dense' is vectors only, "
                "'lexical' is BM25 only, 'rrf' fuses both without reranking and "
                "returns fusion ranks, which order results but do not measure "
                "relevance."
            )
        ),
    ] = DEFAULT_MODE,
) -> dict[str, Any]:
    """Hybrid search over the ingested corpus."""
    try:
        found = await _store().search(query, limit=limit, min_score=min_score, mode=mode)
    except KnowledgeBaseUnavailable as e:
        found = {"success": False, "error": str(e), "results": [], "total_found": 0}
    return _with_folder(found)


@mcp.tool(
    title="Add documents",
    annotations=_WRITES,
    description=(
        "Add documents to the knowledge base so they become searchable. Each "
        "document needs 'content'; 'title', 'source', 'page' and 'category' are "
        "optional but 'source' and 'page' are what citations point at, so supply "
        "them when known. A caller that has already parsed a file may send a "
        "'locators' list instead of 'page' -- entries of {kind, label, start, "
        "end} where kind is 'page', 'section' or 'table' -- and each chunk is "
        "then attributed to the region it starts in; a 'table' region is "
        "chunked one row at a time with its label (the header) prepended. "
        "Re-using an existing 'id' "
        "replaces that document. Long documents are split into overlapping "
        "chunks automatically. To index a file from disk, use the "
        "sextant-ingest command instead."
    )
)
@_routed
async def kb_ingest(
    documents: Annotated[
        list[dict[str, Any]],
        Field(description="Documents to store. Each requires a 'content' field."),
    ],
) -> dict[str, Any]:
    """Embed and persist documents into the collection."""
    try:
        return await _store().add_documents(documents)
    except KnowledgeBaseUnavailable as e:
        return {"success": False, "error": str(e), "documents_added": 0, "chunks_added": 0}


@mcp.tool(
    title="Library status",
    annotations=_READS,
    description=(
        "Report the state of the knowledge base: how many documents and chunks "
        "it holds, which embedding and reranking models back it, and where it is "
        "stored. Use this to check whether the collection is empty before "
        "concluding that a search found nothing. When the user chose a folder "
        "at install, 'folder' says whether it is still being indexed and lists "
        "any files that could not be read, with the reason for each."
    )
)
@_routed
async def kb_stats() -> dict[str, Any]:
    """Health and size of the collection, and of the chosen folder if there is one."""
    try:
        stats = await _store().health_check()
    except KnowledgeBaseUnavailable as e:
        stats = {"status": "unavailable", "error": str(e)}
    if _folder is not None:
        stats["folder"] = _folder.status()
    # Which process answered. Every client of one library should see the same
    # one, whichever process it launched (`sharing.py`).
    stats["server_process"] = os.getpid()
    return _with_folder(stats)


@mcp.tool(
    title="List documents",
    annotations=_READS,
    description=(
        "List every document in the knowledge base with its title, category, "
        "size and what it is about: a model-written overview where one exists, "
        "and its opening lines either way. Use this for questions about the "
        "collection itself -- what the documents cover, which ones there are, "
        "which to read first -- rather than kb_search, which finds passages "
        "inside documents and has nothing to match a question about the whole."
    )
)
@_routed
async def kb_list() -> dict[str, Any]:
    """Every document and what it is about; a listing, not a search."""
    try:
        return await _store().list_documents()
    except KnowledgeBaseUnavailable as e:
        return {"status": "unavailable", "error": str(e), "documents": [], "count": 0}


@mcp.tool(
    title="Benchmark search indexes",
    annotations=_READS,
    description=(
        "Benchmark approximate-nearest-neighbour indexes over the current "
        "corpus. Builds hand-written HNSW and IVF-PQ indexes across a parameter "
        "sweep and measures each against exact search: recall@k, query-latency "
        "percentiles, build time and memory. This is an analysis tool for "
        "comparing index tradeoffs, not part of answering a question -- it does "
        "not retrieve anything for the user."
    )
)
@_routed
async def kb_ann_benchmark(
    k: Annotated[
        int, Field(description="Neighbours per query to score recall over.", ge=1, le=100)
    ] = 10,
    n_queries: Annotated[
        int, Field(description="How many corpus vectors to hold out as queries.", ge=1, le=1000)
    ] = 200,
    grid: Annotated[
        dict[str, Any] | None,
        Field(description="Optional sweep overrides: hnsw_ef_search, ivf_nprobe, ivf_m, etc."),
    ] = None,
) -> dict[str, Any]:
    """Sweep the ANN indexes against exact search over the live corpus."""
    try:
        return await _store().ann_benchmark(k=k, n_queries=n_queries, grid=grid)
    except KnowledgeBaseUnavailable as e:
        return {"error": str(e)}


@mcp.tool(
    title="Compare search indexes on one question",
    annotations=_READS,
    description=(
        "Run one query through exact, HNSW and IVF-PQ search side by side and "
        "return each index's hits with its latency and which exact neighbours it "
        "missed. For inspecting how the approximate indexes behave on a specific "
        "question, not for answering one."
    )
)
@_routed
async def kb_ann_compare(
    query: Annotated[str, Field(description="The question or phrase to search with.")],
    k: Annotated[
        int, Field(description="Neighbours to retrieve from each index.", ge=1, le=50)
    ] = 10,
    hnsw: Annotated[
        dict[str, Any] | None,
        Field(description="HNSW build/search params: m, ef_construction, ef_search."),
    ] = None,
    ivfpq: Annotated[
        dict[str, Any] | None,
        Field(description="IVF-PQ params: nlist, nprobe, m, nbits."),
    ] = None,
) -> dict[str, Any]:
    """Compare every index on one query against exact search."""
    try:
        return await _store().ann_compare(query, k=k, hnsw=hnsw, ivfpq=ivfpq)
    except KnowledgeBaseUnavailable as e:
        return {"error": str(e)}


@mcp.tool(
    title="Self-test, step 1: sample passages",
    annotations=_READS,
    description=(
        "Step 1 of the library self-test, for when the user asks how well search "
        "works on their own documents. Returns a sample of passages spread across "
        "the library, with instructions: write one question per passage in your "
        "own words, then pass them all to kb_selftest_grade. Nothing leaves the "
        "user's machine except to you, the assistant already reading search "
        "results."
    )
)
@_routed
async def kb_selftest_sample(
    size: Annotated[
        int,
        Field(description="How many passages to test.", ge=1, le=selftest.MAX_SIZE),
    ] = selftest.DEFAULT_SIZE,
    seed: Annotated[
        int | None,
        Field(description="Repeat an earlier sample by passing the seed it reported."),
    ] = None,
) -> dict[str, Any]:
    """Passages for the assistant to write test questions about."""
    try:
        return _with_folder(await _store().selftest_sample(size, seed))
    except KnowledgeBaseUnavailable as e:
        return {"error": str(e), "passages": []}


@mcp.tool(
    title="Self-test, step 2: grade the questions",
    annotations=_READS,
    description=(
        "Step 2 of the library self-test. Takes the questions written for "
        "kb_selftest_sample's passages, each with its passage_id, searches every "
        "question exactly as kb_search does, and returns a short report: one "
        "score with how far chance could move it, the questions it missed, and "
        "the documents search cannot use (scanned, empty, unreadable or copies). "
        "Show the user the 'report' field exactly as it is; it already says the "
        "score is a rough guide. Never use the score to choose between search "
        "settings: tested, it missed much better ones."
    )
)
@_routed
async def kb_selftest_grade(
    questions: Annotated[
        list[dict[str, Any]],
        Field(
            description=(
                "One entry per passage: {passage_id, question}, the passage_id "
                "exactly as kb_selftest_sample returned it."
            ),
            min_length=1,
            max_length=selftest.MAX_SIZE,
        ),
    ],
) -> dict[str, Any]:
    """Grade the questions against the passages they were written from."""
    try:
        not_indexed = _folder.not_indexed() if _folder is not None else None
        return _with_folder(await _store().selftest_grade(questions, not_indexed))
    except KnowledgeBaseUnavailable as e:
        return {"error": str(e), "questions": 0}


@_routed
async def kb_forget(
    document_id: Annotated[
        str, Field(description="Id of the document to remove, as kb_list reports it.")
    ],
) -> dict[str, Any]:
    """Remove a document from the collection.

    Defined unconditionally and *registered* conditionally -- see
    `_register_removal` for why, and `scope.WRITE_TOOLS` for what refuses a
    document that is not the caller's. Declaring it here rather than inside
    that function keeps it visible to
    `test_every_tool_the_server_exposes_is_classified`, which reads this
    module's names: a tool that only exists in one environment would otherwise
    be a tool the classification pin cannot see.
    """
    try:
        return await _store().remove_document(document_id)
    except KnowledgeBaseUnavailable as e:
        return {"success": False, "error": str(e), "chunks_removed": 0}


def _register_removal() -> None:
    """Offer `kb_forget` only when the launcher asked for it.

    `remove_document`'s docstring is the reason this is a branch and not a
    decorator: *"search my notes" must not carry "delete my notes" with it.*
    `sextant-kb` is published, so an unconditional tool here hands every client
    that mounts this server -- and the model behind it -- the ability to delete
    somebody's corpus. `READABLE_TOOLS` in `agent.py` withholds writes from
    *this* project's model and says nothing about anyone else's client.

    So the tool exists when `SEXTANT_REMOVAL_TOOL` is set, which
    `mcp_host.kb_server` sets for the child it launches and a Claude Desktop
    config does not. The parent knows who is asking and refuses a document that
    is not theirs (`ScopedHost._guard`); this process does the deleting and has
    no notion of an owner at all. Registration is at import, because a tool list
    that changes while a client is connected is a tool list nobody can trust.
    """
    if not os.environ.get(settings.REMOVAL_TOOL):
        return

    mcp.tool(
        title="Remove a document",
        annotations=_WRITES,
        description=(
            "Delete one document and every chunk of it, overview included. The "
            "caller states the document id; re-ingesting the same id replaces "
            "rather than appends, so this is for taking a document out, not for "
            "updating one. Reports how many chunks went and the collection size "
            "afterwards, and found=false when there is no such document rather "
            "than treating a no-op as a removal."
        )
    )(kb_forget)


_register_removal()


# A first step a person can see. A server has no window of its own, so after
# an install the only sign it is there is in the assistant: Claude Desktop
# lists a server's prompts in its "+" menu, and picking this one asks the
# assistant to check the library and say what it found.
CHECK_PROMPT = (
    "Is sextant working? Call kb_stats and tell me in plain words whether it is "
    "connected, which folder it searches, how many documents it holds, whether "
    "it is still indexing, and any files it could not read. Then call kb_list "
    "and suggest two questions I could ask about my documents."
)


@mcp.prompt(
    name="check-sextant",
    title="Check sextant is working",
    description=(
        "Confirm sextant is connected, which folder it searches and how far indexing has got."
    ),
)
def check_sextant() -> str:
    """The message the assistant receives when the prompt is picked."""
    return CHECK_PROMPT


def main() -> None:
    """Console-script entry point: `sextant-kb`.

    Installed by pyproject so MCP clients can name a single command with no
    flags -- some clients parse the argument list themselves and would eat a
    `-m`. Also what the Claude Desktop config points at.

    `--version` prints and exits instead of serving. The README's one-line
    setups run it first, so a first `uvx` install of several hundred MB
    happens in the terminal, not inside a client's start-up timeout.

    `--setup` goes further: it also downloads the search models and the
    text-recognition data, so the client's first start needs no network.
    `--doctor` checks the same things without downloading (`setup.py`).
    `--install` runs `--setup` and then adds sextant to every AI tool it
    finds on the computer; `--remove` takes it back out (`connect.py`).
    Anything else on the command line is ignored, as it always was, so a
    client config that passes extra arguments still starts the server.
    """
    args = sys.argv[1:]
    if args == ["--version"]:
        sys.stdout.write(f"sextant-kb {__version__}\n")
        return
    if args in (["--setup"], ["--doctor"]):
        from sextant.vector_db import setup

        raise SystemExit(setup.run(args[0]))
    if args[:1] == ["--install"]:
        from sextant.vector_db import connect

        raise SystemExit(connect.install(args[1:]))
    if args == ["--remove"]:
        from sextant.vector_db import connect

        raise SystemExit(connect.remove())
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
