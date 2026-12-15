# ADR-012: Local playback metrics and a bounded retry

- Status: Accepted for the debug host
- Date: 13 December 2026

## Context

Day 018 plays one local file. Day 019 needs progressive HTTP from a training server, a visible difference between a retry and a terminal error, and session numbers that survive rotation. ADR-006 stays open. The catalog SDK must not grow a video stack or a retry policy of its own.

## Decision

`:sdk-media` keeps the ExoPlayer and adds a pure retry decision plus a pure analytics type. The debug activity maps player snapshots to domain events and draws the resulting numbers. Nothing is uploaded.

Unavailable loads may be retried twice. Missing media, forbidden access, and an incompatible file are not retried. Time to first frame starts at session start. Startup buffering is not rebuffering. A new process starts a new session and still restores the position paused.

The media fixture is a separate loopback server. It is not the story catalog API.

## Consequences

The debug APK can play the training server on the authorized emulator. Release isolation, the reader token, and ADR-006 are unchanged. Media3 1.11.1 types remain on the debug host. A read timeout is not a session deadline. These metrics are not a production performance claim.

## Not chosen

Putting analytics inside `:sdk`, uploading events, retrying HTTP 404, and treating every `STATE_BUFFERING` as a rebuffer were rejected.
