"""
Study 3: does the search know when the answer is not there?

The rule was written before any run, in `learning/not-in-your-documents.md`.
This module makes the cases, keeps each one's five signals in
`not-in-documents.json`, sets one cut-off per signal on the practice questions,
and applies the rule's parts 1, 2 and 4 to the test questions.

    python -m sextant.eval.not_in_documents collect --set nfcorpus   # practice cases
    python -m sextant.eval.not_in_documents tune                     # set the cut-offs
    python -m sextant.eval.not_in_documents collect --set nfcorpus --split test
    python -m sextant.eval.not_in_documents judge                    # apply the rule

Test cases are refused until the cut-offs are set, and the cut-offs cannot be
set again once a test case exists: the test questions are used once.

A near-miss hides every marked document from both searches before the shortlist
is made. The word counts behind keyword search still include the hidden
documents, which moves its scores very slightly; removing them for real would
mean a new index for every question.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from sextant import settings
from sextant.eval import public_sets
from sextant.eval.error_bars import INDEXES, PRACTICE, RememberingReranker
from sextant.eval.harness import compact

KEPT = Path(__file__).resolve().parent / "not-in-documents.json"

LIBRARIES = ("nfcorpus", "scifact", "fiqa")
# Whose questions are off-topic for whom. The two medical libraries are never
# asked each other's: an answer might exist.
OFF_TOPIC_FROM = {
    "nfcorpus": ("fiqa",),
    "scifact": ("fiqa",),
    "fiqa": ("nfcorpus", "scifact"),
}

ANSWERABLE = "answerable"
NOT_FOUND = "not_found"  # a real question whose marked documents search missed
NEAR_MISS = "near_miss"
OFF_TOPIC = "off_topic"

# In every one of them, higher should mean "the answer is here".
SIGNALS = ("top", "top_five", "spread", "similarity", "shared")
MIX = "mix"
SHARED_DEPTH = 10

MOST_SILENCED = 0.05
LEAST_GAIN = 0.10

Rows = list[list[Any]]  # [kind, question id, the five signals..., best passage]


def signals(
    scores: Sequence[float],
    similarities: Mapping[str, float],
    meaning: Sequence[str],
    words: Sequence[str],
) -> list[float]:
    """The rule's signals 1 to 5, from what one search already computed."""
    best = sorted(scores, reverse=True)
    return [
        round(best[0], 6),
        round(statistics.fmean(best[:5]), 6),
        round(statistics.pstdev(best), 6),
        round(max(similarities.values(), default=0.0), 6),
        len(set(meaning[:SHARED_DEPTH]) & set(words[:SHARED_DEPTH])),
    ]


def look(kb: Any, question: str, hidden: Iterable[str] = ()) -> tuple[list[float], list[str]]:
    """One full search with some documents hidden: its signals, and the
    shortlisted passages with the best first."""
    from sextant.vector_db import vector_search

    index = kb._ensure_index()
    wanted = vector_search.CANDIDATES
    gone = kb.chunks_of(hidden)
    # Asked for enough extra that `wanted` are left once the hidden ones go.
    embedding = kb.embedder.encode_query(question)
    raw = kb.collection.query(
        query_embeddings=[embedding],
        n_results=min(wanted + len(gone), kb.collection.count()),
        include=["distances"],
    )
    near = [
        (i, 1 - d)
        for i, d in zip(raw["ids"][0], raw["distances"][0], strict=True)
        if i not in gone
    ][:wanted]
    words = [hit for hit in index.search(question, wanted + len(gone)) if hit[0] not in gone]
    words = words[:wanted]
    meaning, similarities = [i for i, _ in near], dict(near)
    pool, scores, scored_by = kb._rank(question, "rerank", meaning, similarities, words)
    if scored_by != "cross-encoder":
        raise RuntimeError(f"the re-reader did not score this question ({scored_by})")
    order = sorted(range(len(pool)), key=lambda i: scores[i], reverse=True)
    found = signals(scores, similarities, meaning, [i for i, _ in words])
    return found, [pool[i].id for i in order]


