"""Tests for FIFO, LRU and Optimal against known textbook answers."""

import unittest

from core.algorithms import run_algorithm, run_all, run_fifo, run_lru, run_optimal

CLASSIC = (7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1)
BELADY = (1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5)


class TextbookAnswers(unittest.TestCase):
    def test_classic_string_three_frames(self):
        self.assertEqual(run_fifo(CLASSIC, 3).faults, 15)
        self.assertEqual(run_lru(CLASSIC, 3).faults, 12)
        self.assertEqual(run_optimal(CLASSIC, 3).faults, 9)

    def test_beladys_anomaly_for_fifo(self):
        self.assertEqual(run_fifo(BELADY, 3).faults, 9)
        self.assertEqual(run_fifo(BELADY, 4).faults, 10)   # more frames, more faults

    def test_belady_other_algorithms(self):
        self.assertEqual(run_lru(BELADY, 3).faults, 10)
        self.assertEqual(run_lru(BELADY, 4).faults, 8)
        self.assertEqual(run_optimal(BELADY, 3).faults, 7)
        self.assertEqual(run_optimal(BELADY, 4).faults, 6)


class TraceDetails(unittest.TestCase):
    def test_fifo_trace_step_by_step(self):
        result = run_fifo((7, 0, 1, 2, 0, 3, 0, 4), 3)
        self.assertEqual([step.is_hit for step in result.steps],
                         [False, False, False, False, True, False, False, False])
        self.assertEqual([step.evicted for step in result.steps],
                         [None, None, None, 7, None, 0, 1, 2])
        self.assertEqual(result.steps[3].frames, (2, 0, 1))
        self.assertEqual(result.final_frames, (4, 3, 0))
        self.assertEqual((result.hits, result.faults), (1, 7))

    def test_lru_evicts_least_recently_used(self):
        result = run_lru((1, 2, 3, 1, 4), 3)
        self.assertEqual(result.steps[-1].evicted, 2)
        self.assertEqual(result.final_frames, (1, 4, 3))

    def test_optimal_ties_use_lowest_frame(self):
        # None of 1, 2, 3 is used again, so frame 1 (page 1) must be replaced.
        result = run_optimal((1, 2, 3, 4), 3)
        self.assertEqual(result.steps[-1].evicted, 1)
        self.assertEqual(result.final_frames, (4, 2, 3))

    def test_optimal_keeps_page_needed_soonest(self):
        result = run_optimal((1, 2, 3, 4, 1, 2), 3)
        self.assertEqual(result.steps[3].evicted, 3)

    def test_empty_frames_are_filled_lowest_first(self):
        result = run_fifo((5, 6), 4)
        self.assertEqual(result.steps[0].frames, (5, None, None, None))
        self.assertEqual(result.steps[1].frames, (5, 6, None, None))


class EdgeCases(unittest.TestCase):
    def test_single_frame(self):
        for runner in (run_fifo, run_lru, run_optimal):
            result = runner((1, 1, 2, 2, 1), 1)
            self.assertEqual(result.faults, 3, runner.__name__)

    def test_more_frames_than_unique_pages(self):
        reference = (1, 2, 3, 1, 2, 3, 1, 2, 3)
        for result in run_all(reference, 5).values():
            self.assertEqual(result.faults, 3)
            self.assertTrue(all(step.evicted is None for step in result.steps))

    def test_all_same_page(self):
        for result in run_all((4, 4, 4, 4), 2).values():
            self.assertEqual((result.hits, result.faults), (3, 1))

    def test_hits_plus_faults_equals_total(self):
        for result in run_all(CLASSIC, 4).values():
            self.assertEqual(result.hits + result.faults, len(CLASSIC))
            self.assertAlmostEqual(result.hit_percent + result.fault_percent, 100.0)

    def test_optimal_is_never_worse(self):
        for frames in range(1, 8):
            results = run_all(CLASSIC, frames)
            self.assertLessEqual(results["OPTIMAL"].faults, results["FIFO"].faults)
            self.assertLessEqual(results["OPTIMAL"].faults, results["LRU"].faults)

    def test_frames_never_exceed_capacity_or_repeat_a_page(self):
        for result in run_all(CLASSIC, 3).values():
            for step in result.steps:
                loaded = [page for page in step.frames if page is not None]
                self.assertEqual(len(loaded), len(set(loaded)))
                self.assertEqual(len(step.frames), 3)

    def test_results_do_not_mutate_input(self):
        reference = list(CLASSIC)
        run_all(reference, 3)
        self.assertEqual(tuple(reference), CLASSIC)

    def test_invalid_arguments(self):
        with self.assertRaises(ValueError):
            run_fifo((1, 2), 0)
        with self.assertRaises(ValueError):
            run_lru((), 3)
        with self.assertRaises(ValueError):
            run_algorithm("MRU", (1,), 1)


if __name__ == "__main__":
    unittest.main()
