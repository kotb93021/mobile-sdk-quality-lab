# Day 015 verification — Android runtime

Baseline commit before these files: `8c6b762c5835951f37baec0e988e02b50ccac9a5`. The host module is uncommitted. SDK production sources were not modified.

## Environment

Observed, not installed or upgraded during this day:

| Tool | Observed value |
|---|---|
| Git | 2.54.0.windows.1 |
| Java and javac | 21.0.10 |
| Gradle wrapper | 9.6.1 |
| Android Gradle Plugin | 9.5.3, library and application plugins |
| Project Kotlin | `kotlin-gradle-plugin` 2.2.10, built into the Android plugin. The Gradle distribution also reports its own Kotlin 2.3.21. That is not the project's compiler pin. |
| compileSdk / minSdk / targetSdk | 36 / 24 / 36 for `:app`. `:sdk` has compileSdk 36 and minSdk 24 and no targetSdk. |
| SDK platforms present | android-35, android-36, android-36.1 |
| Build-tools | 36.0.0 |
| ADB | 1.0.41, version 37.0.0-14910828 |
| Emulator | 36.6.11.0 |
| AVD | Pixel_7. It was not running at the start. `adb devices` was empty, then `emulator-5554` after start. |
| Image | target `android-37.1`, ABI `x86_64`, tag `google_apis_playstore`, directory `google_apis_playstore_ps16k` |
| Boot | `sys.boot_completed` = 1, `init.svc.bootanim` = stopped, `ro.build.version.sdk` = 37, `ro.product.cpu.abi` = x86_64 |

No SDK package was installed. No license was accepted. Emulator data was not wiped.

## Build

`:sdk:testDebugUnitTest` during the first combined build was UP-TO-DATE, so that invocation did not execute the tests again. A later `--rerun-tasks` run did. See the regression table.

`:app:assembleDebug` and `:sdk:assembleDebug` succeeded. The installed APK is the rebuild after the button label was kept in its written case.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `app/build/outputs/apk/debug/app-debug.apk` | 1806909 | `db5d509bed12c5c8af437082a95ad81d7c3b4e9b2c7b59192e1a830011ff311f` |
| `sdk/build/outputs/aar/sdk-debug.aar` | 16870 | `b176f744b66278f87def55564810aea637679535151e914504e6775e00ae23a6` |

`aapt dump badging` on the APK: package `com.mobilesdkqualitylab.demo`, versionName `0.1.0`, versionCode 1, `sdkVersion:'24'`, `targetSdkVersion:'36'`, label `Mobile SDK Quality Lab`, launcher `com.mobilesdkqualitylab.demo.MainActivity`. The APK contains `classes.dex`, `classes2.dex`, `classes3.dex`, `classes4.dex`, and `classes5.dex`.

`debugRuntimeClasspath` shows `project :sdk`. That is a module dependency. The AAR file above was produced by the library build. The app install did not consume that AAR as an external file.

## Install and launch

`adb -s emulator-5554 install` of the debug APK printed `Success`. `pm path` showed a `base.apk` for `com.mobilesdkqualitylab.demo`. `am start -n com.mobilesdkqualitylab.demo/.MainActivity` printed `Starting: Intent`. The process id observed with `pidof` was 5790, the same pid as the Logcat lines.

The UI hierarchy, not only `am start`, showed the activity. Before the tap, `smoke_status` was `Smoke check: NOT RUN`, the API line was `Runtime API Level: 37`, the variant was `debug`, and the application line was `com.mobilesdkqualitylab.demo 0.1.0 (1)`. The button text was `Run SDK Smoke Check`. Content bounds started below the status bar and ended above the navigation bar.

## Smoke results

Two taps on the button center from the hierarchy bounds. Both dumps of `smoke_status` were:

```text
PASS AND-001 expected=false actual=false currentTime=999 expiryTime=1000
PASS AND-002 expected=true actual=true currentTime=1000 expiryTime=1000
PASS AND-003 expected=true actual=true currentTime=1001 expiryTime=1000
Aggregate: PASS
```

The second dump did not repeat the cases. This was a manual diagnostic driven by `adb shell input tap` and checked with `uiautomator dump`. It was not an instrumented test and not an automated assertion library.

Logcat, tag `SDKQualityLab` only:

