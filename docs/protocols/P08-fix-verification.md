# P08: Fix verification

This protocol accepts a correction only after the old failure has been seen, the change has been read, and the suite has been run again. A green run that never saw the defect is not confirmation.

## Purpose

Accept a correction only for the scope of its evidence: the old failure was seen, the change addresses the fault and not only the symptom, the confirmation tests flipped from red to green, and neighbor behavior is protected by regression tests.

## Required inputs

- The failing-before evidence: the test, the input, the expected value, and the actual value.
- The fix as a diff that can be read in full.
- The confirmation tests (red before, green after) and the neighbor regression tests.
- The change impact: the method changed, the callers, the requirements, and any new risk.

## Preconditions

- The defect was reproduced on the old code, or its failing-before report exists with a timestamp.
- The fix is committed or otherwise identifiable, and the commit and worktree state are recorded.
- It is known whether the original defect was real, simulated, or found in review.

## Execution steps

The numbered procedure below is the original P08 procedure. Day 026 did not change it.

1. Keep the failing-before evidence: the test, the input, the expected value, and the actual value.
2. Read the fix. Check that it changes the fault, not only the symptom. Rejecting `+2000` is a correction. Deleting the `+` and returning `2000` would suppress the symptom.
3. Run the confirmation tests. They are the tests that failed on the old code and pass on the new code.
4. Write the change impact: the method that changed, the callers, the requirements, and any new risk the fix adds.
5. Run the regression tests that protect a neighbor behavior. For the integer fix, that neighbor is `Long.MIN_VALUE`, `Long.MAX_VALUE`, `0`, and `-0`.
6. State the residual risk. A fix for two literals does not cover duplicate keys or a device network.
7. Accept the fix only for the scope of that evidence. Do not treat it as a passed device gate or a closed open ADR.

## Worked example

The 5 December parser change is the worked example. TC-046 and TC-047 were red, then the shape check landed, then those two tests and the rest of the 50-test suite were green. The impact note is `docs/quality/change-impact-analysis.md`.

The 9 December unwrapped-`IOException` edit was not a fix. It was restored. Its failing run is evidence that the tests can see a missing wrap. It is not evidence of a defect that shipped in the sources.

The training API's body-read limit is a second corrected example, listed in the protocol index. DEF-003 records that the first correction was a socket inactivity timeout, which a slow drip defeated (HTTP 400 at about 5.08 seconds against a 2 second contract). A second attempt used a monotonic deadline but still called a read that waits for the full count, and the drip check produced no response after about 3.67 seconds. Those were incomplete corrections. They are not counted as separate defects. The final correction uses one monotonic deadline with `read1`. The Day 013 acceptance check recorded HTTP 400 at about 2.02 seconds after 5 of 80 declared bytes. That correction does not cover chunked bodies, extra bytes after `Content-Length`, or an Android client timeout.

## Expected artifacts

- The failing-before report and the passing-after report, each with counts and timestamps.
- A change-impact note naming the method, callers, requirements, and any new risk.
- The list of confirmation tests and regression tests, and their results.
- A stated residual risk and the scope the fix is accepted for.

## Acceptance criteria

- The old failure was observed, not assumed.
- The fix changes the fault, not only the symptom.
- The confirmation tests were red on the old code and are green on the new code.
- Regression tests for neighbor behavior are green.
- The residual risk is written down, and the acceptance is limited to the evidence cited.

## Failure conditions

- A green run is cited that never saw the defect.
- The symptom was suppressed, for example by deleting the offending character and returning a value.
- The regression tests that protect neighbor behavior were not run or were edited to pass.
- A fix is presented as closing a device gate, an open ADR, or a wider class of defects than its evidence covers.
- A restored mutation is described as a fix.

## Escalation or stop conditions

- Stop acceptance if a confirmation test is still red or a regression test newly fails.
- Return to P05 and P06 if the fix does not remove the cause.
- Escalate a new risk introduced by the fix (see P03).
- Do not mark a gate passed from a JVM-only fix. Use P12 for the scope decision.

## Human review responsibilities

- Read the fix and decide whether it addresses the cause.
- Decide whether the residual risk is acceptable.
- Decide which neighbor behaviors need regression tests.
- Own the acceptance statement and its scope.

## References to actual examples

- [INV-003 invalid JSON integer literals](../investigations/INV-003-invalid-json-integer-literals.md) and [REQ-005 HTTP story source verification](../verification/req-005-http-story-source.md) (TC-046, TC-047, and TC-048)
- [Change impact analysis](../quality/change-impact-analysis.md)
- [Day 010 root cause and fix verification](../verification/day-010-root-cause-and-fix-verification.md) (unwrapped `IOException`, restored)
- [INV-005 HTTP connection reuse](../investigations/INV-005-http-connection-reuse.md), [defect register DEF-003](../quality/defect-register.md), and [pull request example, Day 012](../quality/pull-request-example-day-012.md) (body-read deadline)
