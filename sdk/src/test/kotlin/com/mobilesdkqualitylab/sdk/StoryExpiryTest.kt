package com.mobilesdkqualitylab.sdk

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class StoryExpiryTest {

    @Test
    fun `TC-001 current time before expiry is not expired`() {
        val expired = isExpired(currentTime = 999L, expiryTime = 1000L)

        assertFalse("REQ-001: 999 is before 1000, so the story is not expired", expired)
    }

    @Test
    fun `TC-002 current time equal to expiry is expired`() {
        val expired = isExpired(currentTime = 1000L, expiryTime = 1000L)

        assertTrue("REQ-001: equal times meet the >= boundary, so the story is expired", expired)
    }

    @Test
    fun `TC-003 current time after expiry is expired`() {
        val expired = isExpired(currentTime = 1001L, expiryTime = 1000L)

        assertTrue("REQ-001: 1001 is after 1000, so the story is expired", expired)
    }
}
