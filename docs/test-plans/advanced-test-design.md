# Advanced test design plan

Date: 8 December 2026

Baseline commit: `0ea486ea92bd6f9d8908ba9980764cbbe76ca8c3`. That commit's suite executed 54 tests. This plan adds cases after TC-054. It does not rewrite TC-001 through TC-054.

No coverage tool is added. No statement, branch, condition, or path percentage is claimed.

## Three kinds of words

| Kind | What it means here | What it is not |
|---|---|---|
| Test design technique | A way to choose inputs and expected results from a requirement or a risk | A library, and not a percentage |
| Automation approach | JUnit 4, a parameterized runner, or MockWebServer | Proof that every line ran |
| Coverage metric | A count of statements, branches, conditions, paths, or value pairs | A design technique by itself |

Black-box testing uses the requirement and hides the implementation. REQ-001's three rows are black-box: before, equal, and after.

White-box testing uses the implementation. The subtraction mutation is white-box: the chosen defect is an alternate expression for the same comparison, and the new rows exist because that expression can overflow.

Grey-box testing uses the contract and one internal fact. The HTTP tests know the JSON schema and also record the request. They do not replace `HttpStorySource` with a stub.

## Techniques and where this day uses them

| Technique | Use it when | This day's use | Requirement and risk |
|---|---|---|---|
| Equivalence partitioning | Many inputs should behave the same | Expired, active, and explicit null are three partitions. ASCII and Unicode are two id partitions | REQ-002, REQ-005.7, RISK-001, RISK-002 |
| Boundary value analysis | The rule changes at an edge | TC-001 through TC-003 stay at `1000`. TC-055 through TC-062 add the signed `Long` ends and the adjacent representable values | REQ-001, RISK-001 |
| Decision table testing | Several conditions combine into a few outcomes | The existing `sdk-outcome-decision-table.md` already does this. This day does not add a new outcome | REQ-004, REQ-005 |
| State transition testing | The next result depends on a stored mode | Not used for the SDK. The loader does not store a mode. A planned player model is separate | Future player only |
| Pairwise testing | Several independent fields make a large product | PW-01 through PW-06 | REQ-005 and REQ-002, RISK-001, RISK-002 |
| Parameterized testing | The same assertion repeats with named rows | The `Long` rows and the pairwise rows | Same as the rows |
| Property-based testing | A generator draws many inputs and checks a property | Not used. No generator library is added | None |
| Metamorphic testing | The right answer is hard to list, but two related answers must agree | TC-063 and TC-064, with a handwritten expected list so the relation is not vacuous | REQ-002, RISK-001 |
| Error guessing | Experience names a likely mistake | Leading `+` and leading `0` were that guess on Day 006. Subtraction overflow is the guess today | REQ-001, RISK-001 |
| Exploratory testing | A charter guides investigation without a full script | Not executed as a session today. The charter is in the technique guide | None until a session is recorded |

Statement coverage would ask whether each line ran. Branch coverage would ask whether each side of `>=` ran. Condition coverage would ask whether each part of a compound condition ran. `isExpired` has one comparison and no compound condition. Path coverage would ask whether each route through a method ran. Those numbers are not measured here.

## Numeric domain

REQ-001 says a smaller current time is not expired, an equal time is expired, and a larger current time is expired. The parameters are `Long`. Kotlin `>=` on `Long` uses signed order. Every `Long` value, including `Long.MIN_VALUE` and `Long.MAX_VALUE`, is in that signed order. There is no second business rule for the extremes. The tests therefore expect signed comparison. They do not invent a new rule such as "subtraction is the definition."

There is no `Long` below the minimum or above the maximum. The adjacent rows use `MIN + 1` and `MAX - 1`, which are representable.

## Rows

| Case | Technique | Expected result, written without calling `isExpired` |
|---|---|---|
| TC-055 | Equal minimum | `true` |
| TC-056 | Equal maximum | `true` |
| TC-057 | Maximum current, minimum expiry | `true` |
| TC-058 | Minimum current, maximum expiry | `false` |
| TC-059 | One above the minimum, against the minimum | `true` |
| TC-060 | Minimum, against one above the minimum | `false` |
| TC-061 | Maximum, against one below the maximum | `true` |
| TC-062 | One below the maximum, against the maximum | `false` |
| TC-063 | Monotonic membership | Handwritten lists at 500, 1000, and 5000, then a membership check |
| TC-064 | Idempotence | First list is the later story and the null-expiry story. The second filter matches that list |
| TC-065 through TC-070 | Pairwise HTTP rows PW-01 through PW-06 | SDK `Success` written per row. Expired rows also read the raw source |
| TC-071 | Pairwise matrix check | 16 value pairs, and 6 rows rather than 12 |
| TC-072 | Sequence | Success A, `Failure`, Success B, three GET requests |

TC-009 already expects `zebra`, `apple`, `mango`. That is the order evidence. A new order fixture would repeat it.

## What an empty filter can still satisfy

If `availableStories` always returned an empty list, filtering it again would still be empty. A later time would also be empty, so no previously missing story would reappear. Those two relations would pass. The lists would still be wrong. TC-063 and TC-064 therefore assert the stories that must be present before they check the relation.

Amendment, 9 December 2026: the extra membership check in TC-063 compares story ids. REQ-002 does not forbid duplicate ids. If two stories share an id, a later id can match a different earlier story, and one of two copies can disappear while the id is still present. The handwritten list assertions in TC-063 and TC-064 use fixtures whose ids are unique, so those assertions still name the stories. The id check is not a duplicate-id oracle.
