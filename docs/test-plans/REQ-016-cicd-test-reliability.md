# Test plan — REQ-016

Date: 15 December 2026

## Checks

| Check | Method |
| --- | --- |
| Gate unit rules | `automation/tests/test_ci_gate.py` |
| Local pipeline GO | `python ci/run_local_pipeline.py --execution-id …` |
| Controlled failure propagation | Timeout validation mutation through local pipeline |
| Workflow structure | Static review: permissions, SHA pins, no continue-on-error |

## Reliability tiers

1. Fast unit/infra (gate tests, config)
2. API/DB/Chromium integration
3. Android instrumentation / UI Automator / Flutter / extended media — local or NOT_VERIFIED
4. Release verification — separate human gate
