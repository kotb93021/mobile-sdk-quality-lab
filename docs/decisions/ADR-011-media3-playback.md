# ADR-011: Media3 playback beside the catalog SDK

- Status: Accepted for the debug host
- Date: 12 December 2026

## Context

Day 018 adds foreground playback of one local file. The catalog SDK must stay free of a video stack. Media3 1.11.1 is the current stable release. 1.12.0-rc01 is a release candidate and was not selected. ADR-006 stays open. No toolchain upgrade and no SDK license acceptance were part of this choice.

## Decision

A new Android library, `:sdk-media`, owns one `ExoPlayer`. The debug app owns `PlayerView` and the buttons. The release variant does not depend on the module.

The pinned artifacts are `androidx.media3:media3-common:1.11.1`, `androidx.media3:media3-exoplayer:1.11.1`, and, in the debug app only, `androidx.media3:media3-ui:1.11.1`.

The player is created in `onStart` and released in `onStop`. Rotation and return from background restore the file name and position and stay paused. Saved state does not contain the player. A generation rejects callbacks after release.

"Playing" on the screen is READY and `playWhenReady` and not suppressed. Media3 `isPlaying` is shown separately. The local file is a generated H.264 MP4, not a downloaded program.

## Consequences

The debug APK can play the fixture on the authorized emulator. The catalog contracts, reader token, and release networking limits stay as they were. Shipping `Player` from Media3 ties the host to the 1.11.1 type. Background playback, DRM, and adaptive streaming are not included. This ADR does not accept an Android release and does not close ADR-006.

## Not chosen

Putting ExoPlayer inside `:sdk`, keeping the player across `onStop` inside a ViewModel, auto-resuming after rotation, and pinning the 1.12 release candidate were rejected.
