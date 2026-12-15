"""Quality Evidence Reporter v0.1.

Standard-library collector for JUnit XML, the Postman CLI collection-run
summary, and a Python unittest result. It recommends a scoped gate result.
It does not authorize a release.
"""

from __future__ import annotations

import json
import unittest
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


VALIDITY_VALID = "valid"
VALIDITY_MISSING = "missing"
VALIDITY_MALFORMED = "malformed"
VALIDITY_INCONSISTENT = "inconsistent"
VALIDITY_ZERO = "zero_executed"
VALIDITY_DUPLICATE = "duplicate"
VALIDITY_STALE = "stale"
VALIDITY_UNKNOWN_EXIT = "unknown_exit"
VALIDITY_NONZERO_EXIT = "nonzero_exit"
VALIDITY_NO_IDENTITY = "missing_identity"

STATE_PASS = "PASS"
STATE_FAIL = "FAIL"
STATE_NOT_VERIFIED = "NOT_VERIFIED"
STATE_NOT_APPLICABLE = "NOT_APPLICABLE"

METRIC_TEST = "test_execution"
METRIC_REQUEST = "http_request"
METRIC_ASSERTION = "http_assertion"


@dataclass
class SuiteEvidence:
    suite_id: str
    metric_type: str
    execution_id: str | None
    source_report: str
    started_at: str | None
    finished_at: str | None
    exit_code: int | None
    executed: int | None
    passed: int | None
    failed: int | None
    errored: int | None
    skipped: int | None
    validity: str
    limitations: list[str] = field(default_factory=list)
    current: bool = False
    duration_seconds: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def mandatory_state_blocks_recommendation(state: str) -> bool:
    """A mandatory FAIL or NOT_VERIFIED blocks a GO recommendation."""
    return state in {STATE_FAIL, STATE_NOT_VERIFIED}


def _blank(suite_id: str, metric_type: str, source: str, validity: str, limitation: str) -> SuiteEvidence:
    return SuiteEvidence(
        suite_id=suite_id,
        metric_type=metric_type,
        execution_id=None,
        source_report=source,
        started_at=None,
        finished_at=None,
        exit_code=None,
        executed=None,
        passed=None,
        failed=None,
        errored=None,
        skipped=None,
        validity=validity,
        limitations=[limitation],
        current=False,
    )


def _apply_exit(evidence: SuiteEvidence, exit_code: int | None, current: bool, execution_id: str | None) -> SuiteEvidence:
    evidence.exit_code = exit_code
    evidence.current = current
    evidence.execution_id = execution_id
    if execution_id is None or execution_id == "":
        evidence.validity = VALIDITY_NO_IDENTITY
        evidence.limitations.append("The execution id is missing, so this report is not current evidence.")
        evidence.current = False
        return evidence
    if not current:
        evidence.limitations.append("Imported historical evidence. It is not evidence for the current execution.")
        return evidence
    if evidence.validity != VALIDITY_VALID:
        return evidence
    if exit_code is None:
        evidence.validity = VALIDITY_UNKNOWN_EXIT
        evidence.limitations.append("The process exit code was not supplied.")
        return evidence
    if exit_code != 0:
        evidence.validity = VALIDITY_NONZERO_EXIT
        evidence.limitations.append("The process exit code was non-zero.")
    return evidence


