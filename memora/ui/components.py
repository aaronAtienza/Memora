"""Reusable widgets shared by every page.

Nothing here knows about pages or navigation: a widget draws itself and calls
the callback it was given. Tables and charts are drawn on tkinter canvases,
so no image files are needed.
"""

from __future__ import annotations

import math
import tkinter as tk
from typing import Callable, Optional, Sequence, Tuple

import customtkinter as ctk

from core.models import SimulationResult, Step
from ui.theme import Colors, Fonts, Layout, get_font


# --- Helpers -----------------------------------------------------------------

def ui_scale(widget: tk.Misc) -> float:
    """Display scaling factor (1.0 at 96 DPI). Canvas sizes must be multiplied by it."""
    try:
        return float(widget.winfo_fpixels("1i")) / 96.0
    except tk.TclError:
        return 1.0


def draw_round_rect(canvas: tk.Canvas, x0: float, y0: float, x1: float, y1: float,
                    radius: float, **options) -> int:
    """Draw a rounded rectangle on a canvas and return its item id."""
    r = max(0.0, min(radius, (x1 - x0) / 2, (y1 - y0) / 2))
    points = [
        x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r,
        x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1,
        x0, y1, x0, y1 - r, x0, y0 + r, x0, y0,
    ]
    return canvas.create_polygon(points, smooth=True, **options)


# --- Buttons -----------------------------------------------------------------

class PrimaryButton(ctk.CTkButton):
    """The one filled button on a page: the main next step."""

    def __init__(self, master, text: str, command: Callable[[], None], **kwargs) -> None:
        options = dict(
            text=text, command=command, width=180, height=Layout.CONTROL_HEIGHT,
            corner_radius=Layout.RADIUS_CONTROL, fg_color=Colors.ACCENT,
            hover_color=Colors.ACCENT_HOVER, text_color=Colors.ON_COLOR,
            border_width=1, border_color=Colors.ACCENT_HOVER,
            font=get_font(Fonts.BODY, bold=True),
        )
        options.update(kwargs)
        super().__init__(master, **options)


class SecondaryButton(ctk.CTkButton):
    """Understated outlined action; the filled accent stays reserved for primary actions."""

    def __init__(self, master, text: str, command: Callable[[], None], **kwargs) -> None:
        options = dict(
            text=text, command=command, width=180, height=Layout.CONTROL_HEIGHT,
            corner_radius=Layout.RADIUS_CONTROL, fg_color="transparent",
            border_width=1, border_color=Colors.BORDER, text_color=Colors.TEXT_PRIMARY,
            hover_color=Colors.SURFACE_HOVER, font=get_font(Fonts.BODY, bold=True),
        )
        options.update(kwargs)
        super().__init__(master, **options)


class GhostButton(ctk.CTkButton):
    """Borderless button for low-priority actions such as Back."""

    def __init__(self, master, text: str, command: Callable[[], None], **kwargs) -> None:
        options = dict(
            text=text, command=command, width=120, height=Layout.CONTROL_HEIGHT,
            corner_radius=Layout.RADIUS_CONTROL, fg_color="transparent",
            text_color=Colors.TEXT_SECONDARY, hover_color=Colors.SURFACE_HOVER,
            font=get_font(Fonts.BODY, bold=True),
        )
        options.update(kwargs)
        super().__init__(master, **options)


class StepButton(SecondaryButton):
    """Compact outlined button used by the step-through controls."""

    def __init__(self, master, text: str, command: Callable[[], None], **kwargs) -> None:
        options = dict(width=84, height=32, font=get_font(13, bold=True),
                       border_color=Colors.BORDER, text_color=Colors.TEXT_PRIMARY)
        options.update(kwargs)
        super().__init__(master, text, command, **options)


# --- Inputs and messages -----------------------------------------------------

class StyledEntry(ctk.CTkEntry):
    def __init__(self, master, placeholder: str = "", width: int = 400, **kwargs) -> None:
        options = dict(
            width=width, height=Layout.CONTROL_HEIGHT, corner_radius=Layout.RADIUS_CONTROL,
            border_width=1, border_color=Colors.BORDER, fg_color=Colors.SURFACE_RAISED,
            text_color=Colors.TEXT_PRIMARY, placeholder_text=placeholder,
            placeholder_text_color=Colors.TEXT_MUTED, font=get_font(Fonts.BODY),
        )
        options.update(kwargs)
        super().__init__(master, **options)


