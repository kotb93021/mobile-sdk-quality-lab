# ADR-006: HTTP request cardinality

- Status: Open
- Date: 7 December 2026
- Scope: What "one load" means for `HttpStorySource`. No client change is authorized by this record.

## Context

REQ-005.4 says the application does not retry and that `retryOnConnectionFailure` is false. The 5 December verification record separates four different counts:

| Count | What it is in the current code |
|---|---|
| One SDK method invocation | One call to `loadAvailableStories` or `getAvailableStories` |
| One source method invocation | That SDK call enters `loadStories` once |
| One OkHttp call execution | `loadStories` calls `Call.execute` once |
| Physical HTTP requests | The number of requests MockWebServer recorded |

Those four are not the same number. A local probe on the production client, after 13 single catalog requests, queued HTTP 503 with `Retry-After: 0` and then a valid HTTP 200. `requestCount` moved from 13 to 15, and `loadAvailableStories` returned `Success` for the second body. HTTP 503 without `Retry-After` moved the count by 1 and returned `Failure`. HTTP 408, with a valid HTTP 200 queued behind it, also moved the count by 1 and returned `Failure`.

The OkHttp 5.4.0 follow-up path for 503 does not consult `retryOnConnectionFailure`. The 408 path does. The application still does not contain a retry loop.

This record does not choose a product rule. The 503 observation remains characterization evidence. It is not a permanent acceptance requirement.

## Alternatives

### 1. Accept the current documented OkHttp follow-up behavior

Keep `execute` once, keep `retryOnConnectionFailure(false)`, and document that HTTP 503 with `Retry-After: 0` may produce a second request and may accept the second body.

Trade-off: no new code and no new dependency. Integrators can still see a second request and a `Success` that came from a body the application did not explicitly retry. RISK-005 stays high because the behavior is real and only characterized, not forbidden or required.

### 2. Define and enforce a future strict one-request contract

A later change would make one `loadStories` call produce one physical request, including for HTTP 503 with `Retry-After: 0`. Enforcement would need a regression check that records the request count for that status.

Trade-off: the contract becomes testable and RISK-005 can fall. The change needs an OkHttp interceptor or a different client setting. It is not a one-line flag flip, because the 503 path ignores `retryOnConnectionFailure`. It can also reject a response that OkHttp would otherwise recover. That is a behavior change and needs its own review.

### 3. Introduce a separately defined retry policy in a future release

A later requirement would say which statuses are retried, how many times, and what the caller observes.

Trade-off: retry becomes an explicit product rule instead of an OkHttp side effect. It also adds latency, duplicate-request, and test-design cost. REQ-005 currently lists retry as out of scope. This alternative does not implement that policy.

## Decision

None. The three alternatives stay open. The implementation was not changed on 7 December 2026.

## Consequences while the decision stays open

- Tests may still assert one recorded request for a specific HTTP 200 fixture, as TC-023 does. That assertion does not prove the 503 path.
- Documentation must not say that one logical call always equals one physical HTTP request.
- A passing JVM suite does not close RISK-005.
- Choosing alternative 2 or 3 later requires a new accepted amendment. This open record does not authorize that work.
