"""M5-11: scripted check of the hand values in results/real/S5/interpretation.md (section 10, requests 1 to 4).

Input: saved CSV and JSON only (verdict.json, contrasts.csv, results/real/runs.csv). No simulation, no model.
Output: results/real/S5/memo_checks.json and a printed summary.
Run: OMP_NUM_THREADS=1 timeout 300 uv run python results/real/S5/memo_checks.py
"""
from __future__ import annotations

import csv
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
sys.path.insert(0, str(PROJECT / "tools"))

import schema as S  # noqa: E402
from analyze_io import pick_cells, read_runs  # noqa: E402

DISTS = ("random", "powerlaw", "clustered")
M_95, M_9917 = 2.8, 3.48  # prereg multipliers used in memo 7 (level 0.95 and 0.9917)
Z_NONE = 2.64


def pairs_needed(m: float, sd: float, effect: float) -> float:
    return (m * sd / effect) ** 2


def row(label: str, memo: float, got: float, decimals: int) -> dict:
    """Match = the scripted value rounded to the memo's own precision equals the memo value."""
    return {"item": label, "memo": memo, "scripted": got, "rounded": round(got, decimals),
            "match": round(got, decimals) == memo}


def sd1(xs: list[float]) -> float:
    return statistics.stdev(xs)


def check_1(verdict: dict, contrasts: list[dict]) -> list[dict]:
    c = {(r["contrast"], r["distribution"]): r for r in contrasts}
    sigma = {r["distribution"]: r["statistics"]["sigma_s1"] for r in verdict["replication_RQ1"]}
    out: list[dict] = []
    # 6.1 stand-ins and observed sd
    for d, memo_sig, memo_st, memo_c1, memo_c2 in (
            ("random", 7.44, 10.52, 0.00, 11.56), ("powerlaw", 52.01, 73.55, 15.93, 48.98),
            ("clustered", 41.64, 58.88, 20.91, 38.08)):
        out.append(row(f"6.1 sigma_cpfa {d}", memo_sig, sigma[d], 2))
        out.append(row(f"6.1 stand-in sqrt2*sigma {d}", memo_st, math.sqrt(2) * sigma[d], 2))
        out.append(row(f"6.1 C1 observed sd {d}", memo_c1, float(c[("C1_skip", d)]["observed_paired_sd"]), 2))
        out.append(row(f"6.1 C2 observed sd {d}", memo_c2, float(c[("C2_map", d)]["observed_paired_sd"]), 2))
    # 6.1 report-only pair table (mean, low, high)
    memo_pairs = {
        ("qmap-q1 - qmap", "random"): (0.20, 0.00, 0.53), ("qmap-q1 - qmap", "powerlaw"): (19.53, 12.36, 27.49),
        ("qmap-q1 - qmap", "clustered"): (19.59, 16.69, 22.63),
        ("qmap-q0 - cpfa", "random"): (-0.60, -2.25, 1.01), ("qmap-q0 - cpfa", "powerlaw"): (1.91, -11.43, 15.37),
        ("qmap-q0 - cpfa", "clustered"): (2.76, -3.08, 8.53),
        ("qmap-q1 - qmap-q0", "random"): (0.40, 0.00, 1.07), ("qmap-q1 - qmap-q0", "powerlaw"): (28.20, 18.06, 39.26),
        ("qmap-q1 - qmap-q0", "clustered"): (32.85, 28.39, 37.54),
        ("qmap-nomap - qmap-q0", "random"): (0.60, -1.01, 2.25),
        ("qmap-nomap - qmap-q0", "powerlaw"): (6.37, -5.10, 18.20),
        ("qmap-nomap - qmap-q0", "clustered"): (9.90, 5.02, 14.84)}
    for (name, d), (m, lo, hi) in memo_pairs.items():
        r = c[(name, d)]
        out.append(row(f"6.1 {name} {d} mean", m, float(r["diff_mean"]), 2))
        out.append(row(f"6.1 {name} {d} low", lo, float(r["report_ci_low"]), 2))
        out.append(row(f"6.1 {name} {d} high", hi, float(r["report_ci_high"]), 2))
    for ct, d, lo, hi in (("C1_skip", "random", 0.00, 0.00), ("C1_skip", "powerlaw", 5.35, 11.55),
                          ("C1_skip", "clustered", 10.64, 14.75), ("C2_map", "random", -1.95, 1.14),
                          ("C2_map", "powerlaw", -7.38, 11.93), ("C2_map", "clustered", -0.30, 7.11)):
        out.append(row(f"6.1 {ct} {d} report low", lo, float(c[(ct, d)]["report_ci_low"]), 2))
        out.append(row(f"6.1 {ct} {d} report high", hi, float(c[(ct, d)]["report_ci_high"]), 2))
    # 7 pair counts
    sd_r = float(c[("C2_map", "random")]["observed_paired_sd"])
    mean_r = abs(float(c[("C2_map", "random")]["diff_mean"]))
    sd_c = float(c[("C2_map", "clustered")]["observed_paired_sd"])
    mean_c = float(c[("C2_map", "clustered")]["diff_mean"])
    out.append(row("7.1 pairs gain C2 random (m 3.48)", 9870, pairs_needed(M_9917, sd_r, mean_r), 0))
    out.append(row("7.1 none limit sd <= 2.8*sqrt2*sigma/2.64", 11.15, M_95 * math.sqrt(2) * sigma["random"] / Z_NONE, 2))
    out.append(row("7.1 ratio 2.8/2.64", 1.06, M_95 / Z_NONE, 2))
    out.append(row("7.2 pairs gain C2 clustered (m 3.48)", 1554, pairs_needed(M_9917, sd_c, mean_c), 0))
    lhs = M_95 * math.sqrt(2) * sigma["clustered"] - Z_NONE * sd_c
    out.append(row("7.2 lhs 164.87", 164.87, M_95 * math.sqrt(2) * sigma["clustered"], 2))
    out.append(row("7.2 term 100.53", 100.53, Z_NONE * sd_c, 2))
    out.append(row("7.2 N <= (lhs/mean)^2", 366, (lhs / mean_c) ** 2, 0))
    s3_mean = 5.46
    out.append(row("7.4 pairs at S3 point 5.46 (m 2.8)", 35, pairs_needed(M_95, sd_r, s3_mean), 0))
    out.append(row("7.4 pairs at observed 0.4048 (m 2.8)", 6390, pairs_needed(M_95, sd_r, mean_r), 0))
    return out


