package com.mobilesdkqualitylab.media

/**
 * Application events for one logical playback session.
 *
 * These are not Media3 listener methods. A first frame is a milestone for this
 * session, not an advertisement impression. [FIRST_FRAME] is recorded once.
 * [PLAYBACK_COMPLETED], [PLAYBACK_FAILED], and [SESSION_CLOSED] are each
 * recorded once. A callback whose player generation does not match the
 * attached player is ignored.
 */
enum class PlaybackDomainEvent {
    SESSION_STARTED,
    PLAY_REQUESTED,
    INITIAL_BUFFERING,
    FIRST_FRAME,
    PLAYING,
    REBUFFER_STARTED,
    REBUFFER_ENDED,
    PLAYBACK_COMPLETED,
    PLAYBACK_FAILED,
    SESSION_CLOSED,
}

data class AnalyticsEntry(
    val sessionId: String,
    val playerGeneration: Long,
    val event: PlaybackDomainEvent,
    val mediaId: String,
    val atMs: Long,
    val errorCategory: String,
)

/**
 * Numbers for the session that is open, or the session that just closed.
 *
 * Null [ttffMs] means no first frame was recorded. Null [rebufferRatio] means
 * there is no active playback and no rebuffer time to compare. The ratio is
 * rebuffer time divided by active playback time plus rebuffer time.
 */
data class QoeSnapshot(
    val sessionId: String,
    val startedAtMs: Long,
    val ttffMs: Long?,
    val activePlaybackMs: Long,
    val rebufferCount: Int,
    val rebufferMs: Long,
    val rebufferRatio: Double?,
    val terminal: String,
    val firstFrameRecorded: Boolean,
    val hasPlayed: Boolean,
)

/**
 * Turns ordered player snapshots into session events and quality numbers.
 *
 * Time to first frame starts when [startSession] is called and stops at the
 * first accepted first-frame snapshot. Startup buffering, before the first
 * [PlaybackDomainEvent.PLAYING] event, is not rebuffering. Buffering while
 * paused, suppressed, or waiting on a seek is not rebuffering. An open
 * rebuffer that is still open at [closeSession] is closed at that clock time
 * and then counted.
 */
