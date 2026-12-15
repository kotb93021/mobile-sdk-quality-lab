# Day 017 verification — lifecycle and concurrency

Accepted Stage A commit: `897edac8af722b856523ccd756c0bf3affdae206`. Stage B is not committed. SDK production behavior, including timeouts and ADR-006, was not changed. The reader-token rule was not weakened.

Counts below are separate.

## Dependencies

Direct pins: `androidx.activity:activity:1.9.3`, `androidx.lifecycle:lifecycle-viewmodel-savedstate:2.8.7`, `androidx.lifecycle:lifecycle-livedata:2.8.7`. `dependencyInsight` resolved the lifecycle artifacts at 2.8.7. Activity 1.9.3 requested lifecycle 2.6.1; the direct pin selected 2.8.7. Lifecycle pulls some `*-ktx` jars. The app code does not use coroutines. `mockwebserver3:5.4.0` is test-only. No SDK license was accepted and the Android Gradle Plugin was not upgraded.

The release merged manifest still has no `INTERNET` permission and no `networkSecurityConfig`.

## App JVM tests

After the generation check was restored, `:app:testDebugUnitTest` was 20 executions, 0 failures, 0 errors. XML timestamps `2026-12-12T20:54:05.223Z` through `2026-12-12T20:54:05.747Z`.

The 20 executions are 12 coordinator tests, 2 owned-call tests, 4 mapping tests, 1 gate test, and 1 authorization test. They do not prove an activity was recreated.

## Device

Emulator `emulator-5554`, API 37, ABI x86_64. During this day the guest stopped answering `adb shell`. It was shut down from the emulator console and started again with `-avd Pixel_7 -no-snapshot-load`. That is not a wipe. After boot, `sys.boot_completed` was 1 and the boot animation was stopped. Rotation before the script was accelerometer `1`, user rotation `0`. The script restored those values. The final line was `ROTATION_RESTORED 1 0`.

`verify_lifecycle.py` exited 0 at `2026-12-12T20:49:55.697Z`. Install printed `Success`. Landscape hierarchy dumps omit catalog rows that sit below the fold, so the script scrolls before reading them.

| Case | Observed |
|---|---|
| AND-015 | Content rows `story-active` 5000 and `story-open` null, operation 1, pid `8533`, owner `185143538`. After rotation a second activity id `188552705` appeared. Owner and operation stayed. Load-start count stayed 1 |
| AND-016 | Loading and operation 1 were seen. After rotation the hierarchy was already Content, operation stayed 1, activity ids `133886928` and `87282955`, one owner, one start |
| AND-017 | Pid stayed `8938`. Operation stayed 1. One start. The return dump was Content |
| AND-018 | Activity ids `133886928`, `5251068`, `138000986`, `131653662`. One start. Operation stayed 1 |
| AND-019 | The scripted dropdown tap did not change the target, and the delayed row was drawn. A follow-up opened the spinner while Loading. Log at `22:51:53`: `catalog target changed` to `unauthorized`, then `catalog result dropped generation=1`. The hierarchy was Idle and stayed Idle with empty rows. The fixture still printed `FIXTURE GET` |
| AND-020 | After Cancel load: Idle, `Operation: none`, rows `''`, and still Idle after the wait. The fixture log did not contain `FIXTURE_CLIENT_CLOSED` |
| AND-021 | `catalog owner closed` count 1. Pid was still `9611` right after Back. The next launch was Idle with operation none |
| AND-022 | Content showed 5000, pid `9792`. After Home and `am kill`, pid was empty. The catalog was patched to 8000. `am start` said the current task was brought to the front. New pid `9908`. Log: `requested=true`, then a new load. Rows showed 8000 |
| AND-023 | After force-stop, Idle, operation none, `requested=false`. This is not the AND-022 result |
| AND-024 | Unauthorized load was Error. The next mixed load was Content with `story-active` 5000 and `story-open` null |

Owned servers were stopped. The script printed `OWNED_PROCESSES_STOPPED`.

## Controlled mutation

`CatalogLoadCoordinator.kt` before the edit: SHA-256 `6d2c24ef47f9440b86c4e2384fc9129755c3932180aad3e96dc882ce5aaeab61`, 2705 bytes. The condition `closed || loadingGeneration != generation` was reduced to `closed` only. The tests were not edited.

`:app:testDebugUnitTest` reported 20 tests completed, 4 failed, exit 1. The failed tests were `lateResultAfterCancelIsIgnored` (line 73), `olderSuccessCannotReplaceANewerSuccess` (line 85), `olderFailureCannotReplaceNewerContent` (line 96), and `changingTargetInvalidatesThePreviousGeneration` (line 108). Each failure was `assertFalse` on `publishResult` for an obsolete generation, so the mutated coordinator accepted that result. The other 16 tests passed. This was not an infrastructure failure.

The original bytes were written back in `finally`. `RESTORED_MATCH True`. The same SHA-256 matched. The restored unit tests were the 20 executions above. The corrected debug APK was installed again and `adb install -r` printed `Success`.

## Final suites

