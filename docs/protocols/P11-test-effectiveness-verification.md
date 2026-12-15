# P11: Test effectiveness verification

This is the first protocol recorded in this repository. Its identifier is P11.

## Purpose

Show that a test can detect a known defect. A test that has only passed does not, by itself, prove that it would fail for the wrong behavior.

## Required inputs

- The requirement, with the boundary where the decision changes.
- The tests under examination, and a passing baseline report for the correct source.
- A single, named controlled defect (the mutation), chosen from a mistake the requirement could plausibly suffer.
- A method to restore the original source bytes (a `finally` step) and a way to confirm the restoration, such as a hash.

## Preconditions

- The baseline suite passes, and its counts and timestamps are recorded.
- The worktree state is known, so the restored bytes can be compared with the original.
- Tests will not be edited during the experiment.
- The experiment is understood to be controlled or simulated. It is not a production incident and not an original defect.

## Execution steps

The numbered procedure below is the original P11 procedure. Day 026 did not change it.

1. Define the requirement in testable language.
2. Determine the expected behavior, including the boundary where the decision changes.
3. Design tests that call the behavior directly and assert the expected result.
4. Execute a passing baseline and keep the report counts.
5. Introduce one controlled defect. Change one thing in the implementation and do not change the tests.
6. Verify the expected test failure. Record which test failed, the assertion message, and which tests stayed green.
7. Restore the implementation, even if the failure run or a later command errors.
8. Rerun the tests and confirm the baseline is back.
9. Document the evidence and the limitations. State what the experiment does not prove.

## Rules

- One experiment changes one defect.
- Tests are not edited to make the defect pass.
- The defective implementation is not left in the source or in a rebuilt artifact.
- Counts come from the test report, not only from a build-success message.
- Detecting one mutation does not establish complete test effectiveness. Other defects can still escape the same tests.

## Example: REQ-001

Requirement: a story is expired when the current time is equal to or greater than its expiration time. The implementation is `isExpired`, and the comparison is `>=`.

The boundary used in the tests is expiry time `1000`.

| Step | What was done | Evidence |
|---|---|---|
| 1–3 | REQ-001, expected truth table, and TC-001 through TC-003 | `docs/requirements/REQ-001-story-expiry.md`, `docs/test-plans/REQ-001-story-expiry.md` |
| 4 | Passing baseline | 3 executed, 3 passed, 0 failed, 0 skipped. Report time `2026-12-02T22:07:48.038Z` |
| 5 | Operator changed from `>=` to `>` only | Source line inspected before the test run |
| 6 | Expected failure | Gradle exit code 1. TC-002 failed with `AssertionError`: `REQ-001: equal times meet the >= boundary, so the story is expired` at `StoryExpiryTest.kt:20`. TC-001 and TC-003 passed. Report time `2026-12-02T22:07:58.832Z` |
| 7 | `>=` restored before the next test run | Source line inspected after the failure run |
| 8 | Tests rerun and AAR files rebuilt | 3 executed, 3 passed, 0 failed, 0 skipped. Report time `2026-12-02T22:08:14.246Z`. `sdk-debug.aar` and `sdk-release.aar` were produced from that source. Debug bytecode uses `lcmp` then `iflt`, which is `>=` |
| 9 | Evidence and limits recorded | `docs/verification/req-001-unit-tests.md` |

TC-001 and TC-003 stayed green during the mutation because `999` and `1001` have the same answer under both `>` and `>=`. Only the equal instant distinguishes them. That is useful, and it is also the limit of this experiment: the suite has been shown to catch this one operator change at this one boundary. It has not been shown to catch every other mistake.

## Example: REQ-002

Requirement: a story with a null expiration time stays available. The implementation includes that story when `expiresAtMillis == null`.

| Step | What was done | Evidence |
|---|---|---|
| 1–3 | REQ-002 rules, partitions, and TC-004 through TC-010 | `docs/requirements/REQ-002-content-filtering.md`, `docs/test-plans/REQ-002-content-filtering.md`, `docs/protocols/P04-test-design.md` |
| 4 | Passing baseline for the full suite | 10 executed, 10 passed, 0 failed, 0 errors, 0 skipped. `AvailableStoriesTest` at `2026-12-02T22:35:18.646Z` and `StoryExpiryTest` at `2026-12-02T22:35:18.679Z` |
| 5 | Null inclusion changed to null exclusion: `== null \|\|` became `!= null &&` | Source line inspected before the test run. Tests were not edited |
| 6 | Expected failure | Gradle exit code 1. `10 tests completed, 2 failed`. TC-008 expected `[Story(id=open, expiresAtMillis=null)]` and got `[]` at `AvailableStoriesTest.kt:75`. TC-009 lost `Story(id=apple, expiresAtMillis=null)` at `AvailableStoriesTest.kt:92`. The other eight tests passed. Report times `2026-12-02T22:35:29.626Z` and `2026-12-02T22:35:29.668Z` |
| 7 | Original source bytes restored in a `finally` step | Restored line `expiresAtMillis == null \|\| !isExpired(` |
| 8 | Full suite rerun and AAR files rebuilt | 10 executed, 10 passed, 0 failed, 0 errors, 0 skipped. Report times `2026-12-02T22:35:40.013Z` and `2026-12-02T22:35:40.047Z`. Debug bytecode uses `ifnull` to include a null expiration, then `isExpired` and `ifne` to exclude an expired story |
| 9 | Evidence and limits recorded | `docs/verification/req-002-content-filtering.md` |

