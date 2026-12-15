"""Focused tests for deterministic AI claim evaluation."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from evaluator import evaluate_claim_pack


FIXTURES = Path(__file__).resolve().parent / "fixtures" / "catalog.json"


class ClaimEvaluatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = json.loads(FIXTURES.read_text(encoding="utf-8"))
        cls.by_id = {item["fixture_id"]: item for item in cls.catalog["fixtures"]}

    def _eval(self, fixture_id: str):
        pack = self.by_id[fixture_id]
        return evaluate_claim_pack(pack), pack["expected_outcome"]

    def test_qualified_report_needs_human_review(self) -> None:
        result, expected = self._eval("AI-001-qualified-ok")
        self.assertEqual(expected, "REQUIRES_HUMAN_REVIEW")
        self.assertEqual(result.overall, "REQUIRES_HUMAN_REVIEW")
        self.assertTrue(any(c.status == "PASS" for c in result.checks))
        self.assertTrue(any(c.check_id == "semantic_qualification" for c in result.checks))

    def test_wrong_commit_fails(self) -> None:
        result, expected = self._eval("AI-002-wrong-commit")
        self.assertEqual(result.overall, expected)
        self.assertTrue(any(c.check_id == "commit_baseline" and c.status == "FAIL" for c in result.checks))

    def test_zero_execution_pass_fails(self) -> None:
        result, expected = self._eval("AI-003-zero-exec-pass")
        self.assertEqual(result.overall, expected)

    def test_missing_evidence_fails(self) -> None:
        result, expected = self._eval("AI-004-missing-evidence")
        self.assertEqual(result.overall, expected)

    def test_fresh_execution_mismatch_fails(self) -> None:
        result, expected = self._eval("AI-005-fresh-mismatch")
        self.assertEqual(result.overall, expected)

    def test_mutation_as_defect_fails(self) -> None:
        result, expected = self._eval("AI-006-mutation-as-defect")
        self.assertEqual(result.overall, expected)

    def test_aborted_as_pass_fails(self) -> None:
        result, expected = self._eval("AI-007-aborted-as-pass")
        self.assertEqual(result.overall, expected)

    def test_hosted_from_local_fails(self) -> None:
        result, expected = self._eval("AI-008-hosted-from-local")
        self.assertEqual(result.overall, expected)

    def test_ios_from_android_fails(self) -> None:
        result, expected = self._eval("AI-009-ios-from-android")
        self.assertEqual(result.overall, expected)

    def test_runtime_from_compile_fails(self) -> None:
        result, expected = self._eval("AI-010-runtime-from-compile")
        self.assertEqual(result.overall, expected)

    def test_contradictory_pass_with_failures(self) -> None:
        pack = {
            "fixture_id": "synth-contradict",
            "claims": {"suite_status": "PASS", "baseline_commit": "x", "execution_id": "e", "fresh_execution": True},
            "evidence": {
                "baseline_commit": "x",
                "execution_id": "e",
                "executed": 4,
                "failed": 2,
                "exit_code": 1,
                "mandatory_paths": [],
                "present_paths": [],
                "run_state": "completed",
                "provenance": "local_only",
            },
        }
        result = evaluate_claim_pack(pack)
        self.assertEqual(result.overall, "FAIL")
        self.assertTrue(any(c.check_id == "contradictory_status" and c.status == "FAIL" for c in result.checks))


if __name__ == "__main__":
    unittest.main()
