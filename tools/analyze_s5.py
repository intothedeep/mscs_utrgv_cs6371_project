"""Verdict writer of set S5 (prereg/S5_ablation.json, D-092). The only writer of an S5 verdict.

Usage: analyze_s5.py [--criteria prereg/S5_ablation.json] [--runs-csv results/real/runs.csv]
       analyze_s5.py --selfcheck    (hand cases on in-memory arrays, before any run)
Writes to <runs.csv folder>/S5/: verdict.json, improvement.csv (R1, S3 layout), contrasts.csv, analyze_log.txt.
Refuses before any mean when: the level rule of the criteria file is broken, results/real/S5/precheck.json is absent
or not set_state checked, or a run manifest prereg_sha differs from the sha256 of the criteria file.
Reuses tools/analyze.py: bootstrap_interval, decide, compare (R1 with S3 rules), sigma, wilcoxon and holm.
Every level, count, seed and multiplier is read from the criteria file. Exit 1 on a refusal or an incomplete set.
Statistics are numpy only (D-011). Report-only readings never change a word.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

import analyze
import check_result
import run_io
import schema as S
from analyze_io import CRIT_SET, PROJECT, load_rows, pick_cells, provenance, rel, sha256_of

__all__ = ["main"]

DEFAULT_CRITERIA = PROJECT / "prereg" / "S5_ablation.json"
DEFAULT_RUNS_CSV = PROJECT / "results" / "real" / "runs.csv"
PRECHECK_FILE, PRECHECK_OK = "precheck.json", "checked"
NONE_WORD = "none"            # a word of the primary family (criteria decision_rule.primary_family_RQ3.words)
LEVEL_TOL = 1e-12
Cells = dict[tuple[str, str, int], dict[str, str]]


# ---- pure ------------------------------------------------------------------------

def seed_range(crit: dict, distribution: str) -> range:
    seeds = crit["seeds"][distribution]
    return range(seeds["first"], seeds["last"] + 1)


def level_problem(crit: dict) -> str | None:
    """The level rule of the criteria file: 1 - family_alpha / n_intervals, n_intervals counted from the file."""
    fam = crit["contrasts"]["primary_family_RQ3"]
    rule = crit["decision_rule"]["primary_family_RQ3"]
    n_contrasts = sum(isinstance(v, dict) and "a" in v for v in fam.values())
    counted = n_contrasts * sum(isinstance(v, dict) and "N" in v for v in crit["seeds"].values())
    want = 1.0 - rule["family_alpha"] / fam["n_intervals"]
    if counted != fam["n_intervals"]:
        return f"n_intervals is {fam['n_intervals']}, the file holds {counted} primary intervals"
    if abs(rule["interval_level"] - want) > LEVEL_TOL:
        return f"interval_level is {rule['interval_level']}, the rule 1 - family_alpha / n_intervals gives {want}"
    return None


def paired(cells: Cells, metric: str, arm_a: str, arm_b: str, distribution: str, seeds: range
           ) -> tuple[list[int], np.ndarray, np.ndarray]:
    """Seeds with a kept run in both arms, and the metric of each arm over them."""
    found = [s for s in seeds if (arm_a, distribution, s) in cells and (arm_b, distribution, s) in cells]
    def column(arm: str) -> np.ndarray:
        return np.array([float(cells[(arm, distribution, s)][metric]) for s in found])

    return found, column(arm_a), column(arm_b)


def control_sigma(cells: Cells, crit: dict, distribution: str) -> float | None:
    """noise_line.sigma_rule: sample sd (ddof 1) of the control arm's kept runs in the distribution (D-045)."""
    src = crit["noise_line"]["sigma_source"]
    values = [float(r[src["column"]]) for (arm, d, _), r in cells.items()
              if arm == src["arm"] and d == distribution]
    return float(np.std(values, ddof=1)) if len(values) >= 2 else None


def line_d(crit: dict, sigma: float | None, n_pairs: int) -> float | None:
    """decision_rule line_d: multiplier * (stand-in factor * sigma) / sqrt(N_d)."""
    noise = crit["noise_line"]
    if sigma is None:
        return None
    return noise["multiplier"] * analyze.SIGMA_DIFF_FACTORS[noise["sigma_diff_stand_in"]] * sigma / math.sqrt(n_pairs)


def primary_word(low: float, high: float, rules: dict[str, str], line: float | None) -> str:
    """gain and loss first. none only when neither holds and the whole interval lies inside the line."""
    word = analyze.decide(low, high, rules)
    if rules[word] == analyze.OTHERWISE and line is not None and -line <= low and high <= line:
        return NONE_WORD
    return word


def sign_test_p(only_control: int, only_arm: int) -> float:
    """Exact one-sided binomial: the control has more collapses than the arm, over the discordant seeds (D-047 c)."""
    n = only_control + only_arm
    return sum(math.comb(n, k) for k in range(only_control, n + 1)) / 2 ** n


