package com.mobilesdkqualitylab.demo

import android.content.Intent
import androidx.test.core.app.ActivityScenario
import androidx.test.espresso.Espresso.onView
import androidx.test.espresso.assertion.ViewAssertions.matches
import androidx.test.espresso.matcher.ViewMatchers.isDisplayed
import androidx.test.espresso.matcher.ViewMatchers.withId
import androidx.test.espresso.matcher.ViewMatchers.withText
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/**
 * Device UI checks. Tests that set [CatalogLoadOverride] do not use HTTP.
 * INS-004 and INS-006 do use the debug client's real HTTP path.
 */
@RunWith(AndroidJUnit4::class)
class HostInstrumentationTest {
    @After
    fun clearOverride() {
        CatalogLoadOverride.source = null
    }

    @Test
    fun ins001InitialHostState() {
        ActivityScenario.launch(MainActivity::class.java).use {
            onView(withId(R.id.catalog_state)).check(matches(withText("Catalog state: Idle")))
            onView(withId(R.id.catalog_operation)).check(matches(withText("Operation: none")))
            onView(withId(R.id.smoke_status)).check(matches(withText("Smoke check: NOT RUN")))
            onView(withId(R.id.build_variant)).check(matches(withText("Build Variant: debug")))
            onView(withId(R.id.application_info)).check(matches(withText("Application: com.mobilesdkqualitylab.demo 0.1.0 (1)")))
        }
    }

    @Test
    fun ins002SmokeCheckMatchesTheExpiryCases() {
        ActivityScenario.launch(MainActivity::class.java).use {
            clickDisplayed(R.id.run_smoke_check)
            onView(withId(R.id.smoke_status)).check(matches(withText(SMOKE_TEXT)))
        }
    }

    @Test
    fun ins003SecondSmokeCheckDoesNotDuplicateLines() {
        ActivityScenario.launch(MainActivity::class.java).use {
            clickDisplayed(R.id.run_smoke_check)
            clickDisplayed(R.id.run_smoke_check)
            val shown = textOf(R.id.smoke_status)
            assertEquals(SMOKE_TEXT, shown)
            assertEquals(1, shown.split("AND-001").size - 1)
        }
    }

    @Test
    fun ins004TrainingCatalogShowsTheSeedOrder() {
        val intent = Intent(targetContext(), MainActivity::class.java)
            .putExtra(EXTRA_CATALOG_TARGET, "training")
        ActivityScenario.launch<MainActivity>(intent).use {
            clickDisplayed(R.id.load_stories)
            waitUntil(20_000) { textOf(R.id.catalog_state) == "Catalog state: Content" }
            assertEquals("Evaluation timestamp: 1000", textOf(R.id.evaluation_timestamp))
            assertEquals("Available stories: 2", textOf(R.id.catalog_count))
            assertEquals(
                "id=story-001 expiresAtMillis=5000\nid=story-002 expiresAtMillis=null",
                textOf(R.id.catalog_rows),
            )
        }
    }

    @Test
    fun ins005EmptySuccessIsNotAnError() {
        CatalogLoadOverride.source = CatalogLoadSource { _, _ -> CatalogUiState.Empty }
        ActivityScenario.launch(MainActivity::class.java).use {
            clickDisplayed(R.id.load_stories)
            waitUntil(8_000) { textOf(R.id.catalog_state) == "Catalog state: Empty" }
            onView(withId(R.id.catalog_message)).check(matches(withText(CATALOG_EMPTY_MESSAGE)))
            assertFalse(textOf(R.id.catalog_state).contains("Error"))
        }
    }

    @Test
    fun ins006FailureIsErrorNotEmpty() {
        val intent = Intent(targetContext(), MainActivity::class.java)
            .putExtra(EXTRA_CATALOG_TARGET, "unavailable")
        ActivityScenario.launch<MainActivity>(intent).use {
            clickDisplayed(R.id.load_stories)
            waitUntil(20_000) { textOf(R.id.catalog_state) == "Catalog state: Error" }
            onView(withId(R.id.catalog_message)).check(matches(withText(CATALOG_ERROR_MESSAGE)))
            assertFalse(textOf(R.id.catalog_rows).contains("id="))
        }
    }

    @Test
    fun catalogStateViewIsPresentEvenWhenTheMessageIsWrong() {
        val intent = Intent(targetContext(), MainActivity::class.java)
            .putExtra(EXTRA_CATALOG_TARGET, "unavailable")
        ActivityScenario.launch<MainActivity>(intent).use {
            clickDisplayed(R.id.load_stories)
            waitUntil(20_000) {
                val state = textOf(R.id.catalog_state)
                state == "Catalog state: Error" || state == "Catalog state: Empty"
            }
            onView(withId(R.id.catalog_state)).check(matches(isDisplayed()))
        }
    }

