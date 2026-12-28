"""Study 3: the cases are what the rule says, the cut-offs obey it, and the
test questions cannot be used before the cut-offs or twice."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from sextant.eval import not_in_documents as study

# --- the cases, on a real index ----------------------------------------------


@pytest.fixture(scope="module")
def library(kb):
    return study.Library(kb)


QUESTION = "how does a Kalman filter estimate hidden state?"


def test_a_search_with_nothing_hidden_is_the_search_people_use(library, kb):
    found, shortlist = study.look(library, QUESTION)
    shipped = kb.search_sync(QUESTION, limit=1, min_score=0.0)["results"][0]
    assert found[0] == pytest.approx(shipped["score"], abs=0.0001)
    assert library.documents(shortlist[:1]) == {shipped["document_id"]}


def test_hidden_documents_never_reach_the_shortlist(library):
    _, before = study.look(library, QUESTION)
    best = library.documents(before[:1])
    found, after = study.look(library, QUESTION, best)
    assert best and after
    assert not best & library.documents(after)
    assert found[0] < study.look(library, QUESTION)[0][0]


def test_each_question_makes_its_cases(library):
    answer = next(iter(library.documents(study.look(library, QUESTION)[1][:1])))
    rows = list(
        study.cases(
            library,
            {"q1": QUESTION, "q2": QUESTION},
            {"q1": {answer}, "q2": {"no-such-document"}},
            {"other": {"7": "what is a mortgage?"}},
        )
    )
    assert [(row[0], row[1]) for row in rows] == [
        ("answerable", "q1"),
        ("near_miss", "q1"),
        ("not_found", "q2"),
        ("near_miss", "q2"),
        ("off_topic", "other:7"),
    ]
    assert all(len(row) == 2 + len(study.SIGNALS) + 1 for row in rows)


def test_the_signals_are_the_rules_five():
    got = study.signals(
        [0.2, 0.9, 0.1, 0.4, 0.3, 0.0], {"a": 0.5, "b": 0.7}, ["a", "b", "c"], ["c", "a", "z"]
    )
    assert got[0] == 0.9
    assert got[1] == pytest.approx(0.38)
    assert got[2] == pytest.approx(np.std([0.2, 0.9, 0.1, 0.4, 0.3, 0.0]), abs=1e-6)
    assert got[3:] == [0.7, 2]


# --- the cut-offs ------------------------------------------------------------


def _rows(kind: str, top: Any, seed: int = 0) -> list[list[Any]]:
    noise = np.random.default_rng(seed).random((len(top), 4))
    return [[kind, str(i), float(t), *map(float, n), "c"] for i, (t, n) in enumerate(
        zip(top, noise, strict=True))]


def _runs(off: float = 0.4, low: float = 0.5) -> dict[str, list[list[Any]]]:
    """Three libraries where only the top score carries anything."""
    rng = np.random.default_rng(1)
    return {
        name: _rows("answerable", rng.uniform(low, 1, 200), i)
        + _rows("off_topic", rng.uniform(0.02, off, 100), i + 10)
        + _rows("near_miss", rng.uniform(0, 1, 200), i + 20)
        for i, name in enumerate(study.LIBRARIES)
    }


def test_the_cutoff_is_the_highest_that_silences_five_percent_everywhere():
    easy, hard = np.arange(1, 101) / 100, np.arange(1, 101) / 200
    cutoff = study.highest_cutoff([easy, hard])
    assert (hard < cutoff).mean() == 0.05
    assert (easy < cutoff).mean() <= 0.05
    assert (hard < np.nextafter(cutoff, 1)).mean() > 0.05


def test_ties_never_silence_more_than_five_percent():
    shared = np.array([0.0] * 30 + [1.0] * 70)
    assert (shared < study.highest_cutoff([shared])).mean() == 0


def test_the_mix_agrees_with_scikit_learn():
    linear = pytest.importorskip("sklearn.linear_model")
    runs = _runs(off=0.9)
    mix = study.fit_mix(runs)
    x, y, w = [], [], []
    for rows in runs.values():
        for kind, target in (("answerable", 1), ("off_topic", 0)):
            block = study.values(rows, kind)
            x.append(block)
            y += [target] * len(block)
            w += [1 / len(block)] * len(block)
    joined = np.vstack(x)
    weights = np.array(w) * len(w) / sum(w)
    z = (joined - joined.mean(axis=0)) / joined.std(axis=0)
    other = linear.LogisticRegression(C=1.0, tol=1e-10, max_iter=1000)
    other.fit(z, y, sample_weight=weights)
    assert mix["weights"] == pytest.approx([*other.intercept_, *other.coef_[0]], abs=1e-4)


# --- the rule ----------------------------------------------------------------


def test_a_signal_that_separates_passes_and_noise_does_not():
    # Test questions a little easier than practice ones, so luck decides nothing.
    verdict = study.judge(_runs(), _runs(low=0.55))
    assert all(verdict["top"].values())
    assert len(verdict["top"]) == 4
    assert not any(verdict["shared"].values())


@pytest.mark.parametrize(
    ("answerable", "off", "expected"),
    [
        ([0.05, 0.05, 0.05], [0.9, 0.9, 0.9], True),
        ([0.05, 0.051, 0.05], [0.9, 0.9, 0.9], False),  # silences too many on one
        ([0.0, 0.0, 0.0], [0.89, 0.9, 0.9], False),  # 9.7 points on average
        ([0.0, 0.0, 0.0], [1.0, 1.0, 0.79], False),  # worse on one library
    ],
)
def test_parts_one_and_two(answerable, off, expected):
    names = study.LIBRARIES
    shares = {
        "today": {n: {"answerable": 0.0, "off_topic": 0.8} for n in names},
        "new": {
            n: {"answerable": a, "off_topic": o}
            for n, a, o in zip(names, answerable, off, strict=True)
        },
    }
    assert study.passes(shares, "new") is expected


# --- the test questions are used once ----------------------------------------


def _run(monkeypatch, *words: str) -> None:
    monkeypatch.setattr(sys, "argv", ["not_in_documents", *words])
    study.main()


def _kept(path: Path, *keys: str, tuned: bool = False) -> Path:
    runs = {key: _runs()[key.split("/")[0]] for key in keys}
    payload: dict[str, Any] = {"signals": list(study.SIGNALS), "runs": runs}
    if tuned:
        payload["tuned"] = study.tune(_runs())
    path.write_text(json.dumps(payload))
    return path


PRACTICE = [f"{n}/practice" for n in study.LIBRARIES]


def test_test_cases_wait_for_the_cutoffs(tmp_path, monkeypatch):
    kept = _kept(tmp_path / "k.json", *PRACTICE)
    monkeypatch.setattr(study, "collect", lambda *a: pytest.fail("searched the test questions"))
    # A rehearsal would be a look at them too.
    for extra in ([], ["--limit", "3"]):
        with pytest.raises(SystemExit, match="set the cut-offs first"):
            _run(monkeypatch, "collect", "--set", "fiqa", "--split", "test",
                 "--file", str(kept), *extra)


def test_the_cutoffs_cannot_move_once_a_test_case_exists(tmp_path, monkeypatch):
    kept = _kept(tmp_path / "k.json", *PRACTICE, "fiqa/test", tuned=True)
    before = kept.read_text()
    with pytest.raises(SystemExit, match="can no longer change"):
        _run(monkeypatch, "tune", "--file", str(kept))
    with pytest.raises(SystemExit, match="already kept"):
        _run(monkeypatch, "collect", "--set", "fiqa", "--split", "test", "--file", str(kept))
    assert kept.read_text() == before


def test_judging_is_still_allowed_once_the_test_cases_exist():
    # `judge` used to be refused here, with the default split, on the day it was needed.
    payload: dict[str, Any] = {"tuned": {}, "runs": {"fiqa/test": []}}
    study.refuse_early_or_late(payload, "judge", "practice")
    with pytest.raises(SystemExit, match="can no longer change"):
        study.refuse_early_or_late(payload, "collect", "practice")


def test_no_signal_passed_and_the_shipped_cutoff_stays():
    kept = study.load(study.KEPT)
    practice, test = study.runs_of(kept, "practice"), study.runs_of(kept, "test")
    verdict = study.judge(practice, test)
    assert not any(parts["parts 1 and 2"] for parts in verdict.values())


def test_the_cases_read_by_hand_are_near_misses_the_search_answered():
    read = json.loads(study.KEPT.with_name("near-miss-marks.json").read_text())
    test = study.runs_of(study.load(study.KEPT), "test")
    answered = {
        (name, row[1], row[-1])
        for name, rows in test.items()
        for row in rows
        if row[0] == study.NEAR_MISS and row[2] >= study.today()
    }
    cases = [tuple(case[:3]) for case in read["cases"]]
    assert len(set(cases)) == 100 and set(cases) <= answered
    assert len(answered) == read["pool"]
    assert {case[3] for case in read["cases"]} == {"yes", "part", "no"}


def test_tuning_needs_all_three_libraries(tmp_path, monkeypatch):
    kept = _kept(tmp_path / "k.json", *PRACTICE[:2])
    with pytest.raises(SystemExit, match="fiqa"):
        _run(monkeypatch, "tune", "--file", str(kept))


# --- the kept file -----------------------------------------------------------


def test_the_kept_cutoffs_are_the_kept_practice_cases():
    payload = study.load(study.KEPT)
    practice = study.runs_of(payload, "practice")
    again = study.tune(practice)
    assert payload["tuned"]["cutoffs"] == pytest.approx(again["cutoffs"], abs=1e-6)
    assert payload["signals"] == list(study.SIGNALS)
    for signal, cutoff in payload["tuned"]["cutoffs"].items():
        for rows in practice.values():
            assert study.silent(rows, "answerable", signal, cutoff, payload["tuned"]["mix"]) <= 0.05
