"""Tests for the summary, metrics, stepper and state helpers."""

import unittest

from core.algorithms import run_all, run_fifo
from core.formatting import format_frames, format_percent
from core.state import SimulationState
from core.stepper import Stepper
from core.summary import SummaryRow, best_performers, build_summary, describe_best, partial_metrics

CLASSIC = (7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1)


def row(name, faults, total=10):
    return SummaryRow(name, total - faults, faults, 100.0 * (total - faults) / total,
                      100.0 * faults / total)


class Summary(unittest.TestCase):
    def test_rows_are_in_display_order(self):
        rows = build_summary(run_all(CLASSIC, 3))
        self.assertEqual([r.algorithm for r in rows], ["FIFO", "LRU", "OPTIMAL"])
        self.assertEqual([r.faults for r in rows], [15, 12, 9])

    def test_single_winner(self):
        rows = [row("FIFO", 8), row("LRU", 7), row("OPTIMAL", 5)]
        self.assertEqual(best_performers(rows), ["OPTIMAL"])
        self.assertEqual(describe_best(rows), "OPTIMAL had the fewest faults (5)")

    def test_two_way_tie(self):
        rows = [row("FIFO", 5), row("LRU", 5), row("OPTIMAL", 6)]
        self.assertEqual(best_performers(rows), ["FIFO", "LRU"])
        self.assertEqual(describe_best(rows), "FIFO and LRU tied for the fewest faults (5)")

    def test_three_way_tie(self):
        rows = [row("FIFO", 3), row("LRU", 3), row("OPTIMAL", 3)]
        self.assertEqual(describe_best(rows), "All algorithms tied at 3 faults")

    def test_empty(self):
        self.assertEqual(best_performers([]), [])
        self.assertEqual(describe_best([]), "")


class PartialMetrics(unittest.TestCase):
    def test_full_equals_result_totals(self):
        result = run_fifo(CLASSIC, 3)
        metrics = partial_metrics(result, result.total)
        self.assertEqual((metrics.hits, metrics.faults), (result.hits, result.faults))
        self.assertEqual(metrics.frames, result.final_frames)

    def test_first_steps_only(self):
        result = run_fifo((7, 0, 1, 2, 0, 3, 0, 4), 3)
        metrics = partial_metrics(result, 5)
        self.assertEqual((metrics.hits, metrics.faults), (1, 4))
        self.assertEqual(metrics.frames, (2, 0, 1))

    def test_zero_visible(self):
        metrics = partial_metrics(run_fifo((1, 2), 2), 0)
        self.assertEqual((metrics.hits, metrics.faults), (0, 0))
        self.assertEqual(metrics.frames, (None, None))


class Stepping(unittest.TestCase):
    def test_walk_through(self):
        stepper = Stepper(3)
        self.assertEqual(stepper.visible, 3)          # starts by showing everything
        stepper.restart()
        self.assertEqual(stepper.visible, 1)
        self.assertTrue(stepper.next())
        self.assertTrue(stepper.next())
        self.assertFalse(stepper.next())               # already at the end
        self.assertTrue(stepper.at_end)
        self.assertTrue(stepper.prev())
        self.assertEqual(stepper.visible, 2)
        stepper.restart()
        self.assertFalse(stepper.prev())               # cannot go below 1
        stepper.show_all()
        self.assertEqual(stepper.visible, 3)

    def test_empty(self):
        stepper = Stepper(0)
        stepper.restart()
        self.assertEqual(stepper.visible, 0)
        self.assertFalse(stepper.next())


class Formatting(unittest.TestCase):
    def test_frames_and_percent(self):
        self.assertEqual(format_frames((4, 3, None)), "4 | 3 | -")
        self.assertEqual(format_frames(()), "-")
        self.assertEqual(format_percent(12.5), "12.5%")
        self.assertEqual(format_percent(0), "0.0%")


class State(unittest.TestCase):
    def test_lifecycle(self):
        state = SimulationState()
        self.assertFalse(state.has_input)
        state.set_input((1, 2), 2)
        self.assertTrue(state.has_input)
        state.set_results(run_all((1, 2), 2), "FIFO")
        self.assertEqual(len(state.results), 3)
        state.set_input((3,), 1)                       # new input clears old results
        self.assertEqual(state.results, {})
        state.reset()
        self.assertFalse(state.has_input)


if __name__ == "__main__":
    unittest.main()
