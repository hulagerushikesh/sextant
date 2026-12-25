"""
Study 2's made-up questions: can the self-test pick the right settings?

The rule was written and pushed before this ran: `learning/selftest-settings.md`.
This module does its first half. It draws 200 passages from each of five public
sets with the product's own sampler, then has two Gemini models write two
questions about each: a **full** one, as the self-test tool asks today, and a
**short** one, the few words a person would type.

    python -m sextant.eval.selftest_settings draw     # free: passages to a file
    python -m sextant.eval.selftest_settings write    # paid: about ₹45, stops at ₹75
    python -m sextant.eval.selftest_settings check    # free: is every question there?
    python -m sextant.eval.selftest_settings sheet    # free: 100 of them, to read by hand
    python -m sextant.eval.selftest_settings hand     # free: 50 passages a set for Claude
    python -m sextant.eval.selftest_settings take     # free: check and keep what it wrote
    python -m sextant.eval.selftest_settings index    # free, slow: one set, other settings

`draw` needs the kept indexes (`public_sets --store`). `write` needs only the
drawn passages and a key: it loads no model and opens no index. It saves after
every call and asks only for what is missing, so a run that stops -- the network,
the budget, Ctrl-C -- is finished by the same command and pays for nothing twice.

The passages stay in the cache, because they are the sets' own text. The
questions, and what each call cost, are kept in this folder.
"""

from __future__ import annotations

import argparse
import asyncio
import gc
import hashlib
import json
import os
import random
import socket
import sys
import time
from collections.abc import Awaitable, Callable, Mapping, Sequence
from datetime import date
from html import escape
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from sextant import settings
from sextant.eval import public_sets
from sextant.vector_db import selftest

SETS = ("nfcorpus", "scifact", "fiqa", "arguana", "scidocs")
# The rule names gemini-3.7-flash for the second. Google has since retired it
# and answers for it with gemini-3.8-flash at the same price, so that model is
# asked by its own name (the note under the rule, 2026-12-24).
WRITERS = ("gemini-3.1-flash-lite", "gemini-3.8-flash")
SIZE = 200
SEED = 29
BATCH = selftest.MAX_SIZE  # passages in one call: the most the tool hands out
SHORT_WORDS = 8
# How often a passage is asked about again when its answer came back missing
# or with a short form that is too long.
ROUNDS = 3

# USD per million tokens at the standard rate, input and output (thinking bills
# as output), read from Google's price page on 2026-12-24. The second model's
# rate doubles on 1 January 2027, so the paid step refuses to run after that.
PRICES = {"gemini-3.1-flash-lite": (0.25, 1.50), "gemini-3.8-flash": (0.75, 3.75)}
PRICES_UNTIL = date(2026, 12, 31)
# The "flex" tier is the same models at half price, answered when there is room.
FLEX_SHARE = 0.5
TIER_HEADER = "x-gemini-service-tier"
# The hard stop, for every question of the study together, rewrites included.
# The owner's limit is ₹80; at ₹92.91 to the dollar this is ₹74.
STOP_USD = 0.80
# The most one answer may run to, so that a call's worst cost is known before
# it is made. Fifty pairs take about 5,000 tokens; the rest is for thinking.
MAX_OUTPUT_TOKENS = 24_576
AT_ONCE = 4
TIMEOUT_MS = 900_000  # what Google recommends for flex: a call may wait its turn
KEEP_AWAKE_S = 30
LOST = 3  # answers lost on the way before the run stops
BUSY = (429, 500, 502, 503, 504)
WAITS = (10, 20, 40, 80, 160)  # seconds, when the service has no room

PASSAGES = Path.home() / ".cache" / "sextant" / "selftest-settings" / "passages.json"
INDEXES = Path.home() / ".cache" / "sextant" / "beir-index"
OUT = public_sets.EVAL_DIR / "selftest-settings.json"
SHEET = PASSAGES.with_name("reading-sheet.html")  # holds passages, so not in the repo
READ_EACH = 10  # questions read by hand, per writer per set

# Claude's own set: the first 50 drawn, which is also the most the tool hands out.
CLAUDE_OUT = public_sets.EVAL_DIR / "selftest-settings-claude.json"
HAND = PASSAGES.with_name("claude")  # one folder per set, passages in, questions out

