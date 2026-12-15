package com.mobilesdkqualitylab.media

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class PlaybackDiagnosticsTest {
    @Test
    fun readyWhilePausedIsNotPlaying() {
        assertFalse(PlaybackDiagnostics.reportedPlaying(PlaybackPhase.READY, playWhenReady = false, suppressed = false))
    }

    @Test
    fun bufferingIsNotPlaying() {
        assertFalse(PlaybackDiagnostics.reportedPlaying(PlaybackPhase.BUFFERING, playWhenReady = true, suppressed = false))
    }

    @Test
    fun readyWhileSuppressedIsNotPlaying() {
        assertFalse(PlaybackDiagnostics.reportedPlaying(PlaybackPhase.READY, playWhenReady = true, suppressed = true))
    }

    @Test
    fun readyAndRequestedIsPlaying() {
        assertTrue(PlaybackDiagnostics.reportedPlaying(PlaybackPhase.READY, playWhenReady = true, suppressed = false))
    }

    @Test
    fun endedIsNotPlaying() {
        assertFalse(PlaybackDiagnostics.reportedPlaying(PlaybackPhase.ENDED, playWhenReady = true, suppressed = false))
    }

    @Test
    fun errorIsNotOrdinaryIdle() {
        assertTrue(PlaybackDiagnostics.isOrdinaryIdle(PlaybackPhase.IDLE, null, released = false))
        assertFalse(
            PlaybackDiagnostics.isOrdinaryIdle(
                PlaybackPhase.IDLE,
                "ERROR_CODE_PARSING_CONTAINER_MALFORMED",
                released = false,
            ),
        )
    }

    @Test
    fun restoredPositionStaysInsideTheKnownDuration() {
        assertEquals(2_000L, PlaybackDiagnostics.restoredPosition(2_000L, 5_000L))
        assertEquals(0L, PlaybackDiagnostics.restoredPosition(-40L, 5_000L))
        assertEquals(5_000L, PlaybackDiagnostics.restoredPosition(9_000L, 5_000L))
        assertEquals(1_250L, PlaybackDiagnostics.restoredPosition(1_250L, 0L))
    }

    @Test
    fun seekPositionUsesTheSameBounds() {
        assertEquals(2_000L, PlaybackDiagnostics.seekPosition(2_000L, 5_000L))
        assertEquals(5_000L, PlaybackDiagnostics.seekPosition(8_800L, 5_000L))
    }

    @Test
    fun toleranceAcceptsANearbyPositionAndRejectsAFarOne() {
        assertTrue(PlaybackDiagnostics.withinTolerance(2_400L, 2_000L))
        assertFalse(PlaybackDiagnostics.withinTolerance(3_200L, 2_000L))
    }

    @Test
    fun fullyBufferedPositionPastDurationIsTheEnd() {
        assertTrue(
            PlaybackDiagnostics.contentReachedEnd(
                PlaybackPhase.READY,
                playWhenReady = true,
                positionMs = 12_743L,
                durationMs = 12_000L,
                bufferedPositionMs = 12_000L,
            ),
        )
    }

    @Test
    fun positionInsideTheFileIsNotTheEnd() {
        assertFalse(
            PlaybackDiagnostics.contentReachedEnd(
                PlaybackPhase.READY,
                playWhenReady = true,
                positionMs = 11_910L,
                durationMs = 12_000L,
                bufferedPositionMs = 12_000L,
            ),
        )
    }

    @Test
    fun unbufferedOverrunIsNotTheEnd() {
        assertFalse(
            PlaybackDiagnostics.contentReachedEnd(
                PlaybackPhase.READY,
                playWhenReady = true,
                positionMs = 13_000L,
                durationMs = 12_000L,
                bufferedPositionMs = 8_000L,
            ),
        )
    }

    @Test
    fun pausedAtTheDurationIsNotForcedToEnd() {
        assertFalse(
            PlaybackDiagnostics.contentReachedEnd(
                PlaybackPhase.READY,
                playWhenReady = false,
                positionMs = 12_000L,
                durationMs = 12_000L,
                bufferedPositionMs = 12_000L,
            ),
        )
    }
}
