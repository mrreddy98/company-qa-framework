"""Example application-specific UI components reusing `core.ui.components`."""

from __future__ import annotations

from typing import TYPE_CHECKING

import allure

from core.ui.components import ModalComponent, ToastComponent

if TYPE_CHECKING:
    from playwright.sync_api import Page


class ConfirmDeleteModal(ModalComponent):
    """Confirmation dialog shown before deleting a template resource."""

    def __init__(self, page: Page) -> None:
        super().__init__(page, title="Confirm Delete")

    @allure.step("Confirm resource deletion")
    def confirm_delete(self) -> None:
        self.expect_open()
        self.confirm(button_name="Delete")


class AppToast(ToastComponent):
    """Application notification banner wrapper."""

    @allure.step("Expect resource saved toast")
    def expect_saved(self) -> None:
        self.expect_message("Saved successfully")
