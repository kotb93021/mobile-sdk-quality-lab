# P10: Integration testing

This protocol checks a boundary between the SDK and a dependency the SDK does not own. For REQ-005 that dependency is HTTP. The worked run is `docs/verification/req-005-http-story-source.md`.

## Purpose

Check one boundary between the code under test and a dependency it does not own, using a controlled local dependency, and record what that run does and does not prove about the real environment (for example Android device networking).

## Required inputs

- The named seam and the contract: method, headers, accepted status, and body schema.
- A controlled dependency that can run locally (a loopback server, the training API, or a SQLite file) and fixtures for each response the test needs.
- The requirement and risk the boundary test serves.
- The command that runs the integration suite and the place where its report is written.

## Preconditions

- The dependency binds to loopback and is never a production host. No customer data is used.
- Client timeouts are finite and shorter than the test deadline.
- Cleanup (closing the server, the response, and a test-owned client) runs when a test fails.
- Fixtures that are not the training API are labeled as fixtures.

## Execution steps

The sub-steps below are the original P10 procedure. Day 026 did not change them. The dated sections that follow them are the original later extensions.

### Integration boundaries

Name the seam. Here the seam is `StorySource.loadStories`. `HttpStorySource` owns the HTTP call and the schema check. `StoriesSDK` owns filtering. A test that calls only the SDK cannot see an expired story the source was supposed to keep. TC-024 calls the source for that reason.

### API contracts

Write the method, headers, accepted status, and body schema before the test. Separate lab decisions from behavior this repository has not implemented. Authentication, caching, and retry are out of scope for this contract.

### Controlled external dependencies

Run a local server. Bind it to loopback and port 0. Do not call a production host and do not use customer data. Close the server in a step that runs when the test fails.

### Request and response fixtures

Put the response status and body in the test. One fixture should make one rule fail if the implementation drifts. A 204 response that also carries a body can fail in the HTTP stack before the status branch. That fixture does not prove the status rule. TC-026 therefore uses a 204 with no body.

### Request verification

Read the recorded request with a bounded wait. Check the method, path, and header the contract names. Then wait a bounded time for a request that must not exist. TC-023 checks `GET`, `/v1/stories`, and `Accept`. TC-037 checks that the redirect target was not requested.

### Response validation

Assert the SDK or source result against a list written in the test. Include the case that must be rejected: malformed JSON, the wrong JSON type, a missing required field, and an empty array that is still success.

### HTTP and transport failure scenarios

Treat a non-200 status as an HTTP failure. Treat a timeout or other `IOException` as a transport failure. Both become `StorySourceException` for this source, and `loadAvailableStories` turns that into `Failure`. They are different causes. TC-028 is the HTTP failure. TC-034 is the transport failure.

### Timeouts

Set every client timeout to a finite value. Make the server delay longer than the shortest client timeout. Give the test method a deadline much larger than that client timeout. Do not assert an exact elapsed time. Record the exception class that was actually thrown. On 5 December 2026 the class was `java.net.SocketTimeoutException`. The message was `Read timed out` in one passing run and `timeout` in the next. The class is the stable observation.

### Recovery behavior

On one SDK instance, enqueue a failure and then a success. Expect `Failure`, then the new payload, and one new recorded request for each load. TC-035 does this with HTTP 500 followed by HTTP 200.

### Resource cleanup

Close the server after every test. Close the HTTP response on both paths. A test-owned client also shuts down its dispatcher and evicts its connection pool in a `finally` block.

### Reproducibility

The fixture, the port selection, and the assertions must be enough to repeat the result. A passing count without the fixture does not record what was sent.

### Evidence and limitations

Keep the JUnit counts and the recorded request line. State what the run does not prove. A JVM loopback exchange does not prove Android device networking, TLS, or a cleartext policy.

## What the observations mean

HTTP 200 means the status matched the contract. It does not mean the JSON schema is valid. `{` is malformed JSON. `{"stories":[{"id":"n","expiresAtMillis":true}]}` is valid JSON with an invalid schema. Both become `StorySourceException`, and `loadAvailableStories` returns `Failure`. They are different causes.

HTTP 500 is an HTTP failure. A timeout is a transport failure. TC-028 checks the status. TC-034 checks that the cause class is `SocketTimeoutException`. The message was `Read timed out` in one run and `timeout` in another. The class is the assertion. The message is not.

`HttpStorySource` validates the payload. `StoriesSDK` applies `availableStories`. TC-024 reads the source. TC-023 reads the filtered SDK result. A passing SDK result does not prove that an expired story was kept.