def parse_junit_report(
    path: Path,
    *,
    execution_id: str | None,
    exit_code: int | None,
    current: bool,
    seen_keys: set[tuple[str, str]] | None = None,
) -> SuiteEvidence:
    source = path.as_posix()
    if not path.is_file():
        return _blank("junit", METRIC_TEST, source, VALIDITY_MISSING, "The JUnit report file is missing.")
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        evidence = _blank("junit", METRIC_TEST, source, VALIDITY_MALFORMED, f"The XML could not be parsed: {exc}")
        return evidence
    if root.tag != "testsuite":
        return _blank("junit", METRIC_TEST, source, VALIDITY_MALFORMED, "The root element is not testsuite.")
    suite_id = root.attrib.get("name") or "junit"
    try:
        executed = int(root.attrib["tests"])
        failed = int(root.attrib["failures"])
        errored = int(root.attrib["errors"])
        skipped = int(root.attrib["skipped"])
    except (KeyError, ValueError) as exc:
        evidence = _blank(suite_id, METRIC_TEST, source, VALIDITY_MALFORMED, f"A JUnit count is missing or not an integer: {exc}")
        return evidence
    cases = [child for child in list(root) if child.tag == "testcase"]
    case_failed = sum(1 for case in cases if any(child.tag == "failure" for child in list(case)))
    case_errored = sum(1 for case in cases if any(child.tag == "error" for child in list(case)))
    case_skipped = sum(1 for case in cases if any(child.tag == "skipped" for child in list(case)))
    limitations: list[str] = []
    validity = VALIDITY_VALID
    if len(cases) != executed or case_failed != failed or case_errored != errored or case_skipped != skipped:
        validity = VALIDITY_INCONSISTENT
        limitations.append("The testsuite attributes do not match the testcase elements.")
    if failed + errored + skipped > executed:
        validity = VALIDITY_INCONSISTENT
        limitations.append("Failed, errored, and skipped counts exceed executed tests.")
    passed = None
    if validity == VALIDITY_VALID:
        passed = executed - failed - errored - skipped
        if passed < 0:
            validity = VALIDITY_INCONSISTENT
            passed = None
            limitations.append("The passed count would be negative.")
    if validity == VALIDITY_VALID and executed == 0:
        validity = VALIDITY_ZERO
        limitations.append("The report executed zero tests.")
    duration = None
    if "time" in root.attrib:
        try:
            duration = float(root.attrib["time"])
        except ValueError:
            duration = None
    timestamp = root.attrib.get("timestamp")
    key = (suite_id, timestamp or "")
    if seen_keys is not None and key in seen_keys:
        validity = VALIDITY_DUPLICATE
        limitations.append("Another report in this input has the same suite name and timestamp.")
    if seen_keys is not None:
        seen_keys.add(key)
    if "hostname" in root.attrib:
        limitations.append("The JUnit hostname attribute was ignored.")
    limitations.append(
        "This file does not contain a collector execution id or git commit. "
        "Marking it current records the caller's assertion, not file-proven provenance."
    )
    evidence = SuiteEvidence(
        suite_id=suite_id,
        metric_type=METRIC_TEST,
        execution_id=None,
        source_report=source,
        started_at=timestamp,
        finished_at=timestamp,
        exit_code=None,
        executed=executed,
        passed=passed,
        failed=failed,
        errored=errored,
        skipped=skipped,
        validity=validity,
        limitations=limitations,
        current=False,
        duration_seconds=duration,
    )
    return _apply_exit(evidence, exit_code, current, execution_id)


