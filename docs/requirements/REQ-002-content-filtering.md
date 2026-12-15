# REQ-002: Content filtering

## Statement

Given a list of stories and a current time, return the stories that are still available.

## Rules

| ID | Rule |
|---|---|
| REQ-002.1 | Exclude a story when `isExpired(currentTimeMillis, expiresAtMillis)` is true. |
| REQ-002.2 | Include a story when its expiration time is present and `isExpired` is false. |
| REQ-002.3 | Include a story whose expiration time is null. Null means the story has no expiration time. |
| REQ-002.4 | Keep the original relative order of the stories that are included. |
| REQ-002.5 | Do not add, remove, or reorder items in the caller's collection. |
| REQ-002.6 | Return an empty list when the input list is empty. |

Non-null timestamps are milliseconds on the same time reference. Expiry at the current millisecond is expired, because REQ-001 uses `>=`.

## API

```kotlin
data class Story(
    val id: String,
    val expiresAtMillis: Long?,
)

fun availableStories(
    stories: List<Story>,
    currentTimeMillis: Long,
): List<Story>
```

## Out of scope

Duplicate removal, sorting, identifier validation, networking, and authentication.

## Acceptance checks

TC-004 through TC-010 in `docs/test-plans/REQ-002-content-filtering.md`. Executed results are in `docs/verification/req-002-content-filtering.md`.
