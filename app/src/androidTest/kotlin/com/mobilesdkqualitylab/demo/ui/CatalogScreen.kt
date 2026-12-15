package com.mobilesdkqualitylab.demo.ui

/**
 * Locators and interactions for the catalog host screen.
 * Scenario assertions stay in the journey tests.
 */
internal class CatalogScreen(
    private val navigator: DeviceNavigator,
) {
    fun runSmokeCheck() {
        navigator.clickResource("run_smoke_check")
    }

    fun loadStories() {
        navigator.clickResource("load_stories")
    }

    fun openPlayback() {
        navigator.clickResource("open_playback")
    }

    fun smokeStatus(): String = navigator.textOf("smoke_status")

    fun catalogState(): String = navigator.textOf("catalog_state")

    fun catalogCount(): String = navigator.textOf("catalog_count")

    fun catalogRows(): String = navigator.textOf("catalog_rows")

    fun catalogMessage(): String = navigator.textOf("catalog_message")

    fun evaluationTimestamp(): String = navigator.textOf("evaluation_timestamp")

    fun waitForState(expected: String, timeoutMs: Long = 20_000) {
        navigator.waitUntil(timeoutMs, "catalog state $expected") {
            catalogState() == expected
        }
    }
}
