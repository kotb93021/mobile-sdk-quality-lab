# Database test plan

The HTTP collection still checks status codes and JSON. These tests check the SQLite file after those calls, or they talk to SQLite directly. A passing HTTP body is not treated as proof that the row was committed.

Each test creates its own file under a temporary directory and deletes that directory afterwards. None of them open `data/catalog.sqlite`.

| Id | What is checked | Expected stored result |
|---|---|---|
| DB-001 | New file | `story-001` / `5000`, then `story-002` / NULL |
| DB-002 | POST `story-created` / `9000` | A second connection sees that row at the end |
| DB-003 | PATCH that id to `12000` | A second connection sees `12000` |
| DB-004 | DELETE that id | A second connection does not see the id. HTTP body is empty |
| DB-005 | Second POST with expiration `1` | HTTP 409. The stored expiration stays `9000` |
| DB-006 | POST with JSON `true` | HTTP 400. The seed rows are unchanged |
| DB-007 | Reader POST | HTTP 403. The seed rows are unchanged |
| DB-008 | POST with JSON `null` | The column is NULL |
| DB-009 | Create, patch, delete, stop the server thread, then open the same file with a new `StoryRepository` in the same process | `story-001` is `42`, `story-kept` remains, `story-002` is still absent. This is not a new operating-system process |
| DB-010 | Insert `story-001` again through the repository | `DuplicateStoryId`. The stored expiration stays `5000` |
| DB-011 | POST id `story-it's-100%` and expiration `7` | A `?` query returns that id and `7` |
| DB-012 | `BEGIN`, insert `story-rolled-back`, `ROLLBACK` | The next connection does not see that id |
| DB-013 | Open a SQLite file that only has a `notes` table | `NotACatalogDatabase`. The file bytes, the `notes` row, and the absence of `-wal` and `-shm` files stay as they were |

`run-collection.ps1` is a different boundary. It creates a new catalog file, runs API-001 through API-023, and deletes that file. It does not replace DB-003: the collection GET checks the HTTP response, and DB-003 checks the table from another connection.