def parse_instrumentation_report(
    path: Path,
    *,
    execution_id: str | None,
    exit_code: int | None,
    current: bool,
) -> SuiteEvidence:
    """Read one Android connected-test XML file.

    Gradle writes a testsuites root. The JVM parser requires testsuite and
    leaves this file malformed, so the two counts are not added together.
    """
    source = path.as_posix()
    suite_id = "android-instrumentation"
    if not path.is_file():
        return _blank(suite_id, METRIC_TEST, source, VALIDITY_MISSING, "The instrumentation report file is missing.")
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        return _blank(suite_id, METRIC_TEST, source, VALIDITY_MALFORMED, f"The XML could not be parsed: {exc}")
    if root.tag != "testsuites":
        return _blank(suite_id, METRIC_TEST, source, VALIDITY_MALFORMED, "The root element is not testsuites.")
    suites = [child for child in list(root) if child.tag == "testsuite"]
    cases = [case for suite in suites for case in list(suite) if case.tag == "testcase"]
    try:
        executed = int(root.attrib["tests"])
        failed = int(root.attrib["failures"])
        errored = int(root.attrib["errors"])
        skipped = int(root.attrib["skipped"])
        suite_executed = sum(int(suite.attrib["tests"]) for suite in suites)
        suite_failed = sum(int(suite.attrib["failures"]) for suite in suites)
        suite_errored = sum(int(suite.attrib["errors"]) for suite in suites)
        suite_skipped = sum(int(suite.attrib["skipped"]) for suite in suites)
    except (KeyError, ValueError) as exc:
        return _blank(suite_id, METRIC_TEST, source, VALIDITY_MALFORMED, f"An instrumentation count is missing or not an integer: {exc}")
    case_failed = sum(1 for case in cases if any(child.tag == "failure" for child in list(case)))
    case_errored = sum(1 for case in cases if any(child.tag == "error" for child in list(case)))
    case_skipped = sum(1 for case in cases if any(child.tag == "skipped" for child in list(case)))
    limitations = [
        "This file is an Android connected-test report. It is not a JVM JUnit report and it is excluded from the kotlin-junit aggregate.",
        "Duration is the sum of the nested testsuite time attributes. The testsuites time attribute is not used.",
        "This file does not contain a collector execution id or git commit. Marking it current records the caller's assertion, not file-proven provenance.",
    ]
    validity = VALIDITY_VALID
    if (
        executed != suite_executed
        or failed != suite_failed
        or errored != suite_errored
        or skipped != suite_skipped
        or len(cases) != executed
        or case_failed != failed
        or case_errored != errored
        or case_skipped != skipped
    ):
        validity = VALIDITY_INCONSISTENT
        limitations.append("The testsuites attributes do not match the nested suites or testcase elements.")
    if failed + errored + skipped > executed:
        validity = VALIDITY_INCONSISTENT
        limitations.append("Failed, errored, and skipped counts exceed executed tests.")
    passed = None
    if validity == VALIDITY_VALID:
        passed = executed - failed - errored - skipped
    if validity == VALIDITY_VALID and executed == 0:
        validity = VALIDITY_ZERO
        limitations.append("The report executed zero tests.")
    duration = 0.0
    for suite in suites:
        try:
            duration += float(suite.attrib["time"])
        except (KeyError, ValueError):
            duration_known = False
            break
    else:
        duration_known = True
    devices = []
    for suite in suites:
        for prop in suite.findall("properties/property"):
            if prop.attrib.get("name") == "device" and prop.attrib.get("value"):
                devices.append(prop.attrib["value"])
    if devices:
        limitations.append("Device property: " + ", ".join(dict.fromkeys(devices)))
    if "hostname" in root.attrib:
        limitations.append("The hostname attribute was ignored.")
    evidence = SuiteEvidence(
        suite_id=suite_id,
        metric_type=METRIC_TEST,
        execution_id=None,
        source_report=source,
        started_at=root.attrib.get("timestamp"),
        finished_at=root.attrib.get("timestamp"),
        exit_code=None,
        executed=executed,
        passed=passed,
        failed=failed,
        errored=errored,
        skipped=skipped,
        validity=validity,
        limitations=limitations,
        current=False,
        duration_seconds=duration if duration_known else None,
    )
    return _apply_exit(evidence, exit_code, current, execution_id)


def parse_junit_paths(
    paths: list[Path],
    *,
    execution_id: str | None,
    exit_code: int | None,
    current: bool,
) -> list[SuiteEvidence]:
    seen_paths: set[str] = set()
    seen_keys: set[tuple[str, str]] = set()
    records: list[SuiteEvidence] = []
    for path in paths:
        key = str(path.resolve()) if path.exists() else path.as_posix()
        if key in seen_paths:
            records.append(
                _blank(path.name, METRIC_TEST, path.as_posix(), VALIDITY_DUPLICATE, "The same report path was supplied twice.")
            )
            continue
        seen_paths.add(key)
        records.append(
            parse_junit_report(
                path,
                execution_id=execution_id,
                exit_code=exit_code,
                current=current,
                seen_keys=seen_keys,
            )
        )
    return records


def _yaml_value(text: str, key: str) -> str | None:
    prefix = key + ":"
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(prefix):
            return stripped[len(prefix) :].strip().strip("'\"")
    return None


