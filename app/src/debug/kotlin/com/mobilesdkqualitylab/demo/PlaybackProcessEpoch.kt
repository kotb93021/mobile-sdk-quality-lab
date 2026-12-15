package com.mobilesdkqualitylab.demo

import java.util.UUID

/**
 * One id for this process.
 *
 * Rotation keeps the id. A new process gets a new id, including after the
 * system restores a task. The id is not a user identifier.
 */
object PlaybackProcessEpoch {
    val id: String = UUID.randomUUID().toString()
}
