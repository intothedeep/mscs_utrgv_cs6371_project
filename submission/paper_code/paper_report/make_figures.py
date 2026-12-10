"""Report figures with reader names (D-089). The analysis outputs under results/ stay untouched.

Reads only saved files: results/real/runs.csv, prereg/S4_eval.json, results/real/bench/bench.csv.
The comparisons come from tools/analyze.py (same row filter, pairing, seed and resamples as
run_analysis), so the drawn numbers must equal results/real/<set>/verdict.json.
Writes only under paper_report/figures/. With --slides it writes only under paper_report/slides/figures/.

Usage: uv run python paper_report/make_figures.py [--slides]   (from the project root)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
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
from plot_style import ARM_COLOR, title_of  # noqa: E402

RUNS_CSV = PROJECT / "results" / "real" / "runs.csv"
BENCH_CSV = PROJECT / "results" / "real" / "bench" / "bench.csv"
G1_CRITERIA = PROJECT / "prereg" / "G1_bench.json"
OUT = PROJECT / "paper_report" / "figures"
SLIDES_OUT = PROJECT / "paper_report" / "slides" / "figures"
NAMES = {"cpfa": "CPFA (control)", "qmap": "CPFA + visit map"}
FIGURE_PREFIX = {"S4": "s4"}   # this package holds set S4 only (slides 12 to 18)
SLIDE_SET = "S4"
# 10 in drawn, about 5.1 in printed (13 cm): 18 pt prints at 9.2 pt. The legend of the cost figure
# has 8 long entries, so it takes 15 pt (7.7 pt printed, above the 7 pt floor of rules/figures.md).
SLIDE_SIZE = (10, 4.6)
SLIDE_FONT = {"font.size": 18, "axes.titlesize": 18, "axes.labelsize": 18,
              "xtick.labelsize": 18, "ytick.labelsize": 18, "legend.fontsize": 18}
SLIDE_LABEL_SIZE, SLIDE_LEGEND_SIZE, SLIDE_HEADROOM = 16, 15, 0.45


def comparisons_of(criteria: Path) -> tuple[list[analyze.Comparison], dict, bool]:
    """The Comparison list of one set, built as run_analysis builds it."""
    crit = json.loads(criteria.read_text())
    set_name = crit[CRIT_SET]
    rows, is_mock = load_rows(RUNS_CSV, crit)
    rows, _, _ = check_result.usable_rows(
        rows, set_name, run_io.PROJECT / "runs", bool(crit.get(analyze.analyze_modes.CHECK_WARN_KEY, False)))
    cells, _ = pick_cells(rows, crit, set_name)
    results = [c for d in crit["primary_contrast"]["distributions"]
               if (c := analyze.compare(cells, crit, d)) is not None]
    return results, crit["primary_contrast"], is_mock


def print_comparisons(set_name: str, results: list[analyze.Comparison]) -> None:
    for c in results:
        s = c.stats
        print(f"{set_name} {c.distribution}: {c.verdict}, improvement {s['improvement_pct']:+.2f} % "
              f"[{s['ci_low']:+.2f}, {s['ci_high']:+.2f}], diff_mean {s['diff_mean']:+.3f} "
              f"[{s['diff_ci_low']:+.3f}, {s['diff_ci_high']:+.3f}], pairs {len(c.seeds)}")


def slide_boxplot(results: list[analyze.Comparison], con: dict, path: Path, is_mock: bool) -> None:
    """Slide version of analyze_figures.boxplot_3dist: same boxes and names, 2x font, short title.

    analyze_figures is hashed into every verdict (analyze_io.HASHED_MODULES), so the slide
    drawing lives here and that module stays unchanged.
    """
    ctl, trt = con["control_arm"], con["treatment_arm"]
    with plt.rc_context(SLIDE_FONT):
        fig, ax = plt.subplots(figsize=SLIDE_SIZE, layout="constrained")
        rng = np.random.default_rng(analyze_figures.JITTER_SEED)
        for i, c in enumerate(results):
            for arm, values, dx in ((ctl, c.control, -0.2), (trt, c.treatment, 0.2)):
                box = ax.boxplot([values], positions=[i + dx], widths=0.32, patch_artist=True,
                                 showfliers=False, medianprops={"color": "black"})
                box["boxes"][0].set_facecolor(ARM_COLOR[arm])
                box["boxes"][0].set_alpha(0.55)
                ax.scatter(i + dx + rng.normal(0, analyze_figures.JITTER_SD, len(values)), values, s=18,
                           color=ARM_COLOR[arm], edgecolor="black", linewidth=0.3, zorder=3)
        top = max(max(c.control.max(), c.treatment.max()) for c in results)
        bottom = min(min(c.control.min(), c.treatment.min()) for c in results)
        span = top - bottom
        for i, c in enumerate(results):
            s = c.stats
            ax.text(i, top + 0.04 * span,
                    f"{c.verdict}\n{s['improvement_pct']:+.1f} % [{s['ci_low']:+.1f}, {s['ci_high']:+.1f}]",
                    ha="center", va="bottom", fontsize=SLIDE_LABEL_SIZE)
        ax.set_ylim(bottom - 0.05 * span, top + SLIDE_HEADROOM * span)
        ax.set_xticks(range(len(results)), [c.distribution for c in results])
        ax.set_ylabel("Items collected at 720 s")
        ax.set_xlabel("Food distribution")
        handles = [Patch(facecolor=ARM_COLOR[ctl], alpha=0.55, label=NAMES[ctl]),
                   Patch(facecolor=ARM_COLOR[trt], alpha=0.55, label=NAMES[trt]),
                   Line2D([], [], marker="o", linestyle="", color="gray", markeredgecolor="black",
                          markersize=7, label="one seed")]
        legend = fig.legend(handles=handles, title=title_of("Items collected at 720 s", is_mock),
                            loc="outside upper center", ncol=len(handles), frameon=False)
        legend.get_title().set_fontweight("bold")
        fig.savefig(path)
        plt.close(fig)


def slide_cost_ops(rows: list[dict], judged: dict, limit: float, path: Path) -> None:
    """Left panel of analyze_figures.cost_vs_arena (operations per query), slide shape, one legend."""
    column = S.C.ops_per_query_median
    with plt.rc_context(SLIDE_FONT):
        fig, ax = plt.subplots(figsize=SLIDE_SIZE, layout="constrained")
        for name, (label, color, style, marker) in analyze_figures.BENCH_STYLE.items():
            # merge off has the same operation counts as merge on at every arena, so its line sits
            # hidden under line 5 and only confuses the legend; merge changes memory, not operations
            if name == "B_nomerge":
                continue
            pts = sorted((r["arena_m"], r[column]) for r in rows if r["structure"] == name
                         and r["input"] == judged["input"] and r["rec_period_s"] == judged["rec"])
            ax.plot(*zip(*pts), color=color, linestyle=style, marker=marker, markersize=6, label=label,
                    clip_on=False)
        ax.axvline(judged["arena"], color="black", linestyle="-.", linewidth=1.2)
        ax.axhline(limit, color="#d55e00", linestyle="--", linewidth=1.5)
        arenas = sorted({r["arena_m"] for r in rows})
        ax.set_xscale("log", base=2)
        ax.set_yscale("symlog", linthresh=1)   # log above 1, and a median of 0 stays on the axis
        ax.set_ylim(bottom=0)
        ax.set_xticks(arenas, [f"{a:g}" for a in arenas])
        ax.set_xlabel("Arena side (m)")
        ax.set_ylabel("Median operations\nper query")
        handles, labels = ax.get_legend_handles_labels()
        handles += [Line2D([], [], color="black", linestyle="-.", linewidth=1.2),
                    Line2D([], [], color="#d55e00", linestyle="--", linewidth=1.5)]
        labels += [f"judged arena ({judged['arena']:g} m)", f"line 1 limit ({limit:g} operations)"]
        fig.legend(handles, labels, loc="outside upper center", ncol=2, frameon=False,
                   fontsize=SLIDE_LEGEND_SIZE)
        fig.savefig(path)
        plt.close(fig)


def make_slide_figures() -> int:
    SLIDES_OUT.mkdir(parents=True, exist_ok=True)
    results, con, is_mock = comparisons_of(PROJECT / "prereg" / f"{SLIDE_SET}_eval.json")
    slide_boxplot(results, con, SLIDES_OUT / "s4_boxplot_slide.png", is_mock)
    print_comparisons(SLIDE_SET, results)
    crit = json.loads(G1_CRITERIA.read_text())
    rows = analyze_bench.read_bench(BENCH_CSV)
    values = analyze_bench.judged_values(rows, crit)
    judged = {"input": crit["primary_metric"]["input"], "arena": values["arena_m"],
              "rec": float(crit["reported_not_decisive"]["rec_period_axis"]["values_s"][0])}
    slide_cost_ops(rows, judged, float(crit["lines"]["line_1"]["threshold"]),
                   SLIDES_OUT / "cost_ops_slide.png")
    print(f"cost at {values['arena_m']:g} m: quadtree (merge on) median {values['b_ops_median']:g} operations, "
          f"equal-resolution grid median {values['grid_eq_ops_median']:g} operations")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--slides", action="store_true",
                        help="write only the slide figures to paper_report/slides/figures/")
    if parser.parse_args().slides:
        return make_slide_figures()
    OUT.mkdir(parents=True, exist_ok=True)
    for set_name, prefix in FIGURE_PREFIX.items():
        results, con, is_mock = comparisons_of(PROJECT / "prereg" / f"{set_name}_eval.json")
        analyze_figures.boxplot_3dist(results, con, OUT / f"{prefix}_boxplot.png", is_mock, NAMES)
        analyze_figures.paired_diff(results, con, OUT / f"{prefix}_paired_diff.png", is_mock, NAMES)
        print_comparisons(set_name, results)
    return 0


if __name__ == "__main__":
    sys.exit(main())
