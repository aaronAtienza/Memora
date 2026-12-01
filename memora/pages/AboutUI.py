"""About / team page: layout only. Edit core/team_info.py to change the content."""

from __future__ import annotations

import customtkinter as ctk

from core.constants import APP_NAME, APP_TAGLINE, APP_VERSION
from core.team_info import COURSE, PROJECT_TITLE, SCHOOL, TEAM_MEMBERS
from pages.BasePageUI import BasePageUI
from ui.components import GhostButton, PageHeader
from ui.theme import Colors, Fonts, Layout, get_font

COLUMNS = 3


class AboutUI(BasePageUI):
    def build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        PageHeader(self, "About / Team", f"{APP_NAME} {APP_VERSION}  |  {APP_TAGLINE}"
                   ).grid(row=0, column=0, sticky="w")

        info = ctk.CTkFrame(self, fg_color=Colors.SURFACE, corner_radius=Layout.RADIUS_CARD,
                            border_width=1, border_color=Colors.BORDER)
        info.grid(row=1, column=0, sticky="ew", pady=(16, 16))
        for text, bold in ((PROJECT_TITLE, True), (f"{COURSE}  |  {SCHOOL}", False)):
            ctk.CTkLabel(info, text=text, font=get_font(Fonts.BODY, bold=bold),
                         text_color=Colors.TEXT_PRIMARY if bold else Colors.TEXT_SECONDARY,
                         anchor="w").pack(anchor="w", padx=18, pady=(12 if bold else 2, 12 if not bold else 0))

        team = ctk.CTkFrame(self, fg_color="transparent")
        team.grid(row=2, column=0, sticky="ew")
        team.grid_columnconfigure(tuple(range(COLUMNS)), weight=1, uniform="members")
        for index, member in enumerate(TEAM_MEMBERS):
            card = ctk.CTkFrame(team, fg_color=Colors.SURFACE, corner_radius=Layout.RADIUS_CARD,
                                border_width=1, border_color=Colors.BORDER)
            card.grid(row=index // COLUMNS, column=index % COLUMNS, sticky="nsew",
                      padx=Layout.GAP // 2, pady=Layout.GAP // 2)
            ctk.CTkLabel(card, text=member.name, font=get_font(Fonts.SUBHEADING - 2, bold=True),
                         text_color=Colors.TEXT_PRIMARY, anchor="w").pack(anchor="w", padx=18, pady=(14, 0))
            ctk.CTkLabel(card, text=member.role, font=get_font(Fonts.CAPTION + 1),
                         text_color=Colors.TEXT_SECONDARY, anchor="w", justify="left",
                         wraplength=270).pack(anchor="w", padx=18, pady=(4, 14))

        GhostButton(self, "Back", self.controller.on_back).grid(row=4, column=0, sticky="w")
