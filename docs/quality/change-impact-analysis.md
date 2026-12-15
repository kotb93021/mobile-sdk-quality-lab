# Change impact analysis

Date: 9 December 2026

Two changes are in scope. The first is the historical parser correction from 5 December 2026. The second is the 9 December investigation, which did not leave a production edit in the tree.

## Historical parser correction

| Item | Impact |
|---|---|
| Directly affected code | `parseExpiration` and `isJsonIntegerLiteral` in `StoryCatalogJson.kt` |
| Dependent components | `HttpStorySource.loadStories`, then both `StoriesSDK` methods. The filter sees only values the parser accepted |
| Requirements | REQ-005.7 for the integer shape. REQ-005.13 for `NumberFormatException` on an out-of-range integer |
| Confirmation tests | TC-046 and TC-047. They failed before the check and passed after it. The actual wrong values were `Success` with `expiresAtMillis=2000` |
| Regression tests | TC-048 for `Long.MIN_VALUE` and `Long.MAX_VALUE`. TC-045 for an integer outside that range. TC-073, added later, for `2000`, `-2000`, `0`, and `-0` |
| New risk from the correction | A shape check that is stricter than RFC 8259 can reject a legal integer. The accepted check still allows a leading minus, a lone `0`, and `-0` |
| Evidence used before this note treats the fix as accepted | The 5 December failing XML, the source of the check, and the passing 50-test XML. Those records were not rewritten |

Correcting the defect means the load fails when the literal is not a JSON integer. Suppressing the symptom would mean producing `2000` anyway, for example by deleting a leading `+`. The caller would then see a story the contract forbids, and TC-046 would stay red only if it still expected `Failure`.

An inadequate fix that rejected every negative integer was not applied. It would break TC-048 and the `-2000` story in TC-073. Those inputs are valid JSON integers inside `Long`.

## 9 December investigation

No parser line and no HTTP branch was left changed. The simulated `IOException` rethrow was restored. SHA-256 `84c3e41352647ca45c3e9a2cad6ba083188d3153f78985913f29300b38a648fb` matched, 4558 bytes.

The new tests observe behavior the previous suite did not split: body delay after headers, header delay before headers, HTTP 504, and recovery after a body timeout. They do not add a retry policy, a diagnostic field, or a new dependency.

ADR-006 stays open. The public publishing gate and the Android device gate stay unpassed.