class InlineMessage(ctk.CTkLabel):
    """A one-line message (usually an error) that reserves its space when empty."""

    def __init__(self, master, color: str = Colors.FAULT, wraplength: int = 680) -> None:
        super().__init__(master, text="", text_color=color, font=get_font(Fonts.CAPTION),
                         anchor="w", justify="left", wraplength=wraplength, height=22)

    def show(self, text: str) -> None:
        self.configure(text=text)

    def clear(self) -> None:
        self.configure(text="")


class PageHeader(ctk.CTkFrame):
    """Heading plus an optional subtitle, left aligned."""

    def __init__(self, master, title: str, subtitle: str = "") -> None:
        super().__init__(master, fg_color="transparent")
        ctk.CTkLabel(self, text=title, font=get_font(Fonts.HEADING, bold=True),
                     text_color=Colors.TEXT_PRIMARY, anchor="w").pack(anchor="w")
        if subtitle:
            ctk.CTkLabel(self, text=subtitle, font=get_font(Fonts.BODY),
                         text_color=Colors.TEXT_SECONDARY, anchor="w").pack(anchor="w", pady=(2, 0))


# --- Small display pieces ----------------------------------------------------

class LogoMark(ctk.CTkFrame):
    """The Memora logo: a rounded square with an M. Built from widgets, not an image."""

    def __init__(self, master, size: int = 72) -> None:
        super().__init__(master, width=size, height=size, corner_radius=18,
                         fg_color=Colors.ACCENT, border_width=1,
                         border_color=Colors.ACCENT_HOVER)
        self.pack_propagate(False)
        ctk.CTkLabel(self, text="M", font=get_font(36, bold=True),
                     text_color=Colors.ON_COLOR).place(relx=0.5, rely=0.5, anchor="center")


class Chip(ctk.CTkFrame):
    """A small colored label, used for legends."""

    def __init__(self, master, text: str, fill: str, text_color: str = Colors.ON_COLOR,
                 border_color: Optional[str] = None) -> None:
        super().__init__(master, fg_color=fill, corner_radius=6,
                         border_width=2 if border_color else 0,
                         border_color=border_color or fill)
        ctk.CTkLabel(self, text=text, font=get_font(Fonts.CAPTION, bold=True),
                     text_color=text_color).pack(padx=10, pady=3)


class MetricCard(ctk.CTkFrame):
    """A big number with a caption underneath."""

    def __init__(self, master, caption: str, value_color: str = Colors.TEXT_PRIMARY) -> None:
        super().__init__(master, fg_color=Colors.SURFACE, corner_radius=Layout.RADIUS_CARD,
                         border_width=1, border_color=Colors.BORDER)
        self._value = ctk.CTkLabel(self, text="-", font=get_font(24, bold=True),
                                   text_color=value_color)
        self._value.pack(pady=(10, 0))
        self._caption = ctk.CTkLabel(self, text=caption, font=get_font(Fonts.CAPTION),
                                     text_color=Colors.TEXT_SECONDARY)
        self._caption.pack(pady=(0, 10))

    def set(self, value: str, caption: Optional[str] = None) -> None:
        # Long values (e.g. 7 frames) get a smaller font so they stay inside the card.
        size = 24 if len(value) <= 10 else 18 if len(value) <= 16 else 14
        self._value.configure(text=value, font=get_font(size, bold=True))
        if caption is not None:
            self._caption.configure(text=caption)


