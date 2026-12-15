# P01: Codebase exploration

This protocol is a first pass for reading a project before changing it. The worked example is this repository on 3 December 2026, at baseline `255db7c5a894bcbbbf09782724329020f2baddc8`. It has not been tried on a large external codebase, so it is an initial procedure, not a validated general method.

## Purpose

Read a project before changing it, so that the structure, the entry points, the data path, the existing tests, and a verified baseline are known and written down. The output is a set of observations, assumptions, and open questions. It is not a test result and not a change.

## Required inputs

- The repository at a named commit, with the working-tree state noted.
- The requirements, architecture notes, and ADRs that already exist (`docs/requirements/`, `docs/decisions/`, `docs/architecture/`).
- The existing automated tests and the command that runs them.
- A build environment that can run that command (see [environment baseline](../verification/environment-baseline.md)).

## Preconditions

- The commit hash is recorded, and it is stated whether the worktree is clean. A dirty worktree means the commit alone is not the code under test.
- The test command is known before it is run. Do not infer a baseline from an older report.
- Questions that the documents cannot answer are expected. They are recorded, not filled with guesses.

## Execution steps

The numbered procedure below is the original P01 procedure. Day 026 did not change it.

1. Identify the project structure and modules.
2. Read the requirements and architecture notes that already exist.
3. Identify the public entry points.
4. Trace dependencies and the path data takes.
5. Locate the business rules and the boundary where tests call them.
6. Inspect the automated tests that already exist.
7. Verify the baseline by running the relevant checks and reading their reports.
8. Record observations, assumptions, and unanswered questions.

## Worked example

| Step | Observation in this repository |
|---|---|
| Structure | One Gradle module, `:sdk`, under `sdk/src/main` and `sdk/src/test`. Documentation lives in `docs/`. |
| Existing records | REQ-001 and REQ-002, their test plans, and ADR-001 and ADR-002 were already present. REQ-003 was not. |
| Entry points before this day | `isExpired` and `availableStories` were public functions. There was no SDK class. |
| Data flow | A caller passed a `List<Story>` and a time into `availableStories`. That function called `isExpired` for non-null times. Nothing loaded data. |
| Business rules and boundaries | Expiry and filtering were pure functions. Their tests called those functions directly. |
| Existing tests | `StoryExpiryTest` had TC-001 through TC-003. `AvailableStoriesTest` had TC-004 through TC-010. |
| Baseline check | `:sdk:testDebugUnitTest --rerun-tasks` exited 0. The XML reports showed 10 executed, 10 passed, 0 failed, 0 errors, and 0 skipped at `2026-12-02T23:28:04.211Z` and `2026-12-02T23:28:04.245Z`. |
| Assumptions | Null expiration means no expiry, because REQ-002 says so. The worktree was clean, so the commit was the code under test. |
| Unanswered before the change | Where stories would come from, and whether the SDK would cache them. REQ-003 answers the first with an injected `StorySource` and leaves caching out. |

## Trace: `StoriesSDK(source).getAvailableStories(1000L)`

This trace was read from the source and from the restored debug bytecode during the independent review. It is static analysis. No debugger was attached, and this expression was not printed from a one-off runner. The unit-test process is separate runtime evidence: TC-011 calls `getAvailableStories(1000L)` on a mixed source, and that test passed in the restored suite at `2026-12-03T03:43:35.146Z`.

| Step | What the code shows |
|---|---|
| Entry point | `StoriesSDK.getAvailableStories`. The class is the public SDK entry. `isExpired` and `availableStories` remain public functions that the SDK reuses. |
| Constructor | `StoriesSDK(source)` requires a `StorySource`. The constructor stores that reference in the private `source` field. The debug bytecode uses `putfield` for that store. |
| Interface dispatch | `source.loadStories()` is compiled as `invokeinterface StorySource.loadStories`. The SDK source does not name a concrete source. `FixedStorySource` and `SequenceStorySource` exist only in the test file. |
| Data flow | The list returned by that one call is a local value. It is passed, with the argument `1000L`, to `availableStories`. |
| Filtering | `availableStories` keeps stories with `filter`. A story stays when its expiration is null or when `isExpired` is false. The input list is not modified, and survivors keep their relative order. |
| Expiration | `isExpired` returns `currentTime >= expiryTime`. At `1000`, an expiration of `999` or `1000` is excluded. An expiration of `1001` is included. Null does not call `isExpired`. |
| Returned result | `getAvailableStories` returns the list from `availableStories`. For the TC-011 source (`past` at `999`, `boundary` at `1000`, `active` at `1001`, `open` with null), the source predicts `[active, open]`. The passing TC-011 assertion is the runtime check of that prediction. |
| Relevant tests | TC-011 is the mixed list at `1000`. TC-012 is the empty source at `1000`. TC-013 includes the `1000` boundary on a second call. TC-014 and TC-015 also call the method at `1000`, for call counts and separate instances. |

The bytecode of the restored `StoriesSDK` contains one interface call to `loadStories` and one static call to `availableStories`. That confirms the compiled shape of this path. It is not a live trace of a particular source object.

## Limits

This pass is only as good as the documents and tests it reads. A green baseline shows the current tests passed. It does not show that those tests catch every defect. Use P04 to choose new cases and P11 to check that a chosen case can fail.

P01 has been used on this repository only. It has not been validated against an unfamiliar large external codebase. The worked example above describes the repository before REQ-003 existed. The trace in this section describes the code after that API was added.

## Expected artifacts

- A written exploration note: structure, existing records, entry points, data flow, business rules and boundaries, existing tests, and the baseline check.
- The baseline command, its exit code, and the report counts and timestamps it produced.
- A list of assumptions and unanswered questions.
- When a trace is claimed, a statement of whether it is static analysis or a runtime observation.

## Acceptance criteria

- The commit and the worktree state are recorded.
- Every observation names the file, test, or report it came from.
- The baseline counts come from the test report, not only from a build-success message.
- Assumptions and open questions are listed separately from observations.
- The note states what the pass does not show. A green baseline does not show that the tests catch every defect.

## Failure conditions

- The baseline command was not run, or its report was not read.
- An observation cannot be traced to a file, test, or report.
- A static reading is presented as a runtime trace.
- A result from a different commit or an older run is reported as the current baseline.
- A claim about a large or unfamiliar external codebase is made from this single-repository example.

## Escalation or stop conditions

- Stop if the baseline fails. Treat it as a finding and use P05 and P06 before changing anything.
- Stop and ask when a requirement and the code disagree. Use P02 to record the difference instead of choosing a side.
- Stop if the tree is dirty with changes that are not understood, and record that state rather than continuing as if it were clean.
- Do not continue to test design (P04) until the open questions that change the design are answered or recorded as open.

## Human review responsibilities

- Confirm that the recorded structure and data flow match the code that was actually read.
- Decide which unanswered questions block the next step and which can stay open.
- Decide whether a static trace is sufficient or a runtime check is needed.
- Own any claim that goes beyond this repository.

## References to actual examples

- [Environment baseline](../verification/environment-baseline.md)
- [REQ-001 unit tests](../verification/req-001-unit-tests.md), [REQ-002 content filtering](../verification/req-002-content-filtering.md), and [REQ-003 SDK public API](../verification/req-003-sdk-public-api.md) (baseline runs and the `StoriesSDK` trace evidence)
- [Architecture notes](../architecture/README.md) and [decisions](../decisions/README.md) (the worked example names ADR-001 and ADR-002 as the existing ADRs)
- [Test strategy](../quality/test-strategy.md)
