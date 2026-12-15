# INV-003: Invalid JSON integer literals

Date of this write-up: 7 December 2026

This is an actual defect found in the training project while reviewing the HTTP parser. It is not a simulated mutation. It is not a production incident. INV-001 and INV-002 remain simulated investigations. The timestamps below are copied from `docs/verification/req-005-http-story-source.md`. No new historical timestamp was created for the 5 December runs.

## Discovery method

A bounded local probe, recorded in the REQ-005 verification note, sent expiration literals to the parser that was then in the worktree. Boolean, decimal, and exponent values were already rejected. `Long.MIN_VALUE` and `Long.MAX_VALUE` were already preserved. Integers outside that range already threw `StorySourceException` caused by `NumberFormatException`. The same probe accepted `+2000` and `02000` as `expiresAtMillis=2000`.

The JSON library in use was kotlinx-serialization-json 1.9.0. It kept the raw literal. `String.toLong()` then accepted a leading `+` and a leading `0`.

## Original passing baseline

Before those two literals were treated as tests, the independent review suite was 38 executed, 38 passed, 0 failed, 0 errors, and 0 skipped.

| Suite | Timestamp | Executed | Failed |
|---|---|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:43:33.977Z` | 7 | 0 |
| `HttpStorySourceTest` | `2026-12-05T10:43:34.016Z` | 16 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:43:39.179Z` | 5 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:43:39.183Z` | 3 | 0 |
| `StoryLoadTest` | `2026-12-05T10:43:39.185Z` | 7 | 0 |

That 16-test HTTP class did not include TC-046 or TC-047. The passing 38-test run therefore did not detect this defect.

## Coverage expansion

TC-039 through TC-050 were added before the parser change. The HTTP class grew from 16 tests to 28. The full suite grew from 38 tests to 50.

## Failing before the correction

`.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks` exited 1. Gradle reported `50 tests completed, 2 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:49:06.827Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-05T10:49:06.867Z` | 28 | 2 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:49:12.031Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:49:12.035Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-05T10:49:12.037Z` | 7 | 0 | 0 | 0 |

Passed count: 48. Both failures were `AssertionError`.

| Test | Line in that run | Expected | Actual |
|---|---:|---|---|
| TC-046 | 452 | `Failure` | `Success(stories=[Story(id=plus, expiresAtMillis=2000)])` |
| TC-047 | 466 | `Failure` | `Success(stories=[Story(id=padded, expiresAtMillis=2000)])` |

The other new tests passed on the old parser. Their passing results did not make TC-046 or TC-047 pass.

## JSON integer contract

RFC 8259's number form, restricted here to an integer, is an optional leading minus, then either `0` or a digit from `1` to `9` followed by digits. `+2000` and `02000` are not that form. `Long.MIN_VALUE` and `Long.MAX_VALUE` are. An integer outside the `Long` range stays invalid, and `NumberFormatException` stays the cause.

The 5 December amendment on REQ-005 records this contract. This investigation does not change it.

## Confirmed defect and root cause

The parser called `toLong()` on the raw literal after rejecting strings, booleans, and decimals, but before rejecting a leading `+` or a leading `0`. The library's acceptance of those two literals plus `toLong()`'s acceptance of them produced a `Story` instead of `StorySourceException`. The SDK then filtered that story and returned `Success`.

Rejected hypothesis: the HTTP status was wrong. The status was 200, which is the accepted status. The defect was in the literal check.

Rejected hypothesis: this was one of the simulated mutations. The literals were accepted by the implementation under review. The failing tests were added to expose that behavior. The defect was not inserted by a P11 edit.

## Correction

`isJsonIntegerLiteral` rejects a literal unless it matches the form above. `toLong()` still runs after that check and still preserves `NumberFormatException` for an out-of-range integer. The dependency version was not changed.

## Passing after the correction

Exit 0. 50 executed, 50 passed, 0 failed, 0 errors, 0 skipped.

