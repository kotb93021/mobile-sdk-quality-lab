# P05: Bug investigation

This protocol turns a reported failure into a confirmed cause and a regression check. INV-001 is the worked example. That example is a simulated local defect, not a production incident.

A hypothesis is a candidate explanation. It becomes the confirmed cause only after evidence rejects the alternatives that the same symptom could also support.

## Purpose

Take one reported failure to a confirmed cause and a regression check, while rejecting the alternative explanations the same symptom could support. The investigation records what is known, what was rejected, and what it does not prove.

## Required inputs

- The report, in the reporter's words, and the action and visible outcome it names.
- The requirement id that defines the expected behavior.
- The implementation and the command that reproduces the failure.
- The test report that the command writes (counts, timestamps, assertion messages, stack frames).

## Preconditions

- The starting commit and worktree state are recorded.
- A reproduction is possible: a single change, a single fixture, or a probe that can be repeated.
- Work labeled as simulated or controlled (for example a deliberate mutation) is identified as such before it starts. It must not be described as a production incident.

## Execution steps

The sub-steps below are the original P05 procedure. Day 026 did not change them.

### Understanding the reported issue

Write the report in the reporter's words. Name the action and the visible outcome. Do not add a customer, an environment, or an impact that the report did not establish.

### Expected behavior

Tie the outcome to a requirement id. If two rules can produce similar output, write both. For this SDK, empty `Success` and `Failure` are the pair that must not be collapsed.

### Reproduction

State the starting implementation, the single change or the single fixture, and the command. Run it. Keep the exit code and the report counts. If the project does not compile, say so. A compilation error is not evidence that a behavioral test detected the defect.

### Evidence collection

Read the test report, not only the build summary. Record the suite timestamp, executed, failed, errored, and skipped counts. Copy the assertion message and the first relevant stack frame. Note assertions that did not run because an earlier assertion failed.

### Stack trace analysis

Follow the frames from the failure to the method under test. Distinguish three shapes:

- The source exception propagated. Its type and identity are the evidence.
- The test expected an exception and nothing was thrown. The SDK swallowed it or never reached the throw.
- The test expected a result and got a different result. The stack is an assertion failure. The original source exception may be absent because it was caught.

### Code tracing

Read the method from the public call to the return or the throw. Mark which calls sit inside `try` and which exception types the `catch` names. Check whether a later step, such as filtering, is inside that `try`.

### Hypothesis formation

List more than one explanation that fits the symptom. Include the benign explanation. For an empty result, the benign explanation is that the source returned no stories.

### Failure isolation

Change or observe one thing at a time. A fixture that throws separates a source failure from a filter that removes every story. A fixture that returns an empty list separates genuine empty content from a mapped failure. Do not edit the tests to make the run pass.

### Root cause identification

Reject each hypothesis that contradicts the fixture or the assertion message. The confirmed cause is the remaining explanation, named at a specific line or branch. Do not stop at the component name.

### Regression tests

Name the test that fails when the cause is present and passes when it is removed. Also name a nearby test that must stay green so the fix does not swap one wrong outcome for another.

### Fix verification

Restore or correct the code. Rerun the full suite. Confirm the report counts and, when the defect was in compiled behavior, inspect the rebuilt artifact. The test edit is not the fix.

### Documentation and limitations

Record the symptom, the expected and actual behavior, the reproduction, the evidence, the rejected hypotheses, the confirmed cause, the regression test, and the restoration. State what the investigation does not prove. Label simulated work as simulated.

## Limits

This protocol does not by itself find defects. It investigates a defect that was already reported or deliberately introduced. One confirmed cause does not show that every similar report has the same cause. JUnit stops a test at the first failed assertion, so an unreached assertion is not extra evidence.

An unexpected exception is not, by itself, proof of a defect in the SDK. It may be a defect in the caller or the source. INV-001 is a controlled simulation: the only edit was the catch return. The JUnit stack for that run is an `AssertionError`. It is not the `StorySourceException` stack, because the SDK returned a value and the source exception did not escape. The independent review reproduced that shape at `2026-12-04T15:22:59.093Z`: TC-018, TC-020, and TC-021 failed with `AssertionError` and actual `Success(stories=[])`. No `StorySourceException` frame was in those assertion messages.

