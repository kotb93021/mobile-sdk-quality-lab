# P03: Risk analysis

This protocol decides where the next test or the next release check belongs. A score is a qualitative engineering estimate. It is not a measured probability and it is not a customer-incident count.

## Purpose

Decide where the next test or release check belongs by scoring product and project risks with a stated method, recording what controls exist, and recomputing the score after those controls. The score is an estimate used for prioritization, not a measurement.

## Required inputs

- The current risk register (`docs/quality/risk-register.md`).
- Evidence for each risk: a test report, a probe result, or a file inspection. A risk with no observation is labeled as an assumption.
- The requirements and traceability matrix, to find which tests already cover a risk.
- Open ADRs and defects that bear on a risk.

## Preconditions

- Product risks (wrong outcome for a caller) and project risks (something that blocks building, publishing, or trusting evidence) are kept distinct.
- The 1 to 5 likelihood and impact scales and the Low, Medium, High, and Critical bands are the ones in the register.
- Controls listed are controls that exist today.

## Execution steps

The numbered procedure below is the original P03 procedure. Day 026 did not change it.

1. Identify product risks and project risks. A product risk is a wrong outcome for a caller. A project risk is something that can block building, publishing, or trusting the evidence.
2. Collect evidence. Use a test report, a probe, or a file inspection. Label an assumption when no observation exists.
3. Estimate likelihood and impact from 1 to 5. Multiply them. Use the bands Low 1–4, Medium 5–9, High 10–15, and Critical 16–25.
4. Prioritize by the score, then by whether the risk is already open for a release decision.
5. Identify controls that exist today, and a mitigation that is actually available. Do not list a control that was not built.
6. Allocate testing effort to high product risks that a JVM or HTTP test can observe. Do not invent a device test to make a device risk look closed.
7. Estimate residual likelihood and impact after those controls. Recompute the score.
8. Record the status: mitigated, monitored, accepted, or open. Escalate an open high risk that a release gate depends on. Accepting a risk means the current contract allows it, not that it is harmless.

## Worked example: this repository on 7 December 2026

Product risks include incorrect expiry (RISK-001), invalid API data (RISK-002), silent empty success (RISK-003), ordering (RISK-004), extra HTTP requests (RISK-005), and missing diagnostics (RISK-006).

Project risks include the untested device path (RISK-007), bytecode and metadata compatibility (RISK-008), timeout-test brittleness (RISK-009), dependency pins (RISK-010), resource closing (RISK-011), Git author identity before publishing (RISK-012), and line endings for a future Linux CI (RISK-013).

The scores and the evidence pointers are in `docs/quality/risk-register.md`.

Effort from that register went to four HTTP cases that were not already covered: all stories expired including the boundary (TC-051), a valid story followed by an invalid story (TC-052), recovery after invalid JSON (TC-053), and a configured query string (TC-054). Equivalent coverage was checked first. TC-006, TC-025, and TC-035 are related and were not treated as duplicates.

RISK-005 stayed at residual 12 because no client change was made. ADR-006 escalates the choice instead of hiding it. RISK-012 blocks the publishing gate. The history was not rewritten. RISK-006 stays accepted because ADR-004 already chose a `Failure` object without a payload.

A P11 mutation then skipped invalid stories after a valid one had been parsed. Eleven tests failed. Only TC-052's actual value was the partial `Success` containing `Story(id=kept, expiresAtMillis=5000)`. The other ten failures were `Success` with an empty list, which detects a dropped story but not a returned prefix. The source bytes were restored. That experiment is evidence about the tests. It is not a second copy of INV-003.

## Limits

Two people can score the same risk differently. The register says the scores are estimates so a later reader does not treat them as measurements. A mitigated risk can return if the control is edited. Residual risk is not zero unless the hazard itself is gone.

## Expected artifacts

- An updated risk register: id, description, evidence, likelihood, impact, score, controls, residual score, and status.
- A record of where testing effort was allocated, and which existing tests were checked for equivalent coverage first.
- A dated note when a residual score was deliberately left unchanged, with the reason.

## Acceptance criteria

- Each risk has likelihood and impact from 1 to 5, a product score, and a band.
- Each listed control exists in the repository. No planned control is counted.
- Effort is allocated only to risks that a JVM or HTTP test can observe. Device-only risks stay open and labeled.
- Residual scores are recomputed, and a score that did not change is explained.
- Every status is one of mitigated, monitored, accepted, or open. Accepted means the current contract allows the risk, not that it is harmless.

## Failure conditions

- A score is presented as a measured probability or an incident count.
- A control is listed that was not built, or a test is invented to make a device risk look closed.
- An open high risk that a release gate depends on is not escalated.
- Adding tests is used to lower a score without evidence that the controlling behavior changed.
- Scores are changed without a dated reason.

## Escalation or stop conditions

- Escalate an open high or critical risk that a release gate depends on (see P12). Do not mark it accepted without a person doing so.
- Stop and escalate a risk that blocks the publishing gate, such as RISK-012 in the worked example. Do not rewrite history to clear it.
- Stop scoring a risk when no evidence or reasoned assumption can be written down. Record it as unscored and open.

## Human review responsibilities

- Challenge the likelihood and impact estimates. Two reviewers can score a risk differently.
- Decide which risks are accepted, and record the acceptance explicitly.
- Decide which open risks block a release scope.
- Confirm that residual scores reflect controls that actually exist.

## References to actual examples

- [Risk register](../quality/risk-register.md)
- [Quality gates](../quality/quality-gates.md) and [test strategy](../quality/test-strategy.md)
- [Day 008 quality governance](../verification/day-008-quality-governance.md)
- [ADR-006 HTTP request cardinality](../decisions/ADR-006-http-request-cardinality.md) (RISK-005 escalation) and [ADR-004 error contract](../decisions/ADR-004-error-contract.md) (RISK-006 accepted)
- [Defect register](../quality/defect-register.md)
