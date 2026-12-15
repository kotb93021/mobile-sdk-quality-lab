# Day 021 verification — mobile automation and Flutter interoperability

Date: 14 December 2026  
Baseline HEAD: `cf7b156e10905f3c9fcc800bbd0454c5a91c2fea`

## Unresolved Day 020 findings retained

| Observation | Classification | Implication |
| --- | --- | --- |
| Engine-log diagnostic exited 1 | Harness / incomplete later seek read | Latch evidence was already captured; exit 1 is not rewritten as pass |
| Local and network playback scripts exited 1 | Hierarchy / dump infrastructure | Not treated as proven product playback defects without a wrong-state dump |
| Catalog verification needed three attempts | Infrastructure then pass | First null-root, second adb install timeout / offline emulator, third exit 0 |
| Delayed-load overlap not seen on latest catalog pass | Incomplete observation | AND-005 Loading during smoke was not established that run |
| Media3 stayed READY while isPlaying became false | Library + reporting contract | Snapshot ENDED is not proof of STATE_ENDED |
| Replay emitted no second completion | Product contract observation | Kept |
| Pause/seek verification incomplete in engine script | Incomplete observation | Kept |

Android release readiness remains unapproved. ADR-006 remains open.

## Stage B — UI Automator

Dependency: `androidx.test.uiautomator:uiautomator:2.4.1` (androidTest only)

Sources:

- `app/src/androidTest/kotlin/.../ui/DeviceNavigator.kt`
- `app/src/androidTest/kotlin/.../ui/CatalogScreen.kt`
- `app/src/androidTest/kotlin/.../ui/PlaybackScreen.kt`
- `app/src/androidTest/kotlin/.../MobileJourneyTest.kt`
- `app/run_mobile.py`

### Execution record

| Pass | Time (local log) | Result | Notes |
| --- | --- | --- | --- |
| Historical failures | earlier | 1 failed or 6 failed | MOB-003 label visibility; UiScrollable SCROLLABLE miss |
| Pass A | 06:42:53 | 6 tests, 0 failed | `MOBILE_EXIT 0` |
| Pass B | 06:47:01 | 6 tests, 1 failed | MOB-005 `BACK was not delivered` |
| Pass C | 06:59:23 | 6 tests, 1 failed | MOB-005 again: after Back, `catalog_state` was missing from the hierarchy for 20 s |

Do not claim zero flakiness from the first sample alone. Pass A proves the journeys can pass. Passes B and C prove MOB-005 was unstable before the Back harness correction.

### MOB-005 acceptance investigation, 15 December 2026

Historical B/C failures are retained. Independent ADB evidence: one `input keyevent 4` left PlaybackActivity, returned to MainActivity, released the player, kept `Catalog state: Content` with `story-001` then `story-002`, and did not close the catalog owner. That is product-correct navigation.

Harness defect: `UiDevice.pressBack()` could return false after already delivering Back. Pairing that with a shell keyevent finished MainActivity (`catalog owner closed`) and left the journey waiting for catalog Content. Classification: automation defect, not a product Back bug.

Correction: `pressBack()` sends exactly one shell Back. MOB-005 waits until playback is gone and the host package remains, then waits for the exact Content sentence. Skipping Back still fails (`NEGATIVE_EXIT 1`, source restored). Focused MOB-005 after the fix: five independent runs `[0, 0, 0, 0, 0]`. Full suite after the fix: `MOBILE_EXIT 0`. RISK-021 residual is lowered for the corrected harness path but is not claimed flake-free forever.

## Stage C — Flutter

Artifact: `com.mobilesdkqualitylab:sdk:0.1.0-local` in `integration-labs/local-maven/`  
Flutter host AGP: 9.0.1 (isolated from lab AGP 9.5.3)  
SdkBridge imports `com.mobilesdkqualitylab.sdk.isExpired`. Dart does not reimplement expiry.

| Suite | Result |
| --- | --- |
| `flutter build apk --debug` | Success after Maven path fix |
| Mocked `flutter test test/` | 4 tests passed (acceptance re-check) |
| Device `integration_test/sdk_bridge_test.dart` | 7 tests passed (FLT-001..006 + large Long) |
| Mutation negate Boolean | MUTANT_EXIT 1; FLT-001/002/003/006/large failed; FLT-004/005 passed |
| Restore | RESTORED_MATCH True; RESTORED_EXIT 0; 7 passed |
| Acceptance mutation repeat | Same pattern; RESTORED_MATCH True; RESTORED_EXIT 0 |

## Publication risk (read-only)

`git remote -v` on this clone printed nothing.  
`git status -sb` showed `main` with no upstream.  
Curriculum reviewer external observation on 14 December 2026 (not re-checked here): public `kotb93021/mobile-sdk-quality-lab`, remote main at `31528e07fb28a12d8ffcc9b9e5ad64a5accd53e7` containing only `README.md`. Local history is therefore not known to be on GitHub. RISK-020 stays open. No remote was configured, contacted, or pushed from this pass.

## Reproducible commands

```
python -u app\run_mobile.py
.\gradlew.bat :sdk:publishSdkReleasePublicationToLocalTrainingRepository
cd integration-labs\flutter-sdk-host
flutter test test/
flutter test integration_test/sdk_bridge_test.dart -d emulator-5554
```
