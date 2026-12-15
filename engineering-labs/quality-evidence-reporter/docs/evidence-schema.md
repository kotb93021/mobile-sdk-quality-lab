# Evidence schema

Version: reporter v0.1. The schema is the `SuiteEvidence` object written by `reporter.py`. Synthetic fixtures live in `fixtures/`. Generated reports live in `out/<execution-id>/` and are not committed.

## Record

| Field | Meaning |
|---|---|
| `suite_id` | A stable name such as a JUnit class, `postman-collection`, `database-unittest`, or `kotlin-junit`. |
| `metric_type` | `test_execution`, `http_request`, or `http_assertion`. These are not interchangeable. |
| `execution_id` | The collector's id for this run. Missing when the report is only parsed. |
| `source_report` | The report's identity. Absolute machine paths are rewritten to `<repo>` before a baseline report is written. |
| `started_at`, `finished_at` | Present when the source has them. JUnit uses the suite timestamp for both because the XML used here has one timestamp. |
| `exit_code` | The runner's exit code, or JSON `null` when the exit code was not supplied. |
| `executed`, `passed`, `failed`, `errored`, `skipped` | Counts from the source. JSON `null` means unknown. It does not mean zero. |
| `validity` | One of `valid`, `missing`, `malformed`, `inconsistent`, `zero_executed`, `duplicate`, `stale`, `unknown_exit`, `nonzero_exit`, `missing_identity`. |
| `limitations` | Sentences that bound the record. |
| `current` | True when this collector run generated the record, or when the caller asserted a file and that assertion was not rejected. A Postman summary that contains a git commit is current only when that commit string matches the requested baseline. A mismatch, or a recorded commit with no baseline, is `stale` and not current. A matching string does not prove the file is a fresh execution: a historical summary from the same commit can match, and `git.dirty: true` means the tree was not that commit alone. JUnit XML has no commit and no collector execution id, so its current flag is the caller's assertion and the limitation says so. This is not cryptographic provenance and not tamper-proof evidence. |
| `duration_seconds` | A duration from the source, or `null`. JUnit aggregation sums suite times. Postman shares one `durationMs`. |

## Adapters

JUnit: a `testsuite` XML file. The hostname attribute is ignored and is not written into the record.

Postman: a local CLI file with a line whose text is exactly `kind: postman-cli-collection-run-summary`. The adapter reads `stats.executedRequests` and `stats.tests` when those keys are indented two spaces, which is the layout this CLI wrote. It does not read the executions YAML. It does not copy CLI system or hardware fields. A missing count stays unknown. `durationMs` is shared by the request and assertion rows. A non-numeric duration stays unknown. If the summary contains `git.commit`, that string must match the requested baseline or the rows are `stale` and not current. A match is an exact string compare. It does not prove the summary was produced by this execution, and a dirty tree is recorded as a limitation rather than treated as a clean commit. `git.dirty: true` is recorded as a limitation. Console text is not treated as this report. If the kind line is absent, the file is malformed.

Python `unittest`: `TextTestRunner` in the collector process. There is no XML adapter for this runner.

## Gate decision

A decision has `scope`, `recommendation` (`GO` or `NO-GO`), `states`, and `blocking`.

States are `PASS`, `FAIL`, `NOT_VERIFIED`, and `NOT_APPLICABLE`.

`public_publishing` always includes `publication_review = NOT_VERIFIED` in v0.1. `android_release` always includes `device_run = NOT_VERIFIED`. Evidence cannot flip those two. A mandatory `FAIL` or `NOT_VERIFIED` forces NO-GO. GO also requires `human_approval` and an explicit acceptance for every listed open risk. The decision statement says the tool does not authorize a release.
