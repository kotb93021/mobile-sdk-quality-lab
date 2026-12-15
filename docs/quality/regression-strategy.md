# Regression strategy

Date: 12 December 2026.

## Baseline

The accepted baseline for Day 014 is commit `5ac1648c3d65cd4c60523b8bf36c9549bc34767e`. A regression claim names that commit, or a later commit, and the execution id of the run. An older JUnit or Postman file is historical evidence. The reporter marks imported evidence `current: false` and will not treat it as proof for the new execution.

## Suites

| Suite | When to run it | Command | Day 014 execution |
|---|---|---|---|
| Smoke | A small existing check after a change that should not touch expiry | `.\gradlew.bat :sdk:testDebugUnitTest --tests com.mobilesdkqualitylab.sdk.StoryExpiryTest --rerun-tasks --console=plain` | Executed. Gradle exit 0 in 7 seconds. The task output was then replaced by the full suite. The full XML still contains `StoryExpiryTest` with 3 tests, 0 failures, timestamp `2026-12-11T23:43:05.721Z`. There is no separate surviving filter-only XML. |
| Targeted | The component named by the diff | The Gradle `--tests` filter for an SDK class, or `python -m unittest test_database.<Test>.<method>` for one database method | The smoke row is the one targeted command executed today. A single database method was not selected. |
| Full regression | A claim about the SDK, the training API, or the database | The three commands in `test-inventory.md` | Executed for this baseline. SDK 78, requests 27, assertions 105, database 13. All exit 0. |
| Extended | Deadline probes, connection checks, or the SQL practice runner | `run-collection.ps1` already runs the probes. `connection_checks.py` and `sql/run_practice.py` are separate | Probes ran with the collection. The other two scripts were not rerun. |

## Selection rule

1. Read the diff and name the components.
2. Run the smallest existing suite that exercises those components.
3. Run the full suite for that component before recording a baseline.
4. If the change is documentation only, say so. Do not describe a docs change as proof that the SDK changed.
5. Keep the runner exit code. A generated count without an exit code stays `NOT_VERIFIED` in the gate.

Day 014 changed documentation and the new reporter. It did not change `:sdk` or the training server. The full SDK, API, and database commands were still run because the quality report publishes their counts. The reporter tests were run because the reporter source changed.

## Confirmation and failure investigation

A failing regression is investigated with the protocol in `docs/protocols/P05-bug-investigation.md` and `docs/protocols/P06-root-cause-analysis.md`. The first step is to separate a product failure from an environment failure. The Day 013 acceptance notes record one example: calling the probes against port 9 produced a connection error. That was not a suite failure. The probes that the collection script started exited 0.

## Freshness

The report directory is `engineering-labs/quality-evidence-reporter/out/<execution-id>/`. A file's modification time is not enough. The execution id, the baseline commit, and `current: true` have to agree with the run that produced the file. The Postman summary also has its own CLI run id. That id is recorded as a limitation so it is not confused with the collector's execution id.

## Limits

This selection is manual. Nothing in the repository computes a changed-file to test mapping. The smoke filter does not cover HTTP or SQLite. Passing the full suites does not measure code coverage and does not pass the publication or device gates.
