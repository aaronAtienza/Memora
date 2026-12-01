"""Page 3 - Choose an algorithm: layout only."""

from __future__ import annotations

import customtkinter as ctk

from core.constants import ALGORITHM_INFO, ALGORITHMS, COMPARE_ALL
from pages.BasePageUI import BasePageUI
from ui.components import AlgorithmCard, GhostButton, PageHeader
from ui.theme import Colors, Fonts, Layout, algorithm_color, get_font

BADGES = {"FIFO": "F", "LRU": "L", "OPTIMAL": "O", COMPARE_ALL: "All"}


class Page3UI(BasePageUI):
    def build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        PageHeader(self, "Choose an algorithm",
                   "Open one trace, or compare all three on the same input."
                   ).grid(row=0, column=0, sticky="w")

        banner = ctk.CTkFrame(self, fg_color=Colors.SURFACE, corner_radius=Layout.RADIUS_CONTROL,
                              border_width=1, border_color=Colors.BORDER)
        banner.grid(row=1, column=0, sticky="ew", pady=(16, 0))
        self._input_label = ctk.CTkLabel(banner, text="", font=get_font(Fonts.CAPTION),
                                         text_color=Colors.TEXT_SECONDARY, anchor="w",
                                         justify="left", wraplength=980)
        self._input_label.pack(anchor="w", padx=14, pady=8)

        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.grid(row=2, column=0)
        for column, name in enumerate(ALGORITHMS):
            card = AlgorithmCard(
                cards, name, ALGORITHM_INFO[name]["summary"], BADGES[name],
                algorithm_color(name), lambda choice=name: self.controller.on_select(choice))
            card.grid(row=0, column=column, padx=Layout.GAP // 2)
        compare = AlgorithmCard(
            cards, COMPARE_ALL, "Run all three on the same input and see which faults least.",
            BADGES[COMPARE_ALL], algorithm_color(COMPARE_ALL),
            lambda: self.controller.on_select(COMPARE_ALL))
        compare.grid(row=0, column=len(ALGORITHMS), padx=Layout.GAP // 2)

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=3, column=0, sticky="ew")
        GhostButton(footer, "Back", self.controller.on_back).pack(side="left")
        ctk.CTkLabel(footer, text="Click a card to run it", font=get_font(Fonts.CAPTION),
                     text_color=Colors.TEXT_MUTED).pack(side="right")

    def set_input_summary(self, text: str) -> None:
        self._input_label.configure(text=text)
