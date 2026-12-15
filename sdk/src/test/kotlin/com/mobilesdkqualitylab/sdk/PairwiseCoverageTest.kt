package com.mobilesdkqualitylab.sdk

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Checks the pairwise matrix itself. It does not call the SDK.
 * Six rows are not the 12-row Cartesian product.
 */
class PairwiseCoverageTest {

    @Test
    fun `TC-071 the six rows cover every value pair and not every combination`() {
        val rows = catalogRows()
        assertEquals("six proposed rows", 6, rows.size)

        val expirationId = rows.map { it.expiration to it.idKind }.toSet()
        val expirationUnknown = rows.map { it.expiration to it.unknownFields }.toSet()
        val idUnknown = rows.map { it.idKind to it.unknownFields }.toSet()

        assertEquals(
            setOf(
                "Expired" to "ASCII",
                "Expired" to "Unicode",
                "Active" to "ASCII",
                "Active" to "Unicode",
                "Null" to "ASCII",
                "Null" to "Unicode",
            ),
            expirationId,
        )
        assertEquals(
            setOf(
                "Expired" to "Absent",
                "Expired" to "Present",
                "Active" to "Absent",
                "Active" to "Present",
                "Null" to "Absent",
                "Null" to "Present",
            ),
            expirationUnknown,
        )
        assertEquals(
            setOf(
                "ASCII" to "Absent",
                "ASCII" to "Present",
                "Unicode" to "Absent",
                "Unicode" to "Present",
            ),
            idUnknown,
        )
        assertEquals(16, expirationId.size + expirationUnknown.size + idUnknown.size)
        assertTrue(rows.size < 12)
    }
}
