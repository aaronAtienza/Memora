"""Page 4 - Results: tabs, step-through playback and navigation."""

from __future__ import annotations

from typing import Optional

from core.constants import ALGORITHM_INFO, ALGORITHMS, PAGE_ALGORITHM_SELECT, PAGE_INPUT, SUMMARY_VIEW
from core.formatting import format_input_summary
from core.stepper import Stepper
from core.summary import best_performers, build_summary, describe_best, partial_metrics
from pages.BasePageFunction import BasePageFunction


class Page4Function(BasePageFunction):
    PLAY_INTERVAL_MS = 700

    def __init__(self, app) -> None:
        super().__init__(app)
        self._view = ""
        self._stepper = Stepper(0)
        self._stepping = False              # True after the user uses a step control
        self._play_job: Optional[str] = None

    # -- lifecycle --
    def on_show(self) -> None:
        if not self.session.results:        # nothing to show yet
            self.navigate(PAGE_ALGORITHM_SELECT)
            return
        self.ui.set_input_summary(
            format_input_summary(self.session.reference, self.session.num_frames))
        self.on_view_changed(self.session.initial_view or ALGORITHMS[0])

    def on_hide(self) -> None:
        self._stop_playback()

    # -- tabs --
    def on_view_changed(self, view: str) -> None:
        self._stop_playback()
        self._view = view
        self.ui.show_view(view)
        if view == SUMMARY_VIEW:
            rows = build_summary(self.session.results)
            self.ui.render_summary(rows, best_performers(rows), describe_best(rows))
        else:
            # The algorithm already produced the full trace. The stepper only
            # controls how many saved steps the results screen makes visible.
            self._stepper = Stepper(self.session.results[view].total)
            self._stepping = False
            self._render_algorithm()

    # -- step controls --
    def on_restart(self) -> None:
        self._stop_playback()
        self._stepper.restart()
        self._stepping = True
        self._render_algorithm()

    def on_prev(self) -> None:
        self._stop_playback()
        self._stepper.prev()
        self._stepping = True
        self._render_algorithm()

    def on_next(self) -> None:
        self._stop_playback()
        self._stepper.next()
        self._stepping = True
        self._render_algorithm()

    def on_show_all(self) -> None:
        self._stop_playback()
        self._stepper.show_all()
        self._stepping = False
        self._render_algorithm()

    def on_play_toggle(self) -> None:
        if self._play_job is not None:
            self._stop_playback()
            return
        if self._stepper.at_end:
            self._stepper.restart()
        self._stepping = True
        self._render_algorithm()
        self._start_playback()

    # -- navigation --
    def on_back(self) -> None:
        self.navigate(PAGE_ALGORITHM_SELECT)

    def on_new_simulation(self) -> None:
        self.session.reset()
        self.navigate(PAGE_INPUT)

    # -- playback --
    def _start_playback(self) -> None:
        self.ui.set_play_label("Pause")
        self._play_job = self.app.after(self.PLAY_INTERVAL_MS, self._tick)

    def _tick(self) -> None:
        self._play_job = None
        if self._stepper.next():
            self._render_algorithm()
            self._start_playback()
        else:
            self.ui.set_play_label("Play")

    def _stop_playback(self) -> None:
        if self._play_job is not None:
            self.app.after_cancel(self._play_job)
            self._play_job = None
        self.ui.set_play_label("Play")

    # -- rendering --
    def _render_algorithm(self) -> None:
        result = self.session.results[self._view]
        visible = self._stepper.visible
        showing_all = visible >= result.total
        highlight = visible - 1 if self._stepping else None
        step_text = (f"Showing all {result.total} steps" if showing_all
                     else f"Step {visible} of {result.total}")
        self.ui.render_algorithm(
            result=result,
            visible=visible,
            highlight=highlight,
            metrics=partial_metrics(result, visible),
            rule_text=ALGORITHM_INFO[result.algorithm]["summary"],
            step_text=step_text,
            frames_caption="Final frames" if showing_all else "Frames now",
        )
