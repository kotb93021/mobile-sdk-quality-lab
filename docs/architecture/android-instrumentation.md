# Android instrumentation

The debug app is the process under test. AndroidJUnitRunner starts the tests in `app/src/androidTest`. The test package is `com.mobilesdkqualitylab.demo.test`. The application id is `com.mobilesdkqualitylab.demo`.

## Dependencies

These are `androidTestImplementation` only. Pinned stable versions from the AndroidX Test release list:

- `androidx.test:runner:1.7.0`
- `androidx.test:core:1.7.0`
- `androidx.test.ext:junit:1.3.0`
- `androidx.test.espresso:espresso-core:3.7.0`

Espresso 3.6.1 was tried first. On this API 37 image every Espresso call failed with `NoSuchMethodException: android.hardware.input.InputManager.getInstance`. Espresso 3.7.0 uses `getSystemService` instead of that removed method. Production dependencies were not upgraded. Media3 stays 1.11.1.

`androidTestImplementation` is not on the release compile classpath. The release manifest check is recorded in the Day 020 verification note.

## Runner

`testInstrumentationRunner` is `androidx.test.runner.AndroidJUnitRunner`. The Gradle task is `:app:connectedDebugAndroidTest`. The host sets `ANDROID_SERIAL=emulator-5554` so another connected device is not a target.

## Two ways to touch the screen

Catalog and smoke tests use Espresso `onView`, `click`, `scrollTo`, and `matches`. The catalog load runs on the ViewModel executor. The test does not register an idling resource for that load. A resource that stayed busy until the load finished would also block the Cancel button. The test polls the state text until a deadline. A latch inside an injected load is released by the test thread, not by marking the whole app busy.

Playback tests do not use Espresso and do not use `ActivityScenario.onActivity`. Both wait until the main looper has no messages. After prepare, this player keeps a `Choreographer` frame callback queued. On this emulator those waits ran for 60 seconds and then threw `AppNotIdleException`, or they did not return at all. The playback test starts `PlaybackActivity` from the app context, keeps the resumed instance from a lifecycle callback, and posts the read or the click with `runOnUiThread`. The click is `performClick` on the production button. `Activity.recreate` is the configuration change. It is not `am kill`.

The activity is not exported. Starting it from the app context in the same process is allowed. Another app still cannot start it.

## Injected catalog loads

`CatalogLoadOverride` lives in the debug source set. It is null unless a test sets it. A null hook uses `StoriesSDK` and the debug HTTP client. The release source set does not contain the hook. Tests clear it in `@After`.

INS-004 and INS-006 leave the hook null. INS-004 needs the training server on port 8765. INS-006 uses the unavailable target, which is a closed port, so the failure is a real connection failure through `mapLoadResult`.

## Orchestrator

Android Test Orchestrator was not added. The suite already isolates activity, override, and player by closing them in each test. No shared-state failure across the passing runs required a new process per test. Orchestrator remains a later option if a later run shows pollution that in-process cleanup does not catch.

## Reports

Connected-test XML has a `testsuites` root. The JVM parser requires `testsuite` and reports that file as malformed. `parse_instrumentation_report` reads the connected file and `aggregate_current_junit` ignores a suite id that starts with `android-instrumentation`. A passing XML file is not stored as the current count. The parser reads whatever file it is given.
