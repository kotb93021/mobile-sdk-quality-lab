# Day 016 verification — host integration

Parent commit before this work: `c0297e8fe06b0a85f10fc1f40134efb8bf797046`. SDK behavior other than making the existing client constructor and `newClient` public is unchanged. Kotlin production filtering and parsing were not edited.

The device table, the pid 12410 log, and the suite table under "Final suites after restoration" are the first implementation run. That APK sent `training-editor-token` on catalog reads. Those observations stay as history. They are not the acceptance evidence for the reader token. The independent acceptance section records the later run.

Counts below are separate. They are not added together.

## App JVM tests

`:app:testDebugUnitTest` after the simulated mapper was restored: 6 executions, 0 failures, 0 errors. XML timestamps `2026-12-12T01:22:16.702Z` through `2026-12-12T01:22:16.861Z`.

The six executions are 4 mapping tests, 1 gate test, and 1 authorization test. They do not prove an Android thread or a lifecycle.

## Training catalog

`verify_catalog.py` started `server.py --port 8765` on `127.0.0.1` with a temporary database. The listen line was `LISTENING 127.0.0.1 8765`. The script stopped that process and deleted that directory. It did not stop any other process.

Mixed raw body, before filtering:

```text
story-active 5000
story-expired 500
story-boundary 1000
story-open null
```

Filtered expectation at evaluation time 1000: `story-active` 5000, then `story-open` null. Boundary 1000 is expired because the SDK uses `>=`.

## Device hierarchy

Emulator `emulator-5554` was already booted, API 37, ABI x86_64. No wipe. The debug APK was installed with `adb install -r`. Checks used `uiautomator` and `input tap`. They are not instrumented tests.

| Case | Observed |
|---|---|
| AND-004 | `Catalog state: Idle` and `Evaluation timestamp: 1000` |
| AND-006 | `Catalog state: Content`, `Available stories: 2`, rows `id=story-active expiresAtMillis=5000` then `id=story-open expiresAtMillis=null` |
| AND-014 | After PATCH 8000, the first row was `expiresAtMillis=8000` |
| AND-007 | `Catalog state: Empty`, message `No stories are available.`, count 0. Raw body was `{"stories":[]}` |
| AND-008 | Empty, rows `''`. Raw body had only `story-expired` 500 and `story-boundary` 1000 |
| AND-009 | `Catalog state: Error`, message `The catalog could not be loaded.`, rows `''`. Server log `GET /v1/stories 401` |
| AND-010 | `Catalog state: Error` for port 8766, which was closed at the start |
| AND-011 | `Catalog state: Error`. The malformed fixture is separate from the training API |
| AND-012 | After another mixed prepare, Content with `story-active` 5000 and `story-open` null |
| AND-005 | Hierarchy reported `Catalog state: Loading` before the delayed body returned. A later screenshot was taken after Content and shows `story-delayed`. It does not itself show Loading |
| AND-013 | Logcat for that activity contained one `catalog load started target=delayed` line. `catalog load skipped` was 0 because the second tap hit a disabled button |

Server lines for the training process included `GET /v1/stories 200`, `POST` 201, `PATCH /v1/stories/story-active 200`, `DELETE` 204, and `GET /v1/stories 401`. The log format is method, path, and status. It does not include the bearer token.

Fixture lines were three `FIXTURE GET /v1/stories` records: one malformed fixture and two delay-fixture calls (AND-005 and AND-013). The delay was 3.2 seconds so it stays inside the SDK read timeout of 5 seconds. A 6 second delay earlier in the same day returned Error, which is the timeout, not a catalog defect.

## Main thread during the delay

A focused log on pid 12410:

```text
03:19:49.312 catalog load started target=delayed
03:19:50.040 smoke execution started
03:19:50.042 PASS AND-001 expected=false actual=false currentTime=999 expiryTime=1000
```

The smoke lines ran 728 ms after the catalog load started and before a finish line. The main thread was able to run the smoke check while the delayed call was outstanding.

## Screenshots

- `docs/verification/day-016-and-004-idle.png`
- `docs/verification/day-016-and-006-content.png`
- `docs/verification/day-016-and-009-error.png`
- `docs/verification/day-016-and-005-delayed-content.png` shows the delayed row after the response. The Loading observation is the hierarchy line, not this file.

The images show the lab screen only.

## Simulated mapper

`mapLoadResult` was changed so `StoryLoadResult.Failure` returned `CatalogUiState.Empty`. The tests were not edited.

`:app:testDebugUnitTest` then reported 6 tests, 1 failed, exit 1. `failureIsErrorNotEmpty` threw `AssertionError: expected:<Error(message=The catalog could not be loaded.)> but was:<Empty>`.

