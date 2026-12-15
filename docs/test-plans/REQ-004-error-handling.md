# Test plan: REQ-004 error handling

## Partitions

| Partition | Expected observation | Test |
|---|---|---|
| Source returns mixed expired, boundary, active, and null-expiry stories | `Success` with the active and null-expiry stories, in that order, after one attempt | TC-016 |
| Source returns an empty list | `Success` with an empty list, not `Failure`, after one attempt | TC-017 |
| Source throws `StorySourceException` | `Failure` | TC-018 |
| Source throws `IllegalStateException` | The same exception propagates | TC-019 |
| Source increments an attempt counter, then throws `StorySourceException` | `Failure`, and the counter is 1 | TC-020 |
| First attempt throws `StorySourceException`; the next attempt returns fresh stories | First result is `Failure`; second is the filtered `Success`; two attempts | TC-021 |
| Legacy `getAvailableStories` and a source that throws `StorySourceException` | The same exception propagates | TC-022 |

## How the doubles are counted

An attempted call is a call that entered `loadStories`. `FixedListSource`, `AttemptCountingSource`, and `FailThenReturnSource` increase the counter before they return or throw. A successful response is a call that returned a list. TC-016 and TC-017 check one attempt on a successful load. TC-020 checks one attempt that then throws. TC-021 checks two attempts across one failure and one later success.

The expected lists are written in the tests. They are not produced by calling `availableStories` from the assertion.

## What each check is for

TC-017 exists so an empty payload is not treated as `Failure`. TC-018 exists so a source failure is not treated as an empty success. Those two outcomes look similar to a caller who only checks the list size, which is why the result type is part of the expected value.

TC-019 uses `assertThrows` and then `assertSame` on the thrown instance. The identity check is reached only when an exception actually leaves the SDK.

TC-022 protects the old method. A result-based catch added around `loadAvailableStories` must not also swallow exceptions from `getAvailableStories`.

## Out of scope

Network failures, retries, caches, threads, logging, and device execution. No mocking library is used.
