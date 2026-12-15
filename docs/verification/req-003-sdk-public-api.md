# Verification: REQ-003 SDK public API

Date: 3 December 2026

Counts come from the JUnit XML reports for `testDebugUnitTest`. Host names are omitted. `isExpired` and `availableStories` were not edited.

## Baseline before this change

HEAD was `255db7c5a894bcbbbf09782724329020f2baddc8`, and the worktree was clean.

`:sdk:testDebugUnitTest --rerun-tasks` exited 0.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-02T23:28:04.211Z` | 7 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-02T23:28:04.245Z` | 3 | 0 | 0 | 0 |
| Total |  | 10 | 0 | 0 | 0 |

Passed count: 10. TC-001 through TC-010 passed.

## Passing implementation

`:sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0. Debug and release compilation ran, and both AAR bundle tasks ran.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-02T23:28:51.766Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-02T23:28:51.794Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-02T23:28:51.799Z` | 3 | 0 | 0 | 0 |
| Total |  | 15 | 0 | 0 | 0 |

Passed count: 15. TC-001 through TC-015 had no failure element.

Artifacts: `sdk-debug.aar` 5821 bytes, `sdk-release.aar` 5699 bytes.

## Mutation A — filtering bypass

The method was changed to `return stories` after one `loadStories` call. `availableStories` was not called. Tests were not edited. `:sdk:testDebugUnitTest --rerun-tasks` exited 1. Gradle reported `15 tests completed, 4 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-02T23:29:18.633Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-02T23:29:18.666Z` | 5 | 4 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-02T23:29:18.685Z` | 3 | 0 | 0 | 0 |
| Total |  | 15 | 4 | 0 | 0 |

Passed count: 11.

| Test | Assertion |
|---|---|
| TC-011 at `StoriesSdkTest.kt:20` | Expected `[active, open]` and got `[past, boundary, active, open]`. `past` and the equal-time `boundary` story were still present. This violates REQ-003.2. |
| TC-013 at `StoriesSdkTest.kt:56` | At time `1000`, expected `[later, open]` and got `[early, later, open]`. `early` is on the expiry boundary and was not removed. This violates REQ-003.4. The earlier assertion at time `999` had already passed, because every story was still available at that time. |
| TC-014 at `StoriesSdkTest.kt:101` | The second payload was expected as `[second-active]` and arrived as `[second-expired, second-active]`. The first request's call count still matched. This violates REQ-003.2 for the fresh payload. |
| TC-015 at `StoriesSdkTest.kt:120` | Expected `[alpha-keep]` and got `[alpha-drop, alpha-keep]`. The expired alpha story leaked into that instance's result. |

TC-012 passed because an empty source is still empty when filtering is skipped. TC-001 through TC-010 passed because they do not call `StoriesSDK`.

The original file bytes were restored in a `finally` step before the next experiment. The restored line was `return availableStories(`.

## Mutation B — duplicate source load

After restoration, only a second `source.loadStories()` call was inserted. The list passed to `availableStories` was still the first call's list. Tests were not edited. The suite was forced again and exited 1. Gradle reported `15 tests completed, 1 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-02T23:29:31.269Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-02T23:29:31.234Z` | 5 | 1 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-02T23:29:31.278Z` | 3 | 0 | 0 | 0 |
| Total |  | 15 | 1 | 0 | 0 |

Passed count: 14.

TC-014 failed at `StoriesSdkTest.kt:83`:

```text
java.lang.AssertionError: REQ-003.5: the first request calls the source once
expected:<1> but was:<2>
```

This violates REQ-003.5. TC-011, TC-012, TC-013, and TC-015 stayed green because their sources return the same list on every call, so a second load does not change the returned stories. TC-001 through TC-010 stayed green.

The original bytes were restored again in a `finally` step. The method again contains one `loadStories` call and returns `availableStories(...)`.

## Restored suite and artifacts

`:sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `StoriesSdkTest` | `2026-12-02T23:29:44.839Z` | 5 | 0 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-02T23:29:44.868Z` | 7 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-02T23:29:44.873Z` | 3 | 0 | 0 | 0 |
| Total |  | 15 | 0 | 0 | 0 |

Passed count: 15. TC-001 through TC-015 passed. Both AAR tasks ran. Sizes were again 5821 and 5699 bytes.

`javap` on `StoriesSDK` inside the debug AAR shows one `invokeinterface` of `StorySource.loadStories`, then one `invokestatic` of `availableStories`, then `areturn`. The constructor stores the source in the private `source` field.

## What this does not prove

These two mutations do not show complete test effectiveness. TC-012 cannot see a missing filter. TC-011, TC-013, and TC-015 cannot see an extra `loadStories` call when the source is stable. Source exceptions, caching, and device execution were not tested in that original pass.

## Independent review

Date: 3 December 2026. Baseline commit `255db7c5a894bcbbbf09782724329020f2baddc8`. The reviewer reran `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks` and read the JUnit XML attributes. No test was edited. `isExpired` and `availableStories` were not edited. Each defect started from the one-load implementation and was removed before the next command.

### Passing baseline

Exit 0.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-03T03:41:36.679Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-03T03:41:36.746Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-03T03:41:36.754Z` | 3 | 0 | 0 | 0 |
| Total |  | 15 | 0 | 0 | 0 |

Passed count: 15. TC-001 through TC-015 had no failure element.

### Mutation A: return the raw source list

`availableStories` was not called. One `loadStories` call remained. Exit 1. Gradle reported `15 tests completed, 4 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-03T03:42:22.772Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-03T03:42:22.839Z` | 5 | 4 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-03T03:42:22.867Z` | 3 | 0 | 0 | 0 |
| Total |  | 15 | 4 | 0 | 0 |

Passed count: 11. All four failures were `AssertionError` values. There were 0 errors.

| Test | Assertion |
|---|---|
| TC-011 at line 20 | Expected `[active, open]`. Actual included `past`, `boundary`, `active`, and `open`. This violates REQ-003.2. |
| TC-013 at line 56 | The assertion at time `999` had passed. At time `1000`, expected `[later, open]` and got `[early, later, open]`. This violates REQ-003.4. |
| TC-014 at line 101 | The call-count assertions had passed. The second payload was expected as `[second-active]` and arrived as `[second-expired, second-active]`. This is the unfiltered state, not a call-count failure. |
| TC-015 at line 120 | Expected `[alpha-keep]` and got `[alpha-drop, alpha-keep]`. |

TC-012 passed because an empty list stays empty without filtering. TC-001 through TC-010 passed. The original source was restored before Mutation B.

### Mutation B: call `loadStories` twice and filter the first list

Exit 1. Gradle reported `15 tests completed, 1 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `StoriesSdkTest` | `2026-12-03T03:42:32.684Z` | 5 | 1 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-03T03:42:32.775Z` | 7 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-03T03:42:32.785Z` | 3 | 0 | 0 | 0 |
| Total |  | 15 | 1 | 0 | 0 |

Passed count: 14. The only failure was TC-014 at line 83:

```text
java.lang.AssertionError: REQ-003.5: the first request calls the source once
expected:<1> but was:<2>
```

The XML recorded a failure, not an error. `SequenceStorySource` had two scripted lists, so the extra call returned the second list and incremented `callCount`. It did not throw. The failure is the call-count assertion. The payload assertion later in the test did not run. This violates REQ-003.5. The other 14 tests passed. The original source was restored before Mutation C.

`SequenceStorySource` reads `responses[callCount]` and increments `callCount` only after that read succeeds. A call past the end of the script throws `IndexOutOfBoundsException` and leaves the count unchanged. That path was not the cause of this failure.

### Mutation C: reuse the first loaded list

The instance stored the first `loadStories` result and used it for later requests. Each request still called `availableStories` with that request's `currentTimeMillis`. Exit 1. Gradle reported `15 tests completed, 1 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `StoriesSdkTest` | `2026-12-03T03:42:41.102Z` | 5 | 1 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-03T03:42:41.184Z` | 7 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-03T03:42:41.195Z` | 3 | 0 | 0 | 0 |
| Total |  | 15 | 1 | 0 | 0 |

Passed count: 14. The only failure was TC-014 at line 96:

```text
java.lang.AssertionError: REQ-003.5: the second request calls the source one more time
expected:<2> but was:<1>
```

The first request's assertions had passed, so the first load and the first payload were accepted. The second payload assertion at line 101 did not run. TC-014 therefore shows the missing second invocation. It does not independently show that the stale list would have failed the payload assertion. TC-013 passed because its source returns the same stories on every call and the filter still received each timestamp. This violates REQ-003.5. The cache field was removed in the same `finally` step.

### Restored suite and both AAR files

`.\gradlew.bat :sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0. Before that command, `StoriesSDK.kt` had one `loadStories` call and returned `availableStories(...)`. `isExpired` still used `>=`. `availableStories` still used `expiresAtMillis == null || !isExpired(`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `StoriesSdkTest` | `2026-12-03T03:43:35.146Z` | 5 | 0 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-03T03:43:35.244Z` | 7 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-03T03:43:35.258Z` | 3 | 0 | 0 | 0 |
| Total |  | 15 | 0 | 0 | 0 |

Passed count: 15. `bundleDebugAar` and `bundleReleaseAar` both ran. `sdk-debug.aar` is 5821 bytes and `sdk-release.aar` is 5699 bytes.

`javap -c -p` on `StoriesSDK` inside the debug AAR shows a private `source` field, a constructor that stores its argument in that field, one `invokeinterface` of `StorySource.loadStories`, one `invokestatic` of `availableStories`, and `areturn`. There is no second load and no cache field.

## What the independent review verifies

- REQ-003.1 through REQ-003.6 hold for TC-011 through TC-015 on the restored source.
- REQ-001 and REQ-002 tests still pass on the same reports.
- TC-014's call-count assertion detects both an extra load and a missing second load.
- The filter bypass is detected by state assertions, including TC-014's payload assertion when the call count is still correct.

## What the independent review does not prove

The three mutations are not every SDK defect. A passing call count does not prove the payload assertion was evaluated. A stable test source hides extra loads and caches from state checks. `SequenceStorySource` does not count a call that fails because its script is exhausted. Source exceptions and device execution were not tested.
