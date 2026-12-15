# Verification: REQ-004 error handling

Date: 4 December 2026

Counts come from the JUnit XML `tests`, `failures`, `errors`, and `skipped` attributes for `:sdk:testDebugUnitTest --rerun-tasks`. Host names and user paths are omitted. Tests were not edited during the mutations. `Story`, `isExpired`, and `availableStories` were not edited.

## Baseline before this change

HEAD was `3b41d4aa4c8352995169ca9b6be2cb68970f3a83`, and the worktree was clean. `StoriesSDK` had only `getAvailableStories`.

`:sdk:testDebugUnitTest --rerun-tasks` exited 0.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-04T14:50:54.346Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-04T14:50:54.379Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-04T14:50:54.385Z` | 3 | 0 | 0 | 0 |
| Total |  | 15 | 0 | 0 | 0 |

Passed count: 15. TC-001 through TC-015 passed. `StoryLoadTest` did not exist yet.

## Passing implementation

`:sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-04T14:51:34.778Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-04T14:51:34.811Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-04T14:51:34.815Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-04T14:51:34.818Z` | 7 | 0 | 0 | 0 |
| Total |  | 22 | 0 | 0 | 0 |

Passed count: 22. TC-001 through TC-022 had no failure element.

Artifacts from that build: `sdk-debug.aar` 9343 bytes, `sdk-release.aar` 9129 bytes.

## Mutation A — silent empty success

The `Failure` return was replaced with `return StoryLoadResult.Success(emptyList())`. The catch type stayed `StorySourceException`. Tests were not edited. `:sdk:testDebugUnitTest --rerun-tasks` exited 1. Gradle reported `22 tests completed, 3 failed`. The task compiled. This was not a compilation failure.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-04T14:51:59.080Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-04T14:51:59.114Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-04T14:51:59.118Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-04T14:51:59.122Z` | 7 | 3 | 0 | 0 |
| Total |  | 22 | 3 | 0 | 0 |

Passed count: 19. Failed tests:

| Test | Assertion reached | Message | Not reached |
|---|---|---|---|
| TC-018 | `assertEquals` at `StoryLoadTest.kt:46` | `REQ-004.3: StorySourceException is an expected operational failure expected:<...Failure...> but was:<Success(stories=[])>` | No later assertion in that test |
| TC-020 | `assertEquals` on the result at `StoryLoadTest.kt:76` | `REQ-004.3: the expected exception becomes Failure expected:<...Failure...> but was:<Success(stories=[])>` | The attempt-count assertion |
| TC-021 | `assertEquals` on the first result at `StoryLoadTest.kt:101` | `REQ-004.3: the first request reports Failure expected:<...Failure...> but was:<Success(stories=[])>` | The second-payload assertion and the attempt-count assertion |

The failure type was `java.lang.AssertionError`. The stack frames name the test lines above. They do not contain a `StorySourceException` frame, because the SDK returned a value instead of throwing.

TC-016, TC-017, TC-019, TC-022, and TC-001 through TC-015 passed. TC-017 stays green because its source really returns an empty list. This run violates REQ-004.3. It does not show that the attempt counter would have failed.

Original source bytes were restored in a `finally` step. The restored file matched the pre-mutation bytes. Length 1348.

## Mutation B — catch Exception

After restoration, only the catch type changed, from `StorySourceException` to `Exception`. Tests were not edited. `:sdk:testDebugUnitTest --rerun-tasks` exited 1. Gradle reported `22 tests completed, 1 failed`. The task compiled.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-04T14:52:12.357Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-04T14:52:12.362Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-04T14:52:12.366Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-04T14:52:12.316Z` | 7 | 1 | 0 | 0 |
| Total |  | 22 | 1 | 0 | 0 |

Passed count: 21. TC-019 failed at `StoryLoadTest.kt:58` with `java.lang.AssertionError: expected java.lang.IllegalStateException to be thrown, but nothing was thrown`. The stack includes `org.junit.Assert.assertThrows` and the test line. `assertSame` did not run.

TC-019 is the test that detects this swallow. TC-018 stayed green because `StorySourceException` is an `Exception`, so the broader catch still returns `Failure`. This violates REQ-004.4. It does not violate the assertion in REQ-004.3.

Original bytes were restored again. Match was true. Length 1348.

## Mutation C — sticky Failure

After restoration, a private flag was set on the first `StorySourceException`. A later `loadAvailableStories` call returned `Failure` immediately and did not call `loadStories`. The catch type stayed `StorySourceException`. Tests were not edited. `:sdk:testDebugUnitTest --rerun-tasks` exited 1. Gradle reported `22 tests completed, 1 failed`. The task compiled.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-04T14:52:26.543Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-04T14:52:26.548Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-04T14:52:26.553Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-04T14:52:26.498Z` | 7 | 1 | 0 | 0 |
| Total |  | 22 | 1 | 0 | 0 |

