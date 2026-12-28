"""
Study 1: how sure are we of the choices already made?

The rule was written before the run, in `learning/error-bars.md`. This module
keeps every question's score for both sides of each past decision, in
`error-bars.json`, and reads the verdicts off that file, so nobody types one.

    python -m sextant.eval.error_bars --set nfcorpus --split test   # score one set
    python -m sextant.eval.error_bars                               # print the verdicts
    python -m sextant.eval.error_bars --add scores.json             # keep a run's scores

    python -m sextant.eval.error_bars --add-study-2 sextant/eval/settings-trial.json

`--add` takes the file `public_sets --per-question` writes. A set that no past
decision rests on is kept that way, for the ranges on the results page.

Scoring needs the public sets' kept indexes (`public_sets --set X --store DIR`).
It drives the real search code. The only things swapped are the keyword index,
for the side that measures November's, and a memory for the slow steps, so both
sides share one embedding and one reading of each passage.

The re-ranker that was turned down needs its model file (132 MB) once.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from collections.abc import Callable, Iterable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from unittest import mock

from sextant import settings
from sextant.eval import public_sets
from sextant.eval.harness import compact
from sextant.eval.paired import REAL, SEED, SMALL, Difference, compare, holm

EVAL_DIR = Path(__file__).resolve().parent
COMMITTED = EVAL_DIR / "error-bars.json"
INDEXES = public_sets.DEFAULT_CACHE.parent / "beir-index"

# Test splits re-check decisions that were settled there. The re-ranker was
# turned down on practice splits, so that is where it is re-checked.
TEST = {"nfcorpus": "test", "scifact": "test", "fiqa": "test"}
PRACTICE = {"nfcorpus": "dev", "scifact": "train", "fiqa": "dev"}

# Keyword search as it was before 0.14.2: whole words, textbook constants.
OLD_K1, OLD_B = 1.5, 0.75

JINA_TINY = "jinaai/jina-reranker-v1-tiny-en"
JINA_MAX_LENGTH = 512


@dataclass(frozen=True)
class Decision:
    """One past choice, and the two columns of `error-bars.json` it rests on."""

    name: str
    compared: str
    adopted: bool
    old: str
    new: str
    splits: tuple[tuple[str, str], ...]


DECISIONS = (
    Decision(
        "Matching words by their stem",
        "keyword search alone",
        True,
        "old_lexical",
        "lexical",
        tuple(TEST.items()),
    ),
    Decision(
        "Matching words by their stem",
        "the full search",
        True,
        "old_rerank",
        "rerank",
        tuple(TEST.items()),
    ),
    Decision(
        "Blending the re-reader's order with the fused order",
        "the full search",
        False,
        "rerank",
        "rank_mix",
        tuple(TEST.items()),
    ),
    Decision(
        "A re-reader trained on broader text (Jina tiny)",
        "the full search",
        False,
        "rerank",
        "jina_tiny",
        tuple(PRACTICE.items()),
    ),
    Decision(
        "Smaller passages (150 tokens instead of 200)",
        "the full search",
        False,
        "rerank",
        "chunk_150_rerank",
        (("nfcorpus", "test"),),
    ),
    Decision(
        "A newer embedding model (bge-small)",
        "meaning search alone",
        False,
        "dense",
        "bge_small_dense",
        (("fiqa", "test"),),
    ),
)
# The last two were scored by Study 2, on indexes of their own:
# (split here, Study 2's run and stage, the column's name here).
FROM_STUDY_2 = (
    ("nfcorpus/test", "nfcorpus/chunk_150", "rerank", "chunk_150_rerank"),
    ("fiqa/test", "fiqa/bge_small", "dense", "bge_small_dense"),
)


@dataclass(frozen=True)
class Checked:
    """One decision on one set of questions, with its verdict."""

    decision: Decision
    set: str
    split: str
    difference: Difference
    corrected: float

    @property
    def verdict(self) -> str:
        return self.difference.verdict(self.corrected)


def load(path: Path = COMMITTED) -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(path.read_text())
    return loaded


def column(payload: dict[str, Any], name: str, split: str, stage: str) -> dict[str, float]:
    """One stage's score for every question of one split."""
    run = payload["runs"][f"{name}/{split}"]
    return dict(zip(run["questions"], run["ndcg@10"][stage], strict=True))


