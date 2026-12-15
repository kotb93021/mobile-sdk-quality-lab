package com.mobilesdkqualitylab.demo

import com.mobilesdkqualitylab.sdk.StoryLoadResult

const val EVALUATION_TIME_MILLIS: Long = 1000L

const val CATALOG_EMPTY_MESSAGE: String = "No stories are available."

const val CATALOG_ERROR_MESSAGE: String = "The catalog could not be loaded."

/**
 * Maps a public SDK result to a screen state.
 *
 * [StoryLoadResult.Failure] has no code or message, so this function does not
 * claim to know whether the failure was authentication, parsing, or transport.
 * It does not turn that failure into [CatalogUiState.Empty].
 */
fun mapLoadResult(result: StoryLoadResult): CatalogUiState {
    return when (result) {
        is StoryLoadResult.Success -> {
            if (result.stories.isEmpty()) {
                CatalogUiState.Empty
            } else {
                CatalogUiState.Content(
                    stories = result.stories.map { story ->
                        CatalogStory(
                            id = story.id,
                            expiresAtMillis = story.expiresAtMillis,
                        )
                    },
                )
            }
        }
        StoryLoadResult.Failure -> CatalogUiState.Error(CATALOG_ERROR_MESSAGE)
    }
}

fun formatStoryLine(story: CatalogStory): String {
    val expiry = story.expiresAtMillis?.toString() ?: "null"
    return "id=${story.id} expiresAtMillis=$expiry"
}

fun stateAfterUnexpectedFailure(): CatalogUiState {
    return CatalogUiState.Error(CATALOG_ERROR_MESSAGE)
}
