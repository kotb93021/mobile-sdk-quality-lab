# Requirements review

Date: 7 December 2026

This review reads REQ-001 through REQ-005 as they stand, including the dated amendments. It does not replace those requirements. Historical ids and accepted ADRs stay in their original files.

A requirement says what an observer can check. An implementation constraint limits how it may be built. A design decision records a choice that could have been different. Those three are labeled below so a test is not mistaken for a product rule, and a product rule is not mistaken for a library choice.

## Classification

| Item | Kind |
|---|---|
| REQ-001, REQ-002, REQ-003.1 through REQ-003.6, REQ-004.1 through REQ-004.7, REQ-005.1 through REQ-005.13 | Functional requirements |
| Timeouts in REQ-005.5, synchronous `loadStories`, and "do not call from the Android main thread" | Non-functional requirements and constraints |
| Absolute http/https endpoint, no userinfo, no cleartext policy in the library, no `INTERNET` permission in the library | Implementation constraints |
| ADR-001 through ADR-005: Kotlin, the pinned toolchain, constructor injection, `Failure` without diagnostics, OkHttp 5.4.0, and a JSON tree | Design decisions |
| All-or-nothing catalog validation, added 7 December 2026 | Additive clarification of REQ-005.7. The parser already failed the whole catalog. The old text did not say so in one sentence |
| One `execute` versus one physical HTTP request | Open product decision. ADR-006 lists the alternatives and does not select one |

## REQ-001 Story expiry

| Field | Review |
|---|---|
| Intended behavior | `isExpired` is true when `currentTime >= expiryTime`, and false otherwise |
| Testability | High. The function takes both times as arguments and returns a boolean |
| Ambiguity | The unit is "the same unit" rather than a named clock. Epoch milliseconds are the example, not a checked type |
| Assumptions | The caller supplies both values. The function does not read a clock |
| Dependencies | None |
| Acceptance criteria | TC-001 false at 999/1000, TC-002 true at 1000/1000, TC-003 true at 1001/1000 |
| Existing evidence | Executed and passed on the 7 December baseline. See `docs/verification/day-008-quality-governance.md` |
| Coverage gaps | Only the `1000` boundary is tested. Negative times and very large `Long` values are not separate expiry cases |
| Open product decisions | None. The `>=` rule is accepted |

## REQ-002 Content filtering

| ID | Intended behavior | Testability | Ambiguity or assumption | Evidence and gap |
|---|---|---|---|---|
| REQ-002.1 | Drop a story when `isExpired` is true, including the equal instant | High | Depends on REQ-001 | TC-006 and TC-007 passed. TC-051 now checks the same rule after a real HTTP 200 |
| REQ-002.2 | Keep a story whose expiration is present and still in the future | High | Same time unit as REQ-001 | TC-005 and TC-007 passed |
| REQ-002.3 | Null expiration means no expiry and the story is kept | High | Null is not the same as a missing JSON field. That second rule is REQ-005.7 | TC-008 and TC-009 passed |
| REQ-002.4 | Keep the relative order of included stories | High | "Relative order" means the input order of survivors, not a sort | TC-009 is the order oracle because its ids are not alphabetical. TC-005 and TC-007 stay green if the result is sorted by id |
| REQ-002.5 | Do not mutate the caller's list | High | The check is a snapshot of a mutable list, not a deep copy of story objects | TC-010 passed |
| REQ-002.6 | An empty input returns an empty list | High | Empty is success, not failure. Failure is REQ-004 | TC-004 passed |

Dependencies: REQ-001. Out of scope, already written in REQ-002: duplicates, sorting, id validation, networking, and authentication. Those are not open defects.

## REQ-003 SDK public API

| ID | Intended behavior | Testability | Ambiguity or assumption | Evidence and gap |
|---|---|---|---|---|
| REQ-003.1 | `StoriesSDK` loads through the injected `StorySource` | High | The source is chosen by the caller. ADR-003 | TC-011 passed |
| REQ-003.2 | The returned list is the REQ-002 subset | High | A test that only counts stories can miss a skipped filter when the source already returned the subset | TC-012 passed. It does not, by itself, detect a skipped filter |
| REQ-003.3 | An empty source returns an empty list | High | Empty is not `Failure` | TC-013 passed |
| REQ-003.4 | Filtering uses the time argument of that request | High | The SDK does not read a clock | TC-014 passed. Its later assertions do not run if an earlier assertion fails |
| REQ-003.5 | Each request calls `loadStories` once | High | "Once" is one method entry. It is not one physical HTTP request. See ADR-006 | TC-011, TC-014, and TC-015 passed against hand-written sources. They do not see OkHttp follow-up |
| REQ-003.6 | Two SDK instances do not share sources | High | "Do not share" means each instance uses the source it was given | TC-015 passed |

The 4 December amendment keeps `getAvailableStories` propagating exceptions. That is REQ-004.7, not a silent change to REQ-003.

Dependencies: REQ-002. Caching, networking, authentication, and asynchronous loading stay out of scope.

## REQ-004 Error handling