def average(payload: dict[str, Any], name: str, split: str, stage: str) -> float:
    values = payload["runs"][f"{name}/{split}"]["ndcg@10"][stage]
    return float(sum(values) / len(values))


def check(payload: dict[str, Any], seed: int = SEED, without: str | None = None) -> list[Checked]:
    """Every comparison with its corrected chance and verdict, in table order.
    `seed` and `without` (a set to leave out) are for `robustness`."""
    rows = [(d, name, split) for d in DECISIONS for name, split in d.splits if name != without]
    found = [
        compare(
            column(payload, name, split, d.old), column(payload, name, split, d.new), seed=seed
        )
        for d, name, split in rows
    ]
    corrected = holm([f.p for f in found])
    return [
        Checked(d, name, split, f, p)
        for (d, name, split), f, p in zip(rows, found, corrected, strict=True)
    ]


def meaning(row: Checked) -> str:
    """The verdict with its direction, for a table a reader scans."""
    if row.verdict == SMALL:
        return SMALL
    if row.verdict == REAL:
        return "real gain" if row.difference.mean > 0 else "real loss"
    return row.verdict


# --- scoring -----------------------------------------------------------------


@contextmanager
def old_words() -> Iterator[None]:
    """Keyword search as it was the day before stems, while the block runs.

    Not quite November's published run: since 19 November words are letters of
    any script, not only a to z. With that undone too, this gives November's
    three figures exactly.
    """
    from sextant.vector_db import retrieval

    with mock.patch.multiple(
        retrieval, _term=retrieval._ascii_digits, BM25_K1=OLD_K1, BM25_B=OLD_B
    ):
        yield


class OldIndex:
    """The keyword index as it was, answering the same call as today's."""

    def __init__(self, ids: list[str], texts: list[str]) -> None:
        from sextant.vector_db.retrieval import BM25Index

        with old_words():
            self._index = BM25Index(ids, texts)

    def search(self, query: str, limit: int) -> list[tuple[str, float]]:
        with old_words():
            return self._index.search(query, limit)


class Answers:
    """Every question's keyword results, found ahead so the index can be let go.
    Two indexes of 57,000 documents take a gigabyte, and each question is asked
    of them seven times."""

    def __init__(self, index: Any, questions: Iterable[str], limit: int) -> None:
        self._limit = limit
        self._found = {q: index.search(q, limit) for q in questions}

    def search(self, query: str, limit: int) -> list[tuple[str, float]]:
        if limit > self._limit:
            raise ValueError(f"only the first {self._limit} results were kept")
        return list(self._found[query][:limit])


class RememberingReranker:
    """Scores each (question, passage) once, however many searches ask for it."""

    def __init__(self, inner: Any, known: dict[tuple[str, str], float] | None = None) -> None:
        self.model_name = inner.model_name
        self._inner = inner
        self._known = dict(known or {})

    def score(self, query: str, passages: list[str]) -> list[float]:
        fresh = [p for p in passages if (query, p) not in self._known]
        if fresh:
            for passage, value in zip(fresh, self._inner.score(query, fresh), strict=True):
                self._known[(query, passage)] = value
        return [self._known[(query, p)] for p in passages]


def jina_scorer() -> Callable[[str, list[str]], list[float]]:
    """The turned-down re-ranker, run as the note that turned it down ran it."""
    from tokenizers import Tokenizer

    from sextant.vector_db.onnx_models import ONNX_FILE, _feed, _fetch, _session

    session = _session(_fetch(JINA_TINY, ONNX_FILE))
    tokenizer = Tokenizer.from_file(str(_fetch(JINA_TINY, "tokenizer.json")))
    tokenizer.enable_truncation(max_length=JINA_MAX_LENGTH, strategy="longest_first")
    tokenizer.enable_padding()

    def score(query: str, passages: list[str]) -> list[float]:
        encodings = tokenizer.encode_batch([(query, p) for p in passages])
        logits = session.run(None, _feed(session, encodings))[0]
        return [1.0 / (1.0 + math.exp(-float(row[0]))) for row in logits]

    return score


