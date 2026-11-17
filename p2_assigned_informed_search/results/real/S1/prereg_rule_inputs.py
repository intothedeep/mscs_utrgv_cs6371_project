"""Inputs for the D-044 recompute of S1 under the original check rule (N10, N5).

1. Writes runs_prereg_rule.csv: results/real/runs.csv without the one gap run of S1.
   The original check rule fails it (score line 199, last per-minute row 198).
   Lines are copied byte for byte, so analyze.py reads the same text for every other run.
2. Writes prereg_rule_inputs.json: every saved run whose score line differs from its last per-minute row.
3. Writes the 29-run powerlaw point values as a sensitivity number only.
   prereg/S1_headroom.json failure_condition gives no reading for an incomplete distribution.

Reads saved outputs only. Then the main session runs analyze.py --headroom on the CSV.
"""
from __future__ import annotations

import csv
import json
import re
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
RUNS_CSV = PROJECT / "results" / "real" / "runs.csv"
OUT_CSV = HERE / "runs_prereg_rule.csv"
OUT_GAPS = HERE / "prereg_rule_inputs.json"
DROPPED_RUN = "20261116-174159_cpfa_powerlaw_s1029"
SCORE_LINE = re.compile(r"^(\d+)\.\d+, 720\.000000, (\d+)$")


def write_filtered() -> list[dict[str, str]]:
    """Copy runs.csv without DROPPED_RUN. Exactly one line must go."""
    lines = RUNS_CSV.read_text().splitlines(keepends=True)
    kept = [ln for ln in lines if ln.split(",")[2] != DROPPED_RUN]
    if len(lines) - len(kept) != 1:
        raise SystemExit(f"expected 1 dropped line, got {len(lines) - len(kept)}")
    OUT_CSV.write_text("".join(kept))
    return list(csv.DictReader(OUT_CSV.open(newline="")))


def score_of(stdout: Path) -> int | None:
    scores = [int(m[1]) for ln in stdout.read_text().splitlines() if (m := SCORE_LINE.match(ln))]
    return scores[-1] if scores else None


def last_minute_row(per_minute: Path) -> int:
    rows = list(csv.DictReader(per_minute.open(newline="")))
    return int(rows[-1]["collected"])


def count_gaps() -> dict:
    """Score line (stdout.log) against the last per-minute row, over every saved run folder."""
    runs = sorted(p.parent for p in (PROJECT / "runs").glob("*/*/forage_per_minute.csv"))
    gaps, missing = [], []
    for run in runs:
        score = score_of(run / "stdout.log")
        if score is None:
            missing.append(str(run.relative_to(PROJECT)))
            continue
        last = last_minute_row(run / "forage_per_minute.csv")
        if score != last:
            gaps.append({"run": str(run.relative_to(PROJECT)), "score_line": score,
                         "last_per_minute_row": last, "gap": score - last})
    return {"n_runs_scanned": len(runs), "n_gap_runs": len(gaps), "gap_runs": gaps,
            "runs_without_score_line": missing}


def powerlaw_sensitivity(rows: list[dict[str, str]]) -> dict:
    """29-run powerlaw point values. Not a pre-registered reading (failure_condition.incomplete)."""
    pl = [r for r in rows if r["set"] == "S1" and r["arm"] == "cpfa" and r["distribution"] == "powerlaw"
          and r["complete"] == "1"]
    dep = [float(r["n_departures"]) for r in pl]
    share = sum(float(r["share_random"]) * d for r, d in zip(pl, dep)) / sum(dep)
    ratio = sum(float(r["search_s"]) for r in pl) / sum(float(r["travel_s"]) for r in pl)
    sigma = statistics.stdev(float(r["collected"]) for r in pl)
    return {"status": "sensitivity only, not a pre-registered reading", "n_runs": len(pl),
            "share_random_pooled": share, "search_travel_ratio": ratio, "sigma_collected": sigma}


def main() -> None:
    rows = write_filtered()
    report = {"dropped_run": DROPPED_RUN, "filtered_csv": str(OUT_CSV.relative_to(PROJECT)),
              "gaps": count_gaps(), "powerlaw_29_sensitivity": powerlaw_sensitivity(rows)}
    OUT_GAPS.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
