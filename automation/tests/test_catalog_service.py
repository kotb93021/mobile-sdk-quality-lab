"""Owned local CatalogServer fixture checks."""

from __future__ import annotations

import pytest

from quality_automation.http_client import request_json


@pytest.mark.integration
@pytest.mark.smoke
def test_owned_service_lists_seed_catalog(owned_catalog_service) -> None:
    status, payload = request_json(
        owned_catalog_service["config"],
        "GET",
        "/v1/stories",
        token=owned_catalog_service["config"].reader_token,
    )
    assert status == 200
    assert [item["id"] for item in payload["stories"]] == ["story-001", "story-002"]


@pytest.mark.integration
def test_create_story_persists_in_owned_database(owned_catalog_service, synthetic_stories) -> None:
    config = owned_catalog_service["config"]
    story = synthetic_stories[0]
    status, payload = request_json(
        config,
        "POST",
        "/v1/stories",
        body={"id": story["id"], "expiresAtMillis": story["expiresAtMillis"]},
        token=config.editor_token,
    )
    assert status == 201
    assert payload["id"] == story["id"]
    stored = owned_catalog_service["repository"].get_story(story["id"])
    assert stored == {"id": story["id"], "expiresAtMillis": story["expiresAtMillis"]}


@pytest.mark.integration
@pytest.mark.parametrize(
    "token_attr,expected_status",
    [
        ("reader_token", 403),
        ("editor_token", 201),
    ],
    ids=["reader-forbidden-create", "editor-allowed-create"],
)
def test_auth_classification_for_create(owned_catalog_service, token_attr, expected_status) -> None:
    config = owned_catalog_service["config"]
    token = getattr(config, token_attr)
    status, _payload = request_json(
        config,
        "POST",
        "/v1/stories",
        body={"id": f"auth-{token_attr}", "expiresAtMillis": 1},
        token=token,
    )
    assert status == expected_status


@pytest.mark.integration
def test_missing_authorization_is_rejected(owned_catalog_service) -> None:
    status, payload = request_json(
        owned_catalog_service["config"],
        "GET",
        "/v1/stories",
        token=None,
    )
    assert status == 401
    assert payload["error"]["code"] == "unauthorized"


@pytest.mark.e2e
def test_create_read_delete_journey(owned_catalog_service) -> None:
    config = owned_catalog_service["config"]
    created_status, created = request_json(
        config,
        "POST",
        "/v1/stories",
        body={"id": "journey-1", "expiresAtMillis": 99},
        token=config.editor_token,
    )
    assert created_status == 201
    read_status, read = request_json(
        config,
        "GET",
        "/v1/stories/journey-1",
        token=config.reader_token,
    )
    assert read_status == 200
    assert read["expiresAtMillis"] == 99
    delete_status, _deleted = request_json(
        config,
        "DELETE",
        "/v1/stories/journey-1",
        token=config.editor_token,
    )
    assert delete_status == 204
    missing_status, _missing = request_json(
        config,
        "GET",
        "/v1/stories/journey-1",
        token=config.reader_token,
    )
    assert missing_status == 404
