"""The paired comparison: worked by hand where it can be, simulated where not."""

from __future__ import annotations

import json
import sys

import numpy as np
import pytest

from sextant.eval import paired


def _sides(diff) -> tuple[dict[str, float], dict[str, float]]:
    """Two searches whose per-question difference is `diff`."""
    return {f"q{i}": 0.5 for i in range(len(diff))}, {
        f"q{i}": 0.5 + float(d) for i, d in enumerate(diff)
    }


class TestWorkedByHand:
    def test_the_sign_flip_p_of_three_equal_gains_is_a_quarter(self):
        # Eight ways to choose three signs; two (all plus, all minus) are as far out.
        got = paired.compare(*_sides([0.1, 0.1, 0.1]))
        assert got.mean == pytest.approx(0.1)
        assert got.p == pytest.approx(0.25, abs=0.02)

    def test_identical_searches_differ_by_nothing(self):
        got = paired.compare(*_sides([0.0] * 20))
        assert (got.mean, got.low, got.high, got.p) == (0.0, 0.0, 0.0, 1.0)
        assert got.verdict() == paired.SMALL

    def test_holm_steps_down_and_never_decreases(self):
        # 3 x .01, 2 x .03, then 1 x .04 held up at .06.
        assert paired.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
        assert paired.holm([0.9, 0.8]) == [1.0, 1.0]
        assert paired.holm([]) == []

    def test_each_set_counts_once_however_many_questions_it_has(self):
        got = paired.average_gain([_sides([0.2] * 10), _sides([0.0] * 1000)])
        assert got.mean == pytest.approx(0.1)
        assert got.questions == 1010


class TestTheVerdict:
    def test_a_range_inside_a_hundredth_is_small_even_when_it_is_surely_there(self):
        surely = paired.Difference(questions=900, mean=0.005, low=0.004, high=0.006, p=0.0001)
        assert surely.verdict() == paired.SMALL

    def test_a_wide_range_is_real_or_cannot_tell_by_its_p(self):
        wide = paired.Difference(questions=300, mean=0.03, low=0.001, high=0.06, p=0.03)
        assert wide.verdict() == paired.REAL
        assert wide.verdict(p=0.09) == paired.UNKNOWN, "a corrected p must win over its own"

    def test_the_old_limit_is_not_enough_to_call_a_fall(self):
        # A fall of 0.006, past the old 0.005 limit, on 323 questions that vary
        # as reranked against fused search did on NFCorpus.
        rng = np.random.default_rng(1)
        noise = rng.normal(0, 0.093, 323)
        got = paired.compare(*_sides(noise - noise.mean() - 0.006))
        assert got.mean == pytest.approx(-0.006)
        assert got.verdict() == paired.UNKNOWN


class TestItIsCalibrated:
    """Simulated searches, so the truth is known. Skewed, like real differences:
    most questions do not move, and a few move a lot."""

    TRIALS = 400
    QUESTIONS = 120

    def _draw(self, rng, shift: float = 0.0):
        moved = rng.random(self.QUESTIONS) < 0.3
        return moved * rng.normal(0, 0.3, self.QUESTIONS) + shift

    def _all(self, shift: float) -> list[paired.Difference]:
        rng = np.random.default_rng(7)
        return [
            paired.compare(*_sides(self._draw(rng, shift)), draws=1000, seed=trial)
            for trial in range(self.TRIALS)
        ]

    def test_equal_searches_are_called_different_about_one_time_in_twenty(self):
        got = self._all(0.0)
        assert 0.02 <= np.mean([d.p < 0.05 for d in got]) <= 0.08
        assert 0.91 <= np.mean([d.low <= 0 <= d.high for d in got]) <= 0.98

    def test_a_large_gain_is_found(self):
        assert np.mean([d.p < 0.05 for d in self._all(0.06)]) > 0.9