def parse_postman_summary(
    path: Path,
    *,
    execution_id: str | None,
    exit_code: int | None,
    current: bool,
    baseline_commit: str | None = None,
) -> list[SuiteEvidence]:
    source = path.as_posix()
    if not path.is_file():
        return [_blank("postman", METRIC_REQUEST, source, VALIDITY_MISSING, "The Postman summary file is missing.")]
    text = path.read_text(encoding="utf-8")
    kind_line = "kind: postman-cli-collection-run-summary"
    if not any(line.strip() == kind_line for line in text.splitlines()):
        return [
            _blank(
                "postman",
                METRIC_REQUEST,
                source,
                VALIDITY_MALFORMED,
                "The file is not a postman-cli-collection-run-summary.",
            )
        ]
    run_id = _yaml_value(text, "runId")
    started = _yaml_value(text, "started")
    completed = _yaml_value(text, "completed")
    request_executed = _section_int(text, "executedRequests", "executed")
    request_errors = _section_int(text, "executedRequests", "errors")
    assertion_executed = _section_int(text, "tests", "executed")
    assertion_failed = _section_int(text, "tests", "failed")
    limitations = [
        "Machine and operating-system fields in the summary were not copied.",
        "This adapter reads the CLI summary counts. It does not read the executions file.",
    ]
    if run_id:
        limitations.append(f"CLI run id {run_id} is a source identity, not the collector execution id.")
    request = _postman_record(
        suite_id="postman-collection",
        metric_type=METRIC_REQUEST,
        source=source,
        run_id=run_id,
        started=started,
        completed=completed,
        executed=request_executed,
        failed=request_errors,
        limitations=limitations + ["Request skip and error-versus-failure split is not in this summary. The errors field is stored as failed."],
    )
    assertion = _postman_record(
        suite_id="postman-collection",
        metric_type=METRIC_ASSERTION,
        source=source,
        run_id=run_id,
        started=started,
        completed=completed,
        executed=assertion_executed,
        failed=assertion_failed,
        limitations=limitations + ["Assertion skip and error counts are not separate fields in this summary."],
    )
    duration_ms = _yaml_value(text, "durationMs")
    duration = None
    if duration_ms is not None:
        try:
            duration = int(duration_ms) / 1000
        except ValueError:
            duration = None
    request.duration_seconds = duration
    assertion.duration_seconds = duration
    if duration is not None:
        request.limitations.append("Duration is the CLI summary durationMs value, shared by the request and assertion metrics.")
        assertion.limitations.append("Duration is the CLI summary durationMs value, shared by the request and assertion metrics.")
    records = [
        _apply_exit(request, exit_code, current, execution_id),
        _apply_exit(assertion, exit_code, current, execution_id),
    ]
    file_commit = _yaml_value(text, "commit")
    dirty = _yaml_value(text, "dirty")
    for record in records:
        if dirty == "true":
            record.limitations.append("The summary recorded a dirty git working tree.")
        if file_commit is None and baseline_commit is None:
            record.limitations.append("The summary has no git commit, and no baseline was supplied, so commit identity was not compared.")
        elif file_commit is None:
            record.limitations.append("The summary has no git commit, so commit identity was not verified from the file.")
        elif baseline_commit is None or file_commit != baseline_commit:
            record.current = False
            if record.validity == VALIDITY_VALID:
                record.validity = VALIDITY_STALE
            record.limitations.append(
                "The summary git commit was not accepted for this baseline. The file was not treated as current evidence."
            )
        else:
            record.limitations.append(
                "The summary git commit matches the requested baseline. The compare is an exact string compare, not a signature. "
                "A match does not prove this file is a fresh execution of the current tree."
            )
    return records


def _section_int(text: str, section: str, key: str) -> int | None:
    lines = text.splitlines()
    in_section = False
    section_indent = None
    for line in lines:
        if line.startswith("  " + section + ":"):
            in_section = True
            section_indent = len(line) - len(line.lstrip(" "))
            continue
        if not in_section:
            continue
        indent = len(line) - len(line.lstrip(" "))
        if line.strip() and section_indent is not None and indent <= section_indent:
            break
        stripped = line.strip()
        prefix = key + ":"
        if stripped.startswith(prefix):
            raw = stripped[len(prefix) :].strip()
            try:
                return int(raw)
            except ValueError:
                return None
    return None


