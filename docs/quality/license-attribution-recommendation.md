# License and attribution recommendation

Date: 15 December 2026  
Status: **recommendation only** — no project-wide license has been applied

## Project license

**Recommend:** Apache License 2.0 **or** MIT for the original lab source, chosen
explicitly by the copyright holder before the first public push.

Do **not** add a LICENSE file until that decision is recorded. Do not invent
badges.

## Third-party (verified from common upstream metadata; not a legal opinion)

| Component | Typical upstream license | Notes |
| --- | --- | --- |
| OkHttp / MockWebServer 5.4.0 | Apache-2.0 | SDK dependency |
| kotlinx-serialization-json | Apache-2.0 | |
| JUnit 4.13.2 | EPL-1.0 | Tests |
| AndroidX / Media3 | Apache-2.0 | Host / media |
| Pytest / plugins | MIT | `automation/requirements-test.txt` |
| Playwright | Apache-2.0 | Browser automation; **do not** publish browser binary caches |
| Flutter / Dart SDK | BSD-style / Flutter terms | Host only |
| GitHub Actions (checkout, setup-*) | MIT (upstream Actions) | Pin full SHAs |

## Redistribution preference

Publish **source + manifests + wrapper** and rebuild instructions. Exclude
`.playwright-browsers`, Gradle caches, APK/AAR build outputs, and local Maven
artifacts unless redistribution rights are confirmed.

## Unresolved

- Whether the training local Maven AAR under `integration-labs/local-maven/` (if
  present) should ship in the public snapshot or be rebuilt via
  `:sdk:publish…ToLocalTrainingRepository`.
- Full SBOM / license compliance scan not executed (tooling limitation).
