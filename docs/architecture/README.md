# Architecture

This directory will describe how the SDK is divided into modules and how data moves across its public boundary.

The current implementation is one Android library module, `:sdk`, in package `com.mobilesdkqualitylab.sdk`. `StoriesSDK` is the public entry point. It loads from an injected `StorySource` and reuses `availableStories` and `isExpired`. `getAvailableStories` returns the filtered list and propagates exceptions. `loadAvailableStories` returns `StoryLoadResult` and catches only `StorySourceException`. `HttpStorySource` is the HTTP implementation of `StorySource`. Component boundaries are in `sdk-component-design.md`. The HTTP path is in `http-data-flow.md`. See ADR-001 through ADR-005. Instrumented device checks are in `android-instrumentation.md` and ADR-013. UI Automator journeys are in `mobile-automation.md`. Flutter local-Maven consumption is in `flutter-sdk-integration.md` and ADR-014.
