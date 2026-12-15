package com.mobilesdkqualitylab.demo

import okhttp3.HttpUrl

/**
 * Returns a bearer value only for a GET to the configured catalog URL.
 *
 * A different method, scheme, host, port, or path receives no Authorization header.
 */
fun bearerForTrainingRequest(
    method: String,
    requestUrl: HttpUrl,
    endpoint: HttpUrl,
    token: String,
): String? {
    if (!method.equals("GET", ignoreCase = true)) {
        return null
    }
    if (requestUrl.scheme != endpoint.scheme) {
        return null
    }
    if (requestUrl.host != endpoint.host) {
        return null
    }
    if (requestUrl.port != endpoint.port) {
        return null
    }
    if (requestUrl.encodedPath != endpoint.encodedPath) {
        return null
    }
    return "Bearer $token"
}
