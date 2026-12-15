# Test strategy

Date: 12 December 2026. Baseline: `5ac1648c3d65cd4c60523b8bf36c9549bc34767e`.

This strategy describes the Mobile SDK Quality Lab as it exists in that commit, plus the Day 014 reporting work that is still uncommitted. It separates behavior that has been executed from behavior that is only planned.

## Product and architecture

The product under test is a small Android library, `:sdk`. It answers whether a story is expired, filters a list to the stories that are still available, and loads a catalog through an injected `StorySource`. `HttpStorySource` performs one GET with OkHttp, accepts only HTTP 200, does not follow redirects, and fails the whole catalog when any story is invalid.

A separate local training API lives under `api-quality-lab/`. It serves a story catalog on loopback, stores rows in SQLite, and is exercised by a Postman collection and by Python database tests. It is a training double. It is not the Android library and it is not a production service.

No sample application, media player, or Android device test exists.

## Quality objectives

- A story is available only when the caller-supplied time is strictly before its expiry, including the signed `Long` ends that the unit tests cover.
- A catalog load either returns the parsed stories or a defined failure. It does not drop invalid stories and keep the rest.
- The training API commits accepted writes, rejects unauthorized or malformed writes without changing rows, and keeps the SQLite file across a same-process restart.
- Evidence used for a recommendation names the commit, the execution, and the metric. Missing evidence stays missing.

## Test basis

The basis is the written requirements in `docs/requirements/`, the risk register, the traceability matrix, and the training API contract comments in the collection and database tests. Tests are not a substitute for those documents. A passing run shows the checks that ran. It does not show that every requirement has a check.

## Risk-based priorities

Highest attention stays on RISK-007 and RISK-008, because no device run exists, and on RISK-005, because the HTTP client behavior around HTTP 503 and `Retry-After` is still an open decision in ADR-006. RISK-012 and RISK-013 block publication: author identity remains in history, and line-ending behavior has not been checked on Linux. RISK-014 covers the training database and is exercised by DB-001 through DB-013, with the limits recorded in the traceability matrix.

Adding a document or a reporter does not lower those scores.

## Test levels

| Level | Implemented | Planned |
|---|---|---|
| Unit | JVM tests for expiry, filtering, load results, and parser edges | More requirement examples only when a new requirement is written |
| Component | `HttpStorySource` against MockWebServer | — |
| Integration | Training API over loopback, then a separate SQLite connection | — |
| System | Not implemented. There is no host application | A host app that loads the library |
| End to end | Not implemented | A device flow from the host app through a real or emulated network |

## API and database verification

The Postman collection sends 27 requests and evaluates 105 assertions against the loopback server. Those are two metrics. The database module runs 13 `unittest` methods and opens SQLite itself. Probes for invalid UTF-8, oversized bodies, and the seed expiry run inside `run-collection.ps1`. They are not Postman assertions.

## Android device verification

Current JVM evidence: unit tests and an AAR assemble from earlier days. The JVM OkHttp warning is recorded and is not a device result.

Current emulator evidence, Day 015: `:app` is a debug host. On emulator API 37 it shows the application identity and calls `isExpired` for AND-001 through AND-003. The screen and Logcat recorded PASS. That is a diagnostic activity, not an instrumented suite.

Day 016 emulator evidence: the same debug host calls `StoriesSDK.loadAvailableStories` on a background executor. The hierarchy showed Idle, Loading, Content, Empty, and Error against the local training API and two labeled fixtures. That is still one API 37 emulator and a debug APK. It is not an instrumented suite. API 24 and physical devices were not run. The Android release gate stays `NOT_VERIFIED`. The reporter still forces that state.

Day 017 emulator evidence: the catalog owner is a ViewModel. Rotation created a new activity id and kept the owner id and the operation id. `am kill` after Home left a task that restored `requested=true` and loaded the updated catalog in a new process. Force-stop then launch showed Idle. JVM coordinator tests do not replace those device observations. API 24 and physical devices were not run. The Android release gate stays `NOT_VERIFIED`.

Day 018 emulator evidence: Media3 ExoPlayer plays a local synthetic file from a module the catalog SDK does not use. JVM tests check the playing rule and the player generation. They do not decode video. The device script reads a player log while the file is moving, because a hierarchy dump during playback was slower than the clip, and reads the hierarchy after pause, seek, rotation, and error. Rotation created a new playback activity and a new player id at the saved position, still paused. Home then bringing the task forward released the player and created another. API 24 and physical devices were not run. The Android release gate stays `NOT_VERIFIED`.

## Functional and non-functional testing

Functional checks cover expiry, filtering, HTTP status handling, JSON rejection, training API writes, and SQLite persistence.

Non-functional checks that exist are narrow: the training server's 2 second body-read deadline, payload size rejection, and the observation that OkHttp may send a follow-up GET for HTTP 503 with `Retry-After: 0`. There is no measured production latency, throughput, battery, or accessibility result. This document does not invent those numbers.

## Environments and data

