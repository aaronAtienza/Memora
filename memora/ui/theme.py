"""Design tokens for Memora: colors, fonts and layout sizes.

Every page reads its look from here, so changing a color or a size in this one
file changes the whole app. No images are used anywhere in the project.
"""

from __future__ import annotations

from typing import Dict, Tuple

import customtkinter as ctk

from core.constants import COMPARE_ALL, FIFO, LRU, OPTIMAL


class Colors:
    # Premium deep-navy palette shared by every page.
    BACKGROUND = "#080B14"
    BACKGROUND_BLUE = "#0E1528"
    SURFACE = "#111827"
    SURFACE_HOVER = "#1B2540"
    SURFACE_RAISED = "#151D31"
    BORDER = "#283653"
    BORDER_SOFT = "#202C48"

    TEXT_PRIMARY = "#F2F4FA"
    TEXT_SECONDARY = "#AAB4CC"
    TEXT_MUTED = "#7885A4"

    ACCENT = "#8B98FF"
    ACCENT_HOVER = "#AAB2FF"
    ACCENT_DEEP = "#5E6DDC"
    ACCENT_DEEP_HOVER = "#7180EC"

    HIT = "#2ECC8F"                  # green means HIT, nothing else
    FAULT = "#FF5C6C"                # red means FAULT, nothing else
    EVICTED = "#FFB84D"

    ON_COLOR = "#0F1220"             # dark text on bright fills

    ALGORITHM: Dict[str, str] = {
        FIFO: "#8291FF",
        LRU: "#C19AFF",
        OPTIMAL: "#63C9F2",
        COMPARE_ALL: "#AAB4CC",
    }


class Fonts:
    FAMILY = "Segoe UI"
    MONO = "Consolas"

    DISPLAY = 40
    HEADING = 28
    SUBHEADING = 20
    BODY = 14
    CAPTION = 12
    CELL = 13


class Layout:
    WINDOW_WIDTH = 1800
    WINDOW_HEIGHT = 1000
    MARGIN_X = 32
    MARGIN_Y = 20
    GAP = 18
    RADIUS_CARD = 14
    RADIUS_CONTROL = 9
    CONTROL_HEIGHT = 40


def algorithm_color(name: str) -> str:
    return Colors.ALGORITHM.get(name, Colors.ACCENT)


_FONT_CACHE: Dict[Tuple[int, bool, bool], ctk.CTkFont] = {}


def get_font(size: int, bold: bool = False, mono: bool = False) -> ctk.CTkFont:
    """Return a cached font. Must be called after the app window exists."""
    key = (size, bold, mono)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ctk.CTkFont(
            family=Fonts.MONO if mono else Fonts.FAMILY,
            size=size,
            weight="bold" if bold else "normal",
        )
    return _FONT_CACHE[key]


def reset_font_cache() -> None:
    """Forget cached fonts (they belong to one window; call when a new one starts)."""
    _FONT_CACHE.clear()
