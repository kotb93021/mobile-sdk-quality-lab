package com.mobilesdkqualitylab.media

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class PlaybackAnalyticsTest {
    private val clock = FakeClock()

    @Test
    fun monotonicDurationDoesNotGoBackwards() {
        val analytics = started()
        clock.now = 100
        analytics.onSnapshot(shot(playing = true, phase = PlaybackPhase.READY))
        clock.now = 80
        analytics.onSnapshot(shot(playing = false, phase = PlaybackPhase.READY, playWhenReady = false))
        assertEquals(0L, analytics.metrics().activePlaybackMs)
        clock.now = 130
        analytics.onSnapshot(shot(playing = true, phase = PlaybackPhase.READY))
        clock.now = 160
        analytics.onSnapshot(shot(playing = false, phase = PlaybackPhase.READY, playWhenReady = false))
        assertEquals(30L, analytics.metrics().activePlaybackMs)
    }

    @Test
    fun firstFrameIsRecordedOnceAndSetsTtff() {
        val analytics = started()
        clock.now = 40
        analytics.onSnapshot(shot(firstFrame = true, phase = PlaybackPhase.READY))
        clock.now = 70
        analytics.onSnapshot(shot(firstFrame = true, phase = PlaybackPhase.READY))
        assertEquals(1, count(analytics, PlaybackDomainEvent.FIRST_FRAME))
        assertEquals(40L, analytics.metrics().ttffMs)
    }

    @Test
    fun missingFirstFrameStaysUnknown() {
        val analytics = started()
        analytics.closeSession()
        assertNull(analytics.metrics().ttffMs)
        assertEquals("CLOSED", analytics.metrics().terminal)
    }

    @Test
    fun repeatedFirstFrameCallbacksDoNotAddMilestones() {
        val analytics = started()
        repeat(3) {
            analytics.onSnapshot(shot(firstFrame = true, phase = PlaybackPhase.READY))
        }
        assertEquals(1, count(analytics, PlaybackDomainEvent.FIRST_FRAME))
    }

    @Test
    fun staleGenerationIsIgnored() {
        val analytics = started()
        analytics.onSnapshot(shot(firstFrame = true, generation = 2, phase = PlaybackPhase.READY))
        assertEquals(0, count(analytics, PlaybackDomainEvent.FIRST_FRAME))
        assertNull(analytics.metrics().ttffMs)
    }

    @Test
    fun startupBufferingWhilePlayIsRequestedIsNotRebuffering() {
        val analytics = started()
        analytics.playRequested(1)
        analytics.onSnapshot(shot(phase = PlaybackPhase.BUFFERING, playWhenReady = true))
        assertEquals(1, count(analytics, PlaybackDomainEvent.INITIAL_BUFFERING))
        assertEquals(0, count(analytics, PlaybackDomainEvent.REBUFFER_STARTED))
        assertEquals(0, analytics.metrics().rebufferCount)
    }

    @Test
    fun pauseDoesNotCountAsRebuffer() {
        val analytics = playingAt(100)
        clock.now = 150
        analytics.onSnapshot(shot(phase = PlaybackPhase.BUFFERING, playWhenReady = true))
        clock.now = 180
        analytics.onSnapshot(shot(phase = PlaybackPhase.READY, playWhenReady = false, playing = false))
        assertEquals(0, analytics.metrics().rebufferCount)
        assertEquals(0, count(analytics, PlaybackDomainEvent.REBUFFER_STARTED))
        assertEquals(0L, analytics.metrics().rebufferMs)
    }

    @Test
    fun seekBufferingIsNotRebuffering() {
        val analytics = playingAt(100)
        analytics.seekRequested(1)
        clock.now = 140
        analytics.onSnapshot(shot(phase = PlaybackPhase.BUFFERING, playWhenReady = true))
        clock.now = 200
        analytics.onSnapshot(shot(phase = PlaybackPhase.READY, playWhenReady = true, playing = true))
        assertEquals(0, analytics.metrics().rebufferCount)
        assertEquals(0, count(analytics, PlaybackDomainEvent.REBUFFER_STARTED))
    }

    @Test
    fun rebufferCountsDurationUntilPlaybackReturns() {
        val analytics = playingAt(100)
        clock.now = 150
        analytics.onSnapshot(shot(phase = PlaybackPhase.BUFFERING, playWhenReady = true))
        clock.now = 400
        analytics.onSnapshot(shot(phase = PlaybackPhase.READY, playWhenReady = true, playing = true))
        assertEquals(1, analytics.metrics().rebufferCount)
        assertEquals(250L, analytics.metrics().rebufferMs)
        assertEquals(1, count(analytics, PlaybackDomainEvent.REBUFFER_ENDED))
        val ratio = analytics.metrics().rebufferRatio
        assertEquals(250.0 / (50.0 + 250.0), ratio!!, 0.0001)
    }

    @Test
    fun closeDuringRebufferFinalizesTheInterval() {
        val analytics = playingAt(100)
        clock.now = 160
        analytics.onSnapshot(shot(phase = PlaybackPhase.BUFFERING, playWhenReady = true))
        clock.now = 210
        analytics.closeSession()
        assertEquals(1, analytics.metrics().rebufferCount)
        assertEquals(50L, analytics.metrics().rebufferMs)
        assertEquals(1, count(analytics, PlaybackDomainEvent.REBUFFER_ENDED))
        assertEquals(1, count(analytics, PlaybackDomainEvent.SESSION_CLOSED))
    }

    @Test
    fun completedAndFailedAreNotRepeated() {
        val completed = playingAt(10)
        completed.onSnapshot(shot(phase = PlaybackPhase.ENDED, playing = false, playWhenReady = true))
        completed.onSnapshot(shot(phase = PlaybackPhase.ENDED, playing = false, playWhenReady = true))
        assertEquals(1, count(completed, PlaybackDomainEvent.PLAYBACK_COMPLETED))
        val failed = playingAt(10)
        failed.onSnapshot(shot(phase = PlaybackPhase.IDLE, playing = false, error = "ERROR_CODE_IO_NETWORK_CONNECTION_FAILED"))
        failed.onSnapshot(shot(phase = PlaybackPhase.IDLE, playing = false, error = "ERROR_CODE_IO_NETWORK_CONNECTION_FAILED"))
        assertEquals(1, count(failed, PlaybackDomainEvent.PLAYBACK_FAILED))
        assertEquals("unavailable", failed.events().last { it.event == PlaybackDomainEvent.PLAYBACK_FAILED }.errorCategory)
    }

    @Test
    fun completedAndFailedAreNotBothRecorded() {
        val completed = playingAt(10)
        completed.onSnapshot(shot(phase = PlaybackPhase.ENDED, playing = false, playWhenReady = true))
        completed.onSnapshot(shot(phase = PlaybackPhase.IDLE, playing = false, error = "ERROR_CODE_IO_NETWORK_CONNECTION_FAILED"))
        assertEquals(1, count(completed, PlaybackDomainEvent.PLAYBACK_COMPLETED))
        assertEquals(0, count(completed, PlaybackDomainEvent.PLAYBACK_FAILED))
        val failed = playingAt(10)
        failed.onSnapshot(shot(phase = PlaybackPhase.IDLE, playing = false, error = "ERROR_CODE_IO_NETWORK_CONNECTION_FAILED"))
        failed.onSnapshot(shot(phase = PlaybackPhase.ENDED, playing = false, playWhenReady = true))
        assertEquals(1, count(failed, PlaybackDomainEvent.PLAYBACK_FAILED))
        assertEquals(0, count(failed, PlaybackDomainEvent.PLAYBACK_COMPLETED))
    }

    @Test
    fun secretTextIsNotStored() {
        val analytics = started()
        val secret = "training-reader-token"
        analytics.startSession("session-a", "http://10.0.2.2/media/$secret", 1)
        analytics.onSnapshot(
            shot(
                phase = PlaybackPhase.IDLE,
                error = "Authorization: Bearer $secret",
            ),
        )
        val stored = analytics.events().joinToString(" ") { "${it.mediaId} ${it.errorCategory} ${it.event}" }
        assertFalse(stored.contains(secret))
        assertFalse(stored.contains("Authorization"))
        assertTrue(stored.contains("redacted"))
    }

    @Test
    fun aNewSessionDoesNotKeepThePreviousFirstFrame() {
        val analytics = started()
        clock.now = 25
        analytics.onSnapshot(shot(firstFrame = true, phase = PlaybackPhase.READY))
        analytics.closeSession()
        clock.now = 25
        analytics.startSession("session-b", "story-motion", 1)
        assertNull(analytics.metrics().ttffMs)
        assertFalse(analytics.metrics().firstFrameRecorded)
        assertEquals(1, analytics.events().count { it.sessionId == "session-a" && it.event == PlaybackDomainEvent.FIRST_FRAME })
        assertEquals(0, analytics.events().count { it.sessionId == "session-b" && it.event == PlaybackDomainEvent.FIRST_FRAME })
    }

    private fun started(): PlaybackAnalytics {
        val analytics = PlaybackAnalytics(clock)
        analytics.startSession("session-a", "story-motion", 1)
        return analytics
    }

    private fun playingAt(at: Long): PlaybackAnalytics {
        val analytics = started()
        clock.now = at
        analytics.onSnapshot(shot(playing = true, phase = PlaybackPhase.READY, playWhenReady = true))
        return analytics
    }

    private fun count(analytics: PlaybackAnalytics, event: PlaybackDomainEvent): Int {
        return analytics.events().count { it.event == event && it.sessionId == analytics.metrics().sessionId }
    }

    private fun shot(
        phase: PlaybackPhase,
        playing: Boolean = false,
        playWhenReady: Boolean = false,
        firstFrame: Boolean = false,
        error: String? = null,
        generation: Long = 1,
        suppressed: Boolean = false,
    ): PlaybackSnapshot {
        return PlaybackSnapshot(
            generation = generation,
            phase = phase,
            playWhenReady = playWhenReady,
            enginePlaying = playing,
            reportedPlaying = playing,
            suppressed = suppressed,
            positionMs = 0,
            durationMs = 12_000,
            errorMessage = error,
            firstFrameRendered = firstFrame,
            released = false,
        )
    }
}

class FakeClock : MonotonicClock {
    var now: Long = 0
    override fun nowMs(): Long = now
}