The client sets `followRedirects(false)`, `followSslRedirects(false)`, and `retryOnConnectionFailure(false)`. Those settings were observed to block HTTP 302 and HTTP 408 follow-ups. They did not block one extra request for HTTP 503 with `Retry-After: 0`. The configuration guarantee is the three flags and one application call to `execute`. It is not a guarantee that OkHttp will never write a second request.

These tests run on the JVM against loopback. They use the Android OkHttp artifact. Passing them does not show that the same call works on an Android device. The selected versions are compatible with this module's Kotlin 2.2.10 plugin, minSdk 24, and compileSdk 36. That compatibility does not make a newer OkHttp or serialization release usable without a toolchain change.

## Limits

One local server does not represent every proxy, certificate, or HTTP version. A test that fails on its first assertion does not also prove a later request-count assertion. Client flags are not the same thing as every follow-up OkHttp implements.

On 9 December 2026 the same `SocketTimeoutException` class was observed for a delayed header line and for a delayed body after HTTP 200. The class does not name the phase. `responseHeadersEnd` did: code 200 before the body failure, and no call before the header-delay failure. HTTP 504 produced `StorySourceException` with a null cause after headers 504. Malformed JSON remains the full-body case in TC-029 and TC-038. Those observations are in INV-004. Elapsed time was not the oracle.

## Server-side API checks, 9 December 2026

The Android tests above stay in place. Day 011 adds a separate training service under `api-quality-lab/`. It is not the SDK and it is not a production host.

A request-response assertion names the status, the content type, and a value that the test already knew. `API-002` expects the seed catalog. `API-006` expects expiration `9000` because the create request sent `9000`, not because the response echoed a number the test then copied. A JSON Schema check only says the shape is legal. A story with the wrong expiration can still match the schema.

The catalog is controlled. The process starts from a fixed seed, and a rejected body must leave that seed in place. `API-023` patches `story-001` with a string and then reads `5000` again. Authentication uses two fictional bearer fixtures. The reader token can GET. The same token on POST is `403`. A missing header is `401`.

The collection is executed by `run-collection.ps1`. One fresh process serves one full run. The script passes the loopback URL it actually opened, saves the local CLI report, and stops only that server process. The evidence is in `api-quality-lab/docs/verification.md`.

## Database integration, 9 December 2026

The training API now stores stories in a SQLite file. The HTTP checks still look at status and JSON. The database checks open a second connection and read the rows after the HTTP call returns. A response body that matches the request is not, by itself, proof that the row was committed. DB-009 stops the server thread and opens the same file with a new repository object in that process. The rows must still be there, and a deleted seed row must not come back. That check is not a new operating-system process and it is not a power-loss test.

`run-collection.ps1` allocates a new database file for that run and deletes that file. It does not wipe a database path the learner chose. The SDK HTTP tests are unchanged. The records are in `api-quality-lab/docs/database-verification.md`.

## Android host integration, 12 December 2026

The JVM suites above stay in place. The debug host now calls `loadAvailableStories` on an emulator. The training API is still bound to `127.0.0.1`. The emulator address is `10.0.2.2`. A UI state is evidence only when the hierarchy text matches an expected value that was written down before the tap. `adb install` success is not that evidence.

Empty and Error are different integration results. A filtered catalog with no available stories is Empty. HTTP 401, a closed port, and a fully received malformed body are Error, because the public SDK failure object does not carry a code. The delay fixture and the malformed fixture are not the training API. Their logs are labeled `FIXTURE`.

One activity load is one call to `execute`. ADR-006 remains open, so that call is not described as one physical HTTP request in every OkHttp situation. The device script is not an AndroidJUnitRunner test.

## Android lifecycle, 12 December 2026

A configuration change is observed when Logcat shows a new activity id and the same catalog owner id. A process-death restoration is observed only when the old pid is gone, the task is brought back, and the new process logs `requested=true` before drawing a catalog that matches a backend change made while the process was dead. Force-stop is recorded separately and is not that observation. A JVM test that publishes two results in order is not a lifecycle result. The records are in `docs/verification/day-017-lifecycle.md`.

## Media playback, 12 December 2026

