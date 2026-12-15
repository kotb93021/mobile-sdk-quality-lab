"""Deterministic story payload factories for API and SQL tests.

Expected results are declared by tests. These helpers only build request
bodies; they do not call production expiry algorithms.
"""

from __future__ import annotations

from typing import Any

# Matches api-quality-lab/server.py and repository.py training bounds.
SAFE_INTEGER_MAX = 9007199254740991


def valid_story(*, story_id: str, expires_at_millis: int | None = 10_000) -> dict[str, Any]:
    return {"id": story_id, "expiresAtMillis": expires_at_millis}


def null_expiry_story(*, story_id: str) -> dict[str, Any]:
    return {"id": story_id, "expiresAtMillis": None}


def boundary_expiry_story(*, story_id: str, expires_at_millis: int) -> dict[str, Any]:
    return {"id": story_id, "expiresAtMillis": expires_at_millis}


def missing_id_payload() -> dict[str, Any]:
    return {"expiresAtMillis": 1}


def missing_expires_payload(*, story_id: str) -> dict[str, Any]:
    return {"id": story_id}


def invalid_expires_bool(*, story_id: str) -> dict[str, Any]:
    return {"id": story_id, "expiresAtMillis": True}


def invalid_expires_string(*, story_id: str) -> dict[str, Any]:
    return {"id": story_id, "expiresAtMillis": "1000"}


def invalid_expires_float(*, story_id: str) -> dict[str, Any]:
    return {"id": story_id, "expiresAtMillis": 1.5}


def unknown_field_payload(*, story_id: str) -> dict[str, Any]:
    return {"id": story_id, "expiresAtMillis": 1, "extra": "nope"}


def empty_id_payload() -> dict[str, Any]:
    return {"id": "", "expiresAtMillis": 1}
