package com.mobilesdkqualitylab.sdk

import org.junit.Assert.assertEquals
import org.junit.Assert.assertSame
import org.junit.Assert.assertThrows
import org.junit.Test

class StoryLoadTest {

    @Test
    fun `TC-016 successful mixed content returns the filtered stories`() {
        val past = Story(id = "past", expiresAtMillis = 999L)
        val boundary = Story(id = "boundary", expiresAtMillis = 1_000L)
        val active = Story(id = "active", expiresAtMillis = 1_001L)
        val open = Story(id = "open", expiresAtMillis = null)
        val source = FixedListSource(listOf(past, boundary, active, open))
        val sdk = StoriesSDK(source)

        val result = sdk.loadAvailableStories(currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-004.1: Success contains the active story and the null-expiry story",
            StoryLoadResult.Success(listOf(active, open)),
            result,
        )
        assertEquals(
            "REQ-004.5: a successful request attempts the source once",
            1,
            source.attemptCount,
        )
    }

    @Test
    fun `TC-017 empty successful content is Success`() {
        val source = FixedListSource(emptyList())
        val sdk = StoriesSDK(source)

        val result = sdk.loadAvailableStories(currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-004.2: an empty source is Success with an empty list, not Failure",
            StoryLoadResult.Success(emptyList()),
            result,
        )
        assertEquals(
            "REQ-004.5: an empty successful request still attempts the source once",
            1,
            source.attemptCount,
        )
    }

    @Test
    fun `TC-018 expected source failure returns Failure`() {
        val sdk = StoriesSDK(ThrowingSource(StorySourceException("source unavailable")))

        val result = sdk.loadAvailableStories(currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-004.3: StorySourceException is an expected operational failure",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test
    fun `TC-019 unexpected exception propagates`() {
        val defect = IllegalStateException("unexpected defect")
        val sdk = StoriesSDK(ThrowingSource(defect))

        val thrown = assertThrows(IllegalStateException::class.java) {
            sdk.loadAvailableStories(currentTimeMillis = 1_000L)
        }

        assertSame(
            "REQ-004.4: the same unexpected exception leaves the SDK",
            defect,
            thrown,
        )
    }

    @Test
    fun `TC-020 a failed load is one attempted source call`() {
        val source = AttemptCountingSource(StorySourceException("attempted and failed"))
        val sdk = StoriesSDK(source)

        val result = sdk.loadAvailableStories(currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-004.3: the expected exception becomes Failure",
            StoryLoadResult.Failure,
            result,
        )
        assertEquals(
            "REQ-004.5: the failed request still attempted the source once",
            1,
            source.attemptCount,
        )
    }

    @Test
    fun `TC-021 a later request can succeed after a source failure`() {
        val recovered = Story(id = "recovered", expiresAtMillis = 5_000L)
        val expired = Story(id = "expired", expiresAtMillis = 1_000L)
        val source = FailThenReturnSource(
            failure = StorySourceException("first attempt failed"),
            nextStories = listOf(expired, recovered),
        )
        val sdk = StoriesSDK(source)

        val first = sdk.loadAvailableStories(currentTimeMillis = 1_000L)
        val second = sdk.loadAvailableStories(currentTimeMillis = 1_000L)

        assertEquals(
            "REQ-004.3: the first request reports Failure",
            StoryLoadResult.Failure,
            first,
        )
        assertEquals(
            "REQ-004.6: the second request returns the fresh filtered payload",
            StoryLoadResult.Success(listOf(recovered)),
            second,
        )
        assertEquals(
            "REQ-004.5 and REQ-004.6: the two requests made two source attempts",
            2,
            source.attemptCount,
        )
    }

    @Test
    fun `TC-022 legacy getAvailableStories propagates StorySourceException`() {
        val failure = StorySourceException("legacy caller sees the exception")
        val sdk = StoriesSDK(ThrowingSource(failure))

        val thrown = assertThrows(StorySourceException::class.java) {
            sdk.getAvailableStories(currentTimeMillis = 1_000L)
        }

        assertSame(
            "REQ-004.7: the legacy method does not convert the exception into Failure",
            failure,
            thrown,
        )
    }
}

private class FixedListSource(
    private val stories: List<Story>,
) : StorySource {
    var attemptCount: Int = 0
        private set

    override fun loadStories(): List<Story> {
        attemptCount += 1
        return stories
    }
}

private class ThrowingSource(
    private val failure: Throwable,
) : StorySource {
    override fun loadStories(): List<Story> = throw failure
}

private class AttemptCountingSource(
    private val failure: StorySourceException,
) : StorySource {
    var attemptCount: Int = 0
        private set

    override fun loadStories(): List<Story> {
        attemptCount += 1
        throw failure
    }
}

private class FailThenReturnSource(
    private val failure: StorySourceException,
    private val nextStories: List<Story>,
) : StorySource {
    var attemptCount: Int = 0
        private set

    override fun loadStories(): List<Story> {
        attemptCount += 1
        if (attemptCount == 1) {
            throw failure
        }
        return nextStories
    }
}