class TestTheRuleForNewExperiments:
    """`learning/error-bars.md`: choose on practice splits, adopt after one test run."""

    def _set(self, mean: float, spread: float, n: int = 300):
        noise = np.random.default_rng(3).normal(0, spread, n)
        return _sides(noise - noise.mean() + mean)

    def test_the_largest_sure_gain_is_chosen(self):
        ideas = {"small": [self._set(0.01, 0.05)], "large": [self._set(0.03, 0.05)]}
        assert paired.choose(ideas) == "large"

    def test_a_gain_that_may_be_nothing_is_not_chosen(self):
        assert paired.choose({"unsure": [self._set(0.005, 0.2)]}) is None
        assert paired.choose({}) is None

    def test_competing_ideas_raise_the_bar(self):
        # Alone it passes (p about .03); beside nine others it no longer does.
        idea = [self._set(0.012, 0.095)]
        assert paired.choose({"it": idea}) == "it"
        others = {f"idle{i}": [self._set(0.0, 0.095)] for i in range(9)}
        assert paired.choose({"it": idea, **others}) is None

    def test_a_real_fall_on_one_set_blocks_it(self):
        sets = {"up": self._set(0.05, 0.05), "down": self._set(-0.015, 0.03)}
        assert paired.objections(sets) == ["down: a real fall of 0.0150"]

    def test_a_large_loss_not_ruled_out_blocks_it(self):
        (reason,) = paired.objections({"wide": self._set(0.0, 0.3)})
        assert reason.startswith("wide: a loss of 0.02 is not ruled out")
        assert paired.objections({"narrow": self._set(0.0, 0.1)}) == []


class TestTheRangeOfOneScore:
    def test_a_count_has_its_exact_range(self):
        # Clopper and Pearson's, as scipy's binomtest(...).proportion_ci gives them.
        assert paired.count_range(8, 10) == pytest.approx((0.443905, 0.974789), abs=1e-6)
        assert paired.count_range(5, 5) == pytest.approx((0.478176, 1.0), abs=1e-6)
        assert paired.count_range(0, 5) == pytest.approx((0.0, 0.521824), abs=1e-6)
        assert paired.count_range(3, 55) == pytest.approx((0.011393, 0.151235), abs=1e-6)

    def test_something_that_is_not_a_count_is_refused(self):
        for hits, total in ((6, 5), (-1, 5), (0, 0)):
            with pytest.raises(ValueError, match="is not a count"):
                paired.count_range(hits, total)

    def test_an_average_has_about_the_textbook_range(self):
        values = list(np.random.default_rng(5).normal(0.4, 0.3, 400))
        low, high = paired.average_range(values)
        half = 1.96 * np.std(values) / 20
        assert (low, high) == pytest.approx(
            (np.mean(values) - half, np.mean(values) + half), abs=0.003
        )
        with pytest.raises(ValueError, match="at least two"):
            paired.average_range([0.5])


class TestWhatIsRefused:
    def test_sides_that_answered_different_questions(self):
        with pytest.raises(ValueError, match="1 only in the old, 2 only in the new"):
            paired.compare({"a": 1.0, "b": 1.0}, {"b": 1.0, "c": 1.0, "d": 1.0})

    def test_a_single_question_and_no_sets(self):
        with pytest.raises(ValueError, match="at least two"):
            paired.compare({"a": 1.0}, {"a": 0.5})
        with pytest.raises(ValueError, match="no sets"):
            paired.average_gain([])


class TestTheCommand:
    def _file(self, path, value: float, split: str = "test"):
        ndcg = {f"q{i}": value for i in range(5)}
        path.write_text(
            json.dumps({"set": "tiny", "split": split, "modes": {"rerank": {"ndcg@10": ndcg}}})
        )
        return str(path)

    def test_it_says_the_difference_its_range_and_the_verdict(self, tmp_path, monkeypatch, capsys):
        old, new = self._file(tmp_path / "a", 0.5), self._file(tmp_path / "b", 0.502)
        monkeypatch.setattr(sys, "argv", ["paired", old, new])
        paired.main()
        out = capsys.readouterr().out
        said, adopt = out.strip().splitlines()
        assert said.startswith("tiny test, 5 questions: +0.0020") and said.endswith(paired.SMALL)
        assert adopt == "adopt? no objection"

    def test_two_splits_are_not_compared(self, tmp_path, monkeypatch):
        old, new = self._file(tmp_path / "a", 0.5), self._file(tmp_path / "b", 0.5, "dev")
        monkeypatch.setattr(sys, "argv", ["paired", old, new])
        with pytest.raises(SystemExit, match="not the same set and split"):
            paired.main()

    def test_a_stage_the_file_does_not_hold_is_named(self):
        with pytest.raises(ValueError, match="no 'dense' in this file: it has rerank"):
            paired.scores({"modes": {"rerank": {}}}, "dense")
