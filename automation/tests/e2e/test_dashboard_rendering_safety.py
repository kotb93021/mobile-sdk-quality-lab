"""Focused regressions for dashboard rendering safety."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from quality_automation import factories as f


@pytest.mark.e2e
def test_story_id_is_rendered_as_text_not_html(catalog_dashboard) -> None:
    """A story id with HTML markup must not become executable DOM."""
    api = catalog_dashboard["api"]
    page = catalog_dashboard["page"]
    dash = catalog_dashboard["dashboard"]
    dangerous = "<img src=x onerror=window.__xss=1>"
    created = api.create_story(f.valid_story(story_id=dangerous, expires_at_millis=1))
    assert created.status == 201
    dash.reload()
    id_cells = page.locator('[data-testid="story-id-value"]')
    expect(id_cells.filter(has_text=dangerous)).to_have_count(1)
    assert page.locator("#story-list img").count() == 0
    assert page.evaluate("window.__xss") is None