def collapse_block(cells: Cells, crit: dict, distribution: str) -> dict[str, Any]:
    """Report-only: flagged runs per arm and the sign test against the control (D-047 b, c)."""
    cfg, metric = crit["collapse"], crit["primary_metric"]["column"]
    control = crit["noise_line"]["sigma_source"]["arm"]
    quiet = [float(r[metric]) for (arm, d, _), r in cells.items()
             if arm == control and d == distribution and r[S.C.share_pheromone] not in ("", None)
             and float(r[S.C.share_pheromone]) == 0.0]
    if not quiet:
        return {"x_d": None, "note": "no control run with share_pheromone 0"}
    x_d = cfg["factor"] * float(np.mean(quiet))
    flagged = {arm: {s for (a, d, s), r in cells.items() if a == arm and d == distribution and float(r[metric]) < x_d}
               for arm in crit["arms"]["list"]}
    out: dict[str, Any] = {"x_d": x_d, "flagged_n": {a: len(f) for a, f in flagged.items()}, "sign_test": {}}
    for arm in crit["arms"]["list"]:
        if arm == control:
            continue
        both = {s for s in seed_range(crit, distribution)
                if (arm, distribution, s) in cells and (control, distribution, s) in cells}
        only_control = len((flagged[control] & both) - flagged[arm])
        only_arm = len((flagged[arm] & both) - flagged[control])
        enough = only_control + only_arm >= cfg["min_discordant"]
        out["sign_test"][arm] = {"control_only": only_control, "arm_only": only_arm,
                                 "p": sign_test_p(only_control, only_arm) if enough else None}
    return out


def share_means(cells: Cells, crit: dict, distribution: str) -> dict[str, dict[str, float]]:
    out = {}
    for arm in crit["arms"]["list"]:
        runs = [r for (a, d, _), r in cells.items() if a == arm and d == distribution]
        out[arm] = {col.removeprefix("share_"): float(np.mean([float(r[col]) for r in runs if r[col] != ""]))
                    for col in analyze.SHARE_BRANCHES if any(r[col] != "" for r in runs)}
    return out


def r1_criteria(crit: dict, distribution: str) -> dict:
    """The S3-shaped criteria dict that analyze.compare reads, for R1 in one distribution."""
    r1 = crit["contrasts"]["replication_family_RQ1"]["R1"]
    rule = crit["decision_rule"]["replication_family_RQ1"]
    seeds = crit["seeds"][distribution]
    return {CRIT_SET: crit[CRIT_SET], "primary_metric": crit["primary_metric"],
            "primary_contrast": {"treatment_arm": r1["a"], "control_arm": r1["b"], "distributions": [distribution],
                                 "seeds": {"first": seeds["first"], "last": seeds["last"]}, "n_pairs": seeds["N"]},
            "decision_rule": {k: rule[k] for k in ("n_resamples", "bootstrap_seed", "interval_level")},
            "verdict": crit["decision_rule"]["verdict"], "noise_line": crit["noise_line"]}


# ---- file-free self-check --------------------------------------------------------

def selfcheck(crit: dict) -> list[str]:
    """Failure lines on in-memory arrays. Level, count and seed come from the criteria file. Empty = pass.

    Hand values: a constant shift of +10 gives the difference interval [10, 10] at any level, so gain.
    A shift of -10 gives loss. Identical arms give [0, 0]: none when a positive line exists, else not resolved.
    A +-50 swing around equal means gives an interval that holds 0 and is wider than a line of 1: not resolved.
    The sign test with 5 control-only discordant seeds: p = 1 / 2^5 = 0.03125. line_d at sigma 10, N 100:
    2.8 * sqrt(2) * 10 / sqrt(100) = 3.9598."""
    rule = crit["decision_rule"]["primary_family_RQ3"]
    words, bad = rule["words"]["rules"], []
    base = 100.0 + 5.0 * np.arange(20)
    flat, swing = np.full(20, 100.0), np.tile([150.0, 50.0], 10)
    fallback = next(w for w, text in words.items() if text == analyze.OTHERWISE)

    def word(treatment: np.ndarray, control: np.ndarray, line: float | None) -> str:
        lo, hi = analyze.bootstrap_interval(control, treatment, rule["n_resamples"], rule["bootstrap_seed"],
                                            rule["interval_level"])[2:]
        return primary_word(lo, hi, words, line)

    cases = [("shift +10", word(base + 10, base, 1.0), "gain"), ("shift -10", word(base - 10, base, 1.0), "loss"),
             ("identical, line 1", word(base, base, 1.0), NONE_WORD),
             ("identical, no line", word(base, base, None), fallback),
             ("swing +-50, line 1", word(swing, flat, 1.0), fallback)]
    bad += [f"case {name}: word {got!r}, hand value {want!r}" for name, got, want in cases if got != want]
    problem = level_problem(crit)
    if problem:
        bad.append(f"level rule: {problem}")
    if abs(sign_test_p(5, 0) - 0.03125) > LEVEL_TOL:
        bad.append(f"sign test: p {sign_test_p(5, 0)}, hand value 0.03125")
    got_line = line_d(crit, 10.0, 100)
    if got_line is None or abs(got_line - 2.8 * math.sqrt(2) * 10.0 / 10.0) > 1e-9:
        bad.append(f"line_d: {got_line}, hand value {2.8 * math.sqrt(2)}")
    s3 = json.loads((PROJECT / "prereg" / "S3_eval.json").read_text())
    r1 = crit["decision_rule"]["replication_family_RQ1"]
    for key, s3_value in (("interval_level", s3["decision_rule"]["interval_level"]),
                          ("n_resamples", s3["decision_rule"]["n_resamples"])):
        if r1[key] != s3_value:
            bad.append(f"R1 {key} is {r1[key]}, S3 has {s3_value}")
    if crit["decision_rule"]["verdict"] != s3["verdict"]:
        bad.append("R1 verdict texts differ from prereg/S3_eval.json")
    if crit["noise_line"]["multiplier"] != s3["noise_line"]["multiplier"]:
        bad.append("noise_line multiplier differs from prereg/S3_eval.json")
    return bad


