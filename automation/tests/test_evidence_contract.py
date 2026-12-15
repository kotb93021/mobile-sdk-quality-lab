"""Evidence collection through the existing Quality Evidence Reporter contract."""

from __future__ import annotations

from pathlib import Path

import pytest

from quality_automation.evidence import (
    EXPECTED_SUITE_ID,
    collect_pytest_junit,
    reject_zero_execution,
    unwrap_pytest_junit,
)


def _write_junit(
    path: Path,
    *,
    tests: int,
    failures: int = 0,
    errors: int = 0,
    skipped: int = 0,
    name: str = EXPECTED_SUITE_ID,
    mismatch_cases: bool = False,
) -> None:
    cases = []
    remaining = tests
    for index in range(failures):
        cases.append(
            f'<testcase classname="demo" name="fail-{index}" time="0.01">'
            f'<failure message="boom">boom</failure></testcase>'
        )
        remaining -= 1
    for index in range(errors):
        cases.append(
            f'<testcase classname="demo" name="error-{index}" time="0.01">'
            f'<error message="err">err</error></testcase>'
        )
        remaining -= 1
    for index in range(skipped):
        cases.append(
            f'<testcase classname="demo" name="skip-{index}" time="0.0">'
            f"<skipped /></testcase>"
        )
        remaining -= 1
    for index in range(max(0, remaining)):
        cases.append(f'<testcase classname="demo" name="pass-{index}" time="0.01" />')
    if mismatch_cases:
        # Attribute says 2 tests but only one case element.
        xml = (
            f'<testsuite name="{name}" tests="2" failures="0" errors="0" skipped="0" time="0.10">'
            f'<testcase classname="demo" name="only" time="0.01" />'
            f"</testsuite>"
        )
    else:
        xml = (
            f'<testsuite name="{name}" tests="{tests}" failures="{failures}" '
            f'errors="{errors}" skipped="{skipped}" time="0.10">'
            + "".join(cases)
            + "</testsuite>"
        )
    path.write_text(xml, encoding="utf-8")


@pytest.mark.unit
def test_collect_valid_pytest_junit(tmp_path: Path) -> None:
    report = tmp_path / "pytest-report.xml"
    _write_junit(report, tests=3)
    evidence = collect_pytest_junit(report, execution_id="py-exec-1", exit_code=0, current=True)
    assert evidence.suite_id == EXPECTED_SUITE_ID
    assert evidence.validity == "valid"
    assert evidence.executed == 3
    assert evidence.passed == 3
    assert evidence.failed == 0
    assert evidence.exit_code == 0
    assert evidence.current is True
    assert any("caller-asserted" in note for note in evidence.limitations)
    assert any("Raw report path:" in note for note in evidence.limitations)
    reject_zero_execution(evidence)


@pytest.mark.unit
def test_collect_unwraps_pytest_testsuites_root(tmp_path: Path) -> None:
    wrapped = tmp_path / "wrapped.xml"
    inner = (
        f'<testsuite name="{EXPECTED_SUITE_ID}" tests="1" failures="0" '
        f'errors="0" skipped="0" time="0.01">'
        f'<testcase classname="demo" name="pass-0" time="0.01" />'
        f"</testsuite>"
    )
    wrapped.write_text(f"<testsuites>{inner}</testsuites>", encoding="utf-8")
    raw_before = wrapped.read_bytes()
    evidence = collect_pytest_junit(wrapped, execution_id="py-exec-wrap", exit_code=0, current=True)
    assert evidence.validity == "valid"
    assert evidence.executed == 1
    derived = tmp_path / "wrapped-unwrapped.xml"
    assert derived.is_file()
    assert wrapped.read_bytes() == raw_before
    assert any("Derived report path" in note for note in evidence.limitations)


@pytest.mark.unit
def test_failed_errored_skipped_counts(tmp_path: Path) -> None:
    report = tmp_path / "mixed.xml"
    _write_junit(report, tests=4, failures=1, errors=1, skipped=1)
    evidence = collect_pytest_junit(report, execution_id="py-mixed", exit_code=1, current=True)
    assert evidence.validity == "nonzero_exit"
    assert evidence.executed == 4
    assert evidence.failed == 1
    assert evidence.errored == 1
    assert evidence.skipped == 1
    assert evidence.passed == 1


@pytest.mark.unit
def test_zero_execution_is_rejected(tmp_path: Path) -> None:
    report = tmp_path / "empty.xml"
    _write_junit(report, tests=0)
    evidence = collect_pytest_junit(report, execution_id="py-exec-0", exit_code=0, current=True)
    assert evidence.validity == "zero_executed"
    with pytest.raises(AssertionError, match="zero"):
        reject_zero_execution(evidence)


@pytest.mark.unit
def test_missing_report_is_not_current_pass(tmp_path: Path) -> None:
    missing = tmp_path / "absent.xml"
    evidence = collect_pytest_junit(missing, execution_id="py-exec-missing", exit_code=0, current=True)
    assert evidence.validity == "missing"
    with pytest.raises(AssertionError, match="not usable"):
        reject_zero_execution(evidence)


@pytest.mark.unit
def test_malformed_xml_is_classified(tmp_path: Path) -> None:
    report = tmp_path / "bad.xml"
    report.write_text("<not-closed", encoding="utf-8")
    evidence = collect_pytest_junit(report, execution_id="py-bad", exit_code=0, current=True)
    assert evidence.validity == "malformed"
    with pytest.raises(AssertionError, match="not usable"):
        reject_zero_execution(evidence)


@pytest.mark.unit
def test_inconsistent_counts_are_classified(tmp_path: Path) -> None:
    report = tmp_path / "inconsistent.xml"
    _write_junit(report, tests=2, mismatch_cases=True)
    evidence = collect_pytest_junit(report, execution_id="py-inconsistent", exit_code=0, current=True)
    assert evidence.validity == "inconsistent"
    with pytest.raises(AssertionError, match="not usable"):
        reject_zero_execution(evidence)


@pytest.mark.unit
def test_multiple_suites_are_malformed_not_crashing(tmp_path: Path) -> None:
    report = tmp_path / "multi.xml"
    suite = (
        f'<testsuite name="{EXPECTED_SUITE_ID}" tests="1" failures="0" '
        f'errors="0" skipped="0"><testcase name="a" time="0.01" /></testsuite>'
    )
    report.write_text(f"<testsuites>{suite}{suite}</testsuites>", encoding="utf-8")
    assert unwrap_pytest_junit(report) == report
    evidence = collect_pytest_junit(report, execution_id="py-multi", exit_code=0, current=True)
    assert evidence.validity == "malformed"
    assert not (tmp_path / "multi-unwrapped.xml").exists()


@pytest.mark.unit
def test_nonzero_exit_marks_non_valid_exit(tmp_path: Path) -> None:
    report = tmp_path / "failed.xml"
    _write_junit(report, tests=2, failures=1)
    evidence = collect_pytest_junit(report, execution_id="py-exec-fail", exit_code=1, current=True)
    assert evidence.failed == 1
    assert evidence.validity == "nonzero_exit"


@pytest.mark.unit
def test_execution_id_required(tmp_path: Path) -> None:
    report = tmp_path / "pytest-report.xml"
    _write_junit(report, tests=1)
    with pytest.raises(ValueError, match="execution_id"):
        collect_pytest_junit(report, execution_id="", exit_code=0)