# The settings that need an index of their own. Today's is in INDEXES.
VARIANTS = {
    "chunk_150": {"CHUNK_TOKENS": "150"},
    "bge_small": {"EMBEDDER": "BAAI/bge-small-en-v1.5"},
}

WRITER_NOTE = (
    "\n\nYou cannot call tools here. Instead of calling kb_selftest_grade, "
    "return the questions as JSON: one object per passage, with its passage_id, "
    "your question, and `short`: what a person looking for the same thing would "
    f"type into a search box, a few words, {SHORT_WORDS} at most."
)


class Pair(BaseModel):
    passage_id: str
    question: str
    short: str


class OverBudget(RuntimeError):
    pass


class NothingUsable(RuntimeError):
    """A paid answer about a full batch held no pair. Asking on would repeat it."""


class Budget:
    """What has been spent, and what the calls now running could still cost.

    A call is allowed only if the stop holds even when every open call runs to
    its longest answer. When it does not, but an open call may turn out
    cheaper, the caller waits for that one to finish.
    """

    def __init__(self, spent: float = 0.0, stop: float = STOP_USD) -> None:
        self.spent = spent
        self.stop = stop
        self._held = 0.0
        self._settled = asyncio.Event()

    async def hold(self, usd: float) -> None:
        while self.spent + self._held + usd > self.stop:
            if self._held <= 1e-12:
                raise OverBudget(
                    f"${self.spent:.4f} spent; the next call could cost ${usd:.4f} "
                    f"and pass the ${self.stop:.2f} stop"
                )
            self._settled.clear()
            await self._settled.wait()
        self._held += usd

    def settle(self, held: float, spent: float) -> None:
        self._held = max(0.0, self._held - held)
        self.spent += spent
        self._settled.set()


def cost(model: str, input_tokens: int, output_tokens: int, flex: bool = False) -> float:
    rate_in, rate_out = PRICES[model]
    usd = (input_tokens * rate_in + output_tokens * rate_out) / 1_000_000
    return usd * FLEX_SHARE if flex else usd


def worst_cost(model: str, prompt: str) -> float:
    """The most a call can cost: at full price, the longest answer allowed, and
    a token for every two characters sent (English runs at about four)."""
    return cost(model, len(prompt) // 2, MAX_OUTPUT_TOKENS)


# --- the passages ------------------------------------------------------------


def draw_passages(corpus: selftest.Corpus, size: int = SIZE, seed: int = SEED) -> dict[str, Any]:
    """`size` passages, each from another document, as the product draws them."""
    by_document = selftest.eligible(corpus)
    chosen = selftest.draw(by_document, size, seed)
    passages = [
        {
            "passage_id": chunk_id,
            "document_id": str(corpus[chunk_id][1].get("document_id", chunk_id)),
            "text": corpus[chunk_id][0],
        }
        for chunk_id in chosen
    ]
    documents = len({p["document_id"] for p in passages})
    if len(passages) != size or documents != size:
        raise ValueError(f"{len(passages)} passages from {documents} documents, wanted {size}")
    return {
        "seed": seed,
        "eligible_passages": sum(len(ids) for ids in by_document.values()),
        "documents": len(by_document),
        "passages": passages,
    }


def read_corpus(store: Path) -> dict[str, tuple[str, dict[str, Any]]]:
    """Every passage of a kept index, without building the keyword index."""
    if not store.is_dir():
        raise SystemExit(f"no kept index at {store}: build it with public_sets --store")
    settings.setenv("CHROMA_DIR", str(store))
    from sextant.vector_db.vector_search import KnowledgeBase, read_all

    stored = read_all(KnowledgeBase().collection, ["documents", "metadatas"])
    return {
        chunk_id: (text, dict(meta or {}))
        for chunk_id, text, meta in zip(
            stored["ids"], stored["documents"], stored["metadatas"], strict=True
        )
    }


def fingerprint(passages: Sequence[Mapping[str, Any]]) -> str:
    """Of the ids and texts in order, so questions cannot meet other passages."""
    text = json.dumps([[p["passage_id"], p["text"]] for p in passages], ensure_ascii=False)
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def _save(path: Path, payload: Mapping[str, Any]) -> None:
    """Whole or not at all: a run cut off while saving keeps the last save."""
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + ".part")
    partial.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n")
    partial.replace(path)


