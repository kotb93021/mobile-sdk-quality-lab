# Test plan — REQ-006

The check is a diagnostic screen. It is not an AndroidJUnitRunner suite. There is no `androidTest` source set in `:app`.

## Cases

AND-001, AND-002, and AND-003 use the inputs in the requirement. The oracle is the expected Boolean in the case table, compared with the Boolean returned by `isExpired`.

## Procedure

1. Build `:app:assembleDebug` and `:sdk:assembleDebug`.
2. Boot the existing emulator without wiping data.
3. Install only `app-debug.apk`.
4. Start `com.mobilesdkqualitylab.demo.MainActivity`.
5. Read the UI hierarchy and confirm `Smoke check: NOT RUN` before a tap.
6. Tap `run_smoke_check` once. Read the hierarchy and Logcat tag `SDKQualityLab`.
7. Tap the same button again. Confirm the case lines appear once, not twice.

## Pass condition

The hierarchy text for `smoke_status` contains one PASS line for each case and `Aggregate: PASS`. Logcat shows `activity created`, `smoke execution started`, three case lines, and `aggregate smoke outcome PASS` for each press.

## What this plan does not cover

It does not start an instrumented test process. It does not prove layout on API 24, on a physical device, or in a release build. It does not exercise OkHttp on Android.
