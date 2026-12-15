"""Deterministic CI-scope quality gate for training verification.

Scope: ``ci_verification`` only. This module does not replace the Quality
Evidence Reporter's XML validity rules or its local_implementation /
integration_baseline / android_release / public_publishing scopes. Prefer
feeding JUnit through the reporter adapter before recording suite counts in
the execution manifest.

This gate does not authorize Android release or public publication.
Hashes and caller-supplied metadata are not tamper-proof provenance.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


MANDATORY_SUITES = (
    "python-pytest",
    "database-unittest",
    "media-fixture-unittest",
    "reporter-unittest",
    "claim-evaluator-unittest",
)


@dataclass
class GateResult:
    scope: str
    recommendation: str
    blocking: list[str] = field(default_factory=list)
    states: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "scope": self.scope,
            "recommendation": self.recommendation,
            "blocking": list(self.blocking),
            "states": dict(self.states),
            "statement": "CI gate recommendation only. Not a release authorization.",
        }


def evaluate_ci_manifest(
    manifest: dict[str, Any],
    *,
    expected_commit: str | None = None,
    require_clean_tree: bool = False,
) -> GateResult:
    blocking: list[str] = []
    states: dict[str, str] = {}

    if not manifest.get("execution_id"):
        blocking.append("execution_id is missing")
    if not manifest.get("baseline_commit"):
        blocking.append("baseline_commit is missing")
    if expected_commit and manifest.get("baseline_commit") != expected_commit:
        blocking.append("baseline_commit does not match expected commit")
    if require_clean_tree and manifest.get("working_tree_dirty"):
        blocking.append("working tree is dirty while clean execution was required")

    suites = {item["suite_id"]: item for item in manifest.get("suites", [])}
    for suite_id in MANDATORY_SUITES:
        record = suites.get(suite_id)
        if record is None:
            states[suite_id] = "NOT_VERIFIED"
            blocking.append(f"{suite_id} is missing")
            continue
        executed = record.get("executed")
        exit_code = record.get("exit_code")
        failed = record.get("failed") or 0
        errored = record.get("errored") or 0
        if executed is None:
            states[suite_id] = "NOT_VERIFIED"
            blocking.append(f"{suite_id} has no executed count")
        elif executed == 0:
            states[suite_id] = "NOT_VERIFIED"
            blocking.append(f"{suite_id} executed zero tests")
        elif exit_code != 0 or failed or errored:
            states[suite_id] = "FAIL"
            blocking.append(f"{suite_id} failed (exit={exit_code}, failed={failed}, errored={errored})")
        else:
            states[suite_id] = "PASS"

    # Android / publication remain outside this CI gate.
    states["android_device"] = "NOT_VERIFIED"
    states["publication_review"] = "NOT_VERIFIED"

    recommendation = "NO-GO" if blocking else "GO"
    return GateResult(scope="ci_verification", recommendation=recommendation, blocking=blocking, states=states)