class Library:
    """A kept index that also knows which passages belong to which document."""

    def __init__(self, kb: Any) -> None:
        self._kb = kb
        kb._ensure_index()
        self._chunks: dict[str, set[str]] = {}
        for chunk, (_, meta) in kb._corpus.items():
            self._chunks.setdefault(meta["document_id"], set()).add(chunk)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._kb, name)

    def chunks_of(self, documents: Iterable[str]) -> set[str]:
        return set().union(*(self._chunks.get(d, set()) for d in documents))

    def documents(self, chunks: Iterable[str]) -> set[str]:
        return {self._kb._corpus[c][1]["document_id"] for c in chunks}


def questions(name: str, split: str) -> tuple[dict[str, str], dict[str, set[str]]]:
    """Each question's text, and the documents people marked for it."""
    data = public_sets.fetch(name, public_sets.DEFAULT_CACHE)
    marked = {
        q: {doc for doc, grade in grades.items() if grade > 0}
        for q, grades in public_sets.load_qrels(data / "qrels" / f"{split}.tsv").items()
    }
    marked = {q: docs for q, docs in marked.items() if docs}
    return public_sets.load_queries(data / "queries.jsonl", set(marked)), marked


def split_of(name: str, split: str) -> str:
    """`practice` is a different file in each set."""
    return PRACTICE[name] if split == "practice" else split


def cases(
    library: Any,
    own: Mapping[str, str],
    marked: Mapping[str, set[str]],
    others: Mapping[str, Mapping[str, str]],
) -> Iterable[list[Any]]:
    """Every case of one library, one row at a time."""
    for qid, text in own.items():
        found, shortlist = look(library, text)
        there = marked[qid] & library.documents(shortlist)
        yield [ANSWERABLE if there else NOT_FOUND, qid, *found, shortlist[0]]
        found, shortlist = look(library, text, marked[qid])
        if marked[qid] & library.documents(shortlist):
            raise RuntimeError(f"question {qid}: a hidden document came back")
        yield [NEAR_MISS, qid, *found, shortlist[0]]
    for other, asked in others.items():
        for qid, text in asked.items():
            found, shortlist = look(library, text)
            yield [OFF_TOPIC, f"{other}:{qid}", *found, shortlist[0]]


def collect(name: str, split: str, indexes: Path = INDEXES, limit: int | None = None) -> Rows:
    """Search every case of one library against its kept index."""
    store = indexes / name
    if not store.is_dir():
        raise SystemExit(f"no kept index at {store}: build it with public_sets --store")
    settings.setenv("CHROMA_DIR", str(store))
    from sextant.vector_db.vector_search import KnowledgeBase

    own, marked = questions(name, split_of(name, split))
    others = {o: questions(o, split_of(o, split))[0] for o in OFF_TOPIC_FROM[name]}
    if limit is not None:
        own = dict(list(own.items())[:limit])
        others = {o: dict(list(q.items())[:limit]) for o, q in others.items()}
    kb = KnowledgeBase()
    # A near-miss shares most of its passages with the question it came from.
    kb.reranker = RememberingReranker(kb.reranker)  # type: ignore[assignment]
    total = 2 * len(own) + sum(len(q) for q in others.values())
    rows: Rows = []
    started = time.time()
    for row in cases(Library(kb), own, marked, others):
        rows.append(row)
        if len(rows) % 200 == 0:
            spent = time.time() - started
            print(f"  {name}/{split} {len(rows)} of {total} ({spent:.0f}s)", file=sys.stderr)
    return rows


# --- cut-offs ----------------------------------------------------------------


def values(rows: Rows, kind: str) -> np.ndarray:
    """The five signals of every case of one kind, one row per case."""
    found = [row[2 : 2 + len(SIGNALS)] for row in rows if row[0] == kind]
    if not found:
        raise ValueError(f"no {kind} case")
    return np.array(found, dtype=float)


