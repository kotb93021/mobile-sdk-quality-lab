# P04: Test design

This protocol turns one requirement into a small set of tests before implementation details are trusted. It is the design companion to P11. P11 checks that a test can fail. P04 decides which tests are worth writing.

## Purpose

Choose a small set of traceable tests for one requirement, with explicit expected values, and record what those tests do not cover. Design is a plan until the tests have been run, and a passing test is not yet evidence that it can fail (see P11).

## Required inputs

- The requirement (`docs/requirements/`), with its numbered rules and any dated amendments.
- The acceptance criteria and risks from P02 and P03.
- The existing tests, so equivalent coverage can be checked before a new case is added.
- The public boundary the test will call.

## Preconditions

- The requirement has been analyzed into rules that can be observed from the outside (P02).
- Ambiguous rules are resolved or labeled as open. A test is not written to hide an open decision.
- The expected values can be written from the requirement, not by running the code.

## Execution steps

The numbered procedure below is the original P04 procedure. Day 026 did not change it.

1. Analyze the requirement. Split it into rules that can be observed from the outside.
2. Write the expected behavior for each rule, including the case that should be rejected.
3. Partition the inputs. Inputs that should follow the same rule belong to one equivalence class. One representative from each class is enough for the first pass.
4. Add boundary values where a comparison changes the result. For a time rule, test the instant itself and the nearest values on each side when those values are in different classes.
5. Select the test cases. Each case should have one main reason to exist. Name that reason in the test.
6. Choose assertions that compare an explicit expected value. Do not build the expected value by calling the production function, and do not stop at a count when the content or order matters.
7. Trace every test back to a requirement id, and note any requirement that has no test.
8. After execution, record the report counts and the limits. A designed test that has not been run is still only a plan.

## REQ-002 selection

| Case | Class or boundary | Requirement |
|---|---|---|
| TC-004 | Empty input | REQ-002.6 |
| TC-005 | Active expiration times | REQ-002.2 |
| TC-006 | Expired times, including the equal instant | REQ-002.1 |
| TC-007 | Mixed active and expired stories | REQ-002.1, REQ-002.2 |
| TC-008 | Null expiration time | REQ-002.3 |
| TC-009 | Unsorted included ids, including a null expiration | REQ-002.4, REQ-002.3 |
| TC-010 | Snapshot of a mutable input | REQ-002.5 |

Passing counts show that the tests ran. They do not show that a test would fail if the behavior changed. That second check is P11. The independent review on 3 December 2026 is recorded in `docs/verification/req-002-content-filtering.md`.

## What the assertion has to check

Compare the result the requirement talks about. For REQ-002.4 that result is the included stories in their original relative order. `assertEquals` on the whole list checks the items and their positions. A count does not. In the order experiment, sorting the included stories by id still returned three stories: `apple`, `mango`, and `zebra`. A size check would have stayed green. TC-009 failed because the expected list was `zebra`, then `apple`, then `mango`.

TC-009 also failed in an earlier experiment that deleted the null story `apple`. That list was shorter. Losing an item does not prove the same assertion can see the same items in the wrong order. Those are different defects, so they were introduced separately.

TC-005 and TC-007 also use full-list equality, but their included ids are already in alphabetical order (`first`, `second` and `active`, `later`). They stayed green when the output was sorted by id. Exact equality protects order only when the expected sequence is not the sequence the defect produces. TC-009 is the case that uses an unsorted id order for that reason.

## REQ-003 selection

| Case | What it distinguishes | Requirement |
|---|---|---|
| TC-011 | Mixed source content, including the expiry instant and a null expiration | REQ-003.2 |
| TC-012 | Empty source | REQ-003.3 |
| TC-013 | Same instance, three timestamps, including an expiry boundary | REQ-003.4 |
| TC-014 | One source call per request, and a different payload on the next request | REQ-003.1, REQ-003.5 |
| TC-015 | Two instances and two sources | REQ-003.6 |

TC-011, TC-012, TC-013, and TC-015 use state verification: they compare the returned stories with a list written in the test. TC-014 also uses interaction verification: it records how many times `loadStories` returned and expects one new return per request.

State and interaction answer different questions. The returned list can be right while the SDK called the source too often, if the source returns the same list every time. The call count can be right while expired stories leak through, which is what the filter-bypass run showed on TC-014's later payload assertion.

JUnit stops a test at the first failed assertion. In the cache experiment, TC-014 failed because the second request did not call the source (`expected:<2> but was:<1>`). The later assertion about the second payload did not run. A failed call count is evidence of the missing call. It is not separate evidence that the stale list would have been rejected.

`SequenceStorySource` counts a call only after that call returns a scripted list. If the script is used up, indexing throws and the count does not change. The duplicate-load experiment stayed inside the script, so it failed on the call-count assertion rather than on that exception. The independent review is in `docs/verification/req-003-sdk-public-api.md`.

