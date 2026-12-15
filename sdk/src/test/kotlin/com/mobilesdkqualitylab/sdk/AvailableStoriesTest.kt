package com.mobilesdkqualitylab.sdk

import org.junit.Assert.assertEquals
import org.junit.Test

class AvailableStoriesTest {

    @Test
    fun `TC-004 empty input returns an empty list`() {
        val stories = emptyList<Story>()

        val result = availableStories(stories, currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-002.6: an empty input has no available stories",
            emptyList<Story>(),
            result,
        )
    }

    @Test
    fun `TC-005 all active stories are included`() {
        val first = Story(id = "first", expiresAtMillis = 1_001L)
        val second = Story(id = "second", expiresAtMillis = 5_000L)
        val stories = listOf(first, second)

        val result = availableStories(stories, currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-002.2: both stories expire after the current time",
            listOf(first, second),
            result,
        )
    }

    @Test
    fun `TC-006 expired stories including the exact boundary are excluded`() {
        val alreadyPast = Story(id = "past", expiresAtMillis = 999L)
        val exactBoundary = Story(id = "boundary", expiresAtMillis = 1_000L)
        val stories = listOf(alreadyPast, exactBoundary)

        val result = availableStories(stories, currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-002.1: current time at or after expiresAtMillis excludes the story",
            emptyList<Story>(),
            result,
        )
    }

    @Test
    fun `TC-007 mixed collection keeps only the active stories`() {
        val active = Story(id = "active", expiresAtMillis = 1_001L)
        val expired = Story(id = "expired", expiresAtMillis = 1_000L)
        val later = Story(id = "later", expiresAtMillis = 2_000L)
        val stories = listOf(active, expired, later)

        val result = availableStories(stories, currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-002.1 and REQ-002.2: expired stories are removed and active stories remain",
            listOf(active, later),
            result,
        )
    }

    @Test
    fun `TC-008 null expiration time is included`() {
        val open = Story(id = "open", expiresAtMillis = null)
        val expired = Story(id = "closed", expiresAtMillis = 500L)
        val stories = listOf(open, expired)

        val result = availableStories(stories, currentTimeMillis = 9_999L)

        assertEquals(
            "REQ-002.3: null means no expiration, so the open story stays available",
            listOf(open),
            result,
        )
    }

    @Test
    fun `TC-009 included stories keep their original relative order`() {
        val zebra = Story(id = "zebra", expiresAtMillis = 5_000L)
        val expired = Story(id = "middle", expiresAtMillis = 1_000L)
        val apple = Story(id = "apple", expiresAtMillis = null)
        val mango = Story(id = "mango", expiresAtMillis = 1_001L)
        val stories = listOf(zebra, expired, apple, mango)

        val result = availableStories(stories, currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-002.4: included ids stay zebra, apple, mango rather than a sorted order",
            listOf(zebra, apple, mango),
            result,
        )
    }

    @Test
    fun `TC-010 caller input collection remains unchanged`() {
        val keep = Story(id = "keep", expiresAtMillis = 2_000L)
        val drop = Story(id = "drop", expiresAtMillis = 1_000L)
        val stories = mutableListOf(keep, drop)
        val snapshotBeforeCall = stories.toList()

        val result = availableStories(stories, currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-002.1: the expired story is absent from the returned list",
            listOf(keep),
            result,
        )
        assertEquals(
            "REQ-002.5: the caller's list still contains the original stories in the original order",
            snapshotBeforeCall,
            stories,
        )
    }
}
