package com.mobilesdkqualitylab.sdk

import org.junit.Assert.assertEquals
import org.junit.Test

class StoriesSdkTest {

    @Test
    fun `TC-011 mixed source returns only the available stories`() {
        val past = Story(id = "past", expiresAtMillis = 999L)
        val boundary = Story(id = "boundary", expiresAtMillis = 1_000L)
        val active = Story(id = "active", expiresAtMillis = 1_001L)
        val open = Story(id = "open", expiresAtMillis = null)
        val sdk = StoriesSDK(
            FixedStorySource(listOf(past, boundary, active, open)),
        )

        val result = sdk.getAvailableStories(currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-003.2: expired and boundary stories are removed; active and null-expiry stories remain",
            listOf(active, open),
            result,
        )
    }

    @Test
    fun `TC-012 empty source returns an empty list`() {
        val sdk = StoriesSDK(FixedStorySource(emptyList()))

        val result = sdk.getAvailableStories(currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-003.3: an empty source has no available stories",
            emptyList<Story>(),
            result,
        )
    }

    @Test
    fun `TC-013 the same SDK uses each caller-supplied timestamp`() {
        val early = Story(id = "early", expiresAtMillis = 1_000L)
        val later = Story(id = "later", expiresAtMillis = 2_000L)
        val open = Story(id = "open", expiresAtMillis = null)
        val sdk = StoriesSDK(FixedStorySource(listOf(early, later, open)))

        val beforeEarlyExpiry = sdk.getAvailableStories(currentTimeMillis = 999L)
        val atEarlyExpiry = sdk.getAvailableStories(currentTimeMillis = 1_000L)
        val atLaterExpiry = sdk.getAvailableStories(currentTimeMillis = 2_000L)

        assertEquals(
            "REQ-003.4: at 999 both dated stories are still before their expiry",
            listOf(early, later, open),
            beforeEarlyExpiry,
        )
        assertEquals(
            "REQ-003.4: at 1000 the early story is on the expiry boundary and is excluded",
            listOf(later, open),
            atEarlyExpiry,
        )
        assertEquals(
            "REQ-003.4: at 2000 both dated stories are expired and only the null-expiry story remains",
            listOf(open),
            atLaterExpiry,
        )
    }

    @Test
    fun `TC-014 each request loads the source once and uses that response`() {
        val first = Story(id = "first", expiresAtMillis = null)
        val secondExpired = Story(id = "second-expired", expiresAtMillis = 1_000L)
        val secondActive = Story(id = "second-active", expiresAtMillis = 5_000L)
        val source = SequenceStorySource(
            listOf(
                listOf(first),
                listOf(secondExpired, secondActive),
            ),
        )
        val sdk = StoriesSDK(source)

        val firstResult = sdk.getAvailableStories(currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-003.5: the first request calls the source once",
            1,
            source.callCount,
        )
        assertEquals(
            "REQ-003.5: the first request returns the first source payload",
            listOf(first),
            firstResult,
        )

        val secondResult = sdk.getAvailableStories(currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-003.5: the second request calls the source one more time",
            2,
            source.callCount,
        )
        assertEquals(
            "REQ-003.5: the second request returns the new payload after filtering",
            listOf(secondActive),
            secondResult,
        )
    }

    @Test
    fun `TC-015 separate SDK instances use their own injected sources`() {
        val alphaKeep = Story(id = "alpha-keep", expiresAtMillis = 5_000L)
        val alphaDrop = Story(id = "alpha-drop", expiresAtMillis = 1_000L)
        val betaKeep = Story(id = "beta-keep", expiresAtMillis = null)
        val alpha = StoriesSDK(FixedStorySource(listOf(alphaDrop, alphaKeep)))
        val beta = StoriesSDK(FixedStorySource(listOf(betaKeep)))

        val alphaResult = alpha.getAvailableStories(currentTimeMillis = 1_000L)
        val betaResult = beta.getAvailableStories(currentTimeMillis = 1_000L)
        val alphaAgain = alpha.getAvailableStories(currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-003.6: the alpha instance returns only its own available story",
            listOf(alphaKeep),
            alphaResult,
        )
        assertEquals(
            "REQ-003.6: the beta instance returns its own story",
            listOf(betaKeep),
            betaResult,
        )
        assertEquals(
            "REQ-003.6: a later alpha request is unchanged by the beta instance",
            listOf(alphaKeep),
            alphaAgain,
        )
    }
}

private class FixedStorySource(
    private val stories: List<Story>,
) : StorySource {
    override fun loadStories(): List<Story> = stories
}

private class SequenceStorySource(
    private val responses: List<List<Story>>,
) : StorySource {
    var callCount: Int = 0
        private set

    override fun loadStories(): List<Story> {
        val response = responses[callCount]
        callCount += 1
        return response
    }
}
