"""Page 1 - Main menu: layout only."""

from __future__ import annotations

import customtkinter as ctk

from core.constants import APP_NAME, APP_TAGLINE, APP_VERSION
from pages.BasePageUI import BasePageUI
from ui.components import GhostButton, LogoMark, PrimaryButton, SecondaryButton
from ui.theme import Colors, Fonts, get_font


class Page1UI(BasePageUI):
    def build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        center = ctk.CTkFrame(self, fg_color="transparent")
        center.grid(row=0, column=0)

        LogoMark(center).pack(pady=(0, 16))
        ctk.CTkLabel(center, text=APP_NAME, font=get_font(Fonts.DISPLAY, bold=True),
                     text_color=Colors.TEXT_PRIMARY).pack()
        ctk.CTkLabel(center, text=APP_TAGLINE, font=get_font(Fonts.BODY),
                     text_color=Colors.TEXT_SECONDARY).pack(pady=(4, 28))

        PrimaryButton(center, "Start", self.controller.on_start, width=220).pack(pady=6)
        SecondaryButton(center, "How it works", self.controller.on_how_it_works,
                        width=220).pack(pady=6)
        SecondaryButton(center, "About / team", self.controller.on_about,
                        width=220).pack(pady=6)
        GhostButton(center, "Exit", self.controller.on_exit, width=220).pack(pady=6)

        ctk.CTkLabel(self, text=f"FIFO  |  LRU  |  Optimal        v{APP_VERSION}",
                     font=get_font(Fonts.CAPTION), text_color=Colors.TEXT_MUTED
                     ).grid(row=1, column=0, pady=(0, 4))
