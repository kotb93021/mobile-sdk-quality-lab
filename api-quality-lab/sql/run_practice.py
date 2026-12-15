"""Run sql/practice.sql against a temporary database and print each result.

The database file is deleted when the process exits. It is not the catalog
used by server.py.
"""

from __future__ import annotations

import sqlite3
import tempfile
from pathlib import Path


def statements(sql_text: str) -> list[str]:
    kept: list[str] = []
    for chunk in sql_text.split(";"):
        lines = [line for line in chunk.splitlines() if not line.strip().startswith("--")]
        statement = "\n".join(lines).strip()
        if statement:
            kept.append(statement)
    return kept


def main() -> None:
    sql_text = (Path(__file__).resolve().parent / "practice.sql").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as directory:
        database = Path(directory) / "practice.sqlite"
        connection = sqlite3.connect(database)
        connection.isolation_level = None
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            for number, statement in enumerate(statements(sql_text), start=1):
                first = statement.split()[0].upper()
                print(f"-- {number} {first}")
                try:
                    cursor = connection.execute(statement)
                except sqlite3.IntegrityError as exc:
                    print(f"IntegrityError: {exc}")
                    continue
                if cursor.description is not None:
                    print(cursor.fetchall())
                else:
                    print(f"rowcount={cursor.rowcount}")
            connection.commit()
        finally:
            connection.close()


if __name__ == "__main__":
    main()
