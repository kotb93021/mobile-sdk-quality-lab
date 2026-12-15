# Case study — CI failure propagation

Date: 15 December 2026  
Classification: **Controlled local pipeline experiment**, not a hosted GitHub Actions run

## Problem

A CI wrapper can hide failing tests behind a green aggregate if exit codes or
zero-execution cases are ignored.

## Baseline

`ci/run_local_pipeline.py --execution-id day025-baseline --skip-browser`  
→ child suites passed → gate **GO** → process exit 0

## Mutation

Removed timeout validation in `automation/quality_automation/config.py`.

## Observed

- Pytest reported 5 failed timeout cases
- Pipeline exit **1**
- Gate **NO-GO** with `python-pytest failed (exit=1, failed=5, errored=0)`
- Manifest retained under `reports/ci/day025-mutation/`

## Restoration

Exact `config.py` bytes restored. Pipeline `day025-restore` returned GO / exit 0.

## Day 026 reconfirmation

Independent Stage A acceptance repeated the experiment as `day026-a-mutation` /
`day026-a-restore` after hardening execution-directory ownership and reporter-aligned
JUnit parsing. Same classification: controlled mutation, local only.

## Limitation

This proves the **local** entry point and gate. It does not claim a GitHub-hosted
runner executed the same experiment.
