# REQ-017 — AI-native quality engineering

Date: 15 December 2026  
Status: Implemented locally (Day 026 Stage B, uncommitted)  
Depends on: REQ-013..REQ-016, protocols P01–P12, Quality Evidence Reporter

## Intent

Define an AI-assisted engineering workflow that treats agent output as **draft
engineering claims**, not verified outcomes. Verification remains evidence-driven,
reproducible, and human-accountable.

## Requirements

| ID | Requirement |
| --- | --- |
| REQ-017.1 | Explicit requirements and acceptance criteria before implementation or test design |
| REQ-017.2 | Controlled agent permissions via repository instructions (`AGENTS.md`) and protocol scope |
| REQ-017.3 | Evidence-driven investigation: observations tied to commands, reports, and source locations |
| REQ-017.4 | Independent expected results written before or beside agent-proposed assertions |
| REQ-017.5 | Meaningful test protection: controlled mutations or confirmed defects must be detectable |
| REQ-017.6 | Reproducible verification with unique execution identifiers and retained raw evidence |
| REQ-017.7 | Transparent uncertainty: label facts, hypotheses, assumptions, and unverified claims separately |
| REQ-017.8 | Human accountability: GO/NO-GO and publication decisions require explicit human approval |
| REQ-017.9 | Deterministic evaluation of structured claim packs against synthetic fixtures (no paid LLM API) |
| REQ-017.10 | AI-generated code and prose are never equated with verified engineering outcomes |

## Non-goals

- Autonomous release or publication
- Claiming LLM hallucination detection accuracy without model evaluation
- Parallel quality gate replacing the reporter or `ci/quality_gate.py`
- Inspecting Ciloria, Nadara, or unrelated private products

## Acceptance (local)

- `AGENTS.md` and reusable workflows reference authoritative repo docs
- Protocols P01–P12 expose structured fields without erasing history
- Evaluation fixtures + deterministic tests exist under `engineering-labs/ai-claim-evaluator/`
- Practical experiment recorded with baseline → mutation/defect → restore → evidence
- Case-study index and five-component portfolio map updated
- Stage B remains uncommitted pending Final Engineering Acceptance
