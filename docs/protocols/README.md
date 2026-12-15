# Engineering protocols

A protocol is a repeatable quality procedure. It says what to do, what evidence to keep, and what a result does not prove.

| Protocol | Purpose | Practice in this repository |
|---|---|---|
| [P01](P01-codebase-exploration.md) | Read the project, trace the data, and verify the baseline before changing it | Practiced here from baseline `255db7c`. Not practiced on a large external codebase. |
| [P02](P02-requirements-analysis.md) | Turn the test basis into requirements, acceptance criteria, and traceability | Practiced for REQ-001 through REQ-005 and the training API contract. |
| [P03](P03-risk-analysis.md) | Score product and project risks and allocate the next checks | Practiced in the risk register. Adding tests did not lower the scores. |
| [P04](P04-test-design.md) | Turn a requirement into traceable tests and record what those tests do not cover | Practiced for the JVM cases, pairwise rows, and database checks. |
| [P05](P05-bug-investigation.md) | Investigate one reported failure to a confirmed cause and a regression check | Practiced for INV-003, INV-005, and the body-read deadline. The P05 file also uses INV-001 and INV-002 (simulated) as worked examples. |
| [P06](P06-root-cause-analysis.md) | Separate the technical cause from the test escape and record only supported causes | Practiced for the unread body and the incomplete deadline corrections. |
| [P07](P07-ai-code-review.md) | Review an assisted change against the diff, the requirements, and a command that was actually run | Practiced in the Day 013 review. |
| [P08](P08-fix-verification.md) | Require failing-before evidence, a real correction, and regression tests before accepting a fix | Practiced when the body-read limit became one monotonic deadline. |
| [P09](P09-regression-testing.md) | Select and rerun checks for a change, and keep the evidence fresh | Practiced on 12 December 2026 for the expiry filter and the full local suites. |
| [P10](P10-integration-testing.md) | Test one external boundary with a controlled local dependency | Practiced with MockWebServer and with the loopback API plus SQLite. |
| [P11](P11-test-effectiveness-verification.md) | Show that a test can fail when the implementation is wrong, then restore the correct behavior | Practiced for the partial catalog, the Kotlin `Long` subtraction, the missed update, and the reporter gate. |
| [P12](P12-release-readiness.md) | Make a scoped GO or NO-GO recommendation without treating the tool as the approver | The lab evaluator implements the rules. No scope was recommended GO. |

A protocol record is not a test result. The result belongs in `docs/verification/` and must come from a command that was actually run.

## Day 026 structured fields

On 15 December 2026 (Day 026), each of P01 through P12 was reviewed and given the same set of structured fields: Purpose, Required inputs, Preconditions, Execution steps, Expected artifacts, Acceptance criteria, Failure conditions, Escalation or stop conditions, Human review responsibilities, and References to actual examples. The existing procedures, worked examples, dated evidence, and limits were kept. The original "Procedure" and "Steps" headings became "Execution steps", and the P09 and P12 titles now use the same `P0n: Name` form as the others. The reference lists link only to records already in this repository.

These protocols remain training procedures. They are not production release authorizations. The structured fields do not add test runs, and a protocol record is not evidence that a release is approved. P12 in particular produces a recommendation about evidence for one scope, and a person decides separately.

## History

P09 and P12 were added on 12 December 2026. The earlier files were already in the tree. None of these protocols has been used for a production release. This index does not claim that every step in every file was repeated on every later day.
