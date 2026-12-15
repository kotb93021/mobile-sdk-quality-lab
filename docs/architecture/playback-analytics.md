# Playback analytics

Date: 13 December 2026.

```
:sdk           catalog and OkHttp. No Media3.
:sdk-media     ExoPlayer, retry decision, analytics. No PlayerView.
:app debug     PlayerView, buttons, saved session fields.
:app release   no :sdk-media and no playback activity.
```

`StoryPlayer` still owns one ExoPlayer created with the application context. It now builds that player with `DefaultDataSource`, so asset, file, and HTTP URIs still resolve, and with `FixtureLoadErrorPolicy`. The policy calls `PlaybackRetryPolicy` and disables location fallback because there is one URL. `engine()` still returns Media3 `Player` until release, so the host stays on Media3 1.11.1. The direct pins are `media3-common`, `media3-datasource`, and `media3-exoplayer` at 1.11.1, plus `media3-ui` at 1.11.1 in the debug app only.

`PlaybackAnalytics` does not implement `Player.Listener`. The activity turns snapshots into domain events. The saved bundle stores the media id, the source, the network path, the position, the session id, the process epoch, and the metric fields needed to adopt a session. It does not store the player or the view.

HTTP connect timeout is 8 seconds. HTTP read timeout is 25 seconds of inactivity on one read. The catalog client's 60 second read timeout and 75 second call timeout stay on the debug training catalog client only. `HttpStorySource.newClient()` is unchanged.

The fixture server binds to `127.0.0.1` and serves two generated files by fixed path. It does not accept a caller-chosen filesystem path. `/media/gated.mp4` sends the first 60,000 bytes of the longer file and then waits. The other media routes honor one `bytes` range. A comma-separated range is answered with the full body. A range that starts past the end is HTTP 416.
