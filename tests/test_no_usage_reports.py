"""sextant says it uploads nothing, so the libraries it runs must not either.

ONNX Runtime reports to Microsoft unless a switch is set before it loads. It
keeps a device number and a queue of reports in the home folder, so an empty
home folder after a model has run is the evidence that nothing was recorded.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# A real session on a real model, through the one function that makes them.
RUN_A_MODEL = """
import sys, time
from pathlib import Path
from sextant.vector_db.onnx_models import _session
_session(Path(sys.argv[1]))
time.sleep(2)
"""


def _environment(home: Path, **extra: str) -> dict[str, str]:
    kept = {k: v for k, v in os.environ.items() if "TELEMETRY" not in k}
    return {**kept, "HOME": str(home), "USERPROFILE": str(home), "PYTHONPATH": str(ROOT), **extra}


def _model() -> Path:
    from sextant.vector_db.onnx_models import ONNX_FILE, RERANKER_REPOS, _fetch
    from sextant.vector_db.retrieval import RERANK_MODEL

    return Path(_fetch(RERANKER_REPOS[RERANK_MODEL], ONNX_FILE))


def test_running_a_model_leaves_no_usage_report_behind(tmp_path):
    done = subprocess.run(
        [sys.executable, "-c", RUN_A_MODEL, str(_model())],
        env=_environment(tmp_path),
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert done.returncode == 0, done.stderr
    left = [str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*") if "onnxruntime" in p.name]
    assert left == []


@pytest.mark.parametrize("given", [{}, {"ORT_DISABLE_TELEMETRY": "0"}])
def test_the_switch_is_set_before_the_library_can_load(tmp_path, given):
    """By the package itself, so every command and child process has it."""
    code = (
        "import os, sys, sextant\n"
        "assert 'onnxruntime' not in sys.modules\n"
        "print(os.environ['ORT_DISABLE_TELEMETRY'], os.environ['ANONYMIZED_TELEMETRY'])"
    )
    done = subprocess.run(
        [sys.executable, "-c", code],
        env=_environment(tmp_path, **given),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert done.stdout.split() == ["1", "False"], done.stderr
