# SDK outcome decision table

Date: 7 December 2026

This table is for `StoriesSDK.loadAvailableStories` when the source is `HttpStorySource`. The outcomes are `Success` with stories, `Success` with an empty list, or `Failure`.

Conditions:

| Key | Condition | Values |
|---|---|---|
| E | HTTP exchange | Completed, or failed before a usable status |
| S | Final HTTP status | Accepted only for 200, otherwise rejected |
| J | Response schema | Valid catalog, or invalid JSON or schema |
| C | Content after filtering | At least one story available, or none |

A condition that the code does not evaluate is `n/a`. An infeasible combination is not given an outcome.

| Rule | E | S | J | C | Outcome | Tests that reached this outcome |
|---|---|---|---|---|---|---|
| D1 | Failed | n/a | n/a | n/a | `Failure` | TC-034, cause class `SocketTimeoutException` |
| D2 | Completed | Rejected | n/a | n/a | `Failure` | TC-026 body-less 204, TC-027 HTTP 401, TC-028 HTTP 500 |
| D3 | Completed | Accepted | Invalid | n/a | `Failure` | TC-029 through TC-033, TC-039 through TC-047, TC-052 |
| D4 | Completed | Accepted | Valid | Available | `Success` with the filtered stories | TC-023, the second load of TC-035, TC-036, the second load of TC-053, TC-054 |
| D5 | Completed | Accepted | Valid | Unavailable | `Success` with an empty list | TC-025 for an empty array. TC-051 for a non-empty catalog whose stories are all expired, including the exact boundary |
| D6 | Completed, then an OkHttp follow-up | Whatever the follow-up returns | Depends on that second body | Depends on that body | Not an accepted rule | The 5 December HTTP 503 probe. Characterization only |

## Combinations that are not rules

| Combination | Why it has no outcome here |
|---|---|
| Failed exchange and accepted status | The status is not available to the application rule |
| Rejected status and a valid body treated as `Success` | REQ-005.2 rejects the status before the body is a success. Mutation A showed the opposite as a defect, not as a rule |
| Valid story followed by an invalid story, returned as partial `Success` | The 7 December clarification says the catalog fails as a whole. TC-052 expects `Failure` |

## Unexpected exceptions

These are not rows in the success table.

| Situation | Expected propagation | Evidence |
|---|---|---|
| `getAvailableStories` and the source throws `StorySourceException` | The exception leaves the method, including its cause when one exists | TC-022, TC-038. TC-045 also checks `NumberFormatException` as the cause, and that assertion runs only after the earlier `Failure` assertions in the same test |
| `loadAvailableStories` and the source throws something other than `StorySourceException` | That exception leaves the method. It is not `Failure` | TC-019 |
| Constructor receives a bad endpoint | `IllegalArgumentException` before any request. This is not a load result | TC-049, TC-050 |

## Coverage limit

A row names tests that have passed for one representative. It does not mean every status code, every JSON shape, or every network failure was executed. D6 is deliberately not marked executed-and-passed as an acceptance rule.
