# Case study — When a green bar is the wrong question

This note is a lab exercise. It is not a production incident and it does not describe a customer.

## A playback check that waited for the wrong ending

On 13 December 2026 the local playback script exited 1. It had waited 20 seconds for the log line `playback ended` and did not see it. A later log line said `playback ended position=22475`. The file is 12 seconds and 360 frames. The screen had shown duration 12000. A repeat from position 0 stayed in READY while the position moved past 12000. One sample was `position=12743`, `duration=12000`, `buffered=12000`, not live, and not loading. Media3 had already buffered the file and kept moving its position clock. The 20 second wait, which started near 2000 ms, expired before the late ENDED callback. Raising the timeout would have hidden that. The snapshot now reports ENDED when playback was requested, the position has reached the known duration, and the buffer has reached it too. Three later plays logged `playback ended position=12000` at about 12.3 to 12.5 seconds. The details are DEF-005 and the Day 019 verification note.

## An instrumented suite that failed before it tested the product

On 14 December 2026 the first instrumented suite on `emulator-5554`, API 37, executed 16 tests and failed all 16. The stack was `InputManager.getInstance`. Espresso 3.6.1 reflects that method. This image does not have it. The catalog code was not the cause. Espresso 3.7.0, which asks the system service instead, was pinned. Runner 1.7.0 and core 1.7.0 were pinned with it. The app's OkHttp, Media3, and Gradle versions were left as they were.

The next suite got past input injection. Ten catalog tests passed. INS-004 failed on the text `story-001` and `story-002`. That is the seed. The test expectation was wrong and was corrected. All five playback tests then failed with `AppNotIdleException`. The main looper still had a Choreographer frame callback, which is what a SurfaceView does while a picture is showing. The screen already said State READY, Playing false, and Duration 12000. Espresso was waiting for a quiet thread that the player does not provide. Two follow-up runs that called `ActivityScenario` never finished, for the same wait. They were stopped and they wrote no result file. A stopped run is not a pass.

One later completed run failed only INS-015. The click on the broken file did not return within 3 seconds because the listener was still inside Media3. Fifteen tests had passed. That failure stays in the record. The bound is now 15 seconds, which is still a bound.

Three completed suites after that change each executed 16 tests with 0 failures. The Gradle times were 6m 49s, 7m 8s, and 6m 52s. That sample is too small to call the suite flake-free.

## A check that cannot see the defect

The mapping from SDK Failure to the Error screen was temporarily changed so Failure became Empty. This was simulated. INS-006, which requires the text `Catalog state: Error`, failed on the device after 49.129 seconds. The assertion was `condition not met`. The other test only required the state view to be displayed. It passed in 26.869 seconds while the defect was present. The original file bytes were restored, the hash matched, and both tests passed.

A reliable UI check names the state the user must see. A check that a view exists answers a different question, and it stays green when the wrong state is showing.
