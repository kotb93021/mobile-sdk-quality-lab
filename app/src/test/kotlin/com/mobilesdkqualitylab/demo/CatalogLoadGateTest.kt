package com.mobilesdkqualitylab.demo

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class CatalogLoadGateTest {
    @Test
    fun secondAcquireFailsUntilRelease() {
        val gate = CatalogLoadGate()
        assertTrue(gate.tryAcquire())
        assertFalse(gate.tryAcquire())
        gate.release()
        assertTrue(gate.tryAcquire())
    }
}
