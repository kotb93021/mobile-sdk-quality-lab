# Day 024 verification — Playwright web automation

Date: 15 December 2026  
Stage A commit (Day 023): `11830a61f607f6f325d1a43684d7b2e7f8eb3469`  
Stage B: uncommitted

## Environment

| Item | Value |
| --- | --- |
| Python | 3.12.10 |
| Pytest | 9.2.0 |
| playwright | 1.66.0 |
| pytest-playwright | 0.10.0 |
| Browser | Chromium only (Playwright build chromium-1259) |
| Browser path | `.playwright-browsers/` (ignored) |

Install (project-local):

```powershell
Set-Location <repo-root>
.\.venv\Scripts\python.exe -m pip install -r automation\requirements-test.txt
$env:PLAYWRIGHT_BROWSERS_PATH = (Join-Path (Get-Location) ".playwright-browsers")
.\.venv\Scripts\python.exe -m playwright install chromium
```

## Browser suite (independent runs)

| Run | Result |
| --- | --- |
| A | 15 passed, exit 0 |
| B | 15 passed, exit 0 |

## Full Pytest framework

| Metric | Value |
| --- | --- |
| Exit | 0 |
| Executed / passed | 105 / 105 |
| Execution id | `day024-20261215-093308` |
| Raw JUnit | `reports/pytest/day024-20261215-093308/pytest-report.xml` |
| Reporter | valid, caller-asserted current |

## Frontend mutation

Error→Empty mapping: affected failure-state tests failed with assertion errors;
source restored; tests passed.

## Other regressions (fresh)

| Suite | Result |
| --- | --- |
| Database unittest | 13 OK |
| Media unittest | 9 OK |
| Reporter unittest | 27 OK |

JVM/Android not re-run.

## Screenshot

`reports/playwright/screenshots/day-024-catalog-dashboard.png` (synthetic data, not published)

## Day 025 Stage A independent acceptance

- Defect corrected: story rows used `innerHTML` for ids; switched to `textContent` nodes. Added `test_story_id_is_rendered_as_text_not_html`.
- Fresh Pytest: **106 passed**, exit 0 (includes 16 Chromium e2e nodes; do not add e2e again on top of 106).
- Standalone e2e: **16 passed**, exit 0.
- Database 13 OK; media 9 OK; reporter 27 OK.
- Error→Empty mutation: baseline 3 passed; mutated 3 failed (WEB-009/010/011); restored bytes; 3 passed.
- Earlier aborted mutation attempt remains historical only and is not counted as detection.

## Limitations

- Chromium only
- No Firefox/WebKit/Safari/mobile claims
- ADR-006 open; Android release + publication unapproved; RISK-020 open
