# AI-native quality engineering architecture

Date: 15 December 2026  
Requirement: [REQ-017](../requirements/REQ-017-ai-native-quality-engineering.md)

## Principle

AI assistance drafts investigations, tests, and reviews. **Verified outcomes** require
independent expected results, executed commands, retained evidence, and human
accountability. Generated code is never equated with acceptance.

## Layers

```mermaid
flowchart LR
  req[Requirements REQ-*] --> proto[Protocols P01-P12]
  proto --> wf[Reusable workflows]
  wf --> exec[Commands and mutations]
  exec --> evidence[Raw reports + manifests]
  evidence --> reporter[Quality Evidence Reporter]
  evidence --> cigate[CI gate ci_verification]
  evidence --> claims[Claim packs]
  claims --> eval[AI claim evaluator]
  reporter --> human[Human decision]
  cigate --> human
  eval --> human
```

## Component roles

| Component | Role |
| --- | --- |
| Mobile SDK Quality Lab | Product under test + curriculum evidence |
| API and Database Quality Lab | Loopback HTTP + SQLite oracles |
| Test Automation Framework | Pytest / Playwright / factories |
| Quality Evidence Reporter | Parse evidence; scoped recommendations |
| AI-Native Quality Engineering Playbook | Instructions, protocols, workflows, claim evaluation |

## Evaluation boundary

`engineering-labs/ai-claim-evaluator/` scores **structured claim packs** against
synthetic fixtures using deterministic field checks plus explicit human-review
flags. It does not replace `ci/quality_gate.py` or the reporter, and it does not
claim LLM accuracy.

## Open gates

- Hosted GitHub Actions device/Flutter/claim-evaluator scopes (RISK-024 mitigated only for `quality.yml` JVM/Python/API/Chromium/gate)
- Android production release (unapproved)
- ADR-006
