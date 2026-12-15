package com.mobilesdkqualitylab.flutter_sdk_host

import com.mobilesdkqualitylab.sdk.isExpired
import io.flutter.plugin.common.MethodCall
import io.flutter.plugin.common.MethodChannel

/**
 * Thin MethodChannel adapter over the published Android SDK artifact.
 *
 * Argument validation happens here before any native SDK call.
 * Floating-point numbers are rejected; they are not truncated to Long.
 */
internal class SdkBridge : MethodChannel.MethodCallHandler {
    override fun onMethodCall(call: MethodCall, result: MethodChannel.Result) {
        when (call.method) {
            "isExpired" -> handleIsExpired(call, result)
            else -> result.notImplemented()
        }
    }

    private fun handleIsExpired(call: MethodCall, result: MethodChannel.Result) {
        val current = readEpochMillis(call, "currentTime") ?: run {
            result.error(ERROR_INVALID_ARGUMENT, "currentTime must be a whole-number epoch millis value", null)
            return
        }
        val expiry = readEpochMillis(call, "expiryTime") ?: run {
            result.error(ERROR_INVALID_ARGUMENT, "expiryTime must be a whole-number epoch millis value", null)
            return
        }
        try {
            result.success(isExpired(current, expiry))
        } catch (thrown: Throwable) {
            result.error(ERROR_NATIVE_FAILURE, "native isExpired failed", null)
        }
    }

    /**
     * Accepts signed 64-bit integers only.
     * Dart ints that fit in a platform int arrive as Int or Long.
     * Double and fractional values are rejected without truncation.
     */
    private fun readEpochMillis(call: MethodCall, key: String): Long? {
        if (!call.hasArgument(key)) {
            return null
        }
        return when (val value = call.argument<Any?>(key)) {
            null -> null
            is Long -> value
            is Int -> value.toLong()
            is Short -> value.toLong()
            is Byte -> value.toLong()
            is Double -> null
            is Float -> null
            is String -> null
            is Boolean -> null
            else -> null
        }
    }

    companion object {
        const val CHANNEL = "com.mobilesdkqualitylab.flutter_sdk_host/sdk"
        const val ERROR_INVALID_ARGUMENT = "invalid_argument"
        const val ERROR_NATIVE_FAILURE = "native_failure"
    }
}
