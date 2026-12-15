"""Page object for the Story Catalog Administration dashboard."""

from __future__ import annotations

from playwright.sync_api import Page, expect


class CatalogPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url.rstrip("/")

    def open(self) -> None:
        self.page.goto(f"{self.base_url}/", wait_until="domcontentloaded")

    def catalog_state(self):
        return self.page.get_by_test_id("catalog-state")

    def story_list(self):
        return self.page.get_by_test_id("story-list")

    def empty_message(self):
        return self.page.get_by_test_id("empty-message")

    def status_message(self):
        return self.page.get_by_test_id("status-message")

    def validation_message(self):
        return self.page.get_by_test_id("validation-message")

    def set_role(self, role: str) -> None:
        self.page.get_by_label("Training role").select_option(role)

    def reload(self) -> None:
        self.page.get_by_role("button", name="Reload catalog").click()

    def recover(self) -> None:
        self.page.get_by_role("button", name="Recover and reload").click()

    def fill_story(self, story_id: str, expires: str) -> None:
        self.page.get_by_label("Story ID").fill(story_id)
        self.page.get_by_label("Expiration (millis or empty for null)").fill(expires)

    def create(self) -> None:
        self.page.get_by_role("button", name="Create story").click()

    def update(self) -> None:
        self.page.get_by_role("button", name="Update expiration").click()

    def delete(self) -> None:
        self.page.get_by_role("button", name="Delete story").click()

    def expect_state(self, name: str) -> None:
        expect(self.catalog_state()).to_have_text(f"Catalog state: {name}")

    def expect_story_order(self, ids: list[str]) -> None:
        rows = self.story_list().locator("li")
        expect(rows).to_have_count(len(ids))
        for index, story_id in enumerate(ids):
            expect(rows.nth(index).get_by_test_id("story-id-value")).to_have_text(story_id)

    def expect_story_expires(self, story_id: str, expires_text: str) -> None:
        row = self.page.get_by_test_id(f"story-row-{story_id}")
        expect(row.get_by_test_id("story-expires-value")).to_have_text(expires_text)
