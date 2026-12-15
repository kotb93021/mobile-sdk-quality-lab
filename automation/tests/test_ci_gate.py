"""Unit checks for the CI quality gate and evidence rejection rules."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ci"))

from quality_gate import evaluate_ci_manifest  # noqa: E402


def _manifest(suites, **overrides):
    base = {
        "execution_id": "ci-exec-1",
        "baseline_commit": "abc123",
        "working_tree_dirty": False,
        "suites": suites,
    }
    base.update(overrides)
    return base


def _ok(suite_id: str, executed: int = 3):
    return {
        "suite_id": suite_id,
        "exit_code": 0,
        "executed": executed,
        "passed": executed,
        "failed": 0,
        "errored": 0,
        "skipped": 0,
    }


@pytest.mark.unit
def _mandatory_ok():
    return [
        _ok("python-pytest", 10),
        _ok("database-unittest", 13),
        _ok("media-fixture-unittest", 9),
        _ok("reporter-unittest", 27),
        _ok("claim-evaluator-unittest", 11),
    ]


def test_ci_gate_passes_when_mandatory_suites_green() -> None:
    gate = evaluate_ci_manifest(_manifest(_mandatory_ok()))
    assert gate.recommendation == "GO"
    assert gate.blocking == []
    assert gate.states["android_device"] == "NOT_VERIFIED"
    assert gate.states["claim-evaluator-unittest"] == "PASS"


@pytest.mark.unit
@pytest.mark.parametrize(
    "mutation,match",
    [
        ({"execution_id": ""}, "execution_id"),
        ({"baseline_commit": ""}, "baseline_commit"),
        ({"suites": [_ok("python-pytest")]}, "database-unittest is missing"),
        (
            {
                "suites": [
                    _ok("python-pytest"),
                    _ok("database-unittest"),
                    _ok("media-fixture-unittest"),
                    _ok("reporter-unittest"),
                ]
            },
            "claim-evaluator-unittest is missing",
        ),
        (
            {
                "suites": [
                    *_mandatory_ok()[:-1],
                    {**_ok("claim-evaluator-unittest"), "executed": 0},
                ]
            },
            "zero tests",
        ),
        (
            {
                "suites": [
                    {**_ok("python-pytest", 10), "exit_code": 1, "failed": 1, "passed": 9},
                    *_mandatory_ok()[1:],
                ]
            },
            "python-pytest failed",
        ),
    ],
    ids=[
        "missing-exec-id",
        "missing-commit",
        "missing-suite",
        "missing-claim-evaluator",
        "zero-exec",
        "nonzero-exit",
    ],
)
def test_ci_gate_rejects_bad_evidence(mutation, match) -> None:
    payload = _manifest(_mandatory_ok())
    if "suites" in mutation:
        payload["suites"] = mutation["suites"]
    else:
        payload.update(mutation)
    gate = evaluate_ci_manifest(payload)
    assert gate.recommendation == "NO-GO"
    assert any(match in item for item in gate.blocking)


@pytest.mark.unit
def test_ci_gate_rejects_commit_mismatch() -> None:
    gate = evaluate_ci_manifest(_manifest(_mandatory_ok()), expected_commit="other")
    assert gate.recommendation == "NO-GO"
    assert any("does not match" in item for item in gate.blocking)


@pytest.mark.unit
def test_ci_gate_rejects_dirty_tree_when_required() -> None:
    gate = evaluate_ci_manifest(
        _manifest(_mandatory_ok(), working_tree_dirty=True),
        require_clean_tree=True,
    )
    assert gate.recommendation == "NO-GO"
    assert any("dirty" in item for item in gate.blocking)


@pytest.mark.unit
def test_pipeline_refuses_nonempty_execution_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import run_local_pipeline as pipeline

    monkeypatch.setattr(pipeline, "ROOT", tmp_path)
    exec_dir = tmp_path / "reports" / "ci" / "reuse-me"
    exec_dir.mkdir(parents=True)
    (exec_dir / "stale.xml").write_text("<testsuite/>", encoding="utf-8")
    monkeypatch.setattr(
        sys,
        "argv",
        ["run_local_pipeline.py", "--execution-id", "reuse-me", "--output-root", str(tmp_path / "reports" / "ci")],
    )
    assert pipeline.main() == 3
