"""
How sure is the difference between two searches? (`learning/error-bars.md`)

Two averages say which search scored higher, not whether it would again on
other questions. Both searches answered the same questions, so the per-question
differences are what carries the evidence, and everything here works on those:

  * the 95% range of the average difference, by redrawing questions;
  * a two-sided sign-flip test: if the two searches were interchangeable, each
    difference could as well have had the other sign;
  * Holm's correction, for when several comparisons are read together.

Fixed seeds throughout, so one pair of files always gives one answer.

    python -m sextant.eval.paired OLD.json NEW.json --mode rerank

compares one stage of two files written by
`python -m sextant.eval.public_sets --per-question`.
"""

from __future__ import annotations

import argparse
import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

DRAWS = 10_000
SEED = 29
ALPHA = 0.05
# A difference whose whole range is inside this is one no user would notice.
TOO_SMALL = 0.01
# A new idea is not adopted while a loss this large is still possible.
MOST_LOSS = 0.02
# Rows of the draw matrix held in memory at once.
_BLOCK = 500

REAL = "real"
SMALL = "too small to matter"
UNKNOWN = "cannot tell"


@dataclass(frozen=True)
class Difference:
    """New minus old, averaged over the questions both answered."""

    questions: int
    mean: float
    low: float
    high: float
    p: float

    def verdict(self, p: float | None = None) -> str:
        """The note's three words. Pass a corrected `p` when several are read."""
        if -TOO_SMALL <= self.low and self.high <= TOO_SMALL:
            return SMALL
        return REAL if (self.p if p is None else p) < ALPHA else UNKNOWN


def differences(old: Mapping[str, float], new: Mapping[str, float]) -> np.ndarray:
    """New minus old per question. Refuses two files with different questions:
    a difference between averages over different questions is not paired."""
    if set(old) != set(new):
        raise ValueError(
            f"the two sides answered different questions: {len(set(old) - set(new))} only in "
            f"the old, {len(set(new) - set(old))} only in the new"
        )
    if len(old) < 2:
        raise ValueError(f"need at least two questions, got {len(old)}")
    return np.array([new[q] - old[q] for q in sorted(old)], dtype=float)


def _redrawn(diff: np.ndarray, rng: np.random.Generator, draws: int) -> np.ndarray:
    """The average difference on `draws` redraws of the questions."""
    means = [
        diff[rng.integers(0, len(diff), size=(min(_BLOCK, draws - done), len(diff)))].mean(axis=1)
        for done in range(0, draws, _BLOCK)
    ]
    return np.concatenate(means)


def _flipped(diff: np.ndarray, rng: np.random.Generator, draws: int) -> np.ndarray:
    """The average difference on `draws` random choices of every sign."""
    means = [
        ((rng.integers(0, 2, size=(min(_BLOCK, draws - done), len(diff))) * 2 - 1) * diff).mean(
            axis=1
        )
        for done in range(0, draws, _BLOCK)
    ]
    return np.concatenate(means)


def average_gain(
    sets: Sequence[tuple[Mapping[str, float], Mapping[str, float]]],
    draws: int = DRAWS,
    seed: int = SEED,
) -> Difference:
    """New against old, averaged over sets that each count once however many
    questions they have. Questions are redrawn within their own set."""
    if not sets:
        raise ValueError("no sets to average")
    diffs = [differences(old, new) for old, new in sets]
    rng = np.random.default_rng(seed)
    mean = float(np.mean([d.mean() for d in diffs]))
    redrawn = np.mean([_redrawn(d, rng, draws) for d in diffs], axis=0)
    low, high = np.percentile(redrawn, [2.5, 97.5])
    by_chance = np.abs(np.mean([_flipped(d, rng, draws) for d in diffs], axis=0))
    # The slack keeps a draw equal to the observed one from being lost to
    # rounding, which would make the p-value too small.
    as_far = int((by_chance >= abs(mean) - 1e-12).sum())
    return Difference(
        questions=sum(len(d) for d in diffs),
        mean=mean,
        low=float(low),
        high=float(high),
        p=(as_far + 1) / (draws + 1),
    )


def compare(
    old: Mapping[str, float], new: Mapping[str, float], draws: int = DRAWS, seed: int = SEED
) -> Difference:
    """One set of questions, two searches."""
    return average_gain([(old, new)], draws, seed)


