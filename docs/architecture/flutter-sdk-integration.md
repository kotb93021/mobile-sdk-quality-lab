# Flutter SDK integration architecture

Date: 14 December 2026

## Host location

`integration-labs/flutter-sdk-host/` is an independent Flutter application.

It is not included in the root `settings.gradle.kts`. The lab uses AGP 9.5.3. The Flutter Android embedder in this install pins AGP 9.0.1. Keeping the projects separate avoids coupling those toolchains.

## Artifact consumption

| Field | Value |
| --- | --- |
| Coordinates | `com.mobilesdkqualitylab:sdk:0.1.0-local` |
| Repository | `integration-labs/local-maven/` |
| Publish | `.\gradlew.bat :sdk:publishSdkReleasePublicationToLocalTrainingRepository` |
| Transitive deps declared by the Flutter Android app | OkHttp 5.4.0, kotlinx-serialization-json 1.9.0 |

The Flutter host does not copy Kotlin production sources. It does not reimplement `isExpired` in Dart.

## MethodChannel contract

- Channel: `com.mobilesdkqualitylab.flutter_sdk_host/sdk`
- Kotlin handler: `SdkBridge`
- Dart adapter: `SdkChannel`

```
Dart UI  ->  SdkChannel  ->  MethodChannel  ->  SdkBridge  ->  com.mobilesdkqualitylab.sdk.isExpired
```

### Type conversion

- Dart `int` values that fit signed 64-bit travel as integers on the standard method codec.
- Kotlin accepts `Long`, `Int`, `Short`, and `Byte`.
- `Double` and `Float` are rejected with `invalid_argument`. They are not truncated.
- Missing arguments use the same error code.
- Unknown methods call `result.notImplemented()`.

## Test split

| Suite | Path | Native SDK |
| --- | --- | --- |
| Mocked unit/widget | `test/` | No |
| Device integration | `integration_test/sdk_bridge_test.dart` | Yes, on emulator-5554 |

## Limits

- Android only for this day.
- No Flutter video playback.
- No claim that the public GitHub tree contains this local revision.
