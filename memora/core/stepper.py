"""Tracks how many steps of a trace are visible during step-through mode."""

from __future__ import annotations


class Stepper:
    """Keeps `visible` between 1 and `total` (or 0 when there are no steps)."""

    def __init__(self, total: int) -> None:
        self.total = max(0, total)
        self.visible = self.total

    @property
    def at_start(self) -> bool:
        return self.visible <= 1

    @property
    def at_end(self) -> bool:
        return self.visible >= self.total

    def show_all(self) -> None:
        self.visible = self.total

    def restart(self) -> None:
        self.visible = 1 if self.total else 0

    def next(self) -> bool:
        """Reveal one more step. Returns False when already at the end."""
        if self.at_end:
            return False
        self.visible += 1
        return True

    def prev(self) -> bool:
        """Hide the latest step. Returns False when already at the start."""
        if self.at_start:
            return False
        self.visible -= 1
        return True
