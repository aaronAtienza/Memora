"""How it works page: navigation."""

from __future__ import annotations

from core.constants import PAGE_MAIN_MENU
from pages.BasePageFunction import BasePageFunction


class HowItWorksFunction(BasePageFunction):
    def on_back(self) -> None:
        self.navigate(PAGE_MAIN_MENU)