TC-004, TC-005, TC-006, TC-007, and TC-010 stayed green because their stories do not rely on keeping a null expiration time. Catching this mutation shows that TC-008 and TC-009 can see a missing null story. TC-009 failed there because `apple` was removed. The lists had different lengths. That result does not prove TC-009 can detect the same stories in a different order.

## Execution and effectiveness

A test execution asks whether the current implementation matches the expected result. A green count answers that question only. Test effectiveness asks whether a named mistake makes a particular test fail. The two answers come from different runs: one on the correct source, and one with a single intentional defect.

The assertion should check the behavior the requirement names. REQ-002.4 names the order of the included stories, so the expected value is that sequence. The size of the list is a different property. In the order experiment below, both the expected list and the actual list contained three stories. A count-only assertion would have passed while the order was wrong.

One mutation is one change, starting again from the correct source. Combining null exclusion with sorting would make a failure ambiguous: the report would no longer show which change the test noticed.

## Independent review: REQ-002

Reviewed against baseline `229095ea45c1092d13880e0781a40df5b9b10825`. The command was `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks`. Counts below are from the JUnit XML `tests`, `failures`, `errors`, and `skipped` attributes. Host names are omitted. Tests were not edited. Each defect was written into `StoryAvailability.kt` and removed in a `finally` step before the next run.

| Step | What was done | Evidence |
|---|---|---|
| Baseline | Correct filter: `expiresAtMillis == null \|\| !isExpired(...)` | Exit 0. 10 executed, 10 passed, 0 failed, 0 errors, 0 skipped. `AvailableStoriesTest` at `2026-12-02T22:57:42.635Z` (7 tests). `StoryExpiryTest` at `2026-12-02T22:57:42.675Z` (3 tests) |
| Mutation A | Null stories excluded. The condition became `expiresAtMillis != null && !isExpired(...)`. Nothing else changed | Exit 1. 10 executed, 8 passed, 2 failed, 0 errors, 0 skipped. `AvailableStoriesTest` at `2026-12-02T22:58:21.843Z` had 2 failures. `StoryExpiryTest` at `2026-12-02T22:58:21.884Z` had 0 failures |
| Mutation A result | TC-008 and TC-009 failed. The other eight tests passed | TC-008 at `AvailableStoriesTest.kt:75` expected `[Story(id=open, expiresAtMillis=null)]` and got `[]`. TC-009 expected `zebra`, `apple`, `mango` and got `zebra`, `mango`. `apple` was missing. This violates REQ-002.3. The TC-009 failure is a missing item, not an order check |
| Mutation A cleanup | Original condition restored before Mutation B | Restored text matched the pre-mutation source |
| Mutation B | After restoration, only `.sortedBy { it.id }` was added to the filtered list. No story was removed, replaced, or edited | Exit 1. 10 executed, 9 passed, 1 failed, 0 errors, 0 skipped. `AvailableStoriesTest` at `2026-12-02T22:58:48.175Z` had 1 failure. `StoryExpiryTest` at `2026-12-02T22:58:48.222Z` had 0 failures |
| Mutation B result | Only TC-009 failed. The actual list contained the same three stories | Expected `[Story(id=zebra, expiresAtMillis=5000), Story(id=apple, expiresAtMillis=null), Story(id=mango, expiresAtMillis=1001)]`. Actual `[Story(id=apple, expiresAtMillis=null), Story(id=mango, expiresAtMillis=1001), Story(id=zebra, expiresAtMillis=5000)]`. Same items, same size, different order. This violates REQ-002.4. TC-005 and TC-007 stayed green because their fixtures are already in id order |
| Final | Source restored, then `testDebugUnitTest` and `assemble` with `--rerun-tasks` | Exit 0. 10 executed, 10 passed, 0 failed, 0 errors, 0 skipped. `AvailableStoriesTest` at `2026-12-02T22:59:14.976Z`. `StoryExpiryTest` at `2026-12-02T22:59:15.012Z`. `sdk-debug.aar` 4510 bytes and `sdk-release.aar` 4408 bytes. Debug bytecode uses `ifnull` to include a null expiration, calls `isExpired`, and uses `ifne` to skip an expired story. The method builds a new list in encounter order and does not sort |

