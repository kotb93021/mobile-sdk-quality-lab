# Case study — Native SDK through Flutter

Date: 14 December 2026

## Problem

A Flutter training screen needed the real Android expiration rule without rewriting it in Dart and without merging Flutter's Android Gradle Plugin into the lab root build.

## Approach

1. Publish `:sdk` to `integration-labs/local-maven` as `com.mobilesdkqualitylab:sdk:0.1.0-local`.
2. Depend on that artifact from `integration-labs/flutter-sdk-host`.
3. Call `com.mobilesdkqualitylab.sdk.isExpired` only from `SdkBridge`.
4. Validate MethodChannel arguments in Kotlin before the SDK call.
5. Split mocked Flutter tests from emulator integration tests.

## Evidence

- Local publish succeeded.
- `flutter build apk --debug` succeeded after the Maven path fix.
- Mocked `flutter test test/` passed (4 tests).
- Device FLT results are recorded in `docs/verification/day-021-mobile-automation.md`.

## What this does not prove

- iOS
- Video playback inside Flutter
- That the public GitHub repository already contains this local commit
- Android release readiness
