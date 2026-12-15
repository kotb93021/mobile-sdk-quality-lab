package com.mobilesdkqualitylab.sdk

import java.net.InetAddress
import java.util.concurrent.TimeUnit
import kotlinx.serialization.SerializationException
import mockwebserver3.MockResponse
import mockwebserver3.MockWebServer
import mockwebserver3.RecordedRequest
import okhttp3.OkHttpClient
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

class HttpStorySourceTest {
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
    fun `TC-023 valid mixed response returns the filtered stories`() {
        enqueue(MIXED_CATALOG)
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005: Success contains the active story and the null-expiry story",
            StoryLoadResult.Success(listOf(active, open)),
            result,
        )
        val request = awaitRequest()
        assertEquals("REQ-005: the method is GET", "GET", request.method)
        assertEquals("REQ-005: the request uses the configured path", PATH, request.target)
        assertEquals(
            "REQ-005: the request accepts JSON",
            "application/json",
            request.headers["Accept"],
        )
        assertNull("REQ-005: the load sends one request", awaitNoRequest())
        println(
            "TC-023 request=${request.method} ${request.target} Accept=${request.headers["Accept"]}",
        )
    }

    @Test(timeout = 20_000)
    fun `TC-024 the HTTP source returns expired stories in source order`() {
        enqueue(MIXED_CATALOG)
        val source = HttpStorySource(endpoint())

        val stories = source.loadStories()

        assertEquals(
            "REQ-005: the source keeps expired, boundary, active, and null-expiry stories",
            listOf(expired, boundary, active, open),
            stories,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-025 an empty stories array is Success`() {
        enqueue("""{"stories":[]}""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005: HTTP 200 with an empty array is Success, not Failure",
            StoryLoadResult.Success(emptyList()),
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-026 HTTP 204 is Failure`() {
        server.enqueue(
            MockResponse.Builder()
                .code(204)
                .build(),
        )
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005: only HTTP 200 is a successful catalog",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-027 HTTP 401 is Failure`() {
        enqueue("""{"error":"unauthorized"}""", code = 401)
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005: HTTP 401 is a source failure and does not refresh a token",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-028 HTTP 500 is one failed request`() {
        enqueue("""{"error":"unavailable"}""", code = 500)
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005: HTTP 500 is Failure",
            StoryLoadResult.Failure,
            result,
        )
        awaitRequest()
        assertNull("REQ-005: the client does not send a second request", awaitNoRequest())
    }

    @Test(timeout = 20_000)
    fun `TC-029 malformed JSON is Failure`() {
        enqueue("{")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005: malformed JSON is Failure, not an empty Success",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-030 a JSON object without stories is Failure`() {
        enqueue("""{"generatedAt":"2026-12-05"}""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005: the stories field is required",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-031 a numeric id is Failure`() {
        enqueue("""{"stories":[{"id":15,"expiresAtMillis":2000}]}""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005: a numeric id is not converted to a string",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-032 a missing expiration is Failure`() {
        enqueue("""{"stories":[{"id":"missing-expiry"}]}""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005: a missing expiresAtMillis is not explicit null",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-033 a quoted expiration is Failure`() {
        enqueue("""{"stories":[{"id":"quoted","expiresAtMillis":"2000"}]}""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005: a numeric string is not converted to a Long",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 15_000)
    fun `TC-034 a delayed response exceeds the call timeout`() {
        val delayed = MockResponse.Builder()
            .code(200)
            .body("""{"stories":[]}""")
            .headersDelay(5, TimeUnit.SECONDS)
            .build()
        server.enqueue(delayed)
        server.enqueue(delayed)
        val client = HttpStorySource.newClient(
            connectTimeoutMillis = 300,
            readTimeoutMillis = 300,
            writeTimeoutMillis = 300,
            callTimeoutMillis = 500,
        )
        val sdk = StoriesSDK(HttpStorySource(endpoint(), client))
        try {
            val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)
            assertEquals(
                "REQ-005: a timed-out request is Failure",
                StoryLoadResult.Failure,
                result,
            )
            val cause = causeOfLegacyLoad(endpoint(), client)
            println(
                "TC-034 cause=${cause.javaClass.name} message=${cause.message}",
            )
            assertTrue(
                "REQ-005: the timeout cause is java.net.SocketTimeoutException, observed ${cause.javaClass.name}",
                cause is java.net.SocketTimeoutException,
            )
        } finally {
            client.dispatcher.executorService.shutdown()
            client.connectionPool.evictAll()
        }
    }

    @Test(timeout = 20_000)
    fun `TC-035 a later request can succeed after HTTP 500`() {
        enqueue("""{"error":"unavailable"}""", code = 500)
        enqueue(RECOVERED_CATALOG)
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val first = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)
        val second = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005: the first response is Failure",
            StoryLoadResult.Failure,
            first,
        )
        assertEquals(
            "REQ-005: the second response is the fresh filtered catalog",
            StoryLoadResult.Success(listOf(recovered)),
            second,
        )
        awaitRequest()
        awaitRequest()
        assertNull("REQ-005: the two loads send two requests", awaitNoRequest())
    }

    @Test(timeout = 20_000)
    fun `TC-036 unknown fields are ignored`() {
        enqueue(
            """
            {
              "generatedAt": "ignored",
              "stories": [
                {
                  "id": "kept",
                  "title": "extra",
                  "expiresAtMillis": 5000
                }
              ]
            }
            """.trimIndent(),
        )
        val source = HttpStorySource(endpoint())

        val stories = source.loadStories()

        assertEquals(
            "REQ-005: unknown fields do not change the mapped story",
            listOf(Story(id = "kept", expiresAtMillis = 5_000L)),
            stories,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-037 a redirect is not followed`() {
        server.enqueue(
            MockResponse.Builder()
                .code(302)
                .setHeader("Location", server.url("/v1/stories/next").toString())
                .build(),
        )
        enqueue(MIXED_CATALOG)
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005: a redirect is Failure",
            StoryLoadResult.Failure,
            result,
        )
        val request = awaitRequest()
        assertEquals("REQ-005: the original path was requested", PATH, request.target)
        assertNull("REQ-005: the redirect destination was not requested", awaitNoRequest())
    }

    @Test(timeout = 20_000)
    fun `TC-038 legacy getAvailableStories propagates the JSON cause`() {
        enqueue("{")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val thrown = assertThrows(StorySourceException::class.java) {
            sdk.getAvailableStories(CURRENT_TIME_MILLIS)
        }

        assertTrue(
            "REQ-005: malformed JSON remains the cause of StorySourceException",
            thrown.cause is SerializationException,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-039 a JSON array root is Failure`() {
        enqueue("""[{"id":"n","expiresAtMillis":2000}]""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005.7: the catalog root must be a JSON object",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-040 a non-array stories field is Failure`() {
        enqueue("""{"stories":{"id":"n","expiresAtMillis":2000}}""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005.7: stories must be a JSON array",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-041 a non-object story element is Failure`() {
        enqueue("""{"stories":["nope"]}""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005.7: each story must be a JSON object",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-042 a missing id is Failure`() {
        enqueue("""{"stories":[{"expiresAtMillis":2000}]}""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005.7: each story id is required",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-043 a boolean expiration is Failure`() {
        enqueue("""{"stories":[{"id":"flag","expiresAtMillis":true}]}""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005.7: a boolean expiresAtMillis is not a JSON integer",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-044 a decimal expiration is Failure`() {
        enqueue("""{"stories":[{"id":"fraction","expiresAtMillis":1.5}]}""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005.7: a decimal expiresAtMillis is not a JSON integer",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-045 an expiration outside the Long range is Failure`() {
        enqueue("""{"stories":[{"id":"too-big","expiresAtMillis":9223372036854775808}]}""")
        enqueue("""{"stories":[{"id":"too-small","expiresAtMillis":-9223372036854775809}]}""")
        enqueue("""{"stories":[{"id":"too-big","expiresAtMillis":9223372036854775808}]}""")
        val endpoint = endpoint()
        val sdk = StoriesSDK(HttpStorySource(endpoint))

        val tooBig = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)
        val tooSmall = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005.7: an integer above Long.MAX_VALUE is Failure",
            StoryLoadResult.Failure,
            tooBig,
        )
        assertEquals(
            "REQ-005.7: an integer below Long.MIN_VALUE is Failure",
            StoryLoadResult.Failure,
            tooSmall,
        )
        val thrown = assertThrows(StorySourceException::class.java) {
            StoriesSDK(HttpStorySource(endpoint)).getAvailableStories(CURRENT_TIME_MILLIS)
        }
        assertTrue(
            "REQ-005.13: an out-of-range integer keeps NumberFormatException as the cause",
            thrown.cause is NumberFormatException,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-046 a leading plus on an expiration is Failure`() {
        enqueue("""{"stories":[{"id":"plus","expiresAtMillis":+2000}]}""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005.7: +2000 is not a JSON integer",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-047 a leading zero on an expiration is Failure`() {
        enqueue("""{"stories":[{"id":"padded","expiresAtMillis":02000}]}""")
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005.7: 02000 is not a JSON integer",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-048 Long minimum and maximum expirations are preserved`() {
        enqueue(
            """
            {"stories":[
              {"id":"min","expiresAtMillis":-9223372036854775808},
              {"id":"max","expiresAtMillis":9223372036854775807}
            ]}
            """.trimIndent(),
        )
        val source = HttpStorySource(endpoint())

        val stories = source.loadStories()

        assertEquals(
            "REQ-005.7: Long.MIN_VALUE and Long.MAX_VALUE stay in source order",
            listOf(
                Story(id = "min", expiresAtMillis = Long.MIN_VALUE),
                Story(id = "max", expiresAtMillis = Long.MAX_VALUE),
            ),
            stories,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-049 an invalid endpoint is rejected before a request`() {
        val relative = assertThrows(IllegalArgumentException::class.java) {
            HttpStorySource("/v1/stories")
        }
        val otherScheme = assertThrows(IllegalArgumentException::class.java) {
            HttpStorySource("ftp://127.0.0.1/v1/stories")
        }
        val blank = assertThrows(IllegalArgumentException::class.java) {
            HttpStorySource("")
        }

        assertEquals(
            "REQ-005.6: a relative endpoint is rejected",
            "Endpoint must be an absolute http or https URL.",
            relative.message,
        )
        assertEquals(
            "REQ-005.6: a non-http endpoint is rejected",
            "Endpoint must be an absolute http or https URL.",
            otherScheme.message,
        )
        assertEquals(
            "REQ-005.6: a blank endpoint is rejected",
            "Endpoint must be an absolute http or https URL.",
            blank.message,
        )
        assertEquals("REQ-005.6: construction does not send a request", 0, server.requestCount)
    }

    @Test(timeout = 20_000)
    fun `TC-050 an endpoint with credentials is rejected before a request`() {
        val thrown = assertThrows(IllegalArgumentException::class.java) {
            HttpStorySource("http://user:secret@127.0.0.1/v1/stories")
        }

        assertEquals(
            "REQ-005.6: a username and password in the URL are rejected",
            "Endpoint must not include credentials.",
            thrown.message,
        )
        assertEquals("REQ-005.6: construction does not send a request", 0, server.requestCount)
    }

    @Test(timeout = 20_000)
    fun `TC-051 an all-expired catalog is Success with an empty list`() {
        enqueue(
            """
            {
              "stories": [
                {"id": "past", "expiresAtMillis": 999},
                {"id": "boundary", "expiresAtMillis": 1000}
              ]
            }
            """.trimIndent(),
        )
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-002.1 and REQ-004.2: an HTTP 200 catalog whose stories are all expired, including the exact boundary, is Success with an empty list",
            StoryLoadResult.Success(emptyList()),
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-052 a valid story followed by an invalid story is Failure`() {
        enqueue(
            """
            {
              "stories": [
                {"id": "kept", "expiresAtMillis": 5000},
                {"id": 15, "expiresAtMillis": 5000}
              ]
            }
            """.trimIndent(),
        )
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005.7: catalog validation is all-or-nothing, so a later invalid story is Failure rather than a partial Success",
            StoryLoadResult.Failure,
            result,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-053 the same SDK recovers after invalid JSON`() {
        enqueue("{")
        enqueue(
            """
            {
              "stories": [
                {"id": "fresh", "expiresAtMillis": 5000}
              ]
            }
            """.trimIndent(),
        )
        val sdk = StoriesSDK(HttpStorySource(endpoint()))

        val first = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)
        val second = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005.10: the first body is not valid JSON, so the result is Failure",
            StoryLoadResult.Failure,
            first,
        )
        assertEquals(
            "REQ-005.12: the same SDK instance then returns the fresh catalog",
            StoryLoadResult.Success(listOf(Story(id = "fresh", expiresAtMillis = 5_000L))),
            second,
        )
    }

    @Test(timeout = 20_000)
    fun `TC-054 a configured query string is preserved on the request`() {
        val configured = server.url("/v1/stories?locale=en&page=1").toString()
        enqueue(
            """
            {
              "stories": [
                {"id": "fresh", "expiresAtMillis": 5000}
              ]
            }
            """.trimIndent(),
        )
        val sdk = StoriesSDK(HttpStorySource(configured))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "REQ-005.1: the load completes with the fresh story",
            StoryLoadResult.Success(listOf(Story(id = "fresh", expiresAtMillis = 5_000L))),
            result,
        )
        val request = awaitRequest()
        assertEquals("REQ-005.1: the method is GET", "GET", request.method)
        assertEquals(
            "REQ-005.1: the configured path is preserved",
            "/v1/stories",
            request.url.encodedPath,
        )
        assertEquals(
            "REQ-005.1: the configured query is preserved",
            "locale=en&page=1",
            request.url.encodedQuery,
        )
    }

    private fun endpoint(): String = server.url(PATH).toString()

    private fun enqueue(
        body: String,
        code: Int = 200,
    ) {
        server.enqueue(
            MockResponse.Builder()
                .code(code)
                .setHeader("Content-Type", "application/json")
                .body(body)
                .build(),
        )
    }

    private fun awaitRequest(): RecordedRequest {
        val request = server.takeRequest(5, TimeUnit.SECONDS)
        assertNotNull("REQ-005: a request was recorded within 5 seconds", request)
        return request!!
    }

    private fun awaitNoRequest(): RecordedRequest? = server.takeRequest(1, TimeUnit.SECONDS)

    private fun causeOfLegacyLoad(
        endpoint: String,
        client: OkHttpClient,
    ): Throwable {
        val thrown = assertThrows(StorySourceException::class.java) {
            StoriesSDK(HttpStorySource(endpoint, client)).getAvailableStories(CURRENT_TIME_MILLIS)
        }
        val cause = thrown.cause
        assertNotNull("REQ-005: the timeout keeps an underlying cause", cause)
        return cause!!
    }
}

private const val PATH: String = "/v1/stories"
private const val CURRENT_TIME_MILLIS: Long = 1_000L

private val expired = Story(id = "expired", expiresAtMillis = 999L)
private val boundary = Story(id = "boundary", expiresAtMillis = 1_000L)
private val active = Story(id = "active", expiresAtMillis = 1_001L)
private val open = Story(id = "open", expiresAtMillis = null)
private val recovered = Story(id = "recovered", expiresAtMillis = 5_000L)

private val MIXED_CATALOG: String =
    """
    {
      "stories": [
        {"id": "expired", "expiresAtMillis": 999},
        {"id": "boundary", "expiresAtMillis": 1000},
        {"id": "active", "expiresAtMillis": 1001},
        {"id": "open", "expiresAtMillis": null}
      ]
    }
    """.trimIndent()

private val RECOVERED_CATALOG: String =
    """
    {
      "stories": [
        {"id": "expired", "expiresAtMillis": 1000},
        {"id": "recovered", "expiresAtMillis": 5000}
      ]
    }
    """.trimIndent()
