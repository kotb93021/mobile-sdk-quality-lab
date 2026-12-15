# REQ-011 Android instrumentation

The debug host can be checked on a device by AndroidJUnitRunner. These checks are not JVM tests and they are not the ADB scripts. A compiled test APK is not a device result.

## What each kind of check is

| Check | Where it runs | What it can show |
|---|---|---|
| Local JVM test | The development machine, no device | A function result. It does not draw the screen and it does not decode video |
| Instrumented test | The device, inside the app process, started by AndroidJUnitRunner | The activity, the views, and, when the test uses the real player or the real HTTP client, that behavior |
| Espresso UI test | The same instrumented process, through Espresso matchers | A click or a text check when the main looper can become idle |
| ADB verification | A host script using adb | A log or a hierarchy dump. It is not AndroidJUnitRunner |
| External integration | A host process such as the training API or the media fixture | The other side of a request. The device test does not replace that process |

Test dependencies use `androidTestImplementation`. They are not part of the release application.

## Host screen

The first screen shows Catalog state Idle, Operation none, Smoke check NOT RUN, Build Variant debug, and Application `com.mobilesdkqualitylab.demo 0.1.0 (1)`.

The smoke button replaces the smoke text with the three expiry lines and `Aggregate: PASS`. A second press still shows each case once. The lines are:

- `PASS AND-001 expected=false actual=false currentTime=999 expiryTime=1000`
- `PASS AND-002 expected=true actual=true currentTime=1000 expiryTime=1000`
- `PASS AND-003 expected=true actual=true currentTime=1001 expiryTime=1000`

## Catalog

A successful training load shows evaluation timestamp 1000, two stories, `story-001` with expiry 5000, then `story-002` with expiry null. That order is the seed order. A successful empty result shows Empty and `No stories are available.` It does not show Error.

A failed load shows Error and `The catalog could not be loaded.` It does not show Empty and it does not show story rows. A view that merely exists does not prove which of those states is showing.

A later successful load replaces an error with the new rows. Recreating the activity keeps the rows already on screen. Recreating during a load keeps that same operation, and the result is published once. Cancelling a load drops a result that arrives afterwards. The screen returns to Idle and does not show the late rows.

A test that injects `CatalogUiState` does not use HTTP. A test that leaves that hook null uses the debug HTTP client.

## Playback

Preparation of the local synthetic file reaches READY, stays paused, reports duration 12000 ms, error none, and a position within 750 ms of 0. Play then shows Playing true, Engine playing true, and First frame yes. Pause then shows Playing false and Engine playing false, and the position stays within 400 ms across a short wait. The position after that play is at least 200 ms.

Seek to 2 seconds lands within 750 ms of 2000 and stays paused.

Recreating the activity restores the paused position within 750 ms and uses a new player id. That recreation is a configuration change. It is not process death. The existing process-death script remains the process-death check.

A file that is not a video shows an error containing PARSING and Playing false. Choosing the valid file afterwards shows Error none, READY, and duration 12000 ms.

## Not claimed

This requirement does not accept an Android release. It does not cover API 24, a physical device, ARM64, or a long-session memory profile. Android Test Orchestrator is not required by this requirement.
