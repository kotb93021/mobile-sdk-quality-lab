package com.mobilesdkqualitylab.media

/**
 * Keeps analytics fields on a short allowlist.
 *
 * A media id may be a synthetic name such as `story-motion`. A URL, a file
 * path, an authorization header, or the training token is stored as `redacted`.
 * Error text is reduced to a category. The original sentence is not stored.
 */
object AnalyticsPrivacy {
    private val forbidden = listOf(
        "authorization",
        "training-reader-token",
        "training-editor-token",
        "bearer ",
    )

    fun mediaId(raw: String): String {
        if (containsForbidden(raw) || raw.contains("://") || raw.contains("/") || raw.contains("\\")) {
            return "redacted"
        }
        if (!raw.matches(Regex("[a-z0-9-]{1,40}"))) {
            return "redacted"
        }
        return raw
    }

    fun category(errorText: String?): String {
        if (errorText.isNullOrBlank()) {
            return "none"
        }
        if (containsForbidden(errorText)) {
            return "redacted"
        }
        return when {
            errorText.contains("PARSING") || errorText.contains("DECODING") ||
                errorText.contains("MALFORMED") -> "incompatible_media"
            errorText.contains("TIMEOUT") || errorText.contains("NETWORK") ||
                errorText.contains("IO_") -> "unavailable"
            errorText.contains("PERMISSION") || errorText.contains("CLEARTEXT") -> "forbidden"
            else -> "playback_error"
        }
    }

    fun containsForbidden(text: String): Boolean {
        val lower = text.lowercase()
        return forbidden.any { lower.contains(it) }
    }
}
