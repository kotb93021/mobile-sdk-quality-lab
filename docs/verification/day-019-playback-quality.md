# Day 019 verification — playback quality

Stage A commit: `f95a20bd3d1458cf37fa990ac93c185d6fa57664`. Stage B is not committed. No SDK license was accepted. The emulator was not wiped. FFmpeg was not installed or upgraded again. The catalog reader token and `HttpStorySource.newClient()` were not changed.

## Acceptance of Day 018

`verify_playback.py` exited 0 on 13 December 2026. Pid `28120`. VID-002 screenshot `docs/verification/day-018-vid-002-playing.png` showed the color bars, a pattern clock near `00:00:00.367`, and `Position: 132 ms` while playing. After pause the hierarchy was 1196 ms. Seek was 2000 ms. Rotation created activity `203068240` and player `41550`. Background created player `235074685`. The playing-rule mutation failed `readyWhilePausedIsNotPlaying` and `readyWhileSuppressedIsNotPlaying`, then the original SHA-256 `76aff7a8ce2ec2d987dc03bdce56a7c01aafba829281624687054d90d165fc2f` matched. SDK 78, app 20, and playback 13 executions failed none. Postman was 27 requests and 105 assertions. Database was 13 tests. Reporter was 25 tests.

FFmpeg 9.1 was already present from the earlier winget package `Gyan.FFmpeg`. The checked-in 12 second file still hashes to `e24b31eb3410efb7e016801b14805402bdcd2f2506c57dcb4ec4dc5159b10e9f`. Regeneration with another FFmpeg build was not run, so byte-identical output is not claimed. The debug catalog client still uses a 60 second read timeout and a 75 second call timeout. Those values are not the SDK defaults and they are not used by the player.

## Hold file

A second generated file is used only for the gated route. Command, with the local FFmpeg 9.1 binary:

`ffmpeg -y -f lavfi -i testsrc2=duration=40:size=320x180:rate=30 -pix_fmt yuv420p -c:v libx264 -profile:v baseline -level 3.0 -b:v 200k -maxrate 200k -bufsize 400k -g 15 -movflags +faststart -an story-hold.mp4`

ffprobe: 40.000 seconds, H.264 Constrained Baseline, `yuv420p`, 320x180, about 203 kb/s, no audio, 1,025,691 bytes. SHA-256 `95cf839baddbb963cf10a06c59276a4152655216569dde02524338785c42b5bc`. Same `testsrc2` pattern. FFmpeg is not shipped.

## Fixture tests

`python -m unittest test_media_fixture.py` from the API lab: 9 tests, OK, included again in the combined run of 22 tests in 18.545 seconds. The closed range `bytes=0-99` returned the first 100 file bytes and HTTP 206. `bytes=-10` returned the last 10. A range past the end returned 416. A comma-separated range returned the full file. Two requests to the flaky route returned 503, and the third returned the file. A closed port refused the connection. Paths outside the fixed routes returned 404 and did not read an arbitrary file.

## Device

`verify_network_playback.py` exited 0. Install printed `Success`. Rotation was restored to accelerometer `1`, user rotation `0`. The final process ids were `4069` and then `4591`.

