# Mobile SDK & AI-Native Quality Engineering Lab

Independent, AI-assisted **software quality engineering training project**. It is
not an employer product, not a Storyteller affiliation, and not a production
deployment.

The lab practices the full loop: requirements → implementation → meaningful
tests → controlled mutations → evidence-backed gates → human accountability.

## 1. Project overview

Integrators often discover SDK defects only after host apps wire networking,
lifecycle, and playback. This repository builds a small public training stack
and the quality system around it so those failures can be found, explained, and
prevented from regressing.

### Five integrated components

1. **Mobile SDK Quality Lab** — Kotlin Android SDK, Media3 playback module, host app, Flutter bridge.
2. **API and Database Quality Lab** — loopback CatalogServer, SQLite, Postman, training media fixtures.
3. **Test Automation Framework** — Pytest, Playwright Chromium, factories, SQL oracle, CI entry points.
4. **Quality Evidence Reporter** — parses runner output into scoped GO/NO-GO recommendations (not approvals).
5. **AI-Native Quality Engineering Playbook** — `AGENTS.md`, protocols P01–P12, workflows WF-01–WF-07, claim evaluator.

Private products (for example Ciloria and Nadara) are **out of scope** and are not present here.

## 2. Architecture

```mermaid
flowchart TB
  subgraph hosts [Host applications]
    app[Android host app]
    flutter[Flutter host<br/>isExpired MethodChannel only]
  end
  subgraph sdkLayer [Native libraries]
    sdk[Stories SDK]
    media[Media SDK Media3]
  end
  subgraph backend [Training backend]
    api[CatalogServer loopback]
    db[(SQLite)]
    web[Catalog admin dashboard]
  end
  subgraph quality [Quality system]
    auto[Pytest / Playwright automation]
    ci[Local CI pipeline + Actions YAML]
    reporter[Quality Evidence Reporter]
    playbook[AI-Native playbook + claim evaluator]
  end
  app --> sdk
  app --> media
  flutter --> sdk
  sdk --> api
  api --> db
  web --> api
  auto --> api
  auto --> db
  auto --> web
  ci --> auto
  ci --> reporter
  playbook --> auto
  playbook --> reporter
```

The Flutter host verifies **native `isExpired` via MethodChannel**. It does **not**
verify the full HTTP catalog, SQLite persistence, or Media3 playback stack.

## 3. Engineering components

| Component | Docs | Sources |
| --- | --- | --- |
| Mobile SDK Quality Lab | [requirements](docs/requirements/), [architecture](docs/architecture/) | `sdk/`, `sdk-media/`, `app/`, `integration-labs/flutter-sdk-host/` |
| API and Database Quality Lab | [api-quality-lab/README](api-quality-lab/README.md) | `api-quality-lab/` |
| Test Automation Framework | [automation/README](automation/README.md), [ci/README](ci/README.md) | `automation/`, `ci/` |
| Quality Evidence Reporter | [reporter README](engineering-labs/quality-evidence-reporter/README.md) | `engineering-labs/quality-evidence-reporter/` |
| AI-Native Playbook | [AGENTS.md](AGENTS.md), [protocols](docs/protocols/), [workflows](docs/ai-workflows/) | `engineering-labs/ai-claim-evaluator/` |

Portfolio map: [docs/portfolio/five-component-map.md](docs/portfolio/five-component-map.md)  
Inventory: [docs/portfolio/final-engineering-inventory.md](docs/portfolio/final-engineering-inventory.md)

### Component notes (summary)

- **SDK / media / host:** expiry, filtering, HTTP catalog source, error classification, lifecycle/stale-generation protection, Media3 session ownership, analytics/privacy, instrumentation + UI Automator. **Limitation:** one API 37 x86_64 emulator; no iOS; ADR-006 open on physical HTTP cardinality.
- **API/DB:** REST contract, synthetic bearer fixtures, body deadline, SQLite CRUD with independent SQL checks. **Limitation:** loopback training only.
- **Automation:** loopback-only HTTP, redirect/proxy refusal, owned fixtures, Playwright page objects, CI pipeline. **Limitation:** Chromium-only browser matrix.
- **Reporter:** rejects missing/zero/malformed/stale evidence; scoped decisions. **Limitation:** recommends only; not release authorization.
- **AI playbook:** structured claim packs + deterministic checks. **Limitation:** not a general hallucination detector; no paid LLM evaluation.

## 4. Test architecture and verification

| Layer | What it proves |
| --- | --- |
| JVM unit/component | SDK, media, host mapping/coordinator contracts |
| Android instrumented | Host catalog/playback on emulator |
| UI Automator journeys | Cross-activity mobile flows (MOB-*) |
| Flutter mocked tests | Channel contract without device SDK |
| Flutter device integration | Real native `isExpired` on emulator |
| API contract + SQL oracle | HTTP status alone is insufficient |
| Chromium E2E | Same-origin dashboard journeys |
| Intercepted network | Labeled frontend fault-injection (not real backend outage proof) |
| Controlled mutations | Tests can fail when behavior is wrong |
| CI quality gate | `ci_verification` only — not Android release / publication |
| Claim evaluator | Structured overclaim checks on **synthetic** fixtures |

## 5. Verified results

From [final engineering acceptance](docs/verification/final-engineering-acceptance.md)
(local Windows + one emulator). **Do not sum overlapping suites.**

