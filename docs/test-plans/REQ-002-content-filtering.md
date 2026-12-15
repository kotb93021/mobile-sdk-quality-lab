# Test plan: REQ-002 content filtering

## Partitions

Equivalence partitioning groups inputs that should take the same path.

| Partition | Expected treatment | Test |
|---|---|---|
| Empty list | Return an empty list | TC-004 |
| Expiration time after the current time | Include | TC-005 |
| Expiration time before the current time | Exclude | TC-006 |
| Expiration time equal to the current time | Exclude | TC-006 |
| Null expiration time | Include | TC-008 |
| Mixture of included and excluded stories | Include only the available stories | TC-007 |
| Several included stories in a non-sorted id order | Preserve encounter order | TC-009 |
| Mutable caller list | Leave that list unchanged | TC-010 |

## Boundary

The decision boundary is the expiration instant. TC-006 includes a story at exactly `expiresAtMillis == currentTimeMillis`. REQ-001 defines that instant as expired, so the filter must exclude it. The neighbor before that instant is also present in TC-006, and the neighbor after it is present in TC-005 and TC-007.

## Assertion rule

Each test builds the expected `Story` objects or the expected list before comparing. The expected list is not produced by calling `availableStories` or by copying its `filter` condition. A count alone is not the assertion.

## Out of scope

Duplicates, sorting as a product rule, invalid ids, network failures, authentication, and execution on a device.
