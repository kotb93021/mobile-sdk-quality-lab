# REQ-012 — Mobile automation and Flutter SDK interoperability

Date: 14 December 2026  
Status: In progress (Day 021 implementation, uncommitted)

## Intent

Prove two complementary skills on the training lab:

1. Native Android user-journey automation with UI Automator.
2. Real consumption of the compiled Android SDK from a small Flutter host through a MethodChannel.

This requirement does not replace REQ-011 instrumentation. It does not approve Android release readiness. It does not claim iOS support.

## Scopes

| Scope | What it covers | What it does not cover |
| --- | --- | --- |
| Native device UI automation | UI Automator journeys MOB-001 through MOB-006 on `emulator-5554` | Espresso gray-box internals, process death from inside the test process |
| External lifecycle verification | Existing ADB scripts for Back, Home, and `am kill` | Substituting force-stop for process death |
| Flutter widget and unit tests | Mocked MethodChannel adapter and diagnostic UI state | Native SDK bytecode execution |
| Real Android SDK consumption | Local Maven artifact `com.mobilesdkqualitylab:sdk:0.1.0-local` called from Kotlin | Copying SDK source into Dart, reimplementing expiry in Dart |

## Functional requirements

### Native journeys

- MOB-001: Launch the debug host and run the SDK smoke check. Exact AND-001 through AND-003 lines and Aggregate PASS.
- MOB-002: Load the real training HTTP catalog. Exact available rows `story-001` then `story-002`.
- MOB-003: Open playback, inject a Play tap, observe progress, then pause.
- MOB-004: Seek, background with Home, resume the existing task, confirm paused position.
- MOB-005: Open playback from a loaded catalog, press Back, confirm catalog content remains.
- MOB-006: Load an unavailable catalog, observe Error, recover with the training catalog.

### Flutter bridge

- Channel name: `com.mobilesdkqualitylab.flutter_sdk_host/sdk`
- Method: `isExpired(currentTime, expiryTime)`
- Accepted inputs: signed whole-number epoch millis only (Int/Long on the native side)
- Rejected inputs: missing keys, doubles, floats, strings, booleans (no silent truncation)
- Unknown methods: `notImplemented`
- Native failures: safe `native_failure` without private payloads
- FLT-001 through FLT-006 plus one large signed integer boundary when the device run supports it

## Non-goals

- Website, domain, or public artifact publication
- Wiring the Flutter host into the root Gradle project
- Upgrading Flutter, AGP, or accepting SDK licenses
- Claiming process death from UI Automator
- Claiming Media3 video playback inside Flutter