def _postman_record(
    *,
    suite_id: str,
    metric_type: str,
    source: str,
    run_id: str | None,
    started: str | None,
    completed: str | None,
    executed: int | None,
    failed: int | None,
    limitations: list[str],
) -> SuiteEvidence:
    validity = VALIDITY_VALID
    notes = list(limitations)
    if executed is None or failed is None:
        validity = VALIDITY_MALFORMED
        notes.append("A required summary count was missing.")
    passed = None
    if validity == VALIDITY_VALID and executed is not None and failed is not None:
        if failed > executed:
            validity = VALIDITY_INCONSISTENT
            notes.append("The failed count is larger than the executed count.")
        else:
            passed = executed - failed
        if executed == 0:
            validity = VALIDITY_ZERO
            notes.append("The summary executed zero items.")
    return SuiteEvidence(
        suite_id=suite_id,
        metric_type=metric_type,
        execution_id=run_id,
        source_report=source,
        started_at=started,
        finished_at=completed,
        exit_code=None,
        executed=executed,
        passed=passed,
        failed=failed,
        errored=None,
        skipped=None,
        validity=validity,
        limitations=notes,
        current=False,
        duration_seconds=None,
    )


def run_unittest_suite(
    start_directory: Path,
    pattern: str,
    *,
    suite_id: str,
    execution_id: str | None,
    current: bool,
) -> SuiteEvidence:
    if not start_directory.is_dir():
        return _blank(suite_id, METRIC_TEST, start_directory.as_posix(), VALIDITY_MISSING, "The unittest directory is missing.")
    import time

    started = time.perf_counter()
    loader = unittest.TestLoader()
    suite = loader.discover(str(start_directory), pattern=pattern)
    with Path(nul_path()).open("w", encoding="utf-8") as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=0).run(suite)
    executed = result.testsRun
    failed = len(result.failures)
    errored = len(result.errors)
    skipped = len(result.skipped)
    passed = executed - failed - errored - skipped
    validity = VALIDITY_VALID
    limitations = ["Counts come from unittest.TextTestResult for this process."]
    if executed == 0:
        validity = VALIDITY_ZERO
        limitations.append("The loader executed zero tests.")
    exit_code = 0 if result.wasSuccessful() else 1
    duration = time.perf_counter() - started
    evidence = SuiteEvidence(
        suite_id=suite_id,
        metric_type=METRIC_TEST,
        execution_id=None,
        source_report=f"unittest:{start_directory.as_posix()}:{pattern}",
        started_at=None,
        finished_at=None,
        exit_code=None,
        executed=executed,
        passed=passed if validity == VALIDITY_VALID else None,
        failed=failed,
        errored=errored,
        skipped=skipped,
        validity=validity,
        limitations=limitations,
        current=False,
        duration_seconds=duration,
    )
    return _apply_exit(evidence, exit_code, current, execution_id)


def nul_path() -> str:
    return "NUL" if __import__("os").name == "nt" else "/dev/null"


@dataclass
class GateDecision:
    scope: str
    recommendation: str
    states: dict[str, str]
    blocking: list[str]
    statement: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


SCOPE_RULES: dict[str, list[tuple[str, str]]] = {
    "local_implementation": [
        ("kotlin_junit", METRIC_TEST),
        ("database_unittest", METRIC_TEST),
    ],
    "integration_baseline": [
        ("kotlin_junit", METRIC_TEST),
        ("postman_requests", METRIC_REQUEST),
        ("postman_assertions", METRIC_ASSERTION),
        ("database_unittest", METRIC_TEST),
    ],
    "public_publishing": [("publication_review", "manual")],
    "android_release": [("device_run", "manual")],
}

FIXED_NOT_VERIFIED = {"public_publishing": "publication_review", "android_release": "device_run"}


def _evidence_state(records: list[SuiteEvidence], suite_id: str, metric_type: str) -> str:
    matches = [
        record
        for record in records
        if record.current and record.suite_id == suite_id and record.metric_type == metric_type
    ]
    if not matches:
        return STATE_NOT_VERIFIED
    record = matches[-1]
    if record.validity in {VALIDITY_NONZERO_EXIT}:
        return STATE_FAIL
    if record.validity != VALIDITY_VALID:
        return STATE_NOT_VERIFIED
    if record.failed or record.errored:
        return STATE_FAIL
    if record.exit_code != 0:
        return STATE_FAIL
    return STATE_PASS