INV-002 is a second controlled simulation. The HTTP status was 200 and the body omitted `expiresAtMillis`. The defective parser treated that omission as null. TC-032 expected `Failure` and got `Success(stories=[Story(id=missing-expiry, expiresAtMillis=null)])` at `2026-12-05T10:11:34.203Z`. Explicit null in the mixed catalog stayed valid, which is what separates H1 from the confirmed cause. An independent repeat at `2026-12-05T10:51:08.861Z` failed at the same line 184 with the same actual value. That repeat is also a simulation.

A separate parser defect was not introduced on purpose. A local probe showed that `+2000` and `02000` became `expiresAtMillis=2000`. TC-046 and TC-047 were added and failed before the parser changed: 50 executed, 2 failed, 0 errors, at `2026-12-05T10:49:06.867Z`. The cause is that kotlinx.serialization 1.9.0 accepts those literals and `toLong()` accepts them. The correction rejects a literal that is not an RFC 8259 integer before calling `toLong()`. TC-048 stayed green, so the Long boundaries were not rejected with the bad literals. This is a code defect found in review, not a production incident. The full write-up is INV-003. It is not a third simulation, and it is not a production incident.

The 9 December 2026 addition to INV-003 separates the technical cause from the test-escape cause. It uses the same historical timestamps. It does not add a new failing run of the old parser. Git bisect, an interactive debugger, Android Logcat, and a profiler were not used.

## Expected artifacts

- An investigation note (`docs/investigations/INV-nnn-*.md`) with the symptom, expected and actual behavior, reproduction, evidence, rejected hypotheses, confirmed cause, regression test, restoration, and limits.
- The report counts and timestamps for the failing and restored runs.
- A named regression test that fails with the cause present and passes without it, plus a named neighbor test that stays green.
- An entry in the defect register when the defect is real. Simulated work is labeled as simulated.

## Acceptance criteria

- Each rejected hypothesis is contradicted by a named fixture or assertion message.
- The confirmed cause is named at a specific line or branch, not only a component.
- The fix is verified by rerunning the full suite and reading the report counts. The test edit is not the fix.
- Unreached assertions are not counted as evidence.
- The note says what it does not prove, including that one confirmed cause does not cover every similar report.

## Failure conditions

- A compilation error is presented as evidence that a behavioral test detected the defect.
- Tests are edited to make the run pass.
- Only one hypothesis is considered, or the benign explanation is skipped.
- A simulated defect is described as a production incident, or an unexpected exception is assumed to be an SDK defect without checking the source.
- The investigation uses a tool (debugger, Logcat, profiler, git bisect) and claims results from it without having run it.

## Escalation or stop conditions

- Stop when the failure cannot be reproduced with available fixtures and commands, or when progress stalls without new evidence. Report what was observed; do not invent a cause.
- Stop if the project does not compile for reasons unrelated to the defect, and record that state.
- Escalate to P06 once the symptom is reproduced and the technical cause and test-escape cause need to be separated.
- Escalate to P08 when a correction exists and needs verification.
- Escalate to the requirement owner when the report exposes a contract choice the requirements do not settle (for example ADR-006).

## Human review responsibilities

- Judge whether the evidence really rejects each alternative hypothesis.
- Decide whether a finding is a defect, a limit, or an accepted contract behavior.
- Approve the classification of the work as simulated, controlled, or a real defect.
- Decide whether to leave a related residual risk open.

## References to actual examples

- [INV-001 silent source failure](../investigations/INV-001-silent-source-failure.md) and [INV-002 invalid API data](../investigations/INV-002-invalid-api-data.md) (simulated)
- [INV-003 invalid JSON integer literals](../investigations/INV-003-invalid-json-integer-literals.md) (a real defect in this training project)
- [INV-004 HTTP failure phase analysis](../investigations/INV-004-http-failure-phase-analysis.md) and [INV-005 HTTP connection reuse](../investigations/INV-005-http-connection-reuse.md)
- [Investigations index](../investigations/README.md) and [defect register](../quality/defect-register.md)
- [REQ-004 error handling](../verification/req-004-error-handling.md), [REQ-005 HTTP story source](../verification/req-005-http-story-source.md), and [Day 010 root cause and fix verification](../verification/day-010-root-cause-and-fix-verification.md)
- [Case study: empty instead of error UI](../case-studies/empty-instead-of-error-ui.md)
