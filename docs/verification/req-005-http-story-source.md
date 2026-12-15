# Verification: REQ-005 HTTP story source

Date: 5 December 2026

Counts come from the JUnit XML `tests`, `failures`, `errors`, and `skipped` attributes. Host names are omitted. The 22 earlier tests and the 16 HTTP tests run in the same `:sdk:testDebugUnitTest` task. They are separate classes.

## Baseline before this change

HEAD was `12d39405bd31cb79bab53cc00bda1a03c0787e2f`, and the worktree was clean.

`:sdk:testDebugUnitTest --rerun-tasks` exited 0.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:01:41.773Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:01:41.808Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:01:41.813Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-05T10:01:41.818Z` | 7 | 0 | 0 | 0 |
| Total |  | 22 | 0 | 0 | 0 |

Passed count: 22. TC-001 through TC-022 passed. `HttpStorySourceTest` did not exist yet.

## Dependency selection

OkHttp 5.5.1 and MockWebServer 5.5.1 were the newest stable pair. `:sdk:assemble` then failed in `checkDebugAarMetadata`: `okhttp-android:5.5.1` requires compileSdk 37, and this module compiles against android-36. compileSdk was not changed. The pinned pair is OkHttp 5.4.0 and `mockwebserver3` 5.4.0. Its `aar-metadata.properties` says `minCompileSdk=36`.

`debugCompileClasspath` resolved:

| Requested | Resolved |
|---|---|
| `com.squareup.okhttp3:okhttp:5.4.0` | `okhttp-android:5.4.0` |
| `org.jetbrains.kotlinx:kotlinx-serialization-json:1.9.0` | `kotlinx-serialization-json-jvm:1.9.0` and `kotlinx-serialization-core-jvm:1.9.0` |
| `org.jetbrains.kotlin:kotlin-stdlib:2.2.10` from the Kotlin plugin | `kotlin-stdlib:2.2.21` |
| Okio, transitive | `okio-jvm:3.17.0` |

The test classpath adds `mockwebserver3:5.4.0` and JUnit 4.13.2. No AndroidX Startup artifact appears in that graph. The Kotlin Gradle Plugin version was not changed.

## Passing implementation on OkHttp 5.4.0

`:sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0 before the mutations.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:10:53.053Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-05T10:10:47.861Z` | 16 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:10:53.056Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:10:53.059Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-05T10:10:53.062Z` | 7 | 0 | 0 | 0 |
| Total |  | 38 | 0 | 0 | 0 |

Passed count: 38. The earlier 22 tests passed. The HTTP class contributed 16.

The HTTP suite standard output was:

```text
TC-023 request=GET /v1/stories Accept=application/json
TC-034 cause=java.net.SocketTimeoutException message=Read timed out
```

TC-034 took 0.736 seconds. The JUnit deadline for that method is 15 seconds. The server header delay is 5 seconds. The test client uses 300 millisecond connect, read, and write timeouts and a 500 millisecond call timeout.

Artifacts from that build: `sdk-debug.aar` 16788 bytes, `sdk-release.aar` 16297 bytes.

## Recorded fixtures

TC-023 and TC-024 sent this HTTP 200 body, and TC-023 expected `Success` containing `active` at `1001` and `open` with a null expiration at time `1000`:

```json
{
  "stories": [
    {"id": "expired", "expiresAtMillis": 999},
    {"id": "boundary", "expiresAtMillis": 1000},
    {"id": "active", "expiresAtMillis": 1001},
    {"id": "open", "expiresAtMillis": null}
  ]
}
```

TC-024 expected all four stories from the source. TC-025 sent `{"stories":[]}`. TC-026 sent HTTP 204 with no body. TC-027 sent HTTP 401. TC-028 and the first response of TC-035 sent HTTP 500. TC-037 sent HTTP 302 with a local `Location` and left a valid catalog queued for the destination. TC-029 and TC-038 sent `{`. TC-032 sent `{"stories":[{"id":"missing-expiry"}]}`. TC-033 sent `"expiresAtMillis":"2000"`.

## Mutation A — non-200 becomes an empty list

