# Media playback

`:sdk` stays the catalog library. It does not depend on Media3.

`:sdk-media` depends on `androidx.media3:media3-common:1.11.1` and `androidx.media3:media3-exoplayer:1.11.1`. The debug app depends on `:sdk-media` and on `androidx.media3:media3-ui:1.11.1` for `PlayerView`. The release app does not depend on `:sdk-media`. Media3 1.11.1 is the stable release. 1.12.0-rc01 was not used.

```
:sdk                  catalog, OkHttp, no Media3
:sdk-media            ExoPlayer owner and playback rules
:app debug            PlayerView, buttons, saved position
:app release          no playback classes and no Media3 dependency
```

## Owner

`StoryPlayer` creates one `ExoPlayer` with the application context. The activity holds the `PlayerView`, assigns `player`, and sets `player` back to null before `release`. The player object is not stored in the saved bundle.

`PlaybackSession` gives that player a generation. `release` moves the generation and may be called again. A listener callback whose generation is no longer current is dropped. Play, pause, seek, and prepare return false after release.

Listener callbacks and view updates run on the main thread because the player is created there. A 300 ms refresh copies the position onto the screen. That refresh is removed in `onStop`.

## Screen values

`PlaybackSnapshot` keeps the phase, `playWhenReady`, Media3 `isPlaying` as `enginePlaying`, the lab rule as `reportedPlaying`, suppression, position, duration, error code name, first frame, and released.

The lab rule is READY and `playWhenReady` and not suppressed. The screen prints both playing values so a wrong rule can be seen next to the engine.

## Lifecycle

`PlaybackActivity` creates the player in `onStart` and releases it in `onStop`. Returning from Home or rotating restores the media name and position from the bundle or from the field saved in `onStop`, then prepares with `playWhenReady` false.

The activity is not exported. Shell `am start` of that activity is denied. Bringing the task back is done by starting the exported main activity, which the platform reports as bringing the current task to the front.

## Fixture

`app/src/debug/assets/story-motion.mp4` is a synthetic pattern. The broken file is a text file written into the app cache at runtime. It is not an asset.

## Public types

`StoryPlayer.engine()` returns Media3 `Player`, or null after release. Callers must use Media3 1.11.1. A newer or older `PlayerView` is not a compatible pair. The catalog SDK's public HTTP API is unchanged. ADR-006 stays open.
