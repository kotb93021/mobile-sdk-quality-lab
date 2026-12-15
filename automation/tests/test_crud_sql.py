"""HTTP-to-SQL verification for create, read, update, and delete."""

from __future__ import annotations

import pytest

from quality_automation import factories as f
from quality_automation.sql_oracle import count_stories, fetch_story, fetch_story_rows, snapshot


@pytest.mark.integration
def test_create_persists_exact_row_via_independent_sql(catalog_api, catalog_db_path) -> None:
    before_count = count_stories(catalog_db_path)
    payload = f.valid_story(story_id="sql-create", expires_at_millis=9000)
    response = catalog_api.create_story(payload)
    assert response.status == 201
    assert response.body == payload
    # Independent connection — not the repository used by the server.
    row = fetch_story(catalog_db_path, "sql-create")
    assert row == payload
    assert count_stories(catalog_db_path) == before_count + 1


@pytest.mark.integration
def test_duplicate_create_does_not_change_original_row(catalog_api, catalog_db_path) -> None:
    first = catalog_api.create_story(f.valid_story(story_id="dup-1", expires_at_millis=11))
    assert first.status == 201
    before = snapshot(catalog_db_path)
    second = catalog_api.create_story(f.valid_story(story_id="dup-1", expires_at_millis=99))
    assert second.status == 409
    assert second.body["error"]["code"] == "conflict"
    assert snapshot(catalog_db_path) == before
    assert fetch_story(catalog_db_path, "dup-1") == {"id": "dup-1", "expiresAtMillis": 11}


@pytest.mark.integration
def test_patch_replaces_only_targeted_expiration(catalog_api, catalog_db_path) -> None:
    catalog_api.create_story(f.valid_story(story_id="keep-a", expires_at_millis=1))
    catalog_api.create_story(f.valid_story(story_id="patch-me", expires_at_millis=2))
    unrelated_before = fetch_story(catalog_db_path, "keep-a")
    response = catalog_api.patch_story("patch-me", {"expiresAtMillis": 55})
    assert response.status == 200
    assert response.body == {"id": "patch-me", "expiresAtMillis": 55}
    assert fetch_story(catalog_db_path, "patch-me") == {"id": "patch-me", "expiresAtMillis": 55}
    assert fetch_story(catalog_db_path, "keep-a") == unrelated_before


@pytest.mark.integration
def test_patch_null_expiration(catalog_api, catalog_db_path) -> None:
    catalog_api.create_story(f.valid_story(story_id="to-null", expires_at_millis=8))
    response = catalog_api.patch_story("to-null", {"expiresAtMillis": None})
    assert response.status == 200
    assert fetch_story(catalog_db_path, "to-null") == {"id": "to-null", "expiresAtMillis": None}


@pytest.mark.integration
def test_invalid_patch_leaves_row_unchanged(catalog_api, catalog_db_path) -> None:
    before = fetch_story(catalog_db_path, "story-001")
    response = catalog_api.patch_story("story-001", {"expiresAtMillis": True})
    assert response.status == 400
    assert fetch_story(catalog_db_path, "story-001") == before


@pytest.mark.integration
def test_delete_removes_only_target_row(catalog_api, catalog_db_path) -> None:
    catalog_api.create_story(f.valid_story(story_id="gone", expires_at_millis=3))
    catalog_api.create_story(f.valid_story(story_id="stay", expires_at_millis=4))
    before_unrelated = fetch_story(catalog_db_path, "stay")
    response = catalog_api.delete_story("gone")
    assert response.status == 204
    assert response.body is None
    assert fetch_story(catalog_db_path, "gone") is None
    assert fetch_story(catalog_db_path, "stay") == before_unrelated
    ids = [row[0] for row in fetch_story_rows(catalog_db_path)]
    assert "gone" not in ids
    assert "stay" in ids


@pytest.mark.integration
def test_delete_missing_is_404_and_unchanged(catalog_api, catalog_db_path) -> None:
    before = snapshot(catalog_db_path)
    response = catalog_api.delete_story("does-not-exist")
    assert response.status == 404
    assert snapshot(catalog_db_path) == before


@pytest.mark.integration
@pytest.mark.e2e
def test_status_only_would_miss_sql_mismatch_documentation(catalog_api, catalog_db_path) -> None:
    """Documents why HTTP status alone is weaker than HTTP + SQL.

    This test still asserts both. A status-only check would stop at 201.
    """
    payload = f.valid_story(story_id="both-layers", expires_at_millis=12)
    response = catalog_api.create_story(payload)
    assert response.status == 201  # status-only layer
    assert fetch_story(catalog_db_path, "both-layers") == payload  # persistence layer
