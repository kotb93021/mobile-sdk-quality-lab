package com.mobilesdkqualitylab.media

import kotlin.math.abs

/**
 * Rules the screen uses when it describes a player.
 *
 * Ready and paused is not playing. Buffering is not playing. A suppression
 * reason also means not playing. An error message is not the ordinary idle state.
 */
object PlaybackDiagnostics {
    const val POSITION_TOLERANCE_MS: Long = 750
    const val SEEK_DEMO_MS: Long = 2_000

    fun reportedPlaying(
        phase: PlaybackPhase,
        playWhenReady: Boolean,
        suppressed: Boolean,
    ): Boolean {
        return phase == PlaybackPhase.READY && playWhenReady && !suppressed
    }

    fun isOrdinaryIdle(phase: PlaybackPhase, errorMessage: String?, released: Boolean): Boolean {
        return phase == PlaybackPhase.IDLE && errorMessage == null && !released
    }

    fun withinTolerance(actualMs: Long, expectedMs: Long, toleranceMs: Long = POSITION_TOLERANCE_MS): Boolean {
        return abs(actualMs - expectedMs) <= toleranceMs
    }

    fun restoredPosition(savedMs: Long, durationMs: Long): Long {
        val nonNegative = savedMs.coerceAtLeast(0)
        if (durationMs <= 0L) {
            return nonNegative
        }
        return nonNegative.coerceAtMost(durationMs)
    }

    fun seekPosition(requestedMs: Long, durationMs: Long): Long {
        return restoredPosition(requestedMs, durationMs)
    }

    /**
     * The media clock has passed a fully buffered file while Media3 is still READY.
     *
     * On this player, [androidx.media3.common.Player.getCurrentPosition] keeps
     * moving after the known duration until [androidx.media3.common.Player.STATE_ENDED]
     * is delivered. A position past the duration is not more media. It counts as
     * the end only when the buffer has also reached that duration and playback
     * was requested. A short buffer, a pause, or an unknown duration does not.
     */
    fun contentReachedEnd(
        phase: PlaybackPhase,
        playWhenReady: Boolean,
        positionMs: Long,
        durationMs: Long,
        bufferedPositionMs: Long,
    ): Boolean {
        return phase == PlaybackPhase.READY &&
            playWhenReady &&
            durationMs > 0L &&
            positionMs >= durationMs &&
            bufferedPositionMs >= durationMs
    }
}
