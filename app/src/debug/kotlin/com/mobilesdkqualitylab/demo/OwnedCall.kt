package com.mobilesdkqualitylab.demo

import okhttp3.Call

/**
 * Cancels one OkHttp call. It does not call [okhttp3.OkHttpClient.dispatcher] cancelAll.
 *
 * [cancel] before [bind], during [Call.execute], and after the call finished are all safe.
 * Cancelling this handle does not cancel a call that was never bound to it.
 * A cancelled call does not mean the server stopped doing work.
 */
class OwnedCallCancel(
    val bound: Boolean,
    val callCanceled: Boolean,
)

class OwnedCall {
    private val lock = Any()
    private var call: Call? = null
    private var cancelled: Boolean = false

    fun bind(call: Call) {
        val cancelNow = synchronized(lock) {
            this.call = call
            cancelled
        }
        if (cancelNow) {
            call.cancel()
        }
    }

    fun cancel(): OwnedCallCancel {
        val current = synchronized(lock) {
            cancelled = true
            call
        }
        current?.cancel()
        return OwnedCallCancel(
            bound = current != null,
            callCanceled = current?.isCanceled() == true,
        )
    }

    fun isCancelled(): Boolean {
        return synchronized(lock) { cancelled }
    }
}
