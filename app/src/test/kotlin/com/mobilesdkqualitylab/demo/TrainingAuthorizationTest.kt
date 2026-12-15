package com.mobilesdkqualitylab.demo

import okhttp3.HttpUrl.Companion.toHttpUrl
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class TrainingAuthorizationTest {
    private val endpoint = "http://10.0.2.2:8765/v1/stories".toHttpUrl()
    private val reader = "training-reader-token"

    @Test
    fun headerIsAddedOnlyForTheConfiguredGet() {
        val same = "http://10.0.2.2:8765/v1/stories".toHttpUrl()
        val otherHost = "http://example.com:8765/v1/stories".toHttpUrl()
        val otherPort = "http://10.0.2.2:8767/v1/stories".toHttpUrl()
        val otherPath = "http://10.0.2.2:8765/v1/other".toHttpUrl()
        assertEquals(
            "Bearer $reader",
            bearerForTrainingRequest("GET", same, endpoint, reader),
        )
        assertNull(bearerForTrainingRequest("GET", otherHost, endpoint, reader))
        assertNull(bearerForTrainingRequest("GET", otherPort, endpoint, reader))
        assertNull(bearerForTrainingRequest("GET", otherPath, endpoint, reader))
        assertNull(bearerForTrainingRequest("POST", same, endpoint, reader))
        assertEquals(reader, CatalogTarget.TRAINING.token)
        assertEquals("training-not-a-token", CatalogTarget.UNAUTHORIZED.token)
    }
}
