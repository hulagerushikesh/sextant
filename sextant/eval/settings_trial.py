"""
Study 2, second half: do made-up questions pick the right search settings?

The rule is `learning/selftest-settings.md`; the questions come from
`selftest_settings`. This module runs every question, people's and made-up,
under each of the 12 settings, keeps the scores in `settings-trial.json`, and
applies the rule to them.

    python -m sextant.eval.settings_trial score --set nfcorpus                    # today's index
    python -m sextant.eval.settings_trial score --set nfcorpus --index chunk_150
    python -m sextant.eval.settings_trial judge

Scoring needs the kept indexes and takes 10 to 25 minutes a set. It drives the
real search code; the slow steps are remembered, so all settings of one index
share one embedding and one reading of each passage. A run on today's index is
refused if its four stages miss the committed figures.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

from sextant import settings
from sextant.eval import public_sets
from sextant.eval.error_bars import RememberingReranker, rank_mix_keys
from sextant.eval.harness import compact
from sextant.eval.selftest_settings import CLAUDE_OUT, INDEXES, SETS, SIZE, VARIANTS, WRITERS
from sextant.eval.selftest_settings import OUT as QUESTIONS

KEPT = public_sets.EVAL_DIR / "settings-trial.json"

TODAY = "today"
STAGES = ("lexical", "dense", "rrf", "rerank")
# What is tried on each index. `rerank_10` is the shipped search with its
# re-reading depth set to 10: it returns those ten passages and no others,
# which is what changing that one number does.
TRIED = {
    TODAY: (*STAGES, "rerank_10", "rank_mix"),
    "chunk_150": ("dense", "rrf", "rerank"),
    "bge_small": ("dense", "rrf", "rerank"),
}
SETTINGS = tuple(f"{index}/{name}" for index, names in TRIED.items() for name in names)
DEFAULT = f"{TODAY}/rerank"
CLAUDE = "claude"
TOP = 10  # documents in which a made-up question's own document must appear
SHALLOW = 10

# The rule's numbers.
JUDGED = 50
SIZES = (10, 20, 50, 100)
DRAWS = 2_000
RESAMPLES = 1_000
SEED = 29
MOST_LOST = 0.010
MOST_LOST_ANYWHERE = 0.030


def made_up(name: str) -> dict[str, list[dict[str, str]]]:
    """Every made-up question of one set, by who wrote it and in which form."""
    written = json.loads(QUESTIONS.read_text())["sets"][name]["writers"]
    asked = {
        f"{writer}/{form}": [
            {"passage_id": q["passage_id"], "text": q[key]} for q in written[writer]
        ]
        for writer in WRITERS
        for form, key in (("full", "question"), ("short", "short"))
    }
    asked[f"{CLAUDE}/full"] = [
        {"passage_id": q["passage_id"], "text": q["question"]}
        for q in json.loads(CLAUDE_OUT.read_text())["sets"][name]["questions"]
    ]
    return asked


def real(name: str) -> tuple[dict[str, str], dict[str, dict[str, float]]]:
    """People's questions, the same ones the published figures use."""
    data = public_sets.fetch(name, public_sets.DEFAULT_CACHE)
    qrels = {
        q: g
        for q, g in public_sets.load_qrels(data / "qrels" / "test.tsv").items()
        if any(v > 0 for v in g.values())
    }
    if name in public_sets.DRAWN:
        qrels = public_sets.draw(qrels, public_sets.DRAWN[name])
    return public_sets.load_queries(data / "queries.jsonl", set(qrels)), qrels


