# ADR-002: Build toolchain for the first library

- Status: Accepted
- Date: 2 December 2026

## Context

The lab needs a minimal Android library module that compiles with the JDK and Android SDK already installed. Platform `android-36` and build-tools `36.0.0` are present. Build-tools `37` is not installed, and this phase does not add SDK packages.

## Decision

| Piece | Pinned version | Why this version |
|---|---|---|
| Gradle Wrapper | 9.6.1 | AGP 9.5 requires Gradle 9.6.0 or newer. 9.6.1 is the latest 9.6 patch. |
| Android Gradle Plugin | 9.5.3 | Latest 9.5 patch. It supports API 36 and defaults to build-tools 36.0.0. |
| Kotlin Gradle Plugin | 2.2.10 | Declared runtime version for built-in Kotlin in AGP 9.0 through 9.5. |
| JUnit | 4.13.2 | Direct test dependency for local JVM tests. |
| compileSdk | 36 | Requested lab target, and it is already installed. |
| minSdk | 24 | Requested lab floor. |
| Java bytecode | 21 | Matches the installed JDK used to run Gradle. |

The module applies `com.android.library` only. AGP 9 compiles Kotlin through built-in Kotlin, so `org.jetbrains.kotlin.android` is not applied. The Kotlin version is pinned with a `kotlin-gradle-plugin` classpath entry, which is the documented way to choose a version when built-in Kotlin is enabled.

The wrapper distribution URL is `https://services.gradle.org/distributions/gradle-9.6.1-bin.zip`, with `distributionSha256Sum` set to the checksum published by Gradle.

## Sources

- AGP and Gradle compatibility: https://developer.android.com/build/releases/about-agp
- AGP 9.5 compatibility, including build-tools 36.0.0 and API levels through 37: https://developer.android.com/build/releases/agp-9-5-0-release-notes
- Built-in Kotlin and the AGP 9.0–9.5 default of Kotlin 2.2.10: https://developer.android.com/build/migrate-to-built-in-kotlin
- API 36 minimum AGP 8.9.1: https://developer.android.com/build/releases/about-agp
- Gradle JVM support, including running Gradle on Java 21: https://docs.gradle.org/9.6.1/userguide/compatibility.html
- Gradle 9.6.1 checksums: https://gradle.org/release-checksums/

## Consequences

- The first build does not need a new Android SDK download.
- AGP 9.6 was not selected. Its default build-tools version is 37.0.0, which is not installed.
- The production function does not call Android APIs. The Android module still establishes the library build that later SDK code will use.
- A demo application is not part of this decision.

## Verification

The wrapper, compile, test, and AAR results are recorded in `docs/verification/req-001-unit-tests.md`.