The playback boundary is Media3 ExoPlayer, which the catalog SDK does not own. A JVM test of the playing rule is not a decoded frame. A device check names the player id, the position, and the error code from the hierarchy or from a log line the player snapshot emitted. A hierarchy dump taken while frames are moving can outlast a short file, so that dump is not the only clock. Returning from Home is a task brought to the front, not `am start` of an activity that is not exported. `Player.release` plus a removed listener is not a memory-profile result. The records are in `docs/verification/day-018-video-playback.md`.

## Playback quality, 13 December 2026

A media request is not a catalog request. The fixture server is a different process and does not receive the reader token. A byte-range response after a successful file is not another retry of an earlier 503. A rebuffer is a log event after `PLAYING`, not every `BUFFERING` state. Process recreation is an empty old pid, a task brought to the front, a new pid, and `mode=recreated`. Force-stop is not that observation. `verify_network_playback.py` is not an AndroidJUnitRunner test. The records are in `docs/verification/day-019-playback-quality.md`.

## Instrumented host, 14 December 2026

AndroidJUnitRunner is another integration boundary. INS-004 loads the training seed through the debug client and checks `story-001` then `story-002`. INS-006 opens the unavailable target, which is a closed port, and requires the Error sentence. Tests that set `CatalogLoadOverride` do not cross HTTP. A view that is merely displayed does not identify Error versus Empty. Playback instrumentation uses Media3 in the app process. It is not a substitute for the ADB process-death script. The records are in `docs/verification/day-020-instrumented-testing.md`.

## Expected artifacts

- Integration tests with fixtures written in the test (status, body, headers) and bounded waits.
- The recorded request (method, path, and header) or the database rows read through a second connection.
- JUnit counts, device logs, or hierarchy text that were actually produced, with fixtures labeled as such.
- A verification note stating what the run does not prove.

## Acceptance criteria

- Each rule has a fixture that makes it fail if the implementation drifts.
- Expected values are written in the test, and a rejected case is included.
- Transport failures and HTTP failures are distinguished, and the assertion uses a stable observation such as the exception class, not a message or elapsed time.
- Servers and clients are closed on both the pass and fail paths.
- The limits are stated: JVM loopback is not an Android device, TLS, or a cleartext policy; one local server is not every proxy; and a UI state counts only when it matches text written before the action.

## Failure conditions

- A test calls only the SDK where the source behavior is the one under test.
- A fixture cannot isolate the rule (for example a 204 with a body failing before the status branch).
- A response body that matches the request is accepted as proof that the row was committed.
- `adb install` success or a displayed view is accepted as evidence of the state.
- A configuration flag is described as a guarantee that no extra request is written.
- A timeout test asserts an exact elapsed time or a message string.

## Escalation or stop conditions

- Stop if the dependency would have to be a production host or use customer data.
- Stop and use P05 when an integration test fails unexpectedly, and distinguish an environment failure from an assertion failure.
- Escalate request-cardinality questions to ADR-006, which remains open.
- Mark device, TLS, and cleartext claims as not verified instead of inferring them from a JVM run.

## Human review responsibilities

- Confirm that the fixtures represent the contract and that fictional tokens are labeled as fixtures.
- Decide whether a limit (such as the open ADR-006) blocks the claim being made.
- Review device observations that depend on hierarchy text or logs.
- Decide when a JVM result is enough for the claim and when a device check is needed.

## References to actual examples

- [REQ-005 HTTP story source verification](../verification/req-005-http-story-source.md) and [INV-004 HTTP failure phase analysis](../investigations/INV-004-http-failure-phase-analysis.md)
- [INV-005 HTTP connection reuse](../investigations/INV-005-http-connection-reuse.md) and [Case study: HTTP success without persistence](../case-studies/http-success-without-persistence.md)
- [Day 016 host integration](../verification/day-016-host-integration.md) and [case study: empty instead of error UI](../case-studies/empty-instead-of-error-ui.md)
- [Day 017 lifecycle](../verification/day-017-lifecycle.md), [Day 018 video playback](../verification/day-018-video-playback.md), [Day 019 playback quality](../verification/day-019-playback-quality.md), and [Day 020 instrumented testing](../verification/day-020-instrumented-testing.md)
- [Day 023 advanced API and database](../verification/day-023-advanced-api-database.md), [HTTP-to-SQL verification case study (architecture)](../architecture/http-to-sql-verification-case-study.md), and [case study: playback quality engineering](../case-studies/playback-quality-engineering.md)
- [Case study: Android test reliability](../case-studies/android-test-reliability.md)
- [Training API verification](../../api-quality-lab/docs/verification.md) and [database verification](../../api-quality-lab/docs/database-verification.md)