The mutated APK was installed. An unauthorized load's hierarchy was `Catalog state: Empty`, message `No stories are available.`, count 0. The script's wait for Error failed with that Empty text.

The original `CatalogMapping.kt` bytes were restored. SHA-256 `fe96914db5d11be4a79e6ae00fc1d252fa5542edb4af9724a26887269fafadde`, 1546 bytes, match true. The rebuilt APK was installed. A later unauthorized load showed Error and an empty row text. A following mixed load showed `id=story-active expiresAtMillis=5000` and `id=story-open expiresAtMillis=null`. That server was stopped.

## Manifests

Debug merged manifest has `INTERNET` and `networkSecurityConfig`. The packaged debug network config sets `base-config` cleartext to false and allows cleartext only for `10.0.2.2`, `127.0.0.1`, and `localhost`.

Release merged manifest has no `INTERNET` permission and no `networkSecurityConfig`. OkHttp still contributes its startup provider. That is not a cleartext grant.

## Final suites after restoration

| Suite | Result |
|---|---|
| Kotlin `:sdk:testDebugUnitTest --rerun-tasks` | Exit 0. 78 executions, 0 failures, 0 errors. XML `2026-12-12T01:23:16.606Z` through `2026-12-12T01:23:35.299Z` |
| App `:app:testDebugUnitTest` | Exit 0. 6 executions, 0 failures, 0 errors |
| Postman `run-collection.ps1` | Exit 0. 27 requests, 105 assertions, 0 failed. Probes exit 0. `DATABASE_REMOVED` |
| Database `python -m unittest test_database.py` | Exit 0. 13 tests in 8.826 seconds |
| Reporter `python -m unittest test_reporter.py` | Exit 0. 25 tests in 0.311 seconds |

## Manual practice

Persistent training file, from `api-quality-lab`:

```text
python server.py --port 8765 --database data/catalog.sqlite
```

The computer calls `http://127.0.0.1:8765`. The emulator calls `http://10.0.2.2:8765/v1/stories`. Stop the server with Ctrl+C. Start the same command to keep the file. A deleted seed stays deleted.

Fresh file for a repeatable load:

```text
python server.py --port 8765 --database data/practice-once.sqlite
python fixtures/prepare_catalog.py --base-url http://127.0.0.1:8765 --mode mixed
```

Delete `data/practice-once.sqlite` when you are finished with that file. Do not delete a database you meant to keep. `run-collection.ps1` still creates and deletes its own file and does not delete `data/catalog.sqlite`.

Emulator and APK, from the repository root:

```text
adb devices
.\gradlew.bat :app:assembleDebug
adb -s emulator-5554 install -r app\build\outputs\apk\debug\app-debug.apk
adb -s emulator-5554 shell am start -n com.mobilesdkqualitylab.demo/.MainActivity
```

In the app, choose Training API and tap Load Stories. Choose Unauthorized token to see Error. An empty catalog is a successful Empty state, not Error.

Delay and malformed fixtures, only while you are looking at those targets:

```text
python fixtures/loopback_catalog_fixture.py --port 8767 --mode delay --delay-seconds 3.2
python fixtures/loopback_catalog_fixture.py --port 8768 --mode malformed
```

Stop those two processes yourself when you are done. They listen on `127.0.0.1` only.

Logs:

```text
adb -s emulator-5554 logcat -s SDKQualityLab:I
```

`python app/verify_catalog.py` repeats the scripted hierarchy run. If port 8765, 8766, 8767, or 8768 is already taken, it stops and does not kill the existing process.

## Independent acceptance

This section is the reader-token run. The emulator had stopped answering `adb shell` after a pile of stuck `dumpsys package` clients. Those clients were stopped. The guest stayed offline, so the same `Pixel_7` virtual device was shut down from its console and started again with `-no-snapshot-load`. That command does not wipe userdata. After the cold boot, `adb devices` showed `emulator-5554` as `device`, `sys.boot_completed` was `1`, boot animation was `stopped`, API was 37, and ABI was `x86_64`.

`verify_catalog.py` then exited 0 at `2026-12-12T20:24:56.321Z`. Install printed `Success`.

