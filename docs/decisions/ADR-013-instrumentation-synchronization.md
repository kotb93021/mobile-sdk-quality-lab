# ADR-013 Instrumentation synchronization

## Status

Accepted for the debug instrumented suite. This does not accept an Android release and it does not close ADR-006.

## Context

Espresso 3.6.1 cannot inject input on the API 37 emulator because `InputManager.getInstance` is gone. Espresso 3.7.0 can.

After that upgrade, catalog tests completed. Playback tests did not. Espresso and `ActivityScenario` wait until the main looper is empty. A prepared Media3 surface keeps a Choreographer frame callback queued, so the wait does not finish. One suite run spent about 60 seconds on each playback action and failed with `AppNotIdleException`. A later run that called `ActivityScenario.onActivity` did not finish. Stopping that process was a harness stop, not a product failure.

An idling resource that stays busy for the whole playback session would also stop Play and Pause. An idling resource that stays busy for a catalog load would stop Cancel.

## Decision

Catalog and smoke checks use Espresso. They do not register an idling resource for Loading.

Playback checks start the activity from the app context and use `Activity.runOnUiThread` plus `performClick`. `performClick` runs the production listener on the main thread. It is not a system-injected tap. These checks do not use Espresso or `ActivityScenario` for that screen. `Activity.recreate` rebuilds the activity. It is not a physical rotation and it is not process death. Process death stays on the existing ADB script.

The action wait is 15 seconds so a click whose listener is still inside Media3 is not reported as a missed click at 3 seconds. The wait is still bounded.

Android Test Orchestrator is not a dependency of this suite.

## Alternatives

- Keep Espresso for playback and raise the idle timeout. That waits for a queue that is not going to become empty. It was tried. It failed.
- Register an idling resource that is always idle during playback. Espresso would still wait for the Choreographer message. The resource does not remove that message.
- Change the player so it does not draw during tests. That would weaken the production screen to make the test idle.

## Consequences

A playback failure is a text or position mismatch, or a bounded wait that expired. It is not an idle timeout. Catalog cancellation can still be clicked during Loading. The release app does not gain Espresso or the catalog hook.
