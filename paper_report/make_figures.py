"""Report figures with reader names (D-089). The analysis outputs under results/ stay untouched.

Reads only saved files: results/real/runs.csv, prereg/S3_eval.json, prereg/S4_eval.json.
The comparisons come from tools/analyze.py (same row filter, pairing, seed and resamples as
run_analysis), so the drawn numbers must equal results/real/<set>/verdict.json.
Writes only under paper_report/figures/.

Usage: uv run python paper_report/make_figures.py   (from the project root)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT / "tools"))

import analyze  # noqa: E402
import analyze_figures  # noqa: E402
import check_result  # noqa: E402
import run_io  # noqa: E402
import schema as S  # noqa: E402
from analyze_io import CRIT_SET, load_rows, pick_cells  # noqa: E402

RUNS_CSV = PROJECT / "results" / "real" / "runs.csv"
OUT = PROJECT / "paper_report" / "figures"
NAMES = {"cpfa": "CPFA (control)", "qmap": "CPFA + visit map"}
FIGURE_PREFIX = {"S3": "s3", "S4": "s4"}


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


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for set_name, prefix in FIGURE_PREFIX.items():
        results, con, is_mock = comparisons_of(PROJECT / "prereg" / f"{set_name}_eval.json")
        analyze_figures.boxplot_3dist(results, con, OUT / f"{prefix}_boxplot.png", is_mock, NAMES)
        analyze_figures.paired_diff(results, con, OUT / f"{prefix}_paired_diff.png", is_mock, NAMES)
        for c in results:
            s = c.stats
            print(f"{set_name} {c.distribution}: {c.verdict}, improvement {s['improvement_pct']:+.2f} % "
                  f"[{s['ci_low']:+.2f}, {s['ci_high']:+.2f}], diff_mean {s['diff_mean']:+.3f} "
                  f"[{s['diff_ci_low']:+.3f}, {s['diff_ci_high']:+.3f}], pairs {len(c.seeds)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
