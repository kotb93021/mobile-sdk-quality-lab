package com.mobilesdkqualitylab.sdk

/**
 * Supplies stories to [StoriesSDK].
 *
 * Each call to [loadStories] should return the source's current data.
 * The SDK does not define caching or error recovery for this call.
 */
interface StorySource {
    fun loadStories(): List<Story>
}
