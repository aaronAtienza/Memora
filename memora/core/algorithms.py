"""Page replacement algorithms: FIFO, LRU and Optimal.

A reference string is the sequence of pages the system asks to use. Frames are
the limited spaces in memory where those pages can stay. For each requested
page, the simulator checks whether it is already in a frame (a hit). If not,
that is a page fault: it fills an empty frame, or replaces a page if all frames
are full.

All three algorithms share this simulation engine and differ only in their
victim rule: which page to remove when memory is full. The engine records the
frame contents and hit/fault outcome after every request, so the UI can show
the simulation as a step-by-step trace.

Tie-break rules (also shown on the "How it works" page):
  * Empty frames are always filled first, lowest frame number first.
  * FIFO and LRU can never tie: load times and last-use times are unique.
  * Optimal: if several pages are never used again, the one in the
    lowest-numbered frame is evicted.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Sequence

from core.constants import ALGORITHMS, FIFO, LRU, OPTIMAL
from core.models import SimulationResult, Step


@dataclass
class _Memory:
    """Everything a victim rule is allowed to look at."""

    reference: Sequence[int]
    position: int                    # index of the reference being processed
    frames: List[Optional[int]]
    loaded_at: Dict[int, int]        # page -> position where it was loaded
    last_used: Dict[int, int]        # page -> position of its most recent use


VictimRule = Callable[[_Memory], int]


# --- Victim rules: each returns the index of the frame to replace -----------

def _fifo_victim(memory: _Memory) -> int:
    """Replace the page that was loaded earliest."""
    # A page's load position stays the same even when it is used again.
    return min(range(len(memory.frames)),
               key=lambda slot: memory.loaded_at[memory.frames[slot]])


def _lru_victim(memory: _Memory) -> int:
    """Replace the page whose most recent use is the oldest."""
    # Hits refresh last_used, so this selects the page untouched for longest.
    return min(range(len(memory.frames)),
               key=lambda slot: memory.last_used[memory.frames[slot]])


def _next_use(reference: Sequence[int], page: int, start: int) -> float:
    """Position of the next request for `page` at or after `start`, else infinity."""
    # Searching from the next position avoids counting the request being handled.
    for position in range(start, len(reference)):
        if reference[position] == page:
            return position
    # A page that will never be requested again is safest to remove.
    return math.inf


def _optimal_victim(memory: _Memory) -> int:
    """Replace the page whose next use is furthest away (lowest frame on ties)."""
    victim_slot = 0
    furthest = -1.0
    for slot, page in enumerate(memory.frames):
        next_use = _next_use(memory.reference, page, memory.position + 1)
        # Strict ">" leaves an earlier frame selected when next-use times tie.
        if next_use > furthest:
            furthest = next_use
            victim_slot = slot
    return victim_slot


# --- Simulation engine -------------------------------------------------------

def _first_empty_frame(frames: Sequence[Optional[int]]) -> Optional[int]:
    # Fill frames in order before asking an algorithm to evict a page.
    for slot, page in enumerate(frames):
        if page is None:
            return slot
    return None


def _check_arguments(reference: Sequence[int], num_frames: int) -> None:
    if num_frames < 1:
        raise ValueError("num_frames must be at least 1")
    if len(reference) == 0:
        raise ValueError("reference string must not be empty")


def _simulate(algorithm: str, reference: Sequence[int], num_frames: int,
              choose_victim: VictimRule) -> SimulationResult:
    _check_arguments(reference, num_frames)

    frames: List[Optional[int]] = [None] * num_frames
    # Keep separate timestamps because FIFO cares about arrival, while LRU
    # cares about the latest access. Neither timestamp changes the frame order.
    loaded_at: Dict[int, int] = {}
    last_used: Dict[int, int] = {}
    steps: List[Step] = []

    # Process the requests from left to right, exactly as memory would receive them.
    for position, page in enumerate(reference):
        evicted: Optional[int] = None

        if page in frames:
            # The requested page is already in memory; no page needs to be loaded.
            is_hit = True
        else:
            # The requested page is missing, so memory must load it.
            is_hit = False
            slot = _first_empty_frame(frames)
            if slot is None:
                # Memory is full. Let the selected algorithm choose which frame
                # to clear, then forget the removed page's timestamps.
                memory = _Memory(reference, position, frames, loaded_at, last_used)
                slot = choose_victim(memory)
                evicted = frames[slot]
                loaded_at.pop(evicted, None)
                last_used.pop(evicted, None)
            frames[slot] = page
            # A newly loaded page has a new arrival time for FIFO.
            loaded_at[page] = position

        # Every request counts as a use, including a hit; this is what makes LRU
        # recognize that a recently requested page should stay in memory.
        last_used[page] = position
        # Save a snapshot now, before the next request can change the frames.
        steps.append(Step(position, page, tuple(frames), is_hit, evicted))

    return SimulationResult(algorithm, tuple(reference), num_frames, tuple(steps))


# --- Public API --------------------------------------------------------------

def run_fifo(reference: Sequence[int], num_frames: int) -> SimulationResult:
    return _simulate(FIFO, reference, num_frames, _fifo_victim)


def run_lru(reference: Sequence[int], num_frames: int) -> SimulationResult:
    return _simulate(LRU, reference, num_frames, _lru_victim)


def run_optimal(reference: Sequence[int], num_frames: int) -> SimulationResult:
    return _simulate(OPTIMAL, reference, num_frames, _optimal_victim)


_RUNNERS = {FIFO: run_fifo, LRU: run_lru, OPTIMAL: run_optimal}


def run_algorithm(name: str, reference: Sequence[int], num_frames: int) -> SimulationResult:
    """Run one algorithm by name (FIFO, LRU or OPTIMAL)."""
    try:
        runner = _RUNNERS[name]
    except KeyError:
        raise ValueError(f"Unknown algorithm: {name!r}") from None
    return runner(reference, num_frames)


def run_all(reference: Sequence[int], num_frames: int) -> Dict[str, SimulationResult]:
    """Run every algorithm on the same input, in display order."""
    return {name: run_algorithm(name, reference, num_frames) for name in ALGORITHMS}
