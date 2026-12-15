"""Catalog API operations for the training backend.

Transport stays in ``http_client``. This module only names supported routes
and roles. Assertions remain in tests.
"""

from __future__ import annotations

from typing import Any, Literal

from .config import AutomationConfig
from .http_client import HttpResponse, request

Role = Literal["editor", "reader", "none", "invalid"]


class CatalogApi:
    """Thin operation layer over the owned training CatalogServer."""

    def __init__(self, config: AutomationConfig):
        self.config = config

    def _token(self, role: Role) -> str | None:
        if role == "editor":
            return self.config.editor_token
        if role == "reader":
            return self.config.reader_token
        if role == "invalid":
            return "not-a-training-token"
        return None

    def health(self) -> HttpResponse:
        return request(self.config, "GET", "/health", expect_json=True)

    def list_stories(self, *, role: Role = "reader") -> HttpResponse:
        return request(self.config, "GET", "/v1/stories", token=self._token(role))

    def get_story(self, story_id: str, *, role: Role = "reader") -> HttpResponse:
        return request(self.config, "GET", f"/v1/stories/{story_id}", token=self._token(role))

    def create_story(self, payload: dict[str, Any], *, role: Role = "editor") -> HttpResponse:
        return request(
            self.config,
            "POST",
            "/v1/stories",
            body=payload,
            token=self._token(role),
        )

    def patch_story(self, story_id: str, payload: dict[str, Any], *, role: Role = "editor") -> HttpResponse:
        return request(
            self.config,
            "PATCH",
            f"/v1/stories/{story_id}",
            body=payload,
            token=self._token(role),
        )

    def delete_story(self, story_id: str, *, role: Role = "editor") -> HttpResponse:
        return request(
            self.config,
            "DELETE",
            f"/v1/stories/{story_id}",
            token=self._token(role),
        )
