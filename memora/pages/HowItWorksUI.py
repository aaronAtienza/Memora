"""How it works page: layout only."""

from __future__ import annotations

import customtkinter as ctk

from core.constants import ALGORITHM_INFO, ALGORITHMS
from pages.BasePageUI import BasePageUI
from ui.components import Chip, GhostButton, PageHeader
from ui.theme import Colors, Fonts, Layout, algorithm_color, get_font

INTRO = ("A page fault happens when a requested page is not in any frame. If a frame is empty, "
         "the page is loaded into it. If every frame is full, one page must be evicted first. "
         "The three algorithms differ only in which page they evict.")


class HowItWorksUI(BasePageUI):
    def build(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        PageHeader(self, "How it works").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(self, text=INTRO, font=get_font(Fonts.BODY), text_color=Colors.TEXT_SECONDARY,
                     anchor="w", justify="left", wraplength=1000
                     ).grid(row=1, column=0, sticky="w", pady=(8, 16))

        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.grid(row=2, column=0, sticky="ew")
        cards.grid_columnconfigure((0, 1, 2), weight=1, uniform="algo")
        for column, name in enumerate(ALGORITHMS):
            self._algorithm_card(cards, name).grid(
                row=0, column=column, sticky="nsew", padx=Layout.GAP // 2)

        ctk.CTkLabel(self, text="Reading the trace table", font=get_font(Fonts.BODY, bold=True),
                     text_color=Colors.TEXT_PRIMARY).grid(row=3, column=0, sticky="w", pady=(20, 8))
        legend = ctk.CTkFrame(self, fg_color="transparent")
        legend.grid(row=4, column=0, sticky="w")
        entries = (
            ("H  Hit: page already in a frame", Colors.HIT, None),
            ("F  Fault: page had to be loaded", Colors.FAULT, None),
            ("Evicted: page removed from a frame", Colors.EVICTED, None),
            ("Outlined cell: page just loaded", Colors.SURFACE, Colors.ACCENT),
        )
        for text, fill, border in entries:
            chip = Chip(legend, text, fill,
                        text_color=Colors.TEXT_PRIMARY if border else Colors.ON_COLOR,
                        border_color=border)
            chip.pack(side="left", padx=(0, 10))

        self.grid_rowconfigure(5, weight=1)
        GhostButton(self, "Back", self.controller.on_back).grid(row=6, column=0, sticky="w")

    @staticmethod
    def _algorithm_card(parent, name: str) -> ctk.CTkFrame:
        info = ALGORITHM_INFO[name]
        card = ctk.CTkFrame(parent, fg_color=Colors.SURFACE, corner_radius=Layout.RADIUS_CARD,
                            border_width=1, border_color=Colors.BORDER)
        ctk.CTkLabel(card, text=name, font=get_font(Fonts.SUBHEADING, bold=True),
                     text_color=algorithm_color(name), anchor="w").pack(anchor="w", padx=18, pady=(16, 0))
        for heading, key in (("Rule", "rule"), ("Tie-break", "tie_break"), ("Good to know", "note")):
            ctk.CTkLabel(card, text=heading, font=get_font(Fonts.CAPTION, bold=True),
                         text_color=Colors.TEXT_MUTED, anchor="w").pack(anchor="w", padx=18, pady=(12, 0))
            ctk.CTkLabel(card, text=info[key], font=get_font(Fonts.CAPTION + 1),
                         text_color=Colors.TEXT_SECONDARY, anchor="w", justify="left",
                         wraplength=290).pack(anchor="w", padx=18, pady=(2, 0))
        ctk.CTkFrame(card, height=20, fg_color="transparent").pack()
        return card
