# REQ-004: Explicit SDK error handling

## Statement

`StoriesSDK.loadAvailableStories` reports the outcome of one source load. An expected source failure is a result. An unexpected exception is a defect and leaves the method.

`getAvailableStories` keeps the behavior from REQ-003, including exception propagation.

## Expected failures and unexpected defects

An expected operational failure is a condition the source is allowed to report during normal use. `StorySourceException` is that condition. The SDK catches it at the load and returns `StoryLoadResult.Failure`.

An unexpected programming defect is any other throwable from that load, such as `IllegalStateException`. The SDK does not catch it. The caller sees the same exception the source threw.

An empty list is not a failure. It is successful content with nothing available.

## Rules

| ID | Rule |
|---|---|
| REQ-004.1 | A successful load returns `Success` containing the stories `availableStories` would keep. |
| REQ-004.2 | A successful load of empty content returns `Success` with an empty list. |
| REQ-004.3 | `StorySourceException` from the load returns `Failure`. |
| REQ-004.4 | Any other exception from the load propagates. It is not caught and it is not turned into `Failure` or an empty `Success`. |
| REQ-004.5 | Each request attempts `loadStories` exactly once. A throw still counts as an attempt. |
| REQ-004.6 | After a failed request, a later request on the same instance loads again and can return `Success` from fresh content. |
| REQ-004.7 | `getAvailableStories` still propagates `StorySourceException`. It does not return `Failure`. |

## API

```kotlin
class StorySourceException(
    message: String,
    cause: Throwable? = null,
) : Exception(message, cause)

sealed interface StoryLoadResult {
    data class Success(val stories: List<Story>) : StoryLoadResult
    object Failure : StoryLoadResult
}
```

`Failure` is intentionally small. It does not carry the message, the cause, or a stack trace. A caller that needs those details still has `getAvailableStories`, which propagates the exception.

## Out of scope

Retry, caching, networking, asynchronous loading, logging, and changes to `Story`, `isExpired`, or `availableStories`. The SDK does not catch `Throwable` and does not catch a broad `Exception`.
