package com.mobilesdkqualitylab.sdk

/**
 * REQ-004. The outcome of [StoriesSDK.loadAvailableStories].
 *
 * [Failure] means the source reported [StorySourceException]. It carries no message,
 * cause, or other diagnostic detail.
 */
sealed interface StoryLoadResult {
    data class Success(
        val stories: List<Story>,
    ) : StoryLoadResult

    object Failure : StoryLoadResult
}
