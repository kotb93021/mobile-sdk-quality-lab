# P07: AI code review

Use this protocol when a person or an assistant proposes a change. The assistant's explanation is not evidence. The diff, the requirements, and a run are evidence.

## Purpose

Decide whether to accept a proposed change by checking the diff, the requirement it claims to meet, the independence of its tests, and a command that was actually run. The output is a scoped acceptance decision with evidence-based findings, not a statement that the change is safe in general.

## Required inputs

- The proposed change as files that can be read in full, with the commit it starts from.
- The requirement or scope statement the change claims to meet.
- The tests added or changed, and the commands that run them.
- The assistant's summary, if any, treated as a claim to check.

## Preconditions

- The baseline commit and the working-tree state are recorded.
- The scope of what the change is allowed to do is stated before review (for example, Day 012 could add SQLite behind the training API but not a retry policy, a device build, or an Android SDK change).
- The suites named by the change can be run locally.

## Execution steps

The review sections below are the original P07 procedure, in their original order: establishing the baseline, reviewing actual changes, requirements and scope verification, code tracing, test oracle independence, reviewing AI-generated tests, security and privacy review, independent execution, evidence-based findings, and scoped acceptance decisions. Day 026 did not change them.

## Establishing the baseline

Record the commit the change starts from and whether the working tree was clean. Day 012 started from `af4477d581454a817449cc0c734922ed3abe97ed` with uncommitted files. Acceptance was committed only after the review below. The hash is in `docs/verification/day-013-git-workflow.md`.

## Reviewing actual changes

Read the files that changed. Do not review a shortened copy in place of the file. The Day 012 review read `repository.py`, `server.py`, `test_database.py`, `connection_checks.py`, and `run-collection.ps1` in full.

## Requirements and scope verification

Compare the diff with the requirement it claims to meet. A sentence in a summary does not widen the requirement. Day 012 was allowed to add SQLite behind the training API. It was not allowed to add a retry policy, a device build, or a change to the Android SDK.

## Code tracing

Follow one operation from the caller to the stored result. For a PATCH, the handler validates the JSON, `update_expiration` commits, and only then does the handler send HTTP 200. A success status that is built from the request body has not, by itself, been traced to the file.

## Test oracle independence

The expected value in a test must be written from the requirement, not copied back out of the result under test. TC-055 through TC-062 name the Boolean for each `Long` pair. DB-003 expects `12000` because the request sent `12000`. API-008 can still pass when the file is unchanged, which is why API-009 and DB-003 exist.

## Reviewing AI-generated tests

Check that a generated test can fail. An assertion that only compares a list with itself, or a relation that an empty implementation also satisfies, is not enough. TC-063 names the stories that must remain so an always-empty filter cannot pass. DB-013, before the acceptance correction, raised `NotACatalogDatabase` and did not compare the file bytes. The review added that comparison.

## Security and privacy review

Look for secrets, personal addresses, machine paths, and tokens. The training API tokens are fictional fixtures and are labeled as fixtures. A scan that finds them is not a finding of a leaked password. A scan that finds nothing is not proof that no secret exists.

## Independent execution

Run the suites named by the change. Keep a simulated defect separate from a real defect. The missed-update change in Day 012 was inserted for one run and restored. The body-read probe was a real mismatch: the contract said one 2 second limit, and a slow drip was answered at 5.08 seconds.

## Evidence-based findings

A finding names the file, what was observed, who is affected, and what should change. Do not add a finding to fill a category. Categories that had no observation are omitted.

## Scoped acceptance decisions

Accept the change when the mandatory checks pass and no blocking defect remains. Leave unrelated work uncommitted. Day 012 was committed. Day 013's Git exercise stays uncommitted until a later review. Publishing stays unpassed.

## Worked examples

- INV-003: `+2000` and `02000` were accepted by the training parser. That was a real defect in this project, then a correction. It was not a planted mutation.
- The partial-catalog mutation returned the valid story and skipped the invalid one. TC-052 expected `Failure` and observed `Success` containing `kept`. Other tests observed an empty `Success` because those catalogs had no valid story left. Those are different observations.
- The Day 012 missed update kept HTTP 200 and left the old expiration. API-008 stayed green. API-009, DB-003, and DB-009 failed.
- The stalled-body check returns in about 2 seconds when no further bytes arrive. That did not prove the same limit while bytes kept arriving. The drip probe was the distinguishing run.

## Expected artifacts

- A review note or pull-request record stating the baseline commit, the files read in full, the requirement compared, the commands run, and the findings.
- Findings that name the file, the observation, who is affected, and what should change.
- A scoped acceptance decision that states what is accepted and what stays uncommitted or unpassed.
- Evidence of the independent run: command, exit code, and report counts.

## Acceptance criteria

- The mandatory checks pass in a run performed during the review, and no blocking defect remains.
- The diff stays inside the stated scope.
- Test oracles are independent of the result under test, and generated tests were checked for the ability to fail.
- Simulated defects are kept separate from real defects.
- Categories with no observation are omitted rather than filled.
- Unrelated work stays uncommitted, and unpassed gates (for example publishing) stay unpassed.

## Failure conditions

- The assistant's explanation is accepted in place of the diff, the requirements, or a run.
- A shortened copy of a file is reviewed instead of the file.
- A success status that was built from the request body is accepted without tracing the stored result.
- A test that compares a result with itself, or that an empty implementation also satisfies, is accepted.
- A secret scan with no hits is reported as proof that no secret exists, or a fictional fixture token is reported as a leak.
- A finding is added only to fill a category.

## Escalation or stop conditions

- Stop acceptance when a mandatory check fails or a blocking defect remains.
- Stop and re-scope when the diff exceeds the stated scope (new retry policy, device build, or SDK change).
- Escalate a real contract mismatch found in review (such as the body-read limit) as a defect, and verify the correction with P08.
- Do not commit unrelated or unreviewed work.

## Human review responsibilities

- Read the actual changed files and decide whether the scope was respected.
- Decide whether each finding is blocking.
- Make the acceptance decision, including what to commit and what to leave uncommitted.
- Judge whether the tests are independent enough, and whether the privacy scan is adequate.

## References to actual examples

- [Pull request example, Day 012](../quality/pull-request-example-day-012.md)
- [Day 013 Git workflow](../verification/day-013-git-workflow.md) and [Git collaboration workflow](../quality/git-collaboration-workflow.md)
- [INV-003](../investigations/INV-003-invalid-json-integer-literals.md) and [INV-005 HTTP connection reuse](../investigations/INV-005-http-connection-reuse.md)
- [REQ-005 HTTP story source verification](../verification/req-005-http-story-source.md) (partial-catalog mutation, TC-052)
- [Case study: HTTP success without persistence](../case-studies/http-success-without-persistence.md)
- [Publication preflight](../quality/publication-preflight.md)
