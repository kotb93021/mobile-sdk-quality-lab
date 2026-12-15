# SQL practice

The commands below use `sql/practice.sql`. That file builds a disposable database with `stories` and `copies`. It is not the catalog opened by `server.py`.

From `api-quality-lab`:

```text
python sql/run_practice.py
```

The runner turns off SQLite's implicit transaction so the `BEGIN`, `COMMIT`, and `ROLLBACK` lines in the file are the transactions that run. It prints each statement. A `SELECT` prints the rows. A constraint failure prints `IntegrityError` and the runner continues. The temporary file is deleted when the process exits.

This run on 9 December 2026 printed:

```text
SELECT id, title FROM stories WHERE id = 'story-001';
[('story-001', 'North')]

SELECT id, title FROM stories ORDER BY title ASC;
[('story-001', 'North'), ('story-002', 'South')]

SELECT COUNT(*) AS story_count FROM stories;
[(2,)]

SELECT story_id, COUNT(*) ... GROUP BY story_id;
[('story-001', 2)]

INNER JOIN stories to copies, ordered by shelf:
[('story-001', 'A'), ('story-001', 'B')]

LEFT JOIN copies to stories:
[(1, 'story-001'), (2, 'story-001'), (3, None)]

SELECT copy_id FROM copies WHERE story_id IS NULL;
[(3,)]

After UPDATE title:
[('North wind',)]

After DELETE copy 2:
[(1,), (3,)]

After ROLLBACK of story-temp:
[]

After COMMIT of story-kept:
[('story-kept', 'Kept')]

Duplicate primary key:
IntegrityError: UNIQUE constraint failed: stories.id

Copy pointing at a missing story:
IntegrityError: FOREIGN KEY constraint failed
```

`stories.id` is the primary key. `copies.story_id` is a foreign key to that id. The `LEFT JOIN` keeps the copy whose `story_id` is NULL. The `INNER JOIN` does not invent a row for `story-002`, because that story has no copy.

`BEGIN` starts a transaction. `ROLLBACK` throws away `story-temp`. `COMMIT` keeps `story-kept`. Those three words are the practice version of atomicity: the insert is not visible to the next `SELECT` unless it was committed.

Read `practice.sql` next to this output. Change a shelf name, run the script again, and compare the join rows. Do not point this script at `data/catalog.sqlite`.
