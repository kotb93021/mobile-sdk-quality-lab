# Case study — HTTP success without persistence

Date: 15 December 2026  
Classification: **Controlled training mutation**, not a production incident

## Problem and risk

A create API can return HTTP 201 with a JSON body while the database never
commits the row. Status-only automation would treat that as a passing write.
The risk is a false green gate that claims persistence without proving it.

## Architecture

```
Pytest test
   │
   ├─ CatalogApi (HTTP, loopback, no redirects, no system proxy)
   │      └─ owned CatalogServer → StoryRepository → SQLite file
   │
   └─ sql_oracle (separate sqlite3.connect on the same file)
```

SQL helpers issue parameterized `SELECT` statements. They do not call
`StoryRepository` methods as the persistence oracle.

## Independent SQL verification strategy

1. Capture baseline row snapshot / count before the write when needed.
2. Perform the real HTTP create against an owned local server.
3. Open a **new** SQLite connection and read `id` / `expires_at_millis`.
4. Assert exact persisted values (or absence after a rejected write).

## Baseline (Day 024 Stage A acceptance)

| Suite | Result |
| --- | --- |
| Pytest framework | See fresh run in verification notes |
| Affected create+SQL tests | Pass when `insert_story` commits normally |

## Controlled mutation

Temporary change in `api-quality-lab/repository.py` inside `insert_story` only:

- Replace `connection.commit()` with `connection.rollback()`.
- Do not change the HTTP handler that returns 201 after `insert_story` returns.

This is an intentional classroom defect injection. It is not evidence of a live
outage.

## Observed HTTP and SQL results under mutation

| Layer | Observation |
| --- | --- |
| HTTP | Status **201**, response body matches the request payload |
| Independent SQL | Matching row is **missing** (`None`) |

## Exact assertion failures (representative)

Tests that failed with assertion failures (not import/infrastructure errors):

1. `test_create_persists_exact_row_via_independent_sql` — `assert None == {'id': 'sql-create', 'expiresAtMillis': 9000}`
2. `test_status_only_would_miss_sql_mismatch_documentation` — `assert None == {'id': 'both-layers', 'expiresAtMillis': 12}`
3. `test_create_story_persists_in_owned_database` — `assert None == {'id': 'auto-story-a', 'expiresAtMillis': 10000}`

Stdout still showed `POST /v1/stories 201` for those cases.

## Restoration evidence

Exact original `repository.py` bytes were written back after the experiment.
`bytes_match` / content checks confirmed no `MUTATION` marker remained.
The three affected tests were re-run and passed.

## Broader regression results

Recorded separately in Day 023 / Day 024 Stage A verification: full Pytest suite,
database unittest, and reporter unittest. Those suites are not claimed as
proof that the mutation existed in production history.

## Limitations

- Demonstrates one persistence-lie pattern only (rollback after insert).
- Does not cover distributed transactions or multi-node replication.
- Postman request/assertion totals remain a separate evidence stream.
