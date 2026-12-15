# API quality lab verification

Date: 9 December 2026

These counts are separate. The Kotlin suite is not added to the API assertions.

## Environment

Python 3.12.10 was available. `node`, `npm`, `npx`, and `newman` were not on `PATH`. The Postman desktop application is installed. The Postman CLI was not on `PATH`.

Official Postman documentation reviewed for this run says Newman executes Collection v2.1 JSON and does not execute Collection v3. The Postman CLI executes a local v2.1 file without a sign-in. This machine had no Node.js, so Newman was not installed and no global package was installed.

The Postman CLI binary used here is version `1.97.3`. It was downloaded from `https://dl-cli.pstmn.io/download/latest/win64` into the gitignored `.tools` directory and was not copied to `WindowsApps`. The run passed `--no-report-events`. No Postman account was used, and results were not uploaded.

## Runner

`run-collection.ps1` starts `server.py --port 0` on `127.0.0.1`, reads the printed port, waits for `GET /health` 200, runs `probes.py`, then `postman-cli collection run` with `--env-var base_url` set to that URL. It stops only the server process id it started.

## Passing collection

After the unread-body fix below, one fresh process served the collection.

| Metric | Result |
|---|---|
| Requests | 27 executed, 0 failed |
| Test scripts | 27 executed, 0 failed |
| Assertions | 105 executed, 0 failed |
| Pre-request scripts | 0 |
| Request or script errors | 0 |
| Runner exit code | 0 |
| Python probes | UTF-8 `400 invalid_utf8`, oversize `400 payload_too_large`, seed story still `5000` |
| Probe exit code | 0 |

Representative responses from that run: `GET /health` 200, `GET /v1/stories` 200 with the two seed stories, `POST` duplicate `409`, `DELETE` `204`, following `GET` `404`. `API-018` with the reader token returned 200 and the seed catalog.

## Defect found before the baseline

The first CLI run, before the discard fix, executed 27 requests and 105 assertions. Three assertions failed, all in `API-018`. The runner exit code was 1. The reader `POST` (`API-017`) correctly returned `403`, but the server answered before reading the body. The next request on that connection was parsed as the leftover body plus `GET`, and the status was `501`. That was a defect in this training server. It was fixed by discarding a bounded unread body before the response. It is not the simulated duplicate defect below, and it is not an Android SDK defect.

## Simulated duplicate replacement

The contract says a duplicate `POST` returns `409` and leaves the stored expiration unchanged. The predicted detectors were `API-007` status `409` and the following `GET` expecting expiration `9000`. The tests were not edited.

`keep_new_story` was temporarily changed so a duplicate id replaced the stored story and the handler returned success. The duplicate body sent expiration `1`. The unchanged collection then reported:

| Metric | Result |
|---|---|
| Requests | 27 executed, 0 transport failures |
| Assertions | 105 executed, 4 failed |
| Runner exit code | 1 |

Direct failures, all inside `API-007 Duplicate story ID`:

- status expected `409` and received `201`
- the error schema failed because the body was a story object
- `body.error.code` threw `TypeError` because that object has no `error` field

Cascading failure: `API-007 Stored story unchanged after duplicate` received expiration `1` and expected `9000`.

`API-008`, `API-009`, `API-010`, and `API-011` still passed. The patch wrote `12000` over the replaced value, so those later checks did not detect the replacement. The duplicate status check and the unchanged-expiration check did.

The original `server.py` bytes were restored in a `finally` block. SHA-256 `9dcffdd2611ef593ec1c81f224210a6e64f8f9de832580fca714a9d603d21917` matched, 13793 bytes. The conflict response is present again. The replacement assignment is not.

## Restored collection

A new process, with the restored source and a fresh seed, ran the same collection.

| Metric | Result |
|---|---|
| Requests | 27 executed, 0 failed |
| Assertions | 105 executed, 0 failed |
| Runner exit code | 0 |
| Probe exit code | 0 |

The script printed `SERVER_STOPPED` for the process it had started.

## Kotlin regression

`.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks` exited 0. JUnit XML: 78 executions, 0 failures, 0 errors, 0 skipped. The class timestamps run from `2026-12-09T15:43:25.922Z` through `2026-12-09T15:43:40.666Z`. `git diff -- sdk/src/main` was empty.

## Connection reuse, independent acceptance

`connection_checks.py` on 9 December 2026, before the read deadline: the pipelined reader POST then editor GET returned `403` then `200`. The stalled `Content-Length: 200` body waited 3.11 seconds and received 0 bytes.

After the 2 second exact read and close-on-short-read change: the pipeline result was unchanged, and the stalled body returned HTTP `400` in 2.02 seconds, 284 bytes. Details are in INV-005.

Error assertions now fail with an assertion when the JSON object has no `error` field. The number of `pm.test` calls stayed 105.

Independent acceptance run after that change: 27 requests, 105 assertions, 0 failed, runner exit 0. Probes exited 0. The server process started by the script was stopped.

The duplicate-ID replacement was inserted again and restored in `finally`. SHA-256 `07cc85cc778cad5507d30dbeee04cb4064961fbae323dbeb679df948a7afa60d` matched, 14326 bytes. The collection reported 27 requests, 105 assertions, 4 failed, exit 1. All four were `AssertionError`. Three were inside the duplicate POST: status 201 instead of 409, the error schema rejected the story object, and the missing `error` field failed the property check. The fourth was the following GET, which received expiration `1` and expected `9000`. `API-008` through `API-011` still passed. No `TypeError` was reported.

After restoration, the collection again reported 27 requests, 105 assertions, 0 failed, exit 0. Probes exited 0. `connection_checks.py` exited 0: pipeline `403` then `200`, stalled body HTTP `400` in 2.02 seconds. `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks` exited 0. JUnit XML: 78 executions, 0 failures, 0 errors, from `2026-12-09T16:37:11.256Z` through `2026-12-09T16:37:26.238Z`. `git diff -- sdk/src/main` was empty. Decision: GO.

## What this note does not claim

The desktop Postman window was not used. Three Python probes are not part of the 105 Postman assertions. The 78 Kotlin executions are not part of that count either. The fixture tokens are not a secure login system. The safe-integer rule applies only to this training API.
