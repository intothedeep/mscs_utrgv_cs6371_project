"""SW screen verdict, exactly as prereg/step2_screen.json defines it (D-062 to D-066). numpy only (D-011).

Reads saved outputs only: results/real/runs.csv (sets SW, S0v2, S1, T7), runs/SW/*/{manifest.json,
check_result.json,stdout.log,run.argos,queries.csv,points.csv}, runs/S0v2 and runs/T7 manifests,
results/real/S0v2/invariance.json, results/real/S1/prereg_rule_inputs.json, results/real/T7/T7_verdict.json.

Run from the project folder:
    OMP_NUM_THREADS=1 timeout 300 uv run python results/real/SW/sw_verdict.py
Writes results/real/SW/SW_verdict.json, and SW_contrasts.csv when a verdict is reached.

Order is binding (no_verdict_states.rule): sha refusal, then every no-verdict check in the file's order,
then statistics. A no-verdict state stops before any Delta, sigma, X_d or collapse flag is computed.
Pattern: results/real/T7/t7_verdict.py. One file, since the gate, verdict and report share the cell table.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
import traceback
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CRITERIA_REL = "prereg/step2_screen.json"
CRITERIA = ROOT / CRITERIA_REL
S0_CRITERIA = ROOT / "prereg" / "S0_invariance.json"
RUNS_CSV = ROOT / "results" / "real" / "runs.csv"
RUNS_DIR = ROOT / "runs"
S0V2_FILE = ROOT / "results" / "real" / "S0v2" / "invariance.json"
S1_RULE_INPUTS = ROOT / "results" / "real" / "S1" / "prereg_rule_inputs.json"
T7_VERDICT = ROOT / "results" / "real" / "T7" / "T7_verdict.json"
OUT_JSON = HERE / "SW_verdict.json"
OUT_CSV = HERE / "SW_contrasts.csv"

SET = "SW"
ARMS = ("cpfa", "qmap-ref", "qmap-sw", "qmap-sw1", "qmap-arr", "qmap-t7b")
TACTIC = ("qmap-sw", "qmap-sw1", "qmap-arr", "qmap-t7b")   # also the bootstrap order (interval_settings.order)
DISTS = ("random", "powerlaw", "clustered")
GATE_ORDER = ("s0v2_not_passed", "control_mismatch", "build_mismatch", "missing_cell",
              "attribute_mismatch", "switch_not_reached", "X_d_undefined")
COUNTERS = ("n_travel_pickups", "n_switch_on_travel", "n_map_arrivals", "map_outleg_ticks_sum")
REPRO_KEYS = ("cpfa_attributes", "xml_sha", "layout_sha", "lib_sha", "git_commit")
N_ROBOTS = 24            # stdout.log "Number of robots=24". trips = n_departures + N_ROBOTS (root_cause_numbers.py)
SIM_S = 720.0
FIRST_DEPARTURE_T = 1.0  # rows at t = 0.5 are first departures from start positions
ANSI = re.compile(r"\x1b\[[0-9;]*m")
TOKEN = re.compile(r"(\w+)=(\S*)")
TPS_RE = re.compile(r'ticks_per_second="(\d+)"')


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text())


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def num(text: str | None) -> float:
    return float(text) if text not in (None, "") else float("nan")


def py(x: object) -> object:
    if isinstance(x, dict):
        return {str(k): py(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, set)):
        return [py(v) for v in (sorted(x) if isinstance(x, set) else x)]
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return None if math.isnan(float(x)) else float(x)
    return x


def write_json(payload: dict) -> None:
    OUT_JSON.write_text(json.dumps(py(payload), indent=2) + "\n")


# ---------------------------------------------------------------- step 0: refusals

def refuse_on_sha() -> str:
    crit_sha = sha256(CRITERIA)
    manifests = sorted((RUNS_DIR / SET).glob("*/manifest.json"))
    if not manifests:
        sys.exit(f"REFUSE: no manifest under runs/{SET}. No output written")
    shas = {load_json(m).get("prereg_sha") for m in manifests}
    if shas != {crit_sha}:
        sys.exit(f"REFUSE: criteria sha256 {crit_sha} of {CRITERIA_REL} differs from the manifest "
                 f"prereg_sha values {sorted(map(str, shas))}. No output written")
    return crit_sha


def check_criteria_shape(crit: dict) -> None:
    """The constants of this script must equal the pinned criteria file."""
    assert crit["set"] == SET, f"criteria set {crit['set']}"
    assert tuple(crit["arms"]["list"]) == ARMS, crit["arms"]["list"]
    assert tuple(crit["arms"]["tactic_arms"]) == TACTIC, crit["arms"]["tactic_arms"]
    assert crit["arms"]["control"] == "cpfa"
    nv = tuple(k for k in crit["no_verdict_states"] if k not in ("rule", "scope"))
    assert nv == GATE_ORDER, f"no_verdict_states order {nv} != {GATE_ORDER}"
    assert crit["pass_rule"]["C2_no_harm"]["applies_to"] == ["powerlaw", "clustered"]
    assert crit["pass_rule"]["C3_collapse_guard"]["applies_to"] == ["powerlaw", "clustered"]
    iv = crit["interval_settings"]
    assert iv["interval"] == "percentile_bootstrap" and iv["rng"] == "numpy.random.default_rng"


def seed_blocks(crit: dict) -> dict[str, list[int]]:
    blocks = {}
    for d in DISTS:
        b = crit["seeds"][d]
        seeds = list(range(b["first"], b["last"] + 1))
        assert len(seeds) == b["N"] == crit["statistics"]["delta_d"]["N_d"][d], f"seed block {d}"
        blocks[d] = seeds
    return blocks


def expected_attributes(crit: dict) -> dict[str, dict[str, str]]:
    """arms.<arm>.cpfa_attributes_exact. The tactic values come from the sha-pinned arms.params_files,
    as strings (arms.string_form). The params files on disk must equal that block."""
    rates = {k: str(v) for k, v in crit["arms"]["xml10_rates_all_arms"].items()}
    files = crit["arms"]["params_files"]
    out = {"cpfa": {**rates, "InformedSearch": "0"}, "qmap-ref": {**rates, "InformedSearch": "1"}}
    for arm in TACTIC:
        rel = f"prereg/params_{arm.replace('-', '_')}.json"
        block = files[rel]
        on_disk = load_json(ROOT / rel)
        assert on_disk == block, f"{rel} is {on_disk}, criteria says {block}"
        out[arm] = {**rates, "InformedSearch": "1", **{k: str(v) for k, v in block.items()}}
    return out


def t7_reference(rows: list[dict], blocks: dict) -> dict[tuple, dict]:
    """T7 rows per (arm, distribution, seed) for qmap-t7, qmap-ref and cpfa. The Stop() clause needs all 70
    qmap-t7 cells, one row each. Checked at writing (70 rows). Any other count refuses: not a listed state."""
    ref: dict[tuple, list[dict]] = {}
    for r in rows:
        if r["set"] == "T7" and r["arm"] in ("qmap-t7", "qmap-ref", "cpfa"):
            ref.setdefault((r["arm"], r["distribution"], int(r["seed"])), []).append(r)
    bad = [k for k in [("qmap-t7", d, s) for d in DISTS for s in blocks[d]] if len(ref.get(k, [])) != 1]
    if bad:
        sys.exit(f"REFUSE: T7 qmap-t7 reference is not one row per cell, {len(bad)} cells: {bad[:5]}. "
                 "switch_not_reached for qmap-t7b cannot be evaluated. No output written")
    return {k: v[0] for k, v in ref.items() if len(v) == 1}


# ---------------------------------------------------------------- step 1: no-verdict checks

def check_cells(rows: list[dict], blocks: dict, warn_passes: bool) -> tuple[dict, list, list, dict]:
    """missing_cell: one row per (arm, distribution, seed), check result passing (D-051, D-052)."""
    by_cell: dict[tuple, list[dict]] = {}
    notes: list[str] = []
    for r in rows:
        if r["set"] != SET or r["arm"] not in ARMS:
            continue
        d, s = r["distribution"], int(r["seed"])
        if d not in blocks or s not in blocks[d]:
            notes.append(f"row outside the seed blocks ignored: {r['run_id']}")
            continue
        by_cell.setdefault((r["arm"], d, s), []).append(r)
    cells, problems = {}, []
    checker = {"counts": {"PASS": 0, "WARN": 0, "FAIL": 0}, "checker_sha256": set(), "rule_versions": set()}
    for arm in ARMS:
        for d in DISTS:
            for s in blocks[d]:
                found = by_cell.get((arm, d, s), [])
                tag = f"{arm}/{d}/s{s}"
                if len(found) != 1:
                    problems.append(f"{tag}: {len(found)} rows ({'missing' if not found else 'duplicate'})")
                    continue
                r = found[0]
                folder = RUNS_DIR / SET / r["run_id"]
                res_path, man_path = folder / "check_result.json", folder / "manifest.json"
                if not res_path.is_file() or not man_path.is_file():
                    problems.append(f"{tag}: check_result.json or manifest.json absent ({r['run_id']})")
                    continue
                res = load_json(res_path)
                checker["counts"][res["verdict"]] = checker["counts"].get(res["verdict"], 0) + 1
                checker["checker_sha256"].add(res.get("checker_sha256"))
                checker["rule_versions"].add(res.get("rule_version"))
                if not (res["verdict"] == "PASS" or (res["verdict"] == "WARN" and warn_passes)):
                    problems.append(f"{tag}: check {res['verdict']} ({r['run_id']})")
                    continue
                man = load_json(man_path)
                ident = (man["set"], man["arm"], man["distribution"], int(man["seed"]))
                if ident != (SET, arm, d, s):
                    problems.append(f"{tag}: manifest identity {ident} ({r['run_id']})")
                    continue
                if r["complete"] != "1":
                    notes.append(f"{tag}: complete = {r['complete']} with a passing check ({r['run_id']})")
                if res["verdict"] == "WARN":
                    notes.append(f"{tag}: WARN counted as pass (check_warn_counts_as_pass) ({r['run_id']})")
                cells[(arm, d, s)] = (r, man)
    return cells, problems, notes, {k: (sorted(map(str, v)) if isinstance(v, set) else v) for k, v in checker.items()}


def check_build(cells: dict, code_version: str) -> tuple[list, list]:
    """build_mismatch. The manifest key is git_commit, the runs.csv column is code_commit. Both are read."""
    commits = {m["git_commit"] for _, m in cells.values()} | {r["code_commit"] for r, _ in cells.values()}
    dirty = [r["run_id"] for r, m in cells.values() if int(m["git_dirty"]) != 0 or r["git_dirty"] != "0"]
    wrong_v = [r["run_id"] for r, m in cells.values() if m.get("code_version") != code_version]
    problems = []
    if len(commits) > 1:
        problems.append(f"more than one code_commit: {sorted(commits)}")
    if dirty:
        problems.append(f"git_dirty = 1: {sorted(dirty)}")
    if wrong_v:
        problems.append(f"code_version not {code_version}: {sorted(wrong_v)}")
    return problems, sorted(commits)


def check_attributes(cells: dict, expected: dict) -> list:
    problems = []
    for (arm, _d, _s), (r, m) in sorted(cells.items()):
        got, want = m.get("params", {}).get("cpfa_attributes", {}), expected[arm]
        extra, missing = sorted(set(got) - set(want)), sorted(set(want) - set(got))
        diff = sorted(k for k in set(got) & set(want) if got[k] != want[k])
        if extra or missing or diff:
            problems.append({"run_id": r["run_id"], "extra": extra, "missing": missing, "different": diff})
    return problems


def check_s0v2(rows: list[dict], sw_commits: list, code_version: str) -> list:
    """s0v2_not_passed. The S0v2 runs are those that invariance.json names, so an older S0v2 batch in runs.csv
    does not count. The vendor arm says code_version vendor by design. v6 is required of the cpfa arm only."""
    s0 = load_json(S0_CRITERIA)
    inv = load_json(S0V2_FILE)
    n_pairs = s0["step_2_invariance"]["primary_contrast"]["n_pairs"]
    problems = []
    if not (inv["pairs_total"] == n_pairs and inv["pairs_pass"] == n_pairs and inv["pairs_equal"] == n_pairs):
        problems.append(f"invariance.json pairs {inv['pairs_pass']} pass of {inv['pairs_total']}, need {n_pairs} of {n_pairs}")
    if inv["criteria_sha256"] != sha256(S0_CRITERIA):
        problems.append("invariance.json criteria_sha256 differs from prereg/S0_invariance.json")
    named = {p[k] for p in inv["pairs"] for k in ("run_vendor", "run_cpfa")}
    by_id = {r["run_id"]: r for r in rows if r["set"] == "S0v2"}
    missing = sorted(named - set(by_id))
    if missing or len(named) != 2 * n_pairs:
        problems.append(f"invariance.json names {len(named)} runs, {len(missing)} absent from runs.csv S0v2")
    s0v2 = [by_id[i] for i in sorted(named) if i in by_id]
    commits = {r["code_commit"] for r in s0v2}
    if len(sw_commits) != 1 or commits != set(sw_commits):
        problems.append(f"S0v2 commits {sorted(commits)} differ from the SW commit {sw_commits}")
    if any(r["git_dirty"] != "0" for r in s0v2):
        problems.append("an S0v2 run has git_dirty = 1")
    versions = set()
    for r in s0v2:
        man = RUNS_DIR / "S0v2" / r["run_id"] / "manifest.json"
        if r["arm"] == "cpfa":
            versions.add(load_json(man).get("code_version") if man.is_file() else "manifest absent")
    if versions != {code_version}:
        problems.append(f"S0v2 cpfa code_version {sorted(map(str, versions))}, need {code_version}")
    return problems


def check_control(cells: dict, rows: list[dict]) -> tuple[list, list, int, list]:
    """control_mismatch (D-046). Valid S1 run: complete = 1 and not the dropped_run (as t7_verdict.py)."""
    dropped = load_json(S1_RULE_INPUTS)["dropped_run"]
    dropped = set([dropped] if isinstance(dropped, str) else dropped)
    s1: dict[tuple, list[dict]] = {}
    for r in rows:
        if r["set"] == "S1" and r["arm"] == "cpfa" and r["complete"] == "1":
            s1.setdefault((r["distribution"], int(r["seed"])), []).append(r)
    mismatch, info, n_compared = [], [], 0
    for (arm, d, s), (r, _) in sorted(cells.items()):
        if arm != "cpfa":
            continue
        for q in s1.get((d, s), []):
            pair = {"distribution": d, "seed": s, "sw_collected": int(num(r["collected"])),
                    "s1_collected": int(num(q["collected"])), "s1_run": q["run_id"]}
            if q["run_id"] in dropped:
                info.append({**pair, "why": "S1 run dropped by its own check rule, not a valid run"})
                continue
            n_compared += 1
            if pair["sw_collected"] != pair["s1_collected"]:
                mismatch.append(pair)
    return mismatch, info, n_compared, sorted(dropped)


def stdout_metrics(run_dir: Path) -> dict[str, str]:
    """The IS_METRICS line of stdout.log, ANSI codes stripped (run_argos.py parse_metrics_line form)."""
    log = run_dir / "stdout.log"
    if not log.is_file():
        return {}
    for line in ANSI.sub("", log.read_text(errors="replace")).splitlines():
        if line.startswith("IS_METRICS"):
            return dict(TOKEN.findall(line))
    return {}


def read_counters(cells: dict) -> tuple[dict, list, dict]:
    """needs_fields: manifest params first, else stdout.log IS_METRICS. Both present and different: listed."""
    values, diffs, sources = {}, [], {}
    for key, (r, m) in cells.items():
        tag = stdout_metrics(RUNS_DIR / SET / r["run_id"])
        for c in COUNTERS:
            m_val = m.get("params", {}).get(c)
            s_raw = tag.get(c)
            s_val = int(s_raw) if s_raw not in (None, "") else None
            if m_val is not None:
                val, src = float(m_val), "manifest"
                if s_val is not None and s_val != int(m_val):
                    diffs.append({"run_id": r["run_id"], "counter": c, "manifest": m_val, "stdout": s_val})
            elif s_val is not None:
                val, src = float(s_val), "stdout"
            else:
                val, src = None, "absent"
            values[key + (c,)] = val
            sources.setdefault(c, {}).setdefault(src, 0)
            sources[c][src] += 1
    return values, diffs, sources


def check_switch(cells: dict, blocks: dict, counters: dict, t7ref: dict) -> tuple[list, dict]:
    """switch_not_reached, literal per arm. A counter absent from both sources in every run of the arm fires."""
    pairs = [(d, s) for d in DISTS for s in blocks[d]]
    n_all = len(pairs)

    def counter_state(arm: str, c: str) -> dict:
        vals = [counters.get((arm, d, s, c)) for d, s in pairs if (arm, d, s) in cells]
        known = [v for v in vals if v is not None]
        return {"counter": c, "n_runs": len(vals), "n_known": len(known), "sum": float(sum(known)),
                "all_absent": bool(vals) and not known,
                "zero_in_every_run": len(vals) == n_all and len(known) == n_all and all(v == 0 for v in known)}

    def equal_all(arm: str, other: dict) -> dict:
        same = [p for p in pairs if (arm,) + p in cells and p in other
                and cells[(arm,) + p][0]["collected"] == other[p]]
        return {"pairs_identical": len(same), "pairs_expected": n_all, "equal_in_all": len(same) == n_all}

    ref = {p: cells[("qmap-ref",) + p][0]["collected"] for p in pairs if ("qmap-ref",) + p in cells}
    t7 = {(d, s): t7ref[("qmap-t7", d, s)]["collected"] for d, s in pairs}
    detail, fired = {}, []
    for arm in ("qmap-sw", "qmap-sw1"):
        st = counter_state(arm, "n_switch_on_travel")
        detail[arm] = st
        if st["all_absent"] or st["zero_in_every_run"]:
            fired.append(f"{arm}: n_switch_on_travel {'absent in every run' if st['all_absent'] else '0 in every run'}")
    eq = equal_all("qmap-arr", ref)
    detail["qmap-arr"] = {"vs_qmap_ref": eq}
    if eq["equal_in_all"]:
        fired.append("qmap-arr: equals qmap-ref in collected in all 70 pairs")
    st = counter_state("qmap-t7b", "n_travel_pickups")
    eq_ref, eq_t7 = equal_all("qmap-t7b", ref), equal_all("qmap-t7b", t7)
    detail["qmap-t7b"] = {"n_travel_pickups": st, "vs_qmap_ref": eq_ref, "vs_T7_qmap_t7": eq_t7}
    if st["all_absent"] or st["zero_in_every_run"]:
        fired.append(f"qmap-t7b: n_travel_pickups {'absent in every run' if st['all_absent'] else '0 in every run'}")
    if eq_ref["equal_in_all"]:
        fired.append("qmap-t7b: equals qmap-ref in collected in all 70 pairs")
    if eq_t7["equal_in_all"]:
        fired.append("qmap-t7b: equals T7 qmap-t7 in collected in all 70 pairs (Stop() did not engage, D-066)")
    return fired, detail


def check_xd_defined(cells: dict, blocks: dict) -> list[str]:
    return [d for d in ("powerlaw", "clustered")
            if not any(("cpfa", d, s) in cells and num(cells[("cpfa", d, s)][0]["share_pheromone"]) == 0.0
                       for s in blocks[d])]


# ---------------------------------------------------------------- step 2: statistics

def column(cells: dict, arm: str, d: str, seeds: list[int], name: str) -> np.ndarray:
    return np.array([num(cells[(arm, d, s)][0][name]) for s in seeds], dtype=float)


def bootstrap(rng: np.random.Generator, diff: np.ndarray, n_res: int, level: float) -> tuple[float, float]:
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
    return float(re.match(r"\s*([0-9.]+)\s*\*", text).group(1))


def parse_alpha(text: str) -> float:
    return float(re.search(r"p\s*<\s*([0-9.]+)", text).group(1))


def contrast_order() -> list[tuple[str, str, str, str]]:
    """interval_settings.order, fixed here: primary arm-major, then report_only.contrasts in listed order."""
    order = [("primary", d, a, "cpfa") for a in TACTIC for d in DISTS]
    order += [("report_only", d, a, "qmap-ref") for a in TACTIC for d in DISTS]
    order += [("report_only", d, "qmap-ref", "cpfa") for d in DISTS]
    return order


def stats_and_verdict(crit: dict, cells: dict, blocks: dict) -> dict:
    st, pr, iv = crit["statistics"], crit["pass_rule"], crit["interval_settings"]
    rng = np.random.default_rng(iv["bootstrap_seed"])   # one generator, created once, used by bootstrap only
    n_res, level = iv["n_resamples"], iv["interval_level"]
    coll = {(a, d): column(cells, a, d, blocks[d], "collected") for a in ARMS for d in DISTS}
    sigma = {d: float(np.std(coll[("cpfa", d)], ddof=1)) for d in DISTS}
    # statistics.delta_d.formula: 2 * sigma_cpfa_d * sqrt(2 / N_d)
    delta_d = {d: 2.0 * sigma[d] * math.sqrt(2.0 / st["delta_d"]["N_d"][d]) for d in DISTS}

    contrasts = []
    for kind, d, a, b in contrast_order():
        diff = coll[(a, d)] - coll[(b, d)]
        lo, hi = bootstrap(rng, diff, n_res, level)
        delta = float(diff.mean())
        line = -delta_d[d] if kind == "primary" else None
        cid = ("C1" if d == "random" else "C2") if kind == "primary" else f"R_{a}_vs_{b}"
        contrasts.append({
            "id": cid, "kind": kind, "distribution": d, "a": a, "b": b, "N": int(diff.size),
            "delta": delta, "ci_low": lo, "ci_high": hi, "line": line,
            "passes": None if line is None else bool(delta >= line),
            "near_line": None if line is None else bool(lo < line < hi),
            "wins_losses_ties": [int((diff > 0).sum()), int((diff < 0).sum()), int((diff == 0).sum())],
            "per_seed_diff": diff.tolist()})

    c3 = pr["C3_collapse_guard"]
    factor, alpha = parse_leading_factor(c3["X_d"]), parse_alpha(c3["fails_when"])
    x_d, flags = {}, {}
    for d in c3["applies_to"]:
        sp = column(cells, "cpfa", d, blocks[d], "share_pheromone")
        x_d[d] = {"X_d": factor * float(coll[("cpfa", d)][sp == 0.0].mean()),
                  "n_cpfa_pheromone_zero": int((sp == 0.0).sum())}
        flags[d] = {a: coll[(a, d)] < x_d[d]["X_d"] for a in ARMS}

    arms_out = {}
    for a in TACTIC:
        prim = {r["distribution"]: r for r in contrasts if r["kind"] == "primary" and r["a"] == a}
        view = lambda r: {"passes": r["passes"], "delta": r["delta"], "line": r["line"],
                          "ci": [r["ci_low"], r["ci_high"]], "near_line": r["near_line"]}
        c3_out = {}
        for d in c3["applies_to"]:
            b = int((~flags[d]["cpfa"] & flags[d][a]).sum())
            c = int((flags[d]["cpfa"] & ~flags[d][a]).sum())
            p = sign_test(b, c)
            c3_out[d] = {"X_d": x_d[d]["X_d"], "b": b, "c": c, "n": b + c, "p": p, "alpha": alpha,
                         "passes": bool(not p < alpha),
                         "flagged_seeds_arm": [s for s, f in zip(blocks[d], flags[d][a]) if f]}
        res = {"C1": view(prim["random"]),
               "C2": {"passes": all(prim[d]["passes"] for d in ("powerlaw", "clustered")),
                      "per_distribution": {d: view(prim[d]) for d in ("powerlaw", "clustered")}},
               "C3": {"passes": all(v["passes"] for v in c3_out.values()), "per_distribution": c3_out}}
        failed = [k for k in ("C1", "C2", "C3") if not res[k]["passes"]]
        sums = {d: int(round(coll[(a, d)].sum())) for d in DISTS}
        res.update({
            "arm_verdict": "PASS" if not failed else "FAIL", "failed_conditions": failed,
            "failed_where": {"C1": ["random"] if "C1" in failed else [],
                             "C2": [d for d, r in res["C2"]["per_distribution"].items() if not r["passes"]],
                             "C3": [d for d, v in c3_out.items() if not v["passes"]]},
            "mean_collected": {d: float(coll[(a, d)].mean()) for d in DISTS},
            "score_3d": float(sum(coll[(a, d)].mean() for d in DISTS))})
        # Exact tie is tested on integers: score_3d * 30 = 3 * sum_random + sum_powerlaw + sum_clustered.
        lcm = math.lcm(*(len(blocks[d]) for d in DISTS))
        res["score_3d_times_lcm"] = sum(sums[d] * (lcm // len(blocks[d])) for d in DISTS)
        arms_out[a] = res

    passing = [a for a in TACTIC if arms_out[a]["arm_verdict"] == "PASS"]
    tie_order = ["qmap-arr", "qmap-t7b", "qmap-sw1", "qmap-sw"]   # pick_rule.exact_tie (D-066)
    winner, tie = None, []
    if passing:
        best = max(arms_out[a]["score_3d_times_lcm"] for a in passing)
        tie = [a for a in passing if arms_out[a]["score_3d_times_lcm"] == best]
        winner = min(tie, key=tie_order.index)
    state = "PASS" if passing else "FAIL"
    k1 = all("C1" in arms_out[a]["failed_conditions"] for a in TACTIC)
    other = (not passing) and any("C1" not in arms_out[a]["failed_conditions"] for a in TACTIC)
    return {"state": state, "arms": arms_out, "passing_arms": passing, "winner": winner,
            "tied_at_best": tie if len(tie) > 1 else [],
            "fail_signature": None if passing else ("signature_S_trip" if k1 else "other_signature"),
            "K1_signature": bool(k1 and not passing), "other_signature": bool(other),
            "lines": {"sigma_cpfa": sigma, "delta_d_SW": delta_d},
            "collapse": {d: {**x_d[d], "flagged_runs": {a: int(flags[d][a].sum()) for a in ARMS},
                             "flagged_seeds": {a: [s for s, f in zip(blocks[d], flags[d][a]) if f] for a in ARMS}}
                         for d in x_d},
            "contrasts": contrasts}


# ---------------------------------------------------------------- step 3: report-only (prereg report_only)

def run_trips(run_dir: Path) -> list[dict]:
    """Join nest decisions (queries.csv) with pickups (points.csv) per robot (root_cause_numbers.py form).
    Leg 1 = decision -> first pickup before the next decision. Leg 2 = pickup -> next decision.
    Labels are neutral: a map row with reached 0 is a travel pickup in qmap-t7b but a switch in the switch arms."""
    queries = read_csv(run_dir / "queries.csv")
    picks_by: dict[str, list[float]] = {}
    for r in read_csv(run_dir / "points.csv"):
        if r["kind"] == "pickup":
            picks_by.setdefault(r["robot"], []).append(float(r["t_s"]))
    q_by: dict[str, list[dict]] = {}
    for r in queries:
        q_by.setdefault(r["robot"], []).append(r)
    trips = []
    for robot, qs in q_by.items():
        qs.sort(key=lambda r: float(r["t_s"]))
        picks = sorted(picks_by.get(robot, []))
        for i, q in enumerate(qs):
            t0 = float(q["t_s"])
            t_next = float(qs[i + 1]["t_s"]) if i + 1 < len(qs) else None
            end = t_next if t_next is not None else SIM_S + 0.5
            hit = next((p for p in picks if t0 < p <= end), None)
            kind = (f"map_reached{q['reached']}" if q["branch"] == "map" else q["branch"])
            trips.append({"kind": kind, "branch": q["branch"], "first": t0 < FIRST_DEPARTURE_T,
                          "find": hit is not None,
                          "leg1": (hit - t0) if hit is not None else math.nan,
                          "leg2": (t_next - hit) if (hit is not None and t_next is not None) else math.nan})
    return trips


def mean_or_nan(v: list[float]) -> float:
    v = [x for x in v if not math.isnan(x)]
    return float(np.mean(v)) if v else float("nan")


def trip_readings(cells: dict, blocks: dict, counters: dict) -> dict:
    out = {"label": "report-only, no threshold, no verdict (report_only.trip_readings and counters)",
           "trips_definition": "trips = n_departures + 24 robots (root_cause_numbers.py trip_table). "
                               "map trips = queries.csv rows with branch map, first departures included",
           "per_arm": {}}
    tps_seen: set[int] = set()
    for a in ARMS:
        out["per_arm"][a] = {}
        for d in DISTS:
            # Guard per (arm, distribution): one bad run file drops one cell of the table, not the table.
            out["per_arm"][a][d] = guarded(f"trip_readings {a} {d}", trip_cell, a, d, cells, blocks, counters, tps_seen)
    out["ticks_per_second_values"] = sorted(tps_seen)
    return out


def trip_cell(a: str, d: str, cells: dict, blocks: dict, counters: dict, tps_seen: set[int]) -> dict:
    """One (arm, distribution) cell of the trip table: runs.csv columns, queries/points join, counters."""
    rows = [cells[(a, d, s)][0] for s in blocks[d]]
    col = lambda name: np.array([num(r[name]) for r in rows])
    trips = col("n_departures") + N_ROBOTS
    booked = col("travel_s") + col("search_s")
    all_trips, n_map, n_map_r1, tps = [], 0, 0, []
    for r in rows:
        run_dir = RUNS_DIR / SET / r["run_id"]
        tr = run_trips(run_dir)
        all_trips += tr
        n_map += sum(t["branch"] == "map" for t in tr)
        n_map_r1 += sum(t["kind"] == "map_reached1" for t in tr)
        tps.append(int(TPS_RE.search((run_dir / "run.argos").read_text()).group(1)))
    tps_seen.update(tps)
    legs = {}
    for k in sorted({t["kind"] for t in all_trips}):
        sel = [t for t in all_trips if t["kind"] == k and not t["first"]]
        fnd = [t for t in sel if t["find"]]
        legs[k] = {"n": len(sel), "n_find": len(fnd),
                   "leg1_mean_s_find": mean_or_nan([t["leg1"] for t in fnd]),
                   "leg2_mean_s_find": mean_or_nan([t["leg2"] for t in fnd])}
    csum = lambda c: sum(counters.get((a, d, s, c)) or 0.0 for s in blocks[d])
    cknown = lambda c: sum(counters.get((a, d, s, c)) is not None for s in blocks[d])
    n_arr, ticks = csum("n_map_arrivals"), csum("map_outleg_ticks_sum")
    return {
        "n_runs": len(rows), "collected_mean": float(col("collected").mean()),
        "trips_sum": float(trips.sum()), "map_trips_sum": n_map,
        "items_per_trip": float(col("collected").sum() / trips.sum()),
        "booked_s_per_trip": float(booked.sum() / trips.sum()),
        "travel_s_per_trip": float(col("travel_s").sum() / trips.sum()),
        "search_s_per_trip": float(col("search_s").sum() / trips.sum()),
        "n_giveup_mean": float(col("n_giveup").mean()),
        "legs_by_kind": legs,
        "counters": {
            "n_runs_with_counter": {c: cknown(c) for c in COUNTERS},
            "sum": {c: csum(c) for c in COUNTERS},
            "n_switch_on_travel_per_trip": csum("n_switch_on_travel") / float(trips.sum()),
            "n_switch_on_travel_per_map_trip": (csum("n_switch_on_travel") / n_map) if n_map else None,
            "n_map_arrivals_over_map_trips": (n_arr / n_map) if n_map else None,
            "queries_reached1_over_map_trips": (n_map_r1 / n_map) if n_map else None,
            "mean_outleg_s_per_arrival": (ticks / n_arr / tps[0]) if n_arr else None,
            "n_travel_pickups_per_run": csum("n_travel_pickups") / len(rows)}}


def t7_reproduction(cells: dict, blocks: dict, t7ref: dict) -> dict:
    """report_only.t7_reproduction: SW qmap-ref and cpfa beside T7, per (distribution, seed)."""
    lib = lambda m, k: m.get("params", {}).get("cpfa_attributes") if k == "cpfa_attributes" else m.get(k)
    out = {}
    for arm in ("qmap-ref", "cpfa"):
        equal, differ, absent = 0, [], []
        for d in DISTS:
            for s in blocks[d]:
                t = t7ref.get((arm, d, s))
                if t is None:
                    absent.append(f"{d}/s{s}")
                    continue
                r, m = cells[(arm, d, s)]
                if r["collected"] == t["collected"]:
                    equal += 1
                    continue
                tman_path = RUNS_DIR / "T7" / t["run_id"] / "manifest.json"
                tman = load_json(tman_path) if tman_path.is_file() else {}
                differ.append({"distribution": d, "seed": s, "sw": int(num(r["collected"])),
                               "t7": int(num(t["collected"])), "sw_run": r["run_id"], "t7_run": t["run_id"],
                               "differing_keys": [k for k in REPRO_KEYS if lib(m, k) != lib(tman, k)]})
        out[arm] = {"pairs_equal": equal, "pairs_differ": len(differ), "differences": differ,
                    "t7_cells_absent": absent}
    return out


def guarded(name: str, fn, *args) -> object:
    """Report-only blocks are the least verified code. A failure there is recorded, never blocks the verdict."""
    try:
        return fn(*args)
    except Exception:   # noqa: BLE001  (report-only isolation)
        return {"error": f"{name} failed", "traceback": traceback.format_exc()}


def per_seed_table(cells: dict, blocks: dict, counters: dict) -> list[dict]:
    rows = []
    for d in DISTS:
        for s in blocks[d]:
            rows.append({"distribution": d, "seed": s,
                         **{f"collected_{a}": int(num(cells[(a, d, s)][0]["collected"])) for a in ARMS},
                         "n_switch_on_travel_qmap-sw": counters.get(("qmap-sw", d, s, "n_switch_on_travel")),
                         "n_switch_on_travel_qmap-sw1": counters.get(("qmap-sw1", d, s, "n_switch_on_travel")),
                         "n_travel_pickups_qmap-t7b": counters.get(("qmap-t7b", d, s, "n_travel_pickups")),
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
    check_criteria_shape(crit)
    crit_sha = refuse_on_sha()
    blocks = seed_blocks(crit)
    expected = expected_attributes(crit)
    warn_passes = bool(crit.get("check_warn_counts_as_pass", False))
    code_version = crit["code"]["code_version"]
    rows = read_csv(RUNS_CSV)
    t7ref = t7_reference(rows, blocks)
    header = {
        "title": "SW screen verdict", "mock": 0, "set": SET,
        "criteria_file": CRITERIA_REL, "criteria_sha256": crit_sha,
        "script": "results/real/SW/sw_verdict.py", "script_sha256": sha256(Path(__file__)),
        "runs_csv_sha256": sha256(RUNS_CSV), "s0v2_invariance_sha256": sha256(S0V2_FILE),
        "check_warn_counts_as_pass": warn_passes,
        "reading_choices": [
            "build_mismatch: the manifest key is git_commit. runs.csv code_commit is checked too",
            "s0v2_not_passed: the S0v2 runs are those named in results/real/S0v2/invariance.json. v6 is "
            "required of the S0v2 cpfa arm only. The vendor arm says code_version vendor by design",
            "control_mismatch: valid S1 run = complete 1 and not the dropped_run of prereg_rule_inputs.json (as T7)",
            "switch_not_reached: '0 in every run' needs the counter known in all 70 runs. A counter absent in "
            "some runs only is listed under gate.switch, it does not fire the state",
            "near_line = ci_low < line < ci_high (strict, T7 form)",
            "exact tie is compared on integers: 30 * score_3d = 3 * sum_random + sum_powerlaw + sum_clustered",
            "manifest vs stdout counter differences are listed only (needs_fields.source)",
        ],
    }

    cells, cell_problems, notes, checker = check_cells(rows, blocks, warn_passes)
    build_problems, commits = check_build(cells, code_version)
    counters, counter_diffs, counter_sources = read_counters(cells)
    mismatch, control_info, n_control, s1_dropped = check_control(cells, rows)
    switch_fired, switch_detail = check_switch(cells, blocks, counters, t7ref)
    states = {
        "s0v2_not_passed": check_s0v2(rows, commits, code_version),
        "control_mismatch": mismatch,
        "build_mismatch": build_problems,
        "missing_cell": cell_problems,
        "attribute_mismatch": check_attributes(cells, expected),
        "switch_not_reached": switch_fired,
        "X_d_undefined": check_xd_defined(cells, blocks),
    }
    assert tuple(states) == GATE_ORDER
    fired = [k for k, v in states.items() if v]
    n_expected = len(ARMS) * sum(len(v) for v in blocks.values())
    gate = {"fired": fired, "details": states, "notes": notes, "checker": checker, "code_commit": commits,
            "n_cells_usable": len(cells), "n_cells_expected": n_expected,
            "evaluated_on_partial_cells": len(cells) < n_expected,
            "control": {"n_pairs_compared": n_control, "s1_dropped_runs": s1_dropped, "info": control_info},
            "switch": switch_detail,
            "counters": {"sources": counter_sources, "manifest_vs_stdout_differences": counter_diffs}}
    if fired:
        write_json({**header, "state": "no_verdict", "no_verdict_reasons": fired, "gate": gate,
                    "note": "stopped before any Delta, sigma, X_d or collapse flag (no_verdict_states.rule)"})
        print(f"STATE no_verdict: {fired}. cells {len(cells)}/{n_expected}. Wrote {OUT_JSON}")
        return

    v = stats_and_verdict(crit, cells, blocks)
    t7_lines = load_json(T7_VERDICT).get("lines", {}) if T7_VERDICT.is_file() else {}
    t7_sigma_r = t7_lines.get("sigma_cpfa", {}).get("random")
    preview = {"label": "preview only, never the line (statistics.delta_d.preview_label)",
               "source": "results/real/T7/T7_verdict.json lines.sigma_cpfa.random",
               "sigma_T7_cpfa_random": t7_sigma_r,
               "delta_random_T7": None if t7_sigma_r is None else 2.0 * t7_sigma_r * math.sqrt(2.0 / 10.0)}
    if v["state"] == "PASS":
        action = crit["pass_meaning"]
    else:
        action = crit["fail_meaning"][v["fail_signature"]]
    report = {"t7_reproduction": guarded("t7_reproduction", t7_reproduction, cells, blocks, t7ref),
              "trip_readings": guarded("trip_readings", trip_readings, cells, blocks, counters),
              "collapse_count": v["collapse"],
              "delta_random_preview": preview}
    write_contrasts_csv(v["contrasts"])
    write_json({**header, "state": v["state"], "winner": v["winner"], "passing_arms": v["passing_arms"],
                "tied_at_best": v["tied_at_best"], "fail_signature": v["fail_signature"],
                "K1_signature": v["K1_signature"], "other_signature": v["other_signature"],
                "action": action, "arms": v["arms"], "lines": v["lines"], "contrasts": v["contrasts"],
                "report_only": report, "per_seed": per_seed_table(cells, blocks, counters), "gate": gate})
    print(f"STATE {v['state']}. winner {v['winner']}. passing {v['passing_arms']}. "
          f"signature {v['fail_signature']}. Wrote {OUT_JSON} and {OUT_CSV}")


if __name__ == "__main__":
    main()
