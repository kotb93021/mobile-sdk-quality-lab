# Database verification

Date: 9 December 2026

These counts are separate. They are not added to the Kotlin suite or to each other.

## Passing database tests

`python -m unittest test_database.py` before the simulated defect: 13 tests, 0 failures. The names are DB-001 through DB-013. Each test used a temporary SQLite file and deleted that directory afterwards.

DB-003 sent PATCH and then opened a new connection. The row's expiration was `12000`. DB-009 stopped the server, opened the same file again, and read `story-001` / `42`, `story-kept` / `9000`, and no `story-002`.

## Passing collection on a new database file

`run-collection.ps1` created a new catalog file, ran the collection, and deleted that file. It printed `DATABASE_REMOVED`.

| Metric | Result |
|---|---|
| Requests | 27 executed, 0 failed |
| Assertions | 105 executed, 0 failed |
| Runner exit code | 0 |
| Probe exit code | 0 |

`API-002` still matched the seed. `API-009` read expiration `12000` after the patch.

## Simulated missed update

This change was inserted for one run. It was not an original defect. The `UPDATE` assigned `expires_at_millis` to itself, so the row did not change, while the HTTP handler still returned the expiration from the request. The tests were not edited.

Predicted detectors: API-009, because it reads the story after the patch, and DB-003, because a second connection reads the column. API-008 was predicted to stay green, because it checks the response body rather than the file.

Actual database run: 13 tests, 2 failures, exit code 1.

- DB-003: the PATCH log line was `200`, then `AssertionError: 12000 != 9000` on the second connection.
- DB-009: after restart the file had `story-001` / `5000`, not `42`. `story-kept` was present and `story-002` was still absent, so the create and the delete had been committed.

Actual collection: 27 requests, 105 assertions, 1 failed, exit code 1. The failure was `AssertionError` in API-009: the stored value was `9000` and the test required `12000`. API-008 passed, including status 200. API-010 and API-011 passed. Probes exited 0.

The original `repository.py` bytes were restored in `finally`. SHA-256 `7bc83800f62a2fa7cd87ccdb4e2c55fb729965085e4e7707e03cd79a67876f19` matched, 6948 bytes. The statement is again `UPDATE stories SET expires_at_millis = ? WHERE id = ?`.

## What a response does not prove

API-008 can pass while the file is unchanged. The database test and the following GET are the checks that see the column. A rollback in DB-012 shows the other direction: a row inserted inside `BEGIN` and then rolled back is invisible to the next connection.

## Restored source, rerun

The restored suites ran after the original update statement was back in `repository.py`. Each collection run used a new file and printed `DATABASE_REMOVED`. No catalog file remained in the project tree.

| Suite | Result |
|---|---|
| `python -m unittest test_database.py` | 13 tests, 0 failures, exit 0, 7.044s, ended 2026-12-09T16:43:15.561Z |
| Postman collection | 27 requests, 0 failed; 105 assertions, 0 failed; runner exit 0 |
| Probes | exit 0 |
| `connection_checks.py` | exit 0; pipelined responses 403 then 200; stalled body returned HTTP 400 in 2.01s with 284 bytes |
| Kotlin `:sdk:testDebugUnitTest --rerun-tasks` | exit 0; 78 executions, 0 failures, 0 errors; XML timestamps 2026-12-09T16:43:16.777Z through 2026-12-09T16:43:31.805Z |

`git diff -- sdk/src/main` was empty. The simulated assignment `expires_at_millis = expires_at_millis` is not in the source.

## Practice SQL

`python sql/run_practice.py` printed the rows recorded in `sql-walkthrough.md`, including an empty select after `ROLLBACK`, `('story-kept', 'Kept')` after `COMMIT`, `UNIQUE constraint failed: stories.id`, and `FOREIGN KEY constraint failed`.

## Independent acceptance, 9 December 2026

The database test count stayed 13. DB-013 now also compares the unrelated file's bytes, checks that no `-wal` or `-shm` file appeared, and reads the original `notes` row. DB-009 still stops the server thread and opens a new `StoryRepository` in the same process. It does not start a new operating-system process.

A separate probe created the tables and stopped before the seed transaction. The next open raised `NotACatalogDatabase`. The file bytes were unchanged, `catalog_meta` had 0 rows, and `stories` had 0 rows. That is fail-closed initialization. The green DB-009 result is normal restart persistence inside one process. Neither result is crash recovery.

Before the body-read correction, a loopback probe declared `Content-Length: 40` and sent one byte about every 0.4 seconds. The server answered HTTP 400 at 5.08 seconds, after the bytes stopped. That was a socket inactivity timeout. After the correction, `connection_checks.py` exited 0: pipeline `403` then `200`, stalled body HTTP 400 in 2.02 seconds, and the drip check HTTP 400 in 2.02 seconds after 5 of 80 declared bytes.

Direct requests for `expiresAtMillis` values `1.5` and `1.0` both returned HTTP 400 with `validation_error`. The collection already rejects a boolean and a numeric string. It does not contain a fraction request.

Corrected baseline, before the simulated mutation:

| Suite | Result |
|---|---|
| Kotlin `:sdk:testDebugUnitTest --rerun-tasks` | exit 0; 78 executions, 0 failures, 0 errors; XML timestamps `2026-12-09T17:16:53.389Z` through `2026-12-09T17:17:08.409Z` |
| Postman collection | 27 requests, 0 failed; 105 assertions, 0 failed; runner exit 0; probes exit 0; `DATABASE_REMOVED` |
| `python -m unittest test_database.py` | 13 tests, 0 failures, exit 0, 6.993s |
| `connection_checks.py` | exit 0 |
| `python sql/run_practice.py` | exit 0. The rollback select was `[]`. The committed row was `('story-kept', 'Kept')` |

Simulated missed update, not an original defect: the `UPDATE` assigned `expires_at_millis` to itself and the bound value was not written. The tests were not edited. Database exit code 1. 13 tests, 2 failures. DB-003: `AssertionError: 12000 != 9000`. DB-009: the reopened file had `('story-001', 5000)` where the test required `42`. `story-kept` was present and `story-002` was absent. Collection exit code 1. 27 requests, 105 assertions, 1 failed. API-008 passed, including status 200. API-009 failed with `expected 9000 to deeply equal 12000`. Probes exited 0.

The original `repository.py` bytes were restored in `finally`. SHA-256 `7bc83800f62a2fa7cd87ccdb4e2c55fb729965085e4e7707e03cd79a67876f19` matched, 6948 bytes. The statement is `UPDATE stories SET expires_at_millis = ? WHERE id = ?`.

After that restore, `python -m unittest test_database.py` was 13 tests, 0 failures, exit 0, 7.002s. The collection was 27 requests, 105 assertions, 0 failed, runner exit 0, probes exit 0, and it printed `DATABASE_REMOVED`.
