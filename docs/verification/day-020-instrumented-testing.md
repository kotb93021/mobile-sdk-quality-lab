# Day 020 — Instrumented testing

Date: 14 December 2026.

Stage A is commit `89cf533b6e487c45aa17b15dde9d8f86b94b3034`. These notes are the uncommitted Stage B device runs. A compiled test APK is not a pass. Installation is not a pass.

## Device

`adb devices` showed `emulator-5554` as the only online device. `getprop ro.build.version.sdk` was 37. `ro.build.version.release` was 17. `ro.product.cpu.abi` was `x86_64`. `ro.boot.qemu.avd_name` was `Pixel_7`. `sys.boot_completed` was 1. No image was installed and no data was wiped.

The application id is `com.mobilesdkqualitylab.demo`. The test package is `com.mobilesdkqualitylab.demo.test`. The runner is `androidx.test.runner.AndroidJUnitRunner`. Gradle was `:app:connectedDebugAndroidTest` with `ANDROID_SERIAL=emulator-5554`. The host script `app/run_instrumented.py` starts one training API on `127.0.0.1:8765` with a new database and stops that process.

## Dependency failure, then idle failure

The first completed suite used Espresso 3.6.1. XML timestamp `2026-12-14T00:01:51`. 16 tests, 16 failures, 0 errors, 0 skipped. Gradle failed in 9m 27s. Exit 1. Every host failure was `NoSuchMethodException: android.hardware.input.InputManager.getInstance`. That method is gone on this image. It is a test-library failure, not a catalog failure.

Espresso was then pinned at 3.7.0, with runner 1.7.0, core 1.7.0, and ext junit 1.3.0. Those are the stable versions on the AndroidX Test release page. Production dependencies were not changed.

The next completed suite, timestamp `2026-12-14T00:22:40`, was 16 tests, 6 failures. Exit 1. Gradle 19m 58s. Host: 10 passed. INS-004 failed because the rows were `story-001` and `story-002`, which is the training seed. The test had expected different ids. The assertion was corrected to the seed. Playback: 5 failures. The message was `AppNotIdleException` after about 60 seconds. The idle condition that failed was `MAIN_LOOPER_HAS_IDLED` with a `Choreographer` frame callback. Two later attempts that used `ActivityScenario.onActivity` or `ActivityScenario.launch` did not finish, because those calls also wait for an empty looper. Those processes were stopped. They produced no XML. Stopping them is not a product failure and it is not a pass.

INS-015 then failed once, timestamp `2026-12-14T00:51:57`. 16 tests, 1 failure. The other 15 passed. The failure was `main thread did not run the playback read` at the broken-file click, after a 3 second bound, while that click listener was still inside Media3. The bound was raised to 15 seconds. That run is kept. It is not discarded because later runs passed.

## Three completed passes

| Run | XML timestamp | Host time | Playback time | Gradle | Exit | Result |
|---|---|---|---|---|---|---|
| 1 | `2026-12-14T00:59:26` | 259.738 s | 114.942 s | 6m 49s | 0 | 16 passed, 0 failed, 0 errors, 0 skipped |
| 2 | `2026-12-14T01:06:54` | 281.308 s | 115.946 s | 7m 8s | 0 | 16 passed, 0 failed, 0 errors, 0 skipped |
| 3 | `2026-12-14T01:13:51` | 269.939 s | 109.826 s | 6m 52s | 0 | 16 passed, 0 failed, 0 errors, 0 skipped |

Three passes do not prove a zero flake rate. The earlier completed failures are still part of the record.

Latest individual times, from the third pass:

| Case | Seconds | Result |
|---|---|---|
| INS-001 | 23.179 | passed |
| INS-002 | 27.547 | passed |
| INS-003 | 24.056 | passed |
| INS-004 | 22.220 | passed, real HTTP |
| INS-005 | 26.703 | passed, injected, not HTTP |
| INS-006 | 26.909 | passed, real connection failure |
| Presence-only | 22.416 | passed |
| INS-007 | 25.554 | passed, injected, not HTTP |
| INS-008 | 20.191 | passed, configuration change, not process death |
| INS-009 | 25.904 | passed, injected, not HTTP |
| INS-010 | 25.260 | passed, injected, not HTTP |
| INS-011 | 18.207 | passed, real Media3 |
| INS-012 | 23.141 | passed, real Media3 |
| INS-013 | 19.261 | passed, real Media3 |
| INS-014 | 23.888 | passed, `Activity.recreate`, not process death |
| INS-015 | 25.329 | passed, real Media3 |

