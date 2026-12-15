# Hiring manager guide (~5 minutes)

Independent training portfolio — **Mobile SDK & AI-Native Quality Engineering Lab**.  
Not an employer endorsement. Not a production release.

## 1. One paragraph

This repository is a public training lab that builds a small Android Stories SDK
(with HTTP catalog loading and Media3 playback), a loopback API+SQLite backend,
Pytest/Playwright automation, a Quality Evidence Reporter, and an AI-native
playbook with deterministic claim evaluation — emphasizing evidence, controlled
mutations, and human accountability over green dashboards.

## 2. Architecture

See the Mermaid diagram in the [root README](../../README.md#2-architecture).

## 3. Five components

| # | Component | Start here |
| --- | --- | --- |
| 1 | Mobile SDK Quality Lab | `sdk/`, `sdk-media/`, `app/` |
| 2 | API and Database Quality Lab | `api-quality-lab/` |
| 3 | Test Automation Framework | `automation/`, `ci/` |
| 4 | Quality Evidence Reporter | `engineering-labs/quality-evidence-reporter/` |
| 5 | AI-Native Playbook | `AGENTS.md`, `docs/protocols/`, `engineering-labs/ai-claim-evaluator/` |

## 4. Strongest SDK integration evidence

Flutter MethodChannel calling real native `isExpired` (not a Dart reimplementation):  
[native-sdk-flutter-interoperability.md](../case-studies/native-sdk-flutter-interoperability.md) ·  
`integration-labs/flutter-sdk-host/integration_test/sdk_bridge_test.dart`

## 5. Strongest defect investigation

Request-body deadline / unread body investigations (DEF-002/DEF-003 lineage):  
`docs/investigations/` · verification Day 010–012 notes · CatalogServer body handling in `api-quality-lab/server.py`

## 6. Strongest test-effectiveness experiment

HTTP 201 without SQL persistence (**controlled mutation**):  
[http-success-without-persistence.md](../case-studies/http-success-without-persistence.md)

## 7. Strongest CI evidence

Local pipeline exit propagation + gate NO-GO under timeout mutation:  
[ci-failure-propagation.md](../case-studies/ci-failure-propagation.md) · `ci/run_local_pipeline.py` · `ci/quality_gate.py`

Hosted GitHub Actions `quality` workflow **verified success** on public tip  
`0f44f89…`: [run 49662620543](https://github.com/kotb93021/mobile-sdk-quality-lab/actions/runs/49662620543)  
(Python/reporter, API/DB, Chromium e2e 16/0, Kotlin JVM+assemble, aggregate gate).  
Earlier failed hosted runs are preserved. Hosted CI does **not** cover Android
device, Flutter device, or claim-evaluator suites.

## 8. Direct links

- Acceptance: [final-engineering-acceptance.md](../verification/final-engineering-acceptance.md)
- Case-study index: [case-studies/README.md](../case-studies/README.md)
- Traceability: [requirements-traceability-matrix.md](../quality/requirements-traceability-matrix.md)
- Risks: [risk-register.md](../quality/risk-register.md)

## 9. Reproducible commands

```text
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r automation/requirements-test.txt
.venv/Scripts/python.exe ci/run_local_pipeline.py --execution-id hm-demo-1
gradlew.bat --no-daemon test
```

## 10. Important limitations

One Android emulator ABI/API (local); no iOS; ADR-006 open; Android production
release unapproved; hosted `quality` verified for JVM/Python/API/Chromium scopes
only; synthetic loopback tokens only; Postman CLI absent from publication
candidate tooling path.

---

## Role-specific paths

### SDK Quality Engineer

1. `sdk/src/main` + REQ-001..005  
2. MockWebServer tests under `sdk/src/test`  
3. ADR-006 + RISK-005  
4. Flutter bridge case study  

### QA Automation / SDET

1. `automation/` + Playwright e2e  
2. SQL oracle CRUD case study  
3. `ci/` gate + failure-propagation case study  
4. Empty vs Error UI mutation  

### Developer Support Engineer

1. Host catalog Error/Empty/Loading states (`app/`)  
2. DEF / investigation notes for HTTP body deadline  
3. Media fixture privacy lines (no credentials on media)  
4. Limitations section of root README  

### AI-Native Quality Engineer

1. `AGENTS.md` + P01–P12 + WF-01–WF-07  
2. `engineering-labs/ai-claim-evaluator/`  
3. Templates under `docs/templates/`  
4. Final acceptance: what was and was not independently approved  
