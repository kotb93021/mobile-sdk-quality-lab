# INV-001: Silent source failure reported as empty success

Date: 4 December 2026

This is a simulated defect investigation. The defect was introduced on purpose in a local mutation, observed with the unit-test suite, and removed. It is not a production incident. No customer, production environment, or incident history is claimed.

The procedure follows P05. The command evidence is in `docs/verification/req-004-error-handling.md`.

## Symptom

The SDK reports successful empty content when the content source fails.

## Expected behavior

REQ-004.3: if `loadStories` throws `StorySourceException`, `loadAvailableStories` returns `StoryLoadResult.Failure`.

REQ-004.2 is a different case: `Success` with an empty list is correct only when the source returns an empty list.

## Actual behavior

With the defect in place, `loadAvailableStories` returned `Success(stories=[])` after the source threw `StorySourceException`.

## Reproduction

1. Start from the implementation whose catch returns `StoryLoadResult.Failure`.
2. Change only that return to `StoryLoadResult.Success(emptyList())`.
3. Do not edit the tests.
4. Run `:sdk:testDebugUnitTest --rerun-tasks`.

The run exited 1. Gradle reported `22 tests completed, 3 failed`. XML totals were 22 executed, 3 failed, 0 errors, and 0 skipped. `StoryLoadTest` at `2026-12-04T14:51:59.122Z` had the three failures.

## Test fixture

TC-018 builds `StoriesSDK` with a hand-written source whose `loadStories` throws `StorySourceException("source unavailable")`. It expects `StoryLoadResult.Failure`.

TC-017 is the contrasting fixture: a source that returns `emptyList()`, expecting `Success(emptyList())`.

## Relevant requirements

REQ-004.2, REQ-004.3, and REQ-004.5. REQ-004.4 was not the broken rule in this defect, because the catch type was still `StorySourceException`.

## Hypotheses

| ID | Hypothesis | What would support it |
|---|---|---|
| H1 | The source returned an empty list, so `Success` is the correct empty-content result | The fixture returns a list, and TC-018 would not be the failing test |
| H2 | The filter removed every story from a non-empty load | `loadStories` returns stories, and `availableStories` then yields an empty list |
| H3 | The catch branch mapped `StorySourceException` to `Success(emptyList())` | The fixture throws, the method returns, and the result is `Success` with no stories |

## Evidence that separates empty success from source failure

TC-017 passed during this run. Its source returns an empty list and the expected value is `Success(emptyList())`. A genuine empty response still matches REQ-004.2.

TC-018 failed. The actual value was `Success(stories=[])` and the expected value was `Failure`. The fixture throws before it can return a list, so the empty list was not source content.

The failure stack is an `AssertionError` at `StoryLoadTest.kt:46`. It does not contain `StorySourceException`. The original exception did not leave the SDK, so there is no source stack trace to inspect. That absence is evidence that the failure was turned into a return value.

TC-020 failed at the result assertion on line 76 with the same `Success(stories=[])` actual value. Its attempt-count assertion did not run. TC-021 failed at the first-result assertion on line 101, so the recovery assertions did not run.

## Execution path

`loadAvailableStories` entered the `try`, called `source.loadStories` once, and that call threw `StorySourceException`. Control entered the `catch`. The defect then returned `Success(emptyList())`. `availableStories` was not on that path.

## Failure point

The return in the `StorySourceException` catch. The correct statement at that point is `return StoryLoadResult.Failure`.

## Confirmed cause

H1 is rejected. The TC-018 source throws. It does not return an empty list. TC-017, which does return an empty list, passed.

H2 is rejected. The throwing source never produced stories for the filter to remove. The empty list was constructed in the catch.

H3 is confirmed. The only edit was the catch return, and the three failing assertions all observed `Success(stories=[])` where they required `Failure`.

## Regression test

TC-018 is the direct regression check: expected source failure must be `Failure`, not empty `Success`. TC-020 and the first assertion of TC-021 also fail for this defect, with the limits noted above. TC-017 must stay green so empty content is not reclassified as `Failure`.

## Restoration evidence

The original file bytes were written back. The comparison matched, length 1348. The later full run exited 0 with 22 executed, 22 passed, 0 failed, 0 errors, and 0 skipped. Timestamps are in the verification note. Debug bytecode for the restored `loadAvailableStories` catches only `StorySourceException` and returns `StoryLoadResult$Failure.INSTANCE` from that handler.

## Remaining limitations

`Failure` still does not include the exception message or cause. A caller cannot reconstruct the source diagnostic from the result alone.

TC-017 cannot detect this defect. TC-020's call-count assertion and TC-021's recovery assertions were not executed in this investigation, because earlier assertions failed first.

This record does not establish how often such a defect would occur in a shipped SDK. It records one controlled local edit.

## Independent confirmation

On 4 December 2026 the same simulated edit was repeated from the reviewed source. It was still a local mutation, not a production incident. `StoryLoadTest` at `2026-12-04T15:22:59.093Z` recorded 7 tests, 3 failures, 0 errors, and 0 skipped. TC-018, TC-020, and TC-021 failed with `AssertionError` and actual `Success(stories=[])`. Those messages do not contain a `StorySourceException` stack. The assertion failure is the test's stack. It is not the original source exception, because the SDK returned a value. The source was restored after the run. The full counts are in `docs/verification/req-004-error-handling.md`.