class AlgorithmCard(ctk.CTkFrame):
    """A clickable card with hover and pressed states."""

    def __init__(self, master, title: str, description: str, badge_text: str,
                 badge_color: str, command: Callable[[], None],
                 width: int = 230, height: int = 200) -> None:
        super().__init__(master, width=width, height=height, corner_radius=Layout.RADIUS_CARD,
                         fg_color=Colors.SURFACE, border_width=1, border_color=Colors.BORDER)
        self.pack_propagate(False)
        self._command = command

        badge = ctk.CTkFrame(self, width=52, height=52, corner_radius=12, fg_color=badge_color)
        badge.pack(pady=(26, 12))
        badge.pack_propagate(False)
        ctk.CTkLabel(badge, text=badge_text, font=get_font(18, bold=True),
                     text_color=Colors.ON_COLOR).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(self, text=title, font=get_font(Fonts.SUBHEADING, bold=True),
                     text_color=Colors.TEXT_PRIMARY).pack()
        ctk.CTkLabel(self, text=description, font=get_font(Fonts.CAPTION),
                     text_color=Colors.TEXT_SECONDARY, wraplength=width - 40,
                     justify="center").pack(pady=(6, 0), padx=16)

        self._bind_recursive(self)

    def _bind_recursive(self, widget: tk.Misc) -> None:
        widget.bind("<Enter>", self._on_enter, add="+")
        widget.bind("<Leave>", self._on_leave, add="+")
        widget.bind("<ButtonPress-1>", self._on_press, add="+")
        widget.bind("<ButtonRelease-1>", self._on_release, add="+")
        try:
            widget.configure(cursor="hand2")
        except (tk.TclError, ValueError):
            pass
        for child in widget.winfo_children():
            self._bind_recursive(child)

    def _pointer_inside(self) -> bool:
        try:
            x, y = self.winfo_pointerxy()
            widget = self.winfo_containing(x, y)
        except (tk.TclError, KeyError):
            return False
        while widget is not None:
            if widget is self:
                return True
            widget = getattr(widget, "master", None)
        return False

    def _on_enter(self, _event=None) -> None:
        self.configure(fg_color=Colors.SURFACE_HOVER, border_color=Colors.ACCENT)

    def _on_leave(self, _event=None) -> None:
        if not self._pointer_inside():
            self.configure(fg_color=Colors.SURFACE, border_color=Colors.BORDER, border_width=1)

    def _on_press(self, _event=None) -> None:
        self.configure(border_width=2)

    def _on_release(self, _event=None) -> None:
        self.configure(border_width=1)
        if self._pointer_inside():
            self._command()


# --- Trace table -------------------------------------------------------------

