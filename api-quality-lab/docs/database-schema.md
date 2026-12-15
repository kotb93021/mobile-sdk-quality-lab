# Story catalog database

Date: 9 December 2026

The training API stores stories in one SQLite file. The HTTP contract is unchanged. This file is not the Android SDK database, and it is not a production database.

## Tables

`catalog_meta` has one row, `initialized = 1`, written when the file is created. Opening a SQLite file that does not have that row is refused. The server does not delete or reshape an unrelated database.

`stories`:

| Column | Role |
|---|---|
| `id` | Primary key. Text. Must be non-empty. |
| `expires_at_millis` | Integer in the JavaScript safe range, or NULL. |
| `position` | Unique integer. `SELECT` uses `ORDER BY position ASC`. New rows use one more than the current maximum. |

The seed for a new file is position 1 `story-001` / `5000`, then position 2 `story-002` / NULL. An existing initialized file is not seeded again. A deleted `story-002` stays deleted after a restart.

Creating the tables and inserting the seed are not one transaction. SQLite commits `CREATE TABLE` before the seed `BEGIN`. If the process stops after the tables exist and before the seed commits, the file has no `initialized` row. The next open raises `NotACatalogDatabase` and does not insert the seed. That is fail-closed initialization. It is not the same as a normal restart, which opens a file that already has `initialized = 1` and keeps the rows. It is also not crash recovery: this lab does not repair a partial file and does not claim that a power loss during `COMMIT` was tested.

## HTTP validation and SQLite affinity

SQLite will store a string in an `INTEGER` column unless a constraint stops it. A Python `bool` is a subclass of `int`, and the `sqlite3` module can bind `True` as `1`. The HTTP layer rejects booleans, numeric strings, and fractions before `insert_story` or `update_expiration` is called. The repository rejects those values again. The table `CHECK` uses `typeof(expires_at_millis) = 'integer'` so a text value that reached SQL is rejected. The `CHECK` is extra protection. It is not the client-facing error text. Clients still see the HTTP 400 messages in the API contract.

## Queries

Every id and expiration is bound with `?`. The statements are in `repository.py`. A write runs inside `BEGIN` and `COMMIT`. A failed write runs `ROLLBACK` before the error returns to the HTTP layer. The HTTP 201, 200, or 204 is sent after `COMMIT` returns. A duplicate primary key becomes HTTP 409 and does not replace the row.

## Limits

One process and one file were tested. This note does not claim that two processes can write the same file safely. It does not claim that a power loss during `COMMIT` was tested. SQLite's default durability for this local file is whatever the installed SQLite build does for a normal commit. The lab did not change the journal mode.

Practice joins use a different database, created by `sql/practice.sql`. That script has a `copies` table so a foreign key can be shown. The training API does not have that table.