| Suite | Result |
|---|---|
| Kotlin `:sdk:testDebugUnitTest --rerun-tasks` | Exit 0. 78 executions, 0 failures, 0 errors. XML `2026-12-12T20:55:15.921Z` through `2026-12-12T20:55:30.824Z` |
| App `:app:testDebugUnitTest` after restore | Exit 0. 20 executions, 0 failures |
| Database `python -m unittest` | Exit 0. 13 tests in 7.461 seconds |
| Reporter `python -m unittest` | Exit 0. 25 tests in 0.065 seconds |
| Postman `run-collection.ps1` | Exit 0. 27 requests, 105 assertions, 0 failed. Probes exit 0. `DATABASE_REMOVED` |

## Limits

JVM tests do not prove lifecycle behavior. One API 37 emulator is not API 24 and not a physical device. No memory profiler was run. Repeated rotation is not a leak finding. Cancelling the client is not proof the server stopped. ADR-006 stays open. The Android release gate and public publishing stay unapproved. The release APK was not installed. No license was accepted.

## Independent acceptance

The sections above are the original Day 017 run. This section is a later run of the same scenarios after a hold fixture was added. The historical rows are unchanged.

The hold fixture accepts `GET /v1/stories` and does not send the body until `GET /v1/release`. The debug catalog client uses a 60 second read timeout and a 75 second call timeout so that hold can outlast a configuration change. `HttpStorySource.newClient()` defaults stay 5 seconds and 10 seconds. ADR-006 stays open.

`verify_lifecycle.py` exited 0. Rotation before the script was accelerometer `1`, user rotation `0`, and the script printed `ROTATION_RESTORED 1 0`. Install printed `Success`.

| Case | Observed |
|---|---|
| AND-016 | `FIXTURE_HELD` before rotation. After rotation the hierarchy was still `Catalog state: Loading`, operation stayed `Operation: 1`, activity ids were `133886928` then `17457614`, owner stayed `185143538`, and load-start count stayed 1. After release the hierarchy was Content with `story-delayed` 5000, and the start count stayed 1 |
| AND-017 | Pid stayed `12570`. State stayed Loading. Operation stayed 1. One owner and one start |
| AND-018 | State stayed Loading across three rotations. Activity ids `133886928`, `17457614`, `194329266`, `161867759`. Operation stayed 1. One start |
| AND-019 | While `FIXTURE_HELD`, the spinner changed to unauthorized. Log: `catalog call cancel reason=target ... bound=true callCanceled=true`, then `catalog target changed ... target=unauthorized`, then `catalog result dropped generation=1`. Hierarchy stayed Idle with rows `''` after release |
| AND-020 | Log: `reason=cancel ... bound=true callCanceled=true`, then `catalog result dropped generation=1`. Hierarchy stayed Idle with rows `''`. `AND-020-FIXTURE-CLOSED 0`. The fixture log has no `FIXTURE_CLIENT_CLOSED`. The server still wrote the story response after release. Call cancellation and the dropped result were observed. Server-side connection termination was not |
| AND-021 | After Back, pid stayed `13417`. Log: `reason=closed ... bound=true callCanceled=true` and `catalog owner closed id=185143538`. The next launch was Idle with operation none. Owner closure did not require the process to exit |
| AND-022 | Content rows showed 5000, pid `13575`. After Home and `am kill`, pid was empty. The catalog was patched to 8000. `am start` said the current task was brought to the front. New pid `13687`. Log: `requested=true` and a new load. Rows showed 8000 and did not show 5000. This was not force-stop |
| AND-023 | After force-stop, Idle, operation none, `requested=false` |

The generation mutation was repeated on the restored file. SHA-256 before the edit was `6d2c24ef47f9440b86c4e2384fc9129755c3932180aad3e96dc882ce5aaeab61`, 2705 bytes. The condition was reduced to `closed` only. The suite was not edited. Predicted failures were the four obsolete-result tests. `:app:testDebugUnitTest` reported 20 tests completed, 4 failed, exit 1. Failures: `lateResultAfterCancelIsIgnored` line 73, `olderSuccessCannotReplaceANewerSuccess` line 85, `olderFailureCannotReplaceNewerContent` line 96, `changingTargetInvalidatesThePreviousGeneration` line 108. Each XML failure was `java.lang.AssertionError` from `assertFalse`. The other 16 tests passed. `finally` wrote the original bytes. `RESTORED_MATCH True`. The same SHA-256 matched.

After that restore, `:app:testDebugUnitTest --rerun-tasks` was 20 executions, 0 failures. XML timestamps `2026-12-12T21:31:12.885Z` through `2026-12-12T21:31:13.323Z`. `:sdk:testDebugUnitTest --rerun-tasks` was 78 executions, 0 failures. XML timestamps `2026-12-12T21:31:10.950Z` through `2026-12-12T21:31:26.294Z`. Database tests: 13 in 8.109 seconds, OK. Reporter tests: 25 in 0.068 seconds, OK. Postman: 27 requests, 105 assertions, 0 failed, probes exit 0, `DATABASE_REMOVED`. `adb install -r` of the rebuilt debug APK printed `Success`. The release merged manifest has no `INTERNET` permission and no `networkSecurityConfig`.

Code review does not show the ViewModel retaining an activity or a view. That review is not a memory-leak measurement. The owned executor is shut down in `onCleared`. A result posted after close is dropped because the generation changed. A queued task that already passed the generation check before close is not a case this run measured. No profiler was added.