The status branch returned `emptyList()` instead of throwing. Tests were not edited. The task compiled. `:sdk:testDebugUnitTest --rerun-tasks` exited 1. Gradle reported `38 tests completed, 5 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:11:27.796Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-05T10:11:27.841Z` | 16 | 5 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:11:29.945Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:11:29.949Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-05T10:11:29.951Z` | 7 | 0 | 0 | 0 |
| Total |  | 38 | 5 | 0 | 0 |

Passed count: 33. Each failure was an `AssertionError` whose actual value was `Success(stories=[])`:

| Test | Assertion reached | Not reached |
|---|---|---|
| TC-026 line 98 | HTTP 200 is the only success status | No later assertion |
| TC-027 line 112 | HTTP 401 is `Failure` | No later assertion |
| TC-028 line 126 | HTTP 500 is `Failure` | The single-request assertion |
| TC-035 line 251 | The first response is `Failure` | The fresh `Success` assertion and the two-request assertion |
| TC-037 line 306 | A redirect is `Failure` | The assertion that the destination was not requested |

This violates REQ-005.2 and REQ-005.3. TC-023 stayed green because its response is HTTP 200. An earlier experiment on OkHttp 5.5.1 used a 204 response that also contained `{}`. That run failed four tests and did not fail TC-026, because the body could be rejected before the status branch. The fixture was changed to a 204 with no body before this recorded run. The 5.5.1 dependency was not kept.

Original `HttpStorySource.kt` bytes were restored. Match was true. Length 4155.

## Mutation B — missing expiration becomes null

After restoration, a missing `expiresAtMillis` was read as `JsonNull`. The task compiled. Exit 1. Gradle reported `38 tests completed, 1 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:11:39.423Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-05T10:11:34.203Z` | 16 | 1 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:11:39.427Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:11:39.431Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-05T10:11:39.433Z` | 7 | 0 | 0 | 0 |
| Total |  | 38 | 1 | 0 | 0 |

Passed count: 37. TC-032 failed at line 184. Expected `Failure`. Actual `Success(stories=[Story(id=missing-expiry, expiresAtMillis=null)])`. The fixture is HTTP 200 with `{"stories":[{"id":"missing-expiry"}]}`. This violates the missing-field rule in REQ-005.7. TC-024 stayed green because its stories include the field. Explicit null in the mixed catalog is a different input and remained valid.

Original `StoryCatalogJson.kt` bytes were restored. Match was true. Length 2996.

## Mutation C — Accept header removed

After restoration, the request builder no longer set `Accept`. The task compiled. Exit 1. Gradle reported `38 tests completed, 1 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:11:47.787Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-05T10:11:43.603Z` | 16 | 1 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:11:47.790Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:11:47.793Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-05T10:11:47.797Z` | 7 | 0 | 0 | 0 |
| Total |  | 38 | 1 | 0 | 0 |

Passed count: 37. TC-023 failed at line 48: `expected:<application/json> but was:<null>`. The filtered-list assertion had already passed. This violates REQ-005.1. No other test reads the Accept header, so this is the only detector. That is a real coverage limit, and the mutation did not survive.

Original bytes were restored. Match was true. Length 4155.

## Mutation D — quoted expiration accepted as Long

After restoration, a JSON string for `expiresAtMillis` was parsed with `toLong()`. The task compiled. Exit 1. Gradle reported `38 tests completed, 1 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:11:56.956Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-05T10:11:51.843Z` | 16 | 1 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:11:56.959Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:11:56.963Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-05T10:11:56.966Z` | 7 | 0 | 0 | 0 |
| Total |  | 38 | 1 | 0 | 0 |

Passed count: 37. TC-033 failed at line 198. Expected `Failure`. Actual `Success(stories=[Story(id=quoted, expiresAtMillis=2000)])`. The fixture uses `"expiresAtMillis":"2000"`. This violates REQ-005.7. TC-031 stayed green because it sends a numeric id, not a quoted timestamp.

Original bytes were restored. Match was true. Length 2996.

## Final restored run

`:sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0. `checkDebugAarMetadata` passed.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:12:15.489Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-05T10:12:10.360Z` | 16 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:12:15.493Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:12:15.496Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-05T10:12:15.499Z` | 7 | 0 | 0 | 0 |
| Total |  | 38 | 0 | 0 | 0 |

Passed count: 38. TC-034 took 0.659 seconds. The standard output was:

```text
TC-023 request=GET /v1/stories Accept=application/json
TC-034 cause=java.net.SocketTimeoutException message=timeout
```

The class is the same as the earlier passing run. The message is not. Both messages were observed on OkHttp 5.4.0.

Artifacts: `sdk-debug.aar` 16788 bytes, `sdk-release.aar` 16297 bytes.

The HTTP suite also wrote this to standard error during OkHttp class initialization: `Possibly running android unit test without robolectric`, followed by `Method isLoggable in android.util.Log not mocked`, with frames in `okhttp3.internal.platform.android.AndroidLog`. The tests still passed. The resolved client artifact is `okhttp-android`. These JVM tests do not show that the same calls succeed on an Android device.

These four mutations do not prove every other schema defect would be caught. Only TC-023 checks `Accept`. TC-032 is the missing-field detector. TC-033 is the quoted-number detector.

## Independent review

Date: 5 December 2026. Baseline commit `12d39405bd31cb79bab53cc00bda1a03c0787e2f`. The reviewer reran `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks` on the worktree before adding tests.

### Original suite

Exit 0. 38 executed, 38 passed, 0 failed, 0 errors, 0 skipped. That is 22 earlier tests plus 16 HTTP tests.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:43:33.977Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-05T10:43:34.016Z` | 16 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:43:39.179Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:43:39.183Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-05T10:43:39.185Z` | 7 | 0 | 0 | 0 |
| Total |  | 38 | 0 | 0 | 0 |

The HTTP standard output was `TC-023 request=GET /v1/stories Accept=application/json` and `TC-034 cause=java.net.SocketTimeoutException message=timeout`. Standard error contained `Method isLoggable in android.util.Log not mocked`, with frames in `okhttp3.internal.platform.android.AndroidLog`. The suite still had 0 errors. The warning is printed while OkHttp selects a platform. It did not fail an assertion and it did not hide the later assertion results. It was not suppressed, and default Android stub values were not enabled.

### Dependency graph

`debugCompileClasspath` resolved `okhttp-android:5.4.0`, `kotlinx-serialization-json-jvm:1.9.0`, `kotlinx-serialization-core-jvm:1.9.0`, `okio-jvm:3.17.0`, and `kotlin-stdlib:2.2.21`. The Kotlin plugin request remains 2.2.10. MockWebServer is `testImplementation` of `mockwebserver3:5.4.0` and is absent from `debugRuntimeClasspath`.

`debugRuntimeClasspath` also resolves `androidx.startup:startup-runtime:1.2.0`, `androidx.tracing:tracing:1.0.0`, and `androidx.annotation:annotation:1.10.0`. Those come from `okhttp-android`. The earlier compile-classpath note in this file does not list them because they are runtime dependencies. The unpacked `okhttp-android` 5.4.0 manifest references `androidx.startup.InitializationProvider`, and its `aar-metadata.properties` says `minCompileSdk=36`. The manifest `minSdkVersion` is 21. This module's minSdk is 24 and compileSdk is 36. No Gradle, Android Gradle Plugin, or Kotlin plugin version was changed.

Official OkHttp 5.4.0 requires Android API 21 and Java 8. Official kotlinx.serialization 1.9.0 is built for Kotlin 2.2.0. The compiler here is 2.2.10 and the resolved stdlib is 2.2.21. That is a dependency resolution inside the 2.2 line, not a toolchain upgrade. It does not make serialization 1.10.0 or OkHttp 5.5.1 valid choices for this module.

### HTTP 503 experiment

A bounded local probe used the public `HttpStorySource` constructor, so it used the shared production client. After 13 single catalog requests, the server returned HTTP 503 with `Retry-After: 0` and then a valid HTTP 200 catalog. `requestCount` moved from 13 to 15, and `loadAvailableStories` returned `Success` for the second body. HTTP 503 without `Retry-After` moved the count by 1 and returned `Failure`. HTTP 408, with a valid HTTP 200 queued behind it, also moved the count by 1 and returned `Failure`.

The OkHttp 5.4.0 `RetryAndFollowUpInterceptor` bytecode checks `retryOnConnectionFailure` on the 408 path and returns no follow-up when the flag is false. The 503 path does not check that flag. When `Retry-After` parses as 0, it returns the same request. The exact guarantee of this configuration is: one application call to `execute`, no redirect following, and no connection-failure retry. It is not a guarantee that HTTP 503 with `Retry-After: 0` produces only one packet.

### Parser defect, failing before the change

The same probe accepted `+2000` and `02000` as `expiresAtMillis=2000`. Boolean, decimal, and exponent values were already rejected. `Long.MIN_VALUE` and `Long.MAX_VALUE` were already preserved. Integers outside that range already threw `StorySourceException` caused by `NumberFormatException`. A JSON array root, a non-array `stories` field, a non-object story, and a missing `id` were already rejected.

TC-039 through TC-050 were added before the parser change. `.\gradlew.bat :sdk:testDebugUnitTest --rerun-tasks` exited 1. Gradle reported `50 tests completed, 2 failed`.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:49:06.827Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-05T10:49:06.867Z` | 28 | 2 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:49:12.031Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:49:12.035Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-05T10:49:12.037Z` | 7 | 0 | 0 | 0 |
| Total |  | 50 | 2 | 0 | 0 |

Passed count: 48. Both failures were `AssertionError`. TC-046 at line 452 expected `Failure` and got `Success(stories=[Story(id=plus, expiresAtMillis=2000)])`. TC-047 at line 466 expected `Failure` and got `Success(stories=[Story(id=padded, expiresAtMillis=2000)])`. The other new tests passed on the old parser.

The correction rejects a literal unless it is an optional minus followed by `0` or by a non-zero digit and more digits. `toLong()` still enforces the `Long` range and still keeps `NumberFormatException`.

### Corrected suite

Exit 0. 50 executed, 50 passed, 0 failed, 0 errors, 0 skipped.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `AvailableStoriesTest` | `2026-12-05T10:49:59.305Z` | 7 | 0 | 0 | 0 |
| `HttpStorySourceTest` | `2026-12-05T10:49:54.077Z` | 28 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:49:59.309Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:49:59.312Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-05T10:49:59.315Z` | 7 | 0 | 0 | 0 |
| Total |  | 50 | 0 | 0 | 0 |

