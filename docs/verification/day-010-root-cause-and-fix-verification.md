# Day 010 verification

Date: 9 December 2026

Stage A commit: `d38bf35cd786373131c4778b8e6cae20bdb889cd`. The message is `test: expand SDK verification with advanced test design techniques`. The working tree was clean after that commit. Its suite is 72 executed tests. Counts below are JUnit XML attributes. Host names are omitted.

Dependencies were not changed: Gradle 9.6.1, Android Gradle Plugin 9.5.3, Kotlin Gradle Plugin 2.2.10, OkHttp 5.4.0, kotlinx-serialization-json 1.9.0, MockWebServer `mockwebserver3` 5.4.0, JUnit 4.13.2, compileSdk 36, minSdk 24, Java 21.

## New tests before the simulated mutation

`.\gradlew.bat :sdk:testDebugUnitTest --tests com.mobilesdkqualitylab.sdk.HttpStorySourceLiteralTest --tests com.mobilesdkqualitylab.sdk.HttpStorySourceFailurePhaseTest --rerun-tasks` exited 0.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `HttpStorySourceFailurePhaseTest` | `2026-12-09T11:52:26.008Z` | 5 | 0 | 0 | 0 |
| `HttpStorySourceLiteralTest` | `2026-12-09T11:52:27.778Z` | 1 | 0 | 0 | 0 |

Standard output:

- TC-074 `headersCode=200`
- TC-075 `StorySourceException`, cause `java.net.SocketTimeoutException`, `headersCode=200`
- TC-076 `StorySourceException`, cause `null`, `headersCode=504` on the first version of the test, which read the listener after both calls
- TC-077 `headersAfterFailure=200`
- TC-078 `headersCode=null`

The standard error was the known unmocked `android.util.Log.isLoggable` warning. TC-076 was then changed to snapshot the listener after the result call. The final suite section is the evidence for that snapshot.

## Simulated unwrapped IOException

The prediction was already in INV-004. The `IOException` catch rethrew the exception. Tests were not edited. Exit 1. Gradle reported `78 tests completed, 5 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `HttpStorySourceFailurePhaseTest` | `2026-12-09T11:53:35.373Z` | 5 | 4 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-09T11:53:44.164Z` | 32 | 1 | 0 | 0 |
| Total across all classes |  | 78 | 5 | 0 | 0 |

Passed count: 73. XML `errors` was 0. The five results were `failures`.

TC-074, TC-077, and TC-078 failed with `java.net.SocketTimeoutException: timeout` before the `Failure` assertion. TC-034 failed the same way at `HttpStorySourceTest.kt:222`. TC-075 failed with `AssertionError`: expected `StorySourceException` but was `SocketTimeoutException`. The cause assertion in TC-075 did not run. TC-076 did not fail.

SHA-256 `84c3e41352647ca45c3e9a2cad6ba083188d3153f78985913f29300b38a648fb` matched after restoration, 4558 bytes. The source again wraps the `IOException` with the message `The story request failed.`

## Timeout repeats

Three forced filtered runs. Each command was `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks` with the failure-phase class and the TC-034 method. Each exited 0. Each failure-phase XML had 5 tests, 0 failures, 0 errors. Each filtered `HttpStorySourceTest` XML had 1 test, 0 failures. That one test is TC-034, because the filter excluded the other methods. These three XML files are not the full suite.

| Run | Failure-phase timestamp | TC-034 timestamp |
|---|---|---|
| 1 | `2026-12-09T11:54:17.076Z` | `2026-12-09T11:54:19.022Z` |
| 2 | `2026-12-09T11:54:30.027Z` | `2026-12-09T11:54:32.336Z` |
| 3 | `2026-12-09T11:54:43.067Z` | `2026-12-09T11:54:45.115Z` |

Three passes do not prove a later run cannot fail. The exception message was not asserted.

## What this note does not prove

