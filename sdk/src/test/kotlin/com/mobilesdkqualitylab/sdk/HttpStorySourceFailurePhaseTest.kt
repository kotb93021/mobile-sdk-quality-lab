package com.mobilesdkqualitylab.sdk

import java.net.InetAddress
import java.util.concurrent.TimeUnit
import mockwebserver3.MockResponse
import mockwebserver3.MockWebServer
import okhttp3.Call
import okhttp3.EventListener
import okhttp3.OkHttpClient
import okhttp3.Response
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

/**
 * Separates a late body from a late status line, an HTTP 504, and malformed JSON.
 * Malformed JSON after a full body is already TC-029 and TC-038, so it is not repeated.
 * The phase claim uses [PhaseListener], not the elapsed time and not the exception message.
 * An empty header list means this listener did not observe [EventListener.responseHeadersEnd]
 * for these calls. It does not classify every other transport failure.
 */
class HttpStorySourceFailurePhaseTest {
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
    fun `TC-074 HTTP 200 headers then a body read timeout is Failure`() {
        val listener = PhaseListener()
        val client = shortClient(listener)
        server.enqueue(bodyDelayedOk())
        val sdk = StoriesSDK(HttpStorySource(endpoint(), client))
        try {
            val result = sdk.loadAvailableStories(1_000L)
            assertEquals(
                "REQ-004.3: a body read failure is StorySourceException and becomes Failure",
                StoryLoadResult.Failure,
                result,
            )
            assertEquals(
                "TC-074: response headers were received and the status was 200 before the body failed",
                listOf(200),
                listener.headerCodes,
            )
            println("TC-074 headerCodes=${listener.headerCodes}")
        } finally {
            closeClient(client)
        }
    }

    @Test(timeout = 20_000)
    fun `TC-075 legacy API keeps the body read cause after HTTP 200 headers`() {
        val listener = PhaseListener()
        val client = shortClient(listener)
        server.enqueue(bodyDelayedOk())
        try {
            val thrown = assertThrows(StorySourceException::class.java) {
                StoriesSDK(HttpStorySource(endpoint(), client)).getAvailableStories(1_000L)
            }
            val cause = thrown.cause
            println(
                "TC-075 exception=${thrown.javaClass.name} cause=${cause?.javaClass?.name} headerCodes=${listener.headerCodes}",
            )
            assertTrue(
                "REQ-005.13: the body read failure keeps SocketTimeoutException",
                cause is java.net.SocketTimeoutException,
            )
            assertEquals(
                "TC-075: the 200 headers were received before that cause",
                listOf(200),
                listener.headerCodes,
            )
        } finally {
            closeClient(client)
        }
    }

    @Test(timeout = 20_000)
    fun `TC-076 HTTP 504 is Failure without a transport cause`() {
        val listener = PhaseListener()
        val client = shortClient(listener)
        val unavailable = MockResponse.Builder()
            .code(504)
            .setHeader("Content-Type", "application/json")
            .body("""{"stories":[]}""")
            .build()
        server.enqueue(unavailable)
        server.enqueue(unavailable)
        val endpoint = endpoint()
        val sdk = StoriesSDK(HttpStorySource(endpoint, client))
        try {
            val result = sdk.loadAvailableStories(1_000L)
            val thrown = assertThrows(StorySourceException::class.java) {
                StoriesSDK(HttpStorySource(endpoint, client)).getAvailableStories(1_000L)
            }
            println(
                "TC-076 exception=${thrown.javaClass.name} cause=${thrown.cause?.javaClass?.name} headerCodes=${listener.headerCodes}",
            )
            assertEquals(
                "REQ-005.2: HTTP 504 is a rejected status, so the result is Failure",
                StoryLoadResult.Failure,
                result,
            )
            assertEquals(
                "TC-076: each call recorded its own HTTP 504 headers",
                listOf(504, 504),
                listener.headerCodes,
            )
            assertNull(
                "REQ-005.2: a received HTTP 504 has no transport cause",
                thrown.cause,
            )
        } finally {
            closeClient(client)
        }
    }

