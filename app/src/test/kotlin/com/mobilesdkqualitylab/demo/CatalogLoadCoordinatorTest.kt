package com.mobilesdkqualitylab.demo

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class CatalogLoadCoordinatorTest {
    private val seen = mutableListOf<CatalogUiState>()
    private val coordinator = CatalogLoadCoordinator { state -> seen.add(state) }

    @Test
    fun loadMovesFromIdleToLoading() {
        val generation = coordinator.load("training")
        assertEquals(1L, generation)
        assertEquals(listOf<CatalogUiState>(CatalogUiState.Loading), seen)
    }

    @Test
    fun successKeepsTheSuppliedStoriesAndOrder() {
        val generation = coordinator.load("training")
        val stories = listOf(
            CatalogStory("alpha", 5000L),
            CatalogStory("beta", null),
        )
        val content = CatalogUiState.Content(stories)
        assertTrue(coordinator.publishResult(generation!!, content))
        assertEquals(content, seen.last())
        assertEquals(listOf("alpha", "beta"), content.stories.map { story -> story.id })
    }

    @Test
    fun emptySuccessStaysEmpty() {
        val generation = coordinator.load("training")
        assertTrue(coordinator.publishResult(generation!!, CatalogUiState.Empty))
        assertEquals(CatalogUiState.Empty, seen.last())
    }

    @Test
    fun failureStaysError() {
        val generation = coordinator.load("training")
        val error = CatalogUiState.Error("The catalog could not be loaded.")
        assertTrue(coordinator.publishResult(generation!!, error))
        assertEquals(error, seen.last())
        assertFalse(seen.last() is CatalogUiState.Empty)
    }

    @Test
    fun secondLoadWhileOneIsActiveIsRejected() {
        assertEquals(1L, coordinator.load("training"))
        assertNull(coordinator.load("training"))
        assertEquals(listOf<CatalogUiState>(CatalogUiState.Loading), seen)
    }

    @Test
    fun cancelReturnsToIdle() {
        coordinator.load("training")
        val after = coordinator.cancel()
        assertEquals(2L, after)
        assertEquals(CatalogUiState.Idle, seen.last())
    }

    @Test
    fun lateResultAfterCancelIsIgnored() {
        val generation = coordinator.load("training")
        coordinator.cancel()
        val before = seen.toList()
        val accepted = coordinator.publishResult(
            generation!!,
            CatalogUiState.Content(listOf(CatalogStory("stale", 1L))),
        )
        assertFalse(accepted)
        assertEquals(before, seen)
    }

    @Test
    fun olderSuccessCannotReplaceANewerSuccess() {
        val first = coordinator.load("first")
        assertTrue(coordinator.changeTarget("second"))
        val second = coordinator.load("second")
        val newer = CatalogUiState.Content(listOf(CatalogStory("newer", 8L)))
        val older = CatalogUiState.Content(listOf(CatalogStory("older", 1L)))
        assertTrue(coordinator.publishResult(second!!, newer))
        assertFalse(coordinator.publishResult(first!!, older))
        assertEquals(newer, seen.last())
    }

    @Test
    fun olderFailureCannotReplaceNewerContent() {
        val first = coordinator.load("first")
        assertTrue(coordinator.changeTarget("second"))
        val second = coordinator.load("second")
        val newer = CatalogUiState.Content(listOf(CatalogStory("kept", 9L)))
        assertTrue(coordinator.publishResult(second!!, newer))
        assertFalse(coordinator.publishResult(first!!, CatalogUiState.Error("stale failure")))
        assertEquals(newer, seen.last())
    }

    @Test
    fun changingTargetInvalidatesThePreviousGeneration() {
        coordinator.noteTarget("first")
        val first = coordinator.load("first")
        val before = coordinator.generation()
        assertTrue(coordinator.changeTarget("second"))
        assertTrue(coordinator.generation() > before)
        assertEquals(CatalogUiState.Idle, seen.last())
        assertFalse(
            coordinator.publishResult(
                first!!,
                CatalogUiState.Content(listOf(CatalogStory("obsolete", 4L))),
            ),
        )
    }

    @Test
    fun selectingTheSameTargetDoesNotInvalidateTheLoad() {
        coordinator.noteTarget("training")
        val generation = coordinator.load("training")
        assertFalse(coordinator.changeTarget("training"))
        val content = CatalogUiState.Content(listOf(CatalogStory("still-current", 3L)))
        assertTrue(coordinator.publishResult(generation!!, content))
        assertEquals(content, seen.last())
    }

    @Test
    fun closeDropsALaterResultAndRejectsANewLoad() {
        val generation = coordinator.load("training")
        coordinator.close()
        assertFalse(coordinator.publishResult(generation!!, CatalogUiState.Empty))
        assertNull(coordinator.load("training"))
        assertEquals(listOf<CatalogUiState>(CatalogUiState.Loading), seen)
    }
}
