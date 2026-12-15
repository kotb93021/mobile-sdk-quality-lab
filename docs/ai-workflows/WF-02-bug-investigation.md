# WF-02 — Evidence-based bug investigation

## Input contract

- Failure observation (command, exit, assertion message) or defect id
- Environment baseline reference

## Scope and permissions

Reproduce with local fixtures only. No production traffic.

## Investigation procedure

[P05](../protocols/P05-bug-investigation.md) then [P06](../protocols/P06-root-cause-analysis.md).

## Required evidence

- Reproduction command and exit code
- Confirmed cause location (file/line or branch)
- Classification: product defect vs controlled mutation vs harness issue

## Output structure

Use [bug-report template](../templates/bug-report.md) and [RCA template](../templates/root-cause-investigation.md).

## Acceptance rules

No cause without reproduction. Hypotheses labeled until confirmed.

## Human approval

Severity assignment and any customer-facing communication.
