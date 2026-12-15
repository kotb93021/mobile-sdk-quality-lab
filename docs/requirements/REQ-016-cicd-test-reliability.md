# REQ-016 — CI/CD and test reliability

Date: 15 December 2026  
Status: Implemented and Stage A committed (`c3420c5df31b6a593a37e0bf6139f5c2cc68b0f8`)

## Intent

Provide reproducible local and GitHub Actions–ready verification with unique
execution identity, evidence collection, and a deterministic CI quality gate
that cannot confuse missing/zero/malformed results with PASS.

## Requirements

| ID | Requirement |
| --- | --- |
| REQ-016.1 | Documented entry points for Pytest, unittest suites, Chromium e2e, JVM tests, and local aggregate pipeline |
| REQ-016.2 | Nonzero child exits propagate; mandatory zero-execution is not PASS |
| REQ-016.3 | Unique execution id and owned output directory per run |
| REQ-016.4 | Raw reports retained separately from gate JSON / manifest |
| REQ-016.5 | Manifest records commit SHA, dirty-tree flag, suite exits, counts, report hashes |
| REQ-016.6 | CI gate rejects missing suites, zero exec, nonzero exits, commit mismatch |
| REQ-016.7 | Workflows use least-privilege `contents: read`, no `pull_request_target`, no `continue-on-error` on mandatory steps |
| REQ-016.8 | Third-party Actions pinned to full commit SHAs with release comments |
| REQ-016.9 | Android device / publication scopes remain separate and unapproved by CI GO |
| REQ-016.10 | Hosted GitHub runs are not claimed without actual cloud execution |

## Non-goals

- Enabling remotes, branch protection, or pushes
- Equating CI GO with Android release readiness
- Fabricating Action SHAs
