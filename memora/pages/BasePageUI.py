"""Base class for every page's UI."""

from __future__ import annotations

from typing import Any

import customtkinter as ctk

from ui.theme import Colors


class BasePageUI(ctk.CTkFrame):
    """A page's widgets. Subclasses implement build() and call self.controller.on_*().

    The controller is the matching PageNFunction object. The UI never contains
    logic of its own: it displays what it is told and forwards user actions.
    """

    def __init__(self, master, controller: Any) -> None:
        # All page UIs share a transparent surface; the app-level page registry
        # swaps these frames instead of rebuilding the window for every screen.
        super().__init__(master, fg_color=Colors.BACKGROUND, corner_radius=0)
        self.controller = controller
        self.build()

    def build(self) -> None:
        raise NotImplementedError("Each page UI must implement build()")