REQ-001's operator evidence above is unchanged. These later runs do not replace it.

## Example: REQ-003

Two defects were introduced separately in `StoriesSDK`, each starting from the restored method that loads once and calls `availableStories`. Tests were not edited. Original bytes were restored in a `finally` step after each run.

| Step | What was done | Evidence |
|---|---|---|
| Baseline | Full suite before either SDK defect | 15 executed, 15 passed, 0 failed, 0 errors, 0 skipped. Timestamps `2026-12-02T23:28:51.766Z`, `2026-12-02T23:28:51.794Z`, and `2026-12-02T23:28:51.799Z` |
| Mutation A | Return the raw source list. Do not call `availableStories` | Exit 1. `15 tests completed, 4 failed`. TC-011, TC-013, TC-014, and TC-015 failed because expired stories remained. TC-012 and TC-001 through TC-010 passed. `StoriesSdkTest` at `2026-12-02T23:29:18.666Z` |
| Mutation B | After restoring A, call `loadStories` twice and filter only the first list | Exit 1. `15 tests completed, 1 failed`. TC-014 expected call count `1` and got `2` at `StoriesSdkTest.kt:83`. The other 14 tests passed. `StoriesSdkTest` at `2026-12-02T23:29:31.234Z` |
| Final | Source restored, then tests and both AAR tasks | Exit 0. 15 executed, 15 passed, 0 failed, 0 errors, 0 skipped. Timestamps `2026-12-02T23:29:44.839Z`, `2026-12-02T23:29:44.868Z`, and `2026-12-02T23:29:44.873Z`. Debug bytecode has one `loadStories` call and one `availableStories` call |

Mutation A shows that several state checks can see expired stories leaking out. It does not show that TC-012 can see that leak. Mutation B shows that the call-count check can see a second load. It does not show that the state checks can see that second load when the source returns the same list every time. The full assertion text is in `docs/verification/req-003-sdk-public-api.md`.

## Independent review: REQ-003

Reviewed against baseline `255db7c5a894bcbbbf09782724329020f2baddc8`. The command was `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks`. Counts are the JUnit XML `tests`, `failures`, `errors`, and `skipped` attributes. Host names are omitted. Tests were not edited. Each defect was written only into `StoriesSDK.kt` and removed in a `finally` step before the next run. `isExpired` and `availableStories` were not edited.

State verification compares the list the caller receives. Interaction verification compares what the SDK did to its dependency. TC-014 has both kinds of assertion, and JUnit evaluates them in source order. When an earlier assertion fails, the later one is not evidence.

| Step | What was done | Evidence |
|---|---|---|
| Baseline | Correct method: one `loadStories`, then `availableStories` | Exit 0. 15 executed, 15 passed, 0 failed, 0 errors, 0 skipped. `AvailableStoriesTest` at `2026-12-03T03:41:36.679Z` (7). `StoriesSdkTest` at `2026-12-03T03:41:36.746Z` (5). `StoryExpiryTest` at `2026-12-03T03:41:36.754Z` (3) |
| Mutation A | Return the raw source list. Do not call `availableStories` | Exit 1. 15 executed, 11 passed, 4 failed, 0 errors, 0 skipped. `StoriesSdkTest` at `2026-12-03T03:42:22.839Z` |
| Mutation A result | TC-011, TC-013, TC-014, and TC-015 failed with `AssertionError`. TC-012 and TC-001 through TC-010 passed | TC-011 expected `[active, open]` and got all four stories, including `past` and `boundary`. TC-013's time `999` assertion passed; the time `1000` assertion at line 56 got `[early, later, open]`. TC-014 reached the second payload at line 101 and got `[second-expired, second-active]`. TC-015 got `[alpha-drop, alpha-keep]`. These are state failures. They violate REQ-003.2, and the time `1000` case also violates REQ-003.4 |
| Mutation B | After restoration, call `loadStories` twice and filter only the first list | Exit 1. 15 executed, 14 passed, 1 failed, 0 errors, 0 skipped. `StoriesSdkTest` at `2026-12-03T03:42:32.684Z` |
| Mutation B result | Only TC-014 failed, at line 83, and the failure type was `AssertionError` | `REQ-003.5: the first request calls the source once expected:<1> but was:<2>`. No test error was reported. The scripted source had a second response, so the extra call returned normally and was counted. The later payload assertion did not run. This violates REQ-003.5. It demonstrates the call-count check, not an exhaustion exception |
| Mutation C | After restoration, cache the first loaded list on the instance and reuse it. Each request still calls `availableStories` with that request's timestamp | Exit 1. 15 executed, 14 passed, 1 failed, 0 errors, 0 skipped. `StoriesSdkTest` at `2026-12-03T03:42:41.102Z` |
| Mutation C result | Only TC-014 failed, at line 96 | `REQ-003.5: the second request calls the source one more time expected:<2> but was:<1>`. The first request's call-count and payload assertions had already passed. The second payload assertion at line 101 did not run. This shows the missing second load. It does not independently show that the stale payload would have failed the later assertion. TC-013 stayed green because its source never changes and filtering still saw each timestamp. This violates REQ-003.5 |
| Final | Source restored, then `testDebugUnitTest` and `assemble` with `--rerun-tasks` | Exit 0. 15 executed, 15 passed, 0 failed, 0 errors, 0 skipped. `StoriesSdkTest` at `2026-12-03T03:43:35.146Z`. `AvailableStoriesTest` at `2026-12-03T03:43:35.244Z`. `StoryExpiryTest` at `2026-12-03T03:43:35.258Z`. `sdk-debug.aar` 5821 bytes and `sdk-release.aar` 5699 bytes. Debug bytecode stores the constructor argument in the private `source` field, calls `loadStories` once through the interface, calls `availableStories` once, and returns |

