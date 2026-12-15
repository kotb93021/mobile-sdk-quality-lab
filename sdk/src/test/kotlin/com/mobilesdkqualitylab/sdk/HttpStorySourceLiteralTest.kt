package com.mobilesdkqualitylab.sdk

import java.net.InetAddress
import java.util.concurrent.TimeUnit
import mockwebserver3.MockResponse
import mockwebserver3.MockWebServer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Before
import org.junit.Test

/**
 * One catalog compares JSON integer literals that the existing suite does not
 * place side by side. `+2000` and `02000` stay in TC-046 and TC-047.
 * `Long` boundaries stay in TC-048. Out-of-range integers stay in TC-045.
 */
class HttpStorySourceLiteralTest {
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
    fun `TC-073 zero negative zero and a negative integer stay Long values`() {
        server.enqueue(
            MockResponse.Builder()
                .code(200)
                .setHeader("Content-Type", "application/json")
                .body(
                    """
                    {"stories":[
                      {"id":"plain","expiresAtMillis":2000},
                      {"id":"negative","expiresAtMillis":-2000},
                      {"id":"zero","expiresAtMillis":0},
                      {"id":"negative-zero","expiresAtMillis":-0}
                    ]}
                    """.trimIndent(),
                )
                .build(),
        )
        val stories = HttpStorySource(server.url("/v1/stories").toString()).loadStories()

        assertEquals(
            "REQ-005.7: 2000, -2000, 0, and -0 are JSON integers and -0 converts to 0",
            listOf(
                Story(id = "plain", expiresAtMillis = 2_000L),
                Story(id = "negative", expiresAtMillis = -2_000L),
                Story(id = "zero", expiresAtMillis = 0L),
                Story(id = "negative-zero", expiresAtMillis = 0L),
            ),
            stories,
        )
        val request = server.takeRequest(5, TimeUnit.SECONDS)
        assertEquals("TC-073: one GET was recorded", "GET", request?.method)
    }
}
