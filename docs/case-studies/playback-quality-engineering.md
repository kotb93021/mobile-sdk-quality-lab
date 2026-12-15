# Case study draft — playback quality engineering

Date: 13 December 2026. This is a training exercise on one debug emulator. It does not describe production users, a customer incident, or a performance guarantee.

## What was built

A debug Android screen plays a generated H.264 file with Media3 ExoPlayer 1.11.1. The catalog library does not depend on Media3. A separate loopback server, bound to `127.0.0.1`, serves that file and a second longer generated file. The pixels are the FFmpeg `testsrc2` pattern. They are not a copied program.

## What was checked

The screen can show Ready while paused. Playing requires Ready, a play request, and no suppression. JVM tests cover that rule, one-time first-frame recording, and the difference between startup buffering and a rebuffer. Those tests do not decode video.

On `emulator-5554`, API 37, a network play showed the color-bar pattern and `Position: 9 ms` with Playing true. The log then advanced, including a sample at 1678 ms. A two-second server delay produced a time to first frame of 2162 ms. A seek produced HTTP 206 with `Content-Range` behavior, including `bytes=236085-`. Two HTTP 503 responses were followed by the file and a Ready screen. One HTTP 404 produced `ERROR_CODE_IO_BAD_HTTP_STATUS` and did not repeat. A text body produced `ERROR_CODE_PARSING_CONTAINER_UNSUPPORTED`. The valid file then loaded again.

A gated transfer played to 7761 ms, logged `REBUFFER_STARTED`, then `REBUFFER_ENDED`, then 8291 ms. The automated hierarchy read missed the view, so that recovery is a log observation rather than a script pass.

Rotation kept one session and one first-frame event, created a new player, and stayed paused at 2000 ms. `am kill` removed pid `4069`. The restored task used pid `4591`, a new session, and the same paused position. Back increased the player-released count while the process remained. Media requests did not send `Authorization` or the training token.

## What this does not show

It does not show DRM, background playback, adaptive streaming, or a production analytics pipeline. It does not show that every device will capture a video surface. It does not time the 200 ms and 400 ms retry delays on the device. It does not prove the process was free of leaks. The Android release gate is unpassed, and this draft is not approved for public publication.