def aggregate_current_junit(records: list[SuiteEvidence], suite_id: str) -> SuiteEvidence:
    """Sum current JUnit files only when every file is valid. Otherwise keep counts unset."""
    parts = [
        record
        for record in records
        if record.current
        and record.metric_type == METRIC_TEST
        and record.source_report.endswith(".xml")
        and record.suite_id != suite_id
        and not record.suite_id.startswith("android-instrumentation")
    ]
    if not parts:
        return _blank(suite_id, METRIC_TEST, "junit-aggregate", VALIDITY_MISSING, "No current JUnit reports were supplied.")
    if any(record.validity != VALIDITY_VALID for record in parts):
        return _blank(
            suite_id,
            METRIC_TEST,
            "junit-aggregate",
            VALIDITY_INCONSISTENT,
            "At least one JUnit file was not valid, so the files were not added together.",
        )
    evidence = SuiteEvidence(
        suite_id=suite_id,
        metric_type=METRIC_TEST,
        execution_id=parts[0].execution_id,
        source_report="junit-aggregate",
        started_at=parts[0].started_at,
        finished_at=parts[-1].finished_at,
        exit_code=0 if all(record.exit_code == 0 for record in parts) else parts[0].exit_code,
        executed=sum(record.executed or 0 for record in parts),
        passed=sum(record.passed or 0 for record in parts),
        failed=sum(record.failed or 0 for record in parts),
        errored=sum(record.errored or 0 for record in parts),
        skipped=sum(record.skipped or 0 for record in parts),
        validity=VALIDITY_VALID,
        limitations=[
            "Executed count is the sum of JUnit testsuite tests attributes. It is not an API assertion count.",
            "Duration is the sum of suite time attributes when every suite has a numeric time. It is not a wall-clock measurement. A missing time leaves the aggregate duration unknown.",
            "JUnit files do not contain a git commit. Their currency is the caller's assertion.",
        ],
        current=True,
        duration_seconds=(
            sum(record.duration_seconds for record in parts)
            if all(record.duration_seconds is not None for record in parts)
            else None
        ),
    )
    if evidence.executed == 0:
        evidence.validity = VALIDITY_ZERO
    return evidence


def evaluate_scope(
    scope: str,
    records: list[SuiteEvidence],
    *,
    human_approval: bool,
    open_risk_ids: list[str],
    accepted_risk_ids: list[str],
    suite_map: dict[str, str] | None = None,
) -> GateDecision:
    """Return a recommendation. This is not a release authorization."""
    if scope not in SCOPE_RULES:
        raise ValueError(f"Unknown scope: {scope}")
    mapping = suite_map or {}
    states: dict[str, str] = {}
    blocking: list[str] = []
    for criterion, metric in SCOPE_RULES[scope]:
        if scope in FIXED_NOT_VERIFIED and FIXED_NOT_VERIFIED[scope] == criterion:
            states[criterion] = STATE_NOT_VERIFIED
            continue
        suite_id = mapping.get(criterion, criterion)
        states[criterion] = _evidence_state(records, suite_id, metric)
    if scope == "local_implementation":
        states["publication_review"] = STATE_NOT_APPLICABLE
        states["device_run"] = STATE_NOT_APPLICABLE
    for criterion, state in states.items():
        if state == STATE_NOT_APPLICABLE:
            continue
        mandatory = criterion in {name for name, _metric in SCOPE_RULES[scope]}
        if mandatory and mandatory_state_blocks_recommendation(state):
            blocking.append(f"{criterion} is {state}")
    if not human_approval:
        blocking.append("human approval was not recorded")
    missing = sorted(set(open_risk_ids) - set(accepted_risk_ids))
    if missing:
        blocking.append("unresolved risks require explicit acceptance: " + ", ".join(missing))
    recommendation = "NO-GO" if blocking else "GO"
    return GateDecision(
        scope=scope,
        recommendation=recommendation,
        states=states,
        blocking=blocking,
        statement="This is a tool recommendation. It does not authorize a release.",
    )


