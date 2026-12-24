"""The results page is generated, and this is what makes that true.

`docs/RESULTS.md` is the page a visitor judges the project by. A figure typed
into a page like that is written on the day it flatters and not revisited, so
every figure on it comes from a measurement file -- and these tests are the
only reason that sentence stays true after the next re-run.
"""

from __future__ import annotations

import re

import pytest

from sextant import settings
from sextant.eval import error_bars, public_sets, results_page


def _page() -> str:
    root = settings.repo_root()
    assert root is not None
    return (root / results_page.PAGE).read_text()


class TestTheResultsPageMatchesTheMeasurementFiles:
    def test_the_committed_page_is_what_the_files_generate(self):
        assert _page() == results_page.render(), (
            "docs/RESULTS.md is stale: run `python -m sextant.eval.results_page --write`"
        )

    def test_the_check_command_agrees(self, capsys):
        assert results_page.main(["--check"]) == 0
        assert "match" in capsys.readouterr().out

    def test_the_readme_table_is_the_generated_one(self):
        """The first number a visitor sees was two baselines old once."""
        root = settings.repo_root()
        assert root is not None
        readme = (root / results_page.README).read_text()
        assert results_page.with_summary(readme) == readme, (
            "README.md's results table is stale: run "
            "`python -m sextant.eval.results_page --write`"
        )
        between = readme.split(results_page.BLOCK_START)[1].split(results_page.BLOCK_END)[0]
        assert between.strip() == results_page.render_summary()
        assert "%" in between, "the block is empty"

    def test_a_readme_without_the_markers_is_refused(self):
        with pytest.raises(results_page.StaleSource, match="exactly once"):
            results_page.with_summary("# a README nobody marked\n")

    def test_a_changed_baseline_changes_the_page(self, monkeypatch):
        """The test above is vacuous if the page ignores the files."""
        real = results_page._baseline

        def moved(name: str):
            loaded = real(name)
            if name == "baseline.json":
                hits = loaded["per_question"]["rerank"]["hit@1"]
                hits[hits.index(1.0)] = 0.0
                loaded["modes"]["rerank"]["hit@1"] = round(sum(hits) / len(hits), 4)
            return loaded

        monkeypatch.setattr(results_page, "_baseline", moved)
        assert results_page.render() != _page()
        root = settings.repo_root()
        assert root is not None
        readme = (root / results_page.README).read_text()
        assert results_page.with_summary(readme) != readme
        assert results_page.main(["--check"]) == 1

    def test_a_changed_threshold_sweep_changes_the_page(self, monkeypatch):
        real = results_page._baseline

        def moved(name: str):
            loaded = real(name)
            loaded["threshold_sweep"][results_page.FLOOR]["answerable_lost"] += 1
            return loaded

        monkeypatch.setattr(results_page, "_baseline", moved)
        assert results_page.render() != _page()


class TestARejectedIdeaIsOnlyAsGoodAsItsNote:
    def test_there_are_nine_and_each_names_a_note_that_exists(self):
        root = settings.repo_root()
        assert root is not None
        assert len(results_page.REJECTED) == 9
        for row in results_page.REJECTED:
            assert (root / results_page.NOTES / row.note).is_file(), row.note
            assert row.quotes, f"{row.idea} quotes nothing"

    @pytest.mark.parametrize("row", results_page.REJECTED, ids=lambda row: row.note)
    def test_every_figure_in_a_finding_is_in_what_it_quotes(self, row):
        """A finding may reword its note; it may not bring its own numbers."""
        quoted = " ".join(row.quotes + row.retest)
        figures = re.findall(r"\d+(?:\.\d+)?", row.finding)
        assert figures, f"{row.idea} states no figure"
        missing = [figure for figure in figures if figure not in quoted]
        assert not missing, f"{row.idea}: {missing} appear in the finding and in none of its quotes"

    def test_a_note_that_stops_saying_it_stops_the_page(self, monkeypatch):
        first = results_page.REJECTED[0]
        never = ("a sentence this note has never contained",)
        gone = results_page.Rejected(first.idea, first.finding, first.note, never)
        monkeypatch.setattr(results_page, "REJECTED", (gone, *results_page.REJECTED[1:]))
        with pytest.raises(results_page.StaleSource, match="no longer says"):
            results_page.render()
        assert results_page.main(["--check"]) == 1

    def test_the_cost_is_computed_from_the_note_not_typed(self):
        root = settings.repo_root()
        assert root is not None
        text = (root / results_page.NOTES / results_page.COST_NOTE).read_text()
        match = results_page.COST_PATTERN.search(" ".join(text.split()))
        assert match is not None
        per_question = float(match["agent"]) / int(match["runs"])
        assert f"${per_question:.4f}" in _page()

    def test_a_note_that_restates_its_cost_stops_the_page(self, monkeypatch):
        monkeypatch.setattr(results_page, "COST_PATTERN", re.compile(r"never matches \d+"))
        with pytest.raises(results_page.StaleSource, match="run cost"):
            results_page.render()


