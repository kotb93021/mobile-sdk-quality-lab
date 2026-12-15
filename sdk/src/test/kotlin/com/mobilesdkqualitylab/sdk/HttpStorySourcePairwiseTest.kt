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
import org.junit.runner.RunWith
import org.junit.runners.Parameterized

@RunWith(Parameterized::class)
class HttpStorySourcePairwiseTest(
    private val row: CatalogRow,
) {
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
    fun sdkOutcomeMatchesThePairwiseRow() {
        val body = catalogBody(row)
        enqueue(body)
        if (row.expiration == "Expired") {
            enqueue(body)
        }
        val endpoint = server.url("/v1/stories").toString()
        val sdk = StoriesSDK(HttpStorySource(endpoint))

        val result = sdk.loadAvailableStories(CURRENT_TIME_MILLIS)

        assertEquals(
            "${row.caseId} ${row.pairwiseId}: SDK result for ${row.expiration}, ${row.idKind}, unknown ${row.unknownFields}",
            row.expectedResult,
            result,
        )
        if (row.expiration == "Expired") {
            val raw = HttpStorySource(endpoint).loadStories()
            assertEquals(
                "${row.caseId}: an empty SDK list still came from story ${row.story.id}",
                listOf(row.story),
                raw,
            )
        }
        val sdkRequest = server.takeRequest(5, TimeUnit.SECONDS)
        assertEquals("${row.caseId}: the SDK request is GET", "GET", sdkRequest?.method)
        if (row.expiration == "Expired") {
            val sourceRequest = server.takeRequest(5, TimeUnit.SECONDS)
            assertEquals("${row.caseId}: the raw source request is GET", "GET", sourceRequest?.method)
        }
        assertNull(
            "${row.caseId}: no extra request was recorded",
            server.takeRequest(1, TimeUnit.SECONDS),
        )
    }

    private fun enqueue(body: String) {
        server.enqueue(
            MockResponse.Builder()
                .code(200)
                .setHeader("Content-Type", "application/json")
                .body(body)
                .build(),
        )
    }

    companion object {
        private const val CURRENT_TIME_MILLIS: Long = 1_000L

        @JvmStatic
        @Parameterized.Parameters(name = "{0}")
        fun cases(): List<Array<Any>> = catalogRows().map { arrayOf<Any>(it) }
    }
}

data class CatalogRow(
    val caseId: String,
    val pairwiseId: String,
    val expiration: String,
    val idKind: String,
    val unknownFields: String,
    val story: Story,
    val includeUnknownField: Boolean,
    val expectedResult: StoryLoadResult,
) {
    override fun toString(): String = "$caseId $pairwiseId"
}

fun catalogRows(): List<CatalogRow> {
    val asciiExpired = Story(id = "ascii-expired", expiresAtMillis = 999L)
    val unicodeExpired = Story(id = "\u6545\u4e8b", expiresAtMillis = 999L)
    val asciiActive = Story(id = "ascii-active", expiresAtMillis = 5_000L)
    val unicodeActive = Story(id = "\u30b9\u30c8\u30fc\u30ea\u30fc", expiresAtMillis = 5_000L)
    val asciiOpen = Story(id = "ascii-open", expiresAtMillis = null)
    val unicodeOpen = Story(id = "\u00e9t\u00e9", expiresAtMillis = null)
    return listOf(
        CatalogRow(
            caseId = "TC-065",
            pairwiseId = "PW-01",
            expiration = "Expired",
            idKind = "ASCII",
            unknownFields = "Absent",
            story = asciiExpired,
            includeUnknownField = false,
            expectedResult = StoryLoadResult.Success(emptyList()),
        ),
        CatalogRow(
            caseId = "TC-066",
            pairwiseId = "PW-02",
            expiration = "Expired",
            idKind = "Unicode",
            unknownFields = "Present",
            story = unicodeExpired,
            includeUnknownField = true,
            expectedResult = StoryLoadResult.Success(emptyList()),
        ),
        CatalogRow(
            caseId = "TC-067",
            pairwiseId = "PW-03",
            expiration = "Active",
            idKind = "ASCII",
            unknownFields = "Present",
            story = asciiActive,
            includeUnknownField = true,
            expectedResult = StoryLoadResult.Success(listOf(asciiActive)),
        ),
        CatalogRow(
            caseId = "TC-068",
            pairwiseId = "PW-04",
            expiration = "Active",
            idKind = "Unicode",
            unknownFields = "Absent",
            story = unicodeActive,
            includeUnknownField = false,
            expectedResult = StoryLoadResult.Success(listOf(unicodeActive)),
        ),
        CatalogRow(
            caseId = "TC-069",
            pairwiseId = "PW-05",
            expiration = "Null",
            idKind = "ASCII",
            unknownFields = "Absent",
            story = asciiOpen,
            includeUnknownField = false,
            expectedResult = StoryLoadResult.Success(listOf(asciiOpen)),
        ),
        CatalogRow(
            caseId = "TC-070",
            pairwiseId = "PW-06",
            expiration = "Null",
            idKind = "Unicode",
            unknownFields = "Present",
            story = unicodeOpen,
            includeUnknownField = true,
            expectedResult = StoryLoadResult.Success(listOf(unicodeOpen)),
        ),
    )
}

fun catalogBody(row: CatalogRow): String {
    val id = jsonString(row.story.id)
    val expiry = row.story.expiresAtMillis?.toString() ?: "null"
    val unknown = if (row.includeUnknownField) ""","title":"extra"""" else ""
    return """{"stories":[{"id":$id$unknown,"expiresAtMillis":$expiry}]}"""
}

private fun jsonString(value: String): String {
    val encoded = buildString {
        append('"')
        for (character in value) {
            when (character) {
                '\\' -> append("\\\\")
                '"' -> append("\\\"")
                else -> append(character)
            }
        }
        append('"')
    }
    return encoded
}
