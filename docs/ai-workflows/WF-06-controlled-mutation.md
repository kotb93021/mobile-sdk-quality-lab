# WF-06 — Controlled mutation verification

## Input contract

- Target source path and intended behavioral break
- Tests expected to fail
- Restore method (exact bytes)

## Scope and permissions

Training lab only. Label mutation clearly. Never leave mutation in committed mainline without explicit task.

## Investigation procedure

[P11](../protocols/P11-test-effectiveness-verification.md). Prefer pipeline entry points when testing CI propagation ([ci/README.md](../../ci/README.md)).

## Required evidence

- Baseline green execution id
- Mutated red execution id with assertion failures
- Restored green execution id
- Classification: controlled mutation (not product defect)

## Output structure

[Mutation experiment template](../templates/mutation-experiment.md).

## Acceptance rules

Exact restore confirmed. Failed evidence retained.

## Human approval

Any mutation outside documented training paths.
