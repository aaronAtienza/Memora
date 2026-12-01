"""Data shared between pages while the app is running."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Tuple

from core.models import SimulationResult


@dataclass
class SimulationState:
    """The user's input and, once computed, the results for every algorithm."""

    reference: Tuple[int, ...] = ()
    num_frames: int = 0
    results: Dict[str, SimulationResult] = field(default_factory=dict)
    initial_view: str = ""

    @property
    def has_input(self) -> bool:
        return bool(self.reference) and self.num_frames > 0

    def set_input(self, reference: Tuple[int, ...], num_frames: int) -> None:
        self.reference = reference
        self.num_frames = num_frames
        self.results = {}
        self.initial_view = ""

    def set_results(self, results: Dict[str, SimulationResult], initial_view: str) -> None:
        self.results = results
        self.initial_view = initial_view

    def reset(self) -> None:
        self.reference = ()
        self.num_frames = 0
        self.results = {}
        self.initial_view = ""
