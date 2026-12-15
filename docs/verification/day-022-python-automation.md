# Day 022 verification — Python Pytest automation

Date: 15 December 2026  
Baseline HEAD (Stage A committed): `0c24ec35dc24608face8aa3ee0d89dc80b1f9156`  
Working tree: Stage B files uncommitted

## Environment

| Item | Observed |
| --- | --- |
| Python | 3.12.10 |
| Virtualenv | `.venv` (project-local) |
| Pytest | 9.2.0 (pinned; docs https://docs.pytest.org/en/stable/) |
| Transitive pins | pluggy 1.7.0, iniconfig 2.3.1, packaging 26.4, Pygments 2.21.0, colorama 0.4.6 |

No global installs. No PowerShell execution-policy change.

## Fresh Pytest results

Command (from `automation/`):

```powershell
..\.venv\Scripts\python.exe -m pytest --junitxml="..\reports\pytest\day022-20261215-085126\pytest-report.xml" -q
```

| Metric | Value |
| --- | --- |
| Exit code | 0 |
| Collected / executed | 43 (Day 022 authoring); **51** on Day 023 Stage A acceptance after evidence/HTTP safety regressions |
| Passed | 51 (acceptance) |
| Failed | 0 |
| Errored | 0 |
| Skipped | 0 |
| Report | `reports/pytest/day022-20261215-085126/pytest-report.xml` (historical authoring) |
| Suite id | `python-pytest` |
| Reporter validity | `valid` when unwrapped; currency is **caller-asserted** |

Day 023 Stage A fresh Pytest run: **51 passed**, exit 0. Existing suites: database 13 OK, media 9 OK, reporter 27 OK.

## Mutation

Defect: `_as_timeout` accepted any float-convertible value (validation removed).

| Phase | Result |
| --- | --- |
| Baseline full suite | 43 passed, exit 0 |
| Predicted failures | timeout-zero, timeout-negative, timeout-too-large, timeout-string, timeout-bool |
| Mutated `tests/test_config.py` | 5 failed, 17 passed, exit 1 |
| Observed failures | four `DID NOT RAISE ConfigError`; timeout-string raised `ValueError` instead of `ConfigError` |
| Restore | exact prior bytes written back |
| Post-restore `test_config` | 22 passed, exit 0 |
| Source check | `greater than zero` present in `config.py` |

Import failures were not counted as mutation detection.

## Existing Python suites (fresh, separate)

| Suite | Command | Result |
| --- | --- | --- |
| Database unittest | `python -m unittest test_database.py` in `api-quality-lab` | 13 tests OK, exit 0 |
| Media fixture unittest | `python -m unittest test_media_fixture.py` in `api-quality-lab` | 9 tests OK, exit 0 |
| Reporter unittest | `python -m unittest test_reporter.py` in reporter lab | 27 tests OK, exit 0 |

These are not double-counted as Pytest executions.

## Stage A focus (already committed)

Day 021 acceptance remains on commit `0c24ec35…`. No full device matrix was re-run for Stage B. Android release readiness remains unapproved. ADR-006 remains open. RISK-020 remains open. Publication remains unapproved.

## Reproducible PowerShell commands

```powershell
Set-Location <repo-root>
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r automation\requirements-test.txt

Set-Location automation
..\.venv\Scripts\python.exe -m pytest
..\.venv\Scripts\python.exe -m pytest -m unit
..\.venv\Scripts\python.exe -m pytest -m integration
..\.venv\Scripts\python.exe -m pytest tests\test_config.py::test_valid_loopback_config -q
..\.venv\Scripts\python.exe -m pytest --collect-only -q

Set-Location <repo-root>
$execId = "day022-" + (Get-Date -Format "yyyyMMdd-HHmmss")
New-Item -ItemType Directory -Force -Path "reports\pytest\$execId" | Out-Null
Set-Location automation
..\.venv\Scripts\python.exe -m pytest --junitxml="..\reports\pytest\$execId\pytest-report.xml"
```

## Independent acceptance corrections (Day 023 Stage A)

Before Day 022 commit acceptance:

- HTTP client now refuses redirects and disables system proxies for training calls.
- Evidence adapter keeps raw JUnit XML untouched; unwrap writes a sibling derived file only for a single suite.
- Multiple suites / malformed / inconsistent counts classify through the reporter instead of crashing the adapter.
- Focused regression tests cover redirect refusal, proxy isolation, failed/errored/skipped counts, inconsistent attributes, and multi-suite malformed classification.
- Execution currency remains caller-asserted (execution id + exit code + current flag), never invented from XML.

## Limitations

- No browser automation
- Pytest discovery does not replace historical unittest commands
- JUnit provenance still depends on caller-supplied execution id and exit code
- Android device flake history and Day 020 hierarchy gaps remain unresolved product/automation observations outside this Python day
