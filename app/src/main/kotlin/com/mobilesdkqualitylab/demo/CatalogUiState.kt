package com.mobilesdkqualitylab.demo

/**
 * Screen states for one catalog load. These values are not Android views.
 *
 * [Content.stories] keeps the SDK order. [Empty] is a successful load with no
 * available stories. [Error] is a failed load and is not an empty success.
 */
sealed interface CatalogUiState {
    data object Idle : CatalogUiState

    data object Loading : CatalogUiState

    data class Content(
        val stories: List<CatalogStory>,
    ) : CatalogUiState

    data object Empty : CatalogUiState

    data class Error(
        val message: String,
    ) : CatalogUiState
}

data class CatalogStory(
    val id: String,
    val expiresAtMillis: Long?,
)
