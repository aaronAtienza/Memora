"""Page 2 - Welcome and input: layout only."""

from __future__ import annotations

import customtkinter as ctk

from core.constants import (
    APP_NAME, MAX_FRAMES, MAX_PAGE_NUMBER, MAX_REFERENCES, MIN_FRAMES, MIN_PAGE_NUMBER,
)
from core.samples import SAMPLES
from pages.BasePageUI import BasePageUI
from ui.components import GhostButton, InlineMessage, PrimaryButton, StyledEntry
from ui.theme import Colors, Fonts, Layout, get_font


class Page2UI(BasePageUI):
    SAMPLE_PLACEHOLDER = "Load sample"

    def build(self) -> None:
        # Center the input card while retaining the app's original page structure.
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        card = ctk.CTkFrame(self, fg_color=Colors.SURFACE, corner_radius=Layout.RADIUS_CARD,
                            border_width=1, border_color=Colors.BORDER)
        card.grid(row=0, column=0)
        form = ctk.CTkFrame(card, fg_color="transparent")
        form.pack(padx=40, pady=32)

        ctk.CTkLabel(form, text=f"Welcome to {APP_NAME}", font=get_font(Fonts.HEADING, bold=True),
                     text_color=Colors.TEXT_PRIMARY, anchor="w").pack(anchor="w")
        ctk.CTkLabel(form, text="Enter a page reference string and the number of frames, "
                                "then press DONE.", font=get_font(Fonts.BODY),
                     text_color=Colors.TEXT_SECONDARY, anchor="w").pack(anchor="w", pady=(2, 22))

        self._field_label(form, "Page reference string")
        self.reference_entry = StyledEntry(form, placeholder="7, 0, 1, 2, 0, 3, 0, 4", width=680)
        self.reference_entry.pack(anchor="w")
        self._caption(form, f"Whole numbers from {MIN_PAGE_NUMBER} to {MAX_PAGE_NUMBER}, "
                            f"separated by commas or spaces. Up to {MAX_REFERENCES} pages.")

        self._field_label(form, "Number of frames", top=18)
        self.frames_entry = StyledEntry(form, placeholder="3", width=140)
        self.frames_entry.pack(anchor="w")
        self._caption(form, f"From {MIN_FRAMES} to {MAX_FRAMES} frames.")

        self.sample_note = ctk.CTkLabel(form, text="", font=get_font(Fonts.CAPTION),
                                        text_color=Colors.ACCENT, anchor="w", justify="left",
                                        wraplength=680, height=20)
        self.sample_note.pack(anchor="w", pady=(10, 0))
        self.error_label = InlineMessage(form, wraplength=680)
        self.error_label.pack(anchor="w", pady=(2, 0))

        row = ctk.CTkFrame(form, fg_color="transparent")
        row.pack(fill="x", pady=(14, 0))
        row.grid_columnconfigure((0, 1, 2), weight=1, uniform="buttons")

        GhostButton(row, "Back", self.controller.on_back).grid(row=0, column=0, sticky="w")

        self._sample_var = ctk.StringVar(value=self.SAMPLE_PLACEHOLDER)
        self.sample_menu = ctk.CTkOptionMenu(
            row, values=[sample.name for sample in SAMPLES], variable=self._sample_var,
            command=self.controller.on_sample_selected, width=190, height=Layout.CONTROL_HEIGHT,
            corner_radius=Layout.RADIUS_CONTROL, fg_color=Colors.SURFACE_HOVER,
            button_color=Colors.BORDER, button_hover_color=Colors.TEXT_MUTED,
            text_color=Colors.TEXT_PRIMARY, font=get_font(Fonts.BODY, bold=True),
            dropdown_fg_color=Colors.SURFACE, dropdown_hover_color=Colors.SURFACE_HOVER,
            dropdown_text_color=Colors.TEXT_PRIMARY, dropdown_font=get_font(Fonts.BODY))
        self.sample_menu.grid(row=0, column=1)

        PrimaryButton(row, "DONE", self.controller.on_done).grid(row=0, column=2, sticky="e")

        for entry in (self.reference_entry, self.frames_entry):
            entry.bind("<Return>", lambda _event: self.controller.on_done())
            entry.bind("<Key>", lambda _event: self.controller.on_input_changed())

    # -- small layout helpers --
    @staticmethod
    def _field_label(parent, text: str, top: int = 0) -> None:
        ctk.CTkLabel(parent, text=text, font=get_font(Fonts.BODY, bold=True),
                     text_color=Colors.TEXT_PRIMARY, anchor="w").pack(anchor="w", pady=(top, 6))

    @staticmethod
    def _caption(parent, text: str) -> None:
        ctk.CTkLabel(parent, text=text, font=get_font(Fonts.CAPTION),
                     text_color=Colors.TEXT_SECONDARY, anchor="w").pack(anchor="w", pady=(6, 0))

    # -- read and update widgets --
    def get_reference_text(self) -> str:
        return self.reference_entry.get()

    def get_frames_text(self) -> str:
        return self.frames_entry.get()

    def set_inputs(self, reference: str, frames: str) -> None:
        for entry, text in ((self.reference_entry, reference), (self.frames_entry, frames)):
            entry.delete(0, "end")
            entry.insert(0, text)

    def clear_inputs(self) -> None:
        for entry in (self.reference_entry, self.frames_entry):
            entry.delete(0, "end")
        self.sample_note.configure(text="")
        self.error_label.clear()

    def set_sample_note(self, text: str) -> None:
        self.sample_note.configure(text=text)

    def show_error(self, message: str) -> None:
        self.error_label.show(message)

    def clear_error(self) -> None:
        self.error_label.clear()

    def reset_sample_menu(self) -> None:
        self._sample_var.set(self.SAMPLE_PLACEHOLDER)

    def focus_reference(self) -> None:
        self.reference_entry.focus_set()
