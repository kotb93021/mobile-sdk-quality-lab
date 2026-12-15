# Publication inclusion / exclusion manifest

Source revision: `bc16f47f441b134b7c0e75b25b9b487e4a25542a`  
Strategy: **Option B** — clean source snapshot (no original `.git`)  
Candidate root: sibling directory `mobile-sdk-quality-lab-public-candidate`

## Include

- `sdk/`, `sdk-media/`, `app/` (source and androidTest; not `build/`)
- `api-quality-lab/` source, Postman collection, web dashboard (not `data/`, `reports/`, `.tools/`)
- `automation/` (not `.venv`, caches, browsers)
- `ci/` (Python modules and README; not `__pycache__`)
- `.github/workflows/`
- `engineering-labs/quality-evidence-reporter/`
- `engineering-labs/ai-claim-evaluator/`
- `engineering-labs/git-workflow/` (training notes only)
- `integration-labs/flutter-sdk-host/` source + `pubspec.*` (not `build/`, `.dart_tool/`, local.properties)
- `integration-labs/local-maven/` if present (local training AAR metadata — review redistribution)
- `docs/` except internal security audit
- `AGENTS.md`, root `README.md`, `.gitignore`, `.gitattributes` if present
- Gradle wrapper (`gradlew`, `gradlew.bat`, `gradle/wrapper/`)
- Root `settings.gradle.kts`, `build.gradle.kts`, module Gradle files

## Exclude from public candidate

- `.git/` (entire original history)
- `.venv/`, `.playwright-browsers/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`
- `reports/` (raw CI/device logs; use sanitized acceptance summary instead)
- `**/build/`, `.gradle/`, `local.properties`, IDE `.idea/`, `*.iml`
- `api-quality-lab/data/`, `*.sqlite*`, `api-quality-lab/reports/`
- `docs/quality/publication-security-audit.md` (internal only)
- Unreviewed screenshots/traces/browser auth state
- Unnecessary APK/AAR under build outputs (prefer rebuild instructions)

## Notes

- Synthetic tokens `training-reader-token` / `training-editor-token` are intentional training fixtures (loopback only).
- Day verification docs with machine-local absolute paths should be rewritten to relative commands or retained with path scrubbing in the candidate copy step.