| ID | Intended behavior | Testability | Ambiguity or assumption | Evidence and gap |
|---|---|---|---|---|
| REQ-004.1 | A successful load returns `Success` with the filtered stories | High | The expected list is written in the test | TC-016 passed |
| REQ-004.2 | Empty available content is `Success`, not `Failure` | High | This includes a source that returns an empty list and, through REQ-002, a list whose stories are all expired | TC-017 passed. TC-025 and TC-051 cover the HTTP forms |
| REQ-004.3 | `StorySourceException` from the load becomes `Failure` | High | `Failure` carries no message and no cause. That is ADR-004, a design decision, not an unstated accident | TC-018 and TC-020 passed |
| REQ-004.4 | Any other exception from the load propagates | High | The SDK must not catch `Exception` or `Throwable` | TC-019 passed. A widened catch was detected only by that test in the earlier mutation |
| REQ-004.5 | Each request attempts `loadStories` once, and a throw still counts | High | The attempt counter used for failures increments before the throw | TC-016, TC-017, TC-020, and TC-021 passed. A later assertion in the same test is not evidence if an earlier one fails |
| REQ-004.6 | A later request on the same instance can succeed after a failure | High | The second load is a new attempt, not a cache | TC-021 passed. TC-035 and TC-053 are the HTTP forms |
| REQ-004.7 | `getAvailableStories` still propagates `StorySourceException` | High | It does not return `Failure` | TC-022 and TC-038 passed |

`Failure` without diagnostics is testable as "the result equals the `Failure` object". It is not testable as a useful support message, because the contract says there is no message. That gap is RISK-006.

## REQ-005 HTTP story source

| ID | Intended behavior | Testability | Ambiguity or assumption | Evidence and gap |
|---|---|---|---|---|
| REQ-005.1 | `GET` with `Accept: application/json` | High for one fixture | The header check exists only in TC-023. TC-054 checks path and query, not the header | Both passed. A missing header is not proven to fail any other test |
| REQ-005.2 | HTTP 200 is the only accepted status | High for 204, 401, and 500 | Other statuses are the same rule by partition, not by an executed test for each code | TC-026, TC-027, and TC-028 passed. TC-026 uses a body-less 204 |
| REQ-005.3 | Redirects are not followed | High | The client flags are the mechanism. The oracle is `Failure`, not the path, when the result assertion fails first | TC-037 passed on the restored client |
| REQ-005.4 | The application does not retry, and `retryOnConnectionFailure` is false | Partial | This does not mean one physical request. ADR-006 is open | TC-028 and TC-035 passed for the application attempt. The 503 follow-up is characterization, not a passing acceptance test |
| REQ-005.5 | Connect, read, and write 5 seconds; call 10 seconds | Partial | TC-034 uses a shorter test client, 300/300/300/500 ms. It checks the timeout class, not the production 5/10 second values and not the exception message | TC-034 passed. Message text has varied across earlier runs. Duration is not asserted |
| REQ-005.6 | Absolute http or https URL, no username or password | High | Assigned as an id on 5 December 2026. The rule itself was already in the HTTP contract | TC-049 and TC-050 passed, with `requestCount` 0 |
| REQ-005.7 | Schema in the REQ-005 table, including an RFC 8259 integer | High for the listed representatives | All-or-nothing was implicit in `map` and is now an explicit clarification. Duplicate keys, blank ids, and payload size remain out of scope | TC-030 through TC-033, TC-039 through TC-048, and TC-052 passed |
| REQ-005.8 | The source keeps order and raw values. Filtering stays in the SDK | High | The source test must not call `availableStories` to build the expected list | TC-024 and TC-048 passed |
| REQ-005.9 | An empty `stories` array is success | High | This is not the same as a non-empty catalog that filters to empty | TC-025 passed. TC-051 is the filtered-empty HTTP case |
| REQ-005.10 | Malformed JSON is a source failure | High | `{` is one malformed document. It is not every syntax error | TC-029 and the first load of TC-053 passed |
| REQ-005.11 | Unknown fields are ignored | High for one extra root field and one extra story field | Other unknown shapes are not enumerated | TC-036 passed |
| REQ-005.12 | A later request loads again | High | "Again" means a new `loadStories`. It does not forbid an OkHttp follow-up inside one load | TC-035 and TC-053 passed |
| REQ-005.13 | `StorySourceException` keeps a cause when one exists | High when the assertion is reached | A non-200 status has no underlying cause. A timeout and a bad JSON document do | TC-038 passed. TC-045's cause assertion is reached only when the earlier `Failure` assertions pass |

Dependencies: REQ-003 for the SDK boundary, REQ-004 for `Failure`, OkHttp 5.4.0, and kotlinx-serialization-json 1.9.0. Tests depend on MockWebServer on `127.0.0.1`. They do not depend on a production API.

## Assumptions used by this review

- The caller passes `currentTimeMillis`. The SDK does not own a clock.
- A hand-written `StorySource` is enough to test REQ-003 and REQ-004 without HTTP.
- HTTP evidence comes from a loopback server. It does not transfer to a device, TLS, or a proxy.
- Scores and coverage statements elsewhere in `docs/quality/` are engineering judgments about this lab. They are not production incident rates.

## What this review does not do

It does not rewrite an accepted ADR. It does not treat a requirement-to-test link as complete behavioral coverage. It does not choose ADR-006.
