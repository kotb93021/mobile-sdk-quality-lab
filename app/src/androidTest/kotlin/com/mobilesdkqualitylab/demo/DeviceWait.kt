package com.mobilesdkqualitylab.demo

import android.os.SystemClock
import android.widget.TextView
import androidx.test.espresso.Espresso.onView
import androidx.test.espresso.action.ViewActions.click
import androidx.test.espresso.action.ViewActions.scrollTo
import androidx.test.espresso.assertion.ViewAssertions.matches
import androidx.test.espresso.matcher.ViewMatchers.isDisplayed
import androidx.test.espresso.matcher.ViewMatchers.withId
import org.hamcrest.Matchers.allOf

internal fun clickDisplayed(id: Int) {
    try {
        onView(withId(id)).perform(scrollTo(), click())
    } catch (_: androidx.test.espresso.PerformException) {
        onView(allOf(withId(id), isDisplayed())).perform(click())
    }
}

internal fun textOf(id: Int): String {
    val holder = arrayOf("")
    onView(withId(id)).check { view, _ ->
        holder[0] = (view as TextView).text.toString()
    }
    return holder[0]
}

/**
 * Polls a condition until it is true or the bound expires.
 *
 * Media3 does not idle Espresso when a frame is decoded, so playback checks
 * use this bound instead of sleeping for a fixed clip length. Catalog loads
 * that are still in Loading are also observed this way, so an idling resource
 * does not stay busy and block Cancel.
 */
internal fun waitUntil(timeoutMs: Long, probe: () -> Boolean) {
    val deadline = SystemClock.uptimeMillis() + timeoutMs
    var last = "none"
    while (SystemClock.uptimeMillis() < deadline) {
        try {
            if (probe()) {
                return
            }
        } catch (thrown: Throwable) {
            last = thrown.javaClass.simpleName + " " + (thrown.message ?: "")
        }
        SystemClock.sleep(200)
    }
    throw AssertionError("condition not met; last=$last")
}
