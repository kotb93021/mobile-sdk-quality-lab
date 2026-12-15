# REQ-005: HTTP story source and API contract

## Statement

`HttpStorySource` is a `StorySource`. It loads one HTTP catalog and returns `Story` values. `StoriesSDK` still decides which of those stories are available. The lab endpoint is chosen by the caller. Tests call a local MockWebServer. They do not call a production API.

These rules are lab contract decisions. They are not a claim about any external content service.

## HTTP contract

| Rule | Decision |
|---|---|
| Method | `GET` |
| Header | `Accept: application/json` |
| Authentication | None in this phase. An endpoint that contains a username or password is rejected when the source is constructed |
| Success status | HTTP 200 is the only accepted status |
| Redirects | Not followed |
| Application retry | None |
| OkHttp recovery | `retryOnConnectionFailure` is false |
| Timeouts | Connect 5 seconds, read 5 seconds, write 5 seconds, call 10 seconds |
| Bodies | Closed on the success path and on the failure path |

A non-200 status, an `IOException`, and a JSON or schema failure become `StorySourceException`. The underlying cause is kept when one exists. `loadAvailableStories` still returns `Failure` with no diagnostic payload. `getAvailableStories` still lets `StorySourceException` propagate, including its cause.

## JSON schema

```json
{
  "stories": [
    {
      "id": "story_001",
      "expiresAtMillis": 2000
    }
  ]
}
```

| Rule | Decision |
|---|---|
| Root | JSON object |
| `stories` | Required JSON array. An empty array is valid |
| Each story | JSON object |
| `id` | Required JSON string. A numeric id is rejected |
| `expiresAtMillis` | Required. JSON null or a JSON integer that fits in a `Long` |
| Explicit null | Means no expiration |
| Missing field | Invalid. It is not treated as null |
| Numeric strings | Rejected. `"2000"` is not a number |
| Unknown fields | Allowed and ignored |
| Order and values | Preserved |
| Filtering | Not done in this source |

## Out of scope

Duplicate id checks, blank id policy, duplicate JSON keys, payload-size limits, authentication, caching, and retry. Android cleartext traffic is not enabled by this library. A host app that uses HTTP needs its own network-security configuration and the `INTERNET` permission.

`loadStories` is synchronous. Do not call it from the Android main thread.

## Acceptance checks

TC-023 through TC-038. Results are in `docs/verification/req-005-http-story-source.md`.

Amendment, 5 December 2026: TC-039 through TC-050 cover schema and constructor cases that this contract already required and the first test plan did not name. The original TC-023 through TC-038 records are unchanged.

A JSON integer in this contract is the form defined by RFC 8259 for an integer number: an optional leading minus, then either `0` or a digit from `1` to `9` followed by digits. `+2000` and `02000` are not that form. The first parser accepted both because the JSON library kept the raw literal and `toLong()` accepted it. TC-046 and TC-047 failed on that parser, and the parser now rejects those literals. `Long.MIN_VALUE` and `Long.MAX_VALUE` remain valid. An integer outside that range remains invalid, and the `NumberFormatException` stays as the cause.

## Rule identifiers

The prose above is the contract. The tests and the first verification record cite the ids below. REQ-005.6 was not used by TC-023 through TC-038. The amendment assigns it to the constructor rule that the HTTP contract already stated.

| ID | Rule |
|---|---|
| REQ-005.1 | `GET` with `Accept: application/json` |
| REQ-005.2 | HTTP 200 is the only accepted status |
| REQ-005.3 | Redirects are not followed |
| REQ-005.4 | The application does not retry. `retryOnConnectionFailure` is false |
| REQ-005.5 | Connect, read, and write are 5 seconds. The call timeout is 10 seconds |
| REQ-005.6 | The endpoint is an absolute `http` or `https` URL and contains no username or password. This id was assigned on 5 December 2026 |
| REQ-005.7 | The schema in the table above, including a JSON integer for `expiresAtMillis` |
| REQ-005.8 | Source order and raw values are preserved. Filtering stays in `StoriesSDK` |
| REQ-005.9 | An empty `stories` array is success |
| REQ-005.10 | Malformed JSON is a source failure |
| REQ-005.11 | Unknown fields are ignored |
| REQ-005.12 | A later request on the same SDK instance loads again |
| REQ-005.13 | `StorySourceException` keeps an underlying cause when one exists |

REQ-005.4 does not say that OkHttp can never send a second packet. `retryOnConnectionFailure(false)` stops connection recovery and the HTTP 408 follow-up. It does not stop OkHttp's own follow-up when the status is 503 and `Retry-After` is `0`. That observed limit is in the verification record.

Amendment, 7 December 2026: "one HTTP catalog" means one `loadStories` invocation and one `Call.execute`. It does not mean one physical HTTP request. The 5 December HTTP 503 observation stays characterization evidence. It is not an acceptance rule that a second request must occur, and it is not an acceptance rule that a second request must never occur. The open alternatives are in `docs/decisions/ADR-006-http-request-cardinality.md`. No retry policy was added.

The same amendment clarifies catalog validation. If any story element violates the schema, the load fails. A valid story that appears before the invalid element is not returned. The parser already threw on the first invalid story. This sentence makes that all-or-nothing result explicit. It does not rewrite the 5 December schema table, and it does not add partial-success behavior. TC-052 locks the clarified result.