- SDK tests use an in-memory or MockWebServer double. They do not call a production host.
- The training API binds to `127.0.0.1` on an ephemeral port and deletes its database file when the collection script finishes.
- Tokens in the collection are fictional fixtures.
- Generated reports go under `engineering-labs/quality-evidence-reporter/out/`, which is ignored. They must not copy machine hostnames, memory sizes, or user paths.

## Automation

Existing commands are Gradle `testDebugUnitTest`, `api-quality-lab/run-collection.ps1`, `python -m unittest test_database.py`, `python connection_checks.py`, and `python sql/run_practice.py`. The quality evidence reporter reads JUnit XML, the Postman CLI summary YAML, and a `unittest` result object. It does not replace those runners.

Continuous integration is not configured.

## Ownership

The person who changes a requirement updates the traceability row and the tests that claim to cover it. The person who asks for a recommendation supplies the execution id, the exit codes, and any explicit risk acceptance. The reporter can recommend. It cannot approve.

## Entry and exit

Entry for a local implementation run: the tree builds with the pinned toolchain, and the command is the existing Gradle test task. Entry for the integration baseline: the loopback server can start and the collection file is the training collection.

Exit for a recorded run: the runner's exit code is known, the report counts match the runner, and limitations are written beside the counts. A green count with an unknown exit code is not an exit.

## Defect triage

A defect needs an observation, the command that showed it, and the component. A follow-up that shows the first correction was incomplete stays attached to the original finding. A mutation introduced on purpose is an effectiveness check, not a product defect. No severity is assigned in this lab without a written product impact, and this lab has no production incidents to cite.

## Regression selection

See `docs/quality/regression-strategy.md`. Selection follows the changed component. A docs-only change does not prove the SDK by itself, so the Day 014 baseline still reran the existing SDK, API, and database suites because the report claims those results.

## Reporting

`docs/quality/quality-metrics.md` defines the counts. The reporter writes Markdown and JSON for one execution id. Suites stay separate. Public publishing and Android device readiness stay unpassed until their own evidence exists.

Day 019 adds JVM checks for session metrics and the retry decision, Python checks for the media fixture bytes, and emulator checks for progressive playback. Those emulator checks are one API 37 debug image. They are not an Android release result. ADR-006 stays open.

Day 020 adds AndroidJUnitRunner tests for the debug host. A JVM test, an Espresso check, an ADB script, and a real HTTP call are different evidence. Injected catalog states are labeled as not HTTP. Playback uses the real player and does not wait for Espresso idle. Three passing suite runs on one API 37 emulator are not an Android release result and are not a flake-free claim. ADR-006 stays open.

Day 021 adds UI Automator black-box journeys and an isolated Flutter host that consumes a local Maven publish of `:sdk`. Mocked Flutter tests are not native evidence. A single green MOB pass beside a later MOB-005 failure is recorded as flake evidence, not as zero flakiness. This clone has no Git remotes, so a public GitHub revision claim stays unverified. ADR-006 stays open. The Android release gate stays unpassed.

Day 022 adds a project-local Pytest framework under `automation/`. It reuses the training SQLite repository, CatalogServer, and Quality Evidence Reporter without copying them. Existing unittest suites keep their original commands and are counted separately from the new Pytest suite. Zero-execution and malformed JUnit reports are rejected for mandatory Python verification. ADR-006 stays open. Android release and publication gates stay unpassed.

Day 023 extends the framework with CatalogApi, payload factories, and independent SQL oracles for the real training API contract. Postman collection runs remain a separate evidence stream (requests vs assertions). HTTP-to-SQL checks are mandatory for write acceptance. ADR-006 stays open. Android release and publication gates stay unpassed.

Day 024 adds a synthetic Story Catalog Administration dashboard served by CatalogServer and Playwright Chromium tests. Real write journeys keep HTTP plus independent SQL checks. Route interception tests are labeled as frontend fault-injection. Firefox/WebKit were not executed. ADR-006 stays open. Android release and publication gates stay unpassed.

Day 025 adds a local CI-shaped pipeline, execution manifests, a CI quality gate, and SHA-pinned GitHub Actions workflows. Hosted runs are not claimed without remotes. Device Tier-3 stays NOT_VERIFIED in cloud workflows. ADR-006 stays open. Android release and publication gates stay unpassed.

Day 026 adds the AI-native quality engineering playbook (REQ-017): repository agent instructions, structured protocols, reusable workflows, reporting templates, and a synthetic claim evaluator. AI output is draft until evidence and human accountability exist. Stage B remains uncommitted.

## Known coverage gaps

- No measured line or branch coverage.
- No Android device or emulator test of this library.
- ADR-006 is open. The 503 follow-up is characterization, not an accepted retry policy.
- Chunked request bodies and extra bytes after `Content-Length` are outside the training server's deadline checks.
- DB-009 is a same-process reopen. DB-012 is a direct SQL rollback.
- The pairwise catalog is six rows, not the full Cartesian product.
- Secret scanning and license notes in the publication preflight are not a legal review and not a proof that no secret exists.

## Release acceptance

Acceptance is scoped. Local implementation and the integration baseline can be described only for the commands that ran. Public portfolio publishing and Android release readiness are not accepted. A tool recommendation is not a release authorization. Human approval and explicit risk acceptance remain outside the tool.
