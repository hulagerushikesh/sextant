"""Day 10: the checks can break a verdict that deserves it, and the note's
words are what the code does."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest

from sextant.eval import error_bars, robustness, settings_trial
from sextant.eval import not_in_documents as absent


def _trial(real: np.ndarray, made: np.ndarray) -> Any:
    one = settings_trial.Trial.__new__(settings_trial.Trial)
    one.tried, one.default, one.real = ("a", "b"), 1, real
    one.made = {f"{w}/full": made for w in robustness.WRITERS}
    return one


def _columns(gap: float, size: int = 200) -> np.ndarray:
    """Setting 0 beats the default, setting 1, by `gap` on every question."""
    base = np.random.default_rng(0).random(size) / 2
    return np.column_stack([base + gap, base])


@pytest.mark.parametrize(
    ("left_out", "redrawn", "expected"),
    [
        ([True, True], [True] * 19 + [False], True),
        ([True, True], [True] * 18 + [False] * 2, False),
        ([True, False], [True] * 20, False),
        ([True], [], True),
    ],
)
def test_a_verdict_holds_only_as_the_note_says(left_out, redrawn, expected):
    assert robustness.holds(left_out, redrawn) is expected


def test_safe_needs_both_the_average_and_the_worst_library():
    assert robustness.safe([0.01, 0.01])
    assert not robustness.safe([0.011, 0.011])
    assert not robustness.safe([0.031, 0.0, 0.0, 0.0])


def test_the_default_stays_whichever_index_is_left_out():
    left = {i: robustness.fewer_settings(i) for i in settings_trial.TRIED}
    assert {i: len(s) for i, s in left.items()} == {"today": 7, "chunk_150": 9, "bge_small": 9}
    assert all(settings_trial.DEFAULT in s for s in left.values())


def test_redrawing_finds_no_loss_where_the_made_up_questions_are_right():
    good = {"x": _trial(_columns(0.1), _columns(0.1))}
    bad = {"x": _trial(_columns(0.1), _columns(-0.1))}
    rng = np.random.default_rng(1)
    assert robustness.redrawn_losses(good, 3, 5, rng) == pytest.approx(0)
    assert robustness.redrawn_losses(bad, 3, 5, rng) == pytest.approx(0.1)


def test_the_fair_loss_takes_out_a_best_that_was_only_luck():
    # Twelve settings that are truly equal: the usual loss is above zero.
    real = np.random.default_rng(2).random((200, 12))
    chosen = np.eye(12)[0]
    usual = float(real.mean(axis=0).max() - real[:, 0].mean())
    fair = robustness.fair_loss(real, chosen, 400, np.random.default_rng(3))
    assert usual > 0.02
    assert fair < usual / 2
    # And a true gap is kept.
    assert robustness.fair_loss(
        _columns(0.1), np.array([0.0, 1.0]), 50, np.random.default_rng(3)
    ) == pytest.approx(0.1)


def _rows(kind: str, top: list[float]) -> absent.Rows:
    return [[kind, str(i), t, t, t, t, 0, "p"] for i, t in enumerate(top)]


def test_a_signal_that_deserves_to_pass_is_seen_to():
    """Off-topic questions just over today's cut-off, far under a better one."""
    rows = (
        _rows(absent.ANSWERABLE, [0.9 + i / 1000 for i in range(40)])
        + _rows(absent.OFF_TOPIC, [0.05 + i / 1000 for i in range(40)])
        + _rows(absent.NEAR_MISS, [0.5] * 40)
    )
    runs = {"a": rows, "b": rows}
    assert "top" in robustness.passing(runs, runs)


def test_a_redraw_keeps_the_number_of_each_kind():
    rows = _rows(absent.ANSWERABLE, [0.1, 0.2, 0.3]) + _rows(absent.OFF_TOPIC, [0.4, 0.5])
    drawn = robustness.redraw(rows, np.random.default_rng(4))
    assert [r[0] for r in drawn] == [r[0] for r in rows]
    assert all(r in rows for r in drawn)


def test_leaving_out_a_library_leaves_fewer_comparisons_to_allow_for():
    payload = error_bars.load()
    every = {(r.decision.name, r.decision.compared, r.set): r for r in error_bars.check(payload)}
    fewer = error_bars.check(payload, without="fiqa")
    assert {r.set for r in fewer} == {"nfcorpus", "scifact"}
    for r in fewer:
        assert r.corrected <= every[r.decision.name, r.decision.compared, r.set].corrected
