# Local CI entry points

## Aggregate local pipeline

```powershell
# From the repository root (any machine):
$env:PLAYWRIGHT_BROWSERS_PATH = "$PWD\.playwright-browsers"
.\.venv\Scripts\python.exe ci\run_local_pipeline.py --execution-id <unique-id>
```

Optional: `--skip-browser` for faster infrastructure loops.

Outputs under `reports/ci/<execution-id>/`:

- `pytest-report.xml`
- `*-unittest.json` summaries
- `execution-manifest.json`
- `ci-gate.json`

## Individual commands

```powershell
Set-Location automation; ..\.venv\Scripts\python.exe -m pytest -q
Set-Location ..\api-quality-lab; ..\.venv\Scripts\python.exe -m unittest test_database.py -q
..\.venv\Scripts\python.exe -m unittest test_media_fixture.py -q
Set-Location ..\engineering-labs\quality-evidence-reporter
..\..\.venv\Scripts\python.exe -m unittest test_reporter.py -q
Set-Location ..\ai-claim-evaluator
..\..\.venv\Scripts\python.exe -m unittest test_evaluator.py -q
Set-Location ..\..
.\gradlew.bat --no-daemon test
```

Mandatory local CI suites include `claim-evaluator-unittest` (REQ-017). Synthetic
fixtures under `engineering-labs/ai-claim-evaluator/fixtures/` are not product
execution evidence.

## Branch protection recommendations (manual, not applied)

When remotes exist, require:

- `quality` workflow success on `main` PRs
- No bypass for administrators without review
- Disallow force pushes to `main`

Do not enable settings from this automation day.
