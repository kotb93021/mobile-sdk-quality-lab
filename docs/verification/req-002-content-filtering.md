# Verification: REQ-002 content filtering

Date: 3 December 2026

Counts come from the JUnit XML reports for `testDebugUnitTest`. Host names are omitted. REQ-001 behavior was not edited.

## Baseline before this change

HEAD was `229095ea45c1092d13880e0781a40df5b9b10825`, and the worktree was clean.

`:sdk:testDebugUnitTest --rerun-tasks` exited 0. `StoryExpiryTest` at `2026-12-02T22:34:49.547Z` reported 3 executed, 0 failures, 0 errors, and 0 skipped. TC-001, TC-002, and TC-003 passed.

## Passing implementation

`:sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0. Both debug and release Kotlin compilation and both AAR bundle tasks ran.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-02T22:35:18.646Z` | 7 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-02T22:35:18.679Z` | 3 | 0 | 0 | 0 |
| Total |  | 10 | 0 | 0 | 0 |

Passed count: 10. TC-001 through TC-010 each had no failure element.

Artifacts from that build: `sdk-debug.aar` 4510 bytes, `sdk-release.aar` 4408 bytes.

## Controlled defect

Protocol P11. The null check was temporarily changed from `expiresAtMillis == null || !isExpired(...)` to `expiresAtMillis != null && !isExpired(...)`. No test was edited. `:sdk:testDebugUnitTest --rerun-tasks` exited 1. Gradle reported `10 tests completed, 2 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-02T22:35:29.626Z` | 7 | 2 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-02T22:35:29.668Z` | 3 | 0 | 0 | 0 |
| Total |  | 10 | 2 | 0 | 0 |

Passed count: 8.

TC-008 failed at `AvailableStoriesTest.kt:75`:

```text
java.lang.AssertionError: REQ-002.3: null means no expiration, so the open story stays available
expected:<[Story(id=open, expiresAtMillis=null)]> but was:<[]>
```

The open story was removed because the mutated condition treats null as not available.

TC-009 failed at `AvailableStoriesTest.kt:92`:

```text
java.lang.AssertionError: REQ-002.4: included ids stay zebra, apple, mango rather than a sorted order
expected:<[Story(id=zebra, expiresAtMillis=5000), Story(id=apple, expiresAtMillis=null), Story(id=mango, expiresAtMillis=1001)]>
but was:<[Story(id=zebra, expiresAtMillis=5000), Story(id=mango, expiresAtMillis=1001)]>
```

`apple` has a null expiration time, so the same defect deleted it. The actual list was shorter. That failure shows a missing story. It does not, by itself, show that TC-009 can detect the same stories arranged in the wrong order.

TC-004, TC-005, TC-006, TC-007, TC-010, TC-001, TC-002, and TC-003 passed. They do not depend on keeping a null expiration time.

The original source bytes were written back in a `finally` step before the next test command. The restored line is `expiresAtMillis == null || !isExpired(`.

## Restored suite and artifacts

`:sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-02T22:35:40.013Z` | 7 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-02T22:35:40.047Z` | 3 | 0 | 0 | 0 |
| Total |  | 10 | 0 | 0 | 0 |

Passed count: 10. `bundleDebugAar` and `bundleReleaseAar` executed again. Artifact sizes were again 4510 and 4408 bytes.

`javap` on `StoryAvailabilityKt` inside the restored debug AAR shows `ifnull` jumping to the include path, then a call to `isExpired`, then `ifne` jumping to the exclude path. Null expiration times are included. Expired stories are excluded.

## What this verifies

- REQ-002.1 through REQ-002.6 hold for the seven designed cases.
- REQ-001 tests still pass.
- TC-008 and TC-009 can detect a filter that drops null expiration times.

## Independent review

Date: 3 December 2026. Baseline commit `229095ea45c1092d13880e0781a40df5b9b10825`. The reviewer reran `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks` and read the JUnit XML attributes. No test file was edited. Each defect started from the correct `expiresAtMillis == null || !isExpired(...)` filter and was removed before the next command.

### Passing baseline

Exit 0.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-02T22:57:42.635Z` | 7 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-02T22:57:42.675Z` | 3 | 0 | 0 | 0 |
| Total |  | 10 | 0 | 0 | 0 |

Passed count: 10. TC-001 through TC-010 had no failure element.

### Mutation A: exclude null expiration times

The condition was changed to `expiresAtMillis != null && !isExpired(...)`. Exit 1. Gradle reported `10 tests completed, 2 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-02T22:58:21.843Z` | 7 | 2 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-02T22:58:21.884Z` | 3 | 0 | 0 | 0 |
| Total |  | 10 | 2 | 0 | 0 |

