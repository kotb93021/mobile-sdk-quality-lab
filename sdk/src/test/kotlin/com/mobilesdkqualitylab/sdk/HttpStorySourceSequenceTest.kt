package com.mobilesdkqualitylab.sdk

import java.net.InetAddress
import java.util.concurrent.TimeUnit
import mockwebserver3.MockResponse
import mockwebserver3.MockWebServer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test

/**
 * Three requests on one SDK instance. The SDK does not store the previous catalog.
 * This is a sequence of calls, not a model of a video player.
 */
class HttpStorySourceSequenceTest {
    private lateinit var server: MockWebServer

    @Before
    fun startServer() {
        server = MockWebServer()
        server.start(InetAddress.getByName("127.0.0.1"), 0)
    }

    @After
    fun stopServer() {
        server.close()
    }

    @Test(timeout = 20_000)
    fun `TC-072 success then HTTP 500 then a different success`() {
        val storyA = Story(id = "story-a", expiresAtMillis = 5_000L)
        val storyB = Story(id = "story-b", expiresAtMillis = 6_000L)
        enqueue(catalog(storyA), code = 200)
        enqueue("""{"error":"unavailable"}""", code = 500)
        enqueue(catalog(storyB), code = 200)
        val sdk = StoriesSDK(HttpStorySource(server.url("/v1/stories").toString()))

        val first = sdk.loadAvailableStories(1_000L)
        val second = sdk.loadAvailableStories(1_000L)
        val third = sdk.loadAvailableStories(1_000L)

        assertEquals(
            "TC-072: the first catalog is Success containing story A",
            StoryLoadResult.Success(listOf(storyA)),
            first,
        )
        assertEquals(
            "TC-072: HTTP 500 is Failure and does not repeat story A",
            StoryLoadResult.Failure,
            second,
        )
        assertEquals(
            "TC-072: the third catalog is Success containing story B",
            StoryLoadResult.Success(listOf(storyB)),
            third,
        )
        repeat(3) {
            val request = server.takeRequest(5, TimeUnit.SECONDS)
            assertEquals("TC-072: request ${it + 1} is GET /v1/stories", "GET", request?.method)
            assertEquals("/v1/stories", request?.target)
        }
        assertNull(
            "TC-072: the three loads recorded three requests",
            server.takeRequest(1, TimeUnit.SECONDS),
        )
    }

    private fun enqueue(
        body: String,
        code: Int,
    ) {
        server.enqueue(
            MockResponse.Builder()
                .code(code)
                .setHeader("Content-Type", "application/json")
                .body(body)
                .build(),
        )
    }

    private fun catalog(story: Story): String {
        return """{"stories":[{"id":"${story.id}","expiresAtMillis":${story.expiresAtMillis}}]}"""
    }
}