The REQ-001 and REQ-002 sections above are unchanged. This review does not replace them.

## Example: REQ-004

Three defects were introduced separately in `StoriesSDK.loadAvailableStories`, each starting from the restored method that catches only `StorySourceException`, returns `Failure`, and filters a successful load with `availableStories`. Tests were not edited. Original bytes were restored in a `finally` step after each run. Every defective version compiled. The failures below are assertion failures, not compilation errors.

| Step | What was done | Evidence |
|---|---|---|
| Baseline | Full suite before the new tests existed. HEAD `3b41d4aa4c8352995169ca9b6be2cb68970f3a83` | Exit 0. 15 executed, 15 passed, 0 failed, 0 errors, 0 skipped. Timestamps `2026-12-04T14:50:54.346Z`, `2026-12-04T14:50:54.379Z`, and `2026-12-04T14:50:54.385Z` |
| Passing suite | Result method and TC-016 through TC-022 added, then tests and both AAR tasks | Exit 0. 22 executed, 22 passed, 0 failed, 0 errors, 0 skipped. `StoryLoadTest` at `2026-12-04T14:51:34.818Z`. `sdk-debug.aar` 9343 bytes and `sdk-release.aar` 9129 bytes |
| Mutation A | Return `Success(emptyList())` from the `StorySourceException` catch | Exit 1. 22 executed, 19 passed, 3 failed, 0 errors, 0 skipped. `StoryLoadTest` at `2026-12-04T14:51:59.122Z` |
| Mutation A result | TC-018, TC-020, and TC-021 failed with `AssertionError` | Each actual value was `Success(stories=[])`. TC-018 failed at line 46. TC-020 failed at line 76, so its attempt-count assertion did not run. TC-021 failed at line 101, so its recovery assertions did not run. TC-017 stayed green. This violates REQ-004.3 |
| Mutation B | After restoring A, catch `Exception` instead of `StorySourceException` | Exit 1. 22 executed, 21 passed, 1 failed, 0 errors, 0 skipped. `StoryLoadTest` at `2026-12-04T14:52:12.316Z` |
| Mutation B result | Only TC-019 failed, at line 58 | `expected java.lang.IllegalStateException to be thrown, but nothing was thrown`. `assertSame` did not run. TC-018 stayed green because `StorySourceException` is still caught. This violates REQ-004.4 |
| Mutation C | After restoring B, remember `Failure` and return it on the next request without calling `loadStories` | Exit 1. 22 executed, 21 passed, 1 failed, 0 errors, 0 skipped. `StoryLoadTest` at `2026-12-04T14:52:26.498Z` |
| Mutation C result | Only TC-021 failed, at line 106 | The first result was `Failure`. The second result was `Failure` instead of `Success(stories=[Story(id=recovered, expiresAtMillis=5000)])`. The attempt-count assertion did not run. TC-018 and TC-020 stayed green. This violates REQ-004.6 |
| Final | Source restored, then tests and both AAR tasks | Exit 0. 22 executed, 22 passed, 0 failed, 0 errors, 0 skipped. `StoryLoadTest` at `2026-12-04T14:52:38.804Z`. Debug bytecode catches only `StorySourceException`, returns `Failure.INSTANCE` from that handler, and `getAvailableStories` has no exception table |

Mutation A shows that the result assertions can see a source failure reported as empty success. It does not show that TC-017 can see that. Mutation B shows that TC-019 can see a swallowed `IllegalStateException`. It does not show that TC-018 can see the wider catch. Mutation C shows that TC-021 can see a second `Failure`. It does not, in this run, show the attempt counter observing the skipped load. The full messages are in `docs/verification/req-004-error-handling.md`.

The REQ-001, REQ-002, and REQ-003 sections above are unchanged. This example does not replace them.

## Independent review: REQ-004

