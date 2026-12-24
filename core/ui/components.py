"""Reusable semantic UI component Page Objects for Playwright-Python.

All components follow strict UI hygiene:
- Zero blind sleeps (`wait_for_timeout` forbidden).
- Semantic accessible locators (`get_by_role`, `get_by_label`, `locator` scoped to container).
- Safe to import without Playwright installed (uses `TYPE_CHECKING` + lazy runtime `expect`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import allure

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page


class ModalComponent:
    """Reusable dialog/modal component scoped to an ARIA `dialog` landmark."""

    def __init__(self, page: Page, title: str | None = None, root: Locator | None = None) -> None:
        self.page = page
        if root is not None:
            self._root = root
        elif title is not None:
            self._root = page.get_by_role("dialog", name=title)
        else:
            self._root = page.get_by_role("dialog")

    @property
    def root(self) -> Locator:
        return self._root

    @allure.step("Expect modal open")
    def expect_open(self, timeout_ms: int = 10_000) -> None:
        from playwright.sync_api import expect

        expect(self._root).to_be_visible(timeout=timeout_ms)

    @allure.step("Expect modal closed")
    def expect_closed(self, timeout_ms: int = 10_000) -> None:
        from playwright.sync_api import expect

        expect(self._root).to_be_hidden(timeout=timeout_ms)

    @allure.step("Confirm modal action '{button_name}'")
    def confirm(self, button_name: str = "Confirm") -> None:
        self._root.get_by_role("button", name=button_name).click()

    @allure.step("Cancel modal action '{button_name}'")
    def cancel(self, button_name: str = "Cancel") -> None:
        self._root.get_by_role("button", name=button_name).click()

    def close(self, button_name: str = "Close") -> None:
        self._root.get_by_role("button", name=button_name).click()


class TableComponent:
    """Reusable semantic HTML/ARIA table component."""

    def __init__(self, page: Page, name: str | None = None, root: Locator | None = None) -> None:
        self.page = page
        if root is not None:
            self._root = root
        elif name is not None:
            self._root = page.get_by_role("table", name=name)
        else:
            self._root = page.get_by_role("table")

    @property
    def root(self) -> Locator:
        return self._root

    @property
    def header_cells(self) -> Locator:
        return self._root.get_by_role("columnheader")

    @property
    def body_rows(self) -> Locator:
        return self._root.locator("tbody tr")

    def row_count(self) -> int:
        return int(self.body_rows.count())

    def headers(self) -> list[str]:
        return [text.strip() for text in self.header_cells.all_inner_texts()]

    def row_by_text(self, text: str) -> Locator:
        return self.body_rows.filter(has_text=text)

    def cell(self, row_index: int, column_index: int) -> Locator:
        return self.body_rows.nth(row_index).get_by_role("cell").nth(column_index)

    @allure.step("Expect table row count == {expected}")
    def expect_row_count(self, expected: int, timeout_ms: int = 10_000) -> None:
        from playwright.sync_api import expect

        expect(self.body_rows).to_have_count(expected, timeout=timeout_ms)


class ToastComponent:
    """Reusable notification toast/snackbar component (`role=status` or `role=alert`)."""

    def __init__(self, page: Page, root: Locator | None = None) -> None:
        self.page = page
        self._root = root if root is not None else page.locator("[role='status'], [role='alert']")

    @property
    def root(self) -> Locator:
        return self._root

    @allure.step("Expect toast containing {text!r}")
    def expect_message(self, text: str, timeout_ms: int = 10_000) -> None:
        from playwright.sync_api import expect

        expect(self._root.filter(has_text=text).first).to_be_visible(timeout=timeout_ms)

    @allure.step("Dismiss toast")
    def dismiss(self, button_name: str = "Dismiss") -> None:
        self._root.get_by_role("button", name=button_name).first.click()


class PaginationComponent:
    """Reusable pagination control scoped to a navigation landmark."""

    def __init__(
        self,
        page: Page,
        label: str = "Pagination",
        root: Locator | None = None,
    ) -> None:
        self.page = page
        self._root = root if root is not None else page.get_by_role("navigation", name=label)

    @property
    def root(self) -> Locator:
        return self._root

    @property
    def next_button(self) -> Locator:
        return self._root.get_by_role("button", name="Next")

    @property
    def previous_button(self) -> Locator:
        return self._root.get_by_role("button", name="Previous")

    @allure.step("Go to next page")
    def go_next(self) -> None:
        self.next_button.click()

    @allure.step("Go to previous page")
    def go_previous(self) -> None:
        self.previous_button.click()

    @allure.step("Go to page {page_number}")
    def go_to_page(self, page_number: int) -> None:
        self._root.get_by_role("button", name=str(page_number), exact=True).click()

    @allure.step("Expect page {page_number} active")
    def expect_current_page(self, page_number: int, timeout_ms: int = 10_000) -> None:
        from playwright.sync_api import expect

        current = self._root.locator("[aria-current='page']")
        expect(current).to_have_text(str(page_number), timeout=timeout_ms)
