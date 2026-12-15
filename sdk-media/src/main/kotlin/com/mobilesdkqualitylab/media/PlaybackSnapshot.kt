package com.mobilesdkqualitylab.media

/**
 * A copy of what the screen may draw.
 *
 * [reportedPlaying] is this lab's rule. [enginePlaying] is the value Media3
 * reported. A released snapshot is not a new playback.
 */
data class PlaybackSnapshot(
    val generation: Long,
    val phase: PlaybackPhase,
    val playWhenReady: Boolean,
    val enginePlaying: Boolean,
    val reportedPlaying: Boolean,
    val suppressed: Boolean,
    val positionMs: Long,
    val durationMs: Long,
    val errorMessage: String?,
    val firstFrameRendered: Boolean,
    val released: Boolean,
)
