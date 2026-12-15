# Test plan: REQ-003 SDK public API

## Partitions

| Partition | Expected observation | Test |
|---|---|---|
| Source contains expired, boundary, active, and null-expiry stories | Return only the active and null-expiry stories, in source order | TC-011 |
| Source returns an empty list | Return an empty list | TC-012 |
| Same source, different caller timestamps, including an expiry instant | The result changes with the timestamp | TC-013 |
| Source returns a different list on each call | One call per request, and the result matches that call's list after filtering | TC-014 |
| Two SDK instances, two sources | Each result matches its own source | TC-015 |

## Verification styles

State verification compares the returned stories with a list written in the test. TC-011, TC-012, TC-013, and TC-015 do this.

Interaction verification checks how the SDK talked to its dependency. TC-014 records `loadStories` calls and expects one new call for each request, plus the exact stories from that call.

The expected lists are not produced by calling `availableStories` inside the assertion.

## Out of scope

Network failures, retries, cached second reads, threads, and device execution.
