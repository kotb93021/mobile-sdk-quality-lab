# Local training Maven artifact

| Field | Value |
| --- | --- |
| Group | `com.mobilesdkqualitylab` |
| Artifact | `sdk` |
| Version | `0.1.0-local` |
| Producer | Gradle module `:sdk` |
| Publish command | `.\gradlew.bat :sdk:publishSdkReleasePublicationToLocalTrainingRepository` |
| Repository path | `integration-labs/local-maven/` |

This folder is a local Maven repository for the Flutter training host only.
It is not Maven Central. Do not publish these files to an external registry.

Transitive runtime dependencies required by the AAR:

- `com.squareup.okhttp3:okhttp:5.4.0`
- `org.jetbrains.kotlinx:kotlinx-serialization-json:1.9.0`
