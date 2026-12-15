package com.mobilesdkqualitylab.sdk

import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith
import org.junit.runners.Parameterized

/**
 * REQ-001 at the ends of the signed Long domain.
 *
 * Expected values are written from the comparison rules: equal is expired,
 * a smaller current time is not expired, and a larger current time is expired.
 * They are not produced by calling [isExpired].
 */
@RunWith(Parameterized::class)
class StoryExpiryBoundaryTest(
    private val caseId: String,
    private val currentTime: Long,
    private val expiryTime: Long,
    private val expectedExpired: Boolean,
) {
    @Test
    fun signedLongBoundaryFollowsTheComparisonContract() {
        assertEquals(
            "$caseId: currentTime $currentTime compared with expiryTime $expiryTime",
            expectedExpired,
            isExpired(currentTime = currentTime, expiryTime = expiryTime),
        )
    }

    companion object {
        @JvmStatic
        @Parameterized.Parameters(name = "{0}: current={1} expiry={2} expired={3}")
        fun cases(): List<Array<Any>> = listOf(
            row("TC-055", Long.MIN_VALUE, Long.MIN_VALUE, true),
            row("TC-056", Long.MAX_VALUE, Long.MAX_VALUE, true),
            row("TC-057", Long.MAX_VALUE, Long.MIN_VALUE, true),
            row("TC-058", Long.MIN_VALUE, Long.MAX_VALUE, false),
            row("TC-059", Long.MIN_VALUE + 1L, Long.MIN_VALUE, true),
            row("TC-060", Long.MIN_VALUE, Long.MIN_VALUE + 1L, false),
            row("TC-061", Long.MAX_VALUE, Long.MAX_VALUE - 1L, true),
            row("TC-062", Long.MAX_VALUE - 1L, Long.MAX_VALUE, false),
        )

        private fun row(
            caseId: String,
            currentTime: Long,
            expiryTime: Long,
            expectedExpired: Boolean,
        ): Array<Any> = arrayOf(caseId, currentTime, expiryTime, expectedExpired)
    }
}
