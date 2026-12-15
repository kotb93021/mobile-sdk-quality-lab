package com.mobilesdkqualitylab.demo

import android.net.Uri
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.util.Log
import android.widget.Button
import android.widget.TextView
import androidx.activity.ComponentActivity
import androidx.media3.ui.PlayerView
import com.mobilesdkqualitylab.media.AnalyticsEntry
import com.mobilesdkqualitylab.media.PlaybackAnalytics
import com.mobilesdkqualitylab.media.PlaybackDiagnostics
import com.mobilesdkqualitylab.media.PlaybackPhase
import com.mobilesdkqualitylab.media.PlaybackSnapshot
import com.mobilesdkqualitylab.media.QoeSnapshot
import com.mobilesdkqualitylab.media.StoryPlayer
import com.mobilesdkqualitylab.media.SystemMonotonicClock
import java.io.File
import java.util.UUID

/**
 * Foreground-only story playback.
 *
 * The player is created in [onStart] and released in [onStop]. Rotation and
 * returning from background restore the media and the last position, then
 * stay paused. Returning from background keeps the same logical session.
 * Rotation keeps it as well, because the process epoch matches. A restored
 * task in a new process starts a new session and still restores the media
 * and position paused. The player object is not written into the saved bundle.
 *
 * Play valid, play broken, and the network buttons start a new session.
 * Pause, resume, and seek do not. Network media is the debug training origin
 * only. Catalog credentials are not attached to those requests.
 */
class PlaybackActivity : ComponentActivity() {
    private val handler = Handler(Looper.getMainLooper())
    private val analytics = PlaybackAnalytics(SystemMonotonicClock)
    private var storyPlayer: StoryPlayer? = null
    private var positionMs: Long = 0
    private var mediaId: String = MEDIA_ID_VALID
    private var source: String = SOURCE_ASSET
    private var networkPath: String = ""
    private var sessionId: String = ""
    private var continueSession: Boolean = false
    private var savedStartedAt: Long = 0
    private var savedTtff: Long = UNKNOWN_METRIC
    private var savedActive: Long = 0
    private var savedRebufferCount: Int = 0
    private var savedRebufferMs: Long = 0
    private var savedFirst: Boolean = false
    private var savedPlayed: Boolean = false
    private var lastLoggedPosition: Long = -1_000
    private var loggedEnded: Boolean = false
    private val refresh = object : Runnable {
        override fun run() {
            storyPlayer?.refresh()
            handler.postDelayed(this, REFRESH_MS)
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_playback)
        positionMs = savedInstanceState?.getLong(KEY_POSITION) ?: 0L
        mediaId = savedInstanceState?.getString(KEY_MEDIA) ?: MEDIA_ID_VALID
        source = savedInstanceState?.getString(KEY_SOURCE) ?: SOURCE_ASSET
        networkPath = savedInstanceState?.getString(KEY_PATH) ?: ""
        val savedEpoch = savedInstanceState?.getString(KEY_EPOCH)
        val savedSession = savedInstanceState?.getString(KEY_SESSION)
        if (savedInstanceState != null && savedSession != null && savedEpoch == PlaybackProcessEpoch.id) {
            continueSession = true
            sessionId = savedSession
            savedStartedAt = savedInstanceState.getLong(KEY_STARTED_AT)
            savedTtff = savedInstanceState.getLong(KEY_TTFF, UNKNOWN_METRIC)
            savedActive = savedInstanceState.getLong(KEY_ACTIVE)
            savedRebufferCount = savedInstanceState.getInt(KEY_REBUFFER_COUNT)
            savedRebufferMs = savedInstanceState.getLong(KEY_REBUFFER_MS)
            savedFirst = savedInstanceState.getBoolean(KEY_FIRST)
            savedPlayed = savedInstanceState.getBoolean(KEY_PLAYED)
        } else {
            continueSession = false
            sessionId = UUID.randomUUID().toString()
        }
        val mode = when {
            continueSession -> "adopted"
            savedInstanceState != null -> "recreated"
            else -> "new"
        }
        Log.i(TAG, "playback activity created id=${System.identityHashCode(this)} mode=$mode session=$sessionId")
        findViewById<Button>(R.id.play_story).setOnClickListener {
            val player = storyPlayer ?: return@setOnClickListener
            publish(analytics.playRequested(player.generationId))
            player.play()
        }
        findViewById<Button>(R.id.pause_story).setOnClickListener { storyPlayer?.pause() }
        findViewById<Button>(R.id.seek_story).setOnClickListener {
            val player = storyPlayer ?: return@setOnClickListener
            analytics.seekRequested(player.generationId)
            player.seekTo(PlaybackDiagnostics.SEEK_DEMO_MS)
        }
        findViewById<Button>(R.id.play_broken).setOnClickListener {
            beginSession(MEDIA_ID_BROKEN, SOURCE_BROKEN, "")
        }
        findViewById<Button>(R.id.play_valid).setOnClickListener {
            beginSession(MEDIA_ID_VALID, SOURCE_ASSET, "")
        }
        findViewById<Button>(R.id.play_network).setOnClickListener {
            beginSession(MEDIA_ID_VALID, SOURCE_NETWORK, PATH_NORMAL)
        }
        findViewById<Button>(R.id.play_delayed).setOnClickListener {
            beginSession("story-delayed", SOURCE_NETWORK, PATH_DELAYED)
        }
        findViewById<Button>(R.id.play_flaky).setOnClickListener {
            beginSession("story-flaky", SOURCE_NETWORK, PATH_FLAKY)
        }
        findViewById<Button>(R.id.play_missing).setOnClickListener {
            beginSession("story-missing", SOURCE_NETWORK, PATH_MISSING)
        }
        findViewById<Button>(R.id.play_invalid_net).setOnClickListener {
            beginSession("story-invalid", SOURCE_NETWORK, PATH_INVALID)
        }
        findViewById<Button>(R.id.play_gated).setOnClickListener {
            beginSession("story-gated", SOURCE_NETWORK, PATH_GATED)
        }
    }

