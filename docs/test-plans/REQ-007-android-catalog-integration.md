# Test plan — REQ-007

JVM tests live in `:app` `src/test`. They call `mapLoadResult` and `CatalogLoadGate` directly. They do not start an activity and they do not prove a thread or a lifecycle.

Device checks use `app/verify_catalog.py` on `emulator-5554`. That script is not an AndroidJUnitRunner test. It installs the debug APK, drives taps, and reads the UI hierarchy.

## Backend fixtures

Evaluation time is `1000`.

| Mode | Raw catalog, insertion order | Filtered rows |
|---|---|---|
| mixed | `story-active` 5000, `story-expired` 500, `story-boundary` 1000, `story-open` null | `story-active` 5000, `story-open` null |
| empty | no rows | Empty state |
| expired | `story-expired` 500, `story-boundary` 1000 | Empty state |
| update | mixed, then `story-active` patched to 8000 | `story-active` 8000, `story-open` null |

The delay fixture returns `story-delayed` / 5000 after 3.2 seconds, which is inside the SDK's 5 second read timeout. The malformed fixture returns the single byte `{` with HTTP 200. Those two processes are labeled fixtures. They are not training-API results.

## Device cases

| Case | Setup | Expected UI |
|---|---|---|
| AND-004 | Fresh activity | Catalog state Idle, evaluation timestamp 1000 |
| AND-005 | Delayed fixture | Loading is visible, then Content `story-delayed`. A smoke tap is accepted while the load is outstanding |
| AND-006 | Mixed training catalog | Content, count 2, the two filtered rows in order |
| AND-007 | Empty training catalog | Empty, count 0, `No stories are available.` |
| AND-008 | All-expired training catalog | Empty, no rows |
| AND-009 | Unrecognized token | Error, previous rows cleared |
| AND-010 | Port 8766 closed | Error |
| AND-011 | Malformed fixture | Error |
| AND-012 | Error, then mixed catalog | Content with the mixed filtered rows |
| AND-013 | Two taps on the delayed target | One `catalog load started` line for that activity |
| AND-014 | Patch `story-active` to 8000 and reload | The row shows 8000 |

## Pass limits

A hierarchy line is the oracle, not a successful `adb` exit code. One emulator and one debug APK do not cover API 24, a physical device, or a release build.
