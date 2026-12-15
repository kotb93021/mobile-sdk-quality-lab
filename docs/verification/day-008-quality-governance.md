# Day 008 verification

Date: 7 December 2026

Command for each suite below: `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks`, except the final run, which also assembled both AARs. Counts are JUnit XML attributes. The starting commit was `047cf079f39e7409dbcead305db63a7eba0bd485`. No toolchain version was changed.

## Baseline before the new tests

Exit 0. 50 executed, 50 passed, 0 failed, 0 errors, 0 skipped. That is 22 earlier local tests plus 28 methods in `HttpStorySourceTest`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-07T19:34:18.197Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-07T19:34:18.284Z` | 28 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-07T19:34:23.810Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-07T19:34:23.816Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-07T19:34:23.820Z` | 7 | 0 | 0 | 0 |
| Total |  | 50 | 0 | 0 | 0 |

No intentional mutation was present in that tree.

## Suite after TC-051 through TC-054

The four tests were added because the 50-test suite did not already cover them. TC-006 filters an all-expired list without HTTP. TC-025 is an empty array. TC-035 recovers after HTTP 500. No earlier test placed a valid story before an invalid story, recovered after `{`, or sent a query string.

Exit 0. 54 executed, 54 passed, 0 failed, 0 errors, 0 skipped.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-07T19:36:32.727Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-07T19:36:32.956Z` | 32 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-07T19:36:38.666Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-07T19:36:38.674Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-07T19:36:38.679Z` | 7 | 0 | 0 | 0 |
| Total |  | 54 | 0 | 0 | 0 |

The production parser was not changed to make these tests pass. It already failed the whole catalog on the first invalid story, and it already filtered an all-expired list to empty `Success`.

## Partial-catalog mutation

Starting from that 54-test passing suite, `return stories.map(::parseStory)` was replaced with a loop that caught `StorySourceException` and skipped the element. Tests were not edited. The task compiled. Exit 1. Gradle reported `54 tests completed, 11 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-07T19:37:38.370Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-07T19:37:38.482Z` | 32 | 11 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-07T19:37:44.269Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-07T19:37:44.276Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-07T19:37:44.280Z` | 7 | 0 | 0 | 0 |
| Total |  | 54 | 11 | 0 | 0 |

Passed count: 43. All 11 failures were `AssertionError` in `HttpStorySourceTest`.

TC-052 at line 580 expected `Failure` and got `Success(stories=[Story(id=kept, expiresAtMillis=5000)])`. That actual value is the partial catalog. It violates the all-or-nothing clarification of REQ-005.7.

These tests expected `Failure` and got `Success(stories=[])`: TC-031 line 170, TC-032 line 184, TC-033 line 198, TC-041 line 366, TC-042 line 380, TC-043 line 394, TC-044 line 408, TC-045 line 426, TC-046 line 452, and TC-047 line 466. They show that an invalid story did not fail the load. They do not show a returned prefix. TC-045 did not reach the assertion for the integer below `Long.MIN_VALUE` or the `NumberFormatException` cause assertion.

The original bytes were restored in `finally`. SHA-256 `7f5a614d4f54841b15df3add8fa4d8922258efb890a5c86431720ad3a0a63da3` matched, 3435 bytes. The restored file uses `stories.map(::parseStory)`. The `SerializationException` catch around the document parse and the `NumberFormatException` catch around `toLong()` were already there. The per-story `StorySourceException` catch was not left in the file.

## Final restored suite and both AAR files

After restoration, the only production edit still present is a KDoc clarification in `HttpStorySource`. It distinguishes one `execute` from one physical request. It does not change client construction or parsing.

`.\gradlew.bat :sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0. `checkDebugAarMetadata` and `checkReleaseAarMetadata` ran in that build.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `HttpStorySourceTest` | `2026-12-07T19:42:59.512Z` | 32 | 0 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-07T19:43:09.317Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-07T19:43:09.342Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-07T19:43:09.376Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-07T19:43:09.398Z` | 7 | 0 | 0 | 0 |
| Total |  | 54 | 0 | 0 | 0 |

`sdk-debug.aar` is 16870 bytes. `sdk-release.aar` is 16346 bytes. The 5 December restored sizes were 16866 and 16354. Those earlier sizes are not this build.

## What this run does not prove

The suite does not run on an Android device. It does not call a production API. It does not choose ADR-006. It does not prove that HTTP 503 with `Retry-After: 0` sends only one packet. A passing JVM suite is not the publishing gate and not the device-release gate.

## Independent acceptance review

Date: 8 December 2026. The 7 December tables above stay as the original record. This section is a second run of the same worktree, before the Day 008 commit.

`.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks` exited 0. 54 executed, 54 passed, 0 failed, 0 errors, and 0 skipped.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-07T22:02:35.397Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-07T22:02:35.446Z` | 32 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-07T22:02:40.708Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-07T22:02:40.712Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-07T22:02:40.714Z` | 7 | 0 | 0 | 0 |
| Total |  | 54 | 0 | 0 | 0 |

The partial-catalog mutation again replaced `stories.map(::parseStory)` with a loop that caught `StorySourceException` and skipped that story. Tests were not edited. The task compiled. Exit 1. Gradle reported `54 tests completed, 11 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-07T22:02:57.515Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-07T22:02:57.567Z` | 32 | 11 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-07T22:03:02.827Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-07T22:03:02.830Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-07T22:03:02.833Z` | 7 | 0 | 0 | 0 |
| Total |  | 54 | 11 | 0 | 0 |

Passed count: 43. All 11 failures were `AssertionError`. There were 0 errors.

TC-052 at line 580 expected `Failure` and got `Success(stories=[Story(id=kept, expiresAtMillis=5000)])`. That actual value is the valid story that came before the numeric id. It is the partial catalog.

These tests expected `Failure` and got `Success(stories=[])`: TC-031 line 170, TC-032 line 184, TC-033 line 198, TC-041 line 366, TC-042 line 380, TC-043 line 394, TC-044 line 408, TC-045 line 426, TC-046 line 452, and TC-047 line 466. Those catalogs contained only invalid stories, so skipping them left an empty list. That is a different observation from TC-052.

The original file was restored in `finally`. SHA-256 `7f5a614d4f54841b15df3add8fa4d8922258efb890a5c86431720ad3a0a63da3` matched. The file again contains `stories.map(::parseStory)`.

`.\gradlew.bat :sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` then exited 0. `checkDebugAarMetadata` and `checkReleaseAarMetadata` ran.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `HttpStorySourceTest` | `2026-12-07T22:03:17.403Z` | 32 | 0 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-07T22:03:22.581Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-07T22:03:22.584Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-07T22:03:22.588Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-07T22:03:22.591Z` | 7 | 0 | 0 | 0 |
| Total |  | 54 | 0 | 0 | 0 |

Passed count: 54. `sdk-debug.aar` is 16870 bytes and `sdk-release.aar` is 16346 bytes. The public publishing gate and the Android device gate remain unpassed. ADR-006 remains open. No retry code was added.