| Case | Observed |
|---|---|
| VID-013 | READY, duration 12000 ms, playing false, TTFF 1308 ms, session first frame yes. Log `position=0 playing=true engine=true firstFrame=true`, then samples through 1678 ms and onward. Screenshot `docs/verification/day-019-vid-013-playing.png` shows the color bars, clock `00:00:00.200`, `Position: 9 ms`, `Playing: true`, session `e39686e9-37cf-4d54-97e9-1dba69014541` |
| VID-014 | `MEDIA_DELAY_DONE`, READY, duration 12000 ms, TTFF 2162 ms, first frame yes |
| VID-015 | Server logged `range=bytes=236085- status=206` and `range=bytes=1289934- status=206` for `/media/story-motion.mp4` |
| VID-016 | Position 2000 ms, playing false |
| VID-017 | Session `90b1f650-5e44-4e60-8002-d3d78113a9d3`. Samples reached 7761 ms while playing. Then `REBUFFER_STARTED` at 23:52:54.468. The script printed `VID-017-LOG True` |
| VID-018 | The script printed `NOT_VERIFIED` because the hierarchy dump missed `playback_state`. The same log then has `REBUFFER_ENDED` at 23:52:55.258 and the next sample at 8291 ms, continuing upward. That recovery is in the log. The script did not mark it PASS |
| VID-019 | Flaky attempts 1 and 2 were HTTP 503. Attempt 3 was HTTP 200 and the screen became READY with error none. Later byte-range reads are not the same thing as those two retries |
| VID-020 | One `MEDIA_STATUS 404`. Screen `ERROR_CODE_IO_BAD_HTTP_STATUS`, playing false |
| VID-021 | `ERROR_CODE_PARSING_CONTAINER_UNSUPPORTED`, playing false |
| VID-022 | Error none, READY, duration 12000 ms |
| VID-023 | `player released` count 3 then 4. Pid stayed `4591`. `MEDIA_CLIENT_CLOSED` stayed 0. The server was not observed to stop processing |
| VID-024 | One `FIRST_FRAME` for session `e39686e9-37cf-4d54-97e9-1dba69014541`. TTFF was not unknown |
| VID-025 | Same session after rotation. No extra `FIRST_FRAME`. New player `6190650`. Position 2000 ms. Playing false |
| VID-026 | `am kill` cleared pid `4069`. Start said the current task was brought to the front. New pid `4591`. Log `mode=recreated`. New session `a2b4e5bb-bf11-4ed3-8578-bdc7a885c6d9`. First hierarchy sample was BUFFERING, position 2000 ms, playing false. Not force-stop |
| VID-027 | 29 `MEDIA_PRIVACY` lines, all `authorization=absent` and `token=absent`. No `training-reader-token` in the `SDKQualityLab` log |

One earlier `am kill` left the pid in place. That attempt is not the process-death result. The row above is the attempt whose old pid was gone.

## Mutations

Both edits were restored. SHA-256 before either edit was `660df31ab2244bdd6adc49c41e76bc3e42b78170e7e64541f83bb50d798b0d61`, 10945 bytes.

Removing the first-frame guard failed `firstFrameIsRecordedOnceAndSetsTtff` at line 34 and `repeatedFirstFrameCallbacksDoNotAddMilestones` at line 52. 31 tests, 2 failed, exit 1. `RESTORED_MATCH True`.

Removing `hasPlayed` from the rebuffer rule failed `startupBufferingWhilePlayIsRequestedIsNotRebuffering` at line 69. 31 tests, 1 failed, exit 1. `RESTORED_MATCH True`. The same SHA-256 matched. These were simulated defects.

## Final suites

| Suite | Result |
|---|---|
| `:sdk:testDebugUnitTest --rerun-tasks` | 78 executions, 0 failures. XML `2026-12-13T21:55:46.379Z` through `2026-12-13T21:56:01.970Z` |
| `:app:testDebugUnitTest --rerun-tasks` | 20 executions, 0 failures. XML `2026-12-13T21:55:50.856Z` through `2026-12-13T21:55:51.235Z` |
| `:sdk-media:testDebugUnitTest --rerun-tasks` | 31 executions, 0 failures. XML `2026-12-13T21:55:45.103Z` through `2026-12-13T21:55:45.292Z` |
| Database and fixture together | 22 tests, OK, 18.545 seconds. 13 are the database tests and 9 are the fixture tests |
| Reporter | 25 tests, OK, 0.149 seconds |
| Postman | 27 requests, 105 assertions, 0 failed. `DATABASE_REMOVED` |
| `verify_playback.py` after the rebuild | Exited 1. VID-001 through VID-005 and VID-009 through VID-010 passed. The 20 second wait for `playback ended` returned first. The log then shows `playback ended position=22475` at 23:57:40.925. That completion was not inside the script's wait |

