# REQ-010 — Playback quality

Date: 13 December 2026.

This requirement adds foreground progressive playback from a local training server, a bounded retry decision, and local session metrics. It does not replace REQ-009. Local asset playback still prepares paused, plays, pauses, seeks, and restores the position paused after rotation or backgrounding.

Background playback, DRM, adaptive streaming, a production media service, and any external analytics upload are out of scope.

## Session

A logical session starts when the playback screen prepares a media choice. Pause, resume, and seek stay in that session. Choosing another file, including Play valid, Play broken, or a network button, closes the current session and starts another.

Rotation keeps the session when the process epoch matches the saved epoch. Returning from Home in the same process keeps the session and creates a new player. A new process, including task restoration after `am kill`, starts a new session, restores the media id and position, and stays paused. Force-stop is not that restoration.

`FIRST_FRAME` is recorded at most once per session. It is not an advertisement impression and it is not a commercial view. `PLAYBACK_COMPLETED` and `PLAYBACK_FAILED` are mutually exclusive: a session stores one of them, once. `SESSION_CLOSED` is recorded once. A callback whose player generation does not match the attached player is ignored.

## Metrics

Time to first frame is the monotonic time from session start, which is when the screen prepares the media, until the first accepted first-frame snapshot. That is preparation-to-first-frame latency. It is not the time from the Play button. If that snapshot never arrives, the value stays unknown.

Startup buffering, before the first `PLAYING` event, is not rebuffering. Buffering while paused, suppressed, or waiting on a seek is not rebuffering. A rebuffer that is still open when the session closes is closed at that clock time and counted. Rebuffer ratio is rebuffer time divided by active playback time plus rebuffer time. If that sum is zero, the ratio is unknown.

These numbers are observations for the session. They are not a service-level agreement and not a claim about production devices.

## Retry

An unavailable load may be retried twice, after 200 ms and then 400 ms. A third unavailable failure is exhaustion. HTTP 404, 401, 403, an incompatible file, and any other classified failure are not retried.

An HTTP attempt, a later byte-range read, a logical `prepare`, and a terminal player error are different counts. A connect timeout of 8 seconds and a read inactivity timeout of 25 seconds belong to one open read. They are not a deadline for the whole playback session or for every retry. Media3 may still stop a load for its own reasons.

## Privacy

Analytics stores a synthetic media id, a session id, an event name, a player generation, a clock time, and an error category. A URL, a filesystem path, an authorization header, or the training token is stored as `redacted`. Media3 and the platform may still log outside this component. Those logs are not covered by this allowlist.

## Network fixture

The debug player may request `http://10.0.2.2:8770` only. That origin is already limited to the debug network-security config. Catalog credentials are not attached to media requests. The release variant does not gain this player.