def fit_mix(runs: Mapping[str, Rows]) -> dict[str, list[float]]:
    """Signal 6: logistic regression over the other five, answerable against
    off-topic. Every library and both kinds weigh the same, so the largest set
    does not decide. A slight pull to zero keeps it finite."""
    blocks, wanted, weight = [], [], []
    for rows in runs.values():
        for kind, target in ((ANSWERABLE, 1.0), (OFF_TOPIC, 0.0)):
            x = values(rows, kind)
            blocks.append(x)
            wanted.append(np.full(len(x), target))
            weight.append(np.full(len(x), 1 / len(x)))
    x, y, w = np.vstack(blocks), np.concatenate(wanted), np.concatenate(weight)
    w = w * len(w) / w.sum()
    centre, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1.0
    z = np.column_stack([np.ones(len(x)), (x - centre) / scale])
    pull = np.diag([0.0] + [1.0] * len(SIGNALS))
    beta = np.zeros(z.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-np.clip(z @ beta, -30, 30)))
        slope = z.T @ (w * (y - p)) - pull @ beta
        curve = (z * (w * p * (1 - p))[:, None]).T @ z + pull
        step = np.linalg.solve(curve, slope)
        beta += step
        if np.abs(step).max() < 1e-9:
            break
    else:
        raise RuntimeError("the mix did not settle")
    return {
        "centre": centre.tolist(),
        "scale": scale.tolist(),
        "weights": beta.tolist(),
    }


def read(signal: str, x: np.ndarray, mix: Mapping[str, Sequence[float]]) -> np.ndarray:
    """One signal's value for every case."""
    if signal != MIX:
        return x[:, SIGNALS.index(signal)]
    z = (x - np.array(mix["centre"])) / np.array(mix["scale"])
    beta = np.array(mix["weights"])
    return np.asarray(beta[0] + z @ beta[1:])


def highest_cutoff(answerable: Iterable[np.ndarray]) -> float:
    """The highest cut-off that silences at most 5% of answerable questions in
    every library. A case is silenced when its value is below the cut-off, so
    the highest allowed one also catches the most off-topic questions."""
    allowed = []
    for found in answerable:
        ordered = np.sort(found)
        # With k silenced allowed, the cut-off may sit on the (k+1)-th value.
        allowed.append(float(ordered[int(MOST_SILENCED * len(ordered) + 1e-9)]))
    return min(allowed)


def tune(runs: Mapping[str, Rows]) -> dict[str, Any]:
    """The mix and every signal's one cut-off, from practice cases only."""
    mix = fit_mix(runs)
    cutoffs = {
        s: highest_cutoff(read(s, values(rows, ANSWERABLE), mix) for rows in runs.values())
        for s in (*SIGNALS, MIX)
    }
    return {"mix": mix, "cutoffs": cutoffs}


def silent(rows: Rows, kind: str, signal: str, cutoff: float, mix: Any) -> float:
    """The share of one kind of case on which the search stays silent."""
    return float((read(signal, values(rows, kind), mix) < cutoff).mean())


def today() -> float:
    from sextant.vector_db.vector_search import DEFAULT_MIN_SCORE

    return DEFAULT_MIN_SCORE


