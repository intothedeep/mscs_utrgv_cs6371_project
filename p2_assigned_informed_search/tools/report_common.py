"""Shared pieces of report.py and report_stages.py: Stage, Paths and small helpers. No number is computed here."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib.pyplot as plt

import make_mock_runs
import schema as S
from plot_style import SERIES_COLOR, title_of

__all__ = ["PROJECT", "THEME", "EVAL_SET", "MOCK_SUFFIX", "Stage", "Paths", "skipped", "rel", "num",
           "expected_runs", "bar_figure"]

PROJECT = Path(__file__).resolve().parent.parent
THEME = PROJECT.parents[1] / ".claude" / "skills" / "html-theme" / "theme.css"
EVAL_SET = "S3"
MOCK_SUFFIX = "_MOCK"


@dataclass
class Stage:
    key: str
    title: str
    what: str
    why: str
    kind: str = S.KIND_MOCK      # kind of the data the stage shows (D-038): mock or real
    status: str = "ran"          # ran or skipped
    reason: str = ""
    input: str = ""
    output: str = ""
    result: list[str] = field(default_factory=list)
    note: str = ""               # one line: what was good or bad in the output
    table: tuple[list[str], list[list[str]], str] | None = None   # header, rows, caption
    figure: tuple[str, str] | None = None                          # path from the page, caption
    more_figures: list[tuple[str, str]] = field(default_factory=list)   # further saved figures, same form


@dataclass
class Paths:
    phase: str
    kind: str
    suffix: str

    @property
    def is_mock(self) -> bool:
        return self.kind == S.KIND_MOCK

    @property
    def runs(self) -> Path:
        return PROJECT / self.kind / "runs"

    @property
    def results(self) -> Path:
        return PROJECT / "results" / self.kind

    @property
    def out(self) -> Path:
        return self.results / self.phase

    def eval_file(self, stem: str, ext: str) -> Path:
        return self.results / EVAL_SET / f"{stem}{self.suffix}.{ext}"


def skipped(key: str, title: str, what: str, why: str, reason: str, kind: str = S.KIND_MOCK) -> Stage:
    return Stage(key, title, what, why, kind=kind, status="skipped", reason=reason)


def rel(path: Path) -> str:
    return str(path.relative_to(PROJECT))


def num(row: dict[str, str], column: str, spec: str) -> str:
    """One saved cell formatted. An empty cell (no S1 runs for the noise line) shows n/a."""
    return format(float(row[column]), spec) if row[column] != "" else "n/a"


def expected_runs(sets: set[str]) -> dict[tuple[str, str], int]:
    """Runs per (set, arm) that the mock generator's cell lists fix, for the sets that exist."""
    return {(s, arm): n for s in sorted(sets) if s in make_mock_runs.MOCK_SETS
            for arm, n in Counter(a for a, _, _ in make_mock_runs.mock_cells(s)).items()}


def bar_figure(labels: list[str], values: list[float], ylabel: str, title: str, path: Path,
               is_mock: bool, log: bool = False) -> None:
    """Horizontal bars: a long label such as `S2 qmap-s2c90` reads whole and never meets its neighbor."""
    fig, ax = plt.subplots(figsize=(7, max(2.4, 0.38 * len(labels) + 1.4)), layout="constrained")
    bars = ax.barh(labels, values, color=SERIES_COLOR, edgecolor="black", linewidth=0.4)
    for b, v in zip(bars, values):
        ax.text(v, b.get_y() + b.get_height() / 2, f" {v:g}", ha="left", va="center", fontsize=8)
    ax.invert_yaxis()   # first label on top, the order of the table
    if log:   # bars that differ by orders of magnitude stay visible (M3 gate N6)
        ax.set_xscale("log")
        ax.set_xlim(min(v for v in values if v > 0) * 0.5, max(values + [1]) * 3)
    else:
        ax.set_xlim(0, max(values + [1]) * 1.18)
    ax.set_xlabel(ylabel)
    ax.set_title(title_of(title, is_mock))
    fig.savefig(path)
    plt.close(fig)
