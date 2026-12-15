# Test plan — REQ-010

Date: 13 December 2026.

JVM tests drive `PlaybackAnalytics` and `PlaybackRetryPolicy` with a clock the test moves. They do not decode video. Server tests request the loopback fixture and compare bytes and headers. Device checks use `app/verify_network_playback.py` on `emulator-5554`. That script is not an AndroidJUnitRunner test.

| Check | Level | What must be observed |
|---|---|---|
| Monotonic duration | JVM | A backward clock step does not produce a negative active duration |
| First frame once | JVM | Two or three first-frame snapshots produce one `FIRST_FRAME` and one time-to-first-frame |
| Missing first frame | JVM | Close without a first frame leaves the time unknown |
| Stale generation | JVM | A snapshot from another generation does not record a first frame |
| Startup buffering | JVM | Buffering before the first playing event is `INITIAL_BUFFERING` and not a rebuffer |
| Pause and seek | JVM | Those buffering intervals are not counted |
| Rebuffer | JVM | One interval of 250 ms is one rebuffer, and the ratio uses 50 ms of active time plus 250 ms |
| Close during rebuffer | JVM | The open interval is finalized |
| Terminal events | JVM | Completed and failed are not repeated. A secret string is not stored |
| New session | JVM | The next session does not keep the previous first frame |
| Retry | JVM | Unavailable errors 1 and 2 retry at 200 ms and 400 ms. Error 3 is exhausted. 404, 401, 403, and a parser failure do not retry |
| Fixture bytes | Python | The synthetic file, one range, a suffix range, 416, a multipart range answered as the full file, two 503 responses then the file, 404, and the text payload |
| VID-013 to VID-027 | Emulator | See `docs/verification/day-019-playback-quality.md` |

A device scenario that the script cannot observe is `NOT_VERIFIED`. It is not recorded as a pass.
