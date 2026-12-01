"""Comparison and progress numbers built from simulation results."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Mapping

from core.constants import ALGORITHMS
from core.models import Frames, SimulationResult


@dataclass(frozen=True)
class SummaryRow:
    """One line of the comparison table on the Summary tab."""

    algorithm: str
    hits: int
    faults: int
    hit_percent: float
    fault_percent: float


@dataclass(frozen=True)
class Metrics:
    """Counters for the first `visible` steps of one result."""

    hits: int
    faults: int
    hit_percent: float
    fault_percent: float
    frames: Frames


def build_summary(results: Mapping[str, SimulationResult]) -> List[SummaryRow]:
    """One row per algorithm, always in the order FIFO, LRU, OPTIMAL."""
    return [
        SummaryRow(name, results[name].hits, results[name].faults,
                   results[name].hit_percent, results[name].fault_percent)
        for name in ALGORITHMS if name in results
    ]


def best_performers(rows: List[SummaryRow]) -> List[str]:
    """Names of every algorithm that has the fewest faults (ties included)."""
    if not rows:
        return []
    fewest = min(row.faults for row in rows)
    return [row.algorithm for row in rows if row.faults == fewest]


def describe_best(rows: List[SummaryRow]) -> str:
    """One sentence naming the best performer(s)."""
    if not rows:
        return ""
    best = best_performers(rows)
    fewest = min(row.faults for row in rows)
    if len(rows) > 1 and len(best) == len(rows):
        return f"All algorithms tied at {fewest} faults"
    if len(best) == 1:
        return f"{best[0]} had the fewest faults ({fewest})"
    return f"{' and '.join(best)} tied for the fewest faults ({fewest})"


def partial_metrics(result: SimulationResult, visible: int) -> Metrics:
    """Hits, faults and frames after the first `visible` steps."""
    steps = result.steps[:max(0, visible)]
    hits = sum(1 for step in steps if step.is_hit)
    faults = len(steps) - hits
    count = len(steps)
    frames = steps[-1].frames if steps else (None,) * result.num_frames
    return Metrics(
        hits=hits,
        faults=faults,
        hit_percent=100.0 * hits / count if count else 0.0,
        fault_percent=100.0 * faults / count if count else 0.0,
        frames=frames,
    )
