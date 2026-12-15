# Test plan — REQ-009

JVM tests call `PlaybackDiagnostics` and `PlaybackSession`. They do not decode video and they do not create an activity. Device checks use `app/verify_playback.py` on `emulator-5554`. That script is not an AndroidJUnitRunner test.

A hierarchy dump while video is playing can take longer than a short file. The script therefore reads a log line emitted from the real player snapshot while playback is running, then reads the hierarchy after pause, seek, rotation, and errors, when the dump is fast.

## JVM

| Check | Expected |
|---|---|
| READY and paused | Reported playing is false |
| BUFFERING | Reported playing is false |
| READY and suppressed | Reported playing is false |
| READY, play requested, not suppressed | Reported playing is true |
| ENDED | Reported playing is false |
| Error | An error message is not ordinary idle |
| Restore and seek | Positions stay inside `0..duration` |
| Tolerance | 2,400 ms matches 2,000 ms. 3,200 ms does not |
| Release | The old generation is rejected. A second release returns the same generation |

## Device

Position tolerance is 750 ms. Pause stability is 400 ms. The seek control targets 2,000 ms.

| Case | What to do | What shows it passed |
|---|---|---|
| VID-001 | Open playback | State READY, duration at least 4,000 ms, playing false, position within 750 ms of 0, error none |
| VID-002 | Play | A log sample has `playing=true`, `engine=true`, and `firstFrame=true`. After pause the hierarchy shows first frame yes and a position of at least 500 ms |
| VID-003 | Wait while paused | Two hierarchy reads stay within 400 ms and the engine is not playing |
| VID-004 | Play again | The paused position is at least 400 ms later than before the resume |
| VID-005 | Seek | Hierarchy position is within 750 ms of 2,000 |
| VID-006 | Play through the end | Log `playback ended`, then hierarchy state ENDED and both playing flags false |
| VID-007 | Play the broken file | Error text is not `Error: none`. State is not a clean READY |
| VID-008 | Play the valid file | Error none, state READY, duration at least 4,000 ms |
| VID-009 | Rotate while paused | A new playback activity id, a new player id, the same position within 750 ms, playing false |
| VID-010 | Home, then bring the existing task forward | `player released`, a new player id, position within 750 ms, playing false. The activity is not exported, so the script starts the main activity and expects the task to come forward |
| VID-011 | Back | `player released` and the process pid is still present |
| VID-012 | Open and close once more | Listener-added and listener-removed counts each increase by one and finish equal |

A screenshot during VID-002 is supporting evidence. A black surface would not, by itself, fail the position and first-frame checks. A visible pattern supports them. It does not replace them.