class TestThePageSaysWhereItCameFrom:
    def test_it_is_refused_outside_a_checkout(self, monkeypatch):
        """In a wheel the notes are absent; half a page is worse than none."""
        monkeypatch.setattr(settings, "repo_root", lambda: None)
        with pytest.raises(results_page.StaleSource, match="checkout"):
            results_page.render()
        assert results_page.main([]) == 1


class TestTheFirstScreenSaysWhereItLoses:
    """Milestone 28's rule: a loss to a plain baseline is said in the first screen."""

    def test_it_comes_before_everything_else(self):
        page = _page()
        assert page.index("## Where it loses to a plain baseline") < page.index(
            "## How good is it"
        )
        first_screen = "\n".join(page.splitlines()[:30])
        for line in results_page.public_losses():
            assert line in first_screen

    def test_the_known_losses_are_said(self):
        losses = "\n".join(results_page.public_losses())
        # ArguAna and SciDocs joined on 2026-12-24.
        assert (
            "**Its keyword search loses to plain BM25 (the BEIR paper's)**: "
            "NFCorpus 0.320 against 0.325 (too close to call); "
            "FiQA 0.232 against 0.236 (too close to call); "
            "SciDocs 0.140 against 0.158."
        ) in losses
        assert "below meaning search alone**: FiQA 0.358 against 0.373" in losses
        assert (
            "below the fused search**: SciFact 0.699 against 0.718 (too close to call); "
            "ArguAna 0.488 against 0.565; SciDocs 0.171 against 0.190."
        ) in losses

    def test_a_new_loss_in_the_measurement_appears(self, monkeypatch):
        real = results_page._measurement

        def worse(name: str):
            loaded = real(name)
            if name == "public-sets.json":
                loaded["sets"]["scifact"]["modes"]["rerank"]["ndcg@10"] = 0.5
            if name == "error-bars.json":
                scores = loaded["runs"]["scifact/test"]["ndcg@10"]
                average = sum(scores["rerank"]) / len(scores["rerank"])
                scores["rerank"] = [s * 0.5 / average for s in scores["rerank"]]
            return loaded

        monkeypatch.setattr(results_page, "_measurement", worse)
        losses = "\n".join(results_page.public_losses())
        assert "**The full search loses to the paper's BM25 + re-reading baseline**" in losses
        assert "SciFact 0.500 against 0.688." in losses, "a loss this large is not a close call"
        assert results_page.render() != _page()

    def test_the_readme_says_where_the_last_step_makes_it_worse(self, monkeypatch):
        said = "On ArguAna and SciDocs its last step, the re-reading, clearly makes the results"
        assert said in results_page.render_summary()
        assert "SciFact" not in results_page._last_step_costs(), "a loss too close to call"
        every = {(m, n) for m, *_ in results_page.STEPS for n in results_page.PUBLIC_SETS}
        monkeypatch.setattr(results_page, "_unsure_steps", lambda: every)
        assert results_page._last_step_costs() == ""

    def test_no_loss_is_said_as_none(self, monkeypatch):
        monkeypatch.setattr(results_page, "public_losses", lambda: [])
        assert "- Nowhere" in "\n".join(results_page._first_screen())

    def test_figures_round_as_the_notes_do(self):
        assert results_page._three(0.3635) == "0.364"
        assert results_page._three(0.31594) == "0.316"


class TestAStrangerCanReproduceOneSet:
    def test_the_page_gives_the_one_command_for_a_set_it_can_fetch(self):
        command = f"python -m sextant.eval.public_sets --set {results_page.REPRODUCE_SET} --check"
        assert command in _page()
        assert results_page.REPRODUCE_SET in public_sets.ARCHIVES