### Mutations on the corrected suite

Tests were not edited. Each mutation was restored before the next one. Hash comparison of both source files matched the backup after every mutation. Every defective version compiled.

| Mutation | Timestamp of `HttpStorySourceTest` | Executed | Failed | Errors | Skipped | Assertion reached |
|---|---|---:|---:|---:|---:|---|
| A. Non-200 returns `emptyList()` | `2026-12-05T10:51:02.305Z` | 50 | 5 | 0 | 0 | TC-026 line 98, TC-027 line 112, TC-028 line 126, TC-035 line 251, TC-037 line 306. Actual value `Success(stories=[])`. Later assertions in those tests did not run |
| B. Missing expiration becomes `JsonNull` | `2026-12-05T10:51:08.861Z` | 50 | 1 | 0 | 0 | TC-032 line 184. Actual `Success(stories=[Story(id=missing-expiry, expiresAtMillis=null)])` |
| C. Accept header removed | `2026-12-05T10:51:18.187Z` | 50 | 1 | 0 | 0 | TC-023 line 48. `expected:<application/json> but was:<null>`. The payload assertion had passed |
| D. Quoted timestamp accepted | `2026-12-05T10:51:26.629Z` | 50 | 1 | 0 | 0 | TC-033 line 198. Actual `Success(stories=[Story(id=quoted, expiresAtMillis=2000)])` |
| E. `followRedirects(true)` | `2026-12-05T10:51:36.126Z` | 50 | 1 | 0 | 0 | TC-037 line 306. Actual `Success(stories=[Story(id=active, expiresAtMillis=1001), Story(id=open, expiresAtMillis=null)])`. Lines 312 and 313 did not run |

Passed counts were 45, 49, 49, 49, and 49. None of the five mutations survived. Mutation E shows that TC-037 detects followed redirect data through the result assertion. It does not, in that run, detect it through the recorded path or the request count.

## What the independent review does not prove

These tests do not run on an Android device. They do not call a production API. They do not prove that every non-200 status is free of an OkHttp follow-up. `Failure` still has no diagnostic payload. Only TC-023 checks `Accept`. TC-037's path assertion is not evidence when the result assertion fails first.

### Restored suite and both AAR files

After the mutations, `followRedirects` was false, the Accept header was present, and the integer-literal check was present. `.\gradlew.bat :sdk:testDebugUnitTest :sdk:assemble --rerun-tasks` exited 0. `checkDebugAarMetadata` passed.

| Suite | Timestamp | Executed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|
| `HttpStorySourceTest` | `2026-12-05T10:54:31.137Z` | 28 | 0 | 0 | 0 |
| `AvailableStoriesTest` | `2026-12-05T10:54:36.314Z` | 7 | 0 | 0 | 0 |
| `StoriesSdkTest` | `2026-12-05T10:54:36.317Z` | 5 | 0 | 0 | 0 |
| `StoryExpiryTest` | `2026-12-05T10:54:36.320Z` | 3 | 0 | 0 | 0 |
| `StoryLoadTest` | `2026-12-05T10:54:36.323Z` | 7 | 0 | 0 | 0 |
| Total |  | 50 | 0 | 0 | 0 |

Passed count: 50. `sdk-debug.aar` is 16866 bytes and `sdk-release.aar` is 16354 bytes. The earlier 16788 and 16297 byte artifacts belong to the 38-test source, before the integer-literal check.