# ---- readings --------------------------------------------------------------------

def contrast_row(cells: Cells, crit: dict, name: str, arm_a: str, arm_b: str, distribution: str,
                 primary: bool) -> dict[str, Any]:
    """One contrast in one distribution. A primary contrast gets a word at its adjusted level."""
    metric, n_expected = crit["primary_metric"]["column"], crit["seeds"][distribution]["N"]
    found, a, b = paired(cells, metric, arm_a, arm_b, distribution, seed_range(crit, distribution))
    row: dict[str, Any] = {"contrast": name, "a": arm_a, "b": arm_b, S.C.distribution: distribution,
                           "n_pairs_expected": n_expected, "n_pairs": len(found),
                           "missing_cells": [f"MISSING seed={s}" for s in seed_range(crit, distribution) if s not in found]}
    if len(found) < 2:
        return {**row, "word": analyze.INCOMPLETE}
    rr = crit["decision_rule"]["replication_family_RQ1"]       # report-only intervals and the unadjusted 95 %
    un_lo, un_hi = analyze.bootstrap_interval(b, a, rr["n_resamples"], rr["bootstrap_seed"], rr["interval_level"])[2:]
    row.update(mean_a=float(a.mean()), mean_b=float(b.mean()), diff_mean=float((a - b).mean()),
               observed_paired_sd=float(np.std(a - b, ddof=1)), report_level=rr["interval_level"],
               report_ci_low=un_lo, report_ci_high=un_hi, word="", paired_differences=(a - b).tolist())
    if not primary:
        return row
    rule = crit["decision_rule"]["primary_family_RQ3"]
    lo, hi = analyze.bootstrap_interval(b, a, rule["n_resamples"], rule["bootstrap_seed"], rule["interval_level"])[2:]
    sigma = control_sigma(cells, crit, distribution)
    line = line_d(crit, sigma, n_expected)
    word = analyze.INCOMPLETE if len(found) < n_expected else primary_word(lo, hi, rule["words"]["rules"], line)
    row.update(level=rule["interval_level"], ci_low=lo, ci_high=hi, line_d=line, sigma_control=sigma, word=word)
    return row


