package com.mobilesdkqualitylab.media

import android.content.Context
import android.net.Uri
import android.util.Log
import androidx.media3.common.MediaItem
import androidx.media3.common.PlaybackException
import androidx.media3.common.Player
import androidx.media3.datasource.DefaultDataSource
import androidx.media3.datasource.DefaultHttpDataSource
import androidx.media3.exoplayer.ExoPlayer
import androidx.media3.exoplayer.source.DefaultMediaSourceFactory

/**
 * Owns one ExoPlayer. The host draws [androidx.media3.ui.PlayerView] and does
 * not live inside this object.
 *
 * Create and release this object on the main thread. Listener callbacks are
 * delivered on that same thread. [release] is safe to call twice. A callback
 * that arrives after release is ignored. Cancelling or releasing the player
 * does not rewind a file the user already watched.
 *
 * Media3 can leave the state at READY and keep the position clock moving
 * after a fully buffered file has passed its known duration. The snapshot
 * then reports ENDED, clamps that clock back to the duration, and clears
 * playWhenReady. A pause or a short buffer does not do this.
 */
class StoryPlayer(
    context: Context,
    private var onSnapshot: (PlaybackSnapshot) -> Unit,
) {
    private val session = PlaybackSession()
    private val generation = session.open()
    private val player: ExoPlayer = ExoPlayer.Builder(context.applicationContext)
        .setMediaSourceFactory(
            DefaultMediaSourceFactory(appDataSource(context.applicationContext))
                .setLoadErrorHandlingPolicy(FixtureLoadErrorPolicy()),
        )
        .build()
    private var firstFrame = false
    private var errorMessage: String? = null
    private var contentCompleted = false

    val playerId: Int = System.identityHashCode(player)
    val generationId: Long = generation

    private val callbacks = object : Player.Listener {
        override fun onPlayerError(error: PlaybackException) {
            errorMessage = error.errorCodeName
            publish()
        }

        override fun onRenderedFirstFrame() {
            firstFrame = true
            publish()
        }

        override fun onEvents(player: Player, events: Player.Events) {
            publish()
        }
    }

    init {
        player.addListener(callbacks)
        Log.i(TAG, "player listener added id=$playerId generation=$generationId")
    }

    fun engine(): Player? {
        if (session.isClosed()) {
            return null
        }
        return player
    }

    fun prepare(uri: Uri, positionMs: Long): Boolean {
        if (session.isClosed()) {
            return false
        }
        errorMessage = null
        firstFrame = false
        contentCompleted = false
        val start = PlaybackDiagnostics.restoredPosition(positionMs, 0)
        player.setMediaItem(MediaItem.fromUri(uri), start)
        player.playWhenReady = false
        player.prepare()
        return true
    }

    fun play(): Boolean {
        if (session.isClosed()) {
            return false
        }
        contentCompleted = false
        player.playWhenReady = true
        return true
    }

    fun pause(): Boolean {
        if (session.isClosed()) {
            return false
        }
        player.playWhenReady = false
        return true
    }

    fun seekTo(positionMs: Long): Boolean {
        if (session.isClosed()) {
            return false
        }
        val duration = player.duration
        contentCompleted = false
        val target = PlaybackDiagnostics.seekPosition(positionMs, if (duration < 0) 0 else duration)
        player.seekTo(target)
        return true
    }

    fun currentPositionMs(): Long {
        if (session.isClosed()) {
            return 0
        }
        val position = player.currentPosition.coerceAtLeast(0)
        val duration = player.duration
        if (contentCompleted && duration > 0) {
            return position.coerceAtMost(duration)
        }
        return position
    }

    fun refresh() {
        publish()
    }

    fun release() {
        if (session.isClosed()) {
            return
        }
        val finalSnapshot = currentSnapshot(released = true)
        session.release()
        player.removeListener(callbacks)
        player.release()
        Log.i(TAG, "player listener removed id=$playerId generation=$generationId")
        Log.i(TAG, "player released id=$playerId generation=$generationId")
        onSnapshot(finalSnapshot)
        onSnapshot = {}
    }

    private fun publish() {
        if (!session.accept(generation)) {
            return
        }
        onSnapshot(currentSnapshot(released = false))
    }

    private fun currentSnapshot(released: Boolean): PlaybackSnapshot {
        val rawPhase = phaseOf(player.playbackState)
        val suppressed = player.playbackSuppressionReason != Player.PLAYBACK_SUPPRESSION_REASON_NONE
        val duration = player.duration
        val knownDuration = if (duration < 0) -1 else duration
        var position = player.currentPosition.coerceAtLeast(0)
        val buffered = player.bufferedPosition.coerceAtLeast(0)
        if (
            !released &&
            !contentCompleted &&
            PlaybackDiagnostics.contentReachedEnd(
                rawPhase,
                player.playWhenReady,
                position,
                knownDuration,
                buffered,
            )
        ) {
            contentCompleted = true
            player.playWhenReady = false
        }
        if (rawPhase == PlaybackPhase.ENDED) {
            contentCompleted = true
        }
        val phase = if (contentCompleted) PlaybackPhase.ENDED else rawPhase
        var playWhenReady = player.playWhenReady
        var enginePlaying = player.isPlaying
        if (contentCompleted) {
            if (knownDuration > 0) {
                position = position.coerceAtMost(knownDuration)
            }
            playWhenReady = false
            enginePlaying = false
        }
        return PlaybackSnapshot(
            generation = generation,
            phase = phase,
            playWhenReady = playWhenReady,
            enginePlaying = enginePlaying,
            reportedPlaying = PlaybackDiagnostics.reportedPlaying(phase, playWhenReady, suppressed),
            suppressed = suppressed,
            positionMs = position,
            durationMs = if (duration < 0) -1 else duration,
            errorMessage = errorMessage,
            firstFrameRendered = firstFrame,
            released = released,
        )
    }

    private fun phaseOf(state: Int): PlaybackPhase {
        return when (state) {
            Player.STATE_BUFFERING -> PlaybackPhase.BUFFERING
            Player.STATE_READY -> PlaybackPhase.READY
            Player.STATE_ENDED -> PlaybackPhase.ENDED
            else -> PlaybackPhase.IDLE
        }
    }

    companion object {
        private const val TAG = "SDKQualityLab"

        /**
         * HTTP reads use an 8 second connect timeout and a 25 second inactivity
         * timeout. Those limits belong to one open read. They are not a deadline
         * for prepare, for every retry, or for the playback session.
         */
        private fun appDataSource(context: Context): DefaultDataSource.Factory {
            val http = DefaultHttpDataSource.Factory()
                .setConnectTimeoutMs(8_000)
                .setReadTimeoutMs(25_000)
                .setAllowCrossProtocolRedirects(false)
            return DefaultDataSource.Factory(context, http)
        }
    }
}
