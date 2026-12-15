"""Thin adapter over the existing Quality Evidence Reporter JUnit contract.

Pytest 9 writes a ``testsuites`` root. The reporter's ``parse_junit_report``
requires a ``testsuite`` root. This module unwraps a single owned suite into a
sibling derived XML file and keeps the raw report untouched.

Currency and git provenance are caller-asserted, never invented from XML.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from .paths import ensure_reporter_on_path

EXPECTED_SUITE_ID = "python-pytest"


def unwrap_pytest_junit(report_path: Path) -> Path:
    """Return a path whose root element is ``testsuite`` when unwrap is safe.

    - Raw ``testsuite`` root: returns the original path (no derived file).
    - ``testsuites`` with exactly one ``testsuite``: writes ``*-unwrapped.xml``.
    - Multiple/zero suites or other roots: returns the original path so the
      reporter can classify the file as malformed without inventing counts.
    """
    path = Path(report_path)
    if not path.is_file():
        return path
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        return path
    if root.tag == "testsuite":
        return path
    if root.tag != "testsuites":
        return path
    suites = [child for child in list(root) if child.tag == "testsuite"]
    if len(suites) != 1:
        return path
    unwrapped = path.with_name(path.stem + "-unwrapped.xml")
    ET.ElementTree(suites[0]).write(unwrapped, encoding="utf-8", xml_declaration=True)
    return unwrapped


def collect_pytest_junit(
    report_path: Path,
    *,
    execution_id: str,
    exit_code: int,
    current: bool = True,
) -> Any:
    """Parse one Pytest JUnit XML file through the supported reporter API.

    The raw report path is preserved. When unwrap produces a sibling file, that
    derived path is what the reporter reads. Execution currency is the caller's
    assertion via ``current``, ``execution_id``, and ``exit_code``.
    """
    ensure_reporter_on_path()
    from reporter import parse_junit_report

    if not execution_id:
        raise ValueError("execution_id is required for current evidence.")
    raw_path = Path(report_path)
    usable = unwrap_pytest_junit(raw_path)
    evidence = parse_junit_report(
        usable,
        execution_id=execution_id,
        exit_code=exit_code,
        current=current,
    )
    evidence.limitations.append(
        "Execution currency and exit code are caller-asserted; JUnit XML has no git commit."
    )
    evidence.limitations.append(f"Raw report path: {raw_path.as_posix()}")
    if usable.resolve() != raw_path.resolve():
        evidence.limitations.append(
            f"Derived report path (unwrapped testsuite root): {usable.as_posix()}"
        )
    else:
        evidence.limitations.append(
            "No derived unwrap file was written; reporter read the raw path."
        )
    if evidence.suite_id != EXPECTED_SUITE_ID and evidence.validity == "valid":
        evidence.limitations.append(
            f"Expected suite name {EXPECTED_SUITE_ID!r}; observed {evidence.suite_id!r}."
        )
    return evidence


def reject_zero_execution(evidence: Any) -> None:
    """Raise when a mandatory Pytest run produced zero executed tests."""
    if getattr(evidence, "executed", None) == 0:
        raise AssertionError("Mandatory Pytest verification executed zero tests.")
    validity = getattr(evidence, "validity", None)
    if validity in {"zero_executed", "missing", "malformed", "inconsistent"}:
        raise AssertionError(f"Pytest evidence is not usable: validity={validity}")
