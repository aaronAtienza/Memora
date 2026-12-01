"""Page 4 - Results: layout only.

Two views share the same area: one algorithm's trace (table, step controls,
metrics) or the Summary (bar chart and comparison table). The tab bar switches
between them.
"""

from __future__ import annotations

from typing import Dict, List, Optional

import customtkinter as ctk

from core.constants import ALGORITHMS, SUMMARY_VIEW
from core.formatting import format_frames, format_percent
from core.models import SimulationResult
from core.summary import Metrics, SummaryRow
from pages.BasePageUI import BasePageUI
from ui.components import (
    BarChart, GhostButton, MetricCard, PrimaryButton, StepButton, TraceTable,
)
from ui.theme import Colors, Fonts, Layout, algorithm_color, get_font

SUMMARY_HEADERS = ("Algorithm", "Hits", "Faults", "Hit %", "Fault %")


class Page4UI(BasePageUI):
    def build(self) -> None:
        # Segmented tabs preserve a clear page hierarchy and feel lighter than a
        # separate navigation panel.
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(header, text="Results", font=get_font(Fonts.HEADING, bold=True),
                     text_color=Colors.TEXT_PRIMARY).grid(row=0, column=0, sticky="w")
        self._input_label = ctk.CTkLabel(header, text="", font=get_font(Fonts.CAPTION),
                                         text_color=Colors.TEXT_SECONDARY, anchor="e",
                                         justify="right", wraplength=640)
        self._input_label.grid(row=0, column=1, sticky="e")

        self.tabs = ctk.CTkSegmentedButton(
            self, values=list(ALGORITHMS) + [SUMMARY_VIEW], command=self.controller.on_view_changed,
            height=34, corner_radius=Layout.RADIUS_CONTROL, font=get_font(13, bold=True),
            fg_color=Colors.SURFACE, selected_color=Colors.ACCENT_DEEP,
            selected_hover_color=Colors.ACCENT_DEEP_HOVER, unselected_color=Colors.SURFACE,
            unselected_hover_color=Colors.SURFACE_HOVER, text_color=Colors.TEXT_PRIMARY)
        self.tabs.grid(row=1, column=0, sticky="w", pady=(10, 12))

        self._content = ctk.CTkFrame(self, fg_color="transparent")
        self._content.grid(row=2, column=0, sticky="nsew")
        self._content.grid_columnconfigure(0, weight=1)
        self._content.grid_rowconfigure(0, weight=1)
        self.algorithm_view = self._build_algorithm_view(self._content)
        self.summary_view = self._build_summary_view(self._content)

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=3, column=0, sticky="ew", pady=(8, 0))
        GhostButton(footer, "Back to algorithms", self.controller.on_back,
                    width=170).pack(side="left")
        PrimaryButton(footer, "New simulation", self.controller.on_new_simulation,
                      width=170).pack(side="right")

    # -- algorithm view --
    def _build_algorithm_view(self, parent) -> ctk.CTkFrame:
        view = ctk.CTkFrame(parent, fg_color="transparent")
        view.grid_columnconfigure(0, weight=1)

        self._rule_label = ctk.CTkLabel(view, text="", font=get_font(Fonts.BODY),
                                        text_color=Colors.TEXT_SECONDARY, anchor="w")
        self._rule_label.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.table = TraceTable(view)
        self.table.grid(row=1, column=0, sticky="ew")

        controls = ctk.CTkFrame(view, fg_color="transparent")
        controls.grid(row=2, column=0, sticky="ew", pady=(10, 10))
        StepButton(controls, "Restart", self.controller.on_restart).pack(side="left", padx=(0, 8))
        StepButton(controls, "Prev", self.controller.on_prev).pack(side="left", padx=(0, 8))
        StepButton(controls, "Next", self.controller.on_next).pack(side="left", padx=(0, 8))
        self._play_button = StepButton(controls, "Play", self.controller.on_play_toggle)
        self._play_button.pack(side="left", padx=(0, 8))
        StepButton(controls, "Show all", self.controller.on_show_all).pack(side="left")
        self._step_label = ctk.CTkLabel(controls, text="", font=get_font(Fonts.CAPTION),
                                        text_color=Colors.TEXT_SECONDARY)
        self._step_label.pack(side="right")

        metrics = ctk.CTkFrame(view, fg_color="transparent")
        metrics.grid(row=3, column=0, sticky="ew")
        metrics.grid_columnconfigure(tuple(range(5)), weight=1, uniform="metrics")
        self._metrics: Dict[str, MetricCard] = {
            "hits": MetricCard(metrics, "Hits", Colors.HIT),
            "faults": MetricCard(metrics, "Faults", Colors.FAULT),
            "hit_percent": MetricCard(metrics, "Hit rate"),
            "fault_percent": MetricCard(metrics, "Fault rate"),
            "frames": MetricCard(metrics, "Final frames"),
        }
        for column, card in enumerate(self._metrics.values()):
            card.grid(row=0, column=column, sticky="ew", padx=4)
        return view

    # -- summary view --
    def _build_summary_view(self, parent) -> ctk.CTkFrame:
        view = ctk.CTkFrame(parent, fg_color="transparent")
        view.grid_columnconfigure(1, weight=1)

        self.chart = BarChart(view, width=500, height=380)
        self.chart.grid(row=0, column=0, sticky="nw", padx=(0, 24))

        right = ctk.CTkFrame(view, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)

        self._best_label = ctk.CTkLabel(right, text="", font=get_font(Fonts.SUBHEADING, bold=True),
                                        text_color=Colors.ACCENT, anchor="w", justify="left",
                                        wraplength=460)
        self._best_label.grid(row=0, column=0, sticky="w", pady=(0, 12))

        table = ctk.CTkFrame(right, fg_color=Colors.SURFACE, corner_radius=Layout.RADIUS_CARD,
                             border_width=1, border_color=Colors.BORDER)
        table.grid(row=1, column=0, sticky="ew")
        table.grid_columnconfigure(tuple(range(len(SUMMARY_HEADERS))), weight=1, uniform="cols")
        for column, text in enumerate(SUMMARY_HEADERS):
            ctk.CTkLabel(table, text=text, font=get_font(Fonts.CAPTION, bold=True),
                         text_color=Colors.TEXT_MUTED).grid(
                row=0, column=column, padx=8, pady=(10, 4), sticky="w" if column == 0 else "e")
        self._summary_cells: Dict[str, List[ctk.CTkLabel]] = {}
        for row, name in enumerate(ALGORITHMS, start=1):
            cells = []
            for column in range(len(SUMMARY_HEADERS)):
                label = ctk.CTkLabel(table, text="", font=get_font(Fonts.BODY),
                                     text_color=Colors.TEXT_SECONDARY)
                label.grid(row=row, column=column, padx=8, pady=6 if row < len(ALGORITHMS) else (6, 12),
                           sticky="w" if column == 0 else "e")
                cells.append(label)
            self._summary_cells[name] = cells

        ctk.CTkLabel(right, text=("Optimal needs to know the future, so real systems can't use it. "
                                  "It is the benchmark the other two are measured against."),
                     font=get_font(Fonts.CAPTION), text_color=Colors.TEXT_SECONDARY, anchor="w",
                     justify="left", wraplength=460).grid(row=2, column=0, sticky="w", pady=(12, 0))
        return view

    # -- public methods used by Page4Function --
    def set_input_summary(self, text: str) -> None:
        self._input_label.configure(text=text)

    def show_view(self, view: str) -> None:
        self.tabs.set(view)
        if view == SUMMARY_VIEW:
            self.algorithm_view.grid_remove()
            self.summary_view.grid(row=0, column=0, sticky="nsew")
        else:
            self.summary_view.grid_remove()
            self.algorithm_view.grid(row=0, column=0, sticky="new")

    def render_algorithm(self, result: SimulationResult, visible: int, highlight: Optional[int],
                         metrics: Metrics, rule_text: str, step_text: str,
                         frames_caption: str) -> None:
        self._rule_label.configure(text=f"{result.algorithm}: {rule_text}")
        self.table.render(result, visible, highlight)
        self._step_label.configure(text=step_text)
        self._metrics["hits"].set(str(metrics.hits))
        self._metrics["faults"].set(str(metrics.faults))
        self._metrics["hit_percent"].set(format_percent(metrics.hit_percent))
        self._metrics["fault_percent"].set(format_percent(metrics.fault_percent))
        self._metrics["frames"].set(format_frames(metrics.frames), frames_caption)

    def set_play_label(self, text: str) -> None:
        self._play_button.configure(text=text)

    def render_summary(self, rows: List[SummaryRow], best_names: List[str], best_text: str) -> None:
        self._best_label.configure(text=best_text)
        for row in rows:
            is_best = row.algorithm in best_names
            color = Colors.TEXT_PRIMARY if is_best else Colors.TEXT_SECONDARY
            font = get_font(Fonts.BODY, bold=is_best)
            values = (row.algorithm, str(row.hits), str(row.faults),
                      format_percent(row.hit_percent), format_percent(row.fault_percent))
            for column, (label, text) in enumerate(zip(self._summary_cells[row.algorithm], values)):
                label.configure(text=text, font=font,
                                text_color=algorithm_color(row.algorithm) if column == 0 else color)
        bars = [(row.algorithm, row.faults, algorithm_color(row.algorithm)) for row in rows]
        self.chart.render(bars, "Page faults (lower is better)")
