# REQ-009 Foreground video playback

The debug host can play one local synthetic video. This is not background playback, DRM, adaptive streaming, a cache, or a production media service.

The catalog SDK does not depend on Media3. Playback lives in `:sdk-media` and is wired only into the debug app.

## Preparation and controls

A valid local file can be prepared. After preparation the player is paused. Play, pause, and seek are separate actions. Pause keeps the position within 400 ms across a short wait. Seek to 2 seconds lands within 750 ms of that target. Those tolerances are the acceptance window. They are not frame-accurate equality.

## End, error, and recovery

When the file reaches the end, the state is ENDED, and neither the diagnostic playing flag nor Media3 `isPlaying` is true.

A file that is not a video is an error. The error text is not the ordinary idle sentence `Error: none`. Idle with no error is a different state from idle with a parse error.

Choosing the valid file again clears the error, prepares that file, and stays paused.

## What "playing" means

READY while paused is not playing. BUFFERING is not playing. READY with playback suppression is not playing. READY, `playWhenReady`, and no suppression is playing.

The screen shows that diagnostic value and Media3's own `isPlaying` separately. A first-frame callback is recorded separately from a position change. Preparation alone is not treated as visible playback.

## Lifecycle

The player is created when the playback screen starts and released when it stops. API 24 is the minimum, so this uses `onStart` and `onStop` for every supported device.

Rotation and returning from background restore the selected file and the last position, then stay paused. They do not resume playback by themselves.

The saved bundle stores the media name and the position. It does not store the player, the view, a thread, or a listener.

Finishing the screen releases the player. The process may keep running. Opening the screen again creates a new player and a new listener. Closing it removes that listener.

A callback from a released player is ignored. Calling play, pause, or seek after release does not change a new player.

## Not claimed

Process death of the playback screen was not given its own device case. The saved fields exist. That is not the same observation as rotation or as returning from Home.

A cancelled or released player does not rewind the file. The lab does not claim the decoder was freed beyond `Player.release` and listener removal. No memory profiler was added.
