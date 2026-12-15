# Agent instructions — Mobile SDK Quality Lab

Concise rules for AI agents working in this repository. Authoritative detail lives
in linked documents. Do not treat generated text or code as verified outcomes.

## Project structure

| Path | Responsibility |
| --- | --- |
| `sdk/`, `sdk-media/`, `app/` | Kotlin/Android training SDK and host |
| `api-quality-lab/` | Loopback CatalogServer, SQLite, media fixtures, Postman |
| `automation/` | Pytest framework, Playwright Chromium, evidence adapters |
| `ci/` | Local pipeline, execution manifest, CI-scope quality gate |
| `engineering-labs/quality-evidence-reporter/` | Evidence parsing and scoped recommendations |
| `engineering-labs/ai-claim-evaluator/` | Synthetic claim-pack evaluation (Day 026) |
| `docs/` | Requirements, protocols, verification, risks, case studies |
| `integration-labs/flutter-sdk-host/` | Flutter MethodChannel training host (Android) |

Ciloria and Nadara are **out of scope**. Do not inspect or modify them.

## Build and test entry points

- Python venv: `.venv/Scripts/python.exe` (Windows) or `.venv/bin/python`
- Full automation: `python -m pytest` from `automation/`
- Local CI: `python ci/run_local_pipeline.py --execution-id <unique-id>`
- Database / media: `python -m unittest test_database.py` / `test_media_fixture.py` in `api-quality-lab/`
- Reporter: `python -m unittest test_reporter.py` in `engineering-labs/quality-evidence-reporter/`
- Claim evaluator: `python -m unittest test_evaluator.py` in `engineering-labs/ai-claim-evaluator/`
- JVM: `./gradlew test` / `:sdk:assembleDebug` (device Tier-3 remains local/deferred)

## Requirements and traceability

- Requirements: [`docs/requirements/`](docs/requirements/)
- Traceability: [`docs/quality/requirements-traceability-matrix.md`](docs/quality/requirements-traceability-matrix.md)
- Protocols: [`docs/protocols/`](docs/protocols/)
- Workflows: [`docs/ai-workflows/`](docs/ai-workflows/)

## Evidence rules

- Prefer fresh runs with unique execution ids under `reports/`
- Keep raw reports; derived unwrap/manifest/gate JSON are separate
- Reject missing, zero-execution, malformed, or stale evidence for mandatory gates
- Label dirty working trees; do not claim tamper-proof provenance from hashes alone
- See [`ci/README.md`](ci/README.md) and the reporter README

## Mutation-testing conventions

- Label controlled mutations explicitly
- Never classify a lab mutation as an original product defect
- Restore exact source bytes after the experiment
- Retain failed/aborted execution directories

## Independent acceptance

- Stage A acceptance of prior-day work before Stage B implementation (curriculum days)
- Commit only when the human task requests it
- Do not claim independent acceptance that did not occur

## Security and privacy

- No real customer data, credentials, or production API calls
- No secrets in reports or commits
- Loopback / synthetic tokens only

## Resource ownership

- Do not configure remotes, push, or change GitHub settings unless explicitly asked
- Do not install unauthorized packages or accept licenses without approval
- Preserve historical failed executions

## Git and publication

- No history rewriting, force-push, or public release without explicit human approval
- Android release and publication gates stay unapproved
- ADR-006 remains open unless resolved with explicit evidence

## Failure reporting

- Separate confirmed facts, hypotheses, assumptions, observations, and unverified claims
- Record commands, exit codes, suite counts, and evidence paths
- Escalate blockers: missing evidence, scope conflict, or safety constraints

## Requires explicit human approval

- Any GO for android_release or public_publishing
- Remote configuration, push, or publication
- Accepting open risks as residual-accepted
- Expanding scope into Ciloria/Nadara or new portfolio projects
- Paid external LLM APIs or credentialed services
