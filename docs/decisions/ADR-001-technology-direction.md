# ADR-001: Technology direction

- Status: Accepted
- Date: 2 December 2026
- Scope: Direction only. No SDK or build has been created under this decision.

## Context

This portfolio needs to show native Android SDK engineering and the quality work around it: risk-based tests, root-cause analysis, regression protection, and continuous integration. A later Flutter client may show integration from another host. The first code a reviewer should be able to inspect is the SDK itself.

The development environment has a JDK, an Android SDK, and a booted emulator. Gradle has not been initialized, and no Android build has been run.

## Decision

Build the first implementation as a native Android library in Kotlin.

Use the Gradle Wrapper so later builds do not depend on a globally installed Gradle version. Use JUnit for contract tests and MockWebServer where the library talks to HTTP. Introduce Android Media3 only when a playback scenario is part of the library's responsibility. Add GitHub Actions after the same tasks pass on the local machine.

Treat Flutter as an optional later client of the native SDK. Do not implement the SDK inside Flutter, and do not make a Windows desktop target part of the quality baseline.

## Rationale

SDK failures that matter to integrators live in the native API: initialization, threading, error propagation, and behavior under bad responses. A Flutter plugin wrapping an untested core would hide that boundary.

Kotlin is the current language for Android libraries and matches the planned stack. A wrapper-based Gradle build is the artifact CI can run without depending on a local Android Studio installation. MockWebServer keeps network tests deterministic. Media3 is a concrete, industry-current media stack, so a playback case can be specific instead of generic.

Delaying Flutter keeps the first review focused on the SDK contract. Visual Studio would be required for Flutter Windows desktop builds, and that target does not test the Android SDK.

## Consequences

- The first code change needs a Gradle build that compiles before any feature is called complete.
- Test plans should target the Kotlin public API first.
- CI design waits until local Gradle tasks are known and have passed.
- A Flutter client, if approved later, consumes the SDK. It does not replace it.
- This ADR does not authorize creating modules, manifests, or tests by itself.

## Alternatives considered

| Alternative | Why it was not selected for the first phase |
|---|---|
| Flutter plugin first | The quality signal would sit in a UI client instead of the native SDK boundary. |
| Sample application before a library | An app can pass while the reusable API remains undefined. |
| CI before a local green build | The pipeline would encode tasks that have never succeeded. |
| Media3 before a contract test | Playback adds device and threading cost before the public API exists. |
