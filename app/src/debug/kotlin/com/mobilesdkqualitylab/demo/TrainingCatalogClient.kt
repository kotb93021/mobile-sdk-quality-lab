package com.mobilesdkqualitylab.demo

import com.mobilesdkqualitylab.sdk.HttpStorySource
import java.util.concurrent.TimeUnit
import okhttp3.HttpUrl.Companion.toHttpUrl
import okhttp3.OkHttpClient

/**
 * Builds on the SDK client and adds a header only for the training origin.
 *
 * No response cache is installed. Each load therefore calls the network again.
 * [owned] cancels only the call bound for this load.
 *
 * [HttpStorySource.newClient] still defaults to a 5 second read timeout and a 10 second
 * call timeout. This debug client waits longer so a local fixture can hold one response
 * open across an activity recreation. The SDK defaults are not changed.
 */
fun trainingCatalogClient(endpoint: String, token: String, owned: OwnedCall): OkHttpClient {
    val expected = endpoint.toHttpUrl()
    return HttpStorySource.newClient().newBuilder()
        .readTimeout(60, TimeUnit.SECONDS)
        .callTimeout(75, TimeUnit.SECONDS)
        .addInterceptor { chain ->
            val request = chain.request()
            val header = bearerForTrainingRequest(request.method, request.url, expected, token)
            val next = if (header == null) {
                request
            } else {
                request.newBuilder().header("Authorization", header).build()
            }
            chain.proceed(next)
        }
        .addInterceptor { chain ->
            owned.bind(chain.call())
            chain.proceed(chain.request())
        }
        .build()
}