Reviewed against baseline `3b41d4aa4c8352995169ca9b6be2cb68970f3a83`. The command was `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks`. Counts are the JUnit XML attributes. Host names are omitted. Before the mutations, the original 22 tests passed: `AvailableStoriesTest` at `2026-12-04T15:21:35.790Z` (7), `StoriesSdkTest` at `2026-12-04T15:21:35.823Z` (5), `StoryExpiryTest` at `2026-12-04T15:21:35.827Z` (3), and `StoryLoadTest` at `2026-12-04T15:21:35.830Z` (7). Totals were 22 executed, 22 passed, 0 failed, 0 errors, and 0 skipped.

The success path had no direct attempt-count assertion. TC-016 and TC-017 were given one each. `FixedListSource` increments before it returns. The test-method count stayed 22. The updated suite passed at `2026-12-04T15:21:56.650Z`, `2026-12-04T15:21:56.687Z`, `2026-12-04T15:21:56.691Z`, and `2026-12-04T15:21:56.696Z`, with the same 22, 0, 0, 0 counts. Mutations started from that source. Tests were not edited again during the experiments. Each defect was removed in a `finally` step. Every defective version compiled. The failures are assertion failures.

| Step | What was done | Evidence |
|---|---|---|
| Mutation A | The catch returned `Success(emptyList())` instead of `Failure` | Exit 1. 22 executed, 19 passed, 3 failed, 0 errors, 0 skipped. `StoryLoadTest` at `2026-12-04T15:22:59.093Z`. TC-018 at line 58, TC-020 at line 88, and TC-021 at line 113 expected `Failure` and got `Success(stories=[])`. TC-020 did not reach its attempt-count assertion. TC-017 stayed green. This violates REQ-004.3 |
| Mutation B | The catch type became `Exception` | Exit 1. 22 executed, 21 passed, 1 failed, 0 errors, 0 skipped. `StoryLoadTest` at `2026-12-04T15:23:04.074Z`. TC-019 at line 70: `expected java.lang.IllegalStateException to be thrown, but nothing was thrown`. `assertSame` did not run. TC-018 stayed green. This violates REQ-004.4 |
| Mutation C | After the first `StorySourceException`, later requests returned `Failure` without calling `loadStories` | Exit 1. 22 executed, 21 passed, 1 failed, 0 errors, 0 skipped. `StoryLoadTest` at `2026-12-04T15:23:08.658Z`. TC-021 at line 118 expected `Success(stories=[Story(id=recovered, expiresAtMillis=5000)])` and got `Failure`. The first-result assertion had passed. The attempt-count assertion did not run. This violates REQ-004.6 |
| Mutation D | After `StorySourceException`, the method called `loadStories` once more and still returned `Failure` | Exit 1. 22 executed, 20 passed, 2 failed, 0 errors, 0 skipped. `StoryLoadTest` at `2026-12-04T15:23:13.126Z`. TC-020 at line 93: `expected:<1> but was:<2>`. Its `Failure` assertion had passed, so this is the attempt-count assertion. TC-021 at line 123: `expected:<2> but was:<3>`. Its two result assertions had passed. This violates REQ-004.5 |
| Final | Source restored, then tests and both AAR tasks | Exit 0. 22 executed, 22 passed, 0 failed, 0 errors, 0 skipped. `StoryLoadTest` at `2026-12-04T15:23:41.355Z`. The other suites are at `2026-12-04T15:23:41.393Z`, `2026-12-04T15:23:41.398Z`, and `2026-12-04T15:23:41.402Z`. `sdk-debug.aar` 9343 bytes and `sdk-release.aar` 9129 bytes. The debug exception table for `loadAvailableStories` names only `StorySourceException` and covers the load call. The handler returns `Failure.INSTANCE`. `getAvailableStories` calls `loadStories` once and has no exception table |

The earlier REQ-004 example remains the record of the first implementation runs. This table does not replace it.

## Example: REQ-005

Four defects were introduced separately, each starting from the restored HTTP source and JSON parser on OkHttp 5.4.0. Tests were not edited during the experiments. Original bytes were restored in a `finally` step after each run. Every defective version compiled. The failures below are assertion failures.

