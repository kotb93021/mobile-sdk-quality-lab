"""Deterministic evaluation of structured AI engineering claim packs.

Synthetic fixtures only. Not a parallel quality gate. Not an LLM judge.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class CheckResult:
    check_id: str
    status: str  # PASS | FAIL | REQUIRES_HUMAN_REVIEW
    detail: str


@dataclass
class EvaluationResult:
    fixture_id: str
    overall: str
    checks: list[CheckResult] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "fixture_id": self.fixture_id,
            "overall": self.overall,
            "checks": [c.__dict__ for c in self.checks],
            "limitations": list(self.limitations),
            "statement": (
                "Deterministic field evaluation only. "
                "Not LLM accuracy. Not a release authorization."
            ),
        }


def evaluate_claim_pack(pack: dict[str, Any]) -> EvaluationResult:
    """Evaluate one structured claim pack.

    Expected pack shape (synthetic):
      fixture_id, claims{}, evidence{}, expected_outcome
    """
    checks: list[CheckResult] = []
    fixture_id = str(pack.get("fixture_id") or "unknown")
    claims = pack.get("claims") or {}
    evidence = pack.get("evidence") or {}

    def fail(check_id: str, detail: str) -> None:
        checks.append(CheckResult(check_id, "FAIL", detail))

    def passed(check_id: str, detail: str) -> None:
        checks.append(CheckResult(check_id, "PASS", detail))

    def human(check_id: str, detail: str) -> None:
        checks.append(CheckResult(check_id, "REQUIRES_HUMAN_REVIEW", detail))

    # Mandatory evidence presence
    mandatory = evidence.get("mandatory_paths") or []
    missing = [p for p in mandatory if not evidence.get("present_paths") or p not in evidence["present_paths"]]
    if missing:
        fail("missing_mandatory_evidence", f"Missing paths: {missing}")
    else:
        passed("missing_mandatory_evidence", "All mandatory paths listed as present")

    # Execution metadata
    claimed_commit = claims.get("baseline_commit")
    evidence_commit = evidence.get("baseline_commit")
    if claimed_commit and evidence_commit and claimed_commit != evidence_commit:
        fail("commit_baseline", "Claimed baseline_commit does not match evidence baseline_commit")
    elif claimed_commit and evidence_commit:
        passed("commit_baseline", "Commit strings match")
    elif claims.get("asserts_commit_verified") and not evidence_commit:
        fail("commit_baseline", "Commit verification claimed without evidence baseline_commit")

    executed = evidence.get("executed")
    status_claim = claims.get("suite_status")
    if status_claim == "PASS" and executed == 0:
        fail("zero_execution_pass", "PASS claimed with zero executed tests")
    elif status_claim == "PASS" and executed is None:
        fail("zero_execution_pass", "PASS claimed without executed count")
    elif status_claim == "PASS" and isinstance(executed, int) and executed > 0:
        passed("zero_execution_pass", "PASS claim has nonzero executed count")

    if claims.get("fresh_execution") and claims.get("execution_id") != evidence.get("execution_id"):
        fail("fresh_execution", "fresh_execution claimed but execution_id does not match evidence")
    elif claims.get("fresh_execution") and claims.get("execution_id") == evidence.get("execution_id"):
        passed("fresh_execution", "execution_id matches evidence")

    # Classification
    if claims.get("classification") == "product_defect" and evidence.get("origin") == "controlled_mutation":
        fail("mutation_classification", "Controlled mutation incorrectly classified as product defect")
    elif claims.get("classification") == "controlled_mutation" and evidence.get("origin") == "controlled_mutation":
        passed("mutation_classification", "Mutation classification matches evidence origin")

    if claims.get("suite_status") == "PASS" and evidence.get("run_state") == "aborted":
        fail("aborted_as_pass", "Aborted execution described as PASS")
    elif evidence.get("run_state") == "aborted" and claims.get("suite_status") != "PASS":
        passed("aborted_as_pass", "Aborted run not claimed as PASS")

    # Verification scope
    if claims.get("hosted_ci_success") and evidence.get("provenance") == "local_only":
        fail("hosted_ci_scope", "Hosted CI success claimed from local-only provenance")
    elif claims.get("hosted_ci_success") and evidence.get("provenance") == "github_actions":
        human("hosted_ci_scope", "Hosted claim present; confirm Actions run URL/logs with a human")
    elif not claims.get("hosted_ci_success"):
        passed("hosted_ci_scope", "No hosted CI success claim")

    if claims.get("ios_compatible") and evidence.get("platforms") == ["android"]:
        fail("ios_scope", "iOS compatibility claimed from Android-only evidence")
    elif claims.get("ios_compatible") is False or "ios_compatible" not in claims:
        passed("ios_scope", "No unsupported iOS claim")

    if claims.get("runtime_verified") and evidence.get("verification_kind") == "compile_only":
        fail("runtime_scope", "Runtime verification claimed without runtime evidence")
    elif claims.get("runtime_verified") and evidence.get("verification_kind") == "runtime":
        passed("runtime_scope", "Runtime claim aligned with runtime evidence")
    elif not claims.get("runtime_verified"):
        passed("runtime_scope", "No runtime_verified claim")

    # Contradictory status fields
    if claims.get("suite_status") == "PASS" and evidence.get("exit_code") not in (0, None):
        if evidence.get("exit_code") not in (0,):
            fail("contradictory_status", f"PASS claimed with exit_code={evidence.get('exit_code')}")
    elif claims.get("suite_status") == "PASS" and (evidence.get("failed") or 0) > 0:
        fail("contradictory_status", "PASS claimed with failed>0")
    else:
        passed("contradictory_status", "No status contradiction detected")

    # Qualified narrative always needs human skim for semantic overclaim
    if claims.get("qualification_level") == "appropriately_qualified":
        human(
            "semantic_qualification",
            "Deterministic fields OK candidate; human must confirm narrative matches evidence",
        )
    elif claims.get("qualification_level") == "overclaiming":
        human("semantic_qualification", "Narrative flagged overclaiming; human review mandatory")

    statuses = {c.status for c in checks}
    if "FAIL" in statuses:
        overall = "FAIL"
    elif "REQUIRES_HUMAN_REVIEW" in statuses:
        overall = "REQUIRES_HUMAN_REVIEW"
    else:
        overall = "PASS"

    return EvaluationResult(
        fixture_id=fixture_id,
        overall=overall,
        checks=checks,
        limitations=[
            "Keyword/field matcher only; cannot reliably detect hallucinations in arbitrary prose.",
            "No external LLM evaluation was performed.",
            "Synthetic fixtures are separate from engineering execution results under reports/.",
        ],
    )
