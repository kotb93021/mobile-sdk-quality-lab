# Mobile automation architecture

Date: 14 December 2026

## Layers

```
MobileJourneyTest (assertions)
        │
CatalogScreen / PlaybackScreen (interactions)
        │
DeviceNavigator (UiDevice, waits, diagnostics)
        │
UI Automator 2.4.1 + AndroidJUnitRunner
        │
debug APK on emulator-5554
```

## UI Automator versus Espresso

| Concern | Espresso (REQ-011) | UI Automator (REQ-012) |
| --- | --- | --- |
| Input | Often `View.performClick` or Espresso `click()` on same-process views | Accessibility injection via `UiObject` / `UiObject2` |
| Scope | In-app views, gray-box overrides such as `CatalogLoadOverride` | Cross-app capable; journeys stay black-box |
| Sync | Idling resources; Media3 breaks idle | Bounded conditional waits and `Until` |
| Process death | Cannot survive killing the target from inside the test process | Same limit; external ADB scripts keep that duty |

## Page Object Model

Locators and taps live in screen classes. Journey tests own expected values. That keeps a changed resource id in one place and keeps assertions readable.

## Isolation

- Each journey launches with a clear task when a fresh catalog target is required.
- `CatalogLoadOverride` is cleared before and after every journey.
- `app/run_mobile.py` owns one temporary training database on port 8765 and restores animation scales.
- Orientation and unrelated apps are not changed by these journeys.

## Failure diagnostics

`DeviceNavigator.dumpFailure` prints a short hierarchy sample. Empty hierarchy text means the dump bridge failed; it is not treated as a green assertion.
