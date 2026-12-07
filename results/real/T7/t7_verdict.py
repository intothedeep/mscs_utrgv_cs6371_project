"""T7 screen verdict, exactly as prereg/T7_screen.json defines it (D-055, D-057). numpy only (D-011).

Reads saved outputs only: results/real/runs.csv, runs/T7/*/{manifest.json,check_result.json,stdout.log,queries.csv},
results/real/S0v2/invariance.json, results/real/S1/{prereg_rule_inputs.json,headroom_prereg_rule.json},
runs/SMK pinned manifests (D-054).

Run from the project folder:
    OMP_NUM_THREADS=1 timeout 300 uv run python results/real/T7/t7_verdict.py
Writes results/real/T7/T7_verdict.json and results/real/T7/T7_contrasts.csv.

Order is binding (no_verdict_states.rule): sha refusal, then every no-verdict check, then statistics.
A no-verdict state stops before any Delta, sigma, X_d or collapse flag is computed, so a rerun under
the same criteria file stays allowed. One file: the gate, the verdict and the report-only block share
the cell table, and splitting would only pass it around (rules/development/code.md, one responsibility).
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CRITERIA = ROOT / "prereg" / "T7_screen.json"
T7_PARAMS = ROOT / "prereg" / "params_qmap_t7.json"
S0_CRITERIA = ROOT / "prereg" / "S0_invariance.json"
RUNS_CSV = ROOT / "results" / "real" / "runs.csv"
RUNS_DIR = ROOT / "runs"
S0V2_FILE = ROOT / "results" / "real" / "S0v2" / "invariance.json"
S1_RULE_INPUTS = ROOT / "results" / "real" / "S1" / "prereg_rule_inputs.json"
S1_HEADROOM = ROOT / "results" / "real" / "S1" / "headroom_prereg_rule.json"
SMK_PINNED = "SMK/20261116-230216_qmap_{d}_s1001/manifest.json"   # input.excluded, D-054
OUT_JSON = HERE / "T7_verdict.json"
OUT_CSV = HERE / "T7_contrasts.csv"

ARMS = ("cpfa", "qmap-ref", "qmap-t7")
IS_METRICS_RE = re.compile(r"^IS_METRICS .*?\bn_travel_pickups=(\d+)", re.M)
SMK_KEYS = ("cpfa_attributes", "xml_sha", "layout_sha", "lib_sha")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text())


def num(text: str | None) -> float:
    """Empty CSV cell -> NaN."""
    return float(text) if text not in (None, "") else float("nan")


def py(x: object) -> object:
    """numpy scalars and NaN to plain JSON values."""
    if isinstance(x, dict):
        return {k: py(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [py(v) for v in x]
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return None if math.isnan(float(x)) else float(x)
    return x


def write_json(payload: dict) -> None:
    OUT_JSON.write_text(json.dumps(py(payload), indent=2) + "\n")


# ---------------------------------------------------------------- step 0: refusal on criteria sha

def refuse_on_sha(set_name: str) -> str:
    crit_sha = sha256(CRITERIA)
    manifests = sorted((RUNS_DIR / set_name).glob("*/manifest.json"))
    if not manifests:
        sys.exit(f"REFUSE: no manifest under runs/{set_name}")
    shas = {load_json(m).get("prereg_sha") for m in manifests}
    if shas != {crit_sha}:
        sys.exit(f"REFUSE: criteria sha256 {crit_sha} of prereg/T7_screen.json differs from the "
                 f"manifest prereg_sha values {sorted(map(str, shas))}. No output written")
    return crit_sha


# ---------------------------------------------------------------- inputs

def seed_blocks(crit: dict) -> dict[str, list[int]]:
    blocks = {}
    for d, b in crit["seeds"].items():
        if isinstance(b, dict):
            seeds = list(range(b["first"], b["last"] + 1))
            assert len(seeds) == b["N"], f"seed block {d}: N {b['N']} != {len(seeds)}"
            blocks[d] = seeds
    return blocks


def expected_attributes(crit: dict) -> dict[str, dict[str, str]]:
    """arms.<arm>.cpfa_attributes_exact and arms.attribute_check. Values are strings, as in manifests."""
    rates = {k: str(v) for k, v in crit["arms"]["xml10_rates_all_arms"].items()}
    # From the sha-pinned criteria file, not from the params file that wrote the runs (no circular check).
    t7_value = str(crit["arms"]["qmap-t7"]["SenseOnTravel"])
    params_file = load_json(T7_PARAMS)
    assert params_file == {"SenseOnTravel": 1}, f"prereg/params_qmap_t7.json is {params_file}, not {{SenseOnTravel: 1}}"
    return {"cpfa": {**rates, "InformedSearch": "0"},
            "qmap-ref": {**rates, "InformedSearch": "1"},
            "qmap-t7": {**rates, "InformedSearch": "1", "SenseOnTravel": t7_value}}


def read_rows() -> list[dict[str, str]]:
    with RUNS_CSV.open(newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- step 1: no-verdict checks

def check_cells(rows: list[dict], set_name: str, blocks: dict, warn_passes: bool
                ) -> tuple[dict, list, list, dict]:
    """missing_cell: exactly one row per (arm, distribution, seed), check result passing. Returns cells, problems."""
    by_cell: dict[tuple, list[dict]] = {}
    notes = []
    for r in rows:
        if r["set"] != set_name or r["arm"] not in ARMS:
            continue
        d, s = r["distribution"], int(r["seed"])
        if d not in blocks or s not in blocks[d]:
            notes.append(f"row outside the seed blocks ignored: {r['run_id']}")
            continue
        by_cell.setdefault((r["arm"], d, s), []).append(r)
    cells, problems, checker = {}, [], {"counts": {"PASS": 0, "WARN": 0, "FAIL": 0},
                                        "checker_sha256": set(), "rule_versions": set()}
    for arm in ARMS:
        for d, seeds in blocks.items():
            for s in seeds:
                found = by_cell.get((arm, d, s), [])
                tag = f"{arm}/{d}/s{s}"
                if len(found) != 1:
                    problems.append(f"{tag}: {len(found)} rows ({'missing' if not found else 'duplicate'})")
                    continue
                r = found[0]
                folder = RUNS_DIR / set_name / r["run_id"]
                res_path, man_path = folder / "check_result.json", folder / "manifest.json"
                if not res_path.is_file() or not man_path.is_file():
                    problems.append(f"{tag}: check_result.json or manifest.json absent ({r['run_id']})")
                    continue
                res = load_json(res_path)
                checker["counts"][res["verdict"]] += 1
                checker["checker_sha256"].add(res["checker_sha256"])
                checker["rule_versions"].add(res["rule_version"])
                if not (res["verdict"] == "PASS" or (res["verdict"] == "WARN" and warn_passes)):
                    problems.append(f"{tag}: check {res['verdict']} ({r['run_id']})")
                    continue
                man = load_json(man_path)
                ident = (man["set"], man["arm"], man["distribution"], int(man["seed"]))
                if ident != (set_name, arm, d, s):
                    problems.append(f"{tag}: manifest identity {ident} ({r['run_id']})")
                    continue
                if r["complete"] != "1":
                    notes.append(f"{tag}: complete = {r['complete']} with a passing check ({r['run_id']})")
                if res["verdict"] == "WARN":
                    notes.append(f"{tag}: WARN counted as pass (check_warn_counts_as_pass) ({r['run_id']})")
                cells[(arm, d, s)] = (r, man)
    checker = {k: (sorted(v) if isinstance(v, set) else v) for k, v in checker.items()}
    return cells, problems, notes, checker


def check_build(cells: dict, code_version: str) -> tuple[list, list]:
    commits = {m["git_commit"] for _, m in cells.values()} | {r["code_commit"] for r, _ in cells.values()}
    dirty = [r["run_id"] for r, m in cells.values() if int(m["git_dirty"]) != 0 or r["git_dirty"] != "0"]
    wrong_v = [r["run_id"] for r, m in cells.values() if m.get("code_version") != code_version]
    problems = []
    if len(commits) > 1:
        problems.append(f"more than one code_commit: {sorted(commits)}")
    if dirty:
        problems.append(f"git_dirty = 1: {dirty}")
    if wrong_v:
        problems.append(f"code_version not {code_version}: {wrong_v}")
    return problems, sorted(commits)


def check_attributes(cells: dict, expected: dict) -> list:
    problems = []
    for (arm, d, s), (r, m) in sorted(cells.items()):
        got, want = m["params"]["cpfa_attributes"], expected[arm]
        extra = sorted(set(got) - set(want))
        missing = sorted(set(want) - set(got))
        diff = sorted(k for k in set(got) & set(want) if got[k] != want[k])
        if extra or missing or diff:
            problems.append({"run_id": r["run_id"], "extra": extra, "missing": missing, "different": diff})
    return problems


def check_s0v2(rows: list[dict], t7_commits: list, code_version: str) -> list:
    s0 = load_json(S0_CRITERIA)
    inv = load_json(S0V2_FILE)
    n_pairs = s0["step_2_invariance"]["primary_contrast"]["n_pairs"]
    problems = []
    if not (inv["pairs_total"] == n_pairs and inv["pairs_pass"] == n_pairs and inv["pairs_equal"] == n_pairs):
        problems.append(f"invariance.json pairs {inv['pairs_pass']} pass of {inv['pairs_total']}, need {n_pairs} of {n_pairs}")
    if inv["criteria_sha256"] != sha256(S0_CRITERIA):
        problems.append("invariance.json criteria_sha256 differs from prereg/S0_invariance.json")
    s0v2 = [r for r in rows if r["set"] == "S0v2"]
    commits = {r["code_commit"] for r in s0v2}
    if len(s0v2) != 2 * n_pairs:
        problems.append(f"runs.csv has {len(s0v2)} S0v2 rows, expected {2 * n_pairs}")
    if len(t7_commits) != 1 or commits != set(t7_commits):
        problems.append(f"S0v2 commits {sorted(commits)} differ from the screen commit {t7_commits}")
    if any(r["git_dirty"] != "0" for r in s0v2):
        problems.append("an S0v2 row has git_dirty = 1")
    # The vendor arm is the vendor build (manifest code_version "vendor"), so only our cpfa arm must be v5.
    versions = {load_json(RUNS_DIR / "S0v2" / r["run_id"] / "manifest.json").get("code_version")
                for r in s0v2 if r["arm"] == "cpfa"}
    if versions != {code_version}:
        problems.append(f"S0v2 cpfa code_version {sorted(map(str, versions))}, need {code_version}")
    return problems


def check_control(cells: dict, rows: list[dict]) -> tuple[list, list, int, list]:
    """control_mismatch (D-046). Valid S1 run: complete = 1 and not dropped by the S1 check rule.
    runs/S1 holds no check_result.json, so the S1 drop list comes from results/real/S1/prereg_rule_inputs.json."""
    dropped = load_json(S1_RULE_INPUTS)["dropped_run"]
    dropped = set([dropped] if isinstance(dropped, str) else dropped)
    s1 = {}
    for r in rows:
        if r["set"] == "S1" and r["arm"] == "cpfa" and r["complete"] == "1":
            s1.setdefault((r["distribution"], int(r["seed"])), []).append(r)
    mismatch, info, n_compared = [], [], 0
    for (arm, d, s), (r, _) in sorted(cells.items()):
        if arm != "cpfa":
            continue
        for q in s1.get((d, s), []):
            pair = {"distribution": d, "seed": s, "t7_collected": int(num(r["collected"])),
                    "s1_collected": int(num(q["collected"])), "s1_run": q["run_id"]}
            if q["run_id"] in dropped:
                info.append({**pair, "why": "S1 run dropped by its own check rule, not a valid run"})
                continue
            n_compared += 1
            if pair["t7_collected"] != pair["s1_collected"]:
                mismatch.append(pair)
    return mismatch, info, n_compared, sorted(dropped)


def check_switch(cells: dict, blocks: dict) -> tuple[bool, int, int]:
    pairs = [(d, s) for d, seeds in blocks.items() for s in seeds
             if ("qmap-t7", d, s) in cells and ("qmap-ref", d, s) in cells]
    same = [p for p in pairs if cells[("qmap-t7",) + p][0]["collected"] == cells[("qmap-ref",) + p][0]["collected"]]
    n_all = sum(len(v) for v in blocks.values())
    return len(pairs) == n_all and len(same) == n_all, len(same), len(pairs)


def check_xd_defined(cells: dict, blocks: dict, dists: list[str]) -> list[str]:
    undefined = []
    for d in dists:
        zero = [s for s in blocks[d] if ("cpfa", d, s) in cells and num(cells[("cpfa", d, s)][0]["share_pheromone"]) == 0.0]
        if not zero:
            undefined.append(d)
    return undefined


# ---------------------------------------------------------------- step 2: statistics

def column(cells: dict, arm: str, d: str, seeds: list[int], name: str) -> np.ndarray:
    return np.array([num(cells[(arm, d, s)][0][name]) for s in seeds], dtype=float)


def bootstrap(rng, diff: np.ndarray, n_res: int, level: float) -> tuple[float, float]:
    idx = rng.integers(0, diff.size, size=(n_res, diff.size))
    means = diff[idx].mean(axis=1)
    tail = (1.0 - level) / 2.0 * 100.0
    lo, hi = np.percentile(means, [tail, 100.0 - tail])
    return float(lo), float(hi)


def sign_test(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0   # n_zero
    return sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n


def parse_leading_factor(text: str) -> float:
    """X_d text starts '0.6 * mean ...'."""
    return float(re.match(r"\s*([0-9.]+)\s*\*", text).group(1))


def parse_alpha(text: str) -> float:
    """fails_when text is 'p < 0.05'."""
    return float(re.search(r"p\s*<\s*([0-9.]+)", text).group(1))


def stats_and_verdict(crit: dict, cells: dict, blocks: dict) -> tuple:
    st, pr, iv = crit["statistics"], crit["pass_rule"], crit["interval_settings"]
    assert iv["interval"] == "percentile_bootstrap" and iv["rng"] == "numpy.random.default_rng"
    rng = np.random.default_rng(iv["bootstrap_seed"])   # one generator, created once
    n_res, level = iv["n_resamples"], iv["interval_level"]

    coll = {(a, d): column(cells, a, d, blocks[d], "collected") for a in ARMS for d in blocks}
    sigma = {d: float(np.std(coll[("cpfa", d)], ddof=1)) for d in blocks}
    n10 = st["detectable_10"]["N"]
    assert n10 == len(blocks["random"])
    # statistics.detectable_10.formula: 2.8 * sqrt(2) * sigma_cpfa_random / sqrt(10)
    detectable_10 = 2.8 * math.sqrt(2.0) * sigma["random"] / math.sqrt(n10)
    # statistics.delta_d.formula: 2 * sigma_cpfa_d * sqrt(2 / N_d)
    delta_d = {d: 2.0 * sigma[d] * math.sqrt(2.0 / n) for d, n in st["delta_d"]["N_d"].items()}
    for d, n in st["delta_d"]["N_d"].items():
        assert n == len(blocks[d])

    c2_dists = pr["C2_no_harm"]["applies_to"]
    order = [("C1", "random", "qmap-t7", "qmap-ref", detectable_10)]
    order += [("C2", d, "qmap-t7", "cpfa", -delta_d[d]) for d in c2_dists]
    order += [("R_t7_vs_ref", d, "qmap-t7", "qmap-ref", None) for d in ("powerlaw", "clustered")]
    order += [("R_t7_vs_cpfa", "random", "qmap-t7", "cpfa", None)]
    order += [("R_ref_vs_cpfa", d, "qmap-ref", "cpfa", None) for d in blocks]   # random, powerlaw, clustered
    contrasts = []
    for cid, d, a, b, line in order:   # interval_settings.order: fixed here
        diff = coll[(a, d)] - coll[(b, d)]
        lo, hi = bootstrap(rng, diff, n_res, level)
        delta = float(diff.mean())
        row = {"id": cid, "kind": "primary" if cid in ("C1", "C2") else "report_only", "distribution": d,
               "a": a, "b": b, "N": int(diff.size), "delta": delta, "ci_low": lo, "ci_high": hi,
               "line": line, "passes": None if line is None else bool(delta >= line),
               "near_line": None if line is None else bool(lo < line < hi),
               "per_seed_diff": diff.tolist(), "wins_losses_ties": [int((diff > 0).sum()), int((diff < 0).sum()), int((diff == 0).sum())]}
        contrasts.append(row)

    c3 = pr["C3_collapse_guard"]
    factor, alpha = parse_leading_factor(c3["X_d"]), parse_alpha(c3["fails_when"])
    c3_out = {}
    for d in c3["applies_to"]:
        sp = column(cells, "cpfa", d, blocks[d], "share_pheromone")
        x_d = factor * float(coll[("cpfa", d)][sp == 0.0].mean())
        flags = {a: coll[(a, d)] < x_d for a in ARMS}
        b = int((~flags["cpfa"] & flags["qmap-t7"]).sum())
        c = int((flags["cpfa"] & ~flags["qmap-t7"]).sum())
        p = sign_test(b, c)
        c3_out[d] = {"X_d": x_d, "n_cpfa_pheromone_zero": int((sp == 0.0).sum()), "b": b, "c": c, "n": b + c,
                     "p": p, "alpha": alpha, "passes": bool(not p < alpha),
                     "flagged_runs": {a: int(flags[a].sum()) for a in ARMS},
                     "flagged_seeds": {a: [s for s, f in zip(blocks[d], flags[a]) if f] for a in ARMS}}

    c1 = contrasts[0]
    c2 = {r["distribution"]: r for r in contrasts if r["id"] == "C2"}
    verdict = {"C1": {"passes": c1["passes"], "delta": c1["delta"], "line": detectable_10,
                      "ci": [c1["ci_low"], c1["ci_high"]], "near_line": c1["near_line"]},
               "C2": {"passes": all(r["passes"] for r in c2.values()),
                      "per_distribution": {d: {"passes": r["passes"], "delta": r["delta"], "line": r["line"],
                                               "ci": [r["ci_low"], r["ci_high"]], "near_line": r["near_line"]}
                                           for d, r in c2.items()}},
               "C3": {"passes": all(v["passes"] for v in c3_out.values()), "per_distribution": c3_out}}
    failed = [k for k in ("C1", "C2", "C3") if not verdict[k]["passes"]]
    failed_where = {"C1": ["random"] if "C1" in failed else [],
                    "C2": [d for d, r in c2.items() if not r["passes"]],
                    "C3": [d for d, v in c3_out.items() if not v["passes"]]}
    lines = {"sigma_cpfa": sigma, "detectable_10": detectable_10, "delta_d_T7": delta_d}
    return ("PASS" if not failed else "FAIL"), verdict, failed, failed_where, lines, contrasts, coll


# ---------------------------------------------------------------- step 3: report-only (prereg report_only)

def travel_pickups(run_dir: Path, manifest: dict) -> tuple[float, str, int | None]:
    """needs_fields n_travel_pickups: manifest, else stdout.log IS_METRICS, else queries.csv proxy."""
    m_val = manifest.get("params", {}).get("n_travel_pickups")
    log = run_dir / "stdout.log"
    hit = IS_METRICS_RE.search(log.read_text()) if log.is_file() else None
    s_val = int(hit.group(1)) if hit else None
    if m_val is not None:
        return float(m_val), "manifest", s_val
    if s_val is not None:
        return float(s_val), "stdout", s_val
    with (run_dir / "queries.csv").open(newline="") as f:
        q = list(csv.DictReader(f))
    last = {}
    for i, r in enumerate(q):
        last[r["robot"]] = i
    proxy = sum(1 for i, r in enumerate(q) if r["reached"] == "0" and last[r["robot"]] != i)
    return float(proxy), "proxy", s_val


def report_only(crit: dict, cells: dict, blocks: dict, c3_out: dict, set_name: str) -> tuple[dict, dict]:
    out = {}
    tp, sources, diffs = {}, {}, []
    for (arm, d, s), (r, m) in cells.items():
        val, src, s_val = travel_pickups(RUNS_DIR / set_name / r["run_id"], m)
        tp[(arm, d, s)] = val
        sources[src] = sources.get(src, 0) + 1
        if src == "manifest" and s_val is not None and s_val != val:
            diffs.append({"run_id": r["run_id"], "manifest": val, "stdout": s_val})
        if src == "manifest" and s_val is None:
            diffs.append({"run_id": r["run_id"], "manifest": val, "stdout": None})
    out["n_travel_pickups"] = {
        "sources": sources, "manifest_vs_stdout_differences": diffs,
        "per_arm": {a: {d: {"mean": float(np.mean(v)), "min": float(np.min(v)), "max": float(np.max(v))}
                        for d in blocks for v in [np.array([tp[(a, d, s)] for s in blocks[d]])]} for a in ARMS}}

    def ratio(a, d, num_col, den_col):
        return float(column(cells, a, d, blocks[d], num_col).sum() / column(cells, a, d, blocks[d], den_col).sum())

    out["travel_search"] = {a: {d: {"search_over_travel": ratio(a, d, "search_s", "travel_s"),
                                    "travel_s_per_item": ratio(a, d, "travel_s", "collected"),
                                    "search_s_per_item": ratio(a, d, "search_s", "collected")} for d in blocks}
                            for a in ARMS}
    out["collapse_count"] = {d: {"flagged_runs": v["flagged_runs"], "b": v["b"], "c": v["c"], "X_d": v["X_d"]}
                             for d, v in c3_out.items()}
    out["n_giveup_mean"] = {a: {d: float(np.mean(column(cells, a, d, blocks[d], "n_giveup"))) for d in blocks}
                            for a in ARMS}
    out["targets_reached_share_mean"] = {
        a: {d: py(float(np.nanmean(v)) if np.isfinite(v).any() else float("nan"))
            for d in blocks for v in [column(cells, a, d, blocks[d], "targets_reached_share")]} for a in ARMS}
    out["targets_reached_share_note"] = crit["report_only"]["targets_reached_share"]

    smk = []
    for d in blocks:
        path = RUNS_DIR / SMK_PINNED.format(d=d)
        cell = cells.get(("qmap-ref", d, 1001))
        if not path.is_file() or cell is None:
            smk.append({"distribution": d, "available": False})
            continue
        pin = load_json(path)
        ref = cell[1]
        a_get = lambda m, k: m["params"]["cpfa_attributes"] if k == "cpfa_attributes" else m.get(k)
        smk.append({"distribution": d, "available": True,
                    "qmap_ref_collected": int(num(cell[0]["collected"])),
                    "smk_collected": pin.get("metrics", {}).get("collected"),
                    "differing_keys": [k for k in SMK_KEYS if a_get(pin, k) != a_get(ref, k)],
                    "smk_commit": pin.get("git_commit"), "smk_git_dirty": pin.get("git_dirty")})
    out["smk_reproduction"] = smk
    return out, tp


# ---------------------------------------------------------------- step 4: post hoc root-cause block

def post_hoc_rca(cells: dict, blocks: dict, coll: dict, tp: dict) -> dict:
    """NOT pre-registered. Post hoc, no threshold, no verdict, no bootstrap draw (the verdict generator is untouched).
    Serves fail_meaning.memo: why T7 failed or passed, per distribution."""
    out = {"label": "post hoc root-cause readings, not pre-registered, no verdict (D-055 fail_meaning.memo)"}
    per_d = {}
    for d, seeds in blocks.items():
        diff_ref = coll[("qmap-t7", d)] - coll[("qmap-ref", d)]
        pick = np.array([tp[("qmap-t7", d, s)] for s in seeds])
        col = lambda a, name: column(cells, a, d, seeds, name)
        c4 = {a: col(a, "collected_4min") for a in ARMS}
        c8 = {a: col(a, "collected_8min") for a in ARMS}
        phase = lambda a: {"0_4min": c4[a], "4_8min": c8[a] - c4[a], "8_12min": coll[(a, d)] - c8[a]}
        pt7, pref = phase("qmap-t7"), phase("qmap-ref")
        sp = col("cpfa", "share_pheromone")
        regime = {}
        for name, mask in (("cpfa_pheromone_zero", sp == 0.0), ("cpfa_pheromone_used", sp > 0.0)):
            regime[name] = {"n_seeds": int(mask.sum()),
                            "mean_t7_minus_ref": float(diff_ref[mask].mean()) if mask.any() else None,
                            "mean_t7_minus_cpfa": float((coll[("qmap-t7", d)] - coll[("cpfa", d)])[mask].mean())
                            if mask.any() else None}
        corr = (float(np.corrcoef(pick, diff_ref)[0, 1])
                if pick.std() > 0 and diff_ref.std() > 0 else None)
        per_d[d] = {
            "1_effect_sign_t7_vs_ref": {"mean": float(diff_ref.mean()), "wins": int((diff_ref > 0).sum()),
                                        "losses": int((diff_ref < 0).sum()), "ties": int((diff_ref == 0).sum())},
            "2_travel_pickup_share_of_items_t7": float(pick.sum() / coll[("qmap-t7", d)].sum()),
            "2_pearson_travel_pickups_vs_delta_ref": corr,
            "3_paired_mean_t7_minus_ref": {name: float((col("qmap-t7", name) - col("qmap-ref", name)).mean())
                                           for name in ("travel_s", "search_s", "collision_s",
                                                        "n_departures", "n_giveup")},
            "4_phase_gain_t7_minus_ref": {k: float((pt7[k] - pref[k]).mean()) for k in pt7},
            "5_by_cpfa_regime": regime,
        }
    out["per_distribution"] = per_d
    out["steps"] = [
        "1 where T7 helps or hurts: sign counts of qmap-t7 - qmap-ref per distribution (clustered only?)",
        "2 does the out-leg sense fire: travel-pickup share of items; correlation of pickups with the per-seed gain",
        "3 where the time goes: paired travel_s, search_s, collision_s, n_departures, n_giveup",
        "4 when the gain or loss happens: minutes 0-4, 4-8, 8-12",
        "5 does the cpfa pheromone regime (collapse layouts) carry the effect",
    ]
    return out


def per_seed_table(cells: dict, blocks: dict, tp: dict) -> list[dict]:
    rows = []
    for d, seeds in blocks.items():
        for s in seeds:
            rows.append({"distribution": d, "seed": s,
                         **{f"collected_{a}": int(num(cells[(a, d, s)][0]["collected"])) for a in ARMS},
                         "n_travel_pickups_qmap-t7": tp[("qmap-t7", d, s)],
                         **{f"run_{a}": cells[(a, d, s)][0]["run_id"] for a in ARMS}})
    return rows


def write_contrasts_csv(contrasts: list[dict]) -> None:
    keys = ["id", "kind", "distribution", "a", "b", "N", "delta", "ci_low", "ci_high", "line", "passes", "near_line"]
    with OUT_CSV.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(keys)
        for r in contrasts:
            w.writerow(["" if r[k] is None else r[k] for k in keys])


# ---------------------------------------------------------------- main

def main() -> None:
    crit = load_json(CRITERIA)
    set_name = crit["set"]                      # T7 (D-057, D-060). input.rows still says SMK: see deviations
    assert set_name == "T7", f"criteria key set is {set_name}, D-060 expects T7"
    crit_sha = refuse_on_sha(set_name)
    blocks = seed_blocks(crit)
    warn_passes = bool(crit.get("check_warn_counts_as_pass", False))
    code_version = crit["code"]["code_version"]
    rows = read_rows()
    header = {
        "title": "T7 screen verdict", "mock": 0, "set": set_name,
        "criteria_file": "prereg/T7_screen.json", "criteria_sha256": crit_sha,
        "script": "results/real/T7/t7_verdict.py", "script_sha256": sha256(Path(__file__)),
        "runs_csv_sha256": sha256(RUNS_CSV), "s0v2_invariance_sha256": sha256(S0V2_FILE),
        "check_warn_counts_as_pass": warn_passes,
        "rows_set_resolution": "T7 per D-060",
        "output_folder_resolution": "results/real/T7/ per D-060",
        "deviations": [
            "D-060: criteria input.rows says set = SMK, a leftover of the D-057 rename. Rows are filtered on set = T7",
            "D-060: criteria output.folder says results/real/SMK/T7_screen/ (verdict.json, contrasts.csv). Written to "
            "results/real/T7/ (T7_verdict.json, T7_contrasts.csv). Same content, other path",
            "valid S1 run (control_mismatch): runs/S1 has no check_result.json. Valid = complete 1 and not the "
            "dropped_run of results/real/S1/prereg_rule_inputs.json (S1 rule, WARN does not pass)",
            "near_line = ci_low < line < ci_high (strict)",
            "s0v2_not_passed: code_version v5 is required of the S0v2 cpfa arm only. The vendor arm manifest "
            "says code_version vendor by design. Commit and git_dirty are required of all 30 S0v2 rows",
            "report-only 'all 3 distributions' order: random, powerlaw, clustered (seeds block order)",
        ],
    }

    cells, cell_problems, notes, checker = check_cells(rows, set_name, blocks, warn_passes)
    build_problems, commits = check_build(cells, code_version)
    attr_problems = check_attributes(cells, expected_attributes(crit))
    s0v2_problems = check_s0v2(rows, commits, code_version)
    mismatch, control_info, n_control, s1_dropped = check_control(cells, rows)
    switch_fired, n_same, n_pairs = check_switch(cells, blocks)
    xd_undefined = check_xd_defined(cells, blocks, crit["pass_rule"]["C3_collapse_guard"]["applies_to"])
    states = {
        "s0v2_not_passed": s0v2_problems, "control_mismatch": mismatch, "build_mismatch": build_problems,
        "missing_cell": cell_problems, "switch_not_reached": switch_fired, "attribute_mismatch": attr_problems,
        "X_d_undefined": xd_undefined,
    }
    fired = [k for k, v in states.items() if v]
    gate = {"fired": fired, "details": states, "notes": notes, "checker": checker, "code_commit": commits,
            "n_cells_usable": len(cells), "n_cells_expected": len(ARMS) * sum(len(v) for v in blocks.values()),
            "control": {"n_pairs_compared": n_control, "s1_dropped_runs": s1_dropped, "info": control_info},
            "switch": {"pairs_identical": n_same, "pairs_present": n_pairs}}
    if fired:
        write_json({**header, "state": "no_verdict", "no_verdict_reasons": fired, "gate": gate,
                    "note": "stopped before any Delta, sigma, X_d or collapse flag (no_verdict_states.rule)"})
        print(f"STATE no_verdict: {fired}. Wrote {OUT_JSON}")
        return

    state, verdict, failed, failed_where, lines, contrasts, coll = stats_and_verdict(crit, cells, blocks)
    rep, tp = report_only(crit, cells, blocks, verdict["C3"]["per_distribution"], set_name)
    s1_sigma = load_json(S1_HEADROOM).get("distributions", {}).get("random", {}).get("sigma_collected")
    n10 = crit["statistics"]["detectable_10"]["N"]
    rep["detectable_10_preview_S1"] = {
        "label": "preview only, never the line (statistics.detectable_10.preview_label)",
        "sigma_S1_random": s1_sigma,
        "value": None if s1_sigma is None else 2.8 * math.sqrt(2.0) * s1_sigma / math.sqrt(n10)}
    write_contrasts_csv(contrasts)
    write_json({**header, "state": state, "failed_conditions": failed, "failed_where": failed_where,
                "action": crit["fail_meaning"]["action"] if state == "FAIL" else crit["pass_meaning"],
                "verdict": verdict, "lines": lines, "contrasts": contrasts, "report_only": rep,
                "post_hoc_rca": post_hoc_rca(cells, blocks, coll, tp),
                "per_seed": per_seed_table(cells, blocks, tp), "gate": gate})
    print(f"STATE {state}. failed {failed} {failed_where}. Wrote {OUT_JSON} and {OUT_CSV}")


if __name__ == "__main__":
    main()
