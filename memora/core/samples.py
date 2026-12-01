"""Ready-made inputs for demos and quick testing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class Sample:
    name: str
    reference: str
    frames: int
    note: str


SAMPLES: Tuple[Sample, ...] = (
    Sample(
        "Classic textbook",
        "7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1",
        3,
        "Textbook result with 3 frames: FIFO 15 faults, LRU 12, Optimal 9.",
    ),
    Sample(
        "Belady's anomaly",
        "1 2 3 4 1 2 5 1 2 3 4 5",
        3,
        "FIFO gets 9 faults here. Run it again with 4 frames and FIFO gets worse (10).",
    ),
    Sample(
        "More frames than pages",
        "1 2 3 1 2 3 1 2 3",
        5,
        "Only 3 different pages, so every algorithm faults exactly 3 times.",
    ),
)
