package com.mobilesdkqualitylab.media

import androidx.media3.common.C
import androidx.media3.common.ParserException
import androidx.media3.datasource.HttpDataSource
import androidx.media3.exoplayer.upstream.DefaultLoadErrorHandlingPolicy
import androidx.media3.exoplayer.upstream.LoadErrorHandlingPolicy
import java.io.FileNotFoundException

/**
 * Applies [PlaybackRetryPolicy] to one Media3 load error.
 *
 * Fallback to another location or track is not used. There is one local URL.
 * [getMinimumLoadableRetryCount] is 3 so Media3 can perform the two retries
 * the policy allows. Media3 may still stop a load for its own reasons.
 * The delay returned here is not a deadline for the whole playback session.
 */
class FixtureLoadErrorPolicy : DefaultLoadErrorHandlingPolicy(3) {
    private val policy = PlaybackRetryPolicy()

    override fun getRetryDelayMsFor(loadErrorInfo: LoadErrorHandlingPolicy.LoadErrorInfo): Long {
        val decision = policy.decide(kindOf(loadErrorInfo.exception), loadErrorInfo.errorCount)
        return if (decision.retry) decision.delayMs else C.TIME_UNSET
    }

    override fun getFallbackSelectionFor(
        fallbackOptions: LoadErrorHandlingPolicy.FallbackOptions,
        loadErrorInfo: LoadErrorHandlingPolicy.LoadErrorInfo,
    ): LoadErrorHandlingPolicy.FallbackSelection? = null

    private fun kindOf(exception: Throwable): LoadFailureKind {
        var responseCode: Int? = null
        var parserFailure = false
        var notFound = false
        var transportFailure = false
        var current: Throwable? = exception
        while (current != null) {
            when (current) {
                is ParserException -> parserFailure = true
                is FileNotFoundException -> notFound = true
                is HttpDataSource.InvalidResponseCodeException -> responseCode = current.responseCode
                is HttpDataSource.HttpDataSourceException -> transportFailure = true
            }
            current = current.cause
        }
        return LoadFailureClassifier.fromSignals(responseCode, parserFailure, notFound, transportFailure)
    }
}
