"""Study 1: the committed scores belong to the runs they claim, and the scorer
measures the search people use rather than a copy of it."""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
from typing import Any

import pytest

from sextant import settings
from sextant.eval import error_bars, paired, public_sets
from sextant.eval.harness import compact

PAYLOAD = error_bars.load()
TESTED = [(name, split) for name, split in error_bars.TEST.items()]
PRACTISED = [(name, split) for name, split in error_bars.PRACTICE.items()]


def _committed(file: str, name: str, mode: str) -> float:
    path = error_bars.EVAL_DIR / file
    return float(json.loads(path.read_text())["sets"][name]["modes"][mode]["ndcg@10"])


def _note(name: str) -> str:
    root = settings.repo_root()
    assert root is not None
    return (root / "learning" / name).read_text()


class TestTheScoresAreTheRunsTheyClaimToBe:
    @pytest.mark.parametrize(("name", "split"), TESTED)
    @pytest.mark.parametrize("mode", ["dense", "lexical", "rrf", "rerank"])
    def test_todays_side_averages_to_the_published_figure(self, name, split, mode):
        got = error_bars.average(PAYLOAD, name, split, mode)
        assert got == pytest.approx(_committed("public-sets.json", name, mode), abs=0.0002)

    @pytest.mark.parametrize(("name", "split"), TESTED)
    def test_the_old_side_reproduces_november(self, name, split):
        # Keyword search has read words outside a-z since 19 November, which is
        # worth 0.0003 on SciFact; with that undone it is exact. The others also
        # read the index, and rebuilding that moves a figure by up to 0.005.
        for mode, within in (("lexical", 0.0003), ("rrf", 0.005), ("rerank", 0.005)):
            got = error_bars.average(PAYLOAD, name, split, f"old_{mode}")
            want = _committed("public-sets-2026-11.json", name, mode)
            assert got == pytest.approx(want, abs=within), mode

    def test_the_two_rejected_ideas_average_to_what_their_notes_say(self):
        blend = " | ".join(
            f"{error_bars.average(PAYLOAD, n, s, 'rank_mix'):.4f}" for n, s in TESTED
        )
        assert f"| **rank_mix** | {blend} |" in _note("reranker-blend.md")
        jina = " | ".join(
            f"{error_bars.average(PAYLOAD, n, s, 'jina_tiny'):.4f}" for n, s in PRACTISED
        )
        assert f"| jina-tiny | {jina} |" in _note("reranker-model.md")

    def test_every_judged_question_is_there_once(self):
        for (name, split), count in zip(
            TESTED + PRACTISED, (323, 300, 648, 324, 809, 500), strict=True
        ):
            run = PAYLOAD["runs"][f"{name}/{split}"]
            assert len(run["questions"]) == len(set(run["questions"])) == count
            assert {len(v) for v in run["ndcg@10"].values()} == {count}


class TestTheVerdicts:
    def test_every_decision_is_checked_on_every_set_it_was_made_on(self):
        rows = error_bars.check(PAYLOAD)
        assert len(rows) == 14
        assert [(r.set, r.split) for r in rows[9:12]] == PRACTISED

    def test_study_2s_columns_are_matched_question_by_question(self):
        def study_2(questions: list[str]) -> dict[str, Any]:
            real = {"questions": questions, "ndcg@10": {"rerank": [0.1, 0.2], "dense": [0.3, 0.4]}}
            return {"runs": {run: {"real": real} for _, run, *_ in error_bars.FROM_STUDY_2}}

        def ours() -> dict[str, Any]:
            return {
                "runs": {
                    key: {"questions": ["a", "b"], "ndcg@10": {}}
                    for key, *_ in error_bars.FROM_STUDY_2
                }
            }

        payload = ours()
        error_bars.add_study_2(payload, study_2(["b", "a"]))
        kept = payload["runs"]
        assert kept["nfcorpus/test"]["ndcg@10"] == {"chunk_150_rerank": [0.2, 0.1]}
        assert kept["fiqa/test"]["ndcg@10"] == {"bge_small_dense": [0.4, 0.3]}
        with pytest.raises(SystemExit, match="different questions"):
            error_bars.add_study_2(ours(), study_2(["a", "c"]))

    def test_the_verdict_uses_the_corrected_chance_and_says_which_way(self):
        def row(mean: float, low: float, high: float, corrected: float) -> error_bars.Checked:
            found = paired.Difference(300, mean, low, high, p=0.01)
            return error_bars.Checked(error_bars.DECISIONS[0], "fiqa", "test", found, corrected)

        assert error_bars.meaning(row(0.03, 0.01, 0.05, 0.04)) == "real gain"
        assert error_bars.meaning(row(-0.03, -0.05, -0.01, 0.04)) == "real loss"
        assert error_bars.meaning(row(0.03, 0.01, 0.05, 0.12)) == "cannot tell"
        assert error_bars.meaning(row(0.005, 0.001, 0.009, 0.04)) == "too small to matter"

    def test_the_note_carries_the_verdicts_the_file_gives(self):
        note = _note("error-bars.md")
        for row in error_bars.check(PAYLOAD):
            f = row.difference
            line = f"{f.mean:+.4f} | {f.low:+.4f} to {f.high:+.4f} | {error_bars.meaning(row)} |"
            assert line.replace("-", "−") in note, f"{row.decision.name}, {row.set}: {line}"


