# REQ-013 — Python and Pytest automation architecture

Date: 15 December 2026  
Status: Implemented (Day 022 Stage B, uncommitted)

## Intent

Provide a small, maintainable Pytest automation framework for the training lab
that discovers tests predictably, owns temporary resources, validates local
configuration, and produces structured execution evidence without inventing
new product behavior.

## Functional requirements

| ID | Requirement |
| --- | --- |
| REQ-013.1 | Test discovery is limited to `automation/tests` and fails closed when zero mandatory tests execute |
| REQ-013.2 | Explicit selection by path, node id, and registered markers is supported |
| REQ-013.3 | Expected values live in tests, not inside page-like helpers that hide assertions |
| REQ-013.4 | Shared fixtures provide temporary databases, report directories, synthetic data, owned local services, and validated configuration |
| REQ-013.5 | Fixture teardown uses yield-based cleanup; partial setup after resource ownership must not leak servers or files owned by the harness |
| REQ-013.6 | Temporary database and artifact paths are isolated from the learner manual catalog database |
| REQ-013.7 | Configuration validates loopback URLs, timeouts, required settings, and rejects production destinations |
| REQ-013.8 | Synthetic auth tokens are accepted for training only and are never logged by the framework |
| REQ-013.9 | Deterministic seed and synthetic story data produce independent expected results per test |
| REQ-013.10 | Structured JUnit XML evidence is produced with a unique owned output path and execution id |
| REQ-013.11 | Failure and exit semantics remain those of Pytest; zero-execution and malformed reports cannot support a GO claim |
| REQ-013.12 | Local execution is reproducible from documented PowerShell commands using the project `.venv` |

## Non-goals

- Browser or Playwright testing
- Rewriting existing unittest suites
- Duplicating the REST API, SQLite repository, or Quality Evidence Reporter
- Authorizing Android release or public publication
- Global package installation

## Markers

Registered markers: `unit`, `integration`, `e2e`, `smoke`. Tests are marked only by actual scope.
