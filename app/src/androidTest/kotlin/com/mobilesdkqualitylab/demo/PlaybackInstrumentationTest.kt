package com.mobilesdkqualitylab.demo

import android.app.Activity
import android.app.Application
import android.content.Intent
import android.os.Bundle
import android.os.SystemClock
import android.view.View
import android.widget.TextView
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicReference
import kotlin.math.abs

/**
 * Real Media3 playback of the debug asset. These tests do not replace the
 * player with a fake.
 *
 * [androidx.test.core.app.ActivityScenario] waits until the main looper is
 * empty before it returns from launch, recreate, or onActivity. Preparing this
 * file queues a Choreographer frame callback, so those calls do not return on
 * this device. The activity is started from the app context, which is allowed
 * for a non-exported activity inside the same process. [Activity.recreate] is
 * the configuration-change call. It is not process death.
 *
 * Reads and taps use [Activity.runOnUiThread]. That posts one message and does
 * not require an empty queue. [View.performClick] runs the production listener.
 */
@RunWith(AndroidJUnit4::class)
class PlaybackInstrumentationTest {
    @Test
    fun ins011PrepareIsPausedWithTheLocalDuration() {
        withPlayback { holder ->
            waitUntil(15_000) { shown(holder, R.id.playback_state) == "State: READY" }
            assertEquals("Playing: false", shown(holder, R.id.playback_playing))
            assertEquals("Duration: 12000 ms", shown(holder, R.id.playback_duration))
            assertEquals("Error: none", shown(holder, R.id.playback_error))
            assertTrue(position(holder) <= 750)
        }
    }

    @Test
    fun ins012PlayThenPauseAdvancesAndHolds() {
        withPlayback { holder ->
            waitUntil(15_000) { shown(holder, R.id.playback_state) == "State: READY" }
            tap(holder, R.id.play_story)
            waitUntil(8_000) { shown(holder, R.id.playback_playing) == "Playing: true" }
            assertEquals("First frame: yes", shown(holder, R.id.playback_first_frame))
            assertEquals("Engine playing: true", shown(holder, R.id.playback_engine))
            // Wait for measurable progress before pause so the hold assertion is not
            // racing a sub-200ms first sample on a slow emulator frame.
            waitUntil(8_000) { position(holder) >= 200 }
            tap(holder, R.id.pause_story)
            waitUntil(8_000) { shown(holder, R.id.playback_playing) == "Playing: false" }
            val paused = position(holder)
            assertTrue("position was $paused", paused >= 200)
            SystemClock.sleep(400)
            assertTrue(abs(position(holder) - paused) <= 400)
            assertEquals("Engine playing: false", shown(holder, R.id.playback_engine))
        }
    }

    @Test
    fun ins013SeekLandsNearTwoSeconds() {
        withPlayback { holder ->
            waitUntil(15_000) { shown(holder, R.id.playback_state) == "State: READY" }
            tap(holder, R.id.seek_story)
            waitUntil(8_000) { abs(position(holder) - 2_000) <= 750 }
            assertEquals("Playing: false", shown(holder, R.id.playback_playing))
        }
    }

    @Test
    fun ins014RecreationRestoresThePausedPosition() {
        withPlayback { holder ->
            waitUntil(15_000) { shown(holder, R.id.playback_state) == "State: READY" }
            tap(holder, R.id.seek_story)
            waitUntil(8_000) { abs(position(holder) - 2_000) <= 750 }
            val before = position(holder)
            val playerBefore = shown(holder, R.id.playback_instance)
            onPlaybackThread(holder) { activity ->
                activity.recreate()
                ""
            }
            waitUntil(15_000) {
                shown(holder, R.id.playback_state) == "State: READY" &&
                    shown(holder, R.id.playback_instance) != playerBefore
            }
            assertEquals("Playing: false", shown(holder, R.id.playback_playing))
            assertTrue(abs(position(holder) - before) <= 750)
        }
    }

    @Test
    fun ins015BrokenFileThenValidFile() {
        withPlayback { holder ->
            waitUntil(15_000) { shown(holder, R.id.playback_state) == "State: READY" }
            tap(holder, R.id.play_broken)
            waitUntil(12_000) { shown(holder, R.id.playback_error).contains("PARSING") }
            assertEquals("Playing: false", shown(holder, R.id.playback_playing))
            tap(holder, R.id.play_valid)
            waitUntil(12_000) {
                shown(holder, R.id.playback_error) == "Error: none" &&
                    shown(holder, R.id.playback_state) == "State: READY"
            }
            assertEquals("Duration: 12000 ms", shown(holder, R.id.playback_duration))
        }
    }

    private fun withPlayback(block: (PlaybackHolder) -> Unit) {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val app = instrumentation.targetContext.applicationContext as Application
        val holder = PlaybackHolder()
        app.registerActivityLifecycleCallbacks(holder)
        val intent = Intent(instrumentation.targetContext, PlaybackActivity::class.java)
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        instrumentation.targetContext.startActivity(intent)
        try {
            waitUntil(8_000) { holder.current.get() != null }
            block(holder)
        } finally {
            val activity = holder.current.get()
            if (activity != null) {
                activity.runOnUiThread { activity.finish() }
            }
            val deadline = SystemClock.uptimeMillis() + 3_000
            while (holder.current.get() != null && SystemClock.uptimeMillis() < deadline) {
                SystemClock.sleep(50)
            }
            app.unregisterActivityLifecycleCallbacks(holder)
        }
    }

    private fun shown(holder: PlaybackHolder, id: Int): String {
        return onPlaybackThread(holder) { activity ->
            activity.findViewById<TextView>(id).text.toString()
        }
    }

    private fun tap(holder: PlaybackHolder, id: Int) {
        onPlaybackThread(holder) { activity ->
            val view = activity.findViewById<View>(id)
            view.requestRectangleOnScreen(android.graphics.Rect(0, 0, view.width, view.height), true)
            view.performClick()
            ""
        }
    }

    private fun position(holder: PlaybackHolder): Int {
        val match = Regex("(-?\\d+)").find(shown(holder, R.id.playback_position))
        return match?.groupValues?.get(1)?.toInt() ?: error("no position")
    }

    private fun onPlaybackThread(holder: PlaybackHolder, read: (PlaybackActivity) -> String): String {
        val activity = holder.current.get() ?: error("playback activity is not resumed")
        val value = AtomicReference<String>()
        val failure = AtomicReference<Throwable>()
        val done = CountDownLatch(1)
        activity.runOnUiThread {
            try {
                value.set(read(activity))
            } catch (thrown: Throwable) {
                failure.set(thrown)
            } finally {
                done.countDown()
            }
        }
        if (!done.await(15, TimeUnit.SECONDS)) {
            error("main thread did not finish the playback action")
        }
        failure.get()?.let { throw it }
        return value.get()
    }
}

private class PlaybackHolder : Application.ActivityLifecycleCallbacks {
    val current: AtomicReference<PlaybackActivity?> = AtomicReference(null)

    override fun onActivityResumed(activity: Activity) {
        if (activity is PlaybackActivity) {
            current.set(activity)
        }
    }

    override fun onActivityPaused(activity: Activity) {
        if (activity === current.get()) {
            current.set(null)
        }
    }

    override fun onActivityCreated(activity: Activity, savedInstanceState: Bundle?) = Unit

    override fun onActivityStarted(activity: Activity) = Unit

    override fun onActivityStopped(activity: Activity) = Unit

    override fun onActivitySaveInstanceState(activity: Activity, outState: Bundle) = Unit

    override fun onActivityDestroyed(activity: Activity) = Unit
}
