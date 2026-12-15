-- Disposable practice database. This file is not the training API schema.
-- The API table is documented in docs/database-schema.md.

CREATE TABLE stories (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL
);

CREATE TABLE copies (
    copy_id INTEGER PRIMARY KEY,
    story_id TEXT,
    shelf TEXT NOT NULL,
    FOREIGN KEY (story_id) REFERENCES stories (id)
);

INSERT INTO stories (id, title) VALUES ('story-001', 'North');
INSERT INTO stories (id, title) VALUES ('story-002', 'South');
INSERT INTO copies (copy_id, story_id, shelf) VALUES (1, 'story-001', 'A');
INSERT INTO copies (copy_id, story_id, shelf) VALUES (2, 'story-001', 'B');
INSERT INTO copies (copy_id, story_id, shelf) VALUES (3, NULL, 'Lost');

SELECT id, title FROM stories WHERE id = 'story-001';
SELECT id, title FROM stories ORDER BY title ASC;
SELECT COUNT(*) AS story_count FROM stories;
SELECT story_id, COUNT(*) AS copy_count
FROM copies
WHERE story_id IS NOT NULL
GROUP BY story_id
ORDER BY story_id;
SELECT stories.id, copies.shelf
FROM stories
INNER JOIN copies ON copies.story_id = stories.id
ORDER BY copies.shelf ASC;
SELECT copies.copy_id, stories.id
FROM copies
LEFT JOIN stories ON stories.id = copies.story_id
ORDER BY copies.copy_id ASC;
SELECT copy_id FROM copies WHERE story_id IS NULL;

UPDATE stories SET title = 'North wind' WHERE id = 'story-001';
SELECT title FROM stories WHERE id = 'story-001';

DELETE FROM copies WHERE copy_id = 2;
SELECT copy_id FROM copies ORDER BY copy_id ASC;

BEGIN;
INSERT INTO stories (id, title) VALUES ('story-temp', 'Temporary');
ROLLBACK;
SELECT id FROM stories WHERE id = 'story-temp';

BEGIN;
INSERT INTO stories (id, title) VALUES ('story-kept', 'Kept');
COMMIT;
SELECT id, title FROM stories WHERE id = 'story-kept';

INSERT INTO stories (id, title) VALUES ('story-001', 'Again');
INSERT INTO copies (copy_id, story_id, shelf) VALUES (4, 'missing', 'C');
