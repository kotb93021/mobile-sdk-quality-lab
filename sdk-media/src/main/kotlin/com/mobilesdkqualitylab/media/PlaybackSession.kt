package com.mobilesdkqualitylab.media

/**
 * One generation for one player lifetime.
 *
 * [release] may be called more than once. A callback from the old generation
 * is rejected after release. This object does not talk to a player.
 */
class PlaybackSession {
    private var generation: Long = 0
    private var closed: Boolean = false

    fun open(): Long {
        check(!closed) { "A released session cannot be opened again." }
        generation += 1
        return generation
    }

    fun release(): Long {
        if (closed) {
            return generation
        }
        closed = true
        generation += 1
        return generation
    }

    fun accept(generation: Long): Boolean {
        return !closed && this.generation == generation
    }

    fun isClosed(): Boolean = closed

    fun generation(): Long = generation
}
