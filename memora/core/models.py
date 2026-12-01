"""Data structures shared by the algorithms, the summary helpers and the UI."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

# Each position is one frame in memory; None means that frame is still empty.
Frames = Tuple[Optional[int], ...]


@dataclass(frozen=True)
class Step:
    """What happened after one requested page was processed.

    The saved frame contents let the results screen replay the simulation
    without running the replacement algorithm again.
    """

    index: int                      # 0-based position in the reference string
    page: int                       # page requested at this step
    frames: Frames                  # frame contents after the step (None = empty)
    is_hit: bool                    # True when the page was already in a frame
    evicted: Optional[int] = None   # page removed from memory at this step, if any

    @property
    def is_fault(self) -> bool:
        return not self.is_hit


@dataclass(frozen=True)
class SimulationResult:
    """The complete step-by-step trace produced by one algorithm run."""

    algorithm: str
    reference: Tuple[int, ...]
    num_frames: int
    steps: Tuple[Step, ...]

    @property
    def total(self) -> int:
        return len(self.steps)

    @property
    def hits(self) -> int:
        return sum(1 for step in self.steps if step.is_hit)

    @property
    def faults(self) -> int:
        return self.total - self.hits

    @property
    def hit_percent(self) -> float:
        return 100.0 * self.hits / self.total if self.total else 0.0

    @property
    def fault_percent(self) -> float:
        return 100.0 * self.faults / self.total if self.total else 0.0

    @property
    def final_frames(self) -> Frames:
        return self.steps[-1].frames if self.steps else ()
