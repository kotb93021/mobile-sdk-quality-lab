# ADR-005: HTTP client and JSON tree parsing

- Status: Accepted
- Date: 5 December 2026
- Scope: `HttpStorySource` and the lab catalog schema. No sample app is included.

## Context

REQ-003 left the source outside the SDK. REQ-004 maps `StorySourceException` to `Failure` and lets every other exception propagate. The next source is HTTP. The toolchain stays Gradle 9.6.1, Android Gradle Plugin 9.5.3, Kotlin Gradle Plugin 2.2.10, JDK 21, compileSdk 36, and minSdk 24.

## Decision

Use OkHttp 5.4.0 as the client and MockWebServer 5.4.0 (`com.squareup.okhttp3:mockwebserver3`) as the test server. Use kotlinx-serialization-json 1.9.0 to parse a JSON tree with `Json.parseToJsonElement`. Do not apply the serialization compiler plugin and do not generate serializers.

`HttpStorySource` implements `StorySource`. The public constructor takes an endpoint string. An internal constructor takes a caller-supplied `OkHttpClient` so tests can shorten timeouts without putting OkHttp types on the public SDK surface. One shared client serves every public instance.

The client sets `followRedirects(false)`, `followSslRedirects(false)`, and `retryOnConnectionFailure(false)`. Connect, read, and write timeouts are 5 seconds. The call timeout is 10 seconds. `response.use` closes the body.

Non-200 statuses, `IOException`, and schema failures throw `StorySourceException`. `StoriesSDK` is unchanged.

## Why these versions

OkHttp 5.5.1 is the current stable release. Its `okhttp-android` artifact declares `minCompileSdk=37`. `:sdk:checkDebugAarMetadata` failed on that artifact because this module compiles against android-36. The compileSdk was not raised. OkHttp 5.4.0 declares `minCompileSdk=36`, which this module already meets. MockWebServer uses the same version. The 5.0.0 changelog moved the supported test server to the `mockwebserver3` package. The older `okhttp3.mockwebserver` artifact is the obsolete one.

kotlinx-serialization 1.9.0 is built for Kotlin 2.2.0. Release 1.10.0 is built for Kotlin 2.3.0, and 1.13.0 is the newest release on Maven Central, built for Kotlin 2.4.10. Those newer releases were not selected because the Kotlin plugin stays at 2.2.10.

OkHttp's published requirement is Android 5.0 (API 21) and Java 8 or newer. minSdk 24 and JDK 21 satisfy that. The resolved Android graph is `okhttp-android` 5.4.0 and Okio 3.17.0. It does not contain AndroidX Startup. Gradle resolved `kotlin-stdlib` 2.2.21 because OkHttp requests it and the plugin requests 2.2.10. The compiler plugin was not changed. The stdlib selection is the higher of those two requests.

## Why a tree, not a generated serializer

The schema rules reject a numeric id and a numeric string. A generated `String` or `Long` serializer can coerce those values. Reading `JsonPrimitive.isString` and the raw literal makes the rejection explicit. Unknown fields stay in the tree and are not copied onto `Story`.

## Consequences

- The source blocks the calling thread.
- `Failure` still has no message or cause. The cause is visible only when the caller uses `getAvailableStories`.
- An Android host must supply `INTERNET` and any cleartext policy it needs. This library does not add either.
- JVM tests run the Android OkHttp artifact. They are not device tests.
- OkHttp 5.5.1 remains unusable here until compileSdk is allowed to move to 37.

Amendment, 5 December 2026: `retryOnConnectionFailure(false)` is not a promise that OkHttp will never send a second HTTP request. In OkHttp 5.4.0 the 408 follow-up checks that flag. The 503 follow-up does not. A local MockWebServer experiment on the production client sent two requests for HTTP 503 with `Retry-After: 0` and then accepted the second HTTP 200 body. HTTP 503 without that header, and HTTP 408, each produced one request and `Failure`. The application code still calls `execute` once and does not retry.

The same review found that kotlinx.serialization 1.9.0 accepts the literals `+2000` and `02000`. `toLong()` then accepted them. The parser now requires the RFC 8259 integer form before calling `toLong()`. The dependency versions were not changed.

Amendment, 7 December 2026: the client flags and the single `execute` call remain the accepted implementation. They are not a decision that one physical HTTP request is required. ADR-006 records three open alternatives and does not select one. No retry behavior was added in that amendment.

## Official references

- OkHttp changelog, including 5.0.0 and 5.4.0: `https://lysine.dev/okhttp/changelogs/changelog/`
- OkHttp requirements and the `mockwebserver3` coordinate: `https://github.com/square/okhttp/blob/master/README.md`
- Maven Central okhttp metadata, latest stable 5.5.1: `https://repo1.maven.org/maven2/com/squareup/okhttp3/okhttp/maven-metadata.xml`
- `okhttp-android` 5.4.0 `aar-metadata.properties`: `minCompileSdk=36`
- `okhttp-android` 5.5.1 `aar-metadata.properties`: `minCompileSdk=37`
- kotlinx-serialization 1.9.0: `https://github.com/Kotlin/kotlinx.serialization/releases/tag/v1.9.0`
- kotlinx-serialization 1.10.0, based on Kotlin 2.3.0: `https://github.com/Kotlin/kotlinx.serialization/releases/tag/v1.10.0`