Passed count: 21. TC-021 failed at `StoryLoadTest.kt:106`:

`REQ-004.6: the second request returns the fresh filtered payload expected:<Success(stories=[Story(id=recovered, expiresAtMillis=5000)])> but was:<...Failure...>`

The first-result assertion had already passed. The attempt-count assertion did not run. This shows the persistent `Failure`. It does not independently show that the attempt counter stayed at 1. TC-018 and TC-020 stayed green because a single request still returned `Failure` after one attempt. This violates REQ-004.6.

Original bytes were restored. Match was true. Length 1348.

## Final restored run

`:sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-04T14:52:38.839Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-04T14:52:38.844Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-04T14:52:38.847Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-04T14:52:38.804Z` | 7 | 0 | 0 | 0 |
| Total |  | 22 | 0 | 0 | 0 |

Passed count: 22.

Artifacts: `sdk-debug.aar` 9343 bytes, `sdk-release.aar` 9129 bytes.

`javap -c -p` on `StoriesSDK` inside the debug AAR shows:

- One field, `source`. No failure flag.
- `getAvailableStories` calls `loadStories` once and `availableStories` once, and has no exception table.
- `loadAvailableStories` calls `loadStories` once. The exception table covers that call and names `com.mobilesdkqualitylab.sdk.StorySourceException` only. The handler returns `StoryLoadResult$Failure.INSTANCE`. The path after the handler calls `availableStories` once and returns `Success`.

The source catch is `catch (_: StorySourceException)` and returns `StoryLoadResult.Failure`.

These three mutations do not prove the suite would catch every other defect. TC-017 does not detect a silent empty success. TC-018 does not detect a broader catch. The attempt-count assertions in TC-020 and TC-021 were not reached in the runs that failed earlier in those tests.

## Independent review

Date: 4 December 2026. Baseline commit `3b41d4aa4c8352995169ca9b6be2cb68970f3a83`. The reviewer reran `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks` before changing tests.

### Original suite

