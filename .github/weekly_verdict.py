"""Decide the weekly install test from what each computer did.

    gh api repos/OWNER/REPO/actions/runs/ID/jobs | python .github/weekly_verdict.py

GitHub often has no free Mac, and then cancels the job without starting it.
That is not a broken install, and a test that cries wolf stops being read. So:
an install that failed is a failure, a computer that never started is a
warning, and it is a failure too when Linux or Windows never started, since
those are always available.
"""

from __future__ import annotations

import json
import sys
from typing import Any

ALWAYS_AVAILABLE = ("ubuntu", "windows")


def verdict(jobs: list[dict[str, Any]], itself: str = "verdict") -> tuple[list[str], list[str]]:
    """(what is broken, what was not tested)"""
    broken, untested, passed = [], [], []
    for job in jobs:
        name = job["name"]
        if name == itself:
            continue
        if job["conclusion"] == "success":
            passed.append(name)
        elif not job.get("runner_id"):
            untested.append(name)
        else:
            broken.append(f"{name}: {job['conclusion']}")
    for system in ALWAYS_AVAILABLE:
        if not any(system in name for name in [*passed, *broken]):
            broken.append(f"no {system} computer was tested")
    return broken, untested


def main() -> None:
    broken, untested = verdict(json.load(sys.stdin)["jobs"])
    for name in untested:
        print(f"::warning::not tested, GitHub had no free computer: {name}")
    for problem in broken:
        print(f"::error::{problem}")
    if broken:
        raise SystemExit(1)
    print("a new user's install works today")


if __name__ == "__main__":
    main()
