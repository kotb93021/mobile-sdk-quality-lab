# Day 018 verification — video playback

Parent commit: `f457cca540c1f51f71a943d322c37b4c8e3bce8f`. The sections below the acceptance heading are the implementation run. The acceptance heading is a later independent run. The catalog SDK, reader token, and ADR-006 were not changed. No SDK license was accepted. The emulator was not wiped.

## Media3

Stable Media3 is 1.11.1, dated 10 September 2026 in the project release notes. 1.12.0-rc01 from 25 November 2026 was not used. Direct pins: `media3-common` and `media3-exoplayer` at 1.11.1 in `:sdk-media`, and `media3-ui` at 1.11.1 in the debug app. `:sdk` does not depend on Media3. The release merged manifest has no `INTERNET` permission, no `networkSecurityConfig`, and no `PlaybackActivity`.

## Fixture

FFmpeg was not on PATH. The winget package `Gyan.FFmpeg` 9.1 was installed so the file could be generated. It is not an application dependency.

Command, with the local `ffmpeg` binary:

`ffmpeg -y -f lavfi -i testsrc2=duration=12:size=640x360:rate=30 -pix_fmt yuv420p -c:v libx264 -profile:v baseline -level 3.1 -g 15 -movflags +faststart -an story-motion.mp4`

ffprobe: format `mov,mp4`, duration 12.000 seconds, H.264 Constrained Baseline, `yuv420p`, 640x360, 30 fps, no audio. File size 1,441,788 bytes. SHA-256 `e24b31eb3410efb7e016801b14805402bdcd2f2506c57dcb4ec4dc5159b10e9f`.

The pixels are the FFmpeg `testsrc2` pattern, generated for this lab. The file is not a copy of a copyrighted program. FFmpeg itself is not shipped.

## Playback module tests

`:sdk-media:testDebugUnitTest --rerun-tasks` after the mutation was restored: 13 executions, 0 failures. XML timestamps `2026-12-12T21:49:16.377Z` and `2026-12-12T21:49:16.470Z`. Nine tests are the diagnostic rules. Four are the session generation. They do not decode the MP4.

## Device

`verify_playback.py` exited 0. Install printed `Success`. Rotation before the script was accelerometer `1`, user rotation `0`. The script printed `ROTATION_RESTORED 1 0`. Process id for the run was `16487`.

A hierarchy dump while the file was playing returned only after the shorter 5 second attempt had already ended. The fixture was lengthened to 12 seconds, and the running sample is a log line from the player snapshot. The hierarchy is read when playback is paused or finished.

| Case | Observed |
|---|---|
| VID-001 | `State: READY`, `Duration: 12000 ms`, `Playing: false`, `Position: 0 ms`, `Error: none`, `First frame: yes` |
| VID-002 | Log `playback sample position=0 playing=true engine=true firstFrame=true state=READY`. After pause the hierarchy was `Position: 985 ms` and `First frame: yes`. Screenshot `docs/verification/day-018-vid-002-playing.png` shows the color bars and the pattern clock `00:00:00.267` while the text still said 0 ms |
| VID-003 | Two reads both 985 ms. `Engine playing: false` |
| VID-004 | Log sample at 1242 ms. Hierarchy after pause `Position: 1531 ms` |
| VID-005 | `Position: 2000 ms`, `Playing: false` |
| VID-006 | Log `playback ended position=12060`. Hierarchy `State: ENDED`, both playing flags false |
| VID-007 | `State: IDLE`, `Error: ERROR_CODE_PARSING_CONTAINER_UNSUPPORTED`, `First frame: no`. Screenshot `docs/verification/day-018-vid-007-error.png` shows a black surface and that error |
| VID-008 | `Error: none`, `State: READY`, `Duration: 12000 ms` |
| VID-009 | Activity ids `220683640` then `135073647`. Player ids `220961974` then `247345413`. Position stayed 2000 ms. Playing false |
| VID-010 | Home, then start of the exported main activity. The platform said the current task was brought to the front. Release count went from 2 to 3. New player id `115454060`. Position 2000 ms. Playing false. Direct `am start` of `PlaybackActivity` is denied because that activity is not exported |
| VID-011 | Release count 4. Pid stayed `16487` |
| VID-012 | Listener added and removed counts moved from 4 to 5 and finished equal |

## Controlled mutation

`PlaybackDiagnostics.kt` before the edit: SHA-256 `76aff7a8ce2ec2d987dc03bdce56a7c01aafba829281624687054d90d165fc2f`, 1404 bytes. The playing rule was reduced to `phase == READY` only. The tests were not edited.

Predicted failures were `readyWhilePausedIsNotPlaying` and `readyWhileSuppressedIsNotPlaying`. `:sdk-media:testDebugUnitTest` reported 13 tests completed, 2 failed, exit 1. Those two tests failed with `java.lang.AssertionError` at lines 11 and 21. The other 11 tests passed. This was not an infrastructure failure.

`finally` wrote the original bytes. `RESTORED_MATCH True`. The same SHA-256 matched. The restored module tests are the 13 executions above. The rebuilt debug APK was installed again.

## Final suites

