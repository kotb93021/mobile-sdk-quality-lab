package com.mobilesdkqualitylab.demo

import com.mobilesdkqualitylab.sdk.Story
import com.mobilesdkqualitylab.sdk.StoryLoadResult
import org.junit.Assert.assertEquals
import org.junit.Test

class CatalogMappingTest {
    @Test
    fun successKeepsIdsExpirationsAndOrder() {
        val result = StoryLoadResult.Success(
            listOf(
                Story("story-active", 5000L),
                Story("story-open", null),
            ),
        )
        val state = mapLoadResult(result)
        val content = state as CatalogUiState.Content
        assertEquals(
            listOf(
                CatalogStory("story-active", 5000L),
                CatalogStory("story-open", null),
            ),
            content.stories,
        )
        assertEquals("id=story-active expiresAtMillis=5000", formatStoryLine(content.stories[0]))
        assertEquals("id=story-open expiresAtMillis=null", formatStoryLine(content.stories[1]))
    }

    @Test
    fun emptySuccessIsEmptyNotError() {
        val state = mapLoadResult(StoryLoadResult.Success(emptyList()))
        assertEquals(CatalogUiState.Empty, state)
    }

    @Test
    fun failureIsErrorNotEmpty() {
        val state = mapLoadResult(StoryLoadResult.Failure)
        assertEquals(CatalogUiState.Error(CATALOG_ERROR_MESSAGE), state)
    }

    @Test
    fun unexpectedFailureIsErrorNotEmpty() {
        assertEquals(CatalogUiState.Error(CATALOG_ERROR_MESSAGE), stateAfterUnexpectedFailure())
    }
}
