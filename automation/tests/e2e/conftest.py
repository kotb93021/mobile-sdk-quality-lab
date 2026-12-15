"""Browser fixtures for the catalog dashboard."""

from __future__ import annotations

import pytest

from quality_automation.pages import CatalogPage


@pytest.fixture
def catalog_dashboard(page, owned_catalog_service):
    """Open the training dashboard against an owned same-origin CatalogServer."""
    dashboard = CatalogPage(page, owned_catalog_service["base_url"])
    dashboard.open()
    return {
        "page": page,
        "dashboard": dashboard,
        "service": owned_catalog_service,
        "api": owned_catalog_service["api"],
        "db_path": owned_catalog_service["db_path"],
    }
