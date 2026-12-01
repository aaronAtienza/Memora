"""Turns the raw text typed by the user into validated numbers.

Every error message is written for the user and can be shown as-is.
"""

from __future__ import annotations

import re
from typing import Tuple

from core.constants import (
    MAX_FRAMES, MAX_PAGE_NUMBER, MAX_REFERENCES, MIN_FRAMES, MIN_PAGE_NUMBER,
)


class InputValidationError(ValueError):
    """Raised with a message that is safe to show directly to the user."""


_WHOLE_NUMBER = re.compile(r"-?[0-9]+")
_SEPARATORS = re.compile(r"[,\s]+")


def parse_reference_string(raw: str) -> Tuple[int, ...]:
    """Parse "7, 0 1,2" style text into a tuple of page numbers."""
    tokens = [token for token in _SEPARATORS.split(raw.strip()) if token]
    if not tokens:
        raise InputValidationError("Enter a page reference string, like 7, 0, 1, 2, 0, 3.")

    pages = []
    for token in tokens:
        if not _WHOLE_NUMBER.fullmatch(token):
            raise InputValidationError(
                f'"{token}" isn\'t a page number. Use whole numbers separated by commas or spaces.'
            )
        value = int(token)
        if value < MIN_PAGE_NUMBER:
            raise InputValidationError(f"Page numbers can't be negative (found {value}).")
        if value > MAX_PAGE_NUMBER:
            raise InputValidationError(
                f"Page numbers can't be higher than {MAX_PAGE_NUMBER} (found {value})."
            )
        pages.append(value)

    if len(pages) > MAX_REFERENCES:
        raise InputValidationError(
            f"Use at most {MAX_REFERENCES} page references (you entered {len(pages)})."
        )
    return tuple(pages)


def parse_frame_count(raw: str) -> int:
    """Parse the number of frames."""
    text = raw.strip()
    if not text:
        raise InputValidationError("Enter the number of frames.")
    if not _WHOLE_NUMBER.fullmatch(text):
        raise InputValidationError(
            f"Frames must be a whole number from {MIN_FRAMES} to {MAX_FRAMES}."
        )
    value = int(text)
    if value < MIN_FRAMES:
        raise InputValidationError(f"Use at least {MIN_FRAMES} frame.")
    if value > MAX_FRAMES:
        raise InputValidationError(
            f"Use at most {MAX_FRAMES} frames so the trace table fits on screen."
        )
    return value


def validate_input(raw_reference: str, raw_frames: str) -> Tuple[Tuple[int, ...], int]:
    """Validate both fields. The reference string is checked first."""
    return parse_reference_string(raw_reference), parse_frame_count(raw_frames)
