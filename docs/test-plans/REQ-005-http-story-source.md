# Test plan: REQ-005 HTTP story source

The tests are HTTP integration tests. Each one starts its own MockWebServer on `127.0.0.1` and port 0, sends a real local request, and closes the server afterward. Expected lists are written in the test. They are not produced by calling `availableStories` from the assertion.

| Case | Fixture | Expected observation | Requirement |
|---|---|---|---|
| TC-023 | HTTP 200 mixed catalog | Filtered `Success`, `GET`, path `/v1/stories`, `Accept: application/json`, one recorded request for this HTTP 200 fixture | REQ-005.1, REQ-005.8 through the SDK |
| TC-024 | Same catalog, source called directly | All four stories, including expired, in source order | REQ-005.8 |
| TC-025 | HTTP 200 `{"stories":[]}` | `Success` with an empty list | REQ-005.9 |
| TC-026 | HTTP 204 with no body | `Failure` | REQ-005.2 |
| TC-027 | HTTP 401 | `Failure` | REQ-005.2 |
| TC-028 | HTTP 500 | `Failure` and one recorded request | REQ-005.2, REQ-005.4 |
| TC-029 | `{` | `Failure` | REQ-005.10 |
| TC-030 | JSON object without `stories` | `Failure` | REQ-005.7 |
| TC-031 | Numeric `id` | `Failure` | REQ-005.7 |
| TC-032 | Object with `id` and no `expiresAtMillis` | `Failure` | REQ-005.7 |
| TC-033 | `"expiresAtMillis": "2000"` | `Failure` | REQ-005.7 |
| TC-034 | Headers delayed 5 seconds, client timeouts of 300/300/300/500 ms | `Failure`, cause is `SocketTimeoutException` | REQ-005.5 |
| TC-035 | HTTP 500, then HTTP 200 | `Failure`, then the fresh filtered `Success`, two requests | REQ-005.12, REQ-005.4 |
| TC-036 | Extra root and story fields | Mapped story ignores those fields | REQ-005.11 |
| TC-037 | HTTP 302 to a local path that has a valid catalog waiting | `Failure`, and that path is not requested | REQ-005.3 |
| TC-038 | `{` through `getAvailableStories` | `StorySourceException` whose cause is `SerializationException` | REQ-005.13 |
| TC-039 | HTTP 200 JSON array root | `Failure` | REQ-005.7 |
| TC-040 | HTTP 200 `stories` object | `Failure` | REQ-005.7 |
| TC-041 | HTTP 200 string inside `stories` | `Failure` | REQ-005.7 |
| TC-042 | HTTP 200 story with no `id` | `Failure` | REQ-005.7 |
| TC-043 | `"expiresAtMillis": true` | `Failure` | REQ-005.7 |
| TC-044 | `"expiresAtMillis": 1.5` | `Failure` | REQ-005.7 |
| TC-045 | Integers above `Long.MAX_VALUE` and below `Long.MIN_VALUE` | `Failure`, and the legacy cause is `NumberFormatException` | REQ-005.7, REQ-005.13 |
| TC-046 | `"expiresAtMillis": +2000` | `Failure` | REQ-005.7 |
| TC-047 | `"expiresAtMillis": 02000` | `Failure` | REQ-005.7 |
| TC-048 | `Long.MIN_VALUE` then `Long.MAX_VALUE` | The source returns both values, in that order | REQ-005.7, REQ-005.8 |
| TC-049 | Relative path, `ftp` URL, and blank endpoint | `IllegalArgumentException` before any request | REQ-005.6 |
| TC-050 | `http://user:secret@127.0.0.1/v1/stories` | `IllegalArgumentException` before any request | REQ-005.6 |
| TC-051 | HTTP 200 catalog with an expired story and an exact-boundary story | `Success` with an empty list, not `Failure` | REQ-002.1, REQ-004.2, REQ-005.2 |
| TC-052 | HTTP 200 with one valid story, then a numeric `id` | `Failure`, not a `Success` that keeps the valid prefix | REQ-005.7, all-or-nothing clarification of 7 December 2026 |
| TC-053 | `{`, then a valid one-story catalog, same SDK instance | `Failure`, then `Success` containing that fresh story | REQ-005.10, REQ-005.12 |
| TC-054 | Endpoint `/v1/stories?locale=en&page=1` | `GET`, encoded path `/v1/stories`, encoded query `locale=en&page=1`, and the fresh `Success` | REQ-005.1 |

TC-026 uses a 204 response with no body. A 204 that also carries a JSON body can fail inside the HTTP stack before the status branch runs. That fixture would not prove the status rule.

TC-034 does not assert an exact duration. The JUnit method deadline is 15 seconds. The client call timeout is 500 milliseconds. The server delay is 5 seconds.

TC-039 through TC-050 were added on 5 December 2026 after the original 16 HTTP tests. They call `HttpStorySource`. They do not replace it with a stub. TC-046 and TC-047 were red before the integer-literal check and green after it. TC-048 checks the two Long boundaries on the source, so the SDK filter cannot hide a boundary value.

TC-023's "one recorded request" is the observation for that HTTP 200 exchange. It is not a claim that every `execute` writes exactly one packet. TC-006 already filters an all-expired list without HTTP. TC-025 is an empty array, not a catalog that becomes empty only after filtering. TC-035 recovers after HTTP 500, not after invalid JSON. No earlier test sent a query string. TC-051 through TC-054 were added on 7 December 2026 for those four gaps. None of them replaces an existing case.

Amendment, 7 December 2026: a catalog that contains both a valid story and a later invalid story is `Failure`. The valid prefix is discarded. That is the all-or-nothing clarification in REQ-005. It was not a separate product feature.

## Out of scope

Production APIs, credentials, authentication refresh, caching, device execution, and TLS. The local server is HTTP on loopback.