| Case | Observed on the reader-token APK |
|---|---|
| AND-004 | `Catalog state: Idle` and `Evaluation timestamp: 1000` |
| AND-006 | Content, count 2, `id=story-active expiresAtMillis=5000` then `id=story-open expiresAtMillis=null`. Raw body still had four stories |
| AND-014 | After PATCH, `expiresAtMillis=8000` then `story-open` null |
| AND-007 | Empty, `No stories are available.`, count 0, raw `{"stories":[]}` |
| AND-008 | Empty, rows `''`. Raw body had only the two expired rows |
| AND-009 | Error, `The catalog could not be loaded.`, rows `''` |
| AND-010 | Error for the closed port |
| AND-011 | Error for the malformed fixture |
| AND-012 | Content with `story-active` 5000 and `story-open` null |
| AND-005 | Hierarchy reported Loading. The smoke line was `PASS AND-001`. A later dump in the same step already said Content. The saved screenshot shows Content and `story-delayed`, not Loading |
| AND-013 | One log line, `catalog load started target=delayed`. `catalog load skipped` was 0. The second tap hit a disabled button. That is not a direct call to `CatalogLoadGate.tryAcquire`. The gate test is the JVM test |

The training log included `GET /v1/stories 200` and `GET /v1/stories 401`. It does not print the bearer token. The debug app sends `training-reader-token` for the training target and `training-not-a-token` for the unauthorized target. Fixture lines were three `FIXTURE GET /v1/stories` records. The script printed `OWNED_PROCESSES_STOPPED`.

The screenshot file written by the script is `docs/verification/day-016-and-005-loading.png`. Its pixels show Content and `id=story-delayed expiresAtMillis=5000`. The Loading evidence is the hierarchy line.

### Mapper mutation on the corrected source

`CatalogMapping.kt` before the edit: SHA-256 `fe96914db5d11be4a79e6ae00fc1d252fa5542edb4af9724a26887269fafadde`, 1546 bytes. The Failure branch was changed to `CatalogUiState.Empty`. The tests were not edited.

`:app:testDebugUnitTest` reported `6 tests completed, 1 failed`, exit 1. XML timestamp `2026-12-12T20:27:31.824Z`. `failureIsErrorNotEmpty` failed with `expected:<Error(message=The catalog could not be loaded.)> but was:<Empty>`.

The mutated APK was installed. An unauthorized load showed `Catalog state: Empty` and `No stories are available.`

The original bytes were written back in a `finally` block. `RESTORED_MATCH True`. The same SHA-256 matched. The rebuilt APK was installed. An unauthorized load showed Error, message `The catalog could not be loaded.`, rows `''`, and the server logged `GET /v1/stories 401`. A following mixed load showed `id=story-active expiresAtMillis=5000` and `id=story-open expiresAtMillis=null`, and the server logged `GET /v1/stories 200`. That server was stopped.

### Release isolation

`:app:compileReleaseKotlin` succeeded. The release class files do not contain `training-reader-token`, `10.0.2.2`, `CatalogTarget`, or `8765`. After the catalog strings were moved to the debug resources, packaged release resources contain `activity_main.xml`, `ic_lab.xml`, and `values.xml` only. They do not contain the catalog labels. The release merged manifest has no `INTERNET` permission and no `networkSecurityConfig`. Mapping types with no URL and no token remain in the main source set, so a release compile still contains `CatalogUiState` and `CatalogMapping`. Omitting `INTERNET` is not the same fact as omitting those types. The release activity shows `This build does not load a catalog.`

### Suites for this acceptance

| Suite | Result |
|---|---|
| Kotlin `:sdk:testDebugUnitTest --rerun-tasks` | Exit 0. 78 executions, 0 failures, 0 errors. XML from `2026-12-12T20:06:02.222Z` |
| App `:app:testDebugUnitTest --rerun-tasks` before the mutation | Exit 0. 6 executions, 0 failures, 0 errors. XML `2026-12-12T20:07:58.994Z` through `2026-12-12T20:07:59.037Z` |
| App `:app:testDebugUnitTest` after the mapper bytes were restored | Exit 0. 6 executions, 0 failures, 0 errors. XML `2026-12-12T20:30:56.991Z` through `2026-12-12T20:30:57.064Z` |
| Postman `run-collection.ps1` | Exit 0. 27 requests, 105 assertions, 0 failed. Probes exit 0. `DATABASE_REMOVED` |
| Database `python -m unittest` | Exit 0. 13 tests in 7.560 seconds |
| Reporter `python -m unittest` | Exit 0. 25 tests in 0.084 seconds |

The public endpoint-and-client constructor and `newClient` stay public. Timeouts stay 5 seconds for connect, read, and write, and 10 seconds for the call. ADR-006 stays open. This is not a one-request contract.

## Limits

Rotation, process death, and cancelling an in-flight OkHttp call are not verified. API 24 and a physical device were not run. The release APK was not installed on a device. ADR-006 stays open. The Android release gate and public publishing stay unapproved. No license was accepted. The first device run in this file used the editor token. The acceptance run above is the reader-token evidence.
