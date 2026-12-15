package com.mobilesdkqualitylab.demo

import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import mockwebserver3.MockResponse
import mockwebserver3.MockWebServer
import okhttp3.OkHttpClient
import okhttp3.Request
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class OwnedCallTest {
    @Test
    fun cancelBeforeBindCancelsThatCall() {
        val server = MockWebServer()
        server.start()
        try {
            server.enqueue(MockResponse.Builder().code(200).body("left").build())
            val call = OkHttpClient().newCall(Request.Builder().url(server.url("/one")).build())
            val owned = OwnedCall()
            val early = owned.cancel()
            assertFalse(early.bound)
            assertFalse(early.callCanceled)
            owned.bind(call)
            assertTrue(call.isCanceled())
            assertTrue(owned.isCancelled())
        } finally {
            server.close()
        }
    }

    @Test
    fun cancellingOneCallLeavesAnotherClientAbleToFinish() {
        val server = MockWebServer()
        server.start()
        try {
            server.enqueue(MockResponse.Builder().code(200).body("independent").build())
            server.enqueue(MockResponse.Builder().code(200).body("independent").build())
            val started = CountDownLatch(1)
            val release = CountDownLatch(1)
            val owned = OwnedCall()
            val cancellable = OkHttpClient.Builder()
                .addInterceptor { chain ->
                    owned.bind(chain.call())
                    started.countDown()
                    assertTrue(release.await(5, TimeUnit.SECONDS))
                    chain.proceed(chain.request())
                }
                .build()
            val firstCall = cancellable.newCall(Request.Builder().url(server.url("/slow")).build())
            val worker = Thread {
                try {
                    firstCall.execute().close()
                } catch (_: Exception) {
                    // Cancellation closes the call. The assertion is isCanceled.
                }
            }
            worker.start()
            assertTrue(started.await(5, TimeUnit.SECONDS))
            val outcome = owned.cancel()
            release.countDown()
            worker.join(5_000)
            assertTrue(outcome.bound)
            assertTrue(outcome.callCanceled)
            assertTrue(firstCall.isCanceled())

            val other = OkHttpClient().newCall(Request.Builder().url(server.url("/other")).build())
            other.execute().use { response ->
                assertEquals(200, response.code)
                assertEquals("independent", response.body.string())
            }
            assertFalse(other.isCanceled())
        } finally {
            server.close()
        }
    }
}
