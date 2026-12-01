"""Page 3 - Choose an algorithm: runs the simulation and opens the results."""

from __future__ import annotations

from core.algorithms import run_all
from core.constants import COMPARE_ALL, PAGE_INPUT, PAGE_RESULTS, SUMMARY_VIEW
from core.formatting import format_input_summary
from pages.BasePageFunction import BasePageFunction


class Page3Function(BasePageFunction):
    def on_show(self) -> None:
        if not self.session.has_input:      # nothing to choose from yet
            self.navigate(PAGE_INPUT)
            return
        self.ui.set_input_summary(
            format_input_summary(self.session.reference, self.session.num_frames))

    def on_back(self) -> None:
        self.navigate(PAGE_INPUT)

    def on_select(self, choice: str) -> None:
        """Run every algorithm once, then open the results on the chosen tab."""
        results = run_all(self.session.reference, self.session.num_frames)
        initial_view = SUMMARY_VIEW if choice == COMPARE_ALL else choice
        self.session.set_results(results, initial_view)
        self.navigate(PAGE_RESULTS)