The Gradle HTML report is `app/build/reports/androidTests/connected/debug/index.html`. The XML is `app/build/outputs/androidTest-results/connected/debug/`. Both are generated and ignored.

## Simulated mapping defect

`CatalogMapping.kt` before the edit hashed to `fe96914db5d11be4a79e6ae00fc1d252fa5542edb4af9724a26887269fafadde`, 1546 bytes, and the Failure line occurred once. The Failure branch was changed to `CatalogUiState.Empty`. The mutant hashed to `8eccb9d8573f87edc8b643f8ba1ee84c20e1c77f64a16e4f3e1ade3b95f28297`.

The unchanged tests were `ins006FailureIsErrorNotEmpty` and `catalogStateViewIsPresentEvenWhenTheMessageIsWrong`. XML timestamp `2026-12-14T01:16:11`. 2 tests, 1 failure, 0 errors. Gradle failed in 1m 36s. Exit 1. INS-006 failed with `condition not met` at `HostInstrumentationTest.kt:94` after 49.129 s. That is an assertion failure on the device. The presence-only test passed in 26.869 s. A check that the state view is on screen does not see Error drawn as Empty.

The original bytes were written back. `RESTORED_MATCH True` and the hash matched the 1546-byte file. The same two tests then passed. XML timestamp `2026-12-14T01:17:28`. 2 tests, 0 failures, Gradle 1m 17s, exit 0. This defect was inserted for the experiment. It is not a product defect.

## How to run it again

1. `adb devices` must show `emulator-5554` as `device`, and `adb -s emulator-5554 shell getprop sys.boot_completed` must print `1`. Do not install an image and do not wipe data.
2. Port 8765 must be closed. The script refuses to start if it is open, and it does not stop a process it did not start.
3. `python app/run_instrumented.py` sets `ANDROID_SERIAL=emulator-5554`, starts `server.py --port 8765` with a new database, turns window and transition animation scales to 0, runs `:app:connectedDebugAndroidTest`, restores those scales to 1, and stops that server.
4. One class: `gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.mobilesdkqualitylab.demo.PlaybackInstrumentationTest` with `ANDROID_SERIAL=emulator-5554`. One method adds `#ins011PrepareIsPausedWithTheLocalDuration` after the class name.
5. INS-004 is the test that needs the training server. The other host tests do not.
6. Read `app/build/outputs/androidTest-results/connected/debug/` for the XML from that run. An older XML is not the current result.
7. Cleanup is the script's `finally` block. Do not delete an unrelated database or uninstall an unrelated package.

## Final regression

Commands after the mapping file was restored:

- `:sdk:testDebugUnitTest`, `:app:testDebugUnitTest`, and `:sdk-media:testDebugUnitTest` with `--rerun-tasks` finished in the same Gradle build as `:app:assembleRelease`. Build successful in 58s. SDK 78 tests, 0 failures, timestamps `2026-12-14T01:18:37.032Z` through `2026-12-14T01:18:55.497Z`. App 20 tests, 0 failures. Playback 36 tests, 0 failures.
- `python -m unittest test_database.py`: 13 tests, OK, 7.108s.
- `python -m unittest test_media_fixture.py`: 9 tests, OK, 6.333s.
- `python -m unittest test_reporter.py`: 26 tests, OK, 0.054s. The extra test is the instrumentation XML parser. The previous 25 still pass.
- `run-collection.ps1`: 27 requests, 105 assertions, 0 failed. `COLLECTION_EXIT 0`, `PROBE_EXIT 0`, the server process was stopped, and that database was removed.
- `python app/run_instrumented.py` again: XML timestamp `2026-12-14T01:29:40`. 16 tests, 0 failures, 0 errors, 0 skipped. Host 264.038 s. Playback 125.250 s. Gradle 6m 59s. Exit 0. This is a fourth full pass of the corrected suite. It does not erase the earlier failures.

The release manifest has no `INTERNET`, no `PlaybackActivity`, no Media3, and no network-security entry. The release dex has no Espresso type and no AndroidJUnitRunner string. The debug dex contains the text `Espresso.class` next to a lifecycle observer name and does not contain the Espresso type descriptor. The test APK dex contains Espresso and `InputManagerEventInjectionStrategy`. Release APK size was 2,389,269 bytes. Debug APK size was 9,155,579 bytes. Test APK size was 626,889 bytes.