    @Test
    fun ins007RecoveryReplacesTheErrorWithFreshRows() {
        var calls = 0
        CatalogLoadOverride.source = CatalogLoadSource { _, _ ->
            calls += 1
            if (calls == 1) {
                CatalogUiState.Error(CATALOG_ERROR_MESSAGE)
            } else {
                CatalogUiState.Content(listOf(CatalogStory("story-active", 5000L)))
            }
        }
        ActivityScenario.launch(MainActivity::class.java).use {
            clickDisplayed(R.id.load_stories)
            waitUntil(8_000) { textOf(R.id.catalog_state) == "Catalog state: Error" }
            clickDisplayed(R.id.load_stories)
            waitUntil(8_000) { textOf(R.id.catalog_rows) == "id=story-active expiresAtMillis=5000" }
            assertEquals("Catalog state: Content", textOf(R.id.catalog_state))
        }
    }

    @Test
    fun ins008RecreationKeepsTheLoadedRows() {
        CatalogLoadOverride.source = CatalogLoadSource { _, _ ->
            CatalogUiState.Content(listOf(CatalogStory("story-open", null), CatalogStory("story-active", 8000L)))
        }
        ActivityScenario.launch(MainActivity::class.java).use { scenario ->
            clickDisplayed(R.id.load_stories)
            waitUntil(8_000) { textOf(R.id.catalog_state) == "Catalog state: Content" }
            val before = textOf(R.id.catalog_rows)
            scenario.recreate()
            assertEquals(before, textOf(R.id.catalog_rows))
            assertEquals("Catalog state: Content", textOf(R.id.catalog_state))
        }
    }

    @Test
    fun ins009RecreationDuringLoadKeepsOneOperation() {
        val release = CountDownLatch(1)
        CatalogLoadOverride.source = CatalogLoadSource { _, _ ->
            // The worker must outlast the UI steps. An assertion here crashes the process.
            if (!release.await(20, TimeUnit.SECONDS)) {
                return@CatalogLoadSource CatalogUiState.Error("the test did not release the held load")
            }
            CatalogUiState.Content(listOf(CatalogStory("story-held", 5000L)))
        }
        ActivityScenario.launch(MainActivity::class.java).use { scenario ->
            clickDisplayed(R.id.load_stories)
            waitUntil(8_000) { textOf(R.id.catalog_state) == "Catalog state: Loading" }
            val operation = textOf(R.id.catalog_operation)
            scenario.recreate()
            assertEquals("Catalog state: Loading", textOf(R.id.catalog_state))
            assertEquals(operation, textOf(R.id.catalog_operation))
            release.countDown()
            waitUntil(8_000) { textOf(R.id.catalog_rows) == "id=story-held expiresAtMillis=5000" }
        }
    }

    @Test
    fun ins010CancelDropsTheLateResult() {
        val started = CountDownLatch(1)
        val release = CountDownLatch(1)
        CatalogLoadOverride.source = CatalogLoadSource { _, call ->
            started.countDown()
            // Cancel plus the Loading check exceeded 8 seconds on this emulator.
            // A failed assertion on this executor crashed the instrumentation process.
            if (!release.await(20, TimeUnit.SECONDS)) {
                return@CatalogLoadSource CatalogUiState.Error("the test did not release the cancelled load")
            }
            if (call.isCancelled()) {
                CatalogUiState.Content(listOf(CatalogStory("obsolete", 1L)))
            } else {
                CatalogUiState.Content(listOf(CatalogStory("fresh", 1L)))
            }
        }
        ActivityScenario.launch(MainActivity::class.java).use {
            clickDisplayed(R.id.load_stories)
            assertTrue(started.await(8, TimeUnit.SECONDS))
            waitUntil(8_000) { textOf(R.id.catalog_state) == "Catalog state: Loading" }
            clickDisplayed(R.id.cancel_load)
            release.countDown()
            waitUntil(8_000) { textOf(R.id.catalog_state) == "Catalog state: Idle" }
            assertEquals("", textOf(R.id.catalog_rows))
            assertFalse(textOf(R.id.catalog_rows).contains("obsolete"))
        }
    }

    private fun targetContext() = androidx.test.platform.app.InstrumentationRegistry.getInstrumentation().targetContext

    companion object {
        private val SMOKE_TEXT = """
            PASS AND-001 expected=false actual=false currentTime=999 expiryTime=1000
            PASS AND-002 expected=true actual=true currentTime=1000 expiryTime=1000
            PASS AND-003 expected=true actual=true currentTime=1001 expiryTime=1000
            Aggregate: PASS
        """.trimIndent()
    }
}
