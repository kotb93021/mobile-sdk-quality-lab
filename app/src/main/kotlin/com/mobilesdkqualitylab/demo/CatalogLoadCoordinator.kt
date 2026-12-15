package com.mobilesdkqualitylab.demo

/**
 * Decides which catalog result may become visible.
 *
 * Call every method on one thread. The callback must not call back into this
 * object. A result is published only when its generation is still the active
 * load. Closing the coordinator drops every later result.
 */
class CatalogLoadCoordinator(
    private val publish: (CatalogUiState) -> Unit,
) {
    private val lock = Any()
    private var generation: Long = 0
    private var loadingGeneration: Long? = null
    private var activeTarget: String? = null
    private var closed: Boolean = false

    fun generation(): Long {
        return synchronized(lock) { generation }
    }

    fun noteTarget(target: String) {
        synchronized(lock) {
            activeTarget = target
        }
    }

    fun load(target: String): Long? {
        synchronized(lock) {
            if (closed || loadingGeneration != null) {
                return null
            }
            generation += 1
            loadingGeneration = generation
            activeTarget = target
            publish(CatalogUiState.Loading)
            return generation
        }
    }

    fun publishResult(generation: Long, state: CatalogUiState): Boolean {
        synchronized(lock) {
            if (closed || loadingGeneration != generation) {
                return false
            }
            if (state is CatalogUiState.Loading || state is CatalogUiState.Idle) {
                return false
            }
            loadingGeneration = null
            publish(state)
            return true
        }
    }

    fun cancel(): Long {
        synchronized(lock) {
            generation += 1
            loadingGeneration = null
            publish(CatalogUiState.Idle)
            return generation
        }
    }

    /**
     * Returns true when a load was in flight and is no longer current.
     * Selecting the same target again does not invalidate that load.
     */
    fun changeTarget(target: String): Boolean {
        synchronized(lock) {
            if (closed || target == activeTarget) {
                activeTarget = target
                return false
            }
            activeTarget = target
            val busy = loadingGeneration != null
            if (busy) {
                generation += 1
                loadingGeneration = null
                publish(CatalogUiState.Idle)
            }
            return busy
        }
    }

    fun close() {
        synchronized(lock) {
            closed = true
            generation += 1
            loadingGeneration = null
        }
    }
}
