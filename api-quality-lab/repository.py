"""SQLite storage for the training story catalog.

HTTP validation stays in the server. This module only stores values the
server has already accepted, and it uses parameter binding for every value.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

SAFE_INTEGER_MAX = 9007199254740991

SCHEMA = """
CREATE TABLE catalog_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE stories (
    id TEXT PRIMARY KEY,
    expires_at_millis INTEGER,
    position INTEGER NOT NULL UNIQUE,
    CHECK (typeof(id) = 'text' AND length(id) > 0),
    CHECK (
        expires_at_millis IS NULL
        OR (
            typeof(expires_at_millis) = 'integer'
            AND expires_at_millis >= -9007199254740991
            AND expires_at_millis <= 9007199254740991
        )
    ),
    CHECK (typeof(position) = 'integer' AND position > 0)
);
"""


class DuplicateStoryId(Exception):
    pass


class NotACatalogDatabase(Exception):
    pass


class StoryRepository:
    def __init__(self, path: Path):
        self.path = Path(path)
        if self.path.exists() and self.path.is_dir():
            raise NotACatalogDatabase("The database path is a directory.")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=5)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        fresh = not self.path.exists() or self.path.stat().st_size == 0
        connection = self._connect()
        try:
            if not fresh:
                self._require_initialized(connection)
                return
            connection.executescript(SCHEMA)
            connection.execute("BEGIN")
            connection.execute(
                "INSERT INTO catalog_meta (key, value) VALUES (?, ?)",
                ("initialized", "1"),
            )
            connection.execute(
                "INSERT INTO stories (id, expires_at_millis, position) VALUES (?, ?, ?)",
                ("story-001", 5000, 1),
            )
            connection.execute(
                "INSERT INTO stories (id, expires_at_millis, position) VALUES (?, ?, ?)",
                ("story-002", None, 2),
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _require_initialized(self, connection: sqlite3.Connection) -> None:
        try:
            row = connection.execute(
                "SELECT value FROM catalog_meta WHERE key = ?",
                ("initialized",),
            ).fetchone()
        except sqlite3.OperationalError as exc:
            raise NotACatalogDatabase(
                "Refusing to modify a database that is not a story catalog."
            ) from exc
        if row is None or row["value"] != "1":
            raise NotACatalogDatabase(
                "Refusing to modify a database that is not a story catalog."
            )

    def list_stories(self) -> list[dict[str, Any]]:
        connection = self._connect()
        try:
            rows = connection.execute(
                "SELECT id, expires_at_millis FROM stories ORDER BY position ASC"
            ).fetchall()
        finally:
            connection.close()
        return [_story(row) for row in rows]

    def get_story(self, story_id: str) -> dict[str, Any] | None:
        connection = self._connect()
        try:
            row = connection.execute(
                "SELECT id, expires_at_millis FROM stories WHERE id = ?",
                (story_id,),
            ).fetchone()
        finally:
            connection.close()
        if row is None:
            return None
        return _story(row)

    def insert_story(self, story_id: str, expires_at_millis: int | None) -> None:
        _require_stored_values(story_id, expires_at_millis)
        connection = self._connect()
        try:
            connection.execute("BEGIN")
            connection.execute(
                """
                INSERT INTO stories (id, expires_at_millis, position)
                VALUES (?, ?, COALESCE((SELECT MAX(position) FROM stories), 0) + 1)
                """,
                (story_id, expires_at_millis),
            )
            connection.commit()
        except sqlite3.IntegrityError as exc:
            connection.rollback()
            if "stories.id" in str(exc):
                raise DuplicateStoryId(story_id) from exc
            raise
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def update_expiration(self, story_id: str, expires_at_millis: int | None) -> bool:
        _require_stored_values(story_id, expires_at_millis)
        connection = self._connect()
        try:
            connection.execute("BEGIN")
            cursor = connection.execute(
                "UPDATE stories SET expires_at_millis = ? WHERE id = ?",
                (expires_at_millis, story_id),
            )
            if cursor.rowcount != 1:
                connection.rollback()
                return False
            connection.commit()
            return True
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def delete_story(self, story_id: str) -> bool:
        connection = self._connect()
        try:
            connection.execute("BEGIN")
            cursor = connection.execute(
                "DELETE FROM stories WHERE id = ?",
                (story_id,),
            )
            if cursor.rowcount != 1:
                connection.rollback()
                return False
            connection.commit()
            return True
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


def _require_stored_values(story_id: str, expires_at_millis: int | None) -> None:
    if not isinstance(story_id, str) or story_id == "":
        raise ValueError("id must be a non-empty string.")
    if expires_at_millis is None:
        return
    if isinstance(expires_at_millis, bool) or not isinstance(expires_at_millis, int):
        raise ValueError("expiresAtMillis must be an integer or null.")
    if expires_at_millis < -SAFE_INTEGER_MAX or expires_at_millis > SAFE_INTEGER_MAX:
        raise ValueError("expiresAtMillis is outside the safe integer range.")


def _story(row: sqlite3.Row) -> dict[str, Any]:
    return {"id": row["id"], "expiresAtMillis": row["expires_at_millis"]}
