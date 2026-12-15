# Third-party notices

This training repository depends on open-source components. The project MIT
License covers original lab material only. Upstream licenses continue to apply
to their respective packages. Representative dependencies:

| Component | Manifest / location | Typical upstream license |
| --- | --- | --- |
| OkHttp / MockWebServer | `sdk/build.gradle.kts` | Apache-2.0 |
| kotlinx-serialization-json | `sdk/build.gradle.kts` | Apache-2.0 |
| JUnit 4 | module `build.gradle.kts` files | EPL-1.0 |
| AndroidX / Media3 | `app/`, `sdk-media/` Gradle files | Apache-2.0 |
| Pytest / Playwright | `automation/requirements-test.txt` | MIT / Apache-2.0 |
| Flutter / Dart SDK | `integration-labs/flutter-sdk-host/pubspec.yaml` | Upstream Flutter/Dart terms |
| GitHub Actions (checkout, setup-*) | `.github/workflows/` | Upstream Action licenses (commonly MIT) |

Consult each upstream project for authoritative license text. Do not treat this
file as a complete SBOM or legal opinion.
