"""S5 site figure: paired mean difference with its interval, per contrast and distribution.

Reads results/real/S5/contrasts.csv only (saved output, no model, no run data).
Writes site/p2_assigned_informed_search/img/fig_s5_contrasts.png.
Run: OMP_NUM_THREADS=1 timeout 300 uv run python tools/site_s5_figure.py
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

import plot_style  # noqa: F401  (sets backend, fonts, grid: the one style module)

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "results/real/S5/contrasts.csv"
OUT_PATH = ROOT / "site/p2_assigned_informed_search/img/fig_s5_contrasts.png"

DISTRIBUTIONS = ["random", "powerlaw", "clustered"]
# (csv contrast name, row label). Top row first. Main family rows, then the report-only pair.
ROWS = [
    ("C1_skip", "C1 skip\nnomap - cpfa"),
    ("C2_map", "C2 map\nqmap - nomap"),
    ("qmap-q1 - qmap", "report-only\nq1 - qmap"),
]
MAIN_COLOR = "#0072b2"    # main family, interval level 0.9917
REPORT_COLOR = "#7a7a7a"  # report-only, level 0.95


def _read() -> dict[tuple[str, str], dict[str, str]]:
    with CSV_PATH.open(newline="") as handle:
        return {(r["contrast"], r["distribution"]): r for r in csv.DictReader(handle)}


def main() -> None:
    table = _read()
    fig, axes = plt.subplots(1, 3, sharex=True, sharey=True, figsize=(10.4, 3.9), layout="constrained")
    for ax, dist in zip(axes, DISTRIBUTIONS):
        for y, (name, _label) in enumerate(reversed(ROWS)):
            row = table[(name, dist)]
            is_main = row["word"] != ""
            low = float(row["ci_low"] if is_main else row["report_ci_low"])
            high = float(row["ci_high"] if is_main else row["report_ci_high"])
            diff = float(row["diff_mean"])
            color = MAIN_COLOR if is_main else REPORT_COLOR
            ax.plot([low, high], [y, y], color=color, linewidth=2.2, solid_capstyle="butt")
            ax.plot([diff], [y], marker="o", markersize=7, color=color,
                    markerfacecolor=color if is_main else "white", markeredgewidth=1.6, linestyle="none")
            note = f"{diff:+.1f}" + (f" {row['word']}" if is_main else "")
            ax.annotate(note, (diff, y), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=8.5,
                        bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.0})
        ax.axvline(0, color="#222222", linewidth=1.0)
        ax.set_title(dist)
        ax.set_yticks(range(len(ROWS)), [label for _n, label in reversed(ROWS)])
        ax.set_ylim(-0.5, len(ROWS) - 0.4)
        ax.set_xlabel("Paired mean difference (items in 720 s)")
        ax.grid(axis="y", visible=False)
    legend = [
        Line2D([], [], color=MAIN_COLOR, marker="o", linewidth=2.2, label="main family (interval level 0.9917)"),
        Line2D([], [], color=REPORT_COLOR, marker="o", markerfacecolor="white", linewidth=2.2,
               label="report-only, no word (interval level 0.95)"),
    ]
    fig.legend(handles=legend, loc="outside upper center", ncol=2, frameon=False)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PATH)
    print(f"wrote {OUT_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
