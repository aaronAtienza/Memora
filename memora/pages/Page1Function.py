"""Page 1 - Main menu: button handlers."""

from __future__ import annotations

from core.constants import PAGE_ABOUT, PAGE_HOW_IT_WORKS, PAGE_INPUT
from pages.BasePageFunction import BasePageFunction


class Page1Function(BasePageFunction):
    def on_start(self) -> None:
        self.navigate(PAGE_INPUT)

    def on_how_it_works(self) -> None:
        self.navigate(PAGE_HOW_IT_WORKS)

    def on_about(self) -> None:
        self.navigate(PAGE_ABOUT)

    def on_exit(self) -> None:
        self.app.quit_app()
