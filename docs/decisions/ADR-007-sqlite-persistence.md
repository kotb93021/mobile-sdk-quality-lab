# ADR-007: SQLite file for the training catalog

- Status: Accepted
- Date: 9 December 2026
- Scope: `api-quality-lab` only. The Android SDK stays in memory for its own tests and does not open this file.

## Context

Day 011 kept stories in a Python list. A restart restored the seed, so a persistence test could not tell a committed write from a value that only existed in that process. The HTTP contract, the tokens, and the status codes were already fixed.

The machine has Python 3.12, which includes `sqlite3`. No database server is installed for this lab, and none is required.

## Decision

Stories live in one SQLite file chosen with `--database`. A missing file is created and seeded. An existing file that contains `catalog_meta.initialized = 1` is opened as-is. Any other SQLite file is refused.

`position` is an explicit column. Reads use `ORDER BY position ASC`. Values are bound with `?`. A write uses `BEGIN` and `COMMIT`, and the HTTP success response is sent after commit. `UNIQUE` on `id` is mapped to HTTP 409. HTTP validation still rejects booleans, numeric strings, and fractions before the repository is called, because SQLite affinity and the `sqlite3` binding of `bool` are not the API contract.

Joins and the rollback demonstration live in `sql/practice.sql`, which uses its own temporary file and a `copies` table. That table is not part of the training API.

## Consequences

`run-collection.ps1` passes a new file and deletes that file. A learner who starts `python server.py --database data/catalog.sqlite` keeps data across restarts. The collection's "exact seed" checks are true only for a new file.

This decision does not claim multi-process writers, a tuned journal mode, or recovery after power loss. Those were not tested.

## Alternatives not chosen

An ORM would hide the SQL this day is meant to read. A separate database server would add a dependency and a process the lab does not need. Keeping the list and only pretending to commit would make DB-009 pass for the wrong reason.
