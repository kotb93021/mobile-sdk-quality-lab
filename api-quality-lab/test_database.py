"""Database checks for the training catalog.

Each test uses its own SQLite file. HTTP checks and SQL checks use
separate connections, so an uncommitted row cannot satisfy a persistence
assertion.
"""

from __future__ import annotations

import json
import sqlite3
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from repository import DuplicateStoryId, NotACatalogDatabase, StoryRepository
from server import HOST, CatalogServer

EDITOR = "training-editor-token"
READER = "training-reader-token"


class DatabaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.path = Path(self.temporary.name) / "catalog.sqlite"
        self.repository = StoryRepository(self.path)
        self.server = CatalogServer((HOST, 0), self.repository)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        port = self.server.server_address[1]
        self.base_url = f"http://{HOST}:{port}"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        self.temporary.cleanup()

    def request(self, method: str, path: str, body: str | None = None, token: str | None = EDITOR):
        data = None if body is None else body.encode("utf-8")
        headers = {}
        if token is not None:
            headers["Authorization"] = f"Bearer {token}"
        if data is not None:
            headers["Content-Type"] = "application/json"
        call = urllib.request.Request(self.base_url + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(call, timeout=5) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()

    def rows(self) -> list[tuple[str, int | None]]:
        connection = sqlite3.connect(self.path)
        try:
            fetched = connection.execute(
                "SELECT id, expires_at_millis FROM stories ORDER BY position ASC"
            ).fetchall()
        finally:
            connection.close()
        return [(row[0], row[1]) for row in fetched]

    def test_db001_fresh_database_has_the_seed_in_order(self) -> None:
        self.assertEqual(
            [("story-001", 5000), ("story-002", None)],
            self.rows(),
        )

    def test_db002_http_create_is_visible_to_a_new_connection(self) -> None:
        status, raw = self.request(
            "POST",
            "/v1/stories",
            '{"id":"story-created","expiresAtMillis":9000}',
        )
        self.assertEqual(201, status)
        self.assertEqual(
            {"id": "story-created", "expiresAtMillis": 9000},
            json.loads(raw.decode("utf-8")),
        )
        self.assertEqual(
            [("story-001", 5000), ("story-002", None), ("story-created", 9000)],
            self.rows(),
        )

    def test_db003_http_patch_is_visible_to_a_new_connection(self) -> None:
        self.request("POST", "/v1/stories", '{"id":"story-created","expiresAtMillis":9000}')
        status, raw = self.request("PATCH", "/v1/stories/story-created", '{"expiresAtMillis":12000}')
        self.assertEqual(200, status)
        self.assertEqual(
            {"id": "story-created", "expiresAtMillis": 12000},
            json.loads(raw.decode("utf-8")),
        )
        self.assertEqual(12000, dict(self.rows())["story-created"])

    def test_db004_http_delete_removes_the_row(self) -> None:
        self.request("POST", "/v1/stories", '{"id":"story-created","expiresAtMillis":9000}')
        status, raw = self.request("DELETE", "/v1/stories/story-created")
        self.assertEqual(204, status)
        self.assertEqual(b"", raw)
        self.assertNotIn("story-created", dict(self.rows()))

    def test_db005_duplicate_create_leaves_the_original_row(self) -> None:
        self.request("POST", "/v1/stories", '{"id":"story-created","expiresAtMillis":9000}')
        status, raw = self.request("POST", "/v1/stories", '{"id":"story-created","expiresAtMillis":1}')
        body = json.loads(raw.decode("utf-8"))
        self.assertEqual(409, status)
        self.assertEqual("conflict", body["error"]["code"])
        self.assertEqual(9000, dict(self.rows())["story-created"])

    def test_db006_invalid_payload_leaves_rows_unchanged(self) -> None:
        before = self.rows()
        status, raw = self.request("POST", "/v1/stories", '{"id":"story-boolean","expiresAtMillis":true}')
        body = json.loads(raw.decode("utf-8"))
        self.assertEqual(400, status)
        self.assertEqual("validation_error", body["error"]["code"])
        self.assertEqual(before, self.rows())

    def test_db007_reader_mutation_leaves_rows_unchanged(self) -> None:
        before = self.rows()
        status, _raw = self.request(
            "POST",
            "/v1/stories",
            '{"id":"story-reader","expiresAtMillis":10}',
            token=READER,
        )
        self.assertEqual(403, status)
        self.assertEqual(before, self.rows())

    def test_db008_explicit_null_is_stored_as_null(self) -> None:
        status, _raw = self.request("POST", "/v1/stories", '{"id":"story-null","expiresAtMillis":null}')
        self.assertEqual(201, status)
        self.assertIsNone(dict(self.rows())["story-null"])

    def test_db009_restart_preserves_creates_updates_and_deletes(self) -> None:
        self.request("POST", "/v1/stories", '{"id":"story-kept","expiresAtMillis":9000}')
        self.request("PATCH", "/v1/stories/story-001", '{"expiresAtMillis":42}')
        self.request("DELETE", "/v1/stories/story-002")
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        reopened = StoryRepository(self.path)
        self.assertEqual(
            [("story-001", 42), ("story-kept", 9000)],
            _rows(self.path),
        )
        self.assertIsNotNone(reopened.get_story("story-kept"))
        self.assertIsNone(reopened.get_story("story-002"))

    def test_db010_unique_id_constraint_rejects_a_direct_duplicate(self) -> None:
        with self.assertRaises(DuplicateStoryId):
            self.repository.insert_story("story-001", 1)
        self.assertEqual(5000, dict(self.rows())["story-001"])

    def test_db011_parameter_binding_stores_punctuation(self) -> None:
        story_id = "story-it's-100%"
        status, _raw = self.request(
            "POST",
            "/v1/stories",
            json.dumps({"id": story_id, "expiresAtMillis": 7}),
        )
        self.assertEqual(201, status)
        connection = sqlite3.connect(self.path)
        try:
            row = connection.execute(
                "SELECT expires_at_millis FROM stories WHERE id = ?",
                (story_id,),
            ).fetchone()
        finally:
            connection.close()
        self.assertIsNotNone(row)
        self.assertEqual(7, row[0])

    def test_db012_rollback_hides_an_uncommitted_insert(self) -> None:
        connection = sqlite3.connect(self.path)
        try:
            connection.execute("BEGIN")
            connection.execute(
                "INSERT INTO stories (id, expires_at_millis, position) VALUES (?, ?, ?)",
                ("story-rolled-back", 1, 99),
            )
            connection.execute("ROLLBACK")
        finally:
            connection.close()
        self.assertNotIn("story-rolled-back", dict(self.rows()))
        self.assertEqual(
            [("story-001", 5000), ("story-002", None)],
            self.rows(),
        )

    def test_db013_an_unrelated_sqlite_file_is_refused(self) -> None:
        unrelated = Path(self.temporary.name) / "other.sqlite"
        connection = sqlite3.connect(unrelated)
        connection.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, body TEXT)")
        connection.execute("INSERT INTO notes (id, body) VALUES (?, ?)", (1, "keep"))
        connection.commit()
        connection.close()
        before = unrelated.read_bytes()
        with self.assertRaises(NotACatalogDatabase):
            StoryRepository(unrelated)
        self.assertEqual(before, unrelated.read_bytes())
        self.assertFalse((Path(self.temporary.name) / "other.sqlite-wal").exists())
        self.assertFalse((Path(self.temporary.name) / "other.sqlite-shm").exists())
        connection = sqlite3.connect(unrelated)
        try:
            stored = connection.execute("SELECT id, body FROM notes").fetchall()
        finally:
            connection.close()
        self.assertEqual([(1, "keep")], stored)


def _rows(path: Path) -> list[tuple[str, int | None]]:
    connection = sqlite3.connect(path)
    try:
        fetched = connection.execute(
            "SELECT id, expires_at_millis FROM stories ORDER BY position ASC"
        ).fetchall()
    finally:
        connection.close()
    return [(row[0], row[1]) for row in fetched]


if __name__ == "__main__":
    unittest.main()
