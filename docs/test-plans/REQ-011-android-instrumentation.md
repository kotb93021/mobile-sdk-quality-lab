# Test plan — REQ-011

Device checks use `connectedDebugAndroidTest` on `emulator-5554` only. `ANDROID_SERIAL` is set to that serial. The training API for INS-004 is a new process with a new database. It is not the learner's saved catalog file.

Espresso is used for the host and catalog screen because that screen can become idle. Playback does not use Espresso. The prepared video keeps a frame callback on the main looper, and Espresso waits until that queue is empty. Playback tests read and tap on the main thread without that wait. See ADR-013.

`catalogStateViewIsPresentEvenWhenTheMessageIsWrong` is a weak check. It only requires the state view to be on screen after a failed load. It is expected to stay green when Failure is drawn as Empty. INS-006 is the check that must fail for that defect.

## Cases

| Case | Kind | Requirement | Expected |
|---|---|---|---|
| INS-001 | Espresso, real activity | REQ-006, REQ-011 | Idle, operation none, smoke NOT RUN, variant debug, application line exact |
| INS-002 | Espresso, real smoke button | REQ-001, REQ-011 | The three PASS lines and Aggregate PASS |
| INS-003 | Espresso, second press | REQ-011 | The same text, AND-001 once |
| INS-004 | Real HTTP to the training API | REQ-007, REQ-011 | Timestamp 1000, count 2, story-001 then story-002 |
| INS-005 | Injected Empty. Not HTTP | REQ-007, REQ-011 | Empty and the empty message. The state text does not contain Error |
| INS-006 | Real HTTP to the closed unavailable port | REQ-007, REQ-011 | Error and the error message. No story row |
| Presence-only | Real HTTP, weak assertion | REQ-011 | The state view is displayed. This does not identify Error versus Empty |
| INS-007 | Injected error, then injected content. Not HTTP | REQ-007, REQ-011 | Error, then `story-active` with expiry 5000 |
| INS-008 | Injected content, then ActivityScenario.recreate. Not HTTP | REQ-008, REQ-011 | The same rows after recreation. Not process death |
| INS-009 | Injected load held on a latch, then recreate. Not HTTP | REQ-008, REQ-011 | Loading and the same operation id, then one `story-held` row |
| INS-010 | Injected load cancelled before release. Not HTTP | REQ-008, REQ-011 | Idle and no row text |
| INS-011 | Real Media3 prepare | REQ-009, REQ-011 | READY, paused, duration 12000, error none, position within 750 ms of 0 |
| INS-012 | Real Media3 play and pause | REQ-009, REQ-011 | Playing true and engine true, then paused, position at least 200 ms and stable within 400 ms |
| INS-013 | Real Media3 seek | REQ-009, REQ-011 | Position within 750 ms of 2000, paused |
| INS-014 | Real Media3, Activity.recreate | REQ-009, REQ-011 | New player id, paused position within 750 ms. Not process death |
| INS-015 | Real Media3 broken file, then valid file | REQ-009, REQ-011 | PARSING, then error none, READY, duration 12000 |

The 400 ms pause wait is the stability window from REQ-009. It is not the way the test waits for READY.

## Cleanup

Each host test closes its ActivityScenario. The catalog override is cleared after every host test. Each playback test finishes the activity it started. The host script stops only the training API process it started and deletes only that temporary database.