def render_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def render_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# Quality evidence report",
        "",
        f"Baseline commit: `{payload['baseline_commit']}`",
        f"Execution id: `{payload['execution_id']}`",
        "",
        payload["statement"],
        "",
        "## Suite metrics",
        "",
    ]
    for record in payload["records"]:
        lines.append(
            f"- {record['suite_id']} / {record['metric_type']}: "
            f"validity {record['validity']}, current {record['current']}, "
            f"executed {record['executed']}, passed {record['passed']}, "
            f"failed {record['failed']}, errored {record['errored']}, "
            f"skipped {record['skipped']}, exit {record['exit_code']}"
        )
        for note in record["limitations"]:
            lines.append(f"  - {note}")
    lines.extend(["", "## Gates", ""])
    for decision in payload["gates"]:
        lines.append(f"- {decision['scope']}: {decision['recommendation']}")
        for name, state in decision["states"].items():
            lines.append(f"  - {name}: {state}")
        for block in decision["blocking"]:
            lines.append(f"  - blocking: {block}")
    lines.extend(["", "## Limitations", ""])
    for note in payload["limitations"]:
        lines.append(f"- {note}")
    lines.append("")
    return "\n".join(lines)


def build_report(
    *,
    baseline_commit: str,
    execution_id: str,
    records: list[SuiteEvidence],
    gates: list[GateDecision],
    limitations: list[str],
) -> dict[str, Any]:
    return {
        "baseline_commit": baseline_commit,
        "execution_id": execution_id,
        "statement": "This report records collected evidence. It does not authorize a release.",
        "records": [record.to_dict() for record in records],
        "gates": [gate.to_dict() for gate in gates],
        "limitations": limitations,
    }


def write_report(directory: Path, payload: dict[str, Any]) -> tuple[Path, Path]:
    directory.mkdir(parents=True, exist_ok=True)
    json_path = directory / "quality-report.json"
    markdown_path = directory / "quality-report.md"
    json_path.write_text(render_json(payload), encoding="utf-8")
    markdown_path.write_text(render_markdown(payload), encoding="utf-8")
    return json_path, markdown_path


def _redact_source(evidence: SuiteEvidence, repository: Path) -> None:
    root = repository.resolve().as_posix()
    evidence.source_report = evidence.source_report.replace("\\", "/")
    if root in evidence.source_report:
        evidence.source_report = evidence.source_report.replace(root, "<repo>")


def collect_execution(
    *,
    repository: Path,
    baseline_commit: str,
    execution_id: str,
    junit_dir: Path,
    junit_exit: int,
    postman_summary: Path,
    postman_exit: int,
    database_dir: Path,
    output_dir: Path,
) -> dict[str, Any]:
    junit_paths = sorted(junit_dir.glob("TEST-*.xml"))
    records = parse_junit_paths(junit_paths, execution_id=execution_id, exit_code=junit_exit, current=True)
    records.extend(
        parse_postman_summary(
            postman_summary,
            execution_id=execution_id,
            exit_code=postman_exit,
            current=True,
            baseline_commit=baseline_commit,
        )
    )
    records.append(
        run_unittest_suite(
            database_dir,
            "test_database.py",
            suite_id="database-unittest",
            execution_id=execution_id,
            current=True,
        )
    )
    records.append(aggregate_current_junit(records, "kotlin-junit"))
    for record in records:
        _redact_source(record, repository)
    suite_map = {
        "kotlin_junit": "kotlin-junit",
        "database_unittest": "database-unittest",
        "postman_requests": "postman-collection",
        "postman_assertions": "postman-collection",
    }
    open_risks = ["RISK-005", "RISK-007", "RISK-008", "RISK-012", "RISK-013"]
    gates = [
        evaluate_scope(
            scope,
            records,
            human_approval=False,
            open_risk_ids=open_risks,
            accepted_risk_ids=[],
            suite_map=suite_map,
        )
        for scope in SCOPE_RULES
    ]
    payload = build_report(
        baseline_commit=baseline_commit,
        execution_id=execution_id,
        records=records,
        gates=gates,
        limitations=[
            "Human approval was not recorded, so the recommendation stays NO-GO.",
            "Public publishing and Android device readiness stay NOT_VERIFIED.",
            "JUnit, Postman request, Postman assertion, and database counts are separate metrics.",
            "No code-coverage percentage was measured.",
            "JUnit currency is caller-asserted. A Postman summary is current only when its git commit matches the baseline. This is not cryptographic provenance.",
        ],
    )
    write_report(output_dir / execution_id, payload)
    return payload