class TestTheScorer:
    def test_the_old_keyword_search_does_not_stem_and_todays_is_left_alone(self):
        from sextant.vector_db import retrieval

        texts = ["two filters in a row", "one filter", "nothing here"]
        old = error_bars.OldIndex(["a", "b", "c"], texts)
        assert [i for i, _ in old.search("filter", 5)] == ["b"]
        today = retrieval.BM25Index(["a", "b", "c"], texts)
        assert {i for i, _ in today.search("filter", 5)} == {"a", "b"}
        assert (retrieval.BM25_K1, retrieval.BM25_B) == (0.9, 0.4)

    def test_a_passage_is_read_once_however_many_searches_want_it(self):
        read: list[list[str]] = []

        class Inner:
            model_name = "counted"

            def score(self, query: str, passages: list[str]) -> list[float]:
                read.append(passages)
                return [len(p) / 10 for p in passages]

        reranker = error_bars.RememberingReranker(Inner(), {("q", "known"): 0.9})
        assert reranker.score("q", ["aa", "known"]) == [0.2, 0.9]
        assert reranker.score("q", ["b", "aa"]) == [0.1, 0.2]
        assert reranker.score("another q", ["aa"]) == [0.2]
        assert read == [["aa"], ["b"], ["aa"]]

    def test_kept_answers_are_the_index_s_own_and_never_quietly_short(self):
        from sextant.vector_db import retrieval

        index = retrieval.BM25Index(["a", "b", "c"], ["one filter", "a filter", "nothing"])
        kept = error_bars.Answers(index, ["filter"], 2)
        assert kept.search("filter", 2) == index.search("filter", 2)
        assert kept.search("filter", 1) == index.search("filter", 1)
        with pytest.raises(ValueError, match="only the first 2"):
            kept.search("filter", 3)

    def test_the_blend_adds_the_two_ranks(self):
        # Fused order 1, 2, 3; the re-ranker's order is 3, 1, 2.
        assert error_bars.rank_mix_keys([0.5, 0.1, 0.9]) == pytest.approx(
            [1 / 62 + 1 / 61, 1 / 63 + 1 / 62, 1 / 61 + 1 / 63]
        )

    def test_it_measures_the_search_people_use(self, kb, monkeypatch):
        queries = {"q1": "how is process noise tuned", "q2": "assignment problem cubic time"}
        qrels = {"q1": {"kalman": 1.0}, "q2": {"hungarian": 1.0}}
        kept = kb.reranker
        monkeypatch.setattr(kb, "reranker", error_bars.RememberingReranker(kept))
        columns = error_bars.score_set(kb, queries, qrels, practice=False)
        monkeypatch.setattr(kb, "reranker", kept)
        assert set(columns) == {
            *("dense", "lexical", "rrf", "rerank", "rank_mix"),
            *("old_lexical", "old_rrf", "old_rerank"),
        }
        for mode in ("dense", "lexical", "rrf", "rerank"):
            live: dict = {}
            asyncio.run(public_sets.grade_mode(kb, queries, qrels, mode, live))
            assert columns[mode] == pytest.approx(list(live[mode]["ndcg@10"].values()), abs=1e-4)

    def test_a_set_with_no_kept_index_is_refused(self, tmp_path, monkeypatch):
        monkeypatch.setattr(public_sets, "fetch", lambda name, cache: tmp_path)
        with pytest.raises(SystemExit, match="no kept index"):
            error_bars.run("nfcorpus", "test", indexes=tmp_path / "none")


class TestKeepingARunNoPastChoiceRestsOn:
    def _scored(self, **modes):
        return {"set": "arguana", "split": "test", "modes": modes}

    def test_its_questions_and_scores_are_kept_in_one_order(self):
        payload: dict[str, Any] = {"runs": {}}
        dense, full = {"q2": 0.123456, "q1": 1.0}, {"q2": 0.0, "q1": 0.5}
        error_bars.add(payload, self._scored(dense={"ndcg@10": dense}, rerank={"ndcg@10": full}))
        assert error_bars.column(payload, "arguana", "test", "dense") == {"q2": 0.1235, "q1": 1.0}
        assert error_bars.column(payload, "arguana", "test", "rerank") == full

    def test_stages_that_answered_different_questions_are_refused(self):
        scored = self._scored(dense={"ndcg@10": {"q1": 1.0}}, rerank={"ndcg@10": {"q2": 1.0}})
        with pytest.raises(SystemExit, match="different questions"):
            error_bars.add({"runs": {}}, scored)

    def test_the_columns_past_choices_rest_on_are_never_replaced(self):
        scored = {**self._scored(dense={"ndcg@10": {"q1": 1.0}}), "set": "fiqa"}
        with pytest.raises(SystemExit, match="already there"):
            error_bars.add({"runs": {"fiqa/test": {}}}, scored)

    @pytest.mark.parametrize("name", ["arguana", "scidocs"])
    def test_the_kept_scores_are_the_committed_run(self, name):
        for mode in ("dense", "lexical", "rrf", "rerank"):
            scores = error_bars.column(PAYLOAD, name, "test", mode)
            assert len(scores) == public_sets.DRAWN[name]
            want = _committed("public-sets.json", name, mode)
            assert sum(scores.values()) / len(scores) == pytest.approx(want, abs=0.0002)


class TestARunLeavesNothingBehind:
    """In order on purpose: the first does what every eval command does."""

    def test_a_command_points_the_process_at_its_own_library(self, tmp_path):
        settings.setenv("CHROMA_DIR", str(tmp_path / "a-run-s-own"))

    def test_and_the_next_test_does_not_open_it(self):
        assert "a-run-s-own" not in os.environ.get(settings.env_name("CHROMA_DIR"), "")


def test_the_file_is_written_one_list_to_a_line(tmp_path: Path):
    payload = {"a": {"b": [1, 2.5, None], "c": ["x", "y"]}, "d": [{"e": [3]}], "f": []}
    text = compact(payload)
    assert '"b": [ 1, 2.5, null ]' in text and '"e": [ 3 ]' in text
    assert json.loads(text) == payload