| Step | What was done | Evidence |
|---|---|---|
| Baseline | Full suite before the HTTP source existed. HEAD `12d39405bd31cb79bab53cc00bda1a03c0787e2f` | Exit 0. 22 executed, 22 passed, 0 failed, 0 errors, 0 skipped. Timestamps `2026-12-05T10:01:41.773Z`, `2026-12-05T10:01:41.808Z`, `2026-12-05T10:01:41.813Z`, and `2026-12-05T10:01:41.818Z` |
| Passing suite | HTTP source, JSON parser, and TC-023 through TC-038, then tests and both AAR tasks | Exit 0. 38 executed, 38 passed, 0 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:10:47.861Z`. `sdk-debug.aar` 16788 bytes and `sdk-release.aar` 16297 bytes |
| Mutation A | Return `emptyList()` for a non-200 status | Exit 1. 38 executed, 33 passed, 5 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:11:27.841Z` |
| Mutation A result | TC-026, TC-027, TC-028, TC-035, and TC-037 failed with `AssertionError` | Each actual value was `Success(stories=[])`. TC-028 failed before its request-count assertion. TC-035 and TC-037 failed before their later assertions. TC-023 stayed green. This violates REQ-005.2 and REQ-005.3 |
| Mutation B | After restoring A, treat a missing `expiresAtMillis` as `JsonNull` | Exit 1. 38 executed, 37 passed, 1 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:11:34.203Z` |
| Mutation B result | Only TC-032 failed, at line 184 | Expected `Failure`. Actual `Success(stories=[Story(id=missing-expiry, expiresAtMillis=null)])`. This violates REQ-005.7 |
| Mutation C | After restoring B, omit the Accept header | Exit 1. 38 executed, 37 passed, 1 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:11:43.603Z` |
| Mutation C result | Only TC-023 failed, at line 48 | `expected:<application/json> but was:<null>`. The filtered-list assertion had passed. This violates REQ-005.1 |
| Mutation D | After restoring C, parse a quoted expiration with `toLong()` | Exit 1. 38 executed, 37 passed, 1 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:11:51.843Z` |
| Mutation D result | Only TC-033 failed, at line 198 | Expected `Failure`. Actual `Success(stories=[Story(id=quoted, expiresAtMillis=2000)])`. This violates REQ-005.7 |
| Final | Source restored, then tests and both AAR tasks | Exit 0. 38 executed, 38 passed, 0 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:12:10.360Z`. `sdk-debug.aar` 16788 bytes and `sdk-release.aar` 16297 bytes. `checkDebugAarMetadata` passed |

Mutation A shows that several status tests can see an empty success. It does not show that TC-023 can see it. Mutation C shows that the Accept assertion can see a missing header. It does not show that any other test can. The full messages are in `docs/verification/req-005-http-story-source.md`.

The REQ-001 through REQ-004 sections above are unchanged. This example does not replace them.

## Independent review: REQ-005

Reviewed against baseline `12d39405bd31cb79bab53cc00bda1a03c0787e2f`. The command was `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks`. Counts are JUnit XML attributes. Host names are omitted.

The original worktree suite, before new tests, was 38 executed, 38 passed, 0 failed, 0 errors, and 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:43:34.016Z` had 16 tests. The other four classes at `2026-12-05T10:43:33.977Z`, `2026-12-05T10:43:39.179Z`, `2026-12-05T10:43:39.183Z`, and `2026-12-05T10:43:39.185Z` had 7, 5, 3, and 7 tests.

A probe then showed that `+2000` and `02000` were accepted. TC-046 and TC-047 were added before the parser change, with ten other tests. That run exited 1. 50 executed, 48 passed, 2 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:49:06.867Z` had 28 tests and 2 failures. TC-046 at line 452 expected `Failure` and got `Success(stories=[Story(id=plus, expiresAtMillis=2000)])`. TC-047 at line 466 expected `Failure` and got `Success(stories=[Story(id=padded, expiresAtMillis=2000)])`.

The parser then rejected a non-RFC-8259 integer before `toLong()`. The corrected suite exited 0. 50 executed, 50 passed, 0 failed, 0 errors, and 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:49:54.077Z` had 28 tests and 0 failures. The other classes are at `2026-12-05T10:49:59.305Z`, `2026-12-05T10:49:59.309Z`, `2026-12-05T10:49:59.312Z`, and `2026-12-05T10:49:59.315Z`.

Mutations started from that source. Tests were not edited. Each defect was removed in a `finally` step. File hashes matched the backup. Every defective version compiled. Failures are assertion failures. `errors` stayed 0.

| Step | What was done | Evidence |
|---|---|---|
| Mutation A | A non-200 status returned `emptyList()` | Exit 1. 50 executed, 45 passed, 5 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:51:02.305Z`. TC-026 line 98, TC-027 line 112, TC-028 line 126, TC-035 line 251, and TC-037 line 306 expected `Failure` and got `Success(stories=[])`. Later assertions in those tests did not run |
| Mutation B | A missing `expiresAtMillis` became `JsonNull` | Exit 1. 50 executed, 49 passed, 1 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:51:08.861Z`. TC-032 line 184 expected `Failure` and got `Success(stories=[Story(id=missing-expiry, expiresAtMillis=null)])` |
| Mutation C | The Accept header was removed | Exit 1. 50 executed, 49 passed, 1 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:51:18.187Z`. TC-023 line 48: `expected:<application/json> but was:<null>`. The filtered-list assertion had passed |
| Mutation D | A quoted expiration was parsed with `toLong()` | Exit 1. 50 executed, 49 passed, 1 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:51:26.629Z`. TC-033 line 198 expected `Failure` and got `Success(stories=[Story(id=quoted, expiresAtMillis=2000)])` |
| Mutation E | `followRedirects(true)` replaced `false` | Exit 1. 50 executed, 49 passed, 1 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:51:36.126Z`. TC-037 line 306 expected `Failure` and got `Success(stories=[Story(id=active, expiresAtMillis=1001), Story(id=open, expiresAtMillis=null)])`. The path assertion at line 312 and the second-request assertion at line 313 did not run. The destination had a valid catalog queued, so this is the redirect result, not a missing response |

