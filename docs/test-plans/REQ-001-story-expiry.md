# Test plan: REQ-001 story expiry

## Risk

An off-by-one comparison at the expiration instant would keep a story visible after it should disappear, or hide it one unit too early. The equal instant is the point most likely to be implemented with the wrong operator.

## Technique

Boundary value analysis uses the boundary and the nearest values on each side. For an expiry time of `1000`, the three independent cases are `999`, `1000`, and `1001`.

These are local JVM tests. They call `isExpired` directly and do not start Android.

| ID | Current time | Expiry time | Expected | Requirement clause |
|---|---:|---:|---|---|
| TC-001 | 999 | 1000 | `false` | Before expiry is not expired |
| TC-002 | 1000 | 1000 | `true` | Equal to expiry is expired |
| TC-003 | 1001 | 1000 | `true` | After expiry is expired |

## Out of scope for this plan

- Negative times, zero, and `Long.MAX_VALUE`
- Different time units mixed in one call
- A device clock or a time zone
- Android instrumentation
- A sample application

## Execution record

The first execution and the intentional-defect experiment are recorded in `docs/verification/req-001-unit-tests.md`.