| Suite | Result |
|---|---|
| `:sdk:testDebugUnitTest --rerun-tasks` | Exit 0. 78 executions, 0 failures. XML `2026-12-12T21:49:21.783Z` through `2026-12-12T21:49:37.251Z` |
| `:app:testDebugUnitTest --rerun-tasks` | Exit 0. 20 executions, 0 failures. XML `2026-12-12T21:49:24.041Z` through `2026-12-12T21:49:24.524Z` |
| `:sdk-media:testDebugUnitTest --rerun-tasks` | Exit 0. 13 executions, 0 failures |
| Database `python -m unittest test_database.py` | Exit 0. 13 tests in 9.028 seconds |
| Reporter `python -m unittest test_reporter.py` | Exit 0. 25 tests in 0.070 seconds |
| Postman `run-collection.ps1` | Exit 0. 27 requests, 105 assertions, 0 failed. Probes exit 0. `DATABASE_REMOVED` |

## Limits

JVM tests do not prove decoding or a visible frame. One API 37 emulator is not API 24 and not a physical device. The VID-002 screenshot did show the pattern on this emulator. That does not prove every device will capture a `SurfaceView`. No memory profiler was run. `Player.release` is not a leak measurement. Playback process death was not executed. Background playback, DRM, and adaptive streaming were not implemented. ADR-006 stays open. The Android release gate and public publishing stay unapproved.

## Manual reproduction

1. Start the existing `Pixel_7` emulator. Do not wipe it.
2. From the repository root, run `.\gradlew.bat :app:assembleDebug`.
3. Run `python app/verify_playback.py`.
4. Or, on the device: open the debug app, tap Play story, then Play, Pause, and Seek to 2 seconds. Rotate the device and confirm the position stays and the state stays paused. Home, then open the app again from the task. Press Back and confirm the screen closes.

## Independent acceptance

Date: 13 December 2026. No production source was changed. FFmpeg 9.1 was already installed from the earlier winget package `Gyan.FFmpeg`. It was not installed or upgraded again. The checked-in file still hashes to `e24b31eb3410efb7e016801b14805402bdcd2f2506c57dcb4ec4dc5159b10e9f` and is 1,441,788 bytes. A different FFmpeg or x264 build can produce different bytes from the same command. That regeneration was not run, so byte-identical output is not claimed.

The 60 second read timeout and 75 second call timeout remain only on the debug training catalog client. `HttpStorySource.newClient()` still uses 5 seconds and 10 seconds. The release merged manifest still has no `INTERNET` permission, no `networkSecurityConfig`, and no `PlaybackActivity`. Playback does not use the catalog client.

`verify_playback.py` exited 0. Install printed `Success`. Pid `28120`. Rotation restored to accelerometer `1`, user rotation `0`.

| Case | Observed |
|---|---|
| VID-001 | READY, duration 12000 ms, playing false, position 0, first frame yes |
| VID-002 | Log `position=0 playing=true engine=true firstFrame=true`. Screenshot `day-018-vid-002-playing.png` (198,267 bytes) shows the color bars, clock about `00:00:00.367`, and `Position: 132 ms`. After pause, hierarchy position 1196 ms |
| VID-003 | 1196 ms then 1196 ms. Engine playing false |
| VID-004 | Log at 1357 ms. Hierarchy after pause 1875 ms |
| VID-005 | Position 2000 ms, playing false |
| VID-006 | Log `playback ended position=12248`. State ENDED. Both playing flags false |
| VID-007 | `ERROR_CODE_PARSING_CONTAINER_UNSUPPORTED`, state IDLE, first frame no. Screenshot `day-018-vid-007-error.png` (99,160 bytes) |
| VID-008 | Error none, READY, duration 12000 ms |
| VID-009 | Activities `220683640` then `203068240`. Players `220961974` then `41550`. Position 2000 ms. Playing false |
| VID-010 | Task brought to the front. Release count 2 then 3. New player `235074685`. Position 2000 ms. Playing false |
| VID-011 | Release count 4. Pid stayed `28120` |
| VID-012 | Listener counts 4 then 5, added equal to removed |

The first player id matched a number seen in an earlier process. This process id is `28120`, not that earlier process. Rotation in this run created a new activity id and a new player id.

The playing rule was reduced to `phase == READY` only. SHA-256 before the edit was `76aff7a8ce2ec2d987dc03bdce56a7c01aafba829281624687054d90d165fc2f`, 1404 bytes. Predicted failures were `readyWhilePausedIsNotPlaying` and `readyWhileSuppressedIsNotPlaying`. The suite reported 13 tests, 2 failed, exit 1, `AssertionError` at lines 11 and 21. `RESTORED_MATCH True`. The same SHA-256 matched.

After restore: SDK 78, app 20, playback module 13, all 0 failures. XML from `2026-12-13T21:21:42.987Z` through `2026-12-13T21:22:08.019Z`. Database 13 tests in 7.504 seconds. Reporter 25 tests in 0.065 seconds. Postman 27 requests, 105 assertions, 0 failed, `DATABASE_REMOVED`. `adb install -r` printed `Success`.

No original defect was found. The simulated mutation was restored. JVM tests still do not decode video. Playback process death was not executed. No profiler was run. ADR-006 stays open.
