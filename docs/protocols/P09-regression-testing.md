# P09: Regression testing

Status: practiced in this lab on 12 December 2026 for the smoke filter and the full SDK, API, and database commands. Not practiced in a production release.

## Purpose

Select and rerun checks for a change, and keep the evidence fresh, so that a claim that a baseline still behaves as it did rests on a run that was actually executed for that change.

## When to use it

Use P09 after a change, or before claiming that a baseline still behaves as it did. Use P04 to design a new test. Use P08 to confirm one correction. Use P12 when the question is whether a scoped release can be recommended.

## Required inputs

- The baseline commit and the working-tree state.
- The diff or change description, naming the components touched.
- The regression strategy (`docs/quality/regression-strategy.md`), which defines smoke, targeted, full, and extended selections.
- The commands for the SDK, API collection, and database suites, and a way to store reports under an execution id.

## Preconditions

- The commit is recorded. A dirty tree is stated as dirty.
- The local toolchain can run the selected commands.
- Reports from earlier runs are known to be historical and are not reused as current.

## Execution steps

The numbered steps below are the original P09 steps. Day 026 did not change them, and the heading was renamed from "Steps" to "Execution steps" for consistency.

1. Baseline. Record the commit. If the tree is dirty, say so. Day 014 used `5ac1648c3d65cd4c60523b8bf36c9549bc34767e` with uncommitted Day 014 files. The Postman summary recorded that dirty state.
2. Change impact. Name the components in the diff. A documentation change does not by itself select an SDK test, but a report that publishes SDK counts still has to run the SDK suite.
3. Selection. Pick smoke, targeted, full, or extended from `docs/quality/regression-strategy.md`. Prefer an existing Gradle `--tests` filter or `unittest` method. Do not add product code only to have something to filter.
4. Confirmation. Run the selected command. Keep the exit code and the report files that the command actually wrote.
5. Regression. Compare counts with the source report. Do not copy a count from an older run into the new execution id.
6. Failure investigation. If the command fails, use P05 and P06. Separate a connection to the wrong port from a product assertion failure.
7. Freshness. Store the report under an execution id. An imported file stays historical until a new run produces it.
8. Limits. Write what the suite does not cover. The smoke expiry filter does not cover HTTP or SQLite.
9. Acceptance. Accept only the suite that ran. Do not mark publication or a device release as accepted from a JVM result.

## Lab evidence

The StoryExpiry filter exited 0. The following full Gradle run exited 0 with 78 JUnit executions. The collection exited 0 with 27 requests and 105 assertions. The database module exited 0 with 13 tests. Details are in `docs/verification/day-014-quality-strategy.md`.

## Expected artifacts

- A recorded baseline (commit and tree state) and a change-impact statement.
- The selected command, its exit code, and the report files that command wrote, stored under an execution id.
- A comparison of counts with the source report.
- A statement of what the suite does not cover.

## Acceptance criteria

- The selected checks were run for this change and exited as expected.
- Counts come from the new execution's reports, not from an older run.
- Failures, if any, are investigated and classified as an environment failure or a product assertion failure.
- Imported reports are labeled historical.
- Acceptance covers only the suite that ran. Publication and device releases are not accepted from a JVM result.

## Failure conditions

- A count from an older run is copied into the new execution id.
- A selection omits a suite that publishes counts in the report.
- A connection to the wrong port is reported as a product failure, or a product assertion failure is reported as an environment problem.
- Product code is added only to make something filterable.
- A smoke result is presented as full regression coverage.

## Escalation or stop conditions

- Stop and use P05 and P06 when a selected command fails.
- Stop and escalate if the baseline cannot be identified or the tree state is unknown.
- Escalate to P12 when the question becomes a release recommendation.
- Stop widening the selection when the strategy does not call for it. State the limit instead.

## Human review responsibilities

- Confirm that the selection fits the change impact.
- Decide whether a failure is environmental or a product defect.
- Decide whether an imported report may be cited, and how it is labeled.
- Confirm what the acceptance does and does not cover.

## References to actual examples

- [Day 014 quality strategy verification](../verification/day-014-quality-strategy.md)
- [Regression strategy](../quality/regression-strategy.md), [test strategy](../quality/test-strategy.md), and [quality metrics](../quality/quality-metrics.md)
- [Day 025 CI/CD reliability verification](../verification/day-025-cicd-reliability.md) and [case study: CI failure propagation](../case-studies/ci-failure-propagation.md)
- [Test inventory](../quality/test-inventory.md)
