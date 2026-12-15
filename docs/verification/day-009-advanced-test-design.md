# Day 009 verification

Date: 8 December 2026

Baseline commit: `0ea486ea92bd6f9d8908ba9980764cbbe76ca8c3`. The working tree was clean. That commit's accepted suite, from the Day 008 independent review, was 54 executed, 54 passed, 0 failed, 0 errors, and 0 skipped. This note does not replace that record.

Commands used the Gradle wrapper. Counts are JUnit XML attributes. Host names are omitted. No dependency or toolchain version was changed. `isExpired` was restored to `currentTime >= expiryTime` before the final command.

## New tests before the mutation

`.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks` exited 0.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesRelationTest` | `2026-12-07T22:05:24.443Z` | 2 | 0 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-07T22:05:24.484Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourcePairwiseTest` | `2026-12-07T22:05:24.511Z` | 6 | 0 | 0 | 0 |
| `HttpStorySourceSequenceTest` | `2026-12-07T22:05:24.894Z` | 1 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-07T22:05:25.917Z` | 32 | 0 | 0 | 0 |
| `PairwiseCoverageTest` | `2026-12-07T22:05:30.876Z` | 1 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-07T22:05:30.878Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryBoundaryTest` | `2026-12-07T22:05:30.886Z` | 8 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-07T22:05:30.897Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-07T22:05:30.899Z` | 7 | 0 | 0 | 0 |
| Total |  | 72 | 0 | 0 | 0 |

Passed count: 72.

New `@Test` methods: 6. JUnit executed 18 new cases because parameterized rows are separate XML tests: 8 boundary rows, 2 relation methods, 6 pairwise rows, 1 matrix check, and 1 sequence. 54 + 18 = 72. The 8 boundary rows and the 6 HTTP rows are the parameterized executions. The matrix check does not open a socket. The HTTP rows do.

## Prediction before the subtraction mutation

The contract result is signed comparison. The JVM subtraction result wraps modulo 2^64.

| Case | Mathematical comparison | Wrapped `current - expiry >= 0` | Expected detection |
|---|---|---|---|
| TC-055 equal minimum | `true` | `0 >= 0`, `true` | Stays green |
| TC-056 equal maximum | `true` | `0 >= 0`, `true` | Stays green |
| TC-057 maximum minus minimum | `true`, because the maximum is greater | The difference is 2^64 - 1, which wraps to `-1`. `-1 >= 0` is `false` | Fails |
| TC-058 minimum minus maximum | `false` | The difference is 1 - 2^64, which wraps to `1`. `1 >= 0` is `true` | Fails |
| TC-059 through TC-062 | `true`, `false`, `true`, `false` | The differences are `1` or `-1`. They fit in a `Long` | Stay green |
| TC-001 through TC-003 | The `1000` boundary | Those differences fit in a `Long` | Stay green |

## Mutation result

`return currentTime >= expiryTime` was replaced with `return currentTime - expiryTime >= 0L`. Tests were not edited. The task compiled. Exit 1. Gradle reported `72 tests completed, 2 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesRelationTest` | `2026-12-07T22:05:46.701Z` | 2 | 0 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-07T22:05:46.738Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourcePairwiseTest` | `2026-12-07T22:05:46.764Z` | 6 | 0 | 0 | 0 |
| `HttpStorySourceSequenceTest` | `2026-12-07T22:05:47.098Z` | 1 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-07T22:05:48.121Z` | 32 | 0 | 0 | 0 |
| `PairwiseCoverageTest` | `2026-12-07T22:05:53.044Z` | 1 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-07T22:05:53.047Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryBoundaryTest` | `2026-12-07T22:05:53.063Z` | 8 | 2 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-07T22:05:53.081Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-07T22:05:53.083Z` | 7 | 0 | 0 | 0 |
| Total |  | 72 | 2 | 0 | 0 |

Passed count: 70. Both failures were `AssertionError` at `StoryExpiryBoundaryTest.kt:24`. There were 0 errors.

TC-057 expected `true` and got `false`. TC-058 expected `false` and got `true`. The detecting cases match the prediction. The adjacent rows and the `1000` tests did not fail. The mutation did not survive.

The source line was restored in `finally` to `return currentTime >= expiryTime`.

## Final restored suite and both AAR files

`.\gradlew.bat :sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0. `checkDebugAarMetadata` and `checkReleaseAarMetadata` ran. Production behavior was unchanged, so the AAR sizes match the Day 008 restored build.

