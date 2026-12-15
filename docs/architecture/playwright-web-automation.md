# Playwright web automation architecture

Date: 15 December 2026

## Same-origin training UI

```mermaid
flowchart LR
  PW[Playwright Chromium] --> UI[Dashboard HTML/CSS/JS]
  UI --> API[CatalogServer /v1]
  API --> DB[(Temp SQLite)]
  PW --> SQL[sql_oracle independent SELECT]
  SQL --> DB
```

CatalogServer serves allow-listed static files from
`api-quality-lab/web/catalog-admin/` at `/`, `/app.js`, `/app.css` beside the
existing JSON API. No external CDN, fonts, or analytics.

## Page objects

`quality_automation/pages/catalog_page.py` owns locators and interactions.
Tests own expected values and SQL assertions.

## Isolation

- Function-scoped owned CatalogServer + temp DB
- Playwright isolated browser contexts
- `PLAYWRIGHT_BROWSERS_PATH=.playwright-browsers` (gitignored)
- Route interception only in labeled fault-injection tests
