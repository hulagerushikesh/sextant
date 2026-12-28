"""
Day 10: do the three studies' verdicts survive our own attempts to break them?

The checks were written before the run, in `learning/breaking-our-results.md`.
Everything here reads kept scores; nothing is searched. About two minutes.

    python -m sextant.eval.robustness            # every check
    python -m sextant.eval.robustness study2     # or one study's
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from sextant.eval import error_bars, settings_trial
from sextant.eval import not_in_documents as absent
from sextant.eval.paired import REAL, average_range, compare, holm
from sextant.eval.selftest_settings import SETS, WRITERS
from sextant.eval.settings_trial import DEFAULT, JUDGED, MOST_LOST, MOST_LOST_ANYWHERE, Trial

SEEDS = range(30, 50)
SEED = 30
STUDY_2_REDRAWS = 200
SAMPLES_EACH = 50  # samples of 50 questions inside each redraw
HALVES = 1_000
STUDY_3_REDRAWS = 1_000
AGREE = 0.95

NOT_SAFE = "not safe"


def holds(left_out: Sequence[bool], redrawn: Sequence[bool]) -> bool:
    """The note's word: every left-out version agrees, and 95% of the redraws."""
    return all(left_out) and (not redrawn or float(np.mean(redrawn)) >= AGREE)


# --- Study 2 -----------------------------------------------------------------


def safe(lost: Sequence[float]) -> bool:
    return float(np.mean(lost)) <= MOST_LOST and max(lost) <= MOST_LOST_ANYWHERE


def verdict_without(runs: Mapping[str, Any], sets: Sequence[str], tried: Sequence[str]) -> str:
    """The rule itself, on fewer libraries or fewer settings."""
    trials = {name: Trial(runs, name, tried) for name in sets}
    return settings_trial.outcome(
        [settings_trial.trial(trials, f"{w}/full", JUDGED, seed=SEED) for w in WRITERS]
    )


def fewer_settings(index: str) -> tuple[str, ...]:
    """The settings left without one index; the default always stays."""
    return tuple(
        s for s in settings_trial.SETTINGS if s == DEFAULT or not s.startswith(f"{index}/")
    )


def choices(made: np.ndarray, default: int, draws: int, rng: np.random.Generator) -> np.ndarray:
    """How often the careful way chooses each setting, over samples of 50."""
    picks = [
        settings_trial.pick(made[rng.permutation(len(made))[:JUDGED]], default, rng)[0]
        for _ in range(draws)
    ]
    return np.bincount(picks, minlength=made.shape[1]) / draws


def redrawn_losses(
    trials: Mapping[str, Trial], redraws: int, samples: int, rng: np.random.Generator
) -> np.ndarray:
    """Loss per redraw, writer and library, both kinds of question redrawn."""
    lost = np.zeros((redraws, len(WRITERS), len(trials)))
    for r in range(redraws):
        for n, one in enumerate(trials.values()):
            truth = one.real[rng.integers(0, len(one.real), len(one.real))].mean(axis=0)
            for w, writer in enumerate(WRITERS):
                made = one.made[f"{writer}/full"]
                again = made[rng.integers(0, len(made), len(made))]
                lost[r, w, n] = truth.max() - choices(again, one.default, samples, rng) @ truth
    return lost


def fair_loss(real: np.ndarray, chosen: np.ndarray, halves: int, rng: np.random.Generator) -> float:
    """The loss against a best that was picked on questions not used to grade it."""
    lost = []
    for _ in range(halves):
        order = rng.permutation(len(real))
        half = len(real) // 2
        best = int(real[order[:half]].mean(axis=0).argmax())
        graded = real[order[half:]].mean(axis=0)
        lost.append(graded[best] - chosen @ graded)
    return float(np.mean(lost))


def study2() -> None:
    runs = json.loads(settings_trial.KEPT.read_text())["runs"]
    every = settings_trial.SETTINGS
    left_out = []
    for name in SETS:
        got = verdict_without(runs, [n for n in SETS if n != name], every)
        left_out.append(got == NOT_SAFE)
        print(f"2a without {name}: {got}")
    for index in settings_trial.TRIED:
        tried = fewer_settings(index)
        got = verdict_without(runs, SETS, tried)
        left_out.append(got == NOT_SAFE)
        print(f"2b without {index}'s settings ({len(tried)} left): {got}")
    trials = {name: Trial(runs, name) for name in SETS}
    rng = np.random.default_rng(SEED)
    lost = redrawn_losses(trials, STUDY_2_REDRAWS, SAMPLES_EACH, rng)
    unsafe = [not all(safe(list(by_set)) for by_set in one) for one in lost]
    print(f"2c {sum(unsafe)} of {len(unsafe)} redraws are {NOT_SAFE}")
    for w, writer in enumerate(WRITERS):
        low, high = np.percentile(lost[:, w].mean(axis=1), [2.5, 97.5])
        print(f"   {writer}: average loss {low:.4f} to {high:.4f}")
    fair = []
    for writer in WRITERS:
        by_set = [
            fair_loss(
                one.real,
                choices(one.made[f"{writer}/full"], one.default, settings_trial.DRAWS, rng),
                HALVES,
                rng,
            )
            for one in trials.values()
        ]
        fair.append(safe(by_set))
        each = ", ".join(f"{n} {v:.4f}" for n, v in zip(SETS, by_set, strict=True))
        print(f"2d {writer}: average {np.mean(by_set):.4f} ({each})")
    left_out.append(not all(fair))
    print("Study 2", "HOLDS" if holds(left_out, unsafe) else "IS FRAGILE")


