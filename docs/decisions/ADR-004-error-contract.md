# ADR-004: Result for expected source failures

- Status: Accepted
- Date: 4 December 2026
- Scope: `StoriesSDK.loadAvailableStories`. `getAvailableStories` stays as accepted in ADR-003.

## Context

ADR-003 lets every exception from `loadStories` propagate. Callers of a public SDK also need a documented way to handle the failure a content source is expected to report, without treating an empty catalog as that failure and without hiding programming defects.

## Decision

Add `loadAvailableStories`. It calls `source.loadStories` once inside a `try`. The `catch` names only `StorySourceException` and returns `StoryLoadResult.Failure`. The filter runs outside that `try`, through the existing `availableStories` function, and the method returns `StoryLoadResult.Success`.

`StoryLoadResult` is a sealed interface with `Success(stories)` and `Failure`. `Failure` carries no message and no cause.

`getAvailableStories` is unchanged. It still has no `try` and still propagates exceptions, including `StorySourceException`.

The SDK does not catch `Throwable` or a general `Exception`. It does not retry, cache, log, or load on another thread.

## Why both methods stay

`getAvailableStories` already has callers, tests, and a contract: the list comes back, or the exception comes out. Changing that method to return `Failure` would break TC-011 through TC-015 and would surprise an integrator who catches exceptions.

The new method is opt-in. An integrator can adopt the result type without a silent change to the old method. The cost is two public ways to load. They share the source and the filter, but they do not share an error policy. TC-022 checks that the old method still throws. TC-018 checks that the new method returns `Failure` for the same exception type.

Keeping the old method also keeps a path that still exposes the exception object. `Failure` cannot, because it has no diagnostic payload.

## Consequences

- A caller of `loadAvailableStories` must branch on `Success` and `Failure`. An empty list appears only inside `Success`.
- `Failure` cannot tell the caller which message or cause the source used. That detail is discarded on purpose in this phase. Amendment, 5 December 2026: `HttpStorySource` still puts the HTTP or JSON failure on `StorySourceException`. `loadAvailableStories` still discards that object. `getAvailableStories` still exposes it.
- An unexpected exception still aborts the call. Tests can use `assertThrows` to see it.
- A later request is independent. The SDK does not remember `Failure`.
- `availableStories` remains the only filter. The catch does not wrap it, so a defect inside the filter is not reported as a source failure.

## Alternatives

| Alternative | Why it was not selected |
|---|---|
| Catch `StorySourceException` inside `getAvailableStories` and return an empty list | That is the silent failure Mutation A demonstrated. Empty content and source failure become the same list. |
| Change `getAvailableStories` to return `StoryLoadResult` | Existing callers and tests would break. The legacy contract is still valid. |
| Catch `Exception` or `Throwable` | Programming defects would become `Failure`. TC-019 failed when the catch was widened to `Exception`. |
| Put the exception inside `Failure` | Useful later, but this phase keeps the result minimal and documents that limit. |
| Retry the load | REQ-004.5 requires one attempt per request. |
