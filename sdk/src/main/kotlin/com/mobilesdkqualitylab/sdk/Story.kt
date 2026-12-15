package com.mobilesdkqualitylab.sdk

/**
 * A content story.
 *
 * [expiresAtMillis] is an expiration instant in milliseconds on the caller's time reference.
 * Null means the story has no expiration time.
 */
data class Story(
    val id: String,
    val expiresAtMillis: Long?,
)