def holm(ps: Sequence[float]) -> list[float]:
    """Holm's step-down correction, in the order given."""
    corrected = [0.0] * len(ps)
    running = 0.0
    for place, i in enumerate(sorted(range(len(ps)), key=lambda i: ps[i])):
        running = max(running, min(1.0, (len(ps) - place) * ps[i]))
        corrected[i] = running
    return corrected


def choose(
    ideas: Mapping[str, Sequence[tuple[Mapping[str, float], Mapping[str, float]]]],
) -> str | None:
    """Step 1 of the rule for new experiments, on practice splits.

    The idea with the largest average gain, if its whole range is above zero
    and, when several competed, its corrected p is still below 0.05.
    """
    names = list(ideas)
    if not names:
        return None
    gains = [average_gain(ideas[name]) for name in names]
    corrected = holm([g.p for g in gains])
    best = max(range(len(names)), key=lambda i: gains[i].mean)
    if gains[best].low <= 0 or (len(names) > 1 and corrected[best] >= ALPHA):
        return None
    return names[best]


def objections(sets: Mapping[str, tuple[Mapping[str, float], Mapping[str, float]]]) -> list[str]:
    """Step 2, on the test splits: every reason not to adopt; empty means adopt."""
    found = []
    for name, (old, new) in sets.items():
        got = compare(old, new)
        if got.mean < 0 and got.verdict() == REAL:
            found.append(f"{name}: a real fall of {-got.mean:.4f}")
        elif got.low <= -MOST_LOSS:
            found.append(f"{name}: a loss of {MOST_LOSS} is not ruled out ({got.low:+.4f})")
    return found


def average_range(
    values: Sequence[float], draws: int = DRAWS, seed: int = SEED
) -> tuple[float, float]:
    """The 95% range of one average, by redrawing its questions."""
    if len(values) < 2:
        raise ValueError(f"need at least two questions, got {len(values)}")
    redrawn = _redrawn(np.asarray(values, dtype=float), np.random.default_rng(seed), draws)
    low, high = np.percentile(redrawn, [2.5, 97.5])
    return float(low), float(high)


def count_range(hits: int, total: int) -> tuple[float, float]:
    """The exact 95% range of a rate (Clopper and Pearson).

    For "8 of 10", where redrawing misleads: 5 of 5 redrawn is always 5 of 5,
    and five questions do not show that it never fails.
    """
    if not 0 <= hits <= total or total == 0:
        raise ValueError(f"{hits} of {total} is not a count")

    def at_least(k: int, rate: float) -> float:
        return sum(
            math.comb(total, i) * rate**i * (1 - rate) ** (total - i) for i in range(k, total + 1)
        )

    def crossing(k: int, target: float) -> float:
        """The rate at which seeing `k` or more has this chance."""
        low, high = 0.0, 1.0
        for _ in range(60):
            middle = (low + high) / 2
            low, high = (middle, high) if at_least(k, middle) < target else (low, middle)
        return (low + high) / 2

    return (
        0.0 if hits == 0 else crossing(hits, 0.025),
        1.0 if hits == total else crossing(hits + 1, 0.975),
    )


def scores(payload: Mapping[str, Any], mode: str) -> dict[str, float]:
    """One stage's per-question nDCG@10 from a `--per-question` file."""
    if mode not in payload["modes"]:
        raise ValueError(f"no {mode!r} in this file: it has {', '.join(payload['modes'])}")
    return dict(payload["modes"][mode]["ndcg@10"])


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m sextant.eval.paired")
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("--mode", default="rerank", help="the stage to compare")
    parser.add_argument("--new-mode", help="a different stage of the second file")
    args = parser.parse_args()
    old, new = (json.loads(p.read_text()) for p in (args.old, args.new))
    if (old["set"], old["split"]) != (new["set"], new["split"]):
        raise SystemExit("the two files are not the same set and split")
    sides = scores(old, args.mode), scores(new, args.new_mode or args.mode)
    got = compare(*sides)
    print(
        f"{old['set']} {old['split']}, {got.questions} questions: {got.mean:+.4f} "
        f"(95% range {got.low:+.4f} to {got.high:+.4f}, p = {got.p:.4f}): {got.verdict()}"
    )
    if old["split"] == "test":
        against = objections({old["set"]: sides})
        print("adopt? " + ("not on this set: " + "; ".join(against) if against else "no objection"))


if __name__ == "__main__":
    main()
