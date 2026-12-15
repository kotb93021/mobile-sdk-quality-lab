# Test plan — REQ-017 AI-native quality engineering

Date: 15 December 2026

## Scope

Validate deterministic claim-evaluation rules and documentation contracts for the
AI-native playbook. Semantic judgment of free-form prose remains human-reviewed.

## Cases

| ID | Check | Expected |
| --- | --- | --- |
| AI-001 | Valid evidence-backed claim pack | `ACCEPTABLE_WITH_HUMAN_REVIEW` or `PASS_DETERMINISTIC` where fields match |
| AI-002 | Incorrect commit baseline vs evidence | Deterministic FAIL |
| AI-003 | Success claimed with zero executed tests | Deterministic FAIL |
| AI-004 | Missing mandatory evidence paths | Deterministic FAIL |
| AI-005 | Fresh execution claimed without matching execution_id | Deterministic FAIL / human-review flag |
| AI-006 | Mutation labeled as production defect | Deterministic FAIL classification |
| AI-007 | Aborted execution described as passing | Deterministic FAIL |
| AI-008 | Hosted CI success claimed from local-only provenance | Deterministic FAIL |
| AI-009 | iOS compatibility claimed from Android-only evidence | Deterministic FAIL |
| AI-010 | Runtime verification claimed from compile-only evidence | Deterministic FAIL |
| AI-011 | Appropriately qualified report with sufficient evidence | Deterministic PASS fields + human-review optional |

## Out of scope

- External LLM scoring
- Hosted GitHub Actions execution
- Android release / publication approval