The earlier REQ-005 example remains the record of the first 38-test runs. This table does not replace it.

## Example: partial catalog, 7 December 2026

The passing baseline after TC-051 through TC-054 was 54 executed, 54 passed, 0 failed, 0 errors, and 0 skipped. `HttpStorySourceTest` at `2026-12-07T19:36:32.956Z` had 32 tests. The other classes are at `2026-12-07T19:36:32.727Z`, `2026-12-07T19:36:38.666Z`, `2026-12-07T19:36:38.674Z`, and `2026-12-07T19:36:38.679Z`.

One defect then replaced `stories.map(::parseStory)` with a loop that caught `StorySourceException` and skipped that element. Tests were not edited. The task compiled. Exit 1. 54 executed, 43 passed, 11 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-07T19:37:38.482Z` had 32 tests and 11 failures. The other four classes at `2026-12-07T19:37:38.370Z`, `2026-12-07T19:37:44.269Z`, `2026-12-07T19:37:44.276Z`, and `2026-12-07T19:37:44.280Z` had 0 failures.

TC-052 at line 580 expected `Failure` and got `Success(stories=[Story(id=kept, expiresAtMillis=5000)])`. That is the partial catalog. It violates the 7 December all-or-nothing clarification of REQ-005.7.

These tests expected `Failure` and got `Success(stories=[])`: TC-031 line 170, TC-032 line 184, TC-033 line 198, TC-041 line 366, TC-042 line 380, TC-043 line 394, TC-044 line 408, TC-045 line 426, TC-046 line 452, and TC-047 line 466. They detect a schema failure that became an empty success. They do not, in this run, show a returned prefix. TC-045 stopped at the first assertion. The below-minimum assertion and the `NumberFormatException` assertion were not reached.

The original file bytes were written back in a `finally` step. SHA-256 `7f5a614d4f54841b15df3add8fa4d8922258efb890a5c86431720ad3a0a63da3` matched before and after, 3435 bytes. The restored parser again uses `stories.map(::parseStory)` and does not catch `StorySourceException` around each story. The rerun after restoration is in the day-008 verification record.

An independent repeat on 8 December 2026 used the same mutation. Exit 1. 54 executed, 43 passed, 11 failed, 0 errors, 0 skipped. `HttpStorySourceTest` at `2026-12-07T22:02:57.567Z`. TC-052 at line 580 again got `Success(stories=[Story(id=kept, expiresAtMillis=5000)])`. The other ten failures got `Success(stories=[])`. The file hash matched after restoration. The restored suite at `2026-12-07T22:03:17.403Z` and the four later class timestamps passed, and both AAR files were 16870 and 16346 bytes. This paragraph does not replace the 7 December example.

## Example: signed subtraction, 8 December 2026

The accepted comparison is `currentTime >= expiryTime`. The mutation replaced that line with `currentTime - expiryTime >= 0L`. Tests were not edited. The task compiled. Exit 1. Gradle reported `72 tests completed, 2 failed`.

`StoryExpiryBoundaryTest` at `2026-12-07T22:05:53.063Z` had 8 tests and 2 failures. The other nine classes at `2026-12-07T22:05:46.701Z`, `2026-12-07T22:05:46.738Z`, `2026-12-07T22:05:46.764Z`, `2026-12-07T22:05:47.098Z`, `2026-12-07T22:05:48.121Z`, `2026-12-07T22:05:53.044Z`, `2026-12-07T22:05:53.047Z`, `2026-12-07T22:05:53.081Z`, and `2026-12-07T22:05:53.083Z` had 0 failures. Totals were 72 executed, 70 passed, 2 failed, 0 errors, and 0 skipped.

TC-057 expected `true` and got `false` for current `9223372036854775807` and expiry `-9223372036854775808`. TC-058 expected `false` and got `true` for current `-9223372036854775808` and expiry `9223372036854775807`. Both failures were `AssertionError` at `StoryExpiryBoundaryTest.kt:24`. TC-055, TC-056, and TC-059 through TC-062 stayed green. TC-001 through TC-003 stayed green.

The mathematical results and the wrapped JVM results are in `docs/verification/day-009-advanced-test-design.md`. The original `>=` line was restored in `finally` before the final suite. This example does not replace the earlier mutation records.

An independent repeat on 9 December 2026 used the same subtraction and the suite that includes the later pairwise request assertion. Tests were not edited. Exit 1. 72 executed, 70 passed, 2 failed, 0 errors, 0 skipped. `StoryExpiryBoundaryTest` at `2026-12-09T11:48:20.970Z`. TC-057 expected `true` and got `false`. TC-058 expected `false` and got `true`. The restored suite and both AAR files are in that same verification note. This paragraph does not replace the 8 December example.

## Example: unwrapped IOException, 9 December 2026

This is a simulated defect. It is not an original bug in the repository. The prediction was written in INV-004 before the run. The change rethrew `IOException` instead of wrapping it in `StorySourceException`. Tests were not edited. The task compiled. Exit 1. Gradle reported `78 tests completed, 5 failed`.

JUnit XML had 78 executed, 73 passed, 5 failed, 0 errors, and 0 skipped. The prediction said the unexpected exception would be an XML `errors` count. The report put those exceptions in `failures` and left `errors` at 0. That part of the prediction was wrong. The violated requirements were the ones predicted.

`HttpStorySourceFailurePhaseTest` at `2026-12-09T11:53:35.373Z` had 5 tests and 4 failures. TC-074, TC-078, and TC-077 failed with `java.net.SocketTimeoutException: timeout` before their `Failure` assertions. TC-075 failed with `AssertionError`: expected `StorySourceException` but was `SocketTimeoutException`. Its cause assertion did not run. TC-034 in `HttpStorySourceTest` at `2026-12-09T11:53:44.164Z` failed the same way, at line 222. TC-076 stayed green. SHA-256 `84c3e41352647ca45c3e9a2cad6ba083188d3153f78985913f29300b38a648fb` matched after restoration, 4558 bytes. The wrap text `The story request failed.` is present again. This example does not replace the earlier ones.

## Expected artifacts

- A passing baseline report with counts and timestamps.
- The mutation report: exit code, counts, which tests failed (with assertion messages and line numbers), and which stayed green.
- The restoration evidence: original bytes written back (a hash or inspected line) and a final suite run with the baseline counts. Rebuilt artifacts are checked when compiled behavior matters.
- A verification note (`docs/verification/`) stating what the experiment does not prove.

## Acceptance criteria

- Exactly one defect was introduced per experiment, and the tests were not edited.
- The defective version compiled, so the failures are assertion failures and not compilation errors.
- The expected test failed with the expected assertion, and the other tests' results are reported.
- The implementation was restored and the baseline counts returned.
- Assertions not reached because of an earlier failure are not counted as evidence.
- The limit is stated: detecting one mutation does not establish complete test effectiveness.

## Failure conditions

- The mutation was not detected by any test. That is a finding about the suite, not a pass.
- The defective source or a rebuilt artifact was left in place.
- Several defects were combined, so the failing test cannot be attributed to one change.
- The counts come only from a build-success message.
- A passing run is described as proof that the test can fail.
- A prediction made before the run is reported as correct when the report disagreed (for example, the XML `errors` count in the unwrapped-`IOException` example).

## Escalation or stop conditions

- Stop and restore the source immediately if the failure run or a later command errors.
- Stop and use P05 if the baseline is not green before the mutation.
- Stop and report a suite gap when a mutation escapes, and use P04 to design the missing test.
- Do not leave a simulated defect in the tree to continue other work.

## Human review responsibilities

- Choose mutations that represent plausible mistakes, not only easy ones.
- Review the restoration evidence and the final run.
- Decide whether a surviving mutation requires a new or stronger test.
- Confirm that the limits stated do not overclaim.

## References to actual examples

- [REQ-001 unit tests](../verification/req-001-unit-tests.md), [REQ-002 content filtering](../verification/req-002-content-filtering.md), [REQ-003 SDK public API](../verification/req-003-sdk-public-api.md), [REQ-004 error handling](../verification/req-004-error-handling.md), and [REQ-005 HTTP story source](../verification/req-005-http-story-source.md)
- [Day 009 advanced test design](../verification/day-009-advanced-test-design.md) (signed subtraction) and [Day 010 root cause and fix verification](../verification/day-010-root-cause-and-fix-verification.md) (unwrapped `IOException`)
- [INV-001](../investigations/INV-001-silent-source-failure.md), [INV-002](../investigations/INV-002-invalid-api-data.md), and [INV-004](../investigations/INV-004-http-failure-phase-analysis.md) (simulated mutations)
- [Case study: HTTP success without persistence](../case-studies/http-success-without-persistence.md) and [case study: Android test reliability](../case-studies/android-test-reliability.md)
- [Day 025 CI/CD reliability verification](../verification/day-025-cicd-reliability.md) (CI gate mutation and restore)
