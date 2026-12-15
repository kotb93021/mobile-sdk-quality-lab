package com.mobilesdkqualitylab.demo

import androidx.test.ext.junit.runners.AndroidJUnit4
import com.mobilesdkqualitylab.demo.ui.CatalogScreen
import com.mobilesdkqualitylab.demo.ui.DeviceNavigator
import com.mobilesdkqualitylab.demo.ui.PlaybackScreen
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import kotlin.math.abs

/**
 * Black-box user journeys driven by UI Automator.
 *
 * These tests inject taps through the accessibility layer. They do not call
 * [android.view.View.performClick]. They also do not claim process death:
 * the instrumentation process cannot survive killing its target.
 */
@RunWith(AndroidJUnit4::class)
class MobileJourneyTest {
    private lateinit var navigator: DeviceNavigator
    private lateinit var catalog: CatalogScreen
    private lateinit var playback: PlaybackScreen

    @Before
    fun setUp() {
        CatalogLoadOverride.source = null
        navigator = DeviceNavigator()
        catalog = CatalogScreen(navigator)
        playback = PlaybackScreen(navigator)
    }

    @After
    fun tearDown() {
        CatalogLoadOverride.source = null
    }

    @Test
    fun mob001LaunchAndRunSdkSmokeCheck() {
        navigator.launchCatalog()
        assertEquals("Smoke check: NOT RUN", catalog.smokeStatus())
        catalog.runSmokeCheck()
        navigator.waitUntil(8_000, "smoke aggregate") {
            catalog.smokeStatus().contains("Aggregate: PASS")
        }
        val shown = catalog.smokeStatus()
        assertTrue(shown.contains("PASS AND-001 expected=false actual=false currentTime=999 expiryTime=1000"))
        assertTrue(shown.contains("PASS AND-002 expected=true actual=true currentTime=1000 expiryTime=1000"))
        assertTrue(shown.contains("PASS AND-003 expected=true actual=true currentTime=1001 expiryTime=1000"))
        assertEquals(1, shown.split("AND-001").size - 1)
    }

    @Test
    fun mob002LoadRealCatalogAndVerifyExactOrder() {
        navigator.launchCatalog("training")
        catalog.loadStories()
        catalog.waitForState("Catalog state: Content", 25_000)
        assertEquals("Evaluation timestamp: 1000", catalog.evaluationTimestamp())
        assertEquals("Available stories: 2", catalog.catalogCount())
        assertEquals(
            "id=story-001 expiresAtMillis=5000\nid=story-002 expiresAtMillis=null",
            catalog.catalogRows(),
        )
    }

    @Test
    fun mob003OpenPlaybackAndEstablishProgress() {
        navigator.launchCatalog()
        catalog.openPlayback()
        playback.waitForReady(25_000)
        assertEquals("Duration: 12000 ms", playback.durationLabel())
        assertEquals("Playing: false", playback.playing())
        // Capture progress from the accessibility tree while play is in flight.
        // Scrolling to the Play control can clip the top labels, so this wait
        // matches either on-screen Playing text or an advanced Position label.
        playback.play()
        navigator.waitUntil(15_000, "playback progress") {
            val playing = runCatching { playback.playing() }.getOrDefault("")
            val engine = runCatching { playback.enginePlaying() }.getOrDefault("")
            val position = runCatching { playback.positionMs() }.getOrDefault(-1L)
            (playing == "Playing: true" && engine == "Engine playing: true") || position >= 200
        }
        val advanced = runCatching { playback.positionMs() }.getOrDefault(-1L)
        assertTrue("expected progress, position=$advanced", advanced >= 200)
        playback.pause()
        navigator.waitUntil(10_000, "playback paused") {
            runCatching { playback.playing() }.getOrDefault("") == "Playing: false"
        }
        val paused = playback.positionMs()
        assertTrue("advanced=$advanced paused=$paused", paused >= 200)
    }

    @Test
    fun mob004BackgroundAndReturnRestoresPausedPosition() {
        navigator.launchCatalog()
        catalog.openPlayback()
        playback.waitForReady(25_000)
        playback.seekDemo()
        navigator.waitUntil(10_000, "seek near 2000") {
            abs(playback.positionMs() - 2_000) <= 750
        }
        playback.waitForPaused(8_000)
        val before = playback.positionMs()
        navigator.pressHome()
        navigator.resumeApp()
        navigator.waitUntil(20_000, "playback after home") {
            playback.state().startsWith("State:")
        }
        assertEquals("Playing: false", playback.playing())
        assertTrue(
            "restored ${playback.positionMs()} from $before",
            abs(playback.positionMs() - before) <= 750,
        )
    }

    @Test
    fun mob005NavigateBackFromPlaybackToCatalog() {
        navigator.launchCatalog("training")
        catalog.loadStories()
        catalog.waitForState("Catalog state: Content", 25_000)
        catalog.openPlayback()
        playback.waitForReady(25_000)
        assertTrue(navigator.hasResource("playback_state"))
        navigator.pressBack()
        navigator.waitUntil(12_000, "left playback") {
            navigator.currentPackage() == DeviceNavigator.PACKAGE &&
                !navigator.hasResource("playback_state")
        }
        // Prefer Until on the exact catalog sentence. Scroll only if the
        // catalog labels are not yet visible after the activity transition.
        if (!navigator.hasResource("catalog_state")) {
            navigator.scrollToTop()
        }
        navigator.waitForResourceText("catalog_state", "Catalog state: Content", 12_000)
        assertEquals("Available stories: 2", catalog.catalogCount())
        assertTrue(catalog.catalogRows().contains("id=story-001"))
    }

    @Test
    fun mob006CatalogFailureThenRecover() {
        navigator.launchCatalog("unavailable")
        catalog.loadStories()
        catalog.waitForState("Catalog state: Error", 25_000)
        assertEquals("The catalog could not be loaded.", catalog.catalogMessage())
        assertFalse(catalog.catalogRows().contains("id="))

        navigator.launchCatalog("training")
        catalog.loadStories()
        catalog.waitForState("Catalog state: Content", 25_000)
        assertEquals(
            "id=story-001 expiresAtMillis=5000\nid=story-002 expiresAtMillis=null",
            catalog.catalogRows(),
        )
    }
}
