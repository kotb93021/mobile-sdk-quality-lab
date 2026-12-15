# P02: Requirements analysis

This protocol turns a test basis into requirements, acceptance criteria, and traceability. It does not by itself execute a test. P04 designs the cases. The verification records hold the results.

## Purpose

Turn the test basis into numbered requirements, Given-When-Then acceptance criteria, and traceability, and make ambiguities, contradictions, assumptions, and open decisions visible before tests are designed.

## Required inputs

- The requirements (`docs/requirements/`), ADRs (`docs/decisions/`), and the code that claims to implement them.
- Earlier dated amendments to those documents.
- The existing risk register and traceability matrix, when they exist.

## Preconditions

- The commit under review is recorded.
- The existing requirement ids are kept. New ids are added; old ids are not renumbered.
- The code has been read (see P01), so a wording difference can be compared with actual behavior.

## Execution steps

The numbered procedure below is the original P02 procedure. Day 026 did not change it.

1. Identify the test basis. Read the requirements, ADRs, and the code that claims to implement them. Do not start from the test names alone.
2. Extract requirements. Keep the existing ids. Split a paragraph into rules only when an observer could pass one rule and fail another.
3. Detect ambiguity and contradictions. Compare the words with the code and with earlier amendments. A difference is a finding, not an automatic defect.
4. Identify assumptions. Write the ones the tests rely on, such as "the caller supplies the clock".
5. Establish acceptance criteria in Given-When-Then for the behaviors that change an outcome.
6. Define the expected outcome independently. Do not compute the expected value by calling the function under test.
7. Maintain traceability from each requirement id to risks, tests, evidence, and the coverage limit.
8. Document unresolved decisions. Use a dated amendment for a clarification that the evidence already supports. Leave a real product choice open.

## Worked example: this repository on 7 December 2026

The test basis was REQ-001 through REQ-005, ADR-001 through ADR-005, and the `:sdk` sources at commit `047cf079f39e7409dbcead305db63a7eba0bd485`.

Two findings changed the documents, not the parser:

- REQ-005.7 said each story must match the schema. It did not say what happens to a valid story that appears before an invalid one. The code already failed the whole catalog. That behavior is now an additive clarification, dated 7 December 2026, and TC-052 expects `Failure` rather than a partial `Success`. It was not recorded as a new product defect, because the old sentence was incomplete rather than opposite to the code.
- Several sentences said the source loads one catalog or sends one request. The 5 December probe had already shown two physical requests for HTTP 503 with `Retry-After: 0` from one `execute`. Those sentences were clarified. ADR-006 lists three alternatives and selects none.

The review, the acceptance criteria, and the matrix are in `docs/quality/`. The matrix status "executed and passed" refers to the suite in the day-008 verification record. It does not mean every assertion in a failed experiment was reached.

## Limits

A clear requirement can still have a weak test. Traceability shows the link that exists. It does not close the coverage limit written on that row. An open ADR is not completed by writing the alternatives down.

## Expected artifacts

- A requirements review that lists findings, ambiguities, and assumptions.
- Acceptance criteria in Given-When-Then form for behaviors that change an outcome.
- A traceability matrix row per requirement: risks, tests, evidence, and the coverage limit.
- Dated amendments for clarifications the evidence already supports.
- Open decisions recorded as open (for example an ADR that lists alternatives and selects none).

## Acceptance criteria

- Every requirement id has a traceability row, or the missing row is stated as a limit.
- Expected outcomes are defined independently of the function under test.
- A difference between wording and code is recorded as a finding with its classification (incomplete sentence, contradiction, or open decision), not silently resolved.
- A matrix status such as "executed and passed" names the suite and verification record it refers to.
- No clarification is written as an amendment unless the evidence supports it.

## Failure conditions

- Requirements are derived from test names alone.
- An expected value is computed by calling the function under test.
- A product choice is closed by an amendment without evidence or a decision.
- A matrix status is claimed without a verification record.
- An ambiguity is recorded as a defect without comparing it with the code and earlier amendments.

## Escalation or stop conditions

- Stop and record an open decision when the evidence does not settle a product choice. Do not pick one.
- Escalate a contradiction between a requirement and an ADR to whoever owns that decision, and leave both texts in place until it is resolved.
- Stop designing tests (P04) for a rule that is still ambiguous, or label those tests as depending on the open decision.

## Human review responsibilities

- Decide whether a wording difference is a defect, an incomplete sentence, or a real product choice.
- Approve each dated amendment and each acceptance criterion.
- Accept or reject open decisions such as ADR-006.
- Confirm that matrix limits are stated honestly.

## References to actual examples

- [Requirements review](../quality/requirements-review.md), [acceptance criteria](../quality/acceptance-criteria.md), and [requirements traceability matrix](../quality/requirements-traceability-matrix.md)
- [REQ-005 verification](../verification/req-005-http-story-source.md) and [Day 008 quality governance](../verification/day-008-quality-governance.md)
- [REQ-005 requirement](../requirements/REQ-005-http-story-source.md) and [ADR-006 HTTP request cardinality](../decisions/ADR-006-http-request-cardinality.md)