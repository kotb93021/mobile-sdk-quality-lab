# Test inventory

Date: 12 December 2026. Baseline commit: `5ac1648c3d65cd4c60523b8bf36c9549bc34767e`.

Counts below are from the Day 014 execution `day014-20261211T234305Z`, except where a row says the evidence is from an earlier day. JUnit executions, HTTP requests, HTTP assertions, and database tests are separate inventories.

## SDK JVM tests

Command:

```text
.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks --console=plain
```

Day 014 result: exit 0. JUnit XML under `sdk/build/test-results/testDebugUnitTest/` summed to 78 tests, 0 failures, 0 errors, 0 skipped. Timestamps ran from `2026-12-11T23:42:50.761Z` to `2026-12-11T23:43:05.723Z`. The sum of the suite `time` attributes was 14.911 seconds. The Gradle wall clock for that invocation was 22 seconds. Those are different measurements.

| Suite | Executed | Requirement area | Component | Risk |
|---|---:|---|---|---|
| `AvailableStoriesRelationTest` | 2 | REQ-002 ordering and filtering relations | `availableStories` | RISK-001 |
| `AvailableStoriesTest` | 7 | REQ-002 | `availableStories` | RISK-001 |
| `HttpStorySourceFailurePhaseTest` | 5 | REQ-005 failure timing | `HttpStorySource` | RISK-003 |
| `HttpStorySourceLiteralTest` | 1 | REQ-005 literal JSON | `HttpStorySource` | RISK-002 |
| `HttpStorySourcePairwiseTest` | 6 | REQ-005 pairwise catalog rows | `HttpStorySource` | RISK-001, RISK-002 |
| `HttpStorySourceSequenceTest` | 1 | REQ-004 and REQ-005 recovery sequence | `HttpStorySource` | RISK-003 |
| `HttpStorySourceTest` | 32 | REQ-005 HTTP and JSON cases, including TC-039 through TC-054 | `HttpStorySource` | RISK-002, RISK-003, RISK-005 |
| `PairwiseCoverageTest` | 1 | The pairwise fixture covers the declared pairs | Test fixture | RISK-001 |
| `StoriesSdkTest` | 5 | REQ-003 and REQ-004 | `StoriesSDK` | RISK-003 |
| `StoryExpiryBoundaryTest` | 8 | REQ-001 signed `Long` ends, TC-055 through TC-062 | `isExpired` | RISK-001 |
| `StoryExpiryTest` | 3 | REQ-001 at 999, 1000, and 1001 | `isExpired` | RISK-001 |
| `StoryLoadTest` | 7 | REQ-003 and REQ-004 | `StoriesSDK` | RISK-003 |

The traceability matrix names the individual TC ids. This inventory does not repeat every id.

## Training API

Command: `powershell -NoProfile -ExecutionPolicy Bypass -File .\run-collection.ps1` from `api-quality-lab/`.

Day 014 Postman CLI summary `story-catalog-training-api-2026-12-12-01-42-40.collection-run-summary.yaml`:

- Requests: 27 executed, 0 failed. CLI `errors` is stored as failed because the summary has no separate assertion-style failure field for requests.
- Assertions: 105 executed, 0 failed.
- Duration: 2723 ms on both metrics because the summary has one `durationMs`.
- CLI run id: `75790618-b21a-444e-ad1e-4dd8caefaeed`.
- The summary recorded git commit `5ac1648c3d65cd4c60523b8bf36c9549bc34767e` and `dirty: true`, which matches this uncommitted Day 014 tree. Machine fields in that file were not copied into the quality report.
- Probes printed before the collection: invalid UTF-8 returned 400 `invalid_utf8`, an oversized body returned 400 `payload_too_large`, and the seed returned 200 with `expiresAtMillis=5000`. `PROBE_EXIT 0`.

API-001 through API-012 are the collection folders that create, update, delete, and reject catalog writes. They map to the training contract and RISK-014, not to an Android requirement.

## Database

Command, from `api-quality-lab/`:

```text
python -m unittest test_database.py
```

The reporter ran that module through `unittest` discovery during collection. Result: 13 executed, 13 passed, 0 failed, 0 errors, 0 skipped, exit 0. Process duration 7.094 seconds. DB-001 through DB-013 map to RISK-014 as listed in the traceability matrix.

## Reporter

Command, from `engineering-labs/quality-evidence-reporter/`:

```text
python -m unittest test_reporter.py
```

The final restored source ran 16 tests, 16 passed, exit 0, in 0.024 seconds. The fixtures are synthetic. This count is not part of the 78, the 27, the 105, or the 13.

## Earlier commands not rerun for this report

`python connection_checks.py` and `python sql/run_practice.py` passed during the Day 013 acceptance run before commit `5ac1648`. They were not executed again for `day014-20261211T234305Z`. The quality report does not include their counts.

## Not in this inventory

There is no device test, no coverage report, and no CI job.