class Bench:
    """One index, answering one question under every setting tried on it."""

    def __init__(self, kb: Any, tried: Sequence[str]) -> None:
        self._kb = kb
        self._tried = tried
        kb._ensure_index()

    def ask(self, text: str) -> dict[str, list[tuple[str, str]]]:
        """Per setting, the (passage, document) ids in the order returned."""
        from sextant.vector_db import vector_search

        kb = self._kb
        # Remembered for this question only, so memory stays flat.
        dense = kb._dense(text)
        words = kb._bm25.search(text, vector_search.CANDIDATES)
        limit = public_sets.CHUNK_LIMIT
        found = {}
        with (
            mock.patch.object(kb, "_dense", lambda _: dense),
            mock.patch.object(kb, "_bm25", _Said(words)),
            mock.patch.object(kb, "reranker", RememberingReranker(kb.reranker)),
        ):
            for name in self._tried:
                if name == "rank_mix":
                    found[name] = self._mixed(text, dense, words, limit)
                    continue
                depth = SHALLOW if name == "rerank_10" else vector_search.RERANK_DEPTH
                mode = "rerank" if name == "rerank_10" else name
                with mock.patch.object(vector_search, "RERANK_DEPTH", depth):
                    hits = kb.search_sync(text, limit=limit, mode=mode, min_score=0.0)
                if mode == "rerank" and hits["scored_by"] == "rrf":
                    raise RuntimeError("the re-reader is not available")
                found[name] = [(h["id"], h["document_id"]) for h in hits["results"]]
        return found

    def _mixed(self, text: str, dense: Any, words: Any, limit: int) -> list[tuple[str, str]]:
        """The blend, exactly as `error_bars` scores it."""
        kb = self._kb
        pool, _, _ = kb._rank(text, "rrf", *dense, words)
        ids = [f.id for f in pool]
        keys = rank_mix_keys(kb.reranker.score(text, [kb._corpus[i][0] for i in ids]))
        order = sorted(range(len(ids)), key=lambda i: keys[i], reverse=True)
        chosen = kb._diversify(order, ids, keys, limit)
        return [(ids[i], kb._corpus[ids[i]][1]["document_id"]) for i in chosen]


class _Said:
    """The keyword results already found for the question being asked."""

    def __init__(self, words: list[tuple[str, float]]) -> None:
        self._words = words

    def search(self, query: str, limit: int) -> list[tuple[str, float]]:
        return self._words[:limit]


def rank_of(document: str, hits: Sequence[tuple[str, str]]) -> int | None:
    """Where the document comes among the first ten distinct ones."""
    documents = public_sets.documents_in_order([d for _, d in hits])[:TOP]
    return documents.index(document) + 1 if document in documents else None


def score(
    name: str,
    bench: Bench,
    tried: Sequence[str],
    people: tuple[Mapping[str, str], Mapping[str, dict[str, float]]],
    asked: Mapping[str, Sequence[Mapping[str, str]]],
    document_of: Callable[[str], str],
    progress: Callable[[int], None] = lambda done: None,
) -> dict[str, Any]:
    """Every question of one set under every setting of one index."""
    queries, qrels = people
    done = 0
    graded: dict[str, list[float]] = {s: [] for s in tried}
    for qid, text in queries.items():
        for setting, hits in bench.ask(text).items():
            documents = public_sets.documents_in_order([d for _, d in hits])
            if name in public_sets.OWN_DOCUMENT:
                documents = [d for d in documents if d != qid]
            graded[setting].append(round(public_sets.graded_ndcg_at_k(documents, qrels[qid]), 4))
        done += 1
        progress(done)
    made: dict[str, Any] = {}
    for who, items in asked.items():
        ranks: dict[str, list[int | None]] = {s: [] for s in tried}
        own_passage = []
        for item in items:
            found = bench.ask(item["text"])
            for setting, hits in found.items():
                ranks[setting].append(rank_of(document_of(item["passage_id"]), hits))
            first = [passage for passage, _ in found["rerank"]][:5]
            own_passage.append(int(item["passage_id"] in first))
            done += 1
            progress(done)
        made[who] = {
            "passages": [item["passage_id"] for item in items],
            "rank": ranks,
            # The product's own measure. Passage ids mean something else in the
            # other indexes, so it is read off today's only.
            "own_passage_in_five": own_passage,
        }
    return {"real": {"questions": list(queries), "ndcg@10": graded}, "made": made}


def misses(name: str, run: Mapping[str, Any]) -> list[str]:
    """Which of the four published stages this run fails to reproduce."""
    committed = json.loads(public_sets.COMMITTED.read_text())["sets"][name]["modes"]
    problems = []
    for stage in STAGES:
        got = statistics.fmean(run["real"]["ndcg@10"][stage])
        want = committed[stage]["ndcg@10"]
        if abs(got - want) > public_sets.REPRODUCE_TOLERANCE:
            problems.append(f"{stage}: {got:.4f}, committed {want:.4f}")
    return problems


