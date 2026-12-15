# Test design technique guide

Date: 8 December 2026

This guide records how to choose a technique. The worked cases are the Day 009 tests. It does not replace P04's earlier examples.

## Start from the requirement and the risk

Write the observable result first. Then choose the smallest technique that can miss a likely defect.

- A comparison rule needs values on each side of the comparison and on the equal point. RISK-001 is that rule.
- A JSON catalog with independent fields needs a combination strategy. RISK-002 is invalid data. Pairwise is enough to cover every pair of field values. It is not every full combination.
- A filter needs at least one expected list written by hand. A relation alone can be true of a useless function.
- A loader that must forget the previous body needs three calls on one instance. That is a sequence. It becomes a state machine only if the product stores a mode.
- A screen that does not exist yet gets a labeled model, not production code.

## Numeric representation

`Long` is a signed 64-bit integer. `>=` compares that signed order. Subtraction wraps. `Long.MAX_VALUE - Long.MIN_VALUE` does not fit in a `Long`. The wrapped result is `-1`, and `-1 >= 0` is false, while the maximum is still greater than the minimum. The opposite pair wraps to `1`, and `1 >= 0` is true, while the minimum is not greater than the maximum.

Ordinary values such as `999`, `1000`, and `1001` do not wrap. A suite that only uses them can stay green while the subtraction form is wrong. That is why the extreme rows exist. The adjacent rows `MIN + 1` and `MAX - 1` do not wrap either. They stay in the suite because the contract includes those neighbors, not because they detect overflow.

## Pairwise coverage

Count pairs of parameters, not only rows.

| Parameter pair | Pairs that exist | Where they appear |
|---|---|---|
| Expiration × id | 6 | PW-01 through PW-06, one each |
| Expiration × unknown field | 6 | PW-01 through PW-06, one each |
| Id × unknown field | 4 | ASCII/Absent in PW-01 and PW-05, ASCII/Present in PW-03, Unicode/Absent in PW-04, Unicode/Present in PW-02 and PW-06 |

That is 16 pairs. The full product is 3 × 2 × 2 = 12 rows. Six rows do not claim those 12.

Unicode ids in the rows are JSON strings. REQ-005 requires a JSON string and does not forbid letters outside ASCII. The source file stores them as `\u` escapes. The parser receives the characters.

## Parameterized tests

One `@Test` method can run once per row. JUnit's XML `tests` count is the row count. Say both numbers. Name each row with a case id. Do not compute the expected Boolean by calling the function under test.

## Metamorphic relations

A metamorphic relation connects two results. It does not, by itself, name the result. Add an independent expected value when a wrong implementation could satisfy the relation. The empty-list filter is the example in the Day 009 plan. An id-membership check has a further limit: duplicate ids are allowed, so the same id can hide a different story. The Day 009 lists use unique ids and also assert the whole list.

## Sequences and states

A sequence test lists call 1, call 2, and call 3, each with its own fixture. A state-transition model lists modes and the events that move between them. Use the model only when the product stores the mode. The current SDK does not. The player model is planned and is not a test of current code.

## Structural coverage

Statement, branch, condition, and path coverage need a tool and a run. This phase has neither. Do not write a percentage. A mutation that survives is a better signal that a behavior is unseen than an unmeasured percentage.

## Exploratory charter

Charter, not executed on 8 December 2026: spend 30 minutes on one `HttpStorySource` built with the public constructor, against MockWebServer only. Try one status the suite does not name, and one JSON shape the suite does not name. Record the request count and the SDK result. Do not turn the notes into a requirement during the session. Do not call a production host.

## Effectiveness

After the tests exist, change one behavior, run the suite, and see which assertion fails. Restore the source even when the run fails. The subtraction experiment is recorded in the Day 009 verification note and in P11.
