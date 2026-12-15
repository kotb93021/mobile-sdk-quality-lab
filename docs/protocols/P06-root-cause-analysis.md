# P06: Root cause analysis

This protocol explains one observed failure until the technical cause and the test-escape cause are separate. It does not by itself change the product. P08 checks the fix.

## Purpose

Explain one observed failure until the technical cause (why the product behaved wrongly) and the test-escape cause (why the suite did not catch it) are separate, supported statements. Name a corrective action and a preventive action without inventing an organizational cause.

## Required inputs

- The observed failure: the assertion, the input, the actual value, and the code that ran.
- The investigation record from P05, when one exists.
- The existing suite and the fixtures it uses, to determine what the tests never sent.
- The list of tools that were actually run.

## Preconditions

- The failure is reproduced or its evidence already exists in a report. A log, timestamp, or incident is never invented.
- Hypotheses are labeled as hypotheses until a check has been done.
- It is known whether the work is simulated, controlled, or a real defect found in review.

## Execution steps

The numbered procedure below is the original P06 procedure. Day 026 did not change it.

1. Collect the evidence that already exists: the assertion, the input, the actual value, and the code that ran. Do not invent a log, a timestamp, or an incident.
2. Write the causal chain in the order the value moved. Name the incorrect intermediate value and the line where the contract was missed.
3. State a hypothesis, then a check that could reject it. Keep a hypothesis labeled until that check is done.
4. Use differential debugging when a neighbor input is accepted. Compare the accepted input and the rejected input under the same code.
5. Reduce the case to the smallest input that still shows the wrong result.
6. Separate the test escape. A suite can pass because it never sent the bad input. That is not the same fact as the parser accepting the input.
7. Name the corrective action, which changes the wrong behavior, and the preventive action, which is the regression test. Do not call a swallowed error a correction.
8. Say which tools were not used. Git bisect, an interactive debugger, Android Logcat, and a profiler count only when they were actually run.

A Five Whys list is optional. Write a step only when the evidence answers it. Stop before an invented organizational cause.

## Worked example

INV-003 is the worked example. `+2000` became `Success` with `expiresAtMillis=2000` because the JSON library kept the literal and `toLong()` accepted it. The 38-test suite missed it because those literals were not in a fixture. The correction rejects the literal before `toLong()`. TC-046 and TC-047 are the confirmation tests that were red before the change and green after it. TC-048 is the regression test that the legal `Long` ends still pass.

INV-004 is the contrasting example. The phase of a timeout was characterized. No original HTTP defect was found. A later simulated unwrapped `IOException` is marked as simulated.

## Expected artifacts

- A causal chain written in the order the value moved, with the incorrect intermediate value and the line where the contract was missed.
- A separate test-escape statement.
- A corrective action and a preventive action (the regression test), each tied to a test or code change that exists.
- A list of the tools that were not used.
- Optionally, a Five Whys list that stops where the evidence stops.

## Acceptance criteria

- The technical cause and the test-escape cause are written as two statements, each supported by evidence.
- Hypotheses that were not checked are still labeled hypotheses.
- A differential check (accepted input compared with rejected input) is recorded when a neighbor input was accepted.
- The reduced case is the smallest input that still shows the wrong result.
- A swallowed error is not called a correction.
- Git bisect, a debugger, Logcat, or a profiler are claimed only when they were run.

## Failure conditions

- The test escape is presented as the same fact as the parser or SDK defect.
- A cause is stated that no evidence supports, including an invented organizational cause.
- A log, timestamp, or incident is invented, or a simulated defect is presented as an incident.
- The corrective action only suppresses the symptom.
- A new failing run is implied when the analysis reused historical timestamps.

## Escalation or stop conditions

- Stop a Five Whys chain at the last question that the evidence answers.
- Return to P05 if the failure cannot be reduced or reproduced.
- Pass the corrective action to P08 for verification. Do not accept it inside P06.
- Escalate to the requirement owner when the cause is a contract gap rather than a code defect.

## Human review responsibilities

- Confirm that the technical cause and the test-escape cause are each supported.
- Decide whether the preventive action is sufficient or a further test is needed.
- Decide whether process-level or organizational causes are out of scope when evidence is lacking.
- Review that tools claimed were actually run.

## References to actual examples

- [INV-003 invalid JSON integer literals](../investigations/INV-003-invalid-json-integer-literals.md) (the worked example, including the 9 December causal-chain section)
- [INV-004 HTTP failure phase analysis](../investigations/INV-004-http-failure-phase-analysis.md) (the contrasting example)
- [INV-005 HTTP connection reuse](../investigations/INV-005-http-connection-reuse.md)
- [Day 010 root cause and fix verification](../verification/day-010-root-cause-and-fix-verification.md)
- [Defect register](../quality/defect-register.md) and [change impact analysis](../quality/change-impact-analysis.md)
