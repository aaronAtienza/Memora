"""Drives the real window through the whole user flow.

Skipped automatically when no display is available (for example on a server).
On Linux without a screen, run:  xvfb-run -a python -m unittest discover -s tests -t .
"""

import unittest

from core.constants import (
    PAGE_ABOUT, PAGE_ALGORITHM_SELECT, PAGE_HOW_IT_WORKS, PAGE_INPUT, PAGE_MAIN_MENU, PAGE_RESULTS,
    SUMMARY_VIEW,
)


class GuiSmokeTest(unittest.TestCase):
    def setUp(self):
        try:
            from ui.app import MemoraApp
            self.app = MemoraApp()
        except Exception as error:   # no display, or customtkinter not installed
            self.skipTest(f"GUI not available: {error}")
        self.app.update()

    def tearDown(self):
        app = getattr(self, "app", None)
        if app is not None:
            app.destroy()

    def test_starts_in_resizable_pc_window(self):
        self.assertTrue(self.app.resizable()[0])
        self.assertTrue(self.app.resizable()[1])

    def fill(self, reference, frames):
        view = self.app.page_view(PAGE_INPUT)
        view.set_inputs(reference, frames)

    def test_every_page_opens(self):
        for key in (PAGE_MAIN_MENU, PAGE_HOW_IT_WORKS, PAGE_ABOUT, PAGE_INPUT):
            self.app.show_page(key)
            self.app.update()
            self.assertEqual(self.app.current_page, key)

    def test_full_flow_single_algorithm(self):
        app = self.app
        app.page_function(PAGE_MAIN_MENU).on_start()
        self.assertEqual(app.current_page, PAGE_INPUT)
        self.fill("7 0 1 2 0 3 0 4", "3")
        app.page_function(PAGE_INPUT).on_done()
        self.assertEqual(app.current_page, PAGE_ALGORITHM_SELECT)
        app.page_function(PAGE_ALGORITHM_SELECT).on_select("FIFO")
        app.update()
        self.assertEqual(app.current_page, PAGE_RESULTS)
        self.assertEqual(app.session.results["FIFO"].faults, 7)

        results = app.page_function(PAGE_RESULTS)
        for action in (results.on_restart, results.on_next, results.on_next, results.on_prev,
                       results.on_show_all):
            action()
            app.update()
        results.on_view_changed("LRU")
        results.on_view_changed(SUMMARY_VIEW)
        app.update()

    def test_compare_all_opens_summary_and_new_simulation_resets(self):
        app = self.app
        app.show_page(PAGE_INPUT)
        self.fill("7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1", "3")
        app.page_function(PAGE_INPUT).on_done()
        app.page_function(PAGE_ALGORITHM_SELECT).on_select("Compare all")
        self.assertEqual(app.session.initial_view, SUMMARY_VIEW)
        self.assertEqual([app.session.results[n].faults for n in ("FIFO", "LRU", "OPTIMAL")],
                         [15, 12, 9])
        app.page_function(PAGE_RESULTS).on_new_simulation()
        app.update()
        self.assertEqual(app.current_page, PAGE_INPUT)
        self.assertFalse(app.session.has_input)
        self.assertEqual(app.page_view(PAGE_INPUT).get_reference_text(), "")

    def test_invalid_input_shows_error_and_stays(self):
        app = self.app
        app.show_page(PAGE_INPUT)
        for reference, frames in (("", "3"), ("1 2 x", "3"), ("1 2 3", "0"), ("1 2 3", "")):
            self.fill(reference, frames)
            app.page_function(PAGE_INPUT).on_done()
            self.assertEqual(app.current_page, PAGE_INPUT)
            self.assertNotEqual(app.page_view(PAGE_INPUT).error_label.cget("text"), "")

    def test_back_keeps_typed_input_and_samples_load(self):
        app = self.app
        app.show_page(PAGE_INPUT)
        app.page_function(PAGE_INPUT).on_sample_selected("Belady's anomaly")
        self.assertEqual(app.page_view(PAGE_INPUT).get_frames_text(), "3")
        app.page_function(PAGE_INPUT).on_done()
        app.page_function(PAGE_ALGORITHM_SELECT).on_back()
        self.assertEqual(app.page_view(PAGE_INPUT).get_frames_text(), "3")

    def test_longest_input_renders(self):
        app = self.app
        app.show_page(PAGE_INPUT)
        self.fill(" ".join(str(n % 12) for n in range(30)), "7")
        app.page_function(PAGE_INPUT).on_done()
        app.page_function(PAGE_ALGORITHM_SELECT).on_select("OPTIMAL")
        app.update()
        self.assertEqual(app.current_page, PAGE_RESULTS)

    def test_playback_runs_to_the_end(self):
        app = self.app
        app.show_page(PAGE_INPUT)
        self.fill("1 2 3 1 2", "2")
        app.page_function(PAGE_INPUT).on_done()
        app.page_function(PAGE_ALGORITHM_SELECT).on_select("LRU")
        results = app.page_function(PAGE_RESULTS)
        results.PLAY_INTERVAL_MS = 20
        results.on_restart()
        results.on_play_toggle()
        for _ in range(30):
            app.update()
            app.after(20)
        self.assertTrue(results._stepper.at_end)
        results.on_hide()


if __name__ == "__main__":
    unittest.main()