def check_2(verdict: dict) -> dict:
    res: dict = {}
    for r in verdict["replication_RQ1"]:
        d = r["distribution"]
        pdiff = [float(x) for x in r["paired_differences"]]
        n = len(pdiff)
        st = r["statistics"]
        sd = sd1(pdiff)
        approx = math.sqrt(n) * (st["diff_ci_high"] - st["diff_ci_low"]) / (2 * 1.96)
        res[d] = {"n": n, "mean": statistics.fmean(pdiff), "paired_sd_exact": sd, "sd_from_interval": approx,
                  "min": min(pdiff), "max": max(pdiff)}
    p = res["powerlaw"]["paired_sd_exact"]
    res["powerlaw"]["memo_sd"] = 60.0
    res["powerlaw"]["pairs_at_S3_21.02_exact"] = pairs_needed(M_95, p, 21.02)
    res["powerlaw"]["pairs_at_S3_21.02_memo_sd"] = pairs_needed(M_95, 60.0, 21.02)
    res["powerlaw"]["pairs_at_10.58_exact"] = pairs_needed(M_95, p, 10.58)
    res["powerlaw"]["pairs_at_10.58_memo_sd"] = pairs_needed(M_95, 60.0, 10.58)
    res["powerlaw"]["memo_pairs"] = {"21.02": 64, "10.58": 252}
    return res


def check_3(rows: list[dict], s3_verdict: dict) -> dict:
    cells, notes = pick_cells(rows, {}, "S3")
    seeds = [s for s in range(2001, 2051)]
    cpfa = [float(cells[("cpfa", "random", s)][S.C.collected]) for s in seeds]
    qmap = [float(cells[("qmap", "random", s)][S.C.collected]) for s in seeds]
    diff = [q - c for q, c in zip(qmap, cpfa)]
    # same rows as S3's own analysis: mean and sigma_s1 are printed beside the S3 verdict.json values
    random_cmp = next(x for x in s3_verdict["comparisons"] if x["distribution"] == "random")
    ref = random_cmp["statistics"]
    order = sorted(range(50), key=lambda i: -abs(diff[i]))
    top = order[0]
    rest = [d for i, d in enumerate(diff) if i != top]
    cpfa_rest = [v for i, v in enumerate(cpfa) if i != top]
    cpfa_dev = sorted(range(50), key=lambda i: -abs(cpfa[i] - statistics.fmean(cpfa)))
    return {
        "rows_note": "pick_cells: complete == 1, later duplicate run_id wins (same as tools/analyze_io.py)",
        "notes_count": len(notes),
        "n_pairs": len(diff),
        "diff_matches_s3_verdict": {"mean": [statistics.fmean(diff), ref["diff_mean"]],
                                    "cpfa_sd": [sd1(cpfa), ref["sigma_s1"]]},
        "top_seeds_by_abs_diff": [{"seed": seeds[i], "diff": diff[i], "cpfa": cpfa[i], "qmap": qmap[i]}
                                  for i in order[:6]],
        "mean_diff_all": statistics.fmean(diff),
        "mean_diff_without_top": statistics.fmean(rest),
        "top_seed": seeds[top],
        "top_seed_shift_of_mean": statistics.fmean(diff) - statistics.fmean(rest),
        "memo_shift_141_over_50": 141 / 50,
        "paired_sd_all": sd1(diff),
        "paired_sd_without_top": sd1(rest),
        "cpfa_sd_all": sd1(cpfa),
        "cpfa_sd_without_top_diff_seed": sd1(cpfa_rest),
        "cpfa_sd_memo": 21.70,
        "cpfa_mean": statistics.fmean(cpfa),
        "cpfa_top_deviation_seeds": [{"seed": seeds[i], "cpfa": cpfa[i]} for i in cpfa_dev[:5]],
        "cpfa_sd_without_cpfa_top_deviation": sd1([v for i, v in enumerate(cpfa) if i != cpfa_dev[0]]),
        "median_diff": statistics.median(diff),
        "mean_diff_trimmed_top_and_bottom": statistics.fmean(sorted(diff)[1:-1]),
    }