No production defect was found in the HTTP failure paths. The unwrapped `IOException` was inserted and removed. ADR-006 remains open. The publishing gate and the device gate remain unpassed. Git bisect, an interactive debugger, Logcat, and a profiler were not run.

## Final restored suite and both AAR files

After the snapshot change in TC-076 and the documentation, `.\gradlew.bat :sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0. `checkDebugAarMetadata` and `checkReleaseAarMetadata` ran. 78 executed, 78 passed, 0 failed, 0 errors, 0 skipped.

| Suite | Timestamp | Executed | Failed |
|---|---|---:|---:|
| `AvailableStoriesRelationTest` | `2026-12-09T11:56:35.129Z` | 2 | 0 |
| `AvailableStoriesTest` | `2026-12-09T11:56:35.180Z` | 7 | 0 |
| `HttpStorySourceFailurePhaseTest` | `2026-12-09T11:56:35.194Z` | 5 | 0 |
| `HttpStorySourceLiteralTest` | `2026-12-09T11:56:37.227Z` | 1 | 0 |
| `HttpStorySourcePairwiseTest` | `2026-12-09T11:56:37.280Z` | 6 | 0 |
| `HttpStorySourceSequenceTest` | `2026-12-09T11:56:43.388Z` | 1 | 0 |
| `HttpStorySourceTest` | `2026-12-09T11:56:44.418Z` | 32 | 0 |
| `PairwiseCoverageTest` | `2026-12-09T11:56:49.346Z` | 1 | 0 |
| `StoriesSdkTest` | `2026-12-09T11:56:49.349Z` | 5 | 0 |
| `StoryExpiryBoundaryTest` | `2026-12-09T11:56:49.358Z` | 8 | 0 |
| `StoryExpiryTest` | `2026-12-09T11:56:49.371Z` | 3 | 0 |
| `StoryLoadTest` | `2026-12-09T11:56:49.374Z` | 7 | 0 |
| Total |  | 78 | 0 |

TC-076 standard output on this run: `cause=null`, `headersAfterResult=504`, `headersAfterLegacy=504`. TC-074 `headersCode=200`. TC-075 cause `java.net.SocketTimeoutException`, `headersCode=200`. TC-078 `headersCode=null`. TC-077 `headersAfterFailure=200`.

`sdk-debug.aar` is 16870 bytes. `sdk-release.aar` is 16346 bytes. Production behavior was unchanged, so the sizes match the Day 009 build. The final tree was not committed.

## Independent acceptance, 9 December 2026

The review replaced the single mutable `headersCode` with an append-only `headerCodes` list. A later call can no longer erase an earlier code. TC-077 now records two GET requests to `/v1/stories` and asserts that a third request does not arrive. That count belongs to this recovery sequence. It is not a new rule for every SDK call. TC-078 asserts an empty list for the header-delay fixture and says that empty list does not classify every other transport failure.

`.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks` then exited 0. 78 executed, 0 failed, 0 errors, 0 skipped.

| Suite | Timestamp | Executed | Failed |
|---|---|---:|---:|
| `AvailableStoriesRelationTest` | `2026-12-09T14:45:53.206Z` | 2 | 0 |
| `AvailableStoriesTest` | `2026-12-09T14:45:53.267Z` | 7 | 0 |
| `HttpStorySourceFailurePhaseTest` | `2026-12-09T14:45:53.285Z` | 5 | 0 |
| `HttpStorySourceLiteralTest` | `2026-12-09T14:45:56.147Z` | 1 | 0 |
| `HttpStorySourcePairwiseTest` | `2026-12-09T14:45:56.201Z` | 6 | 0 |
| `HttpStorySourceSequenceTest` | `2026-12-09T14:46:02.317Z` | 1 | 0 |
| `HttpStorySourceTest` | `2026-12-09T14:46:03.343Z` | 32 | 0 |
| `PairwiseCoverageTest` | `2026-12-09T14:46:08.274Z` | 1 | 0 |
| `StoriesSdkTest` | `2026-12-09T14:46:08.277Z` | 5 | 0 |
| `StoryExpiryBoundaryTest` | `2026-12-09T14:46:08.289Z` | 8 | 0 |
| `StoryExpiryTest` | `2026-12-09T14:46:08.308Z` | 3 | 0 |
| `StoryLoadTest` | `2026-12-09T14:46:08.312Z` | 7 | 0 |
| Total |  | 78 | 0 |

Standard output: TC-074 `headerCodes=[200]`. TC-075 cause `java.net.SocketTimeoutException`, `headerCodes=[200]`. TC-076 cause `null`, `headerCodes=[504, 504]`. TC-077 `headerCodes=[200, 200]`. TC-078 `headerCodes=[]`.

The same `IOException` catch was changed again to `throw exception`, then restored from the original bytes in a `finally` block. SHA-256 `84c3e41352647ca45c3e9a2cad6ba083188d3153f78985913f29300b38a648fb` matched, 4558 bytes. Gradle exited 1 and reported `78 tests completed, 5 failed`.

| Suite | Timestamp | Executed | Failed | Errors |
|---|---|---:|---:|---:|
| `HttpStorySourceFailurePhaseTest` | `2026-12-09T14:47:29.783Z` | 5 | 4 | 0 |
| `HttpStorySourceTest` | `2026-12-09T14:47:38.534Z` | 32 | 1 | 0 |
| Total across all classes |  | 78 | 5 | 0 |

Passed count: 73. XML `errors` stayed 0. The five results were `failures`.

TC-074 failed at `HttpStorySourceFailurePhaseTest.kt:47` with `java.net.SocketTimeoutException: timeout` before the `Failure` assertion. TC-077 failed the same way at line 145. TC-078 failed the same way at line 191. TC-034 failed the same way at `HttpStorySourceTest.kt:222`. TC-075 failed at line 70 with `AssertionError`: expected `StorySourceException` but was `SocketTimeoutException`. The cause assertion in TC-075 did not run. TC-076 stayed green. The message text `timeout` is still not the oracle.

After restoration, `.\gradlew.bat :sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0. `checkDebugAarMetadata` and `checkReleaseAarMetadata` ran. 78 executed, 0 failed, 0 errors, 0 skipped.