## REQ-004 selection

| Case | What it distinguishes | Requirement |
|---|---|---|
| TC-016 | Successful mixed content, filtered | REQ-004.1 |
| TC-017 | Empty content is `Success`, not `Failure` | REQ-004.2 |
| TC-018 | `StorySourceException` is `Failure` | REQ-004.3 |
| TC-019 | `IllegalStateException` propagates, same instance | REQ-004.4 |
| TC-020 | A throw is still one attempted load | REQ-004.5, REQ-004.3 |
| TC-021 | A later request loads again and can succeed | REQ-004.6, REQ-004.5 |
| TC-022 | Legacy method still throws | REQ-004.7 |

TC-017 and TC-018 are both required. Empty `Success` and `Failure` are different outcomes that can be confused if the test only checks that the story list is empty.

The attempt counters in TC-020 and TC-021 increase before the source throws or returns. That is different from `SequenceStorySource`, which counts a call only after it returns a list. A failed attempt would stay at zero under that older counter.

On 4 December 2026 the silent-empty-success mutation failed TC-018, TC-020, and TC-021 on their result assertions. TC-020 did not reach its attempt-count assertion. The broad `catch (Exception)` failed only TC-019, at `assertThrows`, before `assertSame`. The sticky `Failure` failed TC-021 on the second payload, before the attempt-count assertion.

An independent review then added attempt-count assertions to the successful loads in TC-016 and TC-017. The number of test methods stayed 22. A separate mutation called `loadStories` a second time after `StorySourceException` and still returned `Failure` when both attempts failed. TC-020's result assertion passed, and its attempt-count assertion failed with `expected:<1> but was:<2>`. That is the interaction check. TC-021's two result assertions also passed, and its attempt-count assertion failed with `expected:<2> but was:<3>`. An unexpected exception is not automatically a defect inside the SDK. It can be a defect in the source. The rule under test is that the SDK does not turn it into `Failure`. Those runs are in `docs/verification/req-004-error-handling.md`.

## REQ-005 selection

| Case | What it distinguishes | Requirement |
|---|---|---|
| TC-023 | Filtered success plus the recorded GET, path, and Accept header | REQ-005.1 |
| TC-024 | The source keeps expired stories | REQ-005.8 |
| TC-025 | Empty HTTP array is `Success` | REQ-005.9 |
| TC-026, TC-027, TC-028 | Non-200 statuses are `Failure` | REQ-005.2 |
| TC-029 through TC-033 | Malformed JSON and schema rejects | REQ-005.7, REQ-005.10 |
| TC-034 | A delayed response becomes `Failure` with `SocketTimeoutException` | REQ-005.5 |
| TC-035 | A later HTTP 200 can succeed after HTTP 500 | REQ-005.12 |
| TC-036 | Unknown JSON fields are ignored | REQ-005.11 |
| TC-037 | A redirect is not followed | REQ-005.3 |
| TC-038 | The legacy method exposes the JSON cause | REQ-005.13 |
| TC-039 through TC-045 | Wrong JSON types, a boolean, a decimal, and an integer outside `Long` | REQ-005.7 |
| TC-046 and TC-047 | `+2000` and `02000` are not JSON integers | REQ-005.7 |
| TC-048 | `Long.MIN_VALUE` and `Long.MAX_VALUE` are kept | REQ-005.7 |
| TC-049 and TC-050 | A bad endpoint or embedded credentials fail before a request | REQ-005.6 |
| TC-051 | HTTP 200, every story expired, including the equal instant | REQ-002.1, REQ-004.2 |
| TC-052 | A valid story and a later invalid story | REQ-005.7 all-or-nothing clarification |
| TC-053 | Invalid JSON, then a valid catalog, same instance | REQ-005.10, REQ-005.12 |
| TC-054 | An endpoint query string is recorded | REQ-005.1 |

On 5 December 2026, mapping a non-200 status to an empty list failed TC-026, TC-027, TC-028, TC-035, and TC-037 on the result assertion. Treating a missing `expiresAtMillis` as null failed only TC-032. Removing `Accept` failed only TC-023, after the filtered list had already matched. Accepting a quoted timestamp failed only TC-033.

An independent review repeated those four mutations on the larger suite and added a fifth: `followRedirects(true)`. TC-037 failed at its `Failure` assertion. The actual value was the filtered catalog from the redirect destination. The assertions that check the recorded path and the absent second request were not reached. Enabling redirect following was detected. It was not detected by the path assertion. Those limits are in `docs/verification/req-005-http-story-source.md`.

## Limits

