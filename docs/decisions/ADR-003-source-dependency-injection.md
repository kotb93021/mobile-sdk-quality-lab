# ADR-003: Inject the story source

- Status: Accepted
- Date: 3 December 2026
- Scope: `StoriesSDK` construction. No network source is included.

## Context

REQ-003 needs the SDK to obtain stories and then apply REQ-002. The place those stories come from is not part of the expiry rule. Tests need a way to supply an empty list, a mixed list, or a list that changes between requests.

## Decision

`StoriesSDK` takes a `StorySource` in its constructor and keeps that reference private. It does not construct a concrete source itself. Each `getAvailableStories` call loads that source once and passes the list to the existing `availableStories` function.

No dependency-injection framework is added.

## Why the constructor

The source is required for every request, and it does not change during the object's life in this phase. Putting it in the constructor makes that requirement visible at the creation site. A method argument would allow a different source on every call, which REQ-003 does not ask for. A source built inside `StoriesSDK` would hide the dependency and force every test to use that one implementation.

Two instances can therefore hold two sources. TC-015 checks that they do not share results.

## Consequences

- Production code needs a `StorySource` implementation before it can load real stories. Amendment, 5 December 2026: `HttpStorySource` is that implementation for the lab HTTP contract. ADR-005 records the client and the parser. No sample app is included.
- The SDK stays synchronous. A slow `loadStories` blocks the caller.
- Nothing is cached. Freshness is the responsibility of the source and of calling `loadStories` again.
- Exceptions from `loadStories` propagate. Recovery is a later decision. Amendment, 4 December 2026: that propagation remains the contract of `getAvailableStories`. ADR-004 adds `loadAvailableStories`, which catches only `StorySourceException`. The legacy method is unchanged.
- `availableStories` stays the single copy of the filter. Bypassing it is visible to the SDK tests that expect expired stories to be absent.

## Alternatives

| Alternative | Why it was not selected |
|---|---|
| Construct one concrete source inside `StoriesSDK` | Tests could not substitute an empty source or a changing source without editing the SDK. |
| Pass the source into `getAvailableStories` | The dependency would be optional per call, and instances would not own a source as REQ-003.6 describes. |
| Copy the filter into `StoriesSDK` | REQ-001 and REQ-002 logic would exist twice and could drift. |
| Add a dependency-injection framework | The object graph is one constructor argument. A framework would add a dependency without a second wiring problem. |
