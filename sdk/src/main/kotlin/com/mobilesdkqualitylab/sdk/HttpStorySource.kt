package com.mobilesdkqualitylab.sdk

import java.io.IOException
import java.util.concurrent.TimeUnit
import okhttp3.HttpUrl
import okhttp3.HttpUrl.Companion.toHttpUrlOrNull
import okhttp3.OkHttpClient
import okhttp3.Request

/**
 * REQ-005. Loads stories with one synchronous call to OkHttp `Call.execute`.
 *
 * One `loadStories` invocation builds one GET and calls `execute` once. That is
 * not a guarantee of one physical HTTP request. On OkHttp 5.4.0, HTTP 503 with
 * `Retry-After: 0` was observed to produce a follow-up request even though
 * `retryOnConnectionFailure` is false. That observation is characterization
 * evidence. This class does not implement a retry policy.
 *
 * This class blocks the caller until the response is read or a timeout fires.
 * Do not call it from the Android main thread.
 *
 * The public constructor checks the endpoint before any request is sent.
 * A malformed endpoint raises [IllegalArgumentException]. A failed request raises
 * [StorySourceException]. Those are different failures.
 *
 * The shared client is reused across instances created with the endpoint-only constructor.
 * A caller may pass its own client. This class does not add an Authorization header.
 * It does not follow redirects, does not retry the connection, and uses finite
 * connect, read, write, and call timeouts. Response bodies are closed on every path.
 *
 * This type does not filter expired stories and does not log response bodies.
 * An Android host still needs the INTERNET permission and its own network-security
 * configuration. This library does not enable cleartext traffic.
 */
class HttpStorySource private constructor(
    private val endpoint: HttpUrl,
    private val client: OkHttpClient,
) : StorySource {
    constructor(endpoint: String) : this(
        endpoint = parseEndpoint(endpoint),
        client = sharedClient,
    )

    constructor(
        endpoint: String,
        client: OkHttpClient,
    ) : this(
        endpoint = parseEndpoint(endpoint),
        client = client,
    )

    override fun loadStories(): List<Story> {
        val request = Request.Builder()
            .url(endpoint)
            .get()
            .header("Accept", "application/json")
            .build()

        try {
            client.newCall(request).execute().use { response ->
                if (response.code != 200) {
                    throw StorySourceException(
                        "HTTP status ${response.code} is not accepted.",
                    )
                }
                return parseStoryCatalog(response.body.string())
            }
        } catch (exception: IOException) {
            throw StorySourceException(
                "The story request failed.",
                exception,
            )
        }
    }

    companion object {
        internal const val CONNECT_TIMEOUT_MILLIS: Long = 5_000
        internal const val READ_TIMEOUT_MILLIS: Long = 5_000
        internal const val WRITE_TIMEOUT_MILLIS: Long = 5_000
        internal const val CALL_TIMEOUT_MILLIS: Long = 10_000

        private val sharedClient: OkHttpClient = newClient()

        fun newClient(
            connectTimeoutMillis: Long = CONNECT_TIMEOUT_MILLIS,
            readTimeoutMillis: Long = READ_TIMEOUT_MILLIS,
            writeTimeoutMillis: Long = WRITE_TIMEOUT_MILLIS,
            callTimeoutMillis: Long = CALL_TIMEOUT_MILLIS,
        ): OkHttpClient {
            return OkHttpClient.Builder()
                .followRedirects(false)
                .followSslRedirects(false)
                .retryOnConnectionFailure(false)
                .connectTimeout(connectTimeoutMillis, TimeUnit.MILLISECONDS)
                .readTimeout(readTimeoutMillis, TimeUnit.MILLISECONDS)
                .writeTimeout(writeTimeoutMillis, TimeUnit.MILLISECONDS)
                .callTimeout(callTimeoutMillis, TimeUnit.MILLISECONDS)
                .build()
        }

        private fun parseEndpoint(endpoint: String): HttpUrl {
            val url = endpoint.toHttpUrlOrNull()
            if (url == null || (url.scheme != "http" && url.scheme != "https")) {
                throw IllegalArgumentException(
                    "Endpoint must be an absolute http or https URL.",
                )
            }
            if (url.username.isNotEmpty() || url.password.isNotEmpty()) {
                throw IllegalArgumentException(
                    "Endpoint must not include credentials.",
                )
            }
            return url
        }
    }
}
