# CI/CD quality pipeline architecture

Date: 16 December 2026 (hosted scopes verified on public tip `0f44f89…`)

## Layers

```mermaid
flowchart TB
  local[ci/run_local_pipeline.py] --> suites[Pytest / unittest suites]
  suites --> evidence[reports/ci/EXEC_ID]
  evidence --> manifest[execution-manifest.json]
  manifest --> gate[ci/quality_gate.py]
  gha[.github/workflows/quality.yml] -->|hosted JVM Python API Chromium| suites
```

Hosted success evidence:
[run 49662620543](https://github.com/kotb93021/mobile-sdk-quality-lab/actions/runs/49662620543).
Device / Flutter / claim-evaluator remain outside that workflow.

## Workflows

| File | Role |
| --- | --- |
| `.github/workflows/quality.yml` | Fast Tier-1/2: Python, API/DB, Chromium, Kotlin JVM, aggregate gate |
| `.github/workflows/extended-regression.yml` | Documents deferred Tier-3 device matrix |

## Action pins (verified via `git ls-remote`)

| Action | Tag | SHA |
| --- | --- | --- |
| actions/checkout | v4.4.0 | `11d5960a326750d5838078e36cf38b85af677262` |
| actions/setup-python | v5.6.0 | `a26af69be951a213d495a4c3e4e4022e16d87065` |
| actions/upload-artifact | v4.6.2 | `ea165f8d65b6e75b540449e92b4886f43607fa02` |
| actions/setup-java | v4.7.1 | `c5195efecf7bdfc987ee8bae7a71cb8b11521c00` |

## Security

- `permissions: contents: read`
- No repository write tokens
- No `pull_request_target`
- Aggregate job fails if any mandatory predecessor ≠ `success`

## Scopes

| Scope | CI GO effect |
| --- | --- |
| ci_verification | Evaluated by local/hosted gate (hosted `quality` verified for listed jobs) |
| android_release | Always NOT_VERIFIED here |
| public_publishing | Portfolio public tree published; production release decision still NOT_VERIFIED / unapproved |

## Evidence integrity

- Unique `--execution-id` directories under `reports/ci/`; non-empty reuse refused (exit 3)
- Pytest counts via Quality Evidence Reporter adapter (`collect_pytest_junit`); raw vs unwrapped paths recorded
- Manifest stores report SHA-256 for integrity checks within an execution; not tamper-proof provenance
- Dirty working trees labeled; optional `require_clean_tree` on the gate
- CI gate does not duplicate reporter release-readiness scopes