class PlaybackAnalytics(
    private val clock: MonotonicClock,
) {
    private val entries = mutableListOf<AnalyticsEntry>()
    private var open = false
    private var sessionId = ""
    private var mediaId = "unknown"
    private var generation = 0L
    private var startedAt = 0L
    private var firstFrameEmitted = false
    private var initialBufferingEmitted = false
    private var hasPlayed = false
    private var seekPending = false
    private var rebufferOpen = false
    private var rebufferStartedAt = 0L
    private var rebufferCount = 0
    private var rebufferMs = 0L
    private var activeMs = 0L
    private var playingSince: Long? = null
    private var completed = false
    private var failed = false
    private var closed = false
    private var ttffMs: Long? = null

    fun isOpen(): Boolean = open && !closed

    fun events(): List<AnalyticsEntry> = entries.toList()

    fun startSession(sessionId: String, mediaId: String, playerGeneration: Long): List<AnalyticsEntry> {
        if (open && !closed) {
            closeSession()
        }
        reset()
        this.sessionId = sessionId
        this.mediaId = AnalyticsPrivacy.mediaId(mediaId)
        this.generation = playerGeneration
        this.startedAt = clock.nowMs()
        open = true
        return emit(PlaybackDomainEvent.SESSION_STARTED, "none")
    }

    fun adoptSession(
        sessionId: String,
        mediaId: String,
        playerGeneration: Long,
        startedAtMs: Long,
        ttffMs: Long?,
        activePlaybackMs: Long,
        rebufferCount: Int,
        rebufferMs: Long,
        firstFrameRecorded: Boolean,
        hasPlayed: Boolean,
    ) {
        if (open && !closed) {
            closeSession()
        }
        reset()
        this.sessionId = sessionId
        this.mediaId = AnalyticsPrivacy.mediaId(mediaId)
        this.generation = playerGeneration
        this.startedAt = startedAtMs
        this.ttffMs = ttffMs
        this.activeMs = activePlaybackMs.coerceAtLeast(0)
        this.rebufferCount = rebufferCount.coerceAtLeast(0)
        this.rebufferMs = rebufferMs.coerceAtLeast(0)
        this.firstFrameEmitted = firstFrameRecorded
        this.hasPlayed = hasPlayed
        this.initialBufferingEmitted = hasPlayed || firstFrameRecorded
        open = true
    }

    fun attachGeneration(playerGeneration: Long) {
        generation = playerGeneration
    }

    fun playRequested(playerGeneration: Long): List<AnalyticsEntry> {
        if (!accept(playerGeneration)) {
            return emptyList()
        }
        return emit(PlaybackDomainEvent.PLAY_REQUESTED, "none")
    }

    fun seekRequested(playerGeneration: Long): List<AnalyticsEntry> {
        if (!accept(playerGeneration)) {
            return emptyList()
        }
        seekPending = true
        discardOpenRebuffer()
        return emptyList()
    }

    fun onSnapshot(snapshot: PlaybackSnapshot): List<AnalyticsEntry> {
        if (!open || closed || snapshot.released || snapshot.generation != generation) {
            return emptyList()
        }
        val produced = mutableListOf<AnalyticsEntry>()
        if (snapshot.phase == PlaybackPhase.BUFFERING && !hasPlayed && !initialBufferingEmitted) {
            initialBufferingEmitted = true
            produced += emit(PlaybackDomainEvent.INITIAL_BUFFERING, "none")
        }
        if (snapshot.firstFrameRendered && !firstFrameEmitted) {
            firstFrameEmitted = true
            ttffMs = elapsed(startedAt)
            produced += emit(PlaybackDomainEvent.FIRST_FRAME, "none")
        }
        if (snapshot.reportedPlaying && playingSince == null) {
            playingSince = clock.nowMs()
            hasPlayed = true
            produced += emit(PlaybackDomainEvent.PLAYING, "none")
            if (rebufferOpen) {
                produced += closeRebuffer()
            }
        } else if (!snapshot.reportedPlaying && playingSince != null) {
            activeMs += elapsed(playingSince!!)
            playingSince = null
        }
        val countsAsRebuffer = hasPlayed &&
            snapshot.playWhenReady &&
            !snapshot.suppressed &&
            !seekPending &&
            snapshot.phase == PlaybackPhase.BUFFERING &&
            snapshot.errorMessage == null
        if (countsAsRebuffer && !rebufferOpen) {
            rebufferOpen = true
            rebufferStartedAt = clock.nowMs()
            rebufferCount += 1
            produced += emit(PlaybackDomainEvent.REBUFFER_STARTED, "none")
        }
        if (!snapshot.playWhenReady || snapshot.suppressed) {
            discardOpenRebuffer()
        }
        if (snapshot.phase == PlaybackPhase.READY || snapshot.phase == PlaybackPhase.ENDED) {
            seekPending = false
        }
        if (snapshot.errorMessage != null && !failed && !completed) {
            failed = true
            if (rebufferOpen) {
                produced += closeRebuffer()
            }
            produced += emit(PlaybackDomainEvent.PLAYBACK_FAILED, AnalyticsPrivacy.category(snapshot.errorMessage))
        } else if (snapshot.phase == PlaybackPhase.ENDED && !completed && !failed) {
            completed = true
            if (rebufferOpen) {
                produced += closeRebuffer()
            }
            produced += emit(PlaybackDomainEvent.PLAYBACK_COMPLETED, "none")
        }
        return produced
    }

    fun closeSession(): List<AnalyticsEntry> {
        if (!open || closed) {
            return emptyList()
        }
        val produced = mutableListOf<AnalyticsEntry>()
        if (playingSince != null) {
            activeMs += elapsed(playingSince!!)
            playingSince = null
        }
        if (rebufferOpen) {
            produced += closeRebuffer()
        }
        closed = true
        produced += emit(PlaybackDomainEvent.SESSION_CLOSED, "none")
        return produced
    }

    fun metrics(): QoeSnapshot {
        val liveActive = if (playingSince != null) activeMs + elapsed(playingSince!!) else activeMs
        val liveRebuffer = if (rebufferOpen) rebufferMs + elapsed(rebufferStartedAt) else rebufferMs
        val denominator = liveActive + liveRebuffer
        val ratio = if (denominator > 0L) liveRebuffer.toDouble() / denominator.toDouble() else null
        val terminal = when {
            completed -> "COMPLETED"
            failed -> "FAILED"
            closed -> "CLOSED"
            open -> "OPEN"
            else -> "UNKNOWN"
        }
        return QoeSnapshot(
            sessionId = sessionId,
            startedAtMs = startedAt,
            ttffMs = ttffMs,
            activePlaybackMs = liveActive,
            rebufferCount = rebufferCount,
            rebufferMs = liveRebuffer,
            rebufferRatio = ratio,
            terminal = terminal,
            firstFrameRecorded = firstFrameEmitted,
            hasPlayed = hasPlayed,
        )
    }

    private fun accept(playerGeneration: Long): Boolean {
        return open && !closed && playerGeneration == generation
    }

    private fun closeRebuffer(): AnalyticsEntry {
        rebufferMs += elapsed(rebufferStartedAt)
        rebufferOpen = false
        return emit(PlaybackDomainEvent.REBUFFER_ENDED, "none").single()
    }

    private fun discardOpenRebuffer() {
        if (!rebufferOpen) {
            return
        }
        rebufferOpen = false
        rebufferCount = (rebufferCount - 1).coerceAtLeast(0)
        val index = entries.indexOfLast { it.sessionId == sessionId && it.event == PlaybackDomainEvent.REBUFFER_STARTED }
        if (index >= 0) {
            entries.removeAt(index)
        }
    }

    private fun elapsed(since: Long): Long = (clock.nowMs() - since).coerceAtLeast(0)

    private fun emit(event: PlaybackDomainEvent, category: String): List<AnalyticsEntry> {
        val entry = AnalyticsEntry(
            sessionId = sessionId,
            playerGeneration = generation,
            event = event,
            mediaId = mediaId,
            atMs = clock.nowMs(),
            errorCategory = category,
        )
        entries += entry
        return listOf(entry)
    }

    private fun reset() {
        sessionId = ""
        mediaId = "unknown"
        generation = 0
        startedAt = 0
        firstFrameEmitted = false
        initialBufferingEmitted = false
        hasPlayed = false
        seekPending = false
        rebufferOpen = false
        rebufferStartedAt = 0
        rebufferCount = 0
        rebufferMs = 0
        activeMs = 0
        playingSince = null
        completed = false
        failed = false
        closed = false
        ttffMs = null
        open = false
    }
}
