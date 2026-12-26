"""Study 2's scoring drives the real search, and its rule does what it says."""

from __future__ import annotations

import json
import sys
from typing import Any

import numpy as np
import pytest

from sextant.eval import public_sets
from sextant.eval import settings_trial as study
from sextant.vector_db import vector_search

QUESTION = "how does a Kalman filter estimate hidden state?"


@pytest.fixture(scope="module")
def bench(kb):
    return study.Bench(kb, study.TRIED[study.TODAY])


@pytest.mark.parametrize("mode", study.STAGES)
def test_each_stage_is_the_search_people_use(bench, kb, mode):
    shipped = kb.search_sync(QUESTION, limit=30, mode=mode, min_score=0.0)["results"]
    assert bench.ask(QUESTION)[mode] == [(h["id"], h["document_id"]) for h in shipped]


def test_ten_reread_is_the_shipped_search_with_that_one_number_changed(bench, kb, monkeypatch):
    found = bench.ask(QUESTION)["rerank_10"]
    monkeypatch.setattr(vector_search, "RERANK_DEPTH", 10)
    shipped = kb.search_sync(QUESTION, limit=30, min_score=0.0)["results"]
    assert found == [(h["id"], h["document_id"]) for h in shipped]
    assert len(found) <= 10


def test_asking_leaves_the_search_as_it_was(bench, kb):
    before = kb._bm25, kb.reranker, vector_search.RERANK_DEPTH
    bench.ask(QUESTION)
    assert (kb._bm25, kb.reranker, vector_search.RERANK_DEPTH) == before
    assert "_dense" not in vars(kb)


def test_scoring_grades_people_by_ndcg_and_made_up_ones_by_their_document(bench):
    passage, document = bench.ask(QUESTION)["rerank"][0]
    got = study.score(
        "nfcorpus",
        bench,
        study.TRIED[study.TODAY],
        ({"q": QUESTION}, {"q": {document: 1.0}}),
        {"w/full": [{"passage_id": passage, "text": QUESTION}]},
        lambda p: document if p == passage else "?",
    )
    assert got["real"]["ndcg@10"]["rerank"] == [1.0]
    assert got["made"]["w/full"]["rank"]["rerank"] == [1]
    assert got["made"]["w/full"]["own_passage_in_five"] == [1]


def test_a_library_of_questions_does_not_count_the_question_itself(bench):
    document = bench.ask(QUESTION)["rerank"][0][1]
    people = ({document: QUESTION}, {document: {document: 1.0}})
    for name, wanted in (("arguana", 0.0), ("nfcorpus", 1.0)):
        got = study.score(name, bench, study.TRIED[study.TODAY], people, {}, str)
        assert got["real"]["ndcg@10"]["rerank"] == [wanted]


def test_rank_counts_documents_not_passages():
    hits = [("a#0", "a"), ("a#1", "a"), ("b#0", "b")]
    assert study.rank_of("b", hits) == 2
    assert study.rank_of("z", hits) is None
    assert study.rank_of("d10", [(f"{i}", f"d{i}") for i in range(20)]) is None


def test_the_twelve_settings_are_the_rules():
    assert len(study.SETTINGS) == 12
    assert study.DEFAULT in study.SETTINGS


# --- the rule, on libraries whose answer is known ----------------------------


def _trials(gap: float, noise: float = 0.2, made_gap: float | None = None) -> dict[str, Any]:
    """Five sets where setting 0 truly beats the default by `gap`, and the
    made-up questions say `made_gap` (the same, unless told otherwise)."""
    trials = {}
    for i, name in enumerate(study.SETS):
        rng = np.random.default_rng(i)
        one = study.Trial.__new__(study.Trial)
        one.tried, one.default = ("a", "b", "c"), 1
        base = rng.uniform(0.3, 0.7, (500, 1))
        lift = np.array([gap, 0.0, -0.1])
        one.real = base + lift + rng.normal(0, noise / 4, (500, 3))
        told = np.array([gap if made_gap is None else made_gap, 0.0, -0.1])
        one.made = {"w/full": 0.5 + told + rng.normal(0, noise, (200, 3))}
        trials[name] = one
    return trials


def test_a_large_true_gain_is_found_and_useful():
    got = study.trial(_trials(gap=0.3), "w/full", 50, draws=100)["careful"]
    assert got["safe"] and got["useful"]
    assert got["gain"] == pytest.approx(0.3, abs=0.02)


def test_no_difference_is_safe_and_not_useful():
    got = study.trial(_trials(gap=0.0), "w/full", 50, draws=100)["careful"]
    assert got["safe"] and not got["useful"]
    assert min(got["kept_default"].values()) > 0.8


def test_questions_that_mislead_are_not_safe():
    got = study.trial(_trials(gap=-0.1, made_gap=0.3), "w/full", 50, draws=100)["careful"]
    assert not got["safe"] and not got["useful"]
    assert got["mean_lost"] == pytest.approx(0.1, abs=0.02)


def test_the_careful_way_switches_less_than_the_greedy():
    got = study.trial(_trials(gap=0.02), "w/full", 20, draws=100)
    for name in study.SETS:
        assert got["careful"]["kept_default"][name] >= got["greedy"]["kept_default"][name]


def test_a_tie_keeps_the_default():
    rng = np.random.default_rng(0)
    assert study.pick(np.ones((50, 3)), 1, rng) == (1, 1)


def test_both_writers_must_hold():
    def one(safe: bool, useful: bool) -> dict[str, Any]:
        return {"careful": {"safe": safe, "useful": useful}}

    assert study.outcome([one(True, True), one(True, True)]) == "both hold"
    assert study.outcome([one(True, True), one(True, False)]) == "safe only"
    assert study.outcome([one(True, True), one(False, True)]) == "not safe"


# --- the kept file -----------------------------------------------------------


def test_the_rule_waits_for_all_twelve(tmp_path, monkeypatch):
    kept = tmp_path / "k.json"
    kept.write_text(json.dumps({"runs": {"nfcorpus/today": {}}}))
    monkeypatch.setattr(sys, "argv", ["settings_trial", "judge", "--file", str(kept)])
    with pytest.raises(SystemExit, match="needs all 12 settings"):
        study.main()


def _kept() -> dict[str, Any]:
    if not study.KEPT.is_file():
        return {}
    runs: dict[str, Any] = json.loads(study.KEPT.read_text())["runs"]
    return runs


def test_kept_runs_reproduce_the_published_stages_and_answer_every_question():
    committed = json.loads(public_sets.COMMITTED.read_text())["sets"]
    for key, run in _kept().items():
        name, index = key.split("/")
        if index == study.TODAY:
            assert study.misses(name, run) == []
        assert len(run["real"]["questions"]) == committed[name]["questions"]
        assert set(run["real"]["ndcg@10"]) == set(study.TRIED[index])
        for who, made in run["made"].items():
            wanted = 50 if who.startswith("claude") else 200
            assert {len(r) for r in made["rank"].values()} == {wanted}