    @Test(timeout = 20_000)
    fun `TC-077 the same SDK recovers after a body read timeout`() {
        val listener = PhaseListener()
        val client = shortClient(listener)
        server.enqueue(bodyDelayedOk())
        server.enqueue(
            MockResponse.Builder()
                .code(200)
                .setHeader("Content-Type", "application/json")
                .body("""{"stories":[{"id":"fresh","expiresAtMillis":5000}]}""")
                .build(),
        )
        val sdk = StoriesSDK(HttpStorySource(endpoint(), client))
        try {
            val first = sdk.loadAvailableStories(1_000L)
            val second = sdk.loadAvailableStories(1_000L)
            assertEquals(
                "REQ-004.3: the delayed body is Failure",
                StoryLoadResult.Failure,
                first,
            )
            assertEquals(
                "REQ-005.12: the same SDK instance then returns the fresh story",
                StoryLoadResult.Success(listOf(Story(id = "fresh", expiresAtMillis = 5_000L))),
                second,
            )
            assertEquals(
                "TC-077: the failed load and the recovery each received HTTP 200 headers",
                listOf(200, 200),
                listener.headerCodes,
            )
            repeat(2) { index ->
                val request = server.takeRequest(5, TimeUnit.SECONDS)
                assertEquals("TC-077: request ${index + 1} is GET", "GET", request?.method)
                assertEquals("/v1/stories", request?.target)
            }
            assertNull(
                "TC-077: the two loads recorded two requests",
                server.takeRequest(1, TimeUnit.SECONDS),
            )
            println("TC-077 headerCodes=${listener.headerCodes}")
        } finally {
            closeClient(client)
        }
    }

    @Test(timeout = 20_000)
    fun `TC-078 a header delay fails before response headers are recorded`() {
        val listener = PhaseListener()
        val client = shortClient(listener)
        server.enqueue(
            MockResponse.Builder()
                .code(200)
                .setHeader("Content-Type", "application/json")
                .body("""{"stories":[]}""")
                .headersDelay(2, TimeUnit.SECONDS)
                .build(),
        )
        val sdk = StoriesSDK(HttpStorySource(endpoint(), client))
        try {
            val result = sdk.loadAvailableStories(1_000L)
            assertEquals(
                "REQ-004.3: a timeout before headers is still Failure",
                StoryLoadResult.Failure,
                result,
            )
            println("TC-078 headerCodes=${listener.headerCodes}")
            assertEquals(
                "TC-078: responseHeadersEnd did not run for this header delay. This does not classify every other transport failure",
                emptyList<Int>(),
                listener.headerCodes,
            )
        } finally {
            closeClient(client)
        }
    }

    private fun endpoint(): String = server.url("/v1/stories").toString()

    private fun bodyDelayedOk(): MockResponse {
        return MockResponse.Builder()
            .code(200)
            .setHeader("Content-Type", "application/json")
            .body("""{"stories":[{"id":"late","expiresAtMillis":5000}]}""")
            .bodyDelay(2, TimeUnit.SECONDS)
            .build()
    }

    private fun shortClient(listener: EventListener): OkHttpClient {
        return HttpStorySource.newClient(
            connectTimeoutMillis = 1_000,
            readTimeoutMillis = 300,
            writeTimeoutMillis = 1_000,
            callTimeoutMillis = 5_000,
        ).newBuilder()
            .eventListener(listener)
            .build()
    }

    private fun closeClient(client: OkHttpClient) {
        client.dispatcher.executorService.shutdown()
        client.connectionPool.evictAll()
    }
}

private class PhaseListener : EventListener() {
    private val codes = mutableListOf<Int>()

    val headerCodes: List<Int>
        get() = synchronized(codes) { codes.toList() }

    override fun responseHeadersEnd(
        call: Call,
        response: Response,
    ) {
        synchronized(codes) {
            codes.add(response.code)
        }
    }
}
