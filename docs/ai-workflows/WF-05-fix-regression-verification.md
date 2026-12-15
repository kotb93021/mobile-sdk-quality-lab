# WF-05 — Fix and regression verification

## Input contract

- Defect or mutation id
- Failing-before evidence path
- Proposed fix diff

## Scope and permissions

Restore or fix only the scoped change. Preserve historical failures.

## Investigation procedure

[P08](../protocols/P08-fix-verification.md) then [P09](../protocols/P09-regression-testing.md).

## Required evidence

- Before fail counts/exits
- After pass with new execution id
- Regression suite selection rationale

## Output structure

[Verification record template](../templates/verification-record.md).

## Acceptance rules

No accept without failing-before + restored/passing-after evidence.

## Human approval

Closing defects that affect release gates.