    override fun onStart() {
        super.onStart()
        val surface = findViewById<PlayerView>(R.id.story_surface)
        surface.useController = false
        surface.keepScreenOn = true
        val player = StoryPlayer(this) { snapshot -> render(snapshot) }
        storyPlayer = player
        surface.player = player.engine()
        openSession(player)
        prepareCurrent()
        findViewById<TextView>(R.id.playback_instance).text =
            getString(R.string.playback_instance_value, player.playerId)
        findViewById<TextView>(R.id.playback_generation).text =
            getString(R.string.playback_generation_value, player.generationId)
        Log.i(TAG, "player created id=${player.playerId} generation=${player.generationId}")
        renderMetrics(analytics.metrics())
        handler.post(refresh)
    }

    override fun onSaveInstanceState(outState: Bundle) {
        storyPlayer?.let { player -> positionMs = player.currentPositionMs() }
        val report = analytics.metrics()
        outState.putLong(KEY_POSITION, positionMs)
        outState.putString(KEY_MEDIA, mediaId)
        outState.putString(KEY_SOURCE, source)
        outState.putString(KEY_PATH, networkPath)
        outState.putString(KEY_EPOCH, PlaybackProcessEpoch.id)
        outState.putString(KEY_SESSION, report.sessionId.ifEmpty { sessionId })
        outState.putLong(KEY_STARTED_AT, report.startedAtMs)
        outState.putLong(KEY_TTFF, report.ttffMs ?: UNKNOWN_METRIC)
        outState.putLong(KEY_ACTIVE, report.activePlaybackMs)
        outState.putInt(KEY_REBUFFER_COUNT, report.rebufferCount)
        outState.putLong(KEY_REBUFFER_MS, report.rebufferMs)
        outState.putBoolean(KEY_FIRST, report.firstFrameRecorded)
        outState.putBoolean(KEY_PLAYED, report.hasPlayed)
        super.onSaveInstanceState(outState)
    }

    override fun onStop() {
        handler.removeCallbacks(refresh)
        val surface = findViewById<PlayerView>(R.id.story_surface)
        val player = storyPlayer
        if (player != null) {
            positionMs = player.currentPositionMs()
            surface.player = null
            player.release()
        }
        storyPlayer = null
        super.onStop()
    }

    override fun onDestroy() {
        if (isFinishing) {
            publish(analytics.closeSession())
        }
        super.onDestroy()
    }

    private fun openSession(player: StoryPlayer) {
        if (analytics.isOpen()) {
            analytics.attachGeneration(player.generationId)
            Log.i(TAG, "playback session mode=attached session=$sessionId")
            return
        }
        if (continueSession) {
            analytics.adoptSession(
                sessionId = sessionId,
                mediaId = mediaId,
                playerGeneration = player.generationId,
                startedAtMs = savedStartedAt,
                ttffMs = if (savedTtff == UNKNOWN_METRIC) null else savedTtff,
                activePlaybackMs = savedActive,
                rebufferCount = savedRebufferCount,
                rebufferMs = savedRebufferMs,
                firstFrameRecorded = savedFirst,
                hasPlayed = savedPlayed,
            )
            continueSession = false
            Log.i(TAG, "playback session mode=adopted session=$sessionId")
            return
        }
        publish(analytics.startSession(sessionId, mediaId, player.generationId))
        Log.i(TAG, "playback session mode=started session=$sessionId")
    }

    private fun beginSession(nextMediaId: String, nextSource: String, path: String) {
        val player = storyPlayer ?: return
        publish(analytics.closeSession())
        mediaId = nextMediaId
        source = nextSource
        networkPath = path
        positionMs = 0
        sessionId = UUID.randomUUID().toString()
        continueSession = false
        publish(analytics.startSession(sessionId, mediaId, player.generationId))
        Log.i(TAG, "playback session mode=started session=$sessionId")
        prepareCurrent()
    }

    private fun prepareCurrent() {
        val player = storyPlayer ?: return
        player.prepare(currentUri(), positionMs)
    }

    private fun currentUri(): Uri {
        return when (source) {
            SOURCE_BROKEN -> brokenUri()
            SOURCE_NETWORK -> Uri.parse("$MEDIA_ORIGIN$networkPath")
            else -> Uri.parse("asset:///$FILE_VALID")
        }
    }

    private fun brokenUri(): Uri {
        val file = File(cacheDir, FILE_BROKEN)
        if (!file.exists()) {
            file.writeText("this file is not a video")
        }
        return Uri.fromFile(file)
    }

    private fun render(snapshot: PlaybackSnapshot) {
        publish(analytics.onSnapshot(snapshot))
        findViewById<TextView>(R.id.playback_state).text =
            getString(R.string.playback_state_value, snapshot.phase.name)
        findViewById<TextView>(R.id.playback_playing).text =
            getString(R.string.playback_playing_value, snapshot.reportedPlaying.toString())
        findViewById<TextView>(R.id.playback_engine).text =
            getString(R.string.playback_engine_value, snapshot.enginePlaying.toString())
        findViewById<TextView>(R.id.playback_position).text =
            getString(R.string.playback_position_value, snapshot.positionMs)
        findViewById<TextView>(R.id.playback_duration).text = if (snapshot.durationMs < 0) {
            getString(R.string.playback_duration_unknown)
        } else {
            getString(R.string.playback_duration_value, snapshot.durationMs)
        }
        findViewById<TextView>(R.id.playback_first_frame).text = if (snapshot.firstFrameRendered) {
            getString(R.string.playback_first_frame_yes)
        } else {
            getString(R.string.playback_first_frame_no)
        }
        findViewById<TextView>(R.id.playback_error).text = if (snapshot.errorMessage == null) {
            getString(R.string.playback_error_none)
        } else {
            getString(R.string.playback_error_value, snapshot.errorMessage)
        }
        renderMetrics(analytics.metrics())
        if (snapshot.enginePlaying && snapshot.positionMs >= lastLoggedPosition + 500) {
            lastLoggedPosition = snapshot.positionMs
            Log.i(
                TAG,
                "playback sample position=${snapshot.positionMs} playing=${snapshot.reportedPlaying} " +
                    "engine=${snapshot.enginePlaying} firstFrame=${snapshot.firstFrameRendered} state=${snapshot.phase} " +
                    "session=$sessionId",
            )
        }
        if (snapshot.phase == PlaybackPhase.ENDED) {
            if (!loggedEnded) {
                loggedEnded = true
                Log.i(TAG, "playback ended position=${snapshot.positionMs}")
            }
        } else {
            loggedEnded = false
        }
    }

