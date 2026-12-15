package com.mobilesdkqualitylab.sdk

/**
 * REQ-002. Stories that are still available at [currentTimeMillis].
 *
 * A null [Story.expiresAtMillis] means the story does not expire. A non-null value is
 * expired exactly when [isExpired] says so. Both times are milliseconds on the same reference.
 * The input list is not modified, and included stories keep their original relative order.
 */
fun availableStories(
    stories: List<Story>,
    currentTimeMillis: Long,
): List<Story> {
    return stories.filter { story ->
        val expiresAtMillis = story.expiresAtMillis
        expiresAtMillis == null || !isExpired(
            currentTime = currentTimeMillis,
            expiryTime = expiresAtMillis,
        )
    }
}
