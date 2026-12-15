# Portfolio content draft — Day 024 web automation

Date: 15 December 2026  
Status: Local evidence only — **not published**

## 1. Suggested title

When HTTP 500 Looks Like an Empty Catalog: Playwright Assertions That Catch UI State Lies

## 2. Engineering problem

Training dashboards can hide transport and authorization failures behind the same
visual pattern used for a legitimately empty list.

## 3. Architecture and data flow

```mermaid
sequenceDiagram
  participant T as Playwright test
  participant U as Dashboard
  participant S as CatalogServer
  participant D as SQLite
  T->>U: open / interact
  U->>S: fetch /v1/stories
  S->>D: repository read/write
  T->>D: independent SELECT
```

## 4. Baseline results

- Browser suite: 15/15 on two independent Chromium runs
- Full Pytest framework: 105 passed (`day024-20261215-093308`)

## 5. Mutation and detection

Controlled `mapFailureToState` mapped failures to Empty. Failure-state tests
asserted Error and failed with Playwright text assertion mismatches.

## 6. Restoration

Exact `app.js` bytes restored; the same tests passed.

## 7. Paths

- UI: `api-quality-lab/web/catalog-admin/`
- Page object: `automation/quality_automation/pages/catalog_page.py`
- Tests: `automation/tests/e2e/test_catalog_dashboard.py`

## 8. Commands

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = "$PWD\.playwright-browsers"
Set-Location automation
..\.venv\Scripts\python.exe -m pytest tests\e2e -q
```

## 9. Sanitized artifacts

- Screenshot: `reports/playwright/screenshots/day-024-catalog-dashboard.png`
- Traces/screenshots on failure under `reports/playwright/artifacts/` (gitignored)

## 10. Limitations

Chromium only; training tokens; no production traffic. Historical Day 024 note:
publication was then unpassed. Post-publication (16 December 2026): public
`quality` Chromium job verified on tip `0f44f89…` (run 49662620543); WEB-009
race and WEB-016 stale-load guard documented separately. Android release remains
unapproved; ADR-006 open.

## 11. AI-assisted disclosure

Implementation and documentation for this training lab day were produced with
AI-assisted editing inside Cursor, then verified by local Playwright and Pytest
execution on this machine. Counts above are from those runs, not invented.
