"""API contract and authentication scenarios for the training catalog."""

from __future__ import annotations

import pytest

from quality_automation import factories as f
from quality_automation.sql_oracle import count_stories, snapshot


@pytest.mark.integration
@pytest.mark.smoke
def test_health_ok(catalog_api) -> None:
    response = catalog_api.health()
    assert response.status == 200
    assert response.body == {"status": "ok"}


@pytest.mark.integration
def test_list_seed_catalog_exact_order(catalog_api) -> None:
    response = catalog_api.list_stories(role="reader")
    assert response.status == 200
    stories = response.body["stories"]
    assert [item["id"] for item in stories] == ["story-001", "story-002"]
    assert stories[0]["expiresAtMillis"] == 5000
    assert stories[1]["expiresAtMillis"] is None
    for item in stories:
        assert set(item.keys()) == {"id", "expiresAtMillis"}


@pytest.mark.integration
def test_empty_catalog_after_deleting_seeds(catalog_api, catalog_db_path) -> None:
    assert catalog_api.delete_story("story-001").status == 204
    assert catalog_api.delete_story("story-002").status == 204
    response = catalog_api.list_stories()
    assert response.status == 200
    assert response.body["stories"] == []
    assert count_stories(catalog_db_path) == 0


@pytest.mark.integration
@pytest.mark.parametrize(
    "payload_factory,story_id",
    [
        (lambda: f.valid_story(story_id="int-exp", expires_at_millis=42), "int-exp"),
        (lambda: f.null_expiry_story(story_id="null-exp"), "null-exp"),
        (lambda: f.boundary_expiry_story(story_id="max-exp", expires_at_millis=f.SAFE_INTEGER_MAX), "max-exp"),
        (lambda: f.boundary_expiry_story(story_id="min-exp", expires_at_millis=-f.SAFE_INTEGER_MAX), "min-exp"),
    ],
    ids=["integer-expiry", "null-expiry", "max-safe-int", "min-safe-int"],
)
def test_create_accepts_documented_expiry_shapes(catalog_api, payload_factory, story_id) -> None:
    payload = payload_factory()
    response = catalog_api.create_story(payload)
    assert response.status == 201
    assert response.body["id"] == story_id
    assert response.body["expiresAtMillis"] == payload["expiresAtMillis"]
    loaded = catalog_api.get_story(story_id)
    assert loaded.status == 200
    assert loaded.body == response.body


@pytest.mark.integration
@pytest.mark.parametrize(
    "payload_factory,match",
    [
        (f.missing_id_payload, "id is required"),
        (lambda: f.missing_expires_payload(story_id="miss-exp"), "expiresAtMillis is required"),
        (lambda: f.invalid_expires_bool(story_id="bool-exp"), "integer or null"),
        (lambda: f.invalid_expires_string(story_id="str-exp"), "integer or null"),
        (lambda: f.invalid_expires_float(story_id="float-exp"), "integer or null"),
        (lambda: f.unknown_field_payload(story_id="extra"), "Unknown field"),
        (f.empty_id_payload, "non-empty string"),
        (
            lambda: f.boundary_expiry_story(story_id="over", expires_at_millis=f.SAFE_INTEGER_MAX + 1),
            "safe integer",
        ),
    ],
    ids=[
        "missing-id",
        "missing-expires",
        "bool-expires",
        "string-expires",
        "float-expires",
        "unknown-field",
        "empty-id",
        "expires-overflow",
    ],
)
def test_invalid_create_bodies_leave_database_unchanged(catalog_api, catalog_db_path, payload_factory, match) -> None:
    before = snapshot(catalog_db_path)
    response = catalog_api.create_story(payload_factory())
    assert response.status == 400
    assert match.lower() in response.body["error"]["message"].lower() or match in response.body["error"]["message"]
    assert snapshot(catalog_db_path) == before


@pytest.mark.integration
@pytest.mark.parametrize(
    "role,expected_status",
    [
        ("none", 401),
        ("invalid", 401),
        ("reader", 200),
        ("editor", 200),
    ],
    ids=["missing-credentials", "invalid-credentials", "reader-allowed", "editor-allowed"],
)
def test_list_auth_matrix(catalog_api, role, expected_status) -> None:
    assert catalog_api.list_stories(role=role).status == expected_status


@pytest.mark.integration
@pytest.mark.parametrize(
    "role,expected_status",
    [
        ("none", 401),
        ("invalid", 401),
        ("reader", 403),
        ("editor", 201),
    ],
    ids=["missing-create", "invalid-create", "reader-forbidden-create", "editor-create"],
)
def test_create_auth_matrix(catalog_api, catalog_db_path, role, expected_status) -> None:
    before = snapshot(catalog_db_path)
    response = catalog_api.create_story(f.valid_story(story_id=f"auth-{role}"), role=role)
    assert response.status == expected_status
    if expected_status != 201:
        assert snapshot(catalog_db_path) == before


@pytest.mark.integration
@pytest.mark.parametrize(
    "role,expected_status",
    [
        ("reader", 403),
        ("editor", 200),
    ],
    ids=["reader-forbidden-patch", "editor-patch"],
)
def test_patch_auth_matrix(catalog_api, catalog_db_path, role, expected_status) -> None:
    before = snapshot(catalog_db_path)
    response = catalog_api.patch_story("story-001", {"expiresAtMillis": 777}, role=role)
    assert response.status == expected_status
    if expected_status == 403:
        assert snapshot(catalog_db_path) == before
