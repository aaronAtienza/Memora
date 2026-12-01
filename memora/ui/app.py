"""The application window: owns shared state and switches between pages.

Each page is a pair of classes:
  * PageNUI       builds the widgets (lives in pages/PageNUI.py)
  * PageNFunction handles clicks and logic (lives in pages/PageNFunction.py)
The app wires every pair together once and then only shows or hides them.
"""

from __future__ import annotations

import traceback
from tkinter import messagebox
from typing import Dict, Optional, Tuple, Type

import customtkinter as ctk

from core.constants import (
    APP_NAME, APP_TAGLINE, PAGE_ABOUT, PAGE_ALGORITHM_SELECT, PAGE_HOW_IT_WORKS,
    PAGE_INPUT, PAGE_MAIN_MENU, PAGE_RESULTS,
)
from core.state import SimulationState
from pages.AboutFunction import AboutFunction
from pages.AboutUI import AboutUI
from pages.BasePageFunction import BasePageFunction
from pages.BasePageUI import BasePageUI
from pages.HowItWorksFunction import HowItWorksFunction
from pages.HowItWorksUI import HowItWorksUI
from pages.Page1Function import Page1Function
from pages.Page1UI import Page1UI
from pages.Page2Function import Page2Function
from pages.Page2UI import Page2UI
from pages.Page3Function import Page3Function
from pages.Page3UI import Page3UI
from pages.Page4Function import Page4Function
from pages.Page4UI import Page4UI
from ui.theme import Colors, Layout, reset_font_cache

PageClasses = Tuple[Type[BasePageUI], Type[BasePageFunction]]

PAGES: Dict[str, PageClasses] = {
    PAGE_MAIN_MENU: (Page1UI, Page1Function),
    PAGE_INPUT: (Page2UI, Page2Function),
    PAGE_ALGORITHM_SELECT: (Page3UI, Page3Function),
    PAGE_RESULTS: (Page4UI, Page4Function),
    PAGE_HOW_IT_WORKS: (HowItWorksUI, HowItWorksFunction),
    PAGE_ABOUT: (AboutUI, AboutFunction),
}


class MemoraApp(ctk.CTk):
    def __init__(self) -> None:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        super().__init__()
        reset_font_cache()

        # NOTE: do not call this attribute "state": tkinter already has Tk.state().
        self.session = SimulationState()
        self._views: Dict[str, BasePageUI] = {}
        self._functions: Dict[str, BasePageFunction] = {}
        self._current: Optional[str] = None

        self.title(f"{APP_NAME} - {APP_TAGLINE}")
        self.configure(fg_color=Colors.BACKGROUND)
        self._place_window()

        self._container = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self._container.pack(fill="both", expand=True,
                             padx=Layout.MARGIN_X, pady=Layout.MARGIN_Y)
        self._container.grid_rowconfigure(0, weight=1)
        self._container.grid_columnconfigure(0, weight=1)

        self._build_pages()
        self.show_page(PAGE_MAIN_MENU)

    # -- window --
    def _place_window(self) -> None:
        """Open a large, resizable desktop window that fits the current screen."""
        self.update_idletasks()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        # Use most of the available desktop while preserving a margin for window chrome.
        width = min(Layout.WINDOW_WIDTH, max(900, int(screen_width * 0.96)),
                    max(1, screen_width - 40))
        height = min(Layout.WINDOW_HEIGHT, max(620, int(screen_height * 0.90)),
                     max(1, screen_height - 80))
        left = max(0, (screen_width - width) // 2)
        top = max(0, (screen_height - height) // 2)
        self.geometry(f"{width}x{height}+{left}+{top}")
        self.minsize(min(1100, width), min(680, height))
        self.resizable(True, True)

    # -- pages --
    def _build_pages(self) -> None:
        for key, (ui_class, function_class) in PAGES.items():
            function = function_class(self)
            view = ui_class(self._container, function)
            function.attach(view)
            self._functions[key] = function
            self._views[key] = view

    def show_page(self, key: str) -> None:
        if key not in self._views:
            raise KeyError(f"Unknown page: {key!r}")
        if self._current is not None:
            self._functions[self._current].on_hide()
            self._views[self._current].grid_remove()
        self._current = key
        self._views[key].grid(row=0, column=0, sticky="nsew")
        self._functions[key].on_show()

    @property
    def current_page(self) -> Optional[str]:
        return self._current

    def page_function(self, key: str) -> BasePageFunction:
        return self._functions[key]

    def page_view(self, key: str) -> BasePageUI:
        return self._views[key]

    def quit_app(self) -> None:
        self.destroy()

    # -- errors --
    def report_callback_exception(self, exc, val, tb) -> None:
        """Show unexpected errors in a dialog instead of failing silently."""
        traceback.print_exception(exc, val, tb)
        messagebox.showerror(APP_NAME, f"Something went wrong.\n\n{val}")
