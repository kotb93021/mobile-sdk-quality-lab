"""Data integrity and documented failure handling for the training catalog."""

from __future__ import annotations

import pytest

from quality_automation import factories as f
from quality_automation.paths import ensure_api_lab_on_path
from quality_automation.sql_oracle import fetch_story, snapshot


@pytest.mark.integration
def test_repeated_identical_creates_are_not_idempotent(catalog_api, catalog_db_path) -> None:
    """Backend has no idempotency key. Second create conflicts; first row kept."""
    payload = f.valid_story(story_id="repeat-1", expires_at_millis=5)
    assert catalog_api.create_story(payload).status == 201
    before = snapshot(catalog_db_path)
    second = catalog_api.create_story(payload)
    assert second.status == 409
    assert snapshot(catalog_db_path) == before


@pytest.mark.integration
def test_unique_id_constraint_via_repository(temp_catalog_db) -> None:
    ensure_api_lab_on_path()
    from repository import DuplicateStoryId

    repository, _path = temp_catalog_db
    repository.insert_story("constraint-1", 1)
    with pytest.raises(DuplicateStoryId):
        repository.insert_story("constraint-1", 2)


@pytest.mark.integration
def test_null_expiration_round_trip(catalog_api, catalog_db_path) -> None:
    created = catalog_api.create_story(f.null_expiry_story(story_id="null-round"))
    assert created.status == 201
    assert created.body["expiresAtMillis"] is None
    assert fetch_story(catalog_db_path, "null-round")["expiresAtMillis"] is None


@pytest.mark.unit
def test_repository_rejects_bool_expiry_before_sql(temp_catalog_db) -> None:
    repository, path = temp_catalog_db
    before = snapshot(path)
    with pytest.raises(ValueError, match="integer or null"):
        repository.insert_story("bool-row", True)  # type: ignore[arg-type]
    assert snapshot(path) == before


@pytest.mark.integration
def test_get_missing_story_is_404(catalog_api) -> None:
    response = catalog_api.get_story("missing-story")
    assert response.status == 404
    assert response.body["error"]["code"] == "not_found"


@pytest.mark.integration
def test_reader_delete_forbidden_leaves_rows(catalog_api, catalog_db_path) -> None:
    before = snapshot(catalog_db_path)
    response = catalog_api.delete_story("story-001", role="reader")
    assert response.status == 403
    assert snapshot(catalog_db_path) == before