| Evidence | Count | Notes |
| --- | --- | --- |
| JVM tests (`gradlew test --rerun-tasks`) | 134 | sdk + sdk-media + app unit |
| Pytest framework | 116 | Includes e2e + CI gate unit tests in discovery |
| Database unittest | 13 | Separate from Pytest |
| Media fixture unittest | 9 | Separate |
| Reporter unittest | 27 | Separate |
| Claim evaluator | 11 | Also a mandatory local CI suite |
| Android instrumented (after harness fixes) | 22 | **Includes** the 6 mobile journey tests when full connected suite runs |
| Mobile journeys alone | 6 | Via `app/run_mobile.py` filter |
| Flutter unit/mock | 4 | |
| Flutter device integration | 7 | FLT-001..006 + large Long |
| Postman | 27 **requests**, 105 **assertions** | Separate metrics |

First instrumented attempt in that acceptance pass failed (HOME harness / pause timing); failures were retained, then corrected and re-verified.

Hosted GitHub Actions: **not verified**.

## 6. Engineering case studies

Index: [docs/case-studies/README.md](docs/case-studies/README.md)

Prioritized:

- [Flutter native SDK interoperability](docs/case-studies/native-sdk-flutter-interoperability.md)
- Android lifecycle / stale-response (verification Day 017 + instrumentation)
- [Playback quality engineering](docs/case-studies/playback-quality-engineering.md)
- MOB-005 double-Back (Day 021; harness defect)
- [HTTP success without persistence](docs/case-studies/http-success-without-persistence.md) — **controlled mutation**
- DEF-004 stale Postman evidence (reporter)
- [Empty vs Error UI](docs/case-studies/empty-instead-of-error-ui.md) — **controlled mutation**
- Unsafe story id rendering → `textContent` (Day 024)
- [CI failure propagation](docs/case-studies/ci-failure-propagation.md) — **controlled mutation**

## 7. Quick start

### Toolchains (verified locally)

- JDK 21, Android SDK, Gradle Wrapper 9.6.1
- Python 3.12 + project `.venv`
- Flutter (stable) for the integration host
- Optional: emulator API 37 x86_64 for device suites

### Setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r automation\requirements-test.txt
$env:PLAYWRIGHT_BROWSERS_PATH = "$PWD\.playwright-browsers"
.\.venv\Scripts\python.exe -m playwright install chromium
```

### Common commands

```powershell
# From repository root
.\.venv\Scripts\python.exe -m pytest -q -c automation\pyproject.toml
# or:
Set-Location automation; ..\.venv\Scripts\python.exe -m pytest -q; Set-Location ..

.\.venv\Scripts\python.exe ci\run_local_pipeline.py --execution-id demo-local-1
.\gradlew.bat --no-daemon test

Set-Location engineering-labs\quality-evidence-reporter
..\..\.venv\Scripts\python.exe -m unittest test_reporter.py -q
Set-Location ..\ai-claim-evaluator
..\..\.venv\Scripts\python.exe -m unittest test_evaluator.py -q
Set-Location ..\..
```

Device/Flutter prerequisites and scripts: `app/run_instrumented.py`, `app/run_mobile.py`,
`integration-labs/flutter-sdk-host/README.md`. See [AGENTS.md](AGENTS.md).

## 8. AI-native methodology

- Explicit requirements and independent expected results before trusting agent output
- Controlled permissions via [AGENTS.md](AGENTS.md)
- Protocols [P01–P12](docs/protocols/README.md) and workflows [WF-01–WF-07](docs/ai-workflows/README.md)
- Controlled mutations prove tests can fail; mutations are not product incidents
- Evidence validation via reporter + CI gate + synthetic claim evaluator
- Humans approve release/publication scopes — tools only recommend

AI assistance was used in curriculum construction. Treat generated text and code as
**drafts until commands and evidence exist**. This README does not claim
independently handwritten implementation or independent human review beyond what
the verification records document.

## 9. Limitations and readiness

- Android device evidence: one emulator (API 37, x86_64). Matrix incomplete (RISK-007).
- No iOS verification.
- ADR-006 open: one logical `Call.execute` is not always one physical HTTP request (OkHttp 503 + `Retry-After: 0` characterization).
- Hosted GitHub Actions status is recorded only from actual workflow runs after publication (do not infer from a push alone).
- Android production release remains **unapproved**.
- Claim evaluator is not a general NL hallucination detector.

### REQ-006.1 and REQ-006.2

[REQ-006](docs/requirements/REQ-006-android-host-bootstrap.md) defines debug APK
**build** (.1) and launcher **launch** (.2). Final acceptance classified them
**NOT_VERIFIED** in the RTM sense: no dedicated traced verification rows equal to
.3/.4 smoke evidence, even though debug assemble and device work exercised the
host. They do **not** block publishing a **training portfolio** once security and
license decisions are approved; they **do** block any claim that those sub-requirements
were formally verified to the same standard as AND-001..003.

## 10. Attribution and licensing

Copyright (c) 2026 Omar Kotb. Original project material is licensed under the
[MIT License](LICENSE). That license does **not** replace upstream licenses of
third-party dependencies (OkHttp, JUnit, AndroidX/Media3, Pytest, Playwright,
Flutter/Dart components, GitHub Actions, and others). See also
[docs/quality/license-attribution-recommendation.md](docs/quality/license-attribution-recommendation.md).

Prefer rebuilding from source over redistributing generated APKs, AARs, or
browser binary caches.

Hiring-manager path: [docs/portfolio/hiring-manager-guide.md](docs/portfolio/hiring-manager-guide.md)