Passed count: 8.

TC-008 failed at `AvailableStoriesTest.kt:75`. Expected `[Story(id=open, expiresAtMillis=null)]`. Actual `[]`. The violated requirement is REQ-002.3.

TC-009 failed at `AvailableStoriesTest.kt:92`. Expected `zebra`, `apple`, `mango`. Actual `zebra`, `mango`. `apple` was absent, so this failure still comes from the null defect. It is not evidence about ordering. TC-004, TC-005, TC-006, TC-007, TC-010, and TC-001 through TC-003 passed.

The original source was restored before Mutation B. The restored file matched the source captured before Mutation A.

### Mutation B: sort the same stories by id

Only `.sortedBy { it.id }` was appended to the filter result. The null check and the `isExpired` call stayed in place. No story was removed or replaced. Exit 1. Gradle reported `10 tests completed, 1 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-02T22:58:48.175Z` | 7 | 1 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-02T22:58:48.222Z` | 3 | 0 | 0 | 0 |
| Total |  | 10 | 1 | 0 | 0 |

Passed count: 9.

Only TC-009 failed, at `AvailableStoriesTest.kt:92`:

```text
expected:<[Story(id=zebra, expiresAtMillis=5000), Story(id=apple, expiresAtMillis=null), Story(id=mango, expiresAtMillis=1001)]>
but was:<[Story(id=apple, expiresAtMillis=null), Story(id=mango, expiresAtMillis=1001), Story(id=zebra, expiresAtMillis=5000)]>
```

Both lists contain `zebra`, `apple`, and `mango`. Both have size 3. The order is wrong, which violates REQ-002.4. TC-005 and TC-007 passed because their expected ids are already alphabetical. A count assertion would also have passed.

The `sortedBy` call was removed in the same `finally` step. The source no longer contains it.

### Restored suite and both AAR files

`.\gradlew.bat :sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0. The source on disk before that command was the restored filter.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-02T22:59:14.976Z` | 7 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-02T22:59:15.012Z` | 3 | 0 | 0 | 0 |
| Total |  | 10 | 0 | 0 | 0 |

Passed count: 10. `bundleDebugAar` and `bundleReleaseAar` both ran. `sdk-debug.aar` is 4510 bytes and `sdk-release.aar` is 4408 bytes.

`javap -c` on `StoryAvailabilityKt` inside the debug AAR shows `ifnull` continuing to the include path, then a call to `isExpired`, then `ifne` continuing to the exclude path. Included stories are appended to a new `ArrayList` in iterator order. The method does not sort.

## What this verifies

- REQ-002.1 through REQ-002.6 hold for the seven designed cases.
- REQ-001 tests still pass on the same reports.
- TC-008 detects a filter that drops null expiration times. TC-009 also fails that defect because a null story disappears.
- TC-009 detects an id sort that keeps the same stories and the same size.

## What this does not prove

The two mutations are not every filtering mistake. TC-005 and TC-007 do not independently detect an id sort. Duplicate removal, id validation, and device execution were not tested. A green run still only describes the source that was executed.