class TraceTable(ctk.CTkFrame):
    """Frame-by-frame trace of one algorithm.

    Row labels stay pinned on the left; the columns scroll horizontally when the
    reference string is long. Rows: Reference, one row per frame, Hit / Fault,
    Evicted. A frame cell with an accent outline marks the page that was just loaded.
    """

    LABEL_WIDTH = 92
    CELL_WIDTH = 36
    CELL_HEIGHT = 28
    GAP = 2

    def __init__(self, master) -> None:
        super().__init__(master, fg_color="transparent")
        self._scale = ui_scale(self)
        self._content_width = 0
        self.grid_columnconfigure(1, weight=1)

        self._label_canvas = tk.Canvas(
            self, bg=Colors.BACKGROUND, highlightthickness=0, borderwidth=0,
            width=self._px(self.LABEL_WIDTH), height=1)
        self._grid_canvas = tk.Canvas(
            self, bg=Colors.BACKGROUND, highlightthickness=0, borderwidth=0, height=1,
            xscrollincrement=self._px(self.CELL_WIDTH + self.GAP))
        self._scrollbar = ctk.CTkScrollbar(
            self, orientation="horizontal", command=self._grid_canvas.xview, height=12,
            fg_color=Colors.BACKGROUND, button_color=Colors.BORDER,
            button_hover_color=Colors.TEXT_MUTED)
        self._grid_canvas.configure(xscrollcommand=self._scrollbar.set)

        self._label_canvas.grid(row=0, column=0, sticky="n")
        self._grid_canvas.grid(row=0, column=1, sticky="ew")
        self._scrollbar.grid(row=1, column=1, sticky="ew", pady=(4, 0))

        self._grid_canvas.bind("<Configure>", lambda _e: self._update_scrollbar())
        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self._grid_canvas.bind(sequence, self._on_mousewheel)

    # -- geometry helpers --
    def _px(self, value: float) -> int:
        return int(round(value * self._scale))

    def _font(self, size: int, bold: bool = False, mono: bool = True) -> Tuple[str, int, str]:
        family = Fonts.MONO if mono else Fonts.FAMILY
        return (family, -self._px(size), "bold" if bold else "normal")

    @property
    def _column_width(self) -> int:
        return self._px(self.CELL_WIDTH + self.GAP)

    @property
    def _row_height(self) -> int:
        return self._px(self.CELL_HEIGHT + self.GAP)

    # -- public API --
    def render(self, result: SimulationResult, visible: Optional[int] = None,
               highlight: Optional[int] = None) -> None:
        """Draw the first `visible` steps. `highlight` is the 0-based column to outline."""
        visible = result.total if visible is None else max(0, min(visible, result.total))
        labels = self._row_labels(result.num_frames)
        height = self._row_height * len(labels)
        self._content_width = self._column_width * result.total

        for canvas in (self._label_canvas, self._grid_canvas):
            canvas.delete("all")
            canvas.configure(height=height)
        self._grid_canvas.configure(scrollregion=(0, 0, self._content_width, height))

        self._draw_labels(labels)
        previous: Tuple[Optional[int], ...] = (None,) * result.num_frames
        for column, step in enumerate(result.steps[:visible]):
            self._draw_column(column, step, previous, result.num_frames)
            previous = step.frames

        if highlight is not None and 0 <= highlight < visible:
            self._draw_highlight(highlight, len(labels))
            self._scroll_to(highlight)
        else:
            self._grid_canvas.xview_moveto(0)
        self._update_scrollbar()

    # -- drawing --
    @staticmethod
    def _row_labels(num_frames: int) -> list:
        return (["Reference"] + [f"Frame {n}" for n in range(1, num_frames + 1)]
                + ["Hit / Fault", "Evicted"])

    def _draw_labels(self, labels: Sequence[str]) -> None:
        for row, text in enumerate(labels):
            y = row * self._row_height + self._px(self.CELL_HEIGHT) / 2
            self._label_canvas.create_text(
                self._px(self.LABEL_WIDTH - 10), y, text=text, anchor="e",
                fill=Colors.TEXT_SECONDARY, font=self._font(12, mono=False))

    def _draw_cell(self, column: int, row: int, text: str, fill: str, text_color: str,
                   outline: str = Colors.BORDER, outline_width: int = 1,
                   bold: bool = False) -> None:
        x0 = column * self._column_width
        y0 = row * self._row_height
        x1 = x0 + self._px(self.CELL_WIDTH)
        y1 = y0 + self._px(self.CELL_HEIGHT)
        draw_round_rect(self._grid_canvas, x0, y0, x1, y1, self._px(6), fill=fill,
                        outline=outline, width=outline_width)
        if text:
            self._grid_canvas.create_text((x0 + x1) / 2, (y0 + y1) / 2, text=text,
                                          fill=text_color, font=self._font(Fonts.CELL, bold))

    def _draw_column(self, column: int, step: Step,
                     previous: Tuple[Optional[int], ...], num_frames: int) -> None:
        self._draw_cell(column, 0, str(step.page), Colors.SURFACE_HOVER,
                        Colors.TEXT_PRIMARY, bold=True)
        for slot in range(num_frames):
            page = step.frames[slot]
            loaded_now = page is not None and page != previous[slot]
            self._draw_cell(
                column, slot + 1, "" if page is None else str(page), Colors.SURFACE,
                Colors.TEXT_PRIMARY,
                outline=Colors.ACCENT if loaded_now else Colors.BORDER,
                outline_width=2 if loaded_now else 1)
        if step.is_hit:
            self._draw_cell(column, num_frames + 1, "H", Colors.HIT, Colors.ON_COLOR,
                            outline=Colors.HIT, bold=True)
        else:
            self._draw_cell(column, num_frames + 1, "F", Colors.FAULT, Colors.ON_COLOR,
                            outline=Colors.FAULT, bold=True)
        if step.evicted is not None:
            self._draw_cell(column, num_frames + 2, str(step.evicted), Colors.EVICTED,
                            Colors.ON_COLOR, outline=Colors.EVICTED, bold=True)
        else:
            self._draw_cell(column, num_frames + 2, "", Colors.SURFACE, Colors.TEXT_MUTED)

    def _draw_highlight(self, column: int, rows: int) -> None:
        pad = self._px(2)
        x0 = column * self._column_width - pad
        x1 = x0 + self._px(self.CELL_WIDTH) + 2 * pad
        y1 = rows * self._row_height - self._px(self.GAP) + pad
        draw_round_rect(self._grid_canvas, x0, -pad + 1, x1, y1, self._px(8),
                        fill="", outline=Colors.ACCENT, width=2)

    # -- scrolling --
    def _scroll_to(self, column: int) -> None:
        self._grid_canvas.update_idletasks()
        view_width = self._grid_canvas.winfo_width()
        if self._content_width <= 0 or view_width <= 1:
            return
        view_left = self._grid_canvas.xview()[0] * self._content_width
        column_left = column * self._column_width
        column_right = column_left + self._column_width
        if column_right > view_left + view_width:
            new_left = column_right - view_width
        elif column_left < view_left:
            new_left = column_left
        else:
            return
        self._grid_canvas.xview_moveto(max(0, new_left) / self._content_width)

    def _update_scrollbar(self) -> None:
        if self._content_width > self._grid_canvas.winfo_width():
            self._scrollbar.grid()
        else:
            self._scrollbar.grid_remove()

    def _on_mousewheel(self, event) -> None:
        if getattr(event, "num", None) == 4:
            direction = -1
        elif getattr(event, "num", None) == 5:
            direction = 1
        else:
            direction = -1 if event.delta > 0 else 1
        self._grid_canvas.xview_scroll(direction * 2, "units")


