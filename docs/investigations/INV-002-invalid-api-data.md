# INV-002: Invalid API data accepted as valid content

Date: 5 December 2026

This is a controlled simulation. The defect was introduced on purpose in a local mutation, observed with the unit-test suite, and removed. It is not a production incident. No customer, production log, or incident history is claimed.

The procedure follows P05. The command evidence is in `docs/verification/req-005-http-story-source.md` under Mutation B.

## Symptom

Invalid API data is accepted as valid content. A story that omits `expiresAtMillis` is treated as a story with no expiration.

## Expected behavior

REQ-005.7: `expiresAtMillis` must be present. Explicit JSON null means no expiration. A missing field is invalid and becomes `StorySourceException`. `loadAvailableStories` then returns `Failure`.

## Actual behavior

`loadAvailableStories` returned `Success(stories=[Story(id=missing-expiry, expiresAtMillis=null)])`.

## HTTP fixture

Status: 200.

Body:

```json
{"stories":[{"id":"missing-expiry"}]}
```

The server was MockWebServer on loopback. The request path was the caller-configured `/v1/stories`.

## API contract violation

The catalog schema requires `expiresAtMillis` on every story. Omitting it is not the same value as `"expiresAtMillis": null`. The mixed catalog used by TC-023 contains an explicit null and is valid. This fixture does not.

## Competing hypotheses

| ID | Hypothesis | What would support it |
|---|---|---|
| H1 | The body contained explicit JSON null, so a null expiration is correct | The fixture includes `"expiresAtMillis": null` |
| H2 | The SDK filter dropped the story and the result is an empty success | The actual list is empty |
| H3 | The parser treated the missing key as null and the SDK kept that story | The fixture omits the key, and the result contains `Story(id=missing-expiry, expiresAtMillis=null)` |

## Execution flow

1. `StoriesSDK.loadAvailableStories` calls `HttpStorySource.loadStories` once.
2. OkHttp performs `GET` and receives HTTP 200.
3. `response.use` reads the body and calls `parseStoryCatalog`.
4. The root object and the `stories` array are valid. The story object has `id` and no `expiresAtMillis`.
5. The defective parser substitutes `JsonNull` for the missing key.
6. `parseExpiration` maps `JsonNull` to a Kotlin null.
7. The source returns one `Story`. It does not filter.
8. `availableStories` keeps a null expiration.
9. The SDK returns `Success`.

## Evidence used to isolate the cause

TC-032 failed at `HttpStorySourceTest.kt:184` with `AssertionError`. Expected `Failure`. Actual `Success(stories=[Story(id=missing-expiry, expiresAtMillis=null)])`. The HTTP suite at `2026-12-05T10:11:34.203Z` had 1 failure. The full Gradle summary was `38 tests completed, 1 failed`. The other 37 tests passed.

H1 is rejected because the fixture text has no `expiresAtMillis` key. TC-023 still passed in this run, and its body does contain explicit null. Those two bodies are different.

H2 is rejected because the actual list contains the story. The filter did not drop it. A null expiration is supposed to be kept once parsing has accepted it.

H3 matches the actual value and the only edit: the missing-key branch returned `JsonNull` instead of throwing.

## Confirmed cause

The missing-field branch in `parseStory` treated an absent `expiresAtMillis` as `JsonNull`. That is the introduced defect. The HTTP status was 200, and the SDK filter behaved as it does for a real null expiration.

## Regression test

TC-032. It stays red while the missing key is accepted and green after the throw is restored. TC-023 remains the check that explicit null is still valid, so the fix must not reject `"expiresAtMillis": null`.

## Restoration evidence

The original `StoryCatalogJson.kt` bytes were written back. The comparison matched, length 2996. The later full run exited 0 with 38 executed, 38 passed, 0 failed, 0 errors, and 0 skipped. `HttpStorySourceTest` at `2026-12-05T10:12:10.360Z` had 0 failures. Both AAR files were rebuilt. `checkDebugAarMetadata` passed.

## Remaining limitations

`Failure` still does not carry the schema message. A caller of `loadAvailableStories` cannot see that the key was missing. `getAvailableStories` can, because it propagates `StorySourceException`.

TC-024 does not detect this defect. Its stories include `expiresAtMillis`. This record covers one controlled edit. It does not show how a live service would emit this body.

## Independent confirmation

On 5 December 2026 the same simulated edit was repeated from the reviewed parser. It was still a local mutation, not a production incident. `HttpStorySourceTest` at `2026-12-05T10:51:08.861Z` had 28 tests, 1 failure, 0 errors, and 0 skipped. TC-032 failed again at line 184. Expected `Failure`. Actual `Success(stories=[Story(id=missing-expiry, expiresAtMillis=null)])`. The failure is an `AssertionError`. It is not a stack from the omitted JSON key, because the defective parser returned a story. The source was restored after the run. The full counts are in `docs/verification/req-005-http-story-source.md`.
