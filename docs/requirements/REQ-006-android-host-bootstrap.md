# REQ-006 — Android host bootstrap

Status: exercised on one emulator. Not an Android release requirement.

The host is a debug Android application. It gives the existing SDK a visible place to run. It does not add networking, authentication, caching, playback, or lifecycle restoration.

## REQ-006.1 Build

The `:app` module builds a debug APK with the toolchain already used by `:sdk`: Android Gradle Plugin 9.5.3, compileSdk 36, and Java 21 bytecode. The SDK module's bytecode target is unchanged.

## REQ-006.2 Launch

The manifest declares one launcher activity. After install, that activity opens and stays visible.

## REQ-006.3 Identity on screen

The activity shows:

- the application name, Mobile SDK Quality Lab
- the runtime Android API level from `Build.VERSION.SDK_INT`
- the configured build variant
- the application id, version name, and version code

## REQ-006.4 Smoke check

A button labeled `Run SDK Smoke Check` calls `com.mobilesdkqualitylab.sdk.isExpired`. The app does not contain a second copy of the comparison.

Before the button is pressed, the result area says `Smoke check: NOT RUN`.

Each press replaces the result area. It does not append another copy of the cases.

| Case | currentTime | expiryTime | Expected `isExpired` |
|---|---:|---:|---|
| AND-001 | 999 | 1000 | false |
| AND-002 | 1000 | 1000 | true |
| AND-003 | 1001 | 1000 | true |

The expected values are case data. They are not computed by reimplementing `>=` in the expected field. The screen shows the case id, expected value, actual value, and PASS or FAIL. PASS is written only when the returned Boolean equals the case's expected Boolean. Any other comparison result is FAIL, and the aggregate is FAIL when any line is not PASS. A thrown `Exception` is shown as FAIL. That handler does not claim to render every fatal runtime failure, including an `Error`, as FAIL.

## REQ-006.5 Out of scope

This requirement does not accept a device release, a physical phone, API 24, a release build, an independently consumed AAR, or any network call.