After the mutation, the pairwise test was given an explicit check that no extra request remains. Expired rows record two GETs: one for the SDK and one for the raw source. The mutation run above did not include that extra assertion. This final run does.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesRelationTest` | `2026-12-07T22:07:44.208Z` | 2 | 0 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-07T22:07:44.244Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourcePairwiseTest` | `2026-12-07T22:07:44.269Z` | 6 | 0 | 0 | 0 |
| `HttpStorySourceSequenceTest` | `2026-12-07T22:07:50.618Z` | 1 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-07T22:07:51.640Z` | 32 | 0 | 0 | 0 |
| `PairwiseCoverageTest` | `2026-12-07T22:07:56.552Z` | 1 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-07T22:07:56.554Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryBoundaryTest` | `2026-12-07T22:07:56.562Z` | 8 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-07T22:07:56.573Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-07T22:07:56.575Z` | 7 | 0 | 0 | 0 |
| Total |  | 72 | 0 | 0 | 0 |

Passed count: 72. `sdk-debug.aar` is 16870 bytes. `sdk-release.aar` is 16346 bytes.

## What this run does not prove

No coverage percentage was measured. Six pairwise rows are not twelve combinations. TC-063 and TC-064 use one catalog shape. Their exact lists use unique ids. The extra id-membership check would not notice a duplicate id. TC-072 is not a player state machine. The public publishing gate and the Android device gate remain unpassed. ADR-006 remains open.

Independent review, 9 December 2026: the eight boundary expectations are written in the parameter rows. The six HTTP rows cover the 16 value pairs and assert that six rows are fewer than the 12-row product. Unicode ids are JSON strings with no control characters. Expired rows call `loadStories` and expect the raw story, not only an empty `Success`. TC-072 uses one SDK instance and then records three GET requests. Servers are closed in `@After`, and `takeRequest` waits are 5 seconds and 1 second. No production behavior was changed by that review.

The review repeated the subtraction mutation on this suite, including the pairwise request-count assertion added after the 8 December mutation. Tests were not edited. Exit 1. 72 executed, 70 passed, 2 failed, 0 errors, 0 skipped. `StoryExpiryBoundaryTest` at `2026-12-09T11:48:20.970Z` had 8 tests and 2 failures. TC-057 expected `true` and got `false`. TC-058 expected `false` and got `true`. Both were `AssertionError` at `StoryExpiryBoundaryTest.kt:24`. TC-055, TC-056, and TC-059 through TC-062 passed. The other nine classes had 0 failures. SHA-256 `fbba2822a191360ebacb576d2598b6246a2b9694a7778f19129f2874ffa081e7` matched after restoration, 374 bytes. The line is `return currentTime >= expiryTime`. The historical 8 December counts above are unchanged.

After that restoration, `.\gradlew.bat :sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0. `checkDebugAarMetadata` and `checkReleaseAarMetadata` ran. 72 executed, 72 passed, 0 failed, 0 errors, 0 skipped. `StoryExpiryBoundaryTest` at `2026-12-09T11:49:13.694Z` had 8 tests and 0 failures. `HttpStorySourceTest` at `2026-12-09T11:49:21.160Z` had 32 tests and 0 failures. The other class timestamps are `2026-12-09T11:49:13.722Z`, `2026-12-09T11:49:13.733Z`, `2026-12-09T11:49:13.748Z`, `2026-12-09T11:49:20.133Z`, `2026-12-09T11:49:26.152Z`, `2026-12-09T11:49:26.153Z`, `2026-12-09T11:49:26.156Z`, and `2026-12-09T11:49:26.158Z`. `sdk-debug.aar` is 16870 bytes. `sdk-release.aar` is 16346 bytes. Production behavior was unchanged.
