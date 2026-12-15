# Day 026 practical engineering experiment

Workflow: [WF-06](../ai-workflows/WF-06-controlled-mutation.md)  
Requirements: REQ-016, REQ-017  
Classification: **controlled mutation**, not a product defect

## 1. Scope and requirements

Demonstrate local CI failure propagation and evidence discipline for timeout
configuration validation.

## 2. Implementation inspected

- `automation/quality_automation/config.py` (`_as_timeout`)
- `ci/run_local_pipeline.py`, `ci/quality_gate.py`

## 3. Risks and hypotheses

Hypothesis: removing timeout bounds fails dedicated config tests and yields
pipeline NO-GO. Risk theme: RISK-024 local mitigation.

## 4. Independent expected behavior

Timeout config unit cases must fail under mutation; gate must not PASS.

## 5. Passing baseline

`day026-a-baseline` — GATE GO, exit 0 (pytest 115, db 13, media 9, reporter 27).

## 6. Controlled mutation

Removed validation body of `_as_timeout` (labeled CONTROLLED MUTATION day026-a).

## 7. Verification selected

`python ci/run_local_pipeline.py --execution-id day026-a-mutation --skip-browser`

## 8. Observed failures

5 pytest assertion failures; exit 1; GATE NO-GO; blocking
`python-pytest failed (exit=1, failed=5, errored=0)`.

## 9. Restoration

Exact `config.py` bytes restored from backup copy.

## 10. Regression

`day026-a-restore` — GATE GO, exit 0.

## 11. Evidence and limitations

Evidence under `reports/ci/day026-a-*`. Local Windows only. Not hosted Actions.
No separate agent session; no independent human approval claimed.

## 12. Acceptance recommendation

Local training `ci_verification` remains usable. android_release / public_publishing
NO-GO. Stage B playbook **not** independently accepted.
