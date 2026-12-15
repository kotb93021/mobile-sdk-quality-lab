#!/usr/bin/env python3
"""Local CI-shaped pipeline for the Mobile SDK Quality Lab.

Runs mandatory Python suites with unique evidence directories, writes an
execution manifest, and evaluates the CI quality gate. Nonzero child exits
propagate. This is local verification, not a GitHub-hosted run.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "ci") not in sys.path:
    sys.path.insert(0, str(ROOT / "ci"))
if str(ROOT / "automation") not in sys.path:
    sys.path.insert(0, str(ROOT / "automation"))

from execution_manifest import (  # noqa: E402
    ExecutionManifest,
    SuiteRunRecord,
    sha256_file,
    utc_now,
    write_manifest,
)
from quality_gate import evaluate_ci_manifest  # noqa: E402


def _python() -> str:
    venv = ROOT / ".venv" / "Scripts" / "python.exe"
    if venv.is_file():
        return str(venv)
    venv_unix = ROOT / ".venv" / "bin" / "python"
    if venv_unix.is_file():
        return str(venv_unix)
    return sys.executable


def _git_commit() -> str:
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else "UNKNOWN"


def _git_dirty() -> bool:
    result = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return bool(result.stdout.strip()) if result.returncode == 0 else True


def _junit_counts(
    path: Path,
    *,
    execution_id: str,
    exit_code: int,
) -> tuple[int | None, int | None, int | None, int | None, int | None, list[str]]:
    """Count tests using the Quality Evidence Reporter contract when possible.

    Returns executed/passed/failed/errored/skipped plus limitation notes.
    Malformed or inconsistent XML yields unset counts so the CI gate cannot PASS.
    """
    limitations: list[str] = []
    if not path.is_file():
        limitations.append("JUnit report file is missing.")
        return None, None, None, None, None, limitations
    try:
        sys.path.insert(0, str(ROOT / "automation"))
        from quality_automation.evidence import collect_pytest_junit

        evidence = collect_pytest_junit(
            path,
            execution_id=execution_id,
            exit_code=exit_code,
            current=True,
        )
        limitations.extend(evidence.limitations)
        if evidence.validity not in {"valid", "nonzero_exit"}:
            limitations.append(f"Reporter validity={evidence.validity}; counts are not accepted as PASS evidence.")
            return None, None, None, None, None, limitations
        return (
            evidence.executed,
            evidence.passed,
            evidence.failed,
            evidence.errored,
            evidence.skipped,
            limitations,
        )
    except Exception as exc:  # noqa: BLE001 - fall back to structural parse notes
        limitations.append(f"Reporter parse failed: {exc}")
        return None, None, None, None, None, limitations


def _report_ref(path: Path) -> str | None:
    """Prefer a repo-relative path; fall back to absolute when output-root is external."""
    if not path.exists():
        return None
    try:
        return str(path.relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def _run(command: list[str], *, cwd: Path, env: dict[str, str] | None = None) -> tuple[int, str, str]:
    started = utc_now()
    completed = subprocess.run(
        command,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    finished = utc_now()
    return completed.returncode, started, finished


def main() -> int:
    parser = argparse.ArgumentParser(description="Local CI-shaped quality pipeline")
    parser.add_argument("--execution-id", required=True)
    parser.add_argument("--skip-browser", action="store_true")
    parser.add_argument("--output-root", default=str(ROOT / "reports" / "ci"))
    parser.add_argument(
        "--allow-existing-output",
        action="store_true",
        help="Permit writing into a non-empty execution directory (discouraged).",
    )
    args = parser.parse_args()

    out = Path(args.output_root) / args.execution_id
    if out.exists() and any(out.iterdir()) and not args.allow_existing_output:
        print(
            f"REFUSING to reuse non-empty execution directory: {out}. "
            "Choose a new --execution-id or pass --allow-existing-output."
        )
        return 3
    out.mkdir(parents=True, exist_ok=True)
    py = _python()
    env = os.environ.copy()
    # Preserve a caller-provided browser cache (e.g. shared install); default to repo-local.
    env.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(ROOT / ".playwright-browsers"))
    env["PYTHONUTF8"] = "1"

    suites: list[SuiteRunRecord] = []
    blocking_exit = 0
    dirty = _git_dirty()
    commit = _git_commit()
    provenance = "local_working_tree" if dirty else "clean_commit"

    # 1) Full Pytest framework (includes Chromium e2e unless skipped via marker expression)
    junit = out / "pytest-report.xml"
    pytest_cmd = [
        py,
        "-m",
        "pytest",
        "-q",
        f"--junitxml={junit}",
    ]
    if args.skip_browser:
        pytest_cmd.extend(["-m", "not e2e"])
    code, started, finished = _run(pytest_cmd, cwd=ROOT / "automation", env=env)
    executed, passed, failed, errored, skipped, junit_notes = _junit_counts(
        junit,
        execution_id=args.execution_id,
        exit_code=code,
    )
    if code != 0:
        blocking_exit = code
    if executed == 0 or executed is None:
        blocking_exit = blocking_exit or 2
    suites.append(
        SuiteRunRecord(
            suite_id="python-pytest",
            command=pytest_cmd,
            exit_code=code,
            executed=executed,
            passed=passed,
            failed=failed,
            errored=errored,
            skipped=skipped,
            report_path=_report_ref(junit),
            report_sha256=sha256_file(junit) if junit.exists() else None,
            started_at=started,
            finished_at=finished,
            limitations=[
                "Includes discovered automation/tests nodes for this selection.",
                "Commit identity is git-derived metadata, not tamper-proof provenance.",
                *junit_notes,
            ],
        )
    )

    def unittest_suite(suite_id: str, cwd: Path, module: str) -> None:
        nonlocal blocking_exit
        summary_path = out / f"{suite_id}.json"
        cmd = [py, "-m", "unittest", module, "-q"]
        started = utc_now()
        result = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, check=False)
        finished = utc_now()
        if result.returncode != 0:
            blocking_exit = result.returncode
        executed_count = None
        for stream in (result.stderr, result.stdout):
            for line in stream.splitlines():
                if line.startswith("Ran "):
                    parts = line.split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        executed_count = int(parts[1])
        if executed_count == 0:
            blocking_exit = blocking_exit or 2
        summary = {
            "suite_id": suite_id,
            "exit_code": result.returncode,
            "executed": executed_count,
            "passed": executed_count if result.returncode == 0 and executed_count is not None else None,
            "failed": 0 if result.returncode == 0 else 1,
            "errored": 0,
            "skipped": 0,
        }
        summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        suites.append(
            SuiteRunRecord(
                suite_id=suite_id,
                command=cmd,
                exit_code=result.returncode,
                executed=executed_count,
                passed=summary["passed"],
                failed=summary["failed"],
                errored=0,
                skipped=0,
                report_path=_report_ref(summary_path),
                report_sha256=sha256_file(summary_path),
                started_at=started,
                finished_at=finished,
                limitations=["Unittest summary JSON; not a JUnit XML document."],
            )
        )

    unittest_suite("database-unittest", ROOT / "api-quality-lab", "test_database.py")
    unittest_suite("media-fixture-unittest", ROOT / "api-quality-lab", "test_media_fixture.py")
    unittest_suite(
        "reporter-unittest",
        ROOT / "engineering-labs" / "quality-evidence-reporter",
        "test_reporter.py",
    )
    unittest_suite(
        "claim-evaluator-unittest",
        ROOT / "engineering-labs" / "ai-claim-evaluator",
        "test_evaluator.py",
    )

    manifest = ExecutionManifest(
        schema="mobile-sdk-quality-lab.execution-manifest.v1",
        provenance_kind=provenance,
        baseline_commit=commit,
        working_tree_dirty=dirty,
        execution_id=args.execution_id,
        workflow="local-pipeline",
        job="aggregate",
        run_attempt="1",
        suites=suites,
        gate_recommendation="PENDING",
        gate_blocking=[],
        limitations=[
            "This run is local Windows verification, not a GitHub-hosted Actions execution.",
            "Android device and publication scopes stay NOT_VERIFIED.",
            "JUnit XML does not itself prove commit identity; baseline_commit is git-derived metadata.",
            "CI gate scopes suite outcomes for ci_verification only; it does not replace reporter release scopes.",
            f"working_tree_dirty={dirty}",
        ],
    )
    gate = evaluate_ci_manifest(manifest.to_dict())
    manifest.gate_recommendation = gate.recommendation
    manifest.gate_blocking = list(gate.blocking)
    manifest_path = write_manifest(out / "execution-manifest.json", manifest)
    gate_path = out / "ci-gate.json"
    gate_path.write_text(json.dumps(gate.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(f"MANIFEST {manifest_path}")
    print(f"GATE {gate.recommendation}")
    for item in gate.blocking:
        print(f"BLOCKING {item}")
    if gate.recommendation != "GO":
        return blocking_exit or 1
    return blocking_exit


if __name__ == "__main__":
    raise SystemExit(main())
