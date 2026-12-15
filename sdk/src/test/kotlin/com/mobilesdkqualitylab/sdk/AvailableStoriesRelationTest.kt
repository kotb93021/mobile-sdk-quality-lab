package com.mobilesdkqualitylab.sdk

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Deterministic relations for [availableStories].
 *
 * These are fixed examples. They are not a randomized property-based suite.
 * TC-009 already checks that included stories keep an unsorted source order,
 * so this class does not repeat that fixture.
 */
class AvailableStoriesRelationTest {

    @Test
    fun `TC-063 advancing time does not bring an unavailable story back`() {
        val expired = Story(id = "expired", expiresAtMillis = 100L)
        val boundary = Story(id = "boundary", expiresAtMillis = 1_000L)
        val active = Story(id = "active", expiresAtMillis = 5_000L)
        val open = Story(id = "open", expiresAtMillis = null)
        val catalog = listOf(expired, boundary, active, open)

        val atEarly = availableStories(catalog, currentTimeMillis = 500L)
        val atBoundary = availableStories(catalog, currentTimeMillis = 1_000L)
        val atActiveExpiry = availableStories(catalog, currentTimeMillis = 5_000L)

        assertEquals(
            "REQ-002: at 500 the boundary story, the later story, and the null-expiry story are available",
            listOf(boundary, active, open),
            atEarly,
        )
        assertEquals(
            "REQ-002: at 1000 the boundary story has expired and the later story remains",
            listOf(active, open),
            atBoundary,
        )
        assertEquals(
            "REQ-002: at 5000 only the null-expiry story remains",
            listOf(open),
            atActiveExpiry,
        )

        assertUnavailableStoriesStayUnavailable(atEarly, atBoundary)
        assertUnavailableStoriesStayUnavailable(atBoundary, atActiveExpiry)
        assertUnavailableStoriesStayUnavailable(atEarly, atActiveExpiry)
    }

    @Test
    fun `TC-064 filtering the filtered catalog again keeps the same stories`() {
        val expired = Story(id = "expired", expiresAtMillis = 100L)
        val boundary = Story(id = "boundary", expiresAtMillis = 1_000L)
        val active = Story(id = "active", expiresAtMillis = 5_000L)
        val open = Story(id = "open", expiresAtMillis = null)
        val catalog = listOf(expired, boundary, active, open)

        val once = availableStories(catalog, currentTimeMillis = 1_000L)
        val twice = availableStories(once, currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-002: the first filter keeps the later story and the null-expiry story",
            listOf(active, open),
            once,
        )
        assertEquals(
            "REQ-002: filtering that result again at the same time keeps the same list",
            once,
            twice,
        )
    }

    private fun assertUnavailableStoriesStayUnavailable(
        earlier: List<Story>,
        later: List<Story>,
    ) {
        val earlierIds = earlier.map { it.id }.toSet()
        val returnedIds = later.map { it.id }
        for (id in returnedIds) {
            assertTrue(
                "REQ-002: $id is present later, so it must already have been present earlier",
                id in earlierIds,
            )
        }
    }
}
