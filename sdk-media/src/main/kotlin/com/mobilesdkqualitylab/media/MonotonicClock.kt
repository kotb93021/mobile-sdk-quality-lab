package com.mobilesdkqualitylab.media

/**
 * A clock that only moves forward for the caller that owns it.
 *
 * Playback metrics use this instead of the wall clock. A test can supply a
 * clock whose time changes only when the test says so.
 */
fun interface MonotonicClock {
    fun nowMs(): Long
}

object SystemMonotonicClock : MonotonicClock {
    override fun nowMs(): Long = System.nanoTime() / 1_000_000L
}
