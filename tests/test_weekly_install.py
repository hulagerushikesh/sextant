"""The weekly test of the published install says "broken" only when it is."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _verdict(jobs: list[dict[str, Any]]) -> tuple[list[str], list[str]]:
    spec = importlib.util.spec_from_file_location(
        "weekly_verdict", ROOT / ".github" / "weekly_verdict.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    found: tuple[list[str], list[str]] = module.verdict(jobs)
    return found


def _job(name: str, conclusion: str = "success", runner: int = 7) -> dict[str, Any]:
    return {"name": name, "conclusion": conclusion, "runner_id": runner}


GOOD = [_job("one-line (ubuntu-26.04)"), _job("one-line (windows-2025)")]


def test_a_mac_github_could_not_supply_is_a_warning():
    # What the jobs of 2026-12-25 looked like: cancelled, runner 0.
    broken, untested = _verdict([*GOOD, _job("one-line (macos-15)", "cancelled", 0)])
    assert broken == []
    assert untested == ["one-line (macos-15)"]


@pytest.mark.parametrize("ended", ["failure", "cancelled", "timed_out"])
def test_a_mac_that_ran_and_did_not_pass_is_broken(ended):
    broken, _ = _verdict([*GOOD, _job("one-line (macos-15)", ended)])
    assert broken == [f"one-line (macos-15): {ended}"]


def test_a_run_that_tested_nothing_is_not_a_pass():
    broken, _ = _verdict([_job("one-line (ubuntu-26.04)", "cancelled", 0)])
    assert broken == ["no ubuntu computer was tested", "no windows computer was tested"]


def test_its_own_unfinished_job_is_not_counted():
    assert _verdict([*GOOD, {"name": "verdict", "conclusion": None, "runner_id": 9}]) == ([], [])


def test_the_schedule_tests_what_is_published_and_not_this_checkout():
    text = (ROOT / ".github" / "workflows" / "weekly.yml").read_text()
    assert "schedule:" in text and "- cron:" in text
    assert "releases/latest/download/install.sh" in text
    assert "releases/latest/download/install.ps1" in text
    assert "pip install --quiet sextant-kb\n" in text
    assert "SEXTANT_PACKAGE" not in text and "python -m build" not in text
