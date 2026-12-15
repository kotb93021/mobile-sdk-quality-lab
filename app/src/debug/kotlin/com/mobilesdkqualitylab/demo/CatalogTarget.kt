package com.mobilesdkqualitylab.demo

/**
 * Fixed debug targets. None of these values is a user-typed URL.
 *
 * 10.0.2.2 is the Android emulator alias for the host machine's loopback.
 * The training API itself still binds to 127.0.0.1.
 */
enum class CatalogTarget(
    val wireName: String,
    val label: String,
    val endpoint: String,
    val token: String,
) {
    TRAINING(
        wireName = "training",
        label = "Training API",
        endpoint = "http://10.0.2.2:8765/v1/stories",
        token = "training-reader-token",
    ),
    UNAUTHORIZED(
        wireName = "unauthorized",
        label = "Unauthorized token",
        endpoint = "http://10.0.2.2:8765/v1/stories",
        token = "training-not-a-token",
    ),
    UNAVAILABLE(
        wireName = "unavailable",
        label = "Unavailable backend",
        endpoint = "http://10.0.2.2:8766/v1/stories",
        token = "training-reader-token",
    ),
    DELAYED(
        wireName = "delayed",
        label = "Delayed fixture",
        endpoint = "http://10.0.2.2:8767/v1/stories",
        token = "training-reader-token",
    ),
    MALFORMED(
        wireName = "malformed",
        label = "Malformed fixture",
        endpoint = "http://10.0.2.2:8768/v1/stories",
        token = "training-reader-token",
    ),
    ;

    companion object {
        fun fromWireName(wireName: String?): CatalogTarget? {
            if (wireName == null) {
                return null
            }
            return entries.firstOrNull { target -> target.wireName == wireName }
        }
    }
}