`CatalogMapping.kt` is not in the working-tree diff. ADR-006 status is Open. The publication gate and the Android release gate stay unpassed.

After that connected run, `pm list packages` for this application id was empty. The Gradle task had removed the APKs it installed. `aapt dump badging` on the debug APK reported `com.mobilesdkqualitylab.demo`, versionName `0.1.0`, versionCode `1`. `adb install -r` of that APK printed Success. The test package `com.mobilesdkqualitylab.demo.test` was not installed afterward. Port 8765 was in `TIME_WAIT`, not listening. Window animation scale was `1`.

## Acceptance re-check, later on 14 December 2026

The completion latch was checked against the raw Media3 player, not only the screen. Session `1fc8aaec-77a7-4bec-9e93-56cba2112ed7`, file duration 12000. At the latch the raw state was 3 (READY), `isPlaying` was true, `playWhenReady` was true, position was 12758, and buffered was 12000. About 10 ms after `playWhenReady` was cleared, the raw state was still 3, `isPlaying` was false, and the position was 12758. Later samples stayed state 3 and not playing, with the engine position held near 12766. The screen said ENDED and Position 12000 ms because the snapshot clamps the reported position and forces the two playing flags off. One `playback ended` line and one `PLAYBACK_COMPLETED` line were logged. Play again did not seek to 0 and did not emit a second completion. About two seconds later Media3 itself reported state 4 while still not playing, with the engine position held at 12887. Clearing `playWhenReady` stops further playback. A snapshot that says ENDED does not prove Media3 has entered STATE_ENDED. The temporary log lines were removed. `StoryPlayer.kt` matches the committed source. The 20 second verification budget was not changed. No production correction was required.

The lifecycle script's earlier exit 1 was reproduced before the waits were changed. After Back, pid `7137` stayed, the launcher was resumed, and `catalog owner closed` was absent at 1 second. After Home and `am kill` at 1 second, pid `7341` stayed even though the launcher was resumed. `am start` brought the same task forward. The same pid and the same activity record returned, the rows still showed 5000, and `requested=true` was absent. That run did not kill the process, so it is not a failed restoration.

A later sample explained both misses. After Home the launcher was resumed within 1 second, but `oom_score_adj` stayed 0 until about 5 seconds and was then 700. `am kill` at that point removed the pid. After Back, the owner-closed log was absent at 1, 2, 3, and 4 seconds and present at 5 seconds, while the pid stayed. A repeat with the longer waits saw `catalog owner closed` and `reason=closed` on pid `8121`, then `am kill` at adj 700 cleared pid `8357`. The restored process was pid `8574`. The start message said the current task was brought to the front. The rows were `expiresAtMillis=8000` and did not show 5000. `requested=true` was logged. This was not force-stop.

The full lifecycle script still stops during the landscape step on this emulator. UI Automator omits `catalog_state` until the scroll moves, one dump took 25.5 seconds, and the rotation budget expired while `MainActivity` was still focused. One pass did read `Catalog state: Content` after rotation before the rows view was missing from the next dump. That limit is the landscape hierarchy, not the Back or `am kill` result.

The Failure-to-Empty mutation was repeated. The file was 1546 bytes, SHA-256 `fe96914db5d11be4a79e6ae00fc1d252fa5542edb4af9724a26887269fafadde`, with one Failure line. The mutant was 1523 bytes, SHA-256 `8eccb9d8573f87edc8b643f8ba1ee84c20e1c77f64a16e4f3e1ade3b95f28297`. The filtered device run exited 1 in 2m 21s. Logcat: `catalogStateViewIsPresentEvenWhenTheMessageIsWrong` finished with no failure line. `ins006FailureIsErrorNotEmpty` failed with `AssertionError: condition not met; last=none` at `HostInstrumentationTest.kt:94`. `last=none` is the wait helper's initial text when the probe returns false without throwing. It is not the screen text. The original bytes were written back before the next run. `RESTORED_MATCH True`. The same two tests then finished with `run finished: 2 tests, 0 failed, 0 ignored` at 04:35:23. `RESTORED_EXIT 0`. Gradle 2m 30s.

