# Local pull request example: Day 012

This document uses the pull request template for the accepted Day 012 change. It is not a GitHub pull request. No pull request was created, and no remote was pushed.

## Summary

The training API stores stories in a SQLite file. HTTP status codes stay the same. A new file is seeded. An existing initialized file is kept, including deletions. Writes commit before the success response.

Accepted commit: `9eb12f6abb5c90239ac0d3281128ddc8c4cd1541`

Parent: `af4477d581454a817449cc0c734922ed3abe97ed`

## Linked requirements and issues

No external issue tracker. The local contract is the persistence amendment in `api-quality-lab/docs/api-contract.md`. RISK-014 is the risk of reporting a write that the file did not keep.

## Scope

Included: `repository.py`, the server's use of that repository, database tests DB-001 through DB-013, the disposable collection database, practice SQL, and ADR-007.

Not included: the Android SDK, retry behavior, a video player, authentication beyond the existing fictional tokens, and publishing.

## Implementation decisions

ADR-007 chooses a SQLite file and parameter binding. `position` is the stored order. An unrelated SQLite file is refused. The body read uses one monotonic 2 second deadline, measured from the start of that read.

## Test evidence

Independent acceptance on 9 December 2026, after the deadline correction:

| Check | Result |
|---|---|
| Kotlin unit tests | 78 executions, 0 failures, 0 errors |
| Postman collection | 27 requests, 105 assertions, 0 failed |
| Python probes | exit 0 |
| `connection_checks.py` | exit 0. Pipeline 403 then 200. Stalled body HTTP 400 in 2.02 seconds. Drip HTTP 400 in 2.02 seconds after 5 of 80 bytes |
| Database tests | 13 tests, 0 failures |
| SQL practice | exit 0. Rollback select was empty. The committed practice row was `story-kept` |

The simulated missed update is recorded in `api-quality-lab/docs/database-verification.md`. It is not part of the committed source.

## Change impact

Callers of the training API see the same status codes. A process restarted with the same initialized file sees the committed rows. The collection runner deletes only the database file it created.

## Security and privacy

The bearer tokens are the fictional fixtures already documented. No new secret was added. SQLite files are gitignored.

## Known limitations

DB-009 reopens the repository in the same process. It does not start a new operating-system process. A crash after the tables are created and before the seed commits leaves a file that later opens refuse. Concurrent writers were not tested. A chunked body is still outside this server. The collection does not send a fraction such as `1.5`; a direct request did receive HTTP 400.

## Reviewer checklist

- [x] The committed diff matches this summary.
- [x] RISK-014 is named and its residual score was not lowered.
- [x] DB-003 and API-009 expect `12000` from the request, not from a value read back and reused as the oracle.
- [x] The mutation run and the drip probe are recorded with their actual failures.
- [x] No personal address or machine path was added in the Day 012 documents.
- [x] The limitations above are stated.

## Review findings

These findings come from the acceptance review. A category with no observation is not listed.

### Corrected defect: body deadline was an inactivity timeout

- File: `api-quality-lab/server.py`, `read_exact`, before the correction.
- Evidence: a loopback client declared `Content-Length: 40` and sent one byte about every 0.4 seconds. The server answered HTTP 400 at 5.08 seconds, after the bytes stopped. The contract required one 2 second limit for the read.
- Impact: a slow but continuing upload held the request longer than 2 seconds. The older stalled-body check did not show that, because it sends nothing after the first fragment.
- Action taken: the read now keeps one monotonic deadline and uses `read1` so a buffered read cannot wait for the whole body. The later check answered HTTP 400 at 2.02 seconds after 5 of 80 bytes. This is not a remaining defect in the accepted commit.

### Coverage gap: fraction values are not in the collection

- File: `api-quality-lab/postman/story-catalog.postman_collection.json`. The contract lists fractions in `api-quality-lab/docs/api-contract.md`.
- Evidence: the collection rejects a Boolean and the numeric string `"5000"`. It has no `1.5` or `1.0` request. Direct requests for both values returned HTTP 400 and `validation_error`.
- Impact: a future change could accept a fraction and the collection would stay green.
- Recommended action: add a collection request later if the suite is allowed to grow past 27 requests. Not a blocker for the behavior that was probed.

### Coverage gap: DB-009 is not a new process

- File: `api-quality-lab/test_database.py`, `test_db009_restart_preserves_creates_updates_and_deletes`.
- Evidence: the test stops the server thread and constructs `StoryRepository` again in the same process. The traceability row was corrected so it no longer says "new process".
- Impact: the test shows the rows were committed to the file. It does not show a newly started `python server.py` process.
- Recommended action: keep the wording accurate. A subprocess check can be added later. It is not required to call the current test a restart of the repository.

### Coverage gap: DB-012 does not fail inside the repository method

- File: `api-quality-lab/test_database.py`, `test_db012_rollback_hides_an_uncommitted_insert`.
- Evidence: the test opens SQLite, inserts `story-rolled-back`, rolls back, and reads with another connection. The repository methods also call `rollback` in their exception handlers, but this test does not raise inside those methods.
- Impact: a repository method that committed before a later failure would not be caught by DB-012.
- Recommended action: leave DB-012 as the educational transaction it is. Do not describe it as a crash inside `insert_story`.

### Risk: partial initialization is fail-closed

- File: `api-quality-lab/repository.py`, `_initialize`.
- Evidence: a probe created the tables and stopped before the seed transaction. The next open raised `NotACatalogDatabase`. The file bytes were unchanged, and both tables had 0 rows.
- Impact: a file left in that state is not repaired and is not reseeded.
- Recommended action: keep the documented distinction. Do not claim crash recovery.

### Risk: overlapping writes are untested

- File: `api-quality-lab/server.py`, `CatalogServer`, and `repository.py`, the `MAX(position)` insert.
- Evidence: the server is a `ThreadingHTTPServer`. The insert reads the maximum position and adds one in the same statement, without a lock around the transaction. No test sent two writes at the same time. ADR-007 already refuses a multi-process guarantee.
- Impact: two overlapping creates could conflict on `position` and surface as HTTP 500.
- Recommended action: do not claim concurrent writers are safe. A lock would be a later change, not part of this acceptance.