def check_4(rows: list[dict]) -> dict:
    cells, _ = pick_cells(rows, {}, "S5")
    arms = ("cpfa", "qmap", "qmap-q0", "qmap-q1", "qmap-nomap")
    cols = (S.C.collected, S.C.share_pheromone, S.C.share_random, S.C.share_map, S.C.share_fidelity, S.C.n_departures)
    out: dict = {}
    for seed in (4081, 4103):
        out[str(seed)] = {a: {k: float(cells[(a, "random", seed)][k]) for k in cols} for a in arms}
    # all random seeds: share_pheromone mean per arm, and seeds where qmap-q0 != qmap in collected
    seeds = sorted({k[2] for k in cells if k[1] == "random"})
    out["random_seed_count"] = len(seeds)
    out["mean_share_pheromone_all_random_seeds"] = {
        a: statistics.fmean(float(cells[(a, "random", s)][S.C.share_pheromone]) for s in seeds) for a in arms}
    out["seeds_with_any_pheromone_share_per_arm"] = {
        a: [s for s in seeds if float(cells[(a, "random", s)][S.C.share_pheromone]) > 0] for a in arms}
    out["seeds_qmap_q0_differs_from_qmap"] = [
        s for s in seeds if cells[("qmap-q0", "random", s)][S.C.collected] != cells[("qmap", "random", s)][S.C.collected]]
    out["seeds_qmap_q1_differs_from_qmap"] = [
        s for s in seeds if cells[("qmap-q1", "random", s)][S.C.collected] != cells[("qmap", "random", s)][S.C.collected]]
    out["collected_diff_qmap_minus_cpfa"] = {str(s): float(cells[("qmap", "random", s)][S.C.collected])
                                             - float(cells[("cpfa", "random", s)][S.C.collected]) for s in (4081, 4103)}
    out["collected_diff_qmap_q0_minus_cpfa"] = {str(s): float(cells[("qmap-q0", "random", s)][S.C.collected])
                                                - float(cells[("cpfa", "random", s)][S.C.collected]) for s in (4081, 4103)}
    return out


def main() -> int:
    verdict = json.loads((HERE / "verdict.json").read_text())
    with (HERE / "contrasts.csv").open(newline="") as fh:
        contrasts = list(csv.DictReader(fh))
    s3_verdict = json.loads((PROJECT / "results/real/S3/verdict.json").read_text())
    rows = read_runs(PROJECT / "results/real/runs.csv")

    c1 = check_1(verdict, contrasts)
    c2 = check_2(verdict)
    c3 = check_3(rows, s3_verdict)
    c4 = check_4(rows)
    c4["cross_check_list_in_verdict"] = verdict["report_only"]["random_cross_check_q0_vs_qmap"]
    result = {"tolerance": "scripted value rounded to the memo's own precision (integer for pair counts, 2 decimals else) equals the memo value",
              "check_1": c1, "check_2": c2, "check_3": c3, "check_4": c4}
    (HERE / "memo_checks.json").write_text(json.dumps(result, indent=2))

    bad = [x for x in c1 if not x["match"]]
    print(f"check 1: {len(c1) - len(bad)} of {len(c1)} match")
    for x in c1:
        if x["item"].startswith("7.") or not x["match"]:
            print(f"  {'OK ' if x['match'] else 'DIFF'} {x['item']}: memo {x['memo']} scripted {x['scripted']:.4f}")
    print("check 2:", json.dumps({d: {k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()}
                                  for d, r in c2.items()}, indent=1))
    print("check 3:", json.dumps(c3, indent=1))
    print("check 4:", json.dumps(c4, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
