# Day 025 verification — CI/CD and test reliability

Date: 15 December 2026  
Stage A commit (Day 024): `ba2342cc0bc84b00b98c678be5b59f2093d2ad59`  
Independent acceptance (Day 026 Stage A): local only; hosted Actions not executed

## Stage A acceptance summary (prior Day 024)

- XSS-safe dashboard rendering fix + regression
- Pytest **106** passed; e2e **16** (subset, not double-counted)
- DB 13 / media 9 / reporter 27 OK
- Error→Empty mutation: 3 fail then restore 3 pass
- Commit: `test: establish Playwright browser automation and end-to-end verification`

## Day 026 independent acceptance corrections

Confirmed defects corrected before Stage A commit:

1. **Execution directory ownership** — `ci/run_local_pipeline.py` refuses a non-empty existing `--execution-id` directory (exit 3) unless `--allow-existing-output` is explicit.
2. **Reporter-aligned JUnit parsing** — suite counts for `python-pytest` go through `quality_automation.evidence.collect_pytest_junit`; malformed/inconsistent/missing reports yield unset counts so the CI gate cannot PASS.
3. **Scope clarification** — `ci/quality_gate.py` documents `ci_verification` only; it does not replace reporter release scopes. Hashes and git metadata are not claimed as tamper-proof provenance.
4. **Dirty-tree classification** — manifests record `working_tree_dirty` and `provenance_kind` (`local_working_tree` vs `clean_commit`). Gate supports `require_clean_tree` when callers require a clean tree.

Focused regressions: `automation/tests/test_ci_gate.py` — **9** passed.

## Local pipeline (Day 026 Stage A)

| Execution id | Gate | Exit | Notes |
| --- | --- | --- | --- |
| day026-a-baseline | GO | 0 | Full Chromium path; dirty working tree labeled |
| day026-a-mutation | NO-GO | 1 | Timeout validation removed in `config.py` |
| day026-a-restore | GO | 0 | Exact bytes restored; `--skip-browser` |
| reuse of day026-a-baseline | — | 3 | Non-empty directory refused |

### day026-a-baseline suite counts

| Suite | Executed | Passed | Failed | Exit |
| --- | --- | --- | --- | --- |
| python-pytest | 115 | 115 | 0 | 0 |
| database-unittest | 13 | 13 | 0 | 0 |
| media-fixture-unittest | 9 | 9 | 0 | 0 |
| reporter-unittest | 27 | 27 | 0 | 0 |

Raw JUnit: `reports/ci/day026-a-baseline/pytest-report.xml`  
Derived unwrap: `pytest-report-unwrapped.xml` (reporter path)  
Manifest SHA fields present for each suite report.

### Timeout mutation

- Controlled mutation of `_as_timeout` in `automation/quality_automation/config.py`
- Pytest: **5** failed assertion cases; suite exit 1; `executed=97` under `--skip-browser`
- Gate blocking: `python-pytest failed (exit=1, failed=5, errored=0)`
- Evidence retained under `reports/ci/day026-a-mutation/`
- Source restored; `day026-a-restore` GO / exit 0
- Classification: controlled mutation, not a product defect

## Historical Day 025 local runs (preserved)

| Execution id | Gate | Exit |
| --- | --- | --- |
| day025-baseline (--skip-browser) | GO | 0 |
| day025-mutation | NO-GO | 1 |
| day025-restore | GO | 0 |
| day025-full (with Chromium) | GO | 0 |

## Workflow structural review

- Full-length Action SHA pins against `git ls-remote` (see architecture doc)
- `permissions: contents: read`
- Aggregate `quality-gate` job `needs` all mandatory jobs; `if: always()`; fails when any predecessor ≠ `success` (covers failure/cancel/skip)
- Artifacts use `if-no-files-found: error`
- Android device jobs absent / NOT_VERIFIED (documented in workflow comments)
- No actionlint binary in this environment → **structural review only**, not hosted validation

## Hosted CI

**Not executed.** This clone has no remotes/push. Workflow YAML is prepared and
structurally reviewed only. Hosted GitHub execution remains outstanding verification
scope and is not treated as a local implementation failure.

## Limitations

- No actionlint binary installed (structural review only)
- Linux Playwright `--with-deps` required on hosted Ubuntu; verified locally on Windows Chromium path
- Android device jobs deferred / NOT_VERIFIED
- ADR-006 open; publication + Android release unapproved; RISK-020 open
- Gradle JVM suite is in hosted workflow; local Stage A acceptance used the Python/local pipeline entry point
