package com.mobilesdkqualitylab.demo

/**
 * Allows one catalog load at a time for one owner.
 *
 * This does not cancel an OkHttp call and does not survive a new Activity.
 */
class CatalogLoadGate {
    private var active: Boolean = false

    fun tryAcquire(): Boolean {
        synchronized(this) {
            if (active) {
                return false
            }
            active = true
            return true
        }
    }

    fun release() {
        synchronized(this) {
            active = false
        }
    }
}
