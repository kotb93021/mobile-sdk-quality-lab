# Python automation framework architecture

Date: 15 December 2026

## Decision

Add an `automation/` package beside the existing Python labs instead of embedding
Pytest inside `api-quality-lab/` or the reporter. Product code stays where it is.
Test infrastructure stays separate.

## Layout

```
automation/
  pyproject.toml          # package + Pytest config
  requirements-test.txt   # pinned Pytest and transitive pins
  quality_automation/     # importable helpers only
    config.py             # validated AutomationConfig
    evidence.py           # reporter JUnit adapter + unwrap
    http_client.py        # stdlib JSON helper
    paths.py              # sys.path bridges to sibling labs
  tests/
    conftest.py           # shared fixtures
    test_*.py             # new tests only
```

## Reuse

| Existing component | How it is used |
| --- | --- |
| `api-quality-lab.repository.StoryRepository` | Temporary DB fixture |
| `api-quality-lab.server.CatalogServer` | Owned loopback service fixture |
| `engineering-labs/.../reporter.parse_junit_report` | Evidence collection after unwrap |
| `CatalogApi` / `factories` / `sql_oracle` (Day 023) | Supported routes only; independent SQL reads |

No copy of expiry logic, repository schema, or reporter parsing was created.

Day 023 keeps assertions in tests. The HTTP client refuses redirects and proxies.
Persistence checks open a separate SQLite connection from the server’s repository.

## Configuration contract

`load_config` accepts an explicit mapping only. It does not read environment
variables by itself. Allowed hosts: `127.0.0.1`, `localhost`, `::1`. Tokens are
stored for synthetic Authorization headers and omitted from `redacted()`.

## Evidence

Pytest 9 emits a `testsuites` root. The Quality Evidence Reporter requires a
`testsuite` root. `unwrap_pytest_junit` writes a sibling `*-unwrapped.xml` for
the single `python-pytest` suite, then calls `parse_junit_report` with caller
supplied `execution_id`, `exit_code`, and `current`.

Python Pytest results must not be passed into `aggregate_current_junit` for the
kotlin JVM aggregate.

## Alternatives rejected

- Rewriting all unittest modules into Pytest: unnecessary churn
- Deep page-object layers for HTTP: speculative for this day
- Global Pytest install: forbidden by the curriculum constraints
