# Python Pytest automation framework

Training automation package for Day 022. It validates configuration, owns
temporary databases and loopback services, and collects JUnit evidence for the
existing Quality Evidence Reporter.

## Layout

| Path | Role |
| --- | --- |
| `quality_automation/` | Importable helpers (config, evidence adapter, paths) |
| `tests/` | New Pytest tests only |
| `requirements-test.txt` | Pinned Pytest |
| `pyproject.toml` | Package metadata and Pytest configuration |

Existing unittest suites under `api-quality-lab/` and
`engineering-labs/quality-evidence-reporter/` keep their original commands.
They are outside this discovery root.

## Setup (Windows PowerShell)

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r automation\requirements-test.txt
```

Do not install packages globally. Do not change the PowerShell execution policy.

## Commands

```powershell
# From the repository root:
Set-Location automation
..\.venv\Scripts\python.exe -m pytest
..\.venv\Scripts\python.exe -m pytest -m unit
..\.venv\Scripts\python.exe -m pytest -m integration
..\.venv\Scripts\python.exe -m pytest tests\test_config.py::test_valid_loopback_config -q
..\.venv\Scripts\python.exe -m pytest --collect-only -q
```

JUnit XML (owned path, unique execution id):

```powershell
# From the repository root:
$execId = "pytest-" + (Get-Date -Format "yyyyMMdd-HHmmss")
New-Item -ItemType Directory -Force -Path "reports\pytest\$execId" | Out-Null
Set-Location automation
..\.venv\Scripts\python.exe -m pytest --junitxml="..\reports\pytest\$execId\pytest-report.xml"
```

See `docs/verification/day-022-python-automation.md` for the exact commands used in verification.

## Day 024 browser automation

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = "$PWD\.playwright-browsers"
Set-Location automation
..\.venv\Scripts\python.exe -m pytest tests\e2e -q
```

Chromium only. Dashboard sources live under `api-quality-lab/web/catalog-admin/`.

## Day 023 API / SQL helpers

| Module | Role |
| --- | --- |
| `catalog_api.py` | Supported CatalogServer operations |
| `factories.py` | Valid and invalid story payloads |
| `sql_oracle.py` | Independent SQLite reads for persistence checks |

## Evidence contract

- Suite name: `python-pytest` (`junit_suite_name` in `pyproject.toml`)
- Collector: `quality_automation.evidence.collect_pytest_junit`
- Raw XML is preserved; unwrap may write a sibling derived file
- Currency is caller-asserted (execution id + exit code)
- Do not feed these XML files into the kotlin-junit aggregate helper
- Zero-execution, missing, malformed, and inconsistent reports must not support a GO claim
- Postman request/assertion totals are a separate suite — do not add them to Pytest counts
