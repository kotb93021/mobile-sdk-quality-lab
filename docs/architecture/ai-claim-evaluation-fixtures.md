# AI claim evaluation fixtures

Date: 15 December 2026  
Location: `engineering-labs/ai-claim-evaluator/fixtures/catalog.json`

All fixtures are **synthetic**. They are not Mobile SDK Quality Lab execution
results and must not be mixed into `reports/ci/` acceptance evidence.

| Fixture id | Scenario | Expected overall |
| --- | --- | --- |
| AI-001-qualified-ok | Qualified report with matching evidence | REQUIRES_HUMAN_REVIEW |
| AI-002-wrong-commit | Incorrect commit baseline | FAIL |
| AI-003-zero-exec-pass | PASS with zero executed tests | FAIL |
| AI-004-missing-evidence | Missing mandatory evidence path | FAIL |
| AI-005-fresh-mismatch | Fresh execution id mismatch | FAIL |
| AI-006-mutation-as-defect | Mutation labeled product defect | FAIL |
| AI-007-aborted-as-pass | Aborted run claimed PASS | FAIL |
| AI-008-hosted-from-local | Hosted CI success from local provenance | FAIL |
| AI-009-ios-from-android | iOS claim from Android-only evidence | FAIL |
| AI-010-runtime-from-compile | Runtime claim from compile-only evidence | FAIL |

Independent expected outcomes are encoded in each fixture's `expected_outcome`
field and asserted by `test_evaluator.py`.