def table(runs: Mapping[str, Rows], tuned: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """Silent shares per rule, library and kind. `today` is the shipped cut-off."""
    rules = {"today": ("top", today()), **{s: (s, c) for s, c in tuned["cutoffs"].items()}}
    return {
        rule: {
            name: {
                kind: round(silent(rows, kind, signal, cutoff, tuned["mix"]), 4)
                for kind in (ANSWERABLE, OFF_TOPIC, NEAR_MISS)
            }
            for name, rows in runs.items()
        }
        for rule, (signal, cutoff) in rules.items()
    }


def passes(shares: Mapping[str, Mapping[str, Any]], rule: str) -> bool:
    """Parts 1 and 2 of the rule, over whichever libraries `shares` holds."""
    gains = [
        shares[rule][n][OFF_TOPIC] - shares["today"][n][OFF_TOPIC] for n in shares["today"]
    ]
    kept = all(shares[rule][n][ANSWERABLE] <= MOST_SILENCED for n in shares[rule])
    return kept and min(gains) >= 0 and statistics.fmean(gains) >= LEAST_GAIN - 1e-9


def judge(practice: Mapping[str, Rows], test: Mapping[str, Rows]) -> dict[str, dict[str, bool]]:
    """Parts 1, 2 and 4. Part 3, the project's own questions, is run separately."""
    everywhere = table(test, tune(practice))
    verdict = {s: {"parts 1 and 2": passes(everywhere, s)} for s in (*SIGNALS, MIX)}
    for left_out in practice:
        fitted = tune({n: rows for n, rows in practice.items() if n != left_out})
        alone = table({left_out: test[left_out]}, fitted)
        for s in verdict:
            verdict[s][f"without {left_out}"] = passes(alone, s)
    return verdict


# --- the kept file -----------------------------------------------------------


def load(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {"signals": list(SIGNALS), "runs": {}}
    loaded: dict[str, Any] = json.loads(path.read_text())
    return loaded


def runs_of(payload: Mapping[str, Any], split: str) -> dict[str, Rows]:
    """All three libraries of one split, or a refusal naming what is missing."""
    missing = [n for n in LIBRARIES if f"{n}/{split}" not in payload["runs"]]
    if missing:
        raise SystemExit(f"no {split} cases yet for {', '.join(missing)}")
    return {n: payload["runs"][f"{n}/{split}"] for n in LIBRARIES}


def refuse_early_or_late(payload: Mapping[str, Any], step: str, split: str = "test") -> None:
    """The test questions come after the cut-offs, once."""
    tested = any(key.endswith("/test") for key in payload["runs"])
    if step == "collect" and split == "test" and "tuned" not in payload:
        raise SystemExit("set the cut-offs first (tune): test questions are used once")
    if tested and (step == "tune" or (step == "collect" and split == "practice")):
        raise SystemExit("test cases exist already: the cut-offs can no longer change")


def show(shares: Mapping[str, Mapping[str, Any]], tuned: Mapping[str, Any]) -> str:
    lines = [f"{'silent on':<12}{'':>9}" + "".join(f"{n:>26}" for n in shares["today"])]
    lines.append(f"{'':<12}{'cut-off':>9}" + "   answerable off near-miss" * len(shares["today"]))
    for rule, found in shares.items():
        cutoff = today() if rule == "today" else tuned["cutoffs"][rule]
        cells = "".join(
            f"{s[ANSWERABLE]:>12.1%}{s[OFF_TOPIC]:>7.1%}{s[NEAR_MISS]:>7.1%}"
            for s in found.values()
        )
        lines.append(f"{rule:<12}{cutoff:>9.4f}{cells}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="python -m sextant.eval.not_in_documents",
        description="Make Study 3's cases, set the cut-offs, apply the rule.",
    )
    parser.add_argument("step", choices=("collect", "tune", "judge"))
    parser.add_argument("--set", choices=LIBRARIES, help="the library to collect")
    parser.add_argument("--split", choices=("practice", "test"), default="practice")
    parser.add_argument("--indexes", type=Path, default=INDEXES, help="where kept indexes are")
    parser.add_argument("--file", type=Path, default=KEPT, help="the kept cases")
    parser.add_argument("--limit", type=int, help="a rehearsal: the first N questions, not kept")
    args = parser.parse_args()
    payload = load(args.file)
    refuse_early_or_late(payload, args.step, args.split)
    if args.step == "collect":
        if not args.set:
            parser.error("collect needs --set")
        key = f"{args.set}/{args.split}"
        if key in payload["runs"] and args.limit is None:
            raise SystemExit(f"{key} is already kept")
        rows = collect(args.set, args.split, args.indexes, args.limit)
        kinds = {k: sum(r[0] == k for r in rows) for k in dict.fromkeys(r[0] for r in rows)}
        print(key, kinds)
        if args.limit is None:
            payload["runs"][key] = rows
            args.file.write_text(compact(payload))
        return
    practice = runs_of(payload, "practice")
    if args.step == "tune":
        payload["tuned"] = tune(practice)
        args.file.write_text(compact(payload))
        print(show(table(practice, payload["tuned"]), payload["tuned"]))
        return
    test = runs_of(payload, "test")
    print(show(table(test, payload["tuned"]), payload["tuned"]))
    for signal, parts in judge(practice, test).items():
        print(signal, "passes" if all(parts.values()) else "fails", parts)


if __name__ == "__main__":
    main()