def rank_mix_keys(scores: Sequence[float]) -> list[float]:
    """The blend that was turned down: fuse the re-ranker's rank with the fused
    rank, by the same formula that fuses keyword with meaning."""
    by_score = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    rank = {i: place for place, i in enumerate(by_score, start=1)}
    return [1 / (60 + rank[i]) + 1 / (61 + i) for i in range(len(scores))]


def score_set(
    kb: Any,
    queries: dict[str, str],
    qrels: dict[str, dict[str, float]],
    practice: bool,
    jina: Callable[[str, list[str]], list[float]] | None = None,
    progress: Callable[[int], None] = lambda done: None,
) -> dict[str, list[float]]:
    """Every question's nDCG@10 under each side the split's decisions need."""
    from sextant.vector_db import vector_search

    asked = list(queries.values())
    kept = vector_search.CANDIDATES
    today = Answers(kb._ensure_index(), asked, kept)
    kb._bm25 = None
    ids = list(kb._corpus)
    texts = [kb._corpus[i][0] for i in ids]
    before = None if practice else Answers(OldIndex(ids, texts), asked, kept)
    dense_now: dict[str, Any] = {}
    find = kb._dense

    def dense(query: str) -> Any:
        if query not in dense_now:
            dense_now.clear()
            dense_now[query] = find(query)
        return dense_now[query]

    columns: dict[str, list[float]] = {}
    limit = public_sets.CHUNK_LIMIT

    with mock.patch.object(kb, "_dense", dense), mock.patch.object(kb, "_bm25", today):
        for done, (qid, text) in enumerate(queries.items(), start=1):

            def grade(documents: list[str], stage: str, qid: str = qid) -> None:
                ordered = public_sets.documents_in_order(documents)
                value = public_sets.graded_ndcg_at_k(ordered, qrels[qid])
                columns.setdefault(stage, []).append(round(value, 4))

            def search(mode: str, stage: str, text: str = text) -> None:
                hits = kb.search_sync(text, limit=limit, mode=mode, min_score=0.0)["results"]
                grade([hit["document_id"] for hit in hits], stage)

            def reordered(
                keys_of: Callable[[str, list[str]], list[float]], stage: str, text: str = text
            ) -> None:
                """The fused shortlist in another order, held to the same cap."""
                ranked, scores = dense(text)
                words = today.search(text, vector_search.CANDIDATES)
                pool, _, _ = kb._rank(text, "rrf", ranked, scores, words)
                chunk_ids = [f.id for f in pool]
                keys = keys_of(text, [kb._corpus[i][0] for i in chunk_ids])
                order = sorted(range(len(pool)), key=lambda i: keys[i], reverse=True)
                chosen = kb._diversify(order, chunk_ids, keys, limit)
                grade([kb._corpus[chunk_ids[i]][1]["document_id"] for i in chosen], stage)

            search("rerank", "rerank")
            search("rrf", "rrf")
            if jina is not None:
                reordered(jina, "jina_tiny")
            if before is not None:
                search("dense", "dense")
                search("lexical", "lexical")
                reordered(lambda q, p: rank_mix_keys(kb.reranker.score(q, p)), "rank_mix")
                with mock.patch.object(kb, "_bm25", before):
                    search("lexical", "old_lexical")
                    search("rrf", "old_rrf")
                    search("rerank", "old_rerank")
            progress(done)
    return columns


def run(
    name: str,
    split: str,
    indexes: Path = INDEXES,
    known: dict[tuple[str, str], float] | None = None,
) -> dict[str, Any]:
    """Score one split against its kept index."""
    data = public_sets.fetch(name, public_sets.DEFAULT_CACHE)
    store = indexes / name
    if not store.is_dir():
        raise SystemExit(f"no kept index at {store}: build it with public_sets --store")
    settings.setenv("CHROMA_DIR", str(store))
    from sextant.vector_db.vector_search import KnowledgeBase

    qrels = {
        q: g
        for q, g in public_sets.load_qrels(data / "qrels" / f"{split}.tsv").items()
        if any(v > 0 for v in g.values())
    }
    queries = public_sets.load_queries(data / "queries.jsonl", set(qrels))
    kb = KnowledgeBase()
    kb.reranker = RememberingReranker(kb.reranker, known)  # type: ignore[assignment]
    practice = split != "test"
    started = time.time()

    def progress(done: int) -> None:
        if done % 50 == 0:
            print(f"  {name}/{split} {done} ({time.time() - started:.0f}s)", file=sys.stderr)

    jina = jina_scorer() if practice else None
    columns = score_set(kb, queries, qrels, practice, jina, progress)
    return {"questions": list(queries), "ndcg@10": columns}