def run(args: argparse.Namespace) -> int:
    crit = json.loads(args.criteria.read_text())
    problem = level_problem(crit)
    if problem:
        print(f"refused: {problem}")
        return 1
    out = args.runs_csv.parent / crit[CRIT_SET]
    refusal = run_io.out_kind_refusal(out, False)
    precheck = out / PRECHECK_FILE
    if refusal or not precheck.is_file() or json.loads(precheck.read_text()).get("set_state") != PRECHECK_OK:
        print(f"refused: {refusal or f'{rel(precheck)} is absent or not set_state {PRECHECK_OK}'}")
        return 1
    try:
        rows, is_mock = load_rows(args.runs_csv, crit)
        runs_root = PROJECT / "runs"
        rows, notes, _ = check_result.usable_rows(rows, crit[CRIT_SET], runs_root, bool(crit["check_warn_counts_as_pass"]))
    except (ValueError, OSError) as err:
        print(f"refused: {err}")
        return 1
    picked, pick_notes = pick_cells(rows, crit, crit[CRIT_SET])
    cells: Cells = {k: v for k, v in picked.items() if k[0] in crit["arms"]["list"]}
    stray = analyze.prereg_sha_mismatch(picked, runs_root, crit[CRIT_SET], sha256_of(args.criteria))
    if stray:
        print(f"refused: run {stray[0]} carries a prereg_sha other than the sha256 of {rel(args.criteria)} "
              f"({len(stray)} such runs)")
        return 1
    fam = crit["contrasts"]["primary_family_RQ3"]
    primary = [contrast_row(cells, crit, name, v["a"], v["b"], d, True)
               for name, v in fam.items() if isinstance(v, dict) and "a" in v for d in S.DISTRIBUTIONS]
    only = [contrast_row(cells, crit, f"{p['a']} - {p['b']}", p["a"], p["b"], d, False)
            for p in crit["contrasts"]["report_only_pairs"] for d in S.DISTRIBUTIONS]
    r1 = [c for d in S.DISTRIBUTIONS if (c := analyze.compare(cells, r1_criteria(crit, d), d)) is not None]
    for c, adj in zip(r1, analyze.holm([c.stats["wilcoxon_p"] for c in r1])):
        c.stats["holm_p"] = adj
    complete = (all(r["n_pairs"] >= r["n_pairs_expected"] for r in primary + only)
                and len(r1) == len(S.DISTRIBUTIONS) and all(c.verdict != analyze.INCOMPLETE for c in r1))
    refs = {**provenance(args.criteria, Path(__file__)), "analyze_sha256": sha256_of(Path(analyze.__file__))}
    out.mkdir(parents=True, exist_ok=True)
    verdict = {"title": f"Verdicts of set {crit[CRIT_SET]}", S.C.mock: int(is_mock), CRIT_SET: crit[CRIT_SET],
               "runs_csv": rel(args.runs_csv), "runs_csv_sha256": sha256_of(args.runs_csv), **refs,
               "set_state": analyze.COMPLETE if complete else analyze.INCOMPLETE,
               "primary_family_RQ3": primary, "report_only_pairs": only,
               "replication_RQ1": [{S.C.distribution: c.distribution, "n_pairs": len(c.seeds), "verdict": c.verdict,
                                    "statistics": c.stats, "paired_differences": (c.treatment - c.control).tolist()}
                                   for c in r1],
               "report_only": {"collapse": {d: collapse_block(cells, crit, d) for d in S.DISTRIBUTIONS},
                               "branch_shares": {d: share_means(cells, crit, d) for d in S.DISTRIBUTIONS},
                               "random_cross_check_q0_vs_qmap": [
                                   s for s in seed_range(crit, "random")
                                   if ("qmap-q0", "random", s) in cells and ("qmap", "random", s) in cells
                                   and cells[("qmap-q0", "random", s)][S.C.collected] != cells[("qmap", "random", s)][S.C.collected]]},
               "notes": notes + pick_notes}
    (out / "verdict.json").write_text(json.dumps(verdict, indent=2) + "\n")
    with (out / "improvement.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=analyze.OUT_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows({S.C.distribution: c.distribution, "verdict": c.verdict,
                          **{k: c.stats[k] for k in analyze.OUT_COLUMNS if k in c.stats}} for c in r1)
    columns = ("contrast", "a", "b", S.C.distribution, "n_pairs", "mean_a", "mean_b", "diff_mean", "level", "ci_low",
               "ci_high", "line_d", "word", "report_level", "report_ci_low", "report_ci_high", "observed_paired_sd")
    with (out / "contrasts.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(primary + only)
    lines = notes + pick_notes + [f"{r['contrast']} {r[S.C.distribution]}: {r['word']}, pairs {r['n_pairs']}" for r in primary]
    lines += [f"R1 {c.distribution}: {c.verdict}, improvement {c.stats['improvement_pct']:+.2f} %" for c in r1]
    lines.append(f"SUMMARY set={crit[CRIT_SET]} set_state={verdict['set_state']} out={rel(out)}")
    print("\n".join(lines))
    (out / "analyze_log.txt").write_text("\n".join(lines) + "\n")
    return 0 if complete else 1


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--criteria", type=Path, default=DEFAULT_CRITERIA)
    ap.add_argument("--runs-csv", type=Path, default=DEFAULT_RUNS_CSV)
    ap.add_argument("--selfcheck", action="store_true", help="hand cases on in-memory arrays, reads no run")
    args = ap.parse_args(argv)
    if args.selfcheck and args.criteria.is_file():
        bad = selfcheck(json.loads(args.criteria.read_text()))
        print("\n".join(f"FAIL {line}" for line in bad) or "selfcheck passed")
        return 1 if bad else 0
    if not args.criteria.is_file() or not args.runs_csv.is_file():
        print("refused: the criteria file or runs.csv is not a file")
        return 1
    return run(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