| Suite | Timestamp | Executed | Failed |
|---|---|---:|---:|
| `HttpStorySourceFailurePhaseTest` | `2026-12-09T14:48:37.356Z` | 5 | 0 |
| `HttpStorySourceTest` | `2026-12-09T14:48:40.076Z` | 32 | 0 |
| `AvailableStoriesRelationTest` | `2026-12-09T14:48:45.025Z` | 2 | 0 |
| `AvailableStoriesTest` | `2026-12-09T14:48:45.028Z` | 7 | 0 |
| `HttpStorySourceLiteralTest` | `2026-12-09T14:48:45.031Z` | 1 | 0 |
| `HttpStorySourcePairwiseTest` | `2026-12-09T14:48:45.053Z` | 6 | 0 |
| `HttpStorySourceSequenceTest` | `2026-12-09T14:48:51.133Z` | 1 | 0 |
| `PairwiseCoverageTest` | `2026-12-09T14:48:52.147Z` | 1 | 0 |
| `StoriesSdkTest` | `2026-12-09T14:48:52.149Z` | 5 | 0 |
| `StoryExpiryBoundaryTest` | `2026-12-09T14:48:52.155Z` | 8 | 0 |
| `StoryExpiryTest` | `2026-12-09T14:48:52.166Z` | 3 | 0 |
| `StoryLoadTest` | `2026-12-09T14:48:52.168Z` | 7 | 0 |
| Total |  | 78 | 0 |

The restored standard output matches the baseline above. `sdk-debug.aar` is 16870 bytes. `sdk-release.aar` is 16346 bytes. The three earlier filtered timeout runs remain a sample of three. They do not prove the tests can never flake. Decision: GO.
