# WF-07 — Quality evidence review and release-readiness

## Input contract

- Scope: `ci_verification` | `local_implementation` | `integration_baseline` | `android_release` | `public_publishing`
- Execution ids and report paths
- Open risks list

## Scope and permissions

Recommend only. Tools do not approve releases.

## Investigation procedure

[P12](../protocols/P12-release-readiness.md) with evidence from reporter and optional CI gate. Do not invent hosted CI success.

## Required evidence

- Manifest / quality-report paths
- Criterion states (PASS/FAIL/NOT_VERIFIED)
- Human approval status (present or absent)

## Output structure

[Engineering acceptance decision template](../templates/engineering-acceptance-decision.md).

## Acceptance rules

NO-GO unless mandatory criteria PASS, risks explicitly accepted, and human approval recorded for release scopes.

## Human approval

Always required for android_release and public_publishing.