# --- the questions -----------------------------------------------------------


def accepted(written: object, asked: Sequence[str]) -> list[dict[str, str]]:
    """The pairs that can be used: one of the passages asked about, once, both
    forms present, the short one short. Nothing else about them is judged here;
    whether they are good questions is for a person to read."""
    kept: dict[str, dict[str, str]] = {}
    for item in written if isinstance(written, list) else []:
        if not isinstance(item, dict):
            continue
        passage_id = str(item.get("passage_id", ""))
        full = " ".join(str(item.get("question") or "").split())
        short = " ".join(str(item.get("short") or "").split())
        if passage_id not in asked or passage_id in kept or not full or not short:
            continue
        if len(short.split()) > SHORT_WORDS:
            continue
        kept[passage_id] = {"passage_id": passage_id, "question": full, "short": short}
    return list(kept.values())


def connect(key: str, base_url: str | None = None) -> Any:
    """A Gemini client that sends each call once.

    Left to itself the SDK uses aiohttp and quietly sends a call again when the
    connection drops, which may bill it twice with one of the two unseen. Given
    its own httpx client it does not; `ask` decides what is worth repeating.

    A flex answer can take minutes with nothing said meanwhile, long enough for
    a home router to forget the connection, so the socket is kept awake.
    """
    import httpx
    from google import genai
    from google.genai import types

    idle = getattr(socket, "TCP_KEEPIDLE", None) or getattr(socket, "TCP_KEEPALIVE", None)
    awake = [(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)]
    if idle is not None:
        awake.append((socket.IPPROTO_TCP, idle, KEEP_AWAKE_S))
    sender = httpx.AsyncClient(transport=httpx.AsyncHTTPTransport(socket_options=awake))
    options = types.HttpOptions(httpx_async_client=sender, base_url=base_url)
    return genai.Client(api_key=key, http_options=options).aio


