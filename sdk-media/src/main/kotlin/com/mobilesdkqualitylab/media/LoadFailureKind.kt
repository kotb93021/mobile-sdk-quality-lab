package com.mobilesdkqualitylab.media

/**
 * Why one media load failed.
 *
 * These names are the only failure labels the retry policy and the analytics
 * record. They are not raw exception text.
 */
enum class LoadFailureKind {
    UNAVAILABLE,
    NOT_FOUND,
    FORBIDDEN,
    INCOMPATIBLE_MEDIA,
    OTHER,
}

/**
 * Maps status codes and failure signals onto [LoadFailureKind].
 *
 * A parser failure wins over a transport failure. An HTTP status wins over a
 * bare "not found" flag. This function does not read headers or URLs.
 */
object LoadFailureClassifier {
    fun fromSignals(
        responseCode: Int?,
        parserFailure: Boolean,
        notFound: Boolean,
        transportFailure: Boolean,
    ): LoadFailureKind {
        if (parserFailure) {
            return LoadFailureKind.INCOMPATIBLE_MEDIA
        }
        if (responseCode != null) {
            return when (responseCode) {
                401, 403 -> LoadFailureKind.FORBIDDEN
                404, 410 -> LoadFailureKind.NOT_FOUND
                408, 429, 500, 502, 503, 504 -> LoadFailureKind.UNAVAILABLE
                else -> LoadFailureKind.OTHER
            }
        }
        if (notFound) {
            return LoadFailureKind.NOT_FOUND
        }
        if (transportFailure) {
            return LoadFailureKind.UNAVAILABLE
        }
        return LoadFailureKind.OTHER
    }
}

data class RetryDecision(
    val retry: Boolean,
    val delayMs: Long,
    val reason: String,
)

/**
 * Bounded retries for one load error.
 *
 * [errorCount] is how many failures this load has already seen, starting at 1.
 * Unavailable failures may be retried twice, at 200 ms and then 400 ms.
 * A third unavailable failure is exhaustion. Missing media, forbidden access,
 * an incompatible file, and any other failure are not retried.
 *
 * This decision is not an overall deadline for the media operation. Media3 may
 * also apply its own loader limit. A read timeout inside the HTTP stack is an
 * inactivity timeout on one read, not a budget for every retry.
 */
class PlaybackRetryPolicy(
    private val maxRetries: Int = 2,
) {
    fun decide(kind: LoadFailureKind, errorCount: Int): RetryDecision {
        if (kind != LoadFailureKind.UNAVAILABLE) {
            return RetryDecision(retry = false, delayMs = 0, reason = "permanent")
        }
        if (errorCount > maxRetries) {
            return RetryDecision(retry = false, delayMs = 0, reason = "exhausted")
        }
        val delayMs = (200L * errorCount).coerceAtMost(400L)
        return RetryDecision(retry = true, delayMs = delayMs, reason = "retry")
    }
}