The release merged manifest has no `INTERNET` permission, no `networkSecurityConfig`, and no `PlaybackActivity`. `adb install -r` of the debug APK printed `Success`.

## Independent acceptance, 14 December 2026

The local completion wait was not a loose timeout. `story-motion` was the selected media. Duration on screen was 12000 ms. The session was the local `story-motion` session. Media3 state stayed 3 (READY) after `buffered=12000`, `live=false`, and `loading=false`, while `currentPosition` kept moving. A straight play from 0 had no `playback ended` line at 18 seconds and the screen then showed position 34371 ms. The default ExoPlayer builder on the same file did reach ENDED, at position 15480. The custom factory was later. The 20 second script wait, started near position 2000, expired as that clock approached 22475. The script was not matching a stale ended line. `ended_before` was 0.

The correction reports ENDED when playback was requested, the known duration has been reached, and the buffer has reached that duration. The reported position is clamped to the duration. Three repeats from position 0, sessions `eaa25429-255a-4a3b-901c-08ba35319e55`, `c9d41915-79b2-492c-a810-3e71e46729d0`, and `27c021c8-af52-4331-b981-77c8a1679f69`, each logged `playback ended position=12000` about 12.3 to 12.5 seconds after play. All three exits were 0. The 20 second wait was not increased. The completion tap now finds Play again and checks that the ended position stays within 750 ms of the 12000 ms duration.

VID-018 was reproduced without treating a missed hierarchy dump as the result. Session `a5bce090-56d5-42d6-a9a1-33b141469d83` played to 5829 ms, logged `REBUFFER_STARTED`, then `REBUFFER_ENDED`, then a sample at 6444 ms. The server held 60000 bytes and then released. That rule was fixed before this run. The script exited 0. `MEDIA_CLIENT_CLOSED` stayed 0, so player release is not evidence that the server stopped. Flaky responses were 503, 503, then 200. A later 206 is another read, not another failure retry. The 200 ms and 400 ms delays were not timed. HTTP 404 was one request and `ERROR_CODE_IO_BAD_HTTP_STATUS`. Time to first frame remains the time from session preparation, not from the Play button. One network session measured 13722 ms, which includes preparation and UI work on this emulator. It is not a play-button measurement and not a performance promise.

A failed or unverified mandatory scenario now makes the network script exit 1. SKIPPED, used when the emulator or port is unavailable, exits 2. Nine aggregation tests passed.

Removing the first-frame guard failed `firstFrameIsRecordedOnceAndSetsTtff` at line 34 and `repeatedFirstFrameCallbacksDoNotAddMilestones` at line 52. 36 tests, 2 failed, exit 1. SHA-256 returned to `660df31ab2244bdd6adc49c41e76bc3e42b78170e7e64541f83bb50d798b0d61`. Removing `hasPlayed &&` failed `startupBufferingWhilePlayIsRequestedIsNotRebuffering` at line 69. 36 tests, 1 failed, exit 1. The same SHA-256 matched.

The local script then exited 0. Session `3fcdbd5a-bd24-411a-9e07-e658aeb4606e` logged `playback ended position=12000`. VID-011 saw `player released id=215573508` while pid `16185` remained. VID-012 listener counts were 4 then 5, added equal to removed. The catalog device script exited 0, including one load and zero skipped loads. The lifecycle script exited 1: `am kill` left pid `22435`, so AND-022 was not a process death, and the owner-closed log was not seen for AND-021. Those two misses are recorded as script observations. They are not a change to the catalog contract.

## Limits

JVM tests do not decode video. One API 37 emulator is not API 24 and not a physical device. No memory profiler was run. The first VID-018 hierarchy dump missed the view. The acceptance run used the session log instead and passed. The retry delays of 200 ms and 400 ms were not timed on the device. Extra byte-range reads after a successful response are not retries. ADR-006 stays open. The Android release gate and public publishing stay unapproved.