async def ask(
    client: Any,
    model: str,
    passages: Sequence[Mapping[str, Any]],
    budget: Budget,
    tier: str = "flex",
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> tuple[list[dict[str, str]], dict[str, Any]]:
    """One call: the tool's own instructions and up to `BATCH` passages in, the
    usable pairs and a record of what it cost out."""
    import httpx
    from google.genai import errors, types

    contents = json.dumps(
        [{"passage_id": p["passage_id"], "text": p["text"]} for p in passages], ensure_ascii=False
    )
    instructions = selftest.INSTRUCTIONS + WRITER_NOTE
    config = types.GenerateContentConfig(
        system_instruction=instructions,
        response_mime_type="application/json",
        response_schema=list[Pair],
        max_output_tokens=MAX_OUTPUT_TOKENS,
        service_tier=types.ServiceTier(tier),
        http_options=types.HttpOptions(timeout=TIMEOUT_MS),
    )
    held = worst_cost(model, instructions + contents)
    await budget.hold(held)
    # Charged in full unless the call is known to have cost less: an answer lost
    # on the way back may have been billed.
    spent = held
    try:
        for wait in (*WAITS, None):
            try:
                response = await client.models.generate_content(
                    model=model, contents=contents, config=config
                )
                break
            except (errors.APIError, httpx.ConnectError, httpx.ConnectTimeout) as error:
                # Refused, or never sent: no answer was written, so nothing was
                # billed. Worth another try unless the service said why not.
                refused = isinstance(error, errors.APIError) and error.code not in BUSY
                if wait is None or refused:
                    spent = 0.0
                    raise
                await sleep(wait)
        usage = response.usage_metadata
        sent = usage.prompt_token_count or 0
        thinking = usage.thoughts_token_count or 0
        answered = usage.candidates_token_count or 0
        headers = getattr(response.sdk_http_response, "headers", None) or {}
        billed = {str(k).lower(): str(v).lower() for k, v in headers.items()}.get(TIER_HEADER)
        # Half price only when the service says so.
        spent = cost(model, sent, answered + thinking, flex=billed == "flex")
    finally:
        budget.settle(held, spent)

    ended = next((c.finish_reason for c in response.candidates or []), None)
    try:
        written = json.loads(response.text or "[]")
    except json.JSONDecodeError:  # an answer cut off at the longest allowed
        written = []
    kept = accepted(written, [p["passage_id"] for p in passages])
    return kept, {
        "asked": len(passages),
        "kept": len(kept),
        "answered_by": response.model_version,
        "billed_tier": billed,
        "ended": getattr(ended, "value", None),
        "input_tokens": sent,
        "output_tokens": answered,
        "thinking_tokens": thinking,
        "usd": round(spent, 6),
    }


async def write(
    client: Any,
    drawn: Mapping[str, Mapping[str, Any]],
    payload: dict[str, Any],
    save: Callable[[], None],
    tier: str = "flex",
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> None:
    """Ask every writer about every passage that has no pair yet, into
    `payload`. An answer lost on the way is asked for again, `LOST` times in all;
    any other error stops new calls. The open ones are still kept."""
    import httpx

    budget = Budget(spent=float(payload.get("spent_usd", 0.0)))
    calls = payload.setdefault("calls", [])
    room = asyncio.Semaphore(AT_ONCE)
    stopped: list[BaseException] = []
    lost: list[BaseException] = []

    def place(name: str, model: str) -> list[dict[str, str]]:
        one = payload.setdefault("sets", {}).setdefault(
            name, {"fingerprint": fingerprint(drawn[name]["passages"]), "writers": {}}
        )
        if one["fingerprint"] != fingerprint(drawn[name]["passages"]):
            raise ValueError(f"{name}: these questions were written about other passages")
        found: list[dict[str, str]] = one["writers"].setdefault(model, [])
        return found

    async def batch(name: str, model: str, passages: Sequence[Mapping[str, Any]]) -> None:
        async with room:
            if stopped:
                return
            try:
                kept, record = await ask(client, model, passages, budget, tier, sleep)
            except BaseException as error:
                offline = isinstance(error, (httpx.ConnectError, httpx.ConnectTimeout))
                if isinstance(error, httpx.TransportError) and not offline:
                    lost.append(error)  # counted at its worst cost already
                    payload["lost_answers"] = payload.get("lost_answers", 0) + 1
                if len(lost) > LOST or error not in lost:
                    stopped.append(error)
                payload["spent_usd"] = round(budget.spent, 6)
                save()
                if isinstance(error, asyncio.CancelledError):
                    raise
                return
            place(name, model).extend(kept)
            calls.append({"set": name, "writer": model, **record})
            payload["spent_usd"] = round(budget.spent, 6)
            save()
            print(
                f"  {name:<9} {model:<22} {record['kept']} of {record['asked']} passages, "
                f"${budget.spent:.3f} so far",
                file=sys.stderr,
            )
            if not kept and len(passages) == BATCH:  # one or two left over may just fail
                stopped.append(NothingUsable(f"{model} on {name}: {record}"))

    def missing(name: str, model: str) -> list[Mapping[str, Any]]:
        done = {q["passage_id"] for q in place(name, model)}
        return [p for p in drawn[name]["passages"] if p["passage_id"] not in done]

    async def first(model: str) -> None:
        """One call alone, so a setting that is wrong costs one call, not twenty."""
        for name in drawn:
            if left := missing(name, model):
                return await batch(name, model, left[:BATCH])

    async def fill(name: str, model: str) -> None:
        for _ in range(ROUNDS):
            left = missing(name, model)
            if not left or stopped:
                return
            await asyncio.gather(
                *(batch(name, model, left[i : i + BATCH]) for i in range(0, len(left), BATCH))
            )

    for name in drawn:  # refuse a mismatch before anything is paid for
        for model in WRITERS:
            place(name, model)
    await asyncio.gather(*(first(model) for model in WRITERS))
    await asyncio.gather(*(fill(name, model) for model in WRITERS for name in drawn))
    for name in drawn:  # the order the passages were drawn in, whoever answered first
        order = {p["passage_id"]: i for i, p in enumerate(drawn[name]["passages"])}
        for model in WRITERS:
            place(name, model).sort(key=lambda q: order[q["passage_id"]])
    save()
    if stopped:
        raise stopped[0]


# --- the check ---------------------------------------------------------------


def report(payload: Mapping[str, Any], drawn: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """What was written, counted against the passages it was written about."""
    rows = []
    missing = 0
    for name in SETS:
        texts = {p["passage_id"]: p["text"] for p in drawn[name]["passages"]}
        one = payload["sets"].get(name, {"writers": {}})
        if one["writers"] and one["fingerprint"] != fingerprint(drawn[name]["passages"]):
            raise ValueError(f"{name}: these questions were written about other passages")
        for model in WRITERS:
            pairs = one["writers"].get(model, [])
            missing += len(texts) - len({q["passage_id"] for q in pairs} & set(texts))
            full = sorted(len(q["question"].split()) for q in pairs)
            short = sorted(len(q["short"].split()) for q in pairs)
            rows.append(
                {
                    "set": name,
                    "writer": model,
                    "pairs": len(pairs),
                    "copied": sum(
                        selftest.copied(q["question"], texts[q["passage_id"]]) for q in pairs
                    ),
                    "full_words": full[len(full) // 2] if full else 0,
                    "short_words": short[len(short) // 2] if short else 0,
                    "longest_short": short[-1] if short else 0,
                }
            )
    calls = payload.get("calls", [])
    return {
        "rows": rows,
        "missing": missing,
        "calls": len(calls),
        "answered_by": sorted({str(c["answered_by"]) for c in calls}),
        "billed": sorted({str(c["billed_tier"]) for c in calls}),
        "spent_usd": payload.get("spent_usd", 0.0),
    }


def reading(payload: Mapping[str, Any], drawn: Mapping[str, Any]) -> list[dict[str, str]]:
    """The questions read by hand: ten per writer per set, in a mixed order."""
    pick = random.Random(SEED)
    chosen = []
    for name in SETS:
        texts = {p["passage_id"]: p["text"] for p in drawn[name]["passages"]}
        for model in WRITERS:
            pairs = sorted(payload["sets"][name]["writers"][model], key=lambda q: q["passage_id"])
            for pair in pick.sample(pairs, READ_EACH):
                chosen.append(
                    {"set": name, "writer": model, "text": texts[pair["passage_id"]], **pair}
                )
    pick.shuffle(chosen)
    return chosen


def hand_out(drawn: Mapping[str, Any], into: Path) -> None:
    """What the tool would show an assistant, one folder per set. Nothing else
    goes in, so whoever writes cannot see another writer's questions."""
    for name in SETS:
        folder = into / name
        folder.mkdir(parents=True, exist_ok=True)
        shown = [
            {"passage_id": p["passage_id"], "text": p["text"]}
            for p in drawn[name]["passages"][:BATCH]
        ]
        _save(folder / "sample.json", {"instructions": selftest.INSTRUCTIONS, "passages": shown})


def take_in(drawn: Mapping[str, Any], source: Path, writer: str) -> dict[str, Any]:
    """Claude's questions, one for each passage handed out or an error. Copied
    ones are counted, not removed, as for the other writers."""
    sets = {}
    for name in SETS:
        passages = drawn[name]["passages"][:BATCH]
        written = json.loads((source / name / "questions.json").read_text())
        questions = {str(q["passage_id"]): " ".join(str(q["question"]).split()) for q in written}
        asked = [p["passage_id"] for p in passages]
        if len(written) != len(asked) or set(questions) != set(asked):
            raise ValueError(f"{name}: not exactly one question for each passage handed out")
        if not all(questions.values()):
            raise ValueError(f"{name}: an empty question")
        sets[name] = {
            "fingerprint": fingerprint(passages),
            "copied": sum(selftest.copied(questions[p["passage_id"]], p["text"]) for p in passages),
            "questions": [{"passage_id": i, "question": questions[i]} for i in asked],
        }
    return {
        "about": "Study 2, Claude's own questions: reported, not judged.",
        "writer": writer,
        "instructions": selftest.INSTRUCTIONS,
        "sets": sets,
    }


# --- the other indexes -------------------------------------------------------


def index(name: str, variant: str, indexes: Path) -> dict[str, Any]:
    """Index one set under one variant's settings and keep it. Built under
    another name and moved when whole, so a run cut short is never mistaken for
    an index. Nothing is graded here."""
    final = indexes.with_name(f"{indexes.name}-{variant}") / name
    if final.exists():
        raise SystemExit(f"{final} is already there")
    partial = final.with_name(name + ".part")
    if partial.exists():
        raise SystemExit(f"{partial} is left from a run cut short: delete it first")
    partial.mkdir(parents=True)
    settings.setenv("CHROMA_DIR", str(partial))
    for key, value in VARIANTS[variant].items():
        settings.setenv(key, value)
    from sextant.vector_db.vector_search import KnowledgeBase

    async def build() -> dict[str, Any]:
        kb = KnowledgeBase()
        started = time.time()
        stored = await public_sets.ingest(kb, public_sets.DEFAULT_CACHE / name / "corpus.jsonl")
        seconds = round(time.time() - started)
        health = await kb.health_check()
        if kb.collection.count() != stored["chunks"]:
            raise RuntimeError(f"{kb.collection.count()} passages kept of {stored['chunks']}")
        return {**stored, "seconds": seconds, "embedding_model": health.get("embedding_model")}

    record = {"set": name, "variant": variant, **VARIANTS[variant], **asyncio.run(build())}
    _save(partial / "record.json", record)
    partial.rename(final)
    return record


SHEET_PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Reading sheet</title>
<style>
:root{color-scheme:light dark}
body{font:17px/1.55 system-ui,sans-serif;max-width:44rem;margin:auto;padding:1.5rem 1rem 6rem}
article{border-top:1px solid #8886;padding:1.5rem 0}
h2{font-size:1.15rem;line-height:1.4;margin:0 0 .75rem}
blockquote{margin:0 0 1rem;padding:.8rem 1rem;background:#8881;border-radius:6px;
white-space:pre-wrap;overflow-wrap:anywhere}
label{display:inline-block;padding:.4rem 1rem .4rem 0;cursor:pointer}
footer{position:fixed;inset:auto 0 0;padding:.8rem 1rem;background:Canvas;
border-top:1px solid #8886;text-align:center}
button{font:inherit;padding:.3rem .8rem;margin-left:1rem}
</style></head><body>
<h1>Can the passage answer the question?</h1>
<p>Read the question, then the passage. Mark <b>Good</b> if the passage answers it,
<b>Not answered</b> if it does not or the question gets it wrong, and <b>Copied</b> if the
question mostly repeats the passage's own words. Your marks are kept in this browser.
Which model wrote which question is left out on purpose.</p>
@ITEMS@
<footer><span id="count"></span><button id="copy">Copy my marks</button></footer>
<script>
const key="sextant-reading-@PRINT@",box=document.querySelectorAll("input");
let marks={};try{marks=JSON.parse(localStorage.getItem(key))||{}}catch{}
const show=()=>{const v=Object.values(marks);document.getElementById("count").textContent=
v.length+" of @TOTAL@ read, "+v.filter(m=>m!=="good").length+" not good"};
box.forEach(b=>{b.checked=marks[b.name]===b.value;b.onchange=()=>{marks[b.name]=b.value;
try{localStorage.setItem(key,JSON.stringify(marks))}catch{}show()}});show();
document.getElementById("copy").onclick=async e=>{const t="@PRINT@ "+JSON.stringify(marks);
try{await navigator.clipboard.writeText(t);e.target.textContent="Copied"}
catch{prompt("Copy this:",t)}};
</script></body></html>
"""


def sheet(chosen: Sequence[Mapping[str, str]]) -> str:
    """A page to mark them on. It does not say who wrote what."""
    items = []
    for number, one in enumerate(chosen, 1):
        marks = "".join(
            f'<label><input type="radio" name="{number}" value="{value}"> {label}</label>'
            for value, label in (("good", "Good"), ("no", "Not answered"), ("copied", "Copied"))
        )
        items.append(
            f"<article><h2>{number}. {escape(one['question'])}</h2>"
            f"<blockquote>{escape(one['text'])}</blockquote>{marks}</article>"
        )
    told = "\n".join(f"{one['passage_id']} {one['question']}" for one in chosen)
    page = SHEET_PAGE.replace("@PRINT@", hashlib.sha256(told.encode()).hexdigest()[:12])
    # Last, so that nothing inside a passage is taken for a blank to fill.
    return page.replace("@TOTAL@", str(len(chosen))).replace("@ITEMS@", "\n".join(items))


def _print(found: Mapping[str, Any]) -> None:
    print(f"{'set':<9} {'writer':<22} {'pairs':>5} {'copied':>6} {'full':>5} {'short':>5}  words")
    for r in found["rows"]:
        print(
            f"{r['set']:<9} {r['writer']:<22} {r['pairs']:>5} {r['copied']:>6} "
            f"{r['full_words']:>5} {r['short_words']:>5}  longest short {r['longest_short']}"
        )
    print(
        f"{found['missing']} missing, {found['calls']} calls, ${found['spent_usd']:.4f}; "
        f"answered by {', '.join(found['answered_by'])}; tier {', '.join(found['billed'])}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m sextant.eval.selftest_settings")
    parser.add_argument(
        "step", choices=("draw", "write", "check", "sheet", "hand", "take", "index")
    )
    parser.add_argument(
        "--set", nargs="+", default=list(SETS), choices=SETS, help="draw, index: which"
    )
    parser.add_argument("--indexes", type=Path, default=INDEXES, help="where kept indexes are")
    parser.add_argument("--passages", type=Path, default=PASSAGES)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--sheet", type=Path, default=SHEET, help="sheet: where to write it")
    parser.add_argument("--hand", type=Path, default=HAND, help="hand, take: the folder")
    parser.add_argument("--writer", help="take: the model that wrote them")
    parser.add_argument("--variant", choices=tuple(VARIANTS), default="chunk_150", help="index")
    parser.add_argument(
        "--full-price",
        action="store_true",
        help="write: the standard tier, when flex has no room (same stop)",
    )
    args = parser.parse_args()
    drawn = json.loads(args.passages.read_text()) if args.passages.is_file() else {}

    if args.step == "index":
        # One set a run: the settings are read once per process.
        if len(args.set) != 1:
            parser.error("index: name one --set")
        print(json.dumps(index(args.set[0], args.variant, args.indexes)))
        return

    if args.step == "draw":
        for name in args.set:
            drawn[name] = draw_passages(read_corpus(args.indexes / name))
            _save(args.passages, drawn)
            print(f"{name}: {SIZE} passages, {fingerprint(drawn[name]['passages'])}")
            gc.collect()  # one set's text at a time in memory
        return

    if absent := [name for name in SETS if name not in drawn]:
        raise SystemExit(f"no passages for {', '.join(absent)}: run the draw step first")
    if args.step == "hand":
        hand_out(drawn, args.hand)
        print(f"{BATCH} passages for each set in {args.hand}")
        return
    if args.step == "take":
        if not args.writer:
            parser.error("take: say who wrote them with --writer")
        taken = take_in(drawn, args.hand, args.writer)
        _save(CLAUDE_OUT, taken)
        for name, one in taken["sets"].items():
            print(f"{name}: {len(one['questions'])} questions, {one['copied']} copied")
        return
    payload: dict[str, Any] = (
        json.loads(args.out.read_text())
        if args.out.is_file()
        else {
            "about": "Study 2's made-up questions; the rule is learning/selftest-settings.md.",
            "seed": SEED,
            "passages_per_set": SIZE,
            "instructions": selftest.INSTRUCTIONS + WRITER_NOTE,
        }
    )
    if args.step in ("check", "sheet"):
        found = report({"sets": {}, **payload}, drawn)
        if args.step == "check" or found["missing"]:
            _print(found)
            raise SystemExit(1 if found["missing"] else 0)
        chosen = reading(payload, drawn)
        args.sheet.write_text(sheet(chosen), encoding="utf-8")
        print(f"{len(chosen)} questions to read: {args.sheet}")
        return

    if date.today() > PRICES_UNTIL:
        raise SystemExit(f"the prices here ended on {PRICES_UNTIL}; read the price page first")
    import httpx
    from google.genai import errors

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY is not set; the questions need a model.")
    client = connect(key)
    tier = "standard" if args.full_price else "flex"
    try:
        asyncio.run(write(client, drawn, payload, lambda: _save(args.out, payload), tier))
    except (OverBudget, NothingUsable, errors.APIError, httpx.HTTPError) as error:
        print(f"\nSTOPPED: {error}\nEverything written so far is saved.", file=sys.stderr)
    found = report(payload, drawn)
    _print(found)
    if found["missing"]:
        print("NOT FINISHED: run the same command again to write only what is missing.")
        raise SystemExit(1)
    print("DONE: every passage has both questions from both writers.")


if __name__ == "__main__":
    main()