| Suite | Timestamp | Executed | Failed |
|---|---|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:49:59.305Z` | 7 | 0 |
| `HttpStorySourceTest` | `2026-12-05T10:49:54.077Z` | 28 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:49:59.309Z` | 5 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:49:59.312Z` | 3 | 0 |
| `StoryLoadTest` | `2026-12-05T10:49:59.315Z` | 7 | 0 |

## Regression tests

TC-046 expects `Failure` for `+2000`. TC-047 expects `Failure` for `02000`. TC-048 expects the source to keep `Long.MIN_VALUE` and then `Long.MAX_VALUE`, so the new check does not reject the legal boundaries.

## Remaining parser limitations

The check is the RFC 8259 integer shape plus the `Long` range. It does not define duplicate keys, blank ids, or a maximum payload size. Those remain out of scope in REQ-005. A later partial-catalog mutation, recorded on 7 December 2026, is a different experiment: it skipped invalid stories on purpose and was restored. It is not this defect.

## Deeper RCA, 9 December 2026

This section uses the evidence already written above and in `docs/verification/req-005-http-story-source.md`. It does not add a timestamp, a log, or a new run of the old parser. It is not a production incident and it does not name a customer impact.

### Technical cause and test-escape cause

The technical cause is the parser behavior: kotlinx-serialization-json 1.9.0 kept the raw text `+2000` and `02000`, and `toLong()` turned both into `2000`. The test-escape cause is different: the original 38-test suite had no fixture with those two literals, so it could pass while the parser was wrong.

### Causal chain

1. The body was HTTP 200, which the source accepts.
2. `Json.parseToJsonElement` accepted `+2000` and `02000` and exposed the raw literal.
3. The parser rejected strings, booleans, and decimals, then called `toLong()` on that raw literal.
4. `toLong()` returned `2000` instead of throwing.
5. The source returned `Story(id=plus, expiresAtMillis=2000)` or `Story(id=padded, expiresAtMillis=2000)`.
6. At time `1000` that story is not expired, so `loadAvailableStories` returned `Success` containing it.
7. TC-046 and TC-047 expected `Failure`.

The incorrect intermediate value is the `Long` `2000` produced from a literal the JSON integer contract does not allow. The failure point is `parseExpiration`, before the SDK filter. The filter did what REQ-002 says with the value it was given.

### Five Whys

Each answer is taken from the recorded evidence.

1. Why did TC-046 and TC-047 fail? The result was `Success` with `expiresAtMillis=2000`, not `Failure`.
2. Why was the stored value `2000`? `toLong()` accepted the raw literals `+2000` and `02000`.
3. Why did `toLong()` see those characters? The JSON library kept the literal text, and the parser did not reject it first.
4. Why did the library accept the text? kotlinx-serialization-json 1.9.0 parsed those forms and preserved them. The dependency was not changed.
5. Why did the original 38 tests stay green? Their HTTP fixtures did not include a leading `+` or a leading `0` on an integer. That is the test escape, not a fifth technical mechanism.

### Contract, correction, and checks

The contract is the 5 December rule: optional minus, then `0` or a non-zero digit and more digits, then a `Long` range. `+2000` and `02000` are outside it. `Long.MIN_VALUE` and `Long.MAX_VALUE` are inside it.

The corrective action rejects the shape in `isJsonIntegerLiteral` before `toLong()`. An out-of-range integer still keeps `NumberFormatException`. The preventive actions are TC-046, TC-047, and TC-048. TC-073, added on 9 December 2026, executes `2000`, `-2000`, `0`, and `-0` on the corrected parser. `-0` is a JSON integer and becomes `0`.

Rejecting every negative integer would not be this correction. It would fail TC-048 and the `-2000` story in TC-073. Stripping the `+` and accepting `2000` would hide the contract violation instead of failing the load.

No Git bisect, interactive debugger, Android Logcat session, or profiler run was used for this analysis.
