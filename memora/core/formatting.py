"""Small helpers that turn numbers and tuples into display text."""

from __future__ import annotations

from typing import Optional, Sequence


def format_percent(value: float) -> str:
    return f"{value:.1f}%"


def format_frames(frames: Sequence[Optional[int]]) -> str:
    """Frames as "4 | 3 | -", where "-" marks an empty frame."""
    if not frames:
        return "-"
    return " | ".join("-" if page is None else str(page) for page in frames)


def format_input_summary(reference: Sequence[int], num_frames: int) -> str:
    return f"Reference: {' '.join(str(page) for page in reference)}   |   Frames: {num_frames}"
