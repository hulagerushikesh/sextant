"""Every table in the draft paper is what the kept files say."""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pytest

from sextant.eval import not_in_documents as absent
from sextant.eval import paper_charts
from sextant.eval import settings_trial as study
from sextant.eval.selftest_settings import SETS, WRITERS

PAPER = (Path(__file__).parent.parent / "learning" / "january-paper.md").read_text()
NAMES = {
    "nfcorpus": "NFCorpus",
    "scifact": "SciFact",
    "fiqa": "FiQA",
    "arguana": "ArguAna",
    "scidocs": "SciDocs",
}
INDEX = {"today": "200-token", "chunk_150": "150-token", "bge_small": "bge-small"}
STAGE = {
    "lexical": "keyword",
    "dense": "meaning",
    "rrf": "fused",
    "rerank": "full",
    "rerank_10": "full, 10 re-read",
    "rank_mix": "blend",
}


@pytest.fixture(scope="module")
def trials() -> dict[str, study.Trial]:
    runs = json.loads(study.KEPT.read_text())["runs"]
    return {name: study.Trial(runs, name) for name in SETS}


def signed(value: float, places: int = 2) -> str:
    return f"{value:+.{places}f}".replace("-", "−")


def test_the_true_scores(trials):
    for i, setting in enumerate(study.SETTINGS):
        index, stage = setting.split("/")
        cells = []
        for t in trials.values():
            score = f"{t.truth[i]:.3f}"
            cells.append(f"**{score}**" if i == int(t.truth.argmax()) else score)
        label = f"{INDEX[index]}, {STAGE[stage]}"
        if setting == study.DEFAULT:
            label += " (default)"
        row = f"| {label} | {' | '.join(cells)} |"
        assert row in PAPER, row


def test_what_choosing_costs(trials):
    for way in ("careful", "greedy"):
        got = [study.trial(trials, f"{w}/full", study.JUDGED)[way] for w in WRITERS]
        cells = []
        for one in got:
            low, high = one["gain_range"]
            cells += [
                f"{one['mean_lost']:.3f}",
                f"{max(one['lost'].values()):.3f}",
                f"{signed(round(one['gain'], 3), 3)} ({signed(low, 3)} to {signed(high, 3)})",
            ]
        row = f"| {way} | {' | '.join(cells)} |".replace("+0.000 (", "0.000 (").replace(
            "−0.000 (", "0.000 ("
        )
        assert row in PAPER, row
    kept = np.mean([t.truth.max() - t.truth[t.default] for t in trials.values()])
    worst = max(t.truth.max() - t.truth[t.default] for t in trials.values())
    row = f"| always the default | {kept:.3f} | {worst:.3f} |"
    assert row in PAPER, row


def test_the_agreement_table(trials):
    for name, t in trials.items():
        cells = [signed(study.agreement(t, who)) for who in t.made]
        row = f"| {NAMES[name]} | {' | '.join(cells)} |"
        assert row in PAPER, row


def test_agreement_knows_the_same_order_from_the_reverse():
    one = study.Trial.__new__(study.Trial)
    one.real = np.array([[0.1, 0.2, 0.3]])
    one.made = {"same": np.array([[1.0, 2.0, 9.0]]), "back": np.array([[3.0, 2.0, 1.0]])}
    assert study.agreement(one, "same") == pytest.approx(1)
    assert study.agreement(one, "back") == pytest.approx(-1)


def test_when_the_answer_is_absent():
    payload = absent.load(absent.KEPT)
    test = absent.runs_of(payload, "test")
    today = absent.table(test, payload["tuned"])["today"]
    for name, shares in today.items():
        cells = []
        for kind in (absent.ANSWERABLE, absent.OFF_TOPIC, absent.NEAR_MISS):
            cells.append(f"{shares[kind]:.1%} of {sum(r[0] == kind for r in test[name])}")
        row = f"| {NAMES[name]} | {' | '.join(cells)} |"
        assert row in PAPER, row


def test_it_is_marked_a_draft_and_links_only_to_files_that_exist():
    assert "**Draft" in PAPER
    here = Path(__file__).parent.parent / "learning"
    for link in re.findall(r"\]\(([^)#]+)\)", PAPER):
        if not link.startswith("http"):
            assert (here / link).exists(), link


def test_the_charts_are_drawn_from_the_kept_scores():
    for name, svg in paper_charts.draw().items():
        kept = (paper_charts.media() / name).read_text(encoding="utf-8")
        assert kept == svg, f"{name}: run python -m sextant.eval.paper_charts --write"
        assert f"../docs/media/{name}" in PAPER, name
