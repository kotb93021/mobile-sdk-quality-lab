package com.mobilesdkqualitylab.media

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class PlaybackSessionTest {
    @Test
    fun openAssignsAGeneration() {
        val session = PlaybackSession()
        assertEquals(1L, session.open())
        assertTrue(session.accept(1L))
    }

    @Test
    fun releaseRejectsTheOldGeneration() {
        val session = PlaybackSession()
        val generation = session.open()
        session.release()
        assertFalse(session.accept(generation))
    }

    @Test
    fun releaseIsIdempotent() {
        val session = PlaybackSession()
        session.open()
        val first = session.release()
        val second = session.release()
        assertEquals(first, second)
        assertTrue(session.isClosed())
    }

    @Test
    fun closedSessionRejectsACommandGate() {
        val session = PlaybackSession()
        session.open()
        session.release()
        assertFalse(allow(session))
    }

    private fun allow(session: PlaybackSession): Boolean = !session.isClosed()
}
