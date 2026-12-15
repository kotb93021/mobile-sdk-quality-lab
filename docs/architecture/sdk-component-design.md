# SDK component design

Date: 5 December 2026

This note describes the code that exists. It does not describe a sample app or a cache. The HTTP path is in `http-data-flow.md`.

## Responsibilities

| Component | Responsibility |
|---|---|
| `Story` | Holds an id and an optional expiration instant. |
| `isExpired` | Decides REQ-001 for two caller-supplied times. |
| `availableStories` | Applies REQ-002 to a list without loading or storing it. |
| `StorySource` | The contract for obtaining the current list of stories. |
| `HttpStorySource` | Loads a catalog with one `loadStories` call and one `Call.execute`, then validates its JSON. It does not filter. |
| `StorySourceException` | The expected operational failure from a source load. |
| `StoryLoadResult` | `Success` with the filtered stories, or `Failure` with no diagnostic payload. |
| `StoriesSDK` | The public entry point. It loads once per request and delegates filtering. |

`StoriesSDK` does not decide where stories come from. A caller supplies that decision by passing a `StorySource` to the constructor.

Amendment, 7 December 2026: one `execute` is one OkHttp call execution. It is not a guarantee of one physical HTTP request. The HTTP 503 with `Retry-After: 0` observation remains characterization evidence in the REQ-005 verification record. ADR-006 leaves the product choice open.

## Public API

```kotlin
interface StorySource {
    fun loadStories(): List<Story>
}

class StoriesSDK(private val source: StorySource) {
    fun getAvailableStories(currentTimeMillis: Long): List<Story>
    fun loadAvailableStories(currentTimeMillis: Long): StoryLoadResult
}

sealed interface StoryLoadResult {
    data class Success(val stories: List<Story>) : StoryLoadResult
    object Failure : StoryLoadResult
}
```

`isExpired` and `availableStories` remain public so their existing tests can call them directly. `StoriesSDK` reuses `availableStories` instead of copying the filter.

`getAvailableStories` and `loadAvailableStories` share the source and the filter. They do not share an error policy. The legacy method propagates exceptions. The result method catches only `StorySourceException` around the load. ADR-004 records that split.

## Dependency direction

```mermaid
flowchart LR
    caller[Caller]
    sdk[StoriesSDK]
    source[StorySource]
    filter[availableStories]
    rule[isExpired]
    caller -->|currentTimeMillis| sdk
    caller -->|constructs with| source
    sdk -->|loadStories once| source
    sdk -->|stories and time| filter
    filter -->|non-null expiry| rule
```

The source implementation is supplied by the caller. Tests use small hand-written sources or `HttpStorySource` against MockWebServer. `HttpStorySource` is synchronous and does not filter expired stories.

## Loading behavior

Both public methods call `loadStories` on the calling thread and wait. Neither method caches the list. The next request calls `loadStories` again.

If `loadStories` throws from `getAvailableStories`, the exception leaves that method. There is no retry.

`loadAvailableStories` places only the `loadStories` call in a `try`. A `StorySourceException` becomes `StoryLoadResult.Failure`. `Failure` does not include the message or the cause. Any other exception leaves the method. A returned list is filtered with `availableStories` outside the `catch`, then wrapped in `Success`. An empty filtered list is still `Success`.

## Test boundary

SDK tests see the returned list or `StoryLoadResult`, and how many times the test source was entered. They do not read private fields. The filter tests still call `availableStories` without an SDK, so a filter defect can be separated from a source defect. Attempt counters used for failures increase before the source throws.