Partition representatives are not every possible value. This protocol does not claim that the selected cases catch every defect. Use P11 when you need evidence that a particular test can fail. For REQ-004, TC-017 does not detect a source failure that was mapped to empty `Success`, and TC-018 does not detect a catch widened from `StorySourceException` to `Exception`. For REQ-005, only TC-023 checks the Accept header, only TC-032 checks a missing expiration, and only TC-033 checks a quoted timestamp. TC-037's later path assertion is not evidence when its result assertion has already failed. HTTP 200 does not mean the schema is valid. Malformed text such as `{` is a different failure from a JSON object that breaks the schema.

On 7 December 2026 the selection step compared the new cases with the suite that already had 50 tests. TC-006 filters an all-expired list without HTTP. TC-025 is an empty array. TC-035 recovers after HTTP 500. No existing test put a valid story before an invalid one, recovered after `{`, or sent a query string. TC-051 through TC-054 were added for those gaps. The decision table in `docs/test-plans/sdk-outcome-decision-table.md` is the combination view of the same outcomes.

## Choosing a technique

Pick the technique from the requirement and the risk. A numeric comparison needs boundary values. A catalog with several independent fields can use a pairwise matrix instead of every combination. A filter needs a relation such as "later time does not restore a dropped story," plus an expected list written by hand so an empty implementation cannot pass. A sequence of HTTP calls needs the payloads and the request count. A future player screen needs a planned state model, labeled as not implemented.

The longer notes are in `docs/quality/test-design-technique-guide.md` and `docs/test-plans/advanced-test-design.md`.

Statement, branch, condition, and path coverage are structural metrics. This phase did not run a coverage tool, so no percentage is claimed. Pairwise coverage here means the 16 value pairs across three parameter pairs. It does not mean every one of the 12 full combinations.

JUnit 4 parameterized tests keep one method and many rows. Report the method count and the executed row count separately. The XML `tests` attribute counts rows.

A metamorphic check can be true of a wrong function. Filtering twice is true of a function that always returns an empty list. The Day 009 relation tests therefore also assert the stories that must remain.

TC-072 checks three calls on one SDK instance. That is sequential behavior of a stateless loader. It is not a state machine. The planned video-player model is in `docs/test-plans/future-video-player-state-model.md`.

An exploratory charter says what to investigate and what notes to keep. It is not a substitute for the assertions above. Use P11 when a new boundary might be invisible to the old examples. The subtraction mutation is that example.

## Expected artifacts

- A test plan per requirement (`docs/test-plans/`) listing case ids, the class or boundary each represents, and the requirement rule it traces to.
- Test code with hand-written expected values.
- A traceability entry for each test, and a note for any requirement with no test.
- After execution, the report counts, timestamps, and the stated limits of the selection.

## Acceptance criteria

- Each case has one main reason to exist, named in the test.
- Boundaries are covered where a comparison changes the result.
- Assertions compare an explicit expected value that checks the property the requirement names (for example the order of a list, not only its size).
- Every test traces to a requirement id.
- The new cases were compared with existing coverage, so no case is an unexamined duplicate.
- Counts come from the report. A designed but unrun test is labeled as a plan.

## Failure conditions

- The expected value is built by calling the production function.
- An assertion checks only a count where content or order matters.
- A test cannot fail for the defect it claims to detect. Use P11 to check.
- A structural coverage percentage is claimed without a coverage tool having been run.
- A metamorphic relation that an empty implementation also satisfies is used without assertions on the stories that must remain.
- A plan or future model (such as the video-player state model) is described as implemented.

## Escalation or stop conditions

- Stop and return to P02 when a rule is ambiguous or two requirements conflict.
- Stop and use P11 when a new boundary might be invisible to the existing examples.
- Escalate to the requirement owner when a test would need to assert a product decision that is still open.
- Do not add product code only to make a test possible. Raise it as a design question.

## Human review responsibilities

- Confirm the partitions and boundaries are the right ones for the risk.
- Review each expected value against the requirement, not against the output.
- Decide whether a coverage limit is acceptable or needs another case.
- Decide when a case is a duplicate and may be dropped.

## References to actual examples

- [REQ-001 to REQ-005 test plans](../test-plans/README.md) and [sdk outcome decision table](../test-plans/sdk-outcome-decision-table.md)
- [Advanced test design](../test-plans/advanced-test-design.md) and [future video player state model](../test-plans/future-video-player-state-model.md) (planned, not implemented)
- [Test design technique guide](../quality/test-design-technique-guide.md) and [test inventory](../quality/test-inventory.md)
- [REQ-002 content filtering](../verification/req-002-content-filtering.md), [REQ-003 SDK public API](../verification/req-003-sdk-public-api.md), [REQ-004 error handling](../verification/req-004-error-handling.md), [REQ-005 HTTP story source](../verification/req-005-http-story-source.md), and [Day 009 advanced test design](../verification/day-009-advanced-test-design.md)
