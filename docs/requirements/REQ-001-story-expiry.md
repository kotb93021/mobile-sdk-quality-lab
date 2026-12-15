# REQ-001: Story expiry

## Statement

A story is considered expired when the current time is equal to or greater than its expiration time.

## API

```kotlin
fun isExpired(currentTime: Long, expiryTime: Long): Boolean
```

| Input | Rule |
|---|---|
| `currentTime < expiryTime` | Return `false`. The story is still active. |
| `currentTime == expiryTime` | Return `true`. The story expires at that instant. |
| `currentTime > expiryTime` | Return `true`. The story is past its expiration time. |

`currentTime` and `expiryTime` are caller-supplied values. They must use the same unit, such as epoch milliseconds. The function does not read a clock, an Android `Context`, the network, or a database.

## Implementation

`sdk/src/main/kotlin/com/mobilesdkqualitylab/sdk/StoryExpiry.kt`

## Acceptance checks

| Test | Boundary point | Expected |
|---|---|---|
| TC-001 | One unit before expiry | `false` |
| TC-002 | Equal to expiry | `true` |
| TC-003 | One unit after expiry | `true` |

The executed results are in `docs/verification/req-001-unit-tests.md`.
