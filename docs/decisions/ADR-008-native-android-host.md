# ADR-008: Native Android host

- Status: Accepted for the debug diagnostic host
- Date: 12 December 2026

## Context

The SDK is a library. JVM tests do not show an Android activity. A host application is the smallest way to launch the SDK on an emulator.

## Decision

`:app` is a native Android application module. It uses the existing Android Gradle Plugin 9.5.3 and the same built-in Kotlin compilation and Java 21 bytecode settings as `:sdk`. The UI is a platform `Activity` and platform views. Compose, extra AndroidX libraries, and a separate Kotlin plugin were not added.

The activity calls `isExpired` for three fixed cases. Expected Booleans live in the activity as case data. The SDK function is imported. Its comparison is not copied.

The manifest has no `INTERNET` permission.

The SDK bytecode target stays Java 21. The app packaged that library without a toolchain upgrade. No compatibility failure appeared, so no bytecode decision was reopened.

## Consequences

The debug APK can be installed on an emulator and can show the three expiry cases. That is application-level evidence. The reporter's Android release gate stays `NOT_VERIFIED`. ADR-006 stays open. A later day can add a real integration scenario. This ADR does not choose Media3, networking, or a release signing setup.

## Not chosen

Flutter, Compose, and an instrumented test runner were not used for this host. A hand-written copy of the expiry rule inside the app was rejected because the screen would then not be calling the SDK.
