# REQ-003: SDK public API and content source integration

## Statement

The SDK loads stories from a caller-supplied source and returns the stories that are available at a caller-supplied time.

## Rules

| ID | Rule |
|---|---|
| REQ-003.1 | `StoriesSDK` obtains stories by calling the injected `StorySource`. |
| REQ-003.2 | The returned list is the available subset defined by REQ-002. |
| REQ-003.3 | An empty source produces an empty list. |
| REQ-003.4 | Filtering uses the `currentTimeMillis` argument for that request. |
| REQ-003.5 | Each request calls `loadStories` exactly once and uses the list returned by that call. |
| REQ-003.6 | Two `StoriesSDK` instances can be given different sources and do not share those sources. |

## API

```kotlin
interface StorySource {
    fun loadStories(): List<Story>
}

class StoriesSDK(
    private val source: StorySource,
) {
    fun getAvailableStories(currentTimeMillis: Long): List<Story>
}
```

## Out of scope

Caching, networking, authentication, asynchronous loading, and an error-recovery policy. A source exception is allowed to propagate. Error handling is reserved for a later day.

Amendment, 4 December 2026: that later day is REQ-004. `getAvailableStories` still lets a source exception propagate. Expected `StorySourceException` handling belongs to the separate `loadAvailableStories` method in ADR-004. The REQ-003 rules above are unchanged.

## Acceptance checks

TC-011 through TC-015. Results are in `docs/verification/req-003-sdk-public-api.md`.
