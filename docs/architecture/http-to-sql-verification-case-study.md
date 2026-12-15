# Case study — HTTP status versus independent SQL

Date: 15 December 2026

## Setup

Owned CatalogServer on an ephemeral loopback port with a temporary SQLite file.
Create uses `POST /v1/stories` and returns HTTP 201 with the story JSON.

## Controlled mutation

In `StoryRepository.insert_story`, replace `connection.commit()` with
`connection.rollback()` for one experiment only.

## Observation

| Check | Result under mutation |
| --- | --- |
| HTTP status | **201** (still “success”) |
| Response body | Matches the request payload |
| Independent SQL `SELECT` | **No row** |

Three Pytest cases failed with assertion failures (`None == expected row`), not
import or infrastructure errors. Exact source bytes were restored; the three
cases passed again.

## Lesson

A status-only assertion would have stayed green. HTTP plus an independent
database connection detected the persistence lie.
