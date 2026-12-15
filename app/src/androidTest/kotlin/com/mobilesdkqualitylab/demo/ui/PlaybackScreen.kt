package com.mobilesdkqualitylab.demo.ui

/**
 * Locators and interactions for the playback screen.
 * Scenario assertions stay in the journey tests.
 */
internal class PlaybackScreen(
    private val navigator: DeviceNavigator,
) {
    fun play() {
        navigator.clickResource("play_story")
    }

    fun pause() {
        navigator.clickResource("pause_story")
    }

    fun seekDemo() {
        navigator.clickResource("seek_story")
    }

    fun playBroken() {
        navigator.clickResource("play_broken")
    }

    fun playValid() {
        navigator.clickResource("play_valid")
    }

    fun state(): String = navigator.textOf("playback_state")

    fun playing(): String = navigator.textOf("playback_playing")

    fun enginePlaying(): String = navigator.textOf("playback_engine")

    fun positionLabel(): String = navigator.textOf("playback_position")

    fun durationLabel(): String = navigator.textOf("playback_duration")

    fun errorLabel(): String = navigator.textOf("playback_error")

    fun firstFrame(): String = navigator.textOf("playback_first_frame")

    fun positionMs(): Long {
        val match = Regex("""Position: (-?\d+) ms""").find(positionLabel())
            ?: throw AssertionError("position label was ${positionLabel()}")
        return match.groupValues[1].toLong()
    }

    fun waitForReady(timeoutMs: Long = 20_000) {
        navigator.waitUntil(timeoutMs, "playback READY") {
            state() == "State: READY"
        }
    }

    fun waitForPlaying(timeoutMs: Long = 10_000) {
        navigator.waitUntil(timeoutMs, "playback playing") {
            playing() == "Playing: true"
        }
    }

    fun waitForPaused(timeoutMs: Long = 10_000) {
        navigator.waitUntil(timeoutMs, "playback paused") {
            playing() == "Playing: false"
        }
    }
}
