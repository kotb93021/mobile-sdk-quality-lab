# Test plan — REQ-013 Python automation framework

Date: 15 December 2026

## Suites

| Suite | Location | Scope |
| --- | --- | --- |
| New Pytest framework | `automation/tests` | REQ-013 |
| Existing database unittest | `api-quality-lab/test_database.py` | Historical REST/SQLite evidence (not rewritten) |
| Existing media fixture unittest | `api-quality-lab/test_media_fixture.py` | Historical media evidence |
| Existing reporter unittest | `engineering-labs/quality-evidence-reporter/test_reporter.py` | Historical reporter contract |

Do not double-count the same logical check when both Pytest and unittest touch related components. Pytest covers framework behavior and owned reuse of existing components. Unittest suites remain separate executions.

## New Pytest cases (summary)

| Area | Coverage |
| --- | --- |
| Configuration | Valid loopback; invalid hosts, schemes, credentials, paths, queries; timeout bounds and types; missing required fields; monkeypatched env isolation |
| Repository isolation | Seed rows; independent inserts; separate temp databases; duplicate id error; manual data path untouched |
| Owned catalog service | Seed list; create persistence; reader/editor auth; missing auth; create-read-delete journey |
| Evidence contract | Valid JUnit collect; zero-execution rejection; missing report; nonzero exit; testsuites unwrap |
| Fixture cleanup | Isolated subprocess proves server port closes after a failing test body |

## Markers

- `unit`: config, repository, evidence, cleanup meta-check
- `integration`: owned CatalogServer HTTP checks
- `e2e`: multi-step create/read/delete journey
- `smoke`: one config, one repository, one service check

## Exit rules

- Mandatory framework verification requires executed > 0 and Pytest exit 0
- Collect-only is not acceptance
- Existing unittest commands remain valid standalone evidence
