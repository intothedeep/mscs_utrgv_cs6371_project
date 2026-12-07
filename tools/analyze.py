"""Paired analysis of one evaluation set (DESIGN 6.2 items 3 to 8, 6.7; D-011, D-015, D-016).

Usage: analyze.py --set S3 --criteria prereg/S3_eval_MOCK.json results/mock/runs.csv
       analyze.py --bench results/real/bench/bench.csv [--criteria prereg/G1_bench.json]
       analyze.py --headroom results/real/runs.csv [--criteria prereg/S1_headroom.json]
       analyze.py --selfcheck [--criteria FILE]
Writes to <runs.csv folder>/<set>/: improvement.csv, verdict.json, analyze_log.txt, 3 figures.
Mock input gives the suffix _MOCK on every file name and "MOCK DATA" in every title.
The decisions live in this file. Row and pair selection live in the modules of analyze_io.HASHED_MODULES.
Resample count, bootstrap seed, level and verdict rules come from the criteria file only.
Statistics are numpy only (D-011). Wilcoxon p, Holm p and medians never enter the verdict.
--bench writes fig_cost_vs_arena.png and G1_verdict.json next to bench.csv (D-012). --headroom writes
S1/headroom.json next to runs.csv (D-027). Their readings sit in analyze_bench.py and analyze_headroom.py.
The decisions (judge_g1, table8_actions) stay here. Every verdict file records the sha of this file and
of each module of analyze_io.HASHED_MODULES (D-040). The hand checks of --selfcheck sit in analyze_selfcheck.py.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

import analyze_bench
import analyze_figures
import analyze_modes
import analyze_selfcheck
import check_result
import run_io
import schema as S
from analyze_io import (CRIT_MOCK, CRIT_SET, MOCK_SUFFIX, PROJECT, load_rows, pick_cells, read_runs,
                        provenance, rel, sha256_of)

__all__ = ["decide", "bootstrap_interval", "wilcoxon", "holm", "judge_g1", "table8_actions"]

INCOMPLETE = "incomplete"      # verdict word and set_state of a set with a distribution below n_pairs (N6-a, D-072)
COMPLETE = "complete"
DEFAULT_CRITERIA = PROJECT / "prereg" / "S3_eval_MOCK.json"   # used by --selfcheck only
RULE_PATTERN = re.compile(r"^(ci_low|ci_high) (>|<) (-?\d+(?:\.\d+)?)$")
OTHERWISE = "otherwise"
SIGMA_DIFF_FACTORS = {"sqrt(2) * sigma": math.sqrt(2)}   # the only stand-in text accepted
SHARE_BRANCHES = tuple(dict.fromkeys(S.SHARE_COLUMN_OF_BRANCH.values()))
OUT_COLUMNS = (
    S.C.distribution, "n_pairs", "mean_control", "mean_treatment", "median_control",
    "median_treatment", "improvement_pct", "ci_low", "ci_high", "verdict", "wilcoxon_p",
    "holm_p", "diff_mean", "diff_ci_low", "diff_ci_high", "sigma_s1", "detectable_diff",
    "detectable_pct",
)


@dataclass
class Comparison:
    distribution: str
    seeds: list[int]
    control: np.ndarray
    treatment: np.ndarray
    stats: dict[str, Any]
    verdict: str


# ---- pure statistics -------------------------------------------------------------

def decide(ci_low: float, ci_high: float, rules: dict[str, str]) -> str:
    """Verdict word from the interval by the criteria rule texts. Unknown text raises."""
    fallback = [w for w, text in rules.items() if text == OTHERWISE]
    if len(fallback) != 1:
        raise ValueError(f"verdict rules need exactly one '{OTHERWISE}' entry: {rules}")
    bounds = {"ci_low": ci_low, "ci_high": ci_high}
    for word, text in rules.items():
        if text == OTHERWISE:
            continue
        m = RULE_PATTERN.match(text)
        if m is None:
            raise ValueError(f"unknown verdict rule text for '{word}': {text!r}")
        value, op, bound = bounds[m[1]], m[2], float(m[3])
        if (value > bound) if op == ">" else (value < bound):
            return word
    return fallback[0]


def improvement(control: np.ndarray, treatment: np.ndarray) -> float:
    """100 * (mean_treatment - mean_control) / mean_control, a ratio of means."""
    return float(100.0 * (treatment.mean() - control.mean()) / control.mean())


def bootstrap_interval(control: np.ndarray, treatment: np.ndarray, n_resamples: int,
                       seed: int, level: float) -> tuple[float, float, float, float]:
    """Paired percentile interval of the improvement and of the mean difference.

    One index matrix serves both arms (resample unit = seed index). A fresh generator per call
    keeps one distribution's interval independent of which others exist.
    """
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(control), size=(n_resamples, len(control)))
    mean_c, mean_t = control[idx].mean(axis=1), treatment[idx].mean(axis=1)
    pct = [100 * (1 - level) / 2, 100 * (1 - (1 - level) / 2)]
    imp_lo, imp_hi = np.percentile(100.0 * (mean_t - mean_c) / mean_c, pct)
    diff_lo, diff_hi = np.percentile(mean_t - mean_c, pct)
    return float(imp_lo), float(imp_hi), float(diff_lo), float(diff_hi)


def wilcoxon(diff: np.ndarray) -> tuple[float, int, float, float]:
    """Two-sided signed-rank test, normal approximation, tie correction, no continuity term.

    Returns (W+, n nonzero, z, p). Zero differences are dropped. Ties get average ranks.
    """
    d = diff[diff != 0]
    n = len(d)
    if n == 0:
        return 0.0, 0, 0.0, 1.0
    _, inverse, counts = np.unique(np.abs(d), return_inverse=True, return_counts=True)
    avg_rank = np.cumsum(counts) - (counts - 1) / 2.0
    w_plus = float(avg_rank[inverse][d > 0].sum())
    var = n * (n + 1) * (2 * n + 1) / 24.0 - float((counts**3 - counts).sum()) / 48.0
    if var <= 0:
        return w_plus, n, 0.0, 1.0
    z = (w_plus - n * (n + 1) / 4.0) / math.sqrt(var)
    return w_plus, n, z, math.erfc(abs(z) / math.sqrt(2))


def holm(p_values: list[float]) -> list[float]:
    """Holm step-down adjusted p, in the input order."""
    m = len(p_values)
    adjusted, running = [0.0] * m, 0.0
    for rank, i in enumerate(sorted(range(m), key=p_values.__getitem__)):
        running = max(running, min(1.0, (m - rank) * p_values[i]))
        adjusted[i] = running
    return adjusted


# The functions the hand checks call. Passed in, so analyze_selfcheck never imports this file.
RULES = SimpleNamespace(decide=decide, improvement=improvement, bootstrap_interval=bootstrap_interval,
                        wilcoxon=wilcoxon, holm=holm)


# ---- load and pair ---------------------------------------------------------------

def contrast_seeds(crit: dict) -> range:
    seeds = crit["primary_contrast"]["seeds"]
    return range(seeds["first"], seeds["last"] + 1)


def missing_by_distribution(cells: dict, crit: dict) -> dict[str, list[str]]:
    con = crit["primary_contrast"]
    return {d: [f"MISSING cell arm={a} distribution={d} seed={s}"
                for a in (con["control_arm"], con["treatment_arm"])
                for s in contrast_seeds(crit) if (a, d, s) not in cells]
            for d in con["distributions"]}


def missing_cells(cells: dict, crit: dict) -> list[str]:
    return [m for found in missing_by_distribution(cells, crit).values() for m in found]


def paired_seeds(cells: dict, crit: dict, distribution: str) -> list[int]:
    """Seeds of the criteria range with a kept run in both arms (the pairs of N6-a)."""
    con = crit["primary_contrast"]
    return [s for s in contrast_seeds(crit)
            if (con["control_arm"], distribution, s) in cells and (con["treatment_arm"], distribution, s) in cells]


def completeness(cells: dict, crit: dict) -> dict[str, dict[str, Any]]:
    """N6-a (D-072): per distribution the pairs expected, the pairs found and the missing cells."""
    con = crit["primary_contrast"]
    missing = missing_by_distribution(cells, crit)
    return {d: {"n_pairs_expected": con["n_pairs"], "n_pairs": len(paired_seeds(cells, crit, d)),
                "missing_cells": missing[d]} for d in con["distributions"]}


def sigma_line(cells: dict, crit: dict, distribution: str, n_pairs: int,
               mean_control: float) -> dict[str, float | None]:
    """sigma of the control arm of THIS set, and the detectable paired difference (6.2 item 8).

    D-045: the S3 line reads the S3 control arm's own sigma, never S1 rows. The criteria file's
    sigma_source names the column only. Kept cells are used, so a superseded duplicate is not counted.
    The output key keeps the name sigma_s1 (a misnomer since D-045)."""
    noise = crit["noise_line"]
    column = noise["sigma_source"]["column"]
    values = [float(r[column]) for (a, d, _), r in cells.items()
              if a == crit["primary_contrast"]["control_arm"] and d == distribution]
    if len(values) < 2:
        return {"sigma_s1": None, "detectable_diff": None, "detectable_pct": None}
    sigma = float(np.std(values, ddof=1))
    sigma_diff = SIGMA_DIFF_FACTORS[noise["sigma_diff_stand_in"]] * sigma
    detectable = noise["multiplier"] * sigma_diff / math.sqrt(n_pairs)
    return {"sigma_s1": sigma, "detectable_diff": detectable,
            "detectable_pct": 100.0 * detectable / mean_control}


def sigma_source_note(crit: dict) -> list[str]:
    """A NOTE when the criteria file names another set or arm than the one analysed (D-045)."""
    src, control = crit["noise_line"]["sigma_source"], crit["primary_contrast"]["control_arm"]
    if src[CRIT_SET] == crit[CRIT_SET] and src[S.C.arm] == control:
        return []
    return [f"NOTE noise_line.sigma_source names set {src[CRIT_SET]} arm {src[S.C.arm]}, ignored (D-045): "
            f"sigma is read from the {crit[CRIT_SET]} {control} runs of this analysis"]


def compare(cells: dict, crit: dict, distribution: str
            ) -> Comparison | None:
    con, rule = crit["primary_contrast"], crit["decision_rule"]
    metric = crit["primary_metric"]["column"]
    seeds = paired_seeds(cells, crit, distribution)
    if len(seeds) < 2:
        return None
    control = np.array([float(cells[(con["control_arm"], distribution, s)][metric]) for s in seeds])
    treatment = np.array([float(cells[(con["treatment_arm"], distribution, s)][metric]) for s in seeds])
    lo, hi, d_lo, d_hi = bootstrap_interval(control, treatment, rule["n_resamples"],
                                            rule["bootstrap_seed"], rule["interval_level"])
    _, _, z, p = wilcoxon(treatment - control)
    stats = {
        "n_pairs": len(seeds), "mean_control": float(control.mean()),
        "mean_treatment": float(treatment.mean()), "median_control": float(np.median(control)),
        "median_treatment": float(np.median(treatment)),
        "improvement_pct": improvement(control, treatment), "ci_low": lo, "ci_high": hi,
        "diff_mean": float((treatment - control).mean()), "diff_ci_low": d_lo, "diff_ci_high": d_hi,
        "wilcoxon_z": z, "wilcoxon_p": p,
        **sigma_line(cells, crit, distribution, len(seeds), float(control.mean())),
    }
    word = decide(lo, hi, crit["verdict"]) if len(seeds) >= con["n_pairs"] else INCOMPLETE
    return Comparison(distribution, seeds, control, treatment, stats, word)


def branch_shares(cells: dict, crit: dict) -> dict[tuple[str, str], dict[str, float]]:
    """Mean share per branch for (arm, distribution). Empty cells are skipped (D-016)."""
    con = crit["primary_contrast"]
    out: dict[tuple[str, str], dict[str, float]] = {}
    for arm in (con["control_arm"], con["treatment_arm"]):
        for d in con["distributions"]:
            runs = [r for (a, dist, _), r in cells.items() if a == arm and dist == d]
            means = {b: [float(r[b]) for r in runs if r[b] != ""] for b in SHARE_BRANCHES}
            if all(means.values()):
                out[(arm, d)] = {b.removeprefix("share_"): float(np.mean(v)) for b, v in means.items()}
    return out


# ---- G1 and S1 decisions (prereg/G1_bench.json, prereg/S1_headroom.json) ---------

def judge_g1(v: dict[str, Any], crit: dict) -> dict[str, Any]:
    """The 3 line verdicts and G1 from the values of analyze_bench.judged_values (D-012)."""
    b, limit = v["b_ops_median"], analyze_bench.cells_touched_limit(crit)
    line1 = {"value": b, "threshold": crit["lines"]["line_1"]["threshold"]}
    line1["verdict"] = "pass" if b <= line1["threshold"] else "fail"
    line2 = {"value": b, "grid_eq_value": v["grid_eq_ops_median"],
             "verdict": "pass" if b < v["grid_eq_ops_median"] else "fail"}
    eligible = [c for c in v["line3_candidates"] if c["a_cells_touched_pct"] < limit]
    line3: dict[str, Any] = {"cells_touched_limit_pct": limit, "candidates": v["line3_candidates"],
                             "selected_arena_m": None, "verdict": "not resolved"}
    if eligible:
        sel = max(eligible, key=lambda c: c["arena_m"])
        line3.update(selected_arena_m=sel["arena_m"], b_memory_bytes=sel["b_memory_bytes"],
                     a_memory_bytes=sel["a_memory_bytes"],
                     verdict="pass" if sel["b_memory_bytes"] < sel["a_memory_bytes"] else "fail")
    lines = {"line_1": line1, "line_2": line2, "line_3": line3}
    words = [x["verdict"] for x in lines.values()]
    g1 = "fail" if "fail" in words else "pass" if set(words) == {"pass"} else "not resolved"
    return {"lines": lines, "G1": g1}


def table8_actions(readings: dict[str, dict], crit: dict) -> dict[str, Any]:
    """Table 8 row per distribution and the swarm action by action_rule. Point values decide."""
    rows, th = crit["table_8_verbatim"], crit["thresholds"]
    per: dict[str, Any] = {}
    for d, r in readings.items():
        share, ratio = r["share_random_pooled"]["value"], r["search_travel_ratio"]["value"]
        per[d] = {"share_random_row": rows[0 if share >= th[S.C.share_random] else 1],
                  "search_travel_row": (rows[2] if ratio >= th["search_travel_high"] else
                                        rows[3] if ratio < th["search_travel_low"] else None)}
    ratios = [r["search_travel_ratio"]["value"] for r in readings.values()]
    if any(t < th["search_travel_low"] for t in ratios):
        swarm = {"rule": "fires_distance_cap", "action": rows[3]["action"]}
    elif all(t >= th["search_travel_high"] for t in ratios):
        swarm = {"rule": "keep_T1", "action": rows[2]["action"]}
    else:
        swarm = {"rule": "no_listed_action", "action": crit["action_rule"]["search_travel_ratio"]["no_listed_action"]}
    return {"per_distribution": per, "swarm": swarm}


# ---- outputs ---------------------------------------------------------------------

def write_outputs(results: list[Comparison], crit: dict, criteria: Path, runs_csv: Path,
                  out: Path, suffix: str, is_mock: bool, counted: dict[str, dict[str, Any]]) -> None:
    con = crit["primary_contrast"]
    csv_rows = []
    for c in results:
        csv_rows.append({S.C.distribution: c.distribution, "verdict": c.verdict,
                         **{k: c.stats[k] for k in OUT_COLUMNS if k in c.stats}})
    with (out / f"improvement{suffix}.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=OUT_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(csv_rows)
    refs = provenance(criteria, Path(__file__))
    comparisons = [{
        S.C.distribution: c.distribution, "treatment_arm": con["treatment_arm"],
        "control_arm": con["control_arm"], "n_pairs": len(c.seeds), "seeds": c.seeds,
        "paired_differences": (c.treatment - c.control).tolist(), "statistics": c.stats,
        "verdict": c.verdict, **counted[c.distribution], **refs} for c in results]
    is_complete = all(v["n_pairs"] >= v["n_pairs_expected"] for v in counted.values())
    verdict = {
        "title": ("MOCK DATA. " if is_mock else "") + f"Verdicts of set {crit[CRIT_SET]}",
        CRIT_MOCK: int(is_mock), CRIT_SET: crit[CRIT_SET], "runs_csv": rel(runs_csv),
        "runs_csv_sha256": sha256_of(runs_csv), **refs,
        "set_state": COMPLETE if is_complete else INCOMPLETE, "completeness": counted,
        "multiplicity_line": crit["multiplicity"]["report_line"], "comparisons": comparisons}
    (out / f"verdict{suffix}.json").write_text(json.dumps(verdict, indent=2) + "\n")


def prereg_sha_mismatch(cells: dict, runs_root: Path, set_name: str, criteria_sha: str) -> list[str]:
    """Run ids whose manifest prereg_sha is not the sha256 of the criteria file (null counts as other)."""
    out = []
    for r in cells.values():
        manifest = json.loads((runs_root / set_name / r[S.C.run_id] / S.FILE_MANIFEST).read_text())
        if manifest[S.K.prereg_sha] != criteria_sha:
            out.append(r[S.C.run_id])
    return sorted(out)


def run_analysis(args: argparse.Namespace) -> int:
    crit = json.loads(args.criteria.read_text())
    if args.set != crit[CRIT_SET]:
        print(f"refused: --set {args.set} differs from the criteria file set {crit[CRIT_SET]}")
        return 1
    if crit["improvement"]["kind"] != "ratio_of_means":
        print(f"refused: unknown improvement kind {crit['improvement']['kind']!r}")
        return 1
    try:
        rows, is_mock = load_rows(args.runs_csv, crit)
    except ValueError as err:
        print(f"refused: {err}")
        return 1
    suffix = MOCK_SUFFIX if is_mock else ""
    out = args.runs_csv.parent / args.set
    refusal = run_io.out_kind_refusal(out, is_mock)
    if refusal:
        print(f"refused: {refusal}")
        return 1
    # N13, D-051, D-052: only runs whose check result passes are kept, before latest-wins.
    runs_root = run_io.PROJECT / (f"{S.KIND_MOCK}/runs" if is_mock else "runs")
    try:
        rows, check_notes, _ = check_result.usable_rows(
            rows, args.set, runs_root, bool(crit.get(analyze_modes.CHECK_WARN_KEY, False)))
    except (ValueError, OSError) as err:
        print(f"refused: {err}")
        return 1
    cells, lines = pick_cells(rows, crit, args.set)
    # M4-13: a mock manifest carries MOCK_MARK, not a sha, so only a real set is held to the criteria sha.
    stray = [] if is_mock else prereg_sha_mismatch(cells, runs_root, args.set, sha256_of(args.criteria))
    if stray:
        print(f"refused: run {stray[0]} carries a prereg_sha other than the sha256 of {rel(args.criteria)}"
              f" ({len(stray)} such runs: {stray})")
        return 1
    lines = check_notes + lines
    lines += sigma_source_note(crit)
    lines += missing_cells(cells, crit)
    results = [c for d in crit["primary_contrast"]["distributions"]
               if (c := compare(cells, crit, d)) is not None]
    if not results:
        print("\n".join(lines + ["refused: no distribution has 2 pairs"]))
        return 1
    out.mkdir(parents=True, exist_ok=True)
    for c, adj in zip(results, holm([c.stats["wilcoxon_p"] for c in results])):
        c.stats["holm_p"] = adj
    counted = completeness(cells, crit)
    write_outputs(results, crit, args.criteria, args.runs_csv, out, suffix, is_mock, counted)
    analyze_figures.draw_all(results, branch_shares(cells, crit), crit["primary_contrast"],
                             out, suffix, is_mock)
    lines += [f"{c.distribution}: {c.verdict}, improvement {c.stats['improvement_pct']:+.2f} % "
              f"[{c.stats['ci_low']:+.2f}, {c.stats['ci_high']:+.2f}], pairs {len(c.seeds)}"
              for c in results]
    incomplete = [d for d, v in counted.items() if v["n_pairs"] < v["n_pairs_expected"]]
    lines.append(f"SUMMARY set={args.set} distributions={len(results)} "
                 f"missing={sum(x.startswith('MISSING') for x in lines)} "
                 f"set_state={INCOMPLETE if incomplete else COMPLETE} out={rel(out)}")
    print("\n".join(lines))
    (out / f"analyze_log{suffix}.txt").write_text("\n".join(lines) + "\n")
    return 1 if incomplete else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("runs_csv", type=Path, nargs="?")
    ap.add_argument("--set")
    ap.add_argument("--criteria", type=Path)
    ap.add_argument("--selfcheck", action="store_true")
    ap.add_argument("--prereg-selfcheck", type=Path, metavar="FILE",
                    help="selfcheck with FILE's level, resamples and seed, plus the identical-arms control (M4-13)")
    ap.add_argument("--bench", action="store_true", help="runs_csv is bench.csv")
    ap.add_argument("--headroom", action="store_true", help="runs_csv is the runs.csv with S1 rows")
    args = ap.parse_args(argv)
    if args.selfcheck:
        bad = analyze_selfcheck.selfcheck(json.loads((args.criteria or DEFAULT_CRITERIA).read_text()), RULES)
        print("\n".join(f"FAIL {line}" for line in bad) or "selfcheck passed")
        return 1 if bad else 0
    if args.prereg_selfcheck:
        try:
            crit = json.loads(args.prereg_selfcheck.read_text())
            bad = analyze_selfcheck.prereg_selfcheck(crit, RULES)
        except (OSError, ValueError, KeyError) as err:
            print(f"refused: {err!r}")
            return 1
        print("\n".join(f"FAIL {line}" for line in bad) or "prereg selfcheck passed")
        return 1 if bad else 0
    if args.bench or args.headroom:
        default = "G1_bench.json" if args.bench else "S1_headroom.json"
        args.criteria = args.criteria or PROJECT / "prereg" / default
        if not (args.runs_csv and args.runs_csv.is_file() and args.criteria.is_file()):
            print("refused: the input file or the criteria file is not a file")
            return 1
        return (analyze_modes.run_bench(args, judge_g1) if args.bench
                else analyze_modes.run_headroom(args, table8_actions))
    if not (args.runs_csv and args.set and args.criteria):
        ap.error("runs_csv, --set and --criteria are required without --selfcheck")
    if not args.runs_csv.is_file() or not args.criteria.is_file():
        print("refused: runs_csv or criteria file is not a file")
        return 1
    return run_analysis(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
