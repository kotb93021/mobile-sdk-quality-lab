# Quality gates

Date: 7 December 2026

A gate is a decision to accept one scope. Passing an earlier gate does not pass a later one. A passing local JVM suite is not Android production readiness, and it is not permission to publish.

## 1. Local implementation acceptance

Scope: the pure library rules and the SDK result types, on the JVM, without a device.

Mandatory:

- REQ-001 through REQ-004 have named tests and those tests pass.
- `loadAvailableStories` catches only `StorySourceException`.
- No intentional mutation remains in the source.
- Generated `build/` output is ignored.

Optional:

- A new mutation under P11 for a risk that the current tests might miss.

Required evidence: JUnit XML counts for the suites that contain TC-001 through TC-022, plus a note of any mutation that was restored.

Blocking: a failed assertion in those tests, a widened `catch Exception`, or a source tree that still contains a mutation.

Remaining risks: RISK-001's single expiry boundary, RISK-004's order coverage, and RISK-006's missing diagnostics. Those do not fail this gate when the written contract is met.

## 2. Integration baseline acceptance

Scope: `HttpStorySource` against MockWebServer on `127.0.0.1`. This is still a JVM test. It is not a device test.

Mandatory:

- The pinned client is OkHttp 5.4.0 and the parser is kotlinx-serialization-json 1.9.0.
- TC-023 through TC-054 pass, including constructor rejection before a request.
- The suite does not call a production API.
- Servers are closed in `@After`.
- Both AAR artifacts assemble, and `checkDebugAarMetadata` is part of that assemble.
- The toolchain stays Gradle 9.6.1, Android Gradle Plugin 9.5.3, Kotlin Gradle Plugin 2.2.10, compileSdk 36, and Java 21.

Optional:

- A characterization note for OkHttp behavior that is not an acceptance rule. The HTTP 503 follow-up is this kind of note.

Required evidence: JUnit XML for `HttpStorySourceTest` and the AAR assemble result in the day-008 verification record.

Blocking: a failed HTTP assertion, a toolchain upgrade, an external production request, or a client change that adds retry without an accepted requirement.

Remaining risks: RISK-005 stays open under ADR-006. RISK-007, RISK-008, and RISK-009's message variance remain. Passing this gate does not close them.

## 3. Public portfolio publishing

Scope: making the repository public. This phase does not publish and does not rewrite Git history.

Mandatory:

- Git history is reviewed for author identity and for any personal machine data. The current commits record the configured Git author. That identity is not copied into the public documents.
- Dependencies and their licenses are reviewed for OkHttp, Okio, kotlinx-serialization, JUnit, MockWebServer, and the Android Gradle Plugin artifacts that the AAR metadata check already resolved.
- The README describes only behavior that the verification records show.
- A clean machine can run `gradlew` from the wrapper pin, including the distribution checksum already in `gradle-wrapper.properties`.
- A secret scan finds no keys, keystores, `.env` files, or `local.properties` in the tree that would be published. `.gitignore` already excludes those names.

Optional:

- A Linux checkout to confirm LF behavior for RISK-013.

Required evidence: the review notes for history, licenses, the secret scan, and a fresh test run. Day 013 added `docs/quality/publication-preflight.md`. That note is a local audit. It is not a completed publishing review, and this gate remains not passed.

Blocking: publishing before that review, rewriting history inside this phase, or a document that contains a secret or a personal path.

Remaining risks: RISK-012 is open and blocks this gate today. RISK-013 is monitored.

## 4. Future Android device release readiness

Scope: a host app running the AAR on an Android device or emulator. This gate is not open, and it is not passed.

Mandatory before that future release:

- The library is loaded by a host application on a device.
- The host supplies `INTERNET` and any cleartext policy it needs. This library does not.
- `loadStories` is not called on the main thread.
- A device network failure is observed as `Failure` or as a propagated `StorySourceException`, matching REQ-004.
- The host can consume class major 65 or the bytecode target is an explicit, reviewed decision.
- `okhttp-android` metadata still matches the host's compileSdk.

Optional: Media3, a sample app, and CI. Those are roadmap items, not this gate's evidence.

Required evidence: a device or emulator test log. None exists for this library.

Blocking: describing the JVM suite as device proof. Also blocking: an unaccepted Android SDK license being treated as a passed device run. One unused microXR license remains unaccepted and is outside this library's tests.

Remaining risks: RISK-007 and RISK-008 stay high. RISK-005 and RISK-006 stay as product limits even after a device smoke test, unless a later requirement changes them.

## Gate result for 7 December 2026

| Gate | Result |
|---|---|
| Local implementation acceptance | Passed for the restored suite recorded in the day-008 verification note, limited to the JVM tests that actually ran |
| Integration baseline acceptance | Passed for the same JVM MockWebServer suite and the AAR assemble in that note. ADR-006 stays open |
| Public portfolio publishing | Not passed. The repository was not published |
| Future Android device release readiness | Not passed. No device test was run |

## Day 015 diagnostic

A debug host activity ran on one API 37 emulator and displayed three expiry cases. Day 020 also ran AndroidJUnitRunner on that same emulator. That evidence does not pass the Android device release gate. The reporter's `device_run` criterion stays `NOT_VERIFIED`. Instrumented XML is not added into the JVM aggregate.

## Day 014 recommendation

Execution `day014-20261211T234305Z` recorded PASS for the JVM suite and the training API metrics that the reporter knows how to read. The tool still recommended NO-GO. Human approval was not recorded, open risks were not accepted, publication review is `NOT_VERIFIED`, and the Android device run is `NOT_VERIFIED`. That recommendation does not authorize a release. The two gates in the table above stay not passed.

## Day 022 Python automation note

The new Pytest suite (`python-pytest`, 43 passed on execution `day022-20261215-085126`) is training-framework evidence. It is not a substitute for the kotlin JVM aggregate, the Android device gate, or the publication gate. Those gates remain not passed. ADR-006 remains open. RISK-020 remains open.

## Day 025 CI verification note

A local `ci_verification` gate can recommend GO for mandatory Python suites. That does not pass Android release or publication. Hosted GitHub Actions execution was not performed on this clone. RISK-024 remains open until remotes and observed Actions runs exist.

## Day 026 AI-native note

The synthetic claim evaluator may flag unsupported verification claims. It does not authorize any release scope. Stage B playbook work is uncommitted and not independently accepted.

## Post-publication hosted note (16 December 2026)

Public `quality` workflow success was observed on tip `0f44f89…`
([run 49662620543](https://github.com/kotb93021/mobile-sdk-quality-lab/actions/runs/49662620543)).
That mitigates RISK-024 for hosted JVM/Python/API/Chromium/aggregate scopes only.
Android release and public-publishing *product* gates remain not passed for
production release decisions. ADR-006 remains open. Claim-evaluator remains a
local mandatory suite, not a separate hosted Actions job.