class TestEveryScoreCarriesItsRange:
    """D1 of the January plan: no score in a table without its error range."""

    def test_no_score_in_the_quality_tables_stands_alone(self):
        page = _page()
        tables = page[page.index("## How good is it") : page.index("Published, same measure")]
        rows = [line for line in tables.splitlines() if re.search(r"\| 0\.\d{3}", line)]
        assert len(rows) == 2 * len(results_page.MODES) + len(results_page.PUBLIC_SETS)
        for row in rows:
            scores = re.findall(r"\| (0\.\d{3}|1\.000)", row)
            ranges = re.findall(r"\| (0\.\d{3}|1\.000) \((\d\.\d\d)–(\d\.\d\d)\)", row)
            assert len(ranges) == len(scores) >= 4, row
            for score, low, high in ranges:
                assert float(low) - 0.005 <= float(score) <= float(high) + 0.005, row

    def test_a_set_asked_only_some_of_its_questions_says_so(self):
        page = _page()
        for name, size in public_sets.DRAWN.items():
            run = results_page._public()[0][name]
            row = f"| {results_page.SET_NAMES[name]} | {run['stored']['documents']:,} | "
            assert f"{row}{size} of {run['drawn_from']:,} |" in page
            assert run["drawn_from"] > size

    def test_scores_from_another_run_are_refused(self, monkeypatch):
        real = results_page._baseline

        def mixed(name: str):
            loaded = real(name)
            loaded["modes"]["rerank"]["mrr"] -= 0.01
            return loaded

        monkeypatch.setattr(results_page, "_baseline", mixed)
        with pytest.raises(results_page.StaleSource, match="belong to another run"):
            results_page.render()

    def test_public_scores_from_another_run_are_refused(self, monkeypatch):
        real = results_page._measurement

        def mixed(name: str):
            loaded = real(name)
            if name == "public-sets.json":
                loaded["sets"]["fiqa"]["modes"]["dense"]["ndcg@10"] += 0.01
            return loaded

        monkeypatch.setattr(results_page, "_measurement", mixed)
        with pytest.raises(results_page.StaleSource, match="fiqa dense"):
            results_page.render()

    def test_a_lead_inside_the_range_is_not_claimed_as_clear(self, monkeypatch):
        both = ["nfcorpus", "scifact"]
        for clear, said in (
            (both, "on NFCorpus and SciFact, by more than the error range"),
            ([], "on NFCorpus and SciFact, though never by more than the error range"),
            (["scifact"], "but by more than the error range only on SciFact"),
        ):
            monkeypatch.setattr(results_page, "_ahead_of_bm25_ce", lambda c=clear: (both, c))
            assert said in results_page._lead()
        monkeypatch.setattr(results_page, "_ahead_of_bm25_ce", lambda: ([], []))
        assert results_page._lead() == "on none of them"


class TestThePageSaysHowSureEachChoiceIs:
    def test_every_checked_choice_is_a_row_with_its_verdict(self):
        page = _page()
        rows = error_bars.check(error_bars.load())
        for row in rows:
            high = results_page._signed(row.difference.high)
            assert f" to {high}) | {error_bars.meaning(row)} |" in page

    def test_one_search_has_one_figure_on_the_whole_page(self):
        """The re-check scores to four places per question, the committed run to
        four in all; SciFact's keyword score rounded to 0.667 here and 0.668 above."""
        runs, _ = results_page._public()
        names = {label: name for name, label in results_page.SET_NAMES.items()}
        stages = {"keyword search alone": "lexical", "the full search": "rerank"}
        rows = [
            [cell.strip() for cell in line.split("|")[1:-1]]
            for line in _page().splitlines()
            if line.startswith("| Matching words by their stem")
        ]
        assert len(rows) == 6
        for _, measured, label, _, after, *_ in rows:
            committed = results_page._score(runs[names[label]], stages[measured])
            assert after == results_page._three(committed)

    def test_changes_are_written_with_one_kind_of_minus(self):
        assert results_page._signed(0.0203) == "+0.020"
        assert results_page._signed(-0.0015) == "−0.002"
        assert results_page._signed(-0.00004) == results_page._signed(0.0) == "0.000"
        assert not re.search(r"\(-0\.|\| -0\.", _page())

    def test_a_stage_is_called_a_gain_only_where_it_is_one(self, monkeypatch):
        assert "fusing keyword with meaning search is a real gain" in results_page._steps_said()
        sets = results_page.PUBLIC_SETS
        every = {(mode, name) for mode, *_ in results_page.STEPS for name in sets}
        monkeypatch.setattr(results_page, "_unsure_steps", lambda: every)
        assert results_page._steps_said().count("on none of the five sets") == 2

    def test_the_count_in_words_is_the_count(self):
        words = {3: "three", 4: "four", 5: "five", 6: "six"}
        assert words[len(results_page.PUBLIC_SETS)] == results_page.HOW_MANY
        assert results_page._where(list(results_page.PUBLIC_SETS)) == "all five sets"
        assert results_page._where(["fiqa"]) == "FiQA"
        assert results_page._where(["nfcorpus", "fiqa", "scidocs"]) == "NFCorpus, FiQA and SciDocs"

    def test_a_shipped_change_not_shown_to_be_a_gain_is_named(self):
        """The rule: it stays, and the page says so."""
        unproven = [
            r
            for r in error_bars.check(error_bars.load())
            if r.decision.adopted and error_bars.meaning(r) != "real gain"
        ]
        page = _page()
        assert ("**Shipped, and not shown to be a gain:**" in page) == bool(unproven)
        for row in unproven:
            assert f"- {row.decision.name}, measured on {row.decision.compared}: " in page