def add(payload: dict[str, Any], scored: dict[str, Any]) -> str:
    """Keep the four stages' scores from `public_sets --per-question`."""
    key = f"{scored['set']}/{scored['split']}"
    if key in payload["runs"]:
        raise SystemExit(f"{key} is already there, with the columns past decisions rest on")
    stages = {mode: kept["ndcg@10"] for mode, kept in scored["modes"].items()}
    questions = list(next(iter(stages.values())))
    if any(list(values) != questions for values in stages.values()):
        raise SystemExit(f"{key}: the stages answered different questions")
    payload["runs"][key] = {
        "questions": questions,
        "ndcg@10": {s: [round(v, 4) for v in values.values()] for s, values in stages.items()},
    }
    return key


def add_study_2(payload: dict[str, Any], trial: dict[str, Any]) -> list[str]:
    """Copy the two columns only Study 2 scored, matched question by question."""
    for key, run, stage, name in FROM_STUDY_2:
        real = trial["runs"][run]["real"]
        by_question = dict(zip(real["questions"], real["ndcg@10"][stage], strict=True))
        questions = payload["runs"][key]["questions"]
        if set(by_question) != set(questions):
            raise SystemExit(f"{run}: Study 2 answered different questions from {key}")
        payload["runs"][key]["ndcg@10"][name] = [by_question[q] for q in questions]
    return [name for *_, name in FROM_STUDY_2]


def report(payload: dict[str, Any]) -> str:
    lines = [f"{'set':<9} {'before':>7} {'after':>7} {'change':>8}   95% range, p, corrected p"]
    last = None
    for row in check(payload):
        d = row.decision
        if d is not last:
            lines.append(f"\n{d.name}, {d.compared} ({'adopted' if d.adopted else 'turned down'})")
            last = d
        f = row.difference
        before = average(payload, row.set, row.split, d.old)
        after = average(payload, row.set, row.split, d.new)
        lines.append(
            f"{row.set:<9} {before:>7.4f} {after:>7.4f} {f.mean:>+8.4f}   "
            f"{f.low:+.4f} to {f.high:+.4f}  {f.p:.4f}, {row.corrected:.4f}  {meaning(row)}"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="python -m sextant.eval.error_bars",
        description="Re-check past decisions question by question, or print the verdicts.",
    )
    parser.add_argument("--set", choices=list(TEST), help="score this set (default: print)")
    parser.add_argument("--split", default="test", help="test, or the set's practice split")
    parser.add_argument("--indexes", type=Path, default=INDEXES, help="where kept indexes are")
    parser.add_argument("--file", type=Path, default=COMMITTED, help="the scores file")
    parser.add_argument("--add", type=Path, help="keep the scores a public_sets run wrote")
    parser.add_argument("--add-study-2", type=Path, help="copy two columns Study 2 scored")
    args = parser.parse_args()
    if args.add_study_2:
        payload = load(args.file)
        print("kept", add_study_2(payload, json.loads(args.add_study_2.read_text())))
        args.file.write_text(compact(payload))
        return
    if args.add:
        payload = load(args.file)
        print("kept", add(payload, json.loads(args.add.read_text())))
        args.file.write_text(compact(payload))
        return
    if args.set:
        if args.split not in ("test", PRACTICE[args.set]):
            parser.error(f"{args.set} is scored on test or {PRACTICE[args.set]}")
        scored = run(args.set, args.split, args.indexes)
        payload = load(args.file) if args.file.is_file() else {"runs": {}}
        payload["runs"][f"{args.set}/{args.split}"] = scored
        args.file.write_text(compact(payload))
        for stage, values in scored["ndcg@10"].items():
            print(f"{stage:<12} {sum(values) / len(values):.4f}")
        return
    print(report(load(args.file)))


if __name__ == "__main__":
    main()
