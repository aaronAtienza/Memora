"""Base class for every page's logic."""

from __future__ import annotations

from typing import TYPE_CHECKING, Optional

from core.state import SimulationState

if TYPE_CHECKING:  # avoids a circular import at runtime
    from pages.BasePageUI import BasePageUI
    from ui.app import MemoraApp


class BasePageFunction:
    """Handles one page's events. Reads and writes shared state, switches pages."""

    def __init__(self, app: "MemoraApp") -> None:
        self.app = app
        self.ui: Optional["BasePageUI"] = None

    @property
    def session(self) -> SimulationState:
        return self.app.session

    def attach(self, ui: "BasePageUI") -> None:
        """Called once by the app after the matching UI has been built."""
        self.ui = ui

    def navigate(self, page_key: str) -> None:
        self.app.show_page(page_key)

    def on_show(self) -> None:
        """Called every time the page becomes visible."""

    def on_hide(self) -> None:
        """Called every time the page is about to be hidden."""
