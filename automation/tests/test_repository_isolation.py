"""Temporary database isolation using the existing StoryRepository."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from quality_automation.paths import ensure_api_lab_on_path


@pytest.mark.unit
@pytest.mark.smoke
def test_temp_catalog_starts_with_seed_rows(temp_catalog_db) -> None:
    repository, path = temp_catalog_db
    stories = repository.list_stories()
    assert [row["id"] for row in stories] == ["story-001", "story-002"]
    assert path.exists()
    assert path.parent != Path.cwd() / "api-quality-lab" / "data"


@pytest.mark.unit
@pytest.mark.parametrize(
    "story_id,expires,expected",
    [
        ("iso-1", 1, 1),
        ("iso-2", None, None),
        ("iso-3", 0, 0),
    ],
    ids=["positive-expiry", "null-expiry", "zero-expiry"],
)
def test_insert_uses_independent_expected_values(temp_catalog_db, story_id, expires, expected) -> None:
    repository, _path = temp_catalog_db
    repository.insert_story(story_id, expires)
    loaded = repository.get_story(story_id)
    assert loaded is not None
    assert loaded["expiresAtMillis"] == expected


@pytest.mark.unit
def test_two_temp_databases_do_not_share_rows(tmp_path: Path) -> None:
    ensure_api_lab_on_path()
    from repository import StoryRepository

    first = StoryRepository(tmp_path / "a.sqlite")
    second = StoryRepository(tmp_path / "b.sqlite")
    first.insert_story("only-in-a", 100)
    assert second.get_story("only-in-a") is None
    assert first.get_story("only-in-a") is not None


@pytest.mark.unit
def test_duplicate_id_raises_typed_error(temp_catalog_db) -> None:
    ensure_api_lab_on_path()
    from repository import DuplicateStoryId

    repository, _path = temp_catalog_db
    with pytest.raises(DuplicateStoryId):
        repository.insert_story("story-001", 1)


@pytest.mark.unit
def test_manual_data_directory_is_untouched(tmp_path: Path) -> None:
    ensure_api_lab_on_path()
    from repository import StoryRepository

    manual = Path(__file__).resolve().parents[2] / "api-quality-lab" / "data" / "catalog.sqlite"
    before = manual.stat().st_mtime_ns if manual.exists() else None
    owned = StoryRepository(tmp_path / "owned.sqlite")
    owned.insert_story("temp-only", 42)
    after = manual.stat().st_mtime_ns if manual.exists() else None
    assert before == after


@pytest.mark.unit
def test_sqlite_file_removed_when_tmp_path_cleaned(tmp_path_factory: pytest.TempPathFactory) -> None:
    ensure_api_lab_on_path()
    from repository import StoryRepository

    root = tmp_path_factory.mktemp("db-lifetime")
    path = root / "ephemeral.sqlite"
    StoryRepository(path).insert_story("gone", 1)
    assert path.exists()
    # Pytest deletes tmp_path_factory trees after the session; verify we can unlink now.
    connection = sqlite3.connect(path)
    connection.close()
    path.unlink()
    assert not path.exists()