The next full suite, started at 04:36:52 as 16 tests, did not finish. INS-004 passed. The presence-only test passed. INS-010 then failed at `HostInstrumentationTest.kt:174` with `AssertionError` from `release.await(8, SECONDS)` on the catalog executor. The HTML report says the instrumentation process crashed. Gradle failed in 3m. Exit 1. That 8 second wait started when the load started, and the test still had to see Loading and click Cancel. On this slow run those UI steps took longer than 8 seconds, so the worker failed before the test released it. An assertion on that worker is not a catalog failure, and it aborts the rest of the suite. The worker wait is now 20 seconds and a timeout returns an error state instead of throwing. The test thread still checks Idle and empty rows. Local playback was run twice after that. The first exited 1 in 78s. VID-001 passed. The pause wait then failed: `playback_playing did not become 'Playing: false'; last=`. An empty last value means the node was not in the dumps, not that the screen showed the wrong sentence. The second run passed VID-001 through VID-005 and VID-009. VID-009 used `user_rotation` 1, saw a new activity `51124355` with `mode=adopted`, a new player, position 2000 ms, and paused. It then exited 1 because the return to portrait reported `null root node returned by UiTestAutomationBridge`. That is a failed hierarchy dump. It is not a failed pause or rotation assertion. Both runs are kept. The instrumented pause and recreate tests in the same acceptance pass did complete.

Network playback then exited 1 in 135s. VID-013 reached READY with duration 12000 ms and TTFF 4103 ms. The position check passed at 12000 ms. VID-024 recorded one first frame for session `08d9766c-4926-435c-aabb-941a54366749`. VID-016 paused at 2000 ms. VID-015 saw a `206` range response. After `user_rotation` 1, logcat recorded a new activity `6190650` with `mode=adopted` for that same session. The script then stopped: `rotated network not seen; last=missing playback_state`. The 15 second wait never read `playback_state` from the hierarchy. Rotation was restored to 0 and the media server was stopped. VID-014 and VID-017 through VID-027 were not reached. This is the same dump miss as the local portrait return, not a captured wrong playback state.

Catalog verification then exited 1 in 72s. AND-004 read `Catalog state: Idle` and evaluation timestamp 1000. The mixed prepare returned HTTP 200. The next hierarchy read failed eight times with `null root node returned by UiTestAutomationBridge`. No catalog content assertion ran. Owned servers were stopped. A second start exited 1 in 124s because `adb install` did not return within 120 seconds. No test ran. `adb shell` then stopped answering, and the emulator stayed offline after the adb server was restarted. The same virtual device was started again with the existing launch command and without a data wipe. That recovery is an environment restart, not a catalog result. The third catalog run then exited 0 in 169s. AND-004 was Idle at evaluation timestamp 1000. AND-006 showed two rows, `story-active` then `story-open`. AND-014 showed `expiresAtMillis=8000` for `story-active`. Empty and expired catalogs showed the empty message and no rows. Unavailable, unauthorized, and malformed targets showed the error message and no rows. Recovery returned the two available rows. AND-005 saw Loading, then the smoke line `PASS AND-001 expected=false actual=false currentTime=999 expiryTime=1000`. The next dump already said Content, so this run did not show the catalog still loading during the smoke tap. AND-013 started one delayed load and skipped none. Owned servers were stopped. The two earlier exits remain part of the record.

The rerun XML timestamp is `2026-12-14T02:50:35`. 16 tests, 0 failures, 0 errors, 0 skipped. Host 389.101 s. Playback 116.820 s. Gradle 10m 9s. `INSTRUMENT_EXIT 0`. Logcat said `run finished: 16 tests, 0 failed, 0 ignored`. INS-010 finished without a process crash.

JVM counts from the same acceptance build: SDK 78, app 20, playback 36, 0 failures, 0 errors, 0 skipped. Gradle `:sdk:test :app:testDebugUnitTest :sdk-media:test --rerun-tasks` was successful in 45s. Database 13 tests, OK, 7.202s. Media fixture 9 tests, OK, 6.399s. Reporter 27 tests, OK, 2.194s. The added reporter test covers a missing file, malformed XML, zero executions, and inconsistent counts. Postman: 27 requests, 105 assertions, 0 failed. `COLLECTION_EXIT 0`, `PROBE_EXIT 0`, server stopped, database removed. The graphical Postman UI was not used.

## What is not claimed

API 24 was not run. A physical device was not run. ARM64 was not run. Screen sizes other than this emulator were not compared. No long-session memory profile was taken. `Activity.recreate` and `ActivityScenario.recreate` are not process death. The release gate is not passed. Publishing is not approved. ADR-006 stays open.
