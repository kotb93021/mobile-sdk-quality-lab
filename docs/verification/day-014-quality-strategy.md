# Day 014 verification — quality strategy and reporting

Date: 12 December 2026. Accepted baseline: `5ac1648c3d65cd4c60523b8bf36c9549bc34767e`. The Day 014 files are uncommitted. The working tree was clean immediately after that commit and is dirty only with this day's documentation and reporter.

## Commands and results

| Command | Exit | Result |
|---|---:|---|
| `.\gradlew.bat :sdk:testDebugUnitTest --tests com.mobilesdkqualitylab.sdk.StoryExpiryTest --rerun-tasks --console=plain` | 0 | Gradle finished in 7 seconds. This was the focused regression selection. Its XML was replaced by the next command. |
| `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks --console=plain` | 0 | Gradle finished in 22 seconds. XML sum: 78 executed, 0 failures, 0 errors, 0 skipped. First timestamp `2026-12-11T23:42:50.761Z`. Last timestamp `2026-12-11T23:43:05.723Z`. `StoryExpiryTest` in that XML: 3 tests, 0 failures, `time` 0.001, timestamp `2026-12-11T23:43:05.721Z`. Sum of suite `time` attributes: 14.911 seconds. |
| `run-collection.ps1` | 0 | Requests 27 with 0 failed. Assertions 105 with 0 failed. Summary duration 2723 ms. CLI run `75790618-b21a-444e-ad1e-4dd8caefaeed`. Probes: UTF-8 400 `invalid_utf8`, size 400 `payload_too_large`, seed 200 `expiresAtMillis=5000`. `PROBE_EXIT 0`. `DATABASE_REMOVED`. |
| Reporter collection of `test_database.py` | 0 | 13 executed, 13 passed, 0 failed, 0 errors, 0 skipped. Duration 7.094 seconds. |
| `python -m unittest test_reporter.py` after restoring the mutation | 0 | 16 tests in 0.024 seconds. |

`connection_checks.py` and `sql/run_practice.py` were not rerun. Their last evidence is the Day 013 acceptance note.

## Reporter collection

Execution id: `day014-20261211T234305Z`.

Outputs, gitignored:

- `engineering-labs/quality-evidence-reporter/out/day014-20261211T234305Z/quality-report.md`
- `engineering-labs/quality-evidence-reporter/out/day014-20261211T234305Z/quality-report.json`

The report's aggregate JUnit row is 78, 78 passed, exit 0. The request row is 27. The assertion row is 105. The database row is 13. Errored and skipped on the Postman rows are null. The report text contains no machine hostname, user path, or memory size. The Postman summary on disk does contain operating-system and hardware fields; those fields were not copied.

Gate recommendations were NO-GO for local implementation, integration baseline, public publishing, and Android release. The first two scopes marked the executed suites `PASS` and still blocked on missing human approval and unaccepted risks. Publishing blocked on `publication_review = NOT_VERIFIED`. Android blocked on `device_run = NOT_VERIFIED`.

## Mutation

File: `engineering-labs/quality-evidence-reporter/reporter.py`.

SHA-256 before the mutation, 25787 bytes: `accd053d1c183f68d575d1d217afd82f2955ac6248942b645021b6a00303dda3`.

Change: `mandatory_state_blocks_recommendation` returned true only for `FAIL`, so a mandatory `NOT_VERIFIED` no longer blocked.

Predicted detector: `test_mandatory_not_verified_prevents_go`.

Actual command selected three tests. Exit 1. Two failures, both `AssertionError: 'NO-GO' != 'GO'`:

- `test_mandatory_not_verified_prevents_go`
- `test_imported_evidence_is_not_current`

`test_mandatory_failed_gate_prevents_go` passed under the mutation. The earlier full-file mutation, before the duration fields were finished, had already shown the same two failures among 16 tests. This repeat was run on the final bytes.

Restoration: the original bytes were written back in a `finally` block. `RESTORED True`. The following full `test_reporter.py` run was 16 tests, exit 0.

After that green run, the aggregate duration sum was changed so a missing suite `time` stays unknown instead of being added as zero. Every JUnit file in the generated report had a `time`, so the recorded 14.911 seconds is the same sum. The 25787-byte hash above is the file that was mutated and restored, not the file after this later guard.

An unused helper script `_mutate_gate.py` was removed and was not the command that performed the mutation.

## Limits

The report does not include a code-coverage percentage. ADR-006 remains open. The publication gate and the Android device gate remain unpassed. No GitHub remote was contacted. No production API was called.

## Independent acceptance, 12 December 2026

The 16-test suite passed before any acceptance edit. A repeat of the `NOT_VERIFIED` mutation failed `test_mandatory_not_verified_prevents_go` and `test_imported_evidence_is_not_current` with `NO-GO != GO`. Exit 1. The original bytes were restored (`RESTORED True`, SHA-256 `ad692c6196971225986b54ee438cc4a02b0e87b220817d0e0da7db255ef21001`, 25908 bytes). The restored suite was 16 tests, exit 0.

A real Postman summary was then parsed with a new execution id and `current=True`. The adapter marked it `valid` and current even though the file records its own git commit. That was incorrect acceptance. A new test expected `stale` and got `valid`. After the correction, a summary that contains a git commit is current only when that string matches the requested baseline. JUnit files still have no commit; their current flag is labeled as the caller's assertion. The reporter does not claim a signature or tamper-proof evidence.

The acceptance rerun, kept separate from the earlier execution id:

| Metric | Result |
|---|---|
| Kotlin | 78 executions, 0 failures, 0 errors, 0 skipped, exit 0. XML `2026-12-12T00:22:36.719Z` through `2026-12-12T00:22:51.660Z`. Suite `time` sum 14.891 seconds. Gradle wall clock 24 seconds. |
| Postman | 27 requests, 105 assertions, 0 failed, exit 0. Summary duration 2897 ms. CLI file `story-catalog-training-api-2026-12-12-02-22-32.collection-run-summary.yaml`. Git commit in that file matches `5ac1648c3d65cd4c60523b8bf36c9549bc34767e` and `dirty` is true. |
| Database, standalone | 13 tests, exit 0, 7.285 seconds. |
| Database, inside the reporter collection | 13 tests, exit 0, 7.040 seconds. |
| Connection checks | Exit 0. Pipeline 403 then 200. Stall 2.02 seconds, HTTP 400. Drip 2.00 seconds, 5 bytes sent, HTTP 400. |
| Reporter after the correction | 25 tests, exit 0, 0.045 seconds. |

Collected report `day014-accept-20261212T002251Z` matches those sources: JUnit 78, requests 27, assertions 105, database 13. Errored and skipped stay unknown on the Postman rows. Every scope recommended NO-GO. Publishing and the device gate stay `NOT_VERIFIED`. The report text contains the dirty-tree limitation and does not contain a hostname, a user path, or a memory size.