def run(name: str, index: str, limit: int | None = None) -> dict[str, Any]:
    folder = INDEXES if index == TODAY else INDEXES.with_name(f"{INDEXES.name}-{index}")
    if not (folder / name).is_dir():
        raise SystemExit(f"no kept index at {folder / name}")
    settings.setenv("CHROMA_DIR", str(folder / name))
    for key, value in VARIANTS.get(index, {}).items():
        settings.setenv(key, value)
    from sextant.vector_db.vector_search import KnowledgeBase

    drawn = json.loads(QUESTIONS.read_text())["sets"][name]
    if any(len(pairs) != SIZE for pairs in drawn["writers"].values()):
        raise SystemExit(f"{name}: some made-up questions are missing")
    people, asked = real(name), made_up(name)
    if limit is not None:
        people = (dict(list(people[0].items())[:limit]), people[1])
        asked = {who: items[:limit] for who, items in asked.items()}
    total = len(people[0]) + sum(len(items) for items in asked.values())
    started = time.time()

    def progress(done: int) -> None:
        if done % 200 == 0:
            spent = time.time() - started
            print(f"  {name}/{index} {done} of {total} ({spent:.0f}s)", file=sys.stderr)

    # A passage's id is its document's id and a number (`chunk_document`).
    return score(
        name,
        Bench(KnowledgeBase(), TRIED[index]),
        TRIED[index],
        people,
        asked,
        lambda passage: passage.rsplit("#", 1)[0],
        progress,
    )


# --- the rule ----------------------------------------------------------------


class Trial:
    """One set's scores under all the settings, as arrays: a row a question."""

    def __init__(self, runs: Mapping[str, Any], name: str, tried: Sequence[str] = SETTINGS):
        self.tried = tuple(tried)
        self.default = self.tried.index(DEFAULT)

        def one(setting: str) -> tuple[Any, str]:
            index, stage = setting.split("/")
            return runs[f"{name}/{index}"], stage

        def same(lists: list[Any]) -> None:
            if any(item != lists[0] for item in lists):
                raise ValueError(f"{name}: the indexes answered different questions")

        found = [one(s) for s in self.tried]
        same([r["real"]["questions"] for r, _ in found])
        self.real = np.array([r["real"]["ndcg@10"][s] for r, s in found], dtype=float).T
        self.made: dict[str, np.ndarray] = {}
        for who in found[0][0]["made"]:
            same([r["made"][who]["passages"] for r, _ in found])
            self.made[who] = np.array(
                [[1 / x if x else 0.0 for x in r["made"][who]["rank"][s]] for r, s in found],
                dtype=float,
            ).T

    @property
    def truth(self) -> np.ndarray:
        return np.asarray(self.real.mean(axis=0))


def pick(scores: np.ndarray, default: int, rng: np.random.Generator) -> tuple[int, int]:
    """What the careful and the greedy way choose from one sample of made-up
    questions. A tie with the default keeps the default."""
    means = scores.mean(axis=0)
    top = int(means.argmax())
    if means[top] <= means[default] + 1e-12:
        return default, default
    gain = scores[:, top] - scores[:, default]
    redrawn = gain[rng.integers(0, len(gain), size=(RESAMPLES, len(gain)))].mean(axis=1)
    return (top if np.percentile(redrawn, 2.5) > 0 else default), top


def trial(
    trials: Mapping[str, Trial], who: str, size: int, draws: int = DRAWS, seed: int = SEED
) -> dict[str, Any]:
    """Choose settings `draws` times from `size` made-up questions, and see what
    people's own questions say about each choice."""
    rng = np.random.default_rng(seed)
    ways = ("careful", "greedy")
    lost: dict[str, dict[str, float]] = {w: {} for w in ways}
    kept: dict[str, dict[str, float]] = {w: {} for w in ways}
    gains = {w: np.zeros(draws) for w in ways}
    for name, one in trials.items():
        made = one.made[who]
        if size > len(made):
            raise ValueError(f"{who} wrote {len(made)} questions for {name}, not {size}")
        chosen = np.array(
            [
                pick(made[rng.permutation(len(made))[:size]], one.default, rng)
                for _ in range(draws)
            ]
        )
        for column, way in enumerate(ways):
            picks = chosen[:, column]
            lost[way][name] = float((one.truth.max() - one.truth[picks]).mean())
            kept[way][name] = float((picks == one.default).mean())
            for i, choice in enumerate(picks):
                again = rng.integers(0, len(one.real), size=len(one.real))
                gain = one.real[again, choice] - one.real[again, one.default]
                gains[way][i] += gain.mean() / len(trials)
    found: dict[str, Any] = {}
    for way in ways:
        low, high = np.percentile(gains[way], [2.5, 97.5])
        mean_lost = statistics.fmean(lost[way].values())
        found[way] = {
            "lost": lost[way],
            "mean_lost": mean_lost,
            "kept_default": kept[way],
            "gain": float(gains[way].mean()),
            "gain_range": (float(low), float(high)),
            "safe": mean_lost <= MOST_LOST and max(lost[way].values()) <= MOST_LOST_ANYWHERE,
            "useful": bool(low > 0),
        }
    return found


