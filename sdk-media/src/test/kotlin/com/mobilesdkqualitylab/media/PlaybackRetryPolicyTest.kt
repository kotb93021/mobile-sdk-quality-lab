package com.mobilesdkqualitylab.media

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class PlaybackRetryPolicyTest {
    private val policy = PlaybackRetryPolicy()

    @Test
    fun unavailableIsRetriedTwiceWithBoundedDelays() {
        val first = policy.decide(LoadFailureKind.UNAVAILABLE, 1)
        val second = policy.decide(LoadFailureKind.UNAVAILABLE, 2)
        assertTrue(first.retry)
        assertEquals(200L, first.delayMs)
        assertEquals("retry", first.reason)
        assertTrue(second.retry)
        assertEquals(400L, second.delayMs)
    }

    @Test
    fun aThirdUnavailableFailureIsExhausted() {
        val decision = policy.decide(LoadFailureKind.UNAVAILABLE, 3)
        assertFalse(decision.retry)
        assertEquals("exhausted", decision.reason)
    }

    @Test
    fun permanentFailuresAreNotRetried() {
        for (kind in listOf(LoadFailureKind.NOT_FOUND, LoadFailureKind.FORBIDDEN, LoadFailureKind.INCOMPATIBLE_MEDIA, LoadFailureKind.OTHER)) {
            val decision = policy.decide(kind, 1)
            assertFalse(kind.name, decision.retry)
            assertEquals("permanent", decision.reason)
        }
    }
}

class LoadFailureClassifierTest {
    @Test
    fun statusCodesMapToTheDocumentedKinds() {
        assertEquals(LoadFailureKind.UNAVAILABLE, LoadFailureClassifier.fromSignals(503, false, false, true))
        assertEquals(LoadFailureKind.NOT_FOUND, LoadFailureClassifier.fromSignals(404, false, false, true))
        assertEquals(LoadFailureKind.FORBIDDEN, LoadFailureClassifier.fromSignals(401, false, false, true))
        assertEquals(LoadFailureKind.FORBIDDEN, LoadFailureClassifier.fromSignals(403, false, false, false))
    }

    @Test
    fun aParserFailureWinsAndABareTransportFailureIsUnavailable() {
        assertEquals(LoadFailureKind.INCOMPATIBLE_MEDIA, LoadFailureClassifier.fromSignals(null, true, false, true))
        assertEquals(LoadFailureKind.NOT_FOUND, LoadFailureClassifier.fromSignals(null, false, true, false))
        assertEquals(LoadFailureKind.UNAVAILABLE, LoadFailureClassifier.fromSignals(null, false, false, true))
        assertEquals(LoadFailureKind.OTHER, LoadFailureClassifier.fromSignals(null, false, false, false))
    }
}
