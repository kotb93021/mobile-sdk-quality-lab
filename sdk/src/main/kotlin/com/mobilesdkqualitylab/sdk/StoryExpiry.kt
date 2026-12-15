package com.mobilesdkqualitylab.sdk

/**
 * REQ-001. A story is expired when [currentTime] is equal to or later than [expiryTime].
 *
 * Both values are supplied by the caller and must use the same time unit.
 * This function does not read the device clock.
 */
fun isExpired(currentTime: Long, expiryTime: Long): Boolean {
    return currentTime >= expiryTime
}