    private fun renderMetrics(report: QoeSnapshot) {
        findViewById<TextView>(R.id.playback_session).text =
            getString(R.string.playback_session_value, report.sessionId.ifEmpty { sessionId })
        findViewById<TextView>(R.id.playback_ttff).text = if (report.ttffMs == null) {
            getString(R.string.playback_ttff_unknown)
        } else {
            getString(R.string.playback_ttff_value, report.ttffMs)
        }
        findViewById<TextView>(R.id.playback_rebuffer_count).text =
            getString(R.string.playback_rebuffer_count_value, report.rebufferCount)
        findViewById<TextView>(R.id.playback_rebuffer_ms).text =
            getString(R.string.playback_rebuffer_ms_value, report.rebufferMs)
        val names = analytics.events().takeLast(4).joinToString(" ") { it.event.name }
        findViewById<TextView>(R.id.playback_events).text =
            getString(R.string.playback_events_value, if (names.isEmpty()) "none" else names)
        findViewById<TextView>(R.id.playback_milestone).text = if (report.firstFrameRecorded) {
            getString(R.string.playback_milestone_yes)
        } else {
            getString(R.string.playback_milestone_no)
        }
    }

    private fun publish(entries: List<AnalyticsEntry>) {
        for (entry in entries) {
            Log.i(
                TAG,
                "playback event ${entry.event.name} session=${entry.sessionId} media=${entry.mediaId} category=${entry.errorCategory}",
            )
        }
    }

    companion object {
        private const val TAG = "SDKQualityLab"
        private const val KEY_POSITION = "playback_position"
        private const val KEY_MEDIA = "playback_media"
        private const val KEY_SOURCE = "playback_source"
        private const val KEY_PATH = "playback_path"
        private const val KEY_EPOCH = "playback_epoch"
        private const val KEY_SESSION = "playback_session"
        private const val KEY_STARTED_AT = "playback_started_at"
        private const val KEY_TTFF = "playback_ttff"
        private const val KEY_ACTIVE = "playback_active"
        private const val KEY_REBUFFER_COUNT = "playback_rebuffer_count"
        private const val KEY_REBUFFER_MS = "playback_rebuffer_ms"
        private const val KEY_FIRST = "playback_first_recorded"
        private const val KEY_PLAYED = "playback_has_played"
        private const val REFRESH_MS = 300L
        private const val UNKNOWN_METRIC = -1L
        private const val SOURCE_ASSET = "asset"
        private const val SOURCE_BROKEN = "broken"
        private const val SOURCE_NETWORK = "network"
        private const val MEDIA_ORIGIN = "http://10.0.2.2:8770"
        private const val PATH_NORMAL = "/media/story-motion.mp4"
        private const val PATH_DELAYED = "/media/delayed.mp4"
        private const val PATH_FLAKY = "/media/flaky.mp4"
        private const val PATH_MISSING = "/media/missing.mp4"
        private const val PATH_INVALID = "/media/invalid.mp4"
        private const val PATH_GATED = "/media/gated.mp4"
        private const val MEDIA_ID_VALID = "story-motion"
        private const val MEDIA_ID_BROKEN = "broken-story"
        private const val FILE_VALID = "story-motion.mp4"
        private const val FILE_BROKEN = "broken-story.mp4"
    }
}