# --- Bar chart ---------------------------------------------------------------

class BarChart(tk.Canvas):
    """Simple vertical bar chart drawn on a canvas (no matplotlib needed)."""

    def __init__(self, master, width: int = 500, height: int = 250) -> None:
        self._scale = ui_scale(master)
        self._width_px = int(width * self._scale)
        self._height_px = int(height * self._scale)
        super().__init__(master, width=self._width_px, height=self._height_px, bg=Colors.SURFACE,
                         highlightthickness=1, highlightbackground=Colors.BORDER, borderwidth=0)

    def _px(self, value: float) -> int:
        return int(round(value * self._scale))

    def _font(self, size: int, bold: bool = False) -> Tuple[str, int, str]:
        return (Fonts.FAMILY, -self._px(size), "bold" if bold else "normal")

    def render(self, bars: Sequence[Tuple[str, int, str]], title: str) -> None:
        """Draw bars given as (label, value, color) tuples."""
        self.delete("all")
        left, right, top, bottom = self._px(46), self._px(20), self._px(44), self._px(34)
        plot_w = self._width_px - left - right
        plot_h = self._height_px - top - bottom
        peak = max([value for _label, value, _color in bars] + [1])
        tick_step = max(1, math.ceil(peak / 4))
        top_value = tick_step * math.ceil(peak / tick_step)

        self.create_text(self._px(16), self._px(18), text=title, anchor="w",
                         fill=Colors.TEXT_PRIMARY, font=self._font(13, bold=True))

        for tick in range(0, top_value + 1, tick_step):
            y = top + plot_h - plot_h * tick / top_value
            self.create_line(left, y, left + plot_w, y, fill=Colors.BORDER)
            self.create_text(left - self._px(8), y, text=str(tick), anchor="e",
                             fill=Colors.TEXT_MUTED, font=self._font(11))

        slot = plot_w / max(1, len(bars))
        bar_width = min(self._px(86), slot * 0.5)
        for index, (label, value, color) in enumerate(bars):
            center = left + slot * (index + 0.5)
            bar_top = top + plot_h - plot_h * value / top_value
            if value > 0:
                draw_round_rect(self, center - bar_width / 2, bar_top, center + bar_width / 2,
                                top + plot_h, self._px(6), fill=color, outline=color)
            self.create_text(center, bar_top - self._px(12), text=str(value),
                             fill=Colors.TEXT_PRIMARY, font=self._font(14, bold=True))
            self.create_text(center, top + plot_h + self._px(16), text=label,
                             fill=Colors.TEXT_SECONDARY, font=self._font(12, bold=True))
