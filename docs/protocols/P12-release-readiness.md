# P12: Release readiness

Status: the decision rules are implemented in the lab reporter. No production release has used this protocol. Public publishing and Android device readiness remain `NOT_VERIFIED`.

## Purpose

Make a scoped GO or NO-GO recommendation from evidence without treating the tool as the approver. A recommendation is a statement about the evidence for one scope. It does not authorize a release.

## When to use it

Use P12 when someone asks whether a scope can be recommended. Use P09 to produce the test evidence that P12 reads. P12 does not create that evidence.

## Required inputs

- The chosen scope: local implementation, integration baseline, public portfolio publishing, or Android release readiness.
- The mandatory criteria for that scope (`docs/quality/quality-gates.md`).
- Test reports with an execution id that matches this decision (P09).
- The traceability matrix, the risk register, and the pinned toolchain record.
- A separate human approval record, when one exists.

## Preconditions

- The commit is recorded, and a dirty tree is stated.
- Evidence is current for this execution id. Imported reports remain `current: false`.
- Open risks are listed. The reporter does not mark them accepted.
- The reports have been checked for machine paths, hostnames, memory sizes, tokens, and author email addresses.

## Execution steps

The numbered steps below are the original P12 steps. Day 026 did not change them, and the heading was renamed from "Steps" to "Execution steps" for consistency.

1. Scope. Choose one of local implementation, integration baseline, public portfolio publishing, or Android release readiness. A pass in one scope does not pass another.
2. Mandatory criteria. For the chosen scope, list the evidence that must be `PASS`. `FAIL` and `NOT_VERIFIED` block a GO recommendation. `NOT_APPLICABLE` does not.
3. Artifact identity. Record the commit. If reports come from a dirty tree, say so.
4. Traceability. Point at the matrix rows for the behavior in scope. A missing row is a limit, not a pass.
5. Test evidence. Use reports whose execution id matches this decision. Imported reports stay `current: false`.
6. Unresolved risks. List open risks. The reporter does not mark them accepted. A person has to accept each one explicitly.
7. Compatibility. Record the pinned toolchain. Do not claim a Linux checkout, a device run, or a newer dependency that was not used.
8. Privacy. Reports must not contain machine paths, hostnames, memory sizes, tokens, or author email addresses.
9. Approval. A human records approval separately. The tool's recommendation is not that approval.
10. Decision. Recommend GO only when every mandatory criterion is `PASS`, approval is recorded, and every listed open risk is explicitly accepted. Otherwise recommend NO-GO. Either recommendation is a statement about evidence. It does not authorize a release.

## Lab result

For execution `day014-20261211T234305Z`, the SDK, request, assertion, and database criteria were `PASS` where those suites apply. The recommendation was still NO-GO in every scope because human approval was absent, open risks were not accepted, and the publishing and device criteria are `NOT_VERIFIED`.

## Expected artifacts

- A scoped recommendation (GO or NO-GO) with each mandatory criterion's status: `PASS`, `FAIL`, `NOT_VERIFIED`, or `NOT_APPLICABLE`.
- The execution id, commit, and tree state the decision applies to.
- The list of open risks and whether each has been explicitly accepted by a person.
- A separate human approval record, if any.
- A privacy-checked report with no machine paths, hostnames, memory sizes, tokens, or author email addresses.

## Acceptance criteria

- GO is recommended only when every mandatory criterion for the scope is `PASS`, approval is recorded, and every listed open risk is explicitly accepted.
- Otherwise the recommendation is NO-GO. `FAIL` and `NOT_VERIFIED` block GO. `NOT_APPLICABLE` does not.
- A missing traceability row is stated as a limit, not a pass.
- A pass in one scope is not carried to another scope.
- The recommendation states that it is not a release authorization.

## Failure conditions

- A recommendation is issued from imported or stale reports.
- A risk is treated as accepted by the tool.
- Approval is inferred from the tool's recommendation.
- A Linux checkout, device run, or newer dependency is claimed without having been used.
- A report that contains a machine path, hostname, token, or author email is published.
- This protocol is cited as a production release authorization.

## Escalation or stop conditions

- Stop with NO-GO when a mandatory criterion is `FAIL` or `NOT_VERIFIED`, and report which criterion blocks.
- Escalate an open risk that a gate depends on to a person who can accept it explicitly (see P03).
- Stop and obtain a fresh P09 run when the evidence does not match the decision's execution id.
- Public publishing and Android device readiness remain `NOT_VERIFIED` until their evidence exists. Do not mark them otherwise.

## Human review responsibilities

- Record approval separately from the tool's recommendation.
- Accept or reject each open risk explicitly.
- Judge whether the scope and the mandatory criteria fit the actual release question.
- Review the privacy scan and the limits statements.
- Decide whether any release or publication proceeds. That decision is outside this protocol.

## References to actual examples

- [Quality gates](../quality/quality-gates.md) (including the Day 014 recommendation and the Day 025 CI verification note) and [publication preflight](../quality/publication-preflight.md)
- [Day 014 quality strategy verification](../verification/day-014-quality-strategy.md) (execution `day014-20261211T234305Z`)
- [Day 025 CI/CD reliability verification](../verification/day-025-cicd-reliability.md) (the CI gate documents `ci_verification` only and does not replace reporter release scopes)
- [Quality evidence reporter](../../engineering-labs/quality-evidence-reporter/README.md)
- [Risk register](../quality/risk-register.md) and [requirements traceability matrix](../quality/requirements-traceability-matrix.md)
- [Case study: CI failure propagation](../case-studies/ci-failure-propagation.md)
