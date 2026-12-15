package com.mobilesdkqualitylab.sdk

/**
 * REQ-003 and REQ-004. Public entry point that loads stories and returns those still available.
 *
 * The [source] is supplied by the caller. Each request loads that source once and filters
 * with [availableStories] at the caller-supplied time.
 *
 * [getAvailableStories] lets source exceptions propagate. [loadAvailableStories] catches
 * only [StorySourceException] and returns [StoryLoadResult.Failure]. Any other exception
 * still propagates. [StoryLoadResult.Failure] does not include the exception or a message.
 */
class StoriesSDK(
    private val source: StorySource,
) {
    fun getAvailableStories(
        currentTimeMillis: Long,
    ): List<Story> {
        val stories = source.loadStories()

        return availableStories(
            stories,
            currentTimeMillis,
        )
    }

    fun loadAvailableStories(
        currentTimeMillis: Long,
    ): StoryLoadResult {
        val stories = try {
            source.loadStories()
        } catch (_: StorySourceException) {
            return StoryLoadResult.Failure
        }

        return StoryLoadResult.Success(
            stories = availableStories(
                stories = stories,
                currentTimeMillis = currentTimeMillis,
            ),
        )
    }
}
