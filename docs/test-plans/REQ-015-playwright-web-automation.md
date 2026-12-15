# Test plan — REQ-015 Playwright web automation

Date: 15 December 2026

## Suites

| Suite | Path | Notes |
| --- | --- | --- |
| Browser e2e | `automation/tests/e2e/test_catalog_dashboard.py` | Chromium only |
| Full Pytest | `automation/tests` | Includes API/SQL + browser |
| Unittest / Postman | existing commands | Separate counts |

## Pass rules

- Semantic locators + web-first assertions
- Real HTTP+SQL for WEB-003..005, 007, 008, 013
- WEB-010/011/015 clearly fault-injection
- Owned browser contexts and CatalogServer cleaned up