# --- Study 3 -----------------------------------------------------------------


def passing(practice: Mapping[str, absent.Rows], test: Mapping[str, absent.Rows]) -> list[str]:
    """Which signals pass parts 1 and 2, with cut-offs set on `practice`."""
    shares = absent.table(test, absent.tune(practice))
    return [s for s in (*absent.SIGNALS, absent.MIX) if absent.passes(shares, s)]


def redraw(rows: absent.Rows, rng: np.random.Generator) -> absent.Rows:
    """The same number of cases of each kind, drawn again with repeats."""
    drawn: absent.Rows = []
    for kind in dict.fromkeys(row[0] for row in rows):
        same = [row for row in rows if row[0] == kind]
        drawn += [same[i] for i in rng.integers(0, len(same), len(same))]
    return drawn


def study3() -> None:
    payload = absent.load(absent.KEPT)
    practice, test = absent.runs_of(payload, "practice"), absent.runs_of(payload, "test")
    left_out = []
    for name in absent.LIBRARIES:
        found = passing(
            {n: r for n, r in practice.items() if n != name},
            {n: r for n, r in test.items() if n != name},
        )
        left_out.append(not found)
        print(f"3a without {name}: {', '.join(found) or 'none passes'}")
    rng = np.random.default_rng(SEED)
    passed: Counter[str] = Counter()
    none = []
    for _ in range(STUDY_3_REDRAWS):
        found = passing(
            {n: redraw(r, rng) for n, r in practice.items()},
            {n: redraw(r, rng) for n, r in test.items()},
        )
        passed.update(found)
        none.append(not found)
    print(f"3b none passes in {sum(none)} of {len(none)} redraws {dict(passed) or ''}")
    print("Study 3", "HOLDS" if holds(left_out, none) else "IS FRAGILE")


# --- Study 1 and the results page --------------------------------------------


def ahead_by_more_than_range(payload: dict[str, Any], seed: int) -> set[str]:
    """Where BM25 with a cross-encoder is below the full search's whole range."""
    from sextant.eval import results_page

    _, published = results_page._public()
    return {
        name
        for name in results_page.PUBLIC_SETS
        if average_range(
            list(error_bars.column(payload, name, "test", "rerank").values()), seed=seed
        )[0]
        > published[name]["bm25_ce"]
    }


def real_steps(payload: dict[str, Any], seed: int) -> set[tuple[str, str]]:
    """Which stages are a real gain over the one before, and where."""
    from sextant.eval import results_page

    pairs = [(m, b, n) for m, b, *_ in results_page.STEPS for n in results_page.PUBLIC_SETS]
    found = [
        compare(
            error_bars.column(payload, n, "test", b),
            error_bars.column(payload, n, "test", m),
            seed=seed,
        )
        for m, b, n in pairs
    ]
    corrected = holm([f.p for f in found])
    return {
        (m, n)
        for (m, _, n), f, p in zip(pairs, found, corrected, strict=True)
        if f.verdict(p) == REAL and f.mean > 0
    }


def study1() -> None:
    payload = error_bars.load()
    published = error_bars.check(payload)
    with_seed = [error_bars.check(payload, seed=s) for s in SEEDS]
    without = {n: error_bars.check(payload, without=n) for n in error_bars.TEST}
    for i, row in enumerate(published):
        said = error_bars.meaning(row)
        seeds = [error_bars.meaning(rows[i]) for rows in with_seed]
        chances = [rows[i].corrected for rows in with_seed]
        others = {
            n: next(
                error_bars.meaning(r)
                for r in rows
                if (r.decision, r.set) == (row.decision, row.set)
            )
            for n, rows in without.items()
            if n != row.set
        }
        ok = holds([v == said for v in others.values()], [v == said for v in seeds])
        print(
            f"1ab {row.decision.name}, {row.decision.compared}, {row.set}: {said}, corrected "
            f"{min(chances):.3f} to {max(chances):.3f}; seeds {dict(Counter(seeds))}; "
            f"without {others} {'HOLDS' if ok else 'IS FRAGILE'}"
        )
    ahead = Counter(n for s in SEEDS for n in ahead_by_more_than_range(payload, s))
    steps = Counter(n for s in SEEDS for n in real_steps(payload, s))
    print(f"1c of {len(SEEDS)} seeds, above BM25+CE by more than the range: {dict(ahead)}")
    print(f"1c of {len(SEEDS)} seeds, a real gain over the stage before: {dict(steps)}")


STUDIES = {"study1": study1, "study2": study2, "study3": study3}


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m sextant.eval.robustness")
    parser.add_argument("study", nargs="?", choices=tuple(STUDIES))
    args = parser.parse_args()
    for name, run in STUDIES.items():
        if args.study in (None, name):
            run()


if __name__ == "__main__":
    main()