Exit 0. 22 executed, 22 passed, 0 failed, 0 errors, 0 skipped.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-04T15:21:35.790Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-04T15:21:35.823Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-04T15:21:35.827Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-04T15:21:35.830Z` | 7 | 0 | 0 | 0 |
| Total |  | 22 | 0 | 0 | 0 |

Successful requests did not assert an attempt count. TC-016 and TC-017 now do. `FixedListSource` increments `attemptCount` before it returns. The number of test methods stayed 22. The updated suite also exited 0 with 22 executed, 22 passed, 0 failed, 0 errors, and 0 skipped, at `2026-12-04T15:21:56.650Z`, `2026-12-04T15:21:56.687Z`, `2026-12-04T15:21:56.691Z`, and `2026-12-04T15:21:56.696Z`.

The mutations below started from that updated suite. Tests were not edited during the mutations. `isExpired` and `availableStories` were not edited. Each defect was removed before the next command. Every defective version compiled.

### Mutation A: `Success(emptyList())` instead of `Failure`

Exit 1. Gradle reported `22 tests completed, 3 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-04T15:22:59.053Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-04T15:22:59.086Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-04T15:22:59.090Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-04T15:22:59.093Z` | 7 | 3 | 0 | 0 |
| Total |  | 22 | 3 | 0 | 0 |

Passed count: 19. All three failures were `AssertionError`. The messages said `expected:<...Failure...> but was:<Success(stories=[])>`. TC-018 failed at line 58. TC-020 failed at line 88, so its attempt-count assertion did not run. TC-021 failed at line 113, so the recovery assertions did not run. TC-016 and TC-017 stayed green. The assertion messages do not contain a `StorySourceException` stack. This violates REQ-004.3.

### Mutation B: catch `Exception`

Exit 1. Gradle reported `22 tests completed, 1 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `StoryLoadTest` | `2026-12-04T15:23:04.074Z` | 7 | 1 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-04T15:23:04.118Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-04T15:23:04.122Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-04T15:23:04.125Z` | 3 | 0 | 0 | 0 |
| Total |  | 22 | 1 | 0 | 0 |

Passed count: 21. TC-019 failed at line 70: `expected java.lang.IllegalStateException to be thrown, but nothing was thrown`. `assertSame` did not run. TC-018 stayed green. This violates REQ-004.4. It does not show that every unexpected throwable is a defect in the SDK. It shows that this `IllegalStateException` was swallowed.

### Mutation C: sticky `Failure`

Exit 1. Gradle reported `22 tests completed, 1 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `StoryLoadTest` | `2026-12-04T15:23:08.658Z` | 7 | 1 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-04T15:23:08.713Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-04T15:23:08.721Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-04T15:23:08.725Z` | 3 | 0 | 0 | 0 |
| Total |  | 22 | 1 | 0 | 0 |

Passed count: 21. TC-021 failed at line 118. The first result was `Failure`. The second result was `Failure` instead of `Success(stories=[Story(id=recovered, expiresAtMillis=5000)])`. The attempt-count assertion did not run. This violates REQ-004.6. It does not independently show that the counter stayed at 1.

### Mutation D: a second attempt after `StorySourceException`

The catch called `loadStories` again. If that second call also threw `StorySourceException`, the method returned `Failure`. If the second call returned a list, the method still returned `Failure`, so the result type stayed a failure while the attempt count changed. Exit 1. Gradle reported `22 tests completed, 2 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `StoryLoadTest` | `2026-12-04T15:23:13.126Z` | 7 | 2 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-04T15:23:13.165Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-04T15:23:13.169Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-04T15:23:13.173Z` | 3 | 0 | 0 | 0 |
| Total |  | 22 | 2 | 0 | 0 |

Passed count: 20. There were 0 errors.

TC-020 failed at line 93, the attempt-count assertion: `REQ-004.5: the failed request still attempted the source once expected:<1> but was:<2>`. The `Failure` assertion above it had passed. TC-020 therefore detects the extra attempted invocation through the attempt-count assertion.

TC-021 failed at line 123: `expected:<2> but was:<3>`. Its `Failure` assertion and its `Success` assertion had both passed. The extra attempt on the first failure consumed the scripted success response, and the second request made a third attempt. This violates REQ-004.5.

### Restored suite and both AAR files

`.\gradlew.bat :sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0. Before that command, `StoriesSDK` again caught only `StorySourceException`, returned `Failure`, and called `loadStories` once in each public method.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `StoryLoadTest` | `2026-12-04T15:23:41.355Z` | 7 | 0 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-04T15:23:41.393Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-04T15:23:41.398Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-04T15:23:41.402Z` | 3 | 0 | 0 | 0 |
| Total |  | 22 | 0 | 0 | 0 |

Passed count: 22. `sdk-debug.aar` is 9343 bytes and `sdk-release.aar` is 9129 bytes.

`javap -c -p -v` on `StoriesSDK` inside the debug AAR shows one `loadStories` call in `getAvailableStories` and no exception table on that method. `loadAvailableStories` calls `loadStories` once. Its exception table covers that call and names only `com.mobilesdkqualitylab.sdk.StorySourceException`. The handler returns `StoryLoadResult$Failure.INSTANCE`. The path after the handler calls `availableStories` and constructs `Success`.

## What the independent review does not prove

These four mutations are not every error-handling defect. TC-017 still does not detect a source failure mapped to empty `Success`. TC-018 does not detect a wider catch. Mutation C did not reach the attempt counter. `Failure` still carries no diagnostic payload. Device execution was not tested.
