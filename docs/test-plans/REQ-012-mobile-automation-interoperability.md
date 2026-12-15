# Test plan — REQ-012

Date: 14 December 2026

## Native UI Automator

| Id | Setup | Steps | Expected |
| --- | --- | --- | --- |
| MOB-001 | Cold launch | Tap Run smoke check | Exact AND-001..003 and Aggregate PASS |
| MOB-002 | Launch with training target, server on 8765 | Tap Load stories | Content, two rows, story-001 then story-002 |
| MOB-003 | Launch, open playback | Tap Play, observe progress, Pause | Position advances to at least 200 ms, then paused |
| MOB-004 | Playback seek near 2000 | Home, resume task | Still paused near the saved position |
| MOB-005 | Training catalog loaded, open playback | Back | Catalog Content with story-001 |
| MOB-006 | Unavailable target | Load, then relaunch training and load | Error then Content with seed rows |

Runner: `python -u app/run_mobile.py`  
Filter: `com.mobilesdkqualitylab.demo.MobileJourneyTest`  
Dependency: `androidx.test.uiautomator:uiautomator:2.4.1` (androidTest only)

## Flutter

| Id | Kind | Expected |
| --- | --- | --- |
| Mocked unit/widget | `flutter test test/` | Adapter and UI state without native SDK |
| FLT-001 | Device integration | 999/1000 -> false |
| FLT-002 | Device integration | 1000/1000 -> true |
| FLT-003 | Device integration | 1001/1000 -> true |
| FLT-004 | Device integration | Double currentTime -> invalid_argument |
| FLT-005 | Device integration | Unknown method -> not implemented |
| FLT-006 | Device integration | Alternating calls stay independent |
| Large Long | Device integration | Long.MAX_VALUE boundary |

Commands:

```
.\gradlew.bat :sdk:publishSdkReleasePublicationToLocalTrainingRepository
cd integration-labs\flutter-sdk-host
flutter test test/
flutter test integration_test/sdk_bridge_test.dart -d emulator-5554
```

## Mutation

Bridge defect: negate the Boolean returned by the Kotlin SDK inside `SdkBridge`.  
Expect FLT-001 and FLT-003 (and similar) to fail. Restore exact bytes and rerun.
