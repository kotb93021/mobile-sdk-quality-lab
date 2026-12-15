"""Playwright scenarios for the Story Catalog Administration dashboard."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from quality_automation.pages import CatalogPage
from quality_automation.sql_oracle import fetch_story, snapshot


@pytest.mark.e2e
@pytest.mark.smoke
def test_web001_load_catalog_exact_order(catalog_dashboard) -> None:
    dash: CatalogPage = catalog_dashboard["dashboard"]
    dash.expect_state("Content")
    dash.expect_story_order(["story-001", "story-002"])
    dash.expect_story_expires("story-001", "5000")
    dash.expect_story_expires("story-002", "null")


@pytest.mark.e2e
def test_web002_empty_catalog(catalog_dashboard) -> None:
    api = catalog_dashboard["api"]
    assert api.delete_story("story-001").status == 204
    assert api.delete_story("story-002").status == 204
    dash: CatalogPage = catalog_dashboard["dashboard"]
    dash.reload()
    dash.expect_state("Empty")
    expect(dash.empty_message()).to_be_visible()
    expect(dash.story_list().locator("li")).to_have_count(0)


@pytest.mark.e2e
def test_web003_create_story_http_and_sql(catalog_dashboard) -> None:
    dash: CatalogPage = catalog_dashboard["dashboard"]
    db_path = catalog_dashboard["db_path"]
    dash.fill_story("web-create", "1234")
    with catalog_dashboard["page"].expect_response(
        lambda response: response.request.method == "POST" and "/v1/stories" in response.url
    ) as pending:
        dash.create()
    response = pending.value
    assert response.status == 201
    dash.expect_state("Content")
    dash.expect_story_order(["story-001", "story-002", "web-create"])
    assert fetch_story(db_path, "web-create") == {"id": "web-create", "expiresAtMillis": 1234}


@pytest.mark.e2e
def test_web004_update_story_persisted(catalog_dashboard) -> None:
    dash: CatalogPage = catalog_dashboard["dashboard"]
    db_path = catalog_dashboard["db_path"]
    dash.fill_story("story-001", "7777")
    dash.update()
    dash.expect_story_expires("story-001", "7777")
    assert fetch_story(db_path, "story-001") == {"id": "story-001", "expiresAtMillis": 7777}


@pytest.mark.e2e
def test_web005_delete_story_persisted(catalog_dashboard) -> None:
    dash: CatalogPage = catalog_dashboard["dashboard"]
    db_path = catalog_dashboard["db_path"]
    dash.fill_story("story-001", "")
    dash.delete()
    dash.expect_story_order(["story-002"])
    assert fetch_story(db_path, "story-001") is None


@pytest.mark.e2e
def test_web006_reject_invalid_inputs(catalog_dashboard) -> None:
    dash: CatalogPage = catalog_dashboard["dashboard"]
    dash.fill_story("", "1")
    dash.create()
    expect(dash.validation_message()).to_have_text("Story ID is required.")
    dash.fill_story("bad-exp", "1.5")
    dash.create()
    expect(dash.validation_message()).to_contain_text("integer or empty")


@pytest.mark.e2e
def test_web007_duplicate_identifier_conflict(catalog_dashboard) -> None:
    dash: CatalogPage = catalog_dashboard["dashboard"]
    db_path = catalog_dashboard["db_path"]
    before = snapshot(db_path)
    dash.fill_story("story-001", "9")
    dash.create()
    expect(dash.validation_message()).to_contain_text("already exists")
    assert snapshot(db_path) == before


@pytest.mark.e2e
def test_web008_reader_restrictions_unchanged_sql(catalog_dashboard) -> None:
    dash: CatalogPage = catalog_dashboard["dashboard"]
    db_path = catalog_dashboard["db_path"]
    before = snapshot(db_path)
    dash.set_role("reader")
    dash.expect_state("Content")
    dash.fill_story("reader-write", "1")
    dash.create()
    expect(dash.validation_message()).to_contain_text("cannot change stories")
    assert snapshot(db_path) == before


@pytest.mark.e2e
def test_web009_unauthorized_requests(catalog_dashboard) -> None:
    dash: CatalogPage = catalog_dashboard["dashboard"]
    page = catalog_dashboard["page"]
    # Wait for the role-change GET to settle so a late default-role response cannot
    # overwrite Error on slower hosted runners (Linux CI race).
    with page.expect_response(
        lambda response: "/v1/stories" in response.url and response.request.method == "GET"
    ) as pending:
        dash.set_role("none")
    assert pending.value.status == 401
    dash.expect_state("Error")
    expect(dash.status_message()).to_be_visible()
    expect(dash.page.get_by_test_id("recover-button")).to_be_visible()


@pytest.mark.e2e
def test_web010_controlled_http_500(catalog_dashboard) -> None:
    """Controlled frontend fault-injection via route interception — not full backend proof."""
    page = catalog_dashboard["page"]
    dash: CatalogPage = catalog_dashboard["dashboard"]

    def fulfill_500(route):
        route.fulfill(
            status=500,
            content_type="application/json",
            body='{"error":{"code":"internal_error","message":"Injected failure."}}',
        )

    page.route("**/v1/stories", fulfill_500)
    dash.reload()
    dash.expect_state("Error")
    expect(dash.status_message()).to_contain_text("Injected failure")
    page.unroute("**/v1/stories", fulfill_500)


@pytest.mark.e2e
def test_web011_controlled_network_failure(catalog_dashboard) -> None:
    """Controlled frontend fault-injection — aborted transport, not a backend defect."""
    page = catalog_dashboard["page"]
    dash: CatalogPage = catalog_dashboard["dashboard"]
    page.route("**/v1/stories", lambda route: route.abort("failed"))
    dash.reload()
    dash.expect_state("Error")
    expect(dash.status_message()).to_be_visible()
    page.unroute("**/v1/stories")


@pytest.mark.e2e
def test_web012_recover_after_failure(catalog_dashboard) -> None:
    page = catalog_dashboard["page"]
    dash: CatalogPage = catalog_dashboard["dashboard"]
    page.route(
        "**/v1/stories",
        lambda route: route.fulfill(
            status=500,
            content_type="application/json",
            body='{"error":{"code":"internal_error","message":"Temporary."}}',
        ),
    )
    dash.reload()
    dash.expect_state("Error")
    page.unroute("**/v1/stories")
    dash.recover()
    dash.expect_state("Content")
    dash.expect_story_order(["story-001", "story-002"])


@pytest.mark.e2e
def test_web013_persisted_after_refresh(catalog_dashboard) -> None:
    dash: CatalogPage = catalog_dashboard["dashboard"]
    db_path = catalog_dashboard["db_path"]
    dash.fill_story("refresh-me", "42")
    with catalog_dashboard["page"].expect_response(
        lambda response: response.request.method == "POST" and response.status == 201
    ):
        dash.create()
    expect(dash.page.get_by_test_id("story-row-refresh-me")).to_be_visible()
    assert fetch_story(db_path, "refresh-me") == {"id": "refresh-me", "expiresAtMillis": 42}
    dash.open()
    dash.expect_story_order(["story-001", "story-002", "refresh-me"])
    dash.expect_story_expires("refresh-me", "42")


@pytest.mark.e2e
def test_web014_browser_context_isolation(browser, owned_catalog_service) -> None:
    context_a = browser.new_context()
    context_b = browser.new_context()
    try:
        page_a = context_a.new_page()
        page_b = context_b.new_page()
        dash_a = CatalogPage(page_a, owned_catalog_service["base_url"])
        dash_b = CatalogPage(page_b, owned_catalog_service["base_url"])
        dash_a.open()
        dash_b.open()
        dash_a.set_role("reader")
        dash_a.expect_state("Content")
        # Context B stays on default editor and can still mutate independently.
        dash_b.fill_story("iso-story", "5")
        dash_b.create()
        dash_b.expect_story_order(["story-001", "story-002", "iso-story"])
        dash_a.reload()
        dash_a.expect_story_order(["story-001", "story-002", "iso-story"])
        assert page_a.context != page_b.context
    finally:
        context_a.close()
        context_b.close()


@pytest.mark.e2e
def test_web015_loading_and_delayed_response(catalog_dashboard) -> None:
    """Controlled delay injection to observe Loading, then real Content."""
    import time

    page = catalog_dashboard["page"]
    dash: CatalogPage = catalog_dashboard["dashboard"]
    released = {"done": False}

    def delayed(route):
        # Bounded artificial delay for training synchronization — not a flake retry.
        time.sleep(0.6)
        released["done"] = True
        route.fallback()

    page.route("**/v1/stories", delayed)
    dash.page.get_by_role("button", name="Reload catalog").click()
    expect(dash.catalog_state()).to_have_text("Catalog state: Loading", timeout=1000)
    dash.expect_state("Content")
    assert released["done"] is True
    page.unroute("**/v1/stories", delayed)


@pytest.mark.e2e
def test_web016_stale_catalog_response_ignored(catalog_dashboard) -> None:
    """Delayed older GET must not overwrite a newer catalog state (generation guard)."""
    page = catalog_dashboard["page"]
    dash: CatalogPage = catalog_dashboard["dashboard"]
    held: list = []

    def hold_then_newer(route):
        if route.request.method != "GET":
            route.fallback()
            return
        if not held:
            held.append(route)
            return
        route.fulfill(
            status=401,
            content_type="application/json",
            body='{"error":{"code":"unauthorized","message":"Unauthorized."}}',
        )

    page.route("**/v1/stories", hold_then_newer)
    dash.reload()
    expect(dash.catalog_state()).to_have_text("Catalog state: Loading", timeout=2000)
    dash.set_role("none")
    dash.expect_state("Error")
    assert len(held) == 1
    held[0].fulfill(
        status=200,
        content_type="application/json",
        body='{"stories":[{"id":"stale-late","expiresAtMillis":1}]}',
    )
    page.wait_for_timeout(400)
    dash.expect_state("Error")
    expect(page.get_by_test_id("story-row-stale-late")).to_have_count(0)
    page.unroute("**/v1/stories", hold_then_newer)
