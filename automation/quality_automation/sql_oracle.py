"""Independent SQLite reads for HTTP-to-SQL verification.

Uses a separate connection from the server's repository so uncommitted writer
state cannot satisfy persistence assertions.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


def fetch_story_rows(db_path: Path) -> list[tuple[str, int | None]]:
    """Return (id, expires_at_millis) ordered by position."""
    connection = sqlite3.connect(str(db_path), timeout=5)
    try:
        rows = connection.execute(
            "SELECT id, expires_at_millis FROM stories ORDER BY position ASC"
        ).fetchall()
    finally:
        connection.close()
    return [(str(row[0]), row[1]) for row in rows]


def fetch_story(db_path: Path, story_id: str) -> dict[str, Any] | None:
    connection = sqlite3.connect(str(db_path), timeout=5)
    try:
        row = connection.execute(
            "SELECT id, expires_at_millis FROM stories WHERE id = ?",
            (story_id,),
        ).fetchone()
    finally:
        connection.close()
    if row is None:
        return None
    return {"id": row[0], "expiresAtMillis": row[1]}


def count_stories(db_path: Path) -> int:
    connection = sqlite3.connect(str(db_path), timeout=5)
    try:
        value = connection.execute("SELECT COUNT(*) FROM stories").fetchone()[0]
    finally:
        connection.close()
    return int(value)


def snapshot(db_path: Path) -> tuple[tuple[str, int | None], ...]:
    return tuple(fetch_story_rows(db_path))
