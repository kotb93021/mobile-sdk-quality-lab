package com.mobilesdkqualitylab.sdk

/**
 * REQ-004. An expected failure while loading stories from a [StorySource].
 *
 * This is an operational failure, such as a source that cannot provide content.
 * It is not a programming defect in the SDK.
 */
class StorySourceException(
    message: String,
    cause: Throwable? = null,
) : Exception(message, cause)
