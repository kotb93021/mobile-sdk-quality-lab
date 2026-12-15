# REQ-015 — Playwright and Story Catalog Administration dashboard

Date: 15 December 2026  
Status: Implemented (Day 024 Stage B, uncommitted)

## Intent

Provide a minimal same-origin training dashboard for the existing CatalogServer
and automate it with Playwright (Chromium) using the shared `automation/`
framework.

## Product scope

- Synthetic Story Catalog Administration UI served by the training CatalogServer
- Existing API contracts only (no new auth rules or endpoints beyond static UI files)
- Synthetic tokens only

## Automation scope

| ID | Scenario |
| --- | --- |
| WEB-001 | Load catalog exact order |
| WEB-002 | Empty catalog |
| WEB-003 | Create via UI + HTTP 201 + independent SQL |
| WEB-004 | Update + SQL |
| WEB-005 | Delete + SQL |
| WEB-006 | Invalid inputs |
| WEB-007 | Duplicate id conflict |
| WEB-008 | Reader write rejected; SQL unchanged |
| WEB-009 | Missing credentials → Error |
| WEB-010 | Controlled HTTP 500 (route injection) |
| WEB-011 | Controlled network abort (route injection) |
| WEB-012 | Recover to fresh content |
| WEB-013 | Persist across refresh |
| WEB-014 | Browser context isolation |
| WEB-015 | Loading then delayed success |

WEB-010/011/015 use Playwright route control and are labeled frontend
fault-injection, not full backend verification.

## Non-goals

- Firefox/WebKit claims without execution
- Personal website / production hosting
- GitHub Actions / publication
