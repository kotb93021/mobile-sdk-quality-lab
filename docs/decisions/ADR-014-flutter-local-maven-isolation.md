# ADR-014 — Isolate Flutter host consumption behind a local Maven artifact

Date: 14 December 2026  
Status: Accepted for Day 021 training

## Context

Day 021 needs a Flutter host that calls the real Android SDK `isExpired` function. The lab root build uses Android Gradle Plugin 9.5.3. The installed Flutter stable toolchain generates an Android project on AGP 9.0.1. Copying SDK Kotlin sources into the Flutter tree would duplicate production logic. Adding the Flutter module to the root Gradle build would couple incompatible plugin versions.

## Decision

1. Keep `integration-labs/flutter-sdk-host/` outside the root Gradle include list.
2. Publish `:sdk` release to `integration-labs/local-maven/` as `com.mobilesdkqualitylab:sdk:0.1.0-local`.
3. Consume that artifact from the Flutter Android app and declare OkHttp plus kotlinx-serialization explicitly.
4. Bridge only through a small MethodChannel adapter.

## Consequences

- Reproducible local consumption without Maven Central.
- Flutter and lab AGP versions can differ.
- Developers must publish the local artifact before the first Flutter Android build.
- External publication remains unapproved.