def agreement(one: Trial, who: str) -> float:
    """Rank agreement (Spearman) between what one group of made-up questions says
    of the settings and what people's do: 1 the same order, -1 the reverse.
    Added after the verdict, to describe it; no part of the rule."""

    def places(values: np.ndarray) -> np.ndarray:
        """Each value's place, equal values sharing the average of theirs."""
        below = (values[:, None] > values[None, :]).sum(axis=1)
        same = (values[:, None] == values[None, :]).sum(axis=1)
        return np.asarray(below + (same - 1) / 2, dtype=float)

    return float(np.corrcoef(places(one.truth), places(one.made[who].mean(axis=0)))[0, 1])


def outcome(by_writer: Sequence[Mapping[str, Any]]) -> str:
    """The rule's three outcomes, for the careful way and both writers."""
    if not all(one["careful"]["safe"] for one in by_writer):
        return "not safe"
    return "both hold" if all(one["careful"]["useful"] for one in by_writer) else "safe only"


def report(trials: Mapping[str, Trial]) -> str:
    lines = [f"{'true nDCG@10':<20}" + "".join(f"{n:>10}" for n in trials)]
    tried = next(iter(trials.values())).tried
    for i, setting in enumerate(tried):
        cells = "".join(
            f"{t.truth[i]:>9.4f}{'*' if i == int(t.truth.argmax()) else ' '}"
            for t in trials.values()
        )
        lines.append(f"{setting:<20}{cells}")
    for form in ("full", "short"):
        for size in SIZES:
            both = []
            for writer in WRITERS:
                got = trial(trials, f"{writer}/{form}", size)
                both.append(got)
                for way in ("careful", "greedy"):
                    one = got[way]
                    low, high = one["gain_range"]
                    lines.append(
                        f"{form:<6}{size:>4} {writer:<22} {way:<8} lost {one['mean_lost']:.4f} "
                        f"(worst {max(one['lost'].values()):.4f}), gain {one['gain']:+.4f} "
                        f"({low:+.4f} to {high:+.4f}), kept the default "
                        f"{statistics.fmean(one['kept_default'].values()):.0%}"
                    )
            lines.append(f"{form:<6}{size:>4} {outcome(both).upper()}")
    lines.append("rank agreement with people's questions (not in the rule)")
    for who in next(iter(trials.values())).made:
        cells = "".join(f"{agreement(t, who):>+10.2f}" for t in trials.values())
        lines.append(f"{who:<30}{cells}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m sextant.eval.settings_trial")
    parser.add_argument("step", choices=("score", "judge"))
    parser.add_argument("--set", choices=SETS)
    parser.add_argument("--index", choices=tuple(TRIED), default=TODAY)
    parser.add_argument("--file", type=Path, default=KEPT)
    parser.add_argument("--limit", type=int, help="a rehearsal: the first N of each, not kept")
    args = parser.parse_args()
    payload: dict[str, Any] = (
        json.loads(args.file.read_text()) if args.file.is_file() else {"runs": {}}
    )
    if args.step == "score":
        if not args.set:
            parser.error("score needs --set")
        key = f"{args.set}/{args.index}"
        if key in payload["runs"] and args.limit is None:
            raise SystemExit(f"{key} is already kept")
        got = run(args.set, args.index, args.limit)
        for setting, values in got["real"]["ndcg@10"].items():
            print(f"{key} {setting:<10} {statistics.fmean(values):.4f}")
        if args.limit is not None:
            return
        if args.index == TODAY and (problems := misses(args.set, got)):
            raise SystemExit(f"{key} does not reproduce: " + "; ".join(problems))
        payload["runs"][key] = got
        args.file.write_text(compact(payload))
        return
    missing = [f"{n}/{i}" for n in SETS for i in TRIED if f"{n}/{i}" not in payload["runs"]]
    if missing:
        raise SystemExit(f"the rule needs all 12 settings; not scored yet: {', '.join(missing)}")
    print(report({name: Trial(payload["runs"], name) for name in SETS}))


if __name__ == "__main__":
    main()
