"""Page 2 - Welcome and input: validation and navigation."""

from __future__ import annotations

from core.constants import PAGE_ALGORITHM_SELECT, PAGE_MAIN_MENU
from core.samples import SAMPLES
from core.validators import InputValidationError, validate_input
from pages.BasePageFunction import BasePageFunction


class Page2Function(BasePageFunction):
    def on_show(self) -> None:
        # Keep what the user typed when they come back from page 3,
        # but start empty after "New simulation".
        if not self.session.has_input:
            self.ui.clear_inputs()
        self.ui.focus_reference()

    def on_back(self) -> None:
        self.navigate(PAGE_MAIN_MENU)

    def on_input_changed(self) -> None:
        self.ui.clear_error()

    def on_sample_selected(self, sample_name: str) -> None:
        sample = next((item for item in SAMPLES if item.name == sample_name), None)
        if sample is not None:
            self.ui.set_inputs(sample.reference, str(sample.frames))
            self.ui.set_sample_note(sample.note)
            self.ui.clear_error()
        self.ui.reset_sample_menu()

    def on_done(self) -> None:
        try:
            reference, num_frames = validate_input(
                self.ui.get_reference_text(), self.ui.get_frames_text())
        except InputValidationError as error:
            self.ui.show_error(str(error))
            return
        self.ui.clear_error()
        self.session.set_input(reference, num_frames)
        self.navigate(PAGE_ALGORITHM_SELECT)
