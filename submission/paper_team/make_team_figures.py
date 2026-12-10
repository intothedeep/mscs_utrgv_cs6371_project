"""Team-report figures drawn at print size. Reads saved files only, writes only to paper_team/figures/.

Variant B box plot: set S4 rows of results/real/runs.csv, selected as tools/analyze.py selects them
(same row filter, completeness, pairing, bootstrap). The printed change and interval must equal
results/real/S4/improvement.csv, which this script checks.
Server cost: results/real/bench/bench.csv and prereg/G1_bench.json, the rows that
paper_report/make_figures.py --slides draws (judged input, 2 s recording period), three lines.

Usage (from submodule_project/): OMP_NUM_THREADS=1 timeout 300 uv run python submission/paper_team/make_team_figures.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "tools"))

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import analyze  # noqa: E402
import analyze_bench  # noqa: E402
import analyze_figures  # noqa: E402
import check_result  # noqa: E402
import run_io  # noqa: E402
import schema as S  # noqa: E402
from analyze_io import CRIT_SET, load_rows, pick_cells  # noqa: E402
from plot_style import ARM_COLOR  # noqa: E402

__all__ = ["main"]

RUNS_CSV = PROJECT / "results" / "real" / "runs.csv"
BENCH_CSV = PROJECT / "results" / "real" / "bench" / "bench.csv"
S4_CRITERIA = PROJECT / "prereg" / "S4_eval.json"
S4_IMPROVEMENT = PROJECT / "results" / "real" / "S4" / "improvement.csv"
G1_CRITERIA = PROJECT / "prereg" / "G1_bench.json"
OUT = Path(__file__).resolve().parent / "figures"

MINUS = "−"
COL_WIDTH_IN = 3.45   # one column of the report: (8.5 - 2 * 0.7 - 0.25) / 2 in
FONT = {"font.size": 7.5, "axes.titlesize": 7.5, "axes.labelsize": 7.5, "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5, "legend.fontsize": 7.5}
LAYOUT_NAMES = {"random": "Random", "powerlaw": "Power-law", "clustered": "Clustered"}
# Cost lines named in the deck text of slide 16: key in bench.csv, plain label, color, style, marker.
COST_LINES = (("grid_eq", "same-size grid", "#5f5f5f", "-", "s"),
              ("A", "fine grid", "#222222", "-", "^"),
              ("B", "quadtree", "#0072b2", "-", "o"))


def signed(value: float, digits: int) -> str:
    text = f"{value:+.{digits}f}"
    return text.replace("-", MINUS)


def comparisons() -> list[analyze.Comparison]:
    """The S4 comparisons, built as tools/analyze.py run_analysis builds them."""
    crit = json.loads(S4_CRITERIA.read_text())
    set_name = crit[CRIT_SET]
    rows, _ = load_rows(RUNS_CSV, crit)
    rows, _, _ = check_result.usable_rows(
        rows, set_name, run_io.PROJECT / "runs", bool(crit.get(analyze.analyze_modes.CHECK_WARN_KEY, False)))
    cells, _ = pick_cells(rows, crit, set_name)
    results = [c for d in crit["primary_contrast"]["distributions"]
               if (c := analyze.compare(cells, crit, d)) is not None]
    return results


def check_against_csv(results: list[analyze.Comparison]) -> None:
    """The printed numbers must equal improvement.csv (2 decimals for the change and the interval)."""
    with S4_IMPROVEMENT.open(newline="") as handle:
        saved = {row["distribution"]: row for row in csv.DictReader(handle)}
    for c in results:
        row, s = saved[c.distribution], c.stats
        for key in ("improvement_pct", "ci_low", "ci_high"):
            if f"{s[key]:+.2f}" != f"{float(row[key]):+.2f}":
                raise SystemExit(f"MISMATCH {c.distribution} {key}: drawn {s[key]:.4f}, file {row[key]}")
        print(f"{c.distribution}: {signed(s['improvement_pct'], 2)} % "
              f"[{signed(s['ci_low'], 2)}, {signed(s['ci_high'], 2)}], pairs {len(c.seeds)} (equals improvement.csv)")


def draw_box_plot(results: list[analyze.Comparison], path: Path) -> None:
    colors = {"control": ARM_COLOR["cpfa"], "treatment": ARM_COLOR["qmap"]}
    with plt.rc_context(FONT):
        fig, ax = plt.subplots(figsize=(COL_WIDTH_IN, 3.1), layout="constrained")
        rng = np.random.default_rng(analyze_figures.JITTER_SEED)
        for i, c in enumerate(results):
            for key, values, dx in (("control", c.control, -0.2), ("treatment", c.treatment, 0.2)):
                box = ax.boxplot([values], positions=[i + dx], widths=0.32, patch_artist=True,
                                 showfliers=False, medianprops={"color": "black"})
                box["boxes"][0].set_facecolor(colors[key])
                box["boxes"][0].set_alpha(0.55)
                ax.scatter(i + dx + rng.normal(0, analyze_figures.JITTER_SD, len(values)), values, s=5,
                           color=colors[key], edgecolor="black", linewidth=0.2, zorder=3)
        top = max(max(c.control.max(), c.treatment.max()) for c in results)
        bottom = min(min(c.control.min(), c.treatment.min()) for c in results)
        span = top - bottom
        for i, c in enumerate(results):
            s = c.stats
            ax.text(i, top + 0.04 * span, f"{signed(s['improvement_pct'], 2)} %\n"
                    f"[{signed(s['ci_low'], 2)}, {signed(s['ci_high'], 2)}]",
                    ha="center", va="bottom")
        ax.set_ylim(bottom - 0.05 * span, top + 0.22 * span)
        ax.set_xticks(range(len(results)), [LAYOUT_NAMES[c.distribution] for c in results])
        ax.set_ylabel("Items collected in 12 min")
        ax.set_xlabel("Food layout")
        handles = [Patch(facecolor=colors["control"], alpha=0.55, label="CPFA"),
                   Patch(facecolor=colors["treatment"], alpha=0.55, label="Variant B"),
                   Line2D([], [], marker="o", linestyle="", color="gray", markeredgecolor="black",
                          markersize=3, label="one seed")]
        fig.legend(handles=handles, loc="outside upper center", ncol=3, frameon=False)
        fig.savefig(path, dpi=300)
        plt.close(fig)


def draw_cost_plot(path: Path) -> None:
    crit = json.loads(G1_CRITERIA.read_text())
    rows = analyze_bench.read_bench(BENCH_CSV)
    values = analyze_bench.judged_values(rows, crit)
    judged_input = crit["primary_metric"]["input"]
    rec = float(crit["reported_not_decisive"]["rec_period_axis"]["values_s"][0])
    limit = float(crit["lines"]["line_1"]["threshold"])
    arena = values["arena_m"]
    column = S.C.ops_per_query_median
    with plt.rc_context(FONT):
        fig, ax = plt.subplots(figsize=(COL_WIDTH_IN, 2.9), layout="constrained")
        for name, label, color, style, marker in COST_LINES:
            pts = sorted((r["arena_m"], r[column]) for r in rows if r["structure"] == name
                         and r["input"] == judged_input and r["rec_period_s"] == rec)
            ax.plot(*zip(*pts), color=color, linestyle=style, marker=marker, markersize=3.5, label=label,
                    clip_on=False)
        ax.axvline(arena, color="black", linestyle="-.", linewidth=0.8)
        ax.axhline(limit, color="#d55e00", linestyle="--", linewidth=1)
        arenas = sorted({r["arena_m"] for r in rows})
        ax.set_xscale("log", base=2)
        ax.set_yscale("symlog", linthresh=1)   # log above 1, and a median of 0 stays on the axis
        ax.set_ylim(bottom=0)
        ax.set_xticks(arenas, [f"{a:g}" for a in arenas])
        ax.set_xlabel("Arena side (m)")
        ax.set_ylabel("Operations per query (median)")
        handles, labels = ax.get_legend_handles_labels()
        handles += [Line2D([], [], color="black", linestyle="-.", linewidth=0.8),
                    Line2D([], [], color="#d55e00", linestyle="--", linewidth=1)]
        labels += [f"{arena:g} m arena", f"{limit:,.0f} operations limit"]
        fig.legend(handles, labels, loc="outside upper center", ncol=2, frameon=False)
        fig.savefig(path, dpi=300)
        plt.close(fig)
    print(f"cost at {arena:g} m: quadtree {values['b_ops_median']:g}, "
          f"same-size grid {values['grid_eq_ops_median']:g} operations per query")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    results = comparisons()
    check_against_csv(results)
    draw_box_plot(results, OUT / "variant_b_box.png")
    draw_cost_plot(OUT / "server_cost_arena.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