```text
activity created
smoke execution started
PASS AND-001 expected=false actual=false currentTime=999 expiryTime=1000
PASS AND-002 expected=true actual=true currentTime=1000 expiryTime=1000
PASS AND-003 expected=true actual=true currentTime=1001 expiryTime=1000
aggregate smoke outcome PASS
smoke execution started
PASS AND-001 expected=false actual=false currentTime=999 expiryTime=1000
PASS AND-002 expected=true actual=true currentTime=1000 expiryTime=1000
PASS AND-003 expected=true actual=true currentTime=1001 expiryTime=1000
aggregate smoke outcome PASS
```

Screenshots:

- `docs/verification/day-015-before-smoke.png` shows NOT RUN.
- `docs/verification/day-015-smoke-result.png` shows the three PASS lines.

## Compatibility

| Surface | Evidence |
|---|---|
| Windows JVM unit tests | 78 executions, 0 failures, 0 errors, 0 skipped, exit 0, XML `2026-12-12T00:32:54.688Z` through `2026-12-12T00:33:09.865Z` |
| Emulator API 37, ABI x86_64 | The diagnostic screen above |
| Android API 24 | Allowed by minSdk. Not run. |
| Other API levels the manifest allows | Not run |
| Physical Android device | Not run |
| App consuming a published AAR | Not run. The app used the Gradle project dependency. |
| Release build | Not run |
| Networking on Android | Not configured and not run |

The Android release gate stays unpassed. The reporter still forces `device_run` to `NOT_VERIFIED` for that scope. This smoke does not change that rule.

## Regression after the host was added

| Suite | Result |
|---|---|
| Kotlin `:sdk:testDebugUnitTest --rerun-tasks` | Exit 0. 78, 0 failures, 0 errors, 0 skipped. |
| Postman `run-collection.ps1` | Exit 0. 27 requests, 105 assertions, 0 failed. Probes exit 0. |
| Database `python -m unittest test_database.py` | Exit 0. 13 tests in 7.461 seconds. |
| Reporter `python -m unittest test_reporter.py` | Exit 0. 25 tests in 0.123 seconds. |

These counts stay separate.

## Independent acceptance, 12 December 2026

The emulator was already `emulator-5554`, `sys.boot_completed` 1, boot animation stopped, API 37, ABI x86_64. No wipe. `:app:assembleDebug` was up to date. The APK was 1806909 bytes, SHA-256 `db5d509bed12c5c8af437082a95ad81d7c3b4e9b2c7b59192e1a830011ff311f`. Badging still named package `com.mobilesdkqualitylab.demo`, version `0.1.0` code 1, sdk 24, target 36, launcher `MainActivity`.

`adb install -r` printed `Success`. Before the tap, the hierarchy text was `Smoke check: NOT RUN`, API 37, variant `debug`, application `com.mobilesdkqualitylab.demo 0.1.0 (1)`. Two taps replaced that text with one copy of the three PASS lines and `Aggregate: PASS`. Logcat tag `SDKQualityLab`, pid 8243, showed `activity created` and two executions. This was `uiautomator` plus `input tap`. It was not an instrumented test.

A simulated wrong expected value changed only AND-001's expected Boolean from `false` to `true`. The screen showed `FAIL AND-001 expected=true actual=false` and `Aggregate: FAIL`. AND-002 and AND-003 stayed PASS. The original `MainActivity.kt` bytes were restored, SHA-256 `10aa5760d94c594b770a90e6400c925f3add78135201092061aa965068142445`, 4833 bytes, match true. The rebuilt APK was reinstalled. A later hierarchy again showed `Aggregate: PASS` with `expected=false actual=false` for AND-001. The repackaged APK hash differed because the package step rewrote the archive. The source line is the original expected `false`.

`catch (Exception)` renders a thrown `Exception` as FAIL. That does not claim an `Error` or every process-killing crash is drawn as FAIL.

Acceptance regression, counted separately:

| Suite | Result |
|---|---|
| Kotlin `:sdk:testDebugUnitTest --rerun-tasks` | Exit 0. 78 executions, 0 failures, 0 errors, 0 skipped. XML `2026-12-12T01:02:20.898Z` through `2026-12-12T01:02:35.803Z`. |
| Postman `run-collection.ps1` | Exit 0. 27 requests, 105 assertions, 0 failed. Probes exit 0. `DATABASE_REMOVED`. |
| Database `python -m unittest test_database.py` | Exit 0. 13 tests in 8.725 seconds. |
| Reporter `python -m unittest test_reporter.py` | Exit 0. 25 tests in 0.058 seconds. |

`git diff -- sdk/src/main` was empty. The Android release gate stays unpassed.
