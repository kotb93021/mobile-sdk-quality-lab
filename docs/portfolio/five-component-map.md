# Five-component portfolio map

Date: 15 December 2026  
Publication review: **not claimed**

## How the components work together

1. **Mobile SDK Quality Lab** — Kotlin/Android SDK, media module, host app, Flutter bridge, device journeys. Primary product under test.
2. **API and Database Quality Lab** — Loopback CatalogServer, SQLite repository, Postman/media fixtures. Provides HTTP+SQL oracles for automation.
3. **Test Automation Framework** — `automation/` Pytest, Playwright, factories, SQL oracle, evidence adapters.
4. **Quality Evidence Reporter** — Parses JUnit/Postman/DB evidence; scoped GO/NO-GO recommendations without approving releases.
5. **AI-Native Quality Engineering Playbook** — `AGENTS.md`, protocols P01–P12, workflows WF-01..07, templates, claim evaluator.

```mermaid
flowchart TB
  sdk[1 Mobile SDK Quality Lab] --> api[2 API and Database Quality Lab]
  api --> auto[3 Test Automation Framework]
  auto --> reporter[4 Quality Evidence Reporter]
  auto --> ci[CI local pipeline]
  ci --> reporter
  playbook[5 AI-Native Playbook] --> auto
  playbook --> reporter
  playbook --> claims[Claim evaluator synthetic]
  reporter --> human[Human accountability]
  ci --> human
  claims --> human
```

## Ownership boundaries

- Ciloria / Nadara: out of scope
- Hosted GitHub Actions: prepared, not verified on this clone
- Android release / publication: unapproved
