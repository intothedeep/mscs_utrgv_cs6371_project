"""S2 tuning verdict, exactly as prereg/S2_tuning.json defines it (D-045 to D-048, D-052, D-068 to D-070).
numpy only (D-011). math.comb for the sign test.

Reads saved outputs only: results/real/runs.csv (sets S2, SW, S0v2, S1, T7), runs/S2/*/{manifest.json,
check_result.json,stdout.log}, runs/S2/configs.csv, runs/SW, runs/S0v2 and runs/T7 manifests,
prereg/S2_grid.json, prereg/step2_screen.json (xml10 rates), results/real/S0v2/invariance.json,
results/real/S1/prereg_rule_inputs.json.

Run from the project folder:
    OMP_NUM_THREADS=1 timeout 300 uv run python results/real/S2/s2_verdict.py
Writes results/real/S2/S2_verdict.json always (unless refused), and S2_contrasts.csv, S2_effects.csv and
S2_config_table.csv when the gate passes.

Order is binding (no_verdict_states.rule): sha refusal, then every no-verdict check in the file's order,
then statistics. A no-verdict state stops before any Delta, sigma, X_d or collapse flag is computed.
Pattern: results/real/SW/sw_verdict.py. One file, since gate, verdict and report share the cell table.
"""
from __future__ import annotations

import csv
import hashlib
import itertools
import json
import math
import re
import sys
import traceback
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CRITERIA_REL = "prereg/S2_tuning.json"
CRITERIA = ROOT / CRITERIA_REL
GRID_REL = "prereg/S2_grid.json"
GRID = ROOT / GRID_REL
RATES_REL = "prereg/step2_screen.json"      # arms.xml10_rates_all_arms points here
RATES_FILE = ROOT / RATES_REL
S0_CRITERIA = ROOT / "prereg" / "S0_invariance.json"
RUNS_CSV = ROOT / "results" / "real" / "runs.csv"
RUNS_DIR = ROOT / "runs"
CONFIGS_CSV = RUNS_DIR / "S2" / "configs.csv"
S0V2_FILE = ROOT / "results" / "real" / "S0v2" / "invariance.json"
S1_RULE_INPUTS = ROOT / "results" / "real" / "S1" / "prereg_rule_inputs.json"
OUT_JSON = HERE / "S2_verdict.json"
OUT_CSV = HERE / "S2_contrasts.csv"
OUT_EFFECTS = HERE / "S2_effects.csv"
OUT_TABLE = HERE / "S2_config_table.csv"

SET = "S2"
CONTROL = "cpfa"
PREFIX = "qmap-s2c"
N_CONFIGS = 8
CONFIGS = tuple(f"{PREFIX}{i:02d}" for i in range(1, N_CONFIGS + 1))   # NN order = bootstrap order
ARMS = (CONTROL, *CONFIGS)
DISTS = ("random", "powerlaw", "clustered")
GUARDED = ("powerlaw", "clustered")
GRID_FACTORS = ("SwitchWithin", "RHalo", "QMap", "TRes")
TUNED = ("RHalo", "QMap", "TRes")                 # SwitchWithin is base, not counted (pick_rule.exact_tie)
START = {"RHalo": 0.0, "QMap": 0.0, "TRes": 60.0, "SwitchWithin": 1000.0}   # grid.start_config.levels
# start_config_mismatch (a): build defaults filled in for absent keys (informed_params.h, D-069 a)
BUILD_DEFAULTS = {"RHalo": "0", "QMap": "0", "TRes": "60", "SenseOnTravel": "0"}
# configs.csv column of each grid factor (tools/make_runs.py CONFIG_ATTRIBUTES). SwitchWithin has none.
CONFIG_COLUMN = {"RHalo": "r_halo", "QMap": "q_map", "TRes": "t_res"}
GATE_ORDER = ("s0v2_not_passed", "build_mismatch", "missing_cell", "grid_mismatch", "attribute_mismatch",
              "control_mismatch", "start_config_mismatch", "switch_not_reached", "X_d_undefined")
NOT_STATES = ("rule", "scope", "sha_mismatch")    # sha_mismatch is the refusal of step 0
COUNTERS = ("n_travel_pickups", "n_switch_on_travel", "n_map_arrivals", "map_outleg_ticks_sum")
REPRO_KEYS = ("cpfa_attributes", "xml_sha", "layout_sha", "lib_sha", "git_commit")
ANSI = re.compile(r"\x1b\[[0-9;]*m")
TOKEN = re.compile(r"(\w+)=(\S*)")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text())


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def num(text: str | None) -> float:
    return float(text) if text not in (None, "") else float("nan")


def same_number(a: str | None, b: str | None) -> bool:
    """Numeric compare of two attribute strings. Non-numeric strings compare as text."""
    if a is None or b is None:
        return a is b
    try:
        return float(a) == float(b)
    except ValueError:
        return a == b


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
    if isinstance(x, np.ndarray):
        return py(x.tolist())
    return x


def write_json(payload: dict) -> None:
    OUT_JSON.write_text(json.dumps(py(payload), indent=2) + "\n")


def guarded(name: str, fn, *args) -> object:
    """Report-only blocks are the least verified code. A failure there is recorded, never blocks the verdict."""
    try:
        return fn(*args)
    except Exception:   # noqa: BLE001  (report-only isolation)
        return {"error": f"{name} failed", "traceback": traceback.format_exc()}


# ---------------------------------------------------------------- step 0: refusal and criteria shape

def refuse_on_sha() -> str:
    crit_sha = sha256(CRITERIA)
    manifests = sorted((RUNS_DIR / SET).glob("*/manifest.json"))
    if not manifests:
        sys.exit(f"REFUSE: no manifest under runs/{SET}. No output written")
    shas = {load_json(m).get("prereg_sha") for m in manifests}
    if shas != {crit_sha}:
        sys.exit(f"REFUSE: criteria sha256 {crit_sha} of {CRITERIA_REL} differs from the manifest "
                 f"prereg_sha values {sorted(map(str, shas))}. No output written (sha_mismatch)")
    return crit_sha


def check_criteria_shape(crit: dict) -> dict:
    """The constants of this script must equal the pinned criteria file. Returns parsed numbers."""
    assert crit["set"] == SET, f"criteria set {crit['set']}"
    assert crit["n_runs"] == len(ARMS) * 70, crit["n_runs"]
    nv = tuple(k for k in crit["no_verdict_states"] if k not in NOT_STATES)
    assert nv == GATE_ORDER, f"no_verdict_states order {nv} != {GATE_ORDER}"
    st = crit["statistics"]
    assert st["delta_d"]["formula"] == "2 * sigma_cpfa_d * sqrt(2 / N_d)", st["delta_d"]["formula"]
    assert st["delta_d"]["applies_to"] == list(DISTS)
    assert st["X_d"]["applies_to"] == list(GUARDED)
    assert crit["eligibility"]["E2_collapse_guard"]["applies_to"] == list(GUARDED)
    iv = crit["interval_settings"]
    assert iv["interval"] == "percentile_bootstrap" and iv["rng"] == "numpy.random.default_rng"
    assert crit["primary_metric"]["column"] == "runs.csv collected"
    assert crit["code"]["code_version"] == "v6"
    factor = float(re.match(r"\s*([0-9.]+)\s*\*", st["X_d"]["formula"]).group(1))
    alpha = float(re.search(r"p\s*<\s*([0-9.]+)", crit["eligibility"]["E2_collapse_guard"]["fails_when"]).group(1))
    return {"X_factor": factor, "alpha": alpha}


def seed_blocks(crit: dict) -> dict[str, list[int]]:
    blocks = {}
    for d in DISTS:
        b = crit["seeds"][d]
        seeds = list(range(b["first"], b["last"] + 1))
        assert len(seeds) == b["N"] == crit["statistics"]["delta_d"]["N_d"][d], f"seed block {d}"
        blocks[d] = seeds
    assert sum(len(v) for v in blocks.values()) * len(ARMS) == crit["n_runs"]
    return blocks


def expand_grid() -> dict[str, dict[str, str]]:
    """grid.expansion: the tools/make_runs.py expand_grid form. JSON key order, first factor slowest,
    NN from 01, values as str(level). Re-implemented here, not imported."""
    factors = load_json(GRID)["factors"]
    names = list(factors)
    return {f"{PREFIX}{i:02d}": {n: str(v) for n, v in zip(names, combo)}
            for i, combo in enumerate(itertools.product(*(factors[n] for n in names)), 1)}


def expected_attributes(expansion: dict) -> dict[str, dict[str, str]]:
    """arms.cpfa_attributes_exact. Rates from prereg/step2_screen.json arms.xml10_rates_all_arms."""
    rates = {k: str(v) for k, v in load_json(RATES_FILE)["arms"]["xml10_rates_all_arms"].items()}
    out = {CONTROL: {**rates, "InformedSearch": "0"}}
    for arm in CONFIGS:
        out[arm] = {**rates, "InformedSearch": "1", **expansion.get(arm, {})}
    return out


# ---------------------------------------------------------------- step 1: no-verdict checks

def check_cells(rows: list[dict], blocks: dict, warn_passes: bool) -> tuple[dict, list, list, dict]:
    """missing_cell: one row per (arm, distribution, seed), check_result.json passing (D-051, D-052)."""
    by_cell: dict[tuple, list[dict]] = {}
    notes: list[str] = []
    for r in rows:
        if r["set"] != SET:
            continue
        if r["arm"] not in ARMS:
            notes.append(f"row with an arm outside the list ignored: {r['run_id']}")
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
                verdict = res.get("verdict")
                checker["counts"][verdict] = checker["counts"].get(verdict, 0) + 1
                checker["checker_sha256"].add(res.get("checker_sha256"))
                checker["rule_versions"].add(res.get("rule_version"))
                if not (verdict == "PASS" or (verdict == "WARN" and warn_passes)):
                    problems.append(f"{tag}: check {verdict} ({r['run_id']})")
                    continue
                man = load_json(man_path)
                ident = (man.get("set"), man.get("arm"), man.get("distribution"), int(man.get("seed", -1)))
                if ident != (SET, arm, d, s):
                    problems.append(f"{tag}: manifest identity {ident} ({r['run_id']})")
                    continue
                if r["complete"] != "1":
                    notes.append(f"{tag}: complete = {r['complete']} with a passing check ({r['run_id']})")
                if verdict == "WARN":
                    notes.append(f"{tag}: WARN counted as pass (check_warn_counts_as_pass) ({r['run_id']})")
                cells[(arm, d, s)] = (r, man)
    out_checker = {k: (sorted(map(str, v)) if isinstance(v, set) else v) for k, v in checker.items()}
    return cells, problems, notes, out_checker


def check_build(cells: dict, code_version: str) -> tuple[list, list]:
    """build_mismatch. The manifest key is git_commit, the runs.csv column is code_commit. Both are read."""
    commits = {m.get("git_commit") for _, m in cells.values()} | {r["code_commit"] for r, _ in cells.values()}
    dirty = [r["run_id"] for r, m in cells.values() if int(m.get("git_dirty", 1)) != 0 or r["git_dirty"] != "0"]
    wrong_v = [r["run_id"] for r, m in cells.values() if m.get("code_version") != code_version]
    problems = []
    if len(commits) > 1:
        problems.append(f"more than one code_commit: {sorted(map(str, commits))}")
    if dirty:
        problems.append(f"git_dirty = 1: {sorted(dirty)}")
    if wrong_v:
        problems.append(f"code_version not {code_version}: {sorted(wrong_v)}")
    return problems, sorted(map(str, commits))


def check_s0v2(rows: list[dict], s2_commits: list, code_version: str) -> tuple[list, dict]:
    """s0v2_not_passed: a passing S0v2 on code_version v6 (code.precondition). The S0v2 runs are those that
    invariance.json names. v6 is required of the cpfa arm only (the vendor arm says vendor by design).
    Commit equality with S2 is not a criterion here: it is reported as info only."""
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
    if any(r["git_dirty"] != "0" for r in s0v2):
        problems.append("an S0v2 run has git_dirty = 1")
    versions, libs = set(), set()
    for r in s0v2:
        man = RUNS_DIR / "S0v2" / r["run_id"] / "manifest.json"
        if r["arm"] == CONTROL:
            m = load_json(man) if man.is_file() else {}
            versions.add(m.get("code_version", "manifest absent"))
            libs.add(json.dumps(m.get("lib_sha"), sort_keys=True))
    if versions != {code_version}:
        problems.append(f"S0v2 cpfa code_version {sorted(map(str, versions))}, need {code_version}")
    info = {"s0v2_commits": sorted({r["code_commit"] for r in s0v2}), "s2_commits": s2_commits,
            "s0v2_cpfa_lib_sha": sorted(libs),
            "note": "commit and lib_sha shown for the reader. Not a criterion (code.precondition names v6 only)"}
    return problems, info


def check_grid(expansion: dict) -> list:
    """grid_mismatch (grid.start_config, grid.configs_csv)."""
    problems = []
    factors = load_json(GRID)["factors"]
    if tuple(factors) != GRID_FACTORS:
        problems.append(f"grid factors {list(factors)}, expected {list(GRID_FACTORS)}")
    if tuple(expansion) != CONFIGS:
        problems.append(f"expansion arms {list(expansion)}, expected {list(CONFIGS)}")
    start = expansion.get(CONFIGS[0], {})
    for k, v in START.items():
        if not same_number(start.get(k), str(v)):
            problems.append(f"{CONFIGS[0]} {k} = {start.get(k)}, start level is {v}")
    if not CONFIGS_CSV.is_file():
        return problems + [f"{CONFIGS_CSV.relative_to(ROOT)} absent"]
    by_arm = {}
    for r in read_csv(CONFIGS_CSV):
        by_arm.setdefault(r["arm"], []).append(r)
    for arm in ARMS:
        rows = by_arm.get(arm, [])
        if len(rows) != 1:
            problems.append(f"configs.csv: {len(rows)} rows for {arm}")
            continue
        r = rows[0]
        if arm == CONTROL:
            nonblank = [k for k, v in r.items() if k != "arm" and v not in ("", None)]
            if nonblank:
                problems.append(f"configs.csv cpfa row has values in {nonblank}")
            continue
        for f, col in CONFIG_COLUMN.items():
            if not same_number(r.get(col), expansion.get(arm, {}).get(f)):
                problems.append(f"configs.csv {arm} {col} = {r.get(col)}, expansion {f} = {expansion.get(arm, {}).get(f)}")
        if r.get("sense_on_travel") != "0":
            problems.append(f"configs.csv {arm} sense_on_travel = {r.get('sense_on_travel')}, must be 0")
        if r.get("search_mode") != "walk" or not same_number(r.get("block_tour"), "0"):
            problems.append(f"configs.csv {arm} search_mode {r.get('search_mode')}, block_tour {r.get('block_tour')}")
    extra = sorted(set(by_arm) - set(ARMS))
    if extra:
        problems.append(f"configs.csv has arms outside the list: {extra}")
    return problems


def check_attributes(cells: dict, expected: dict) -> list:
    """attribute_mismatch: exact string compare (arms.attribute_check)."""
    problems = []
    for (arm, _d, _s), (r, m) in sorted(cells.items()):
        got, want = m.get("params", {}).get("cpfa_attributes", {}), expected[arm]
        extra, missing = sorted(set(got) - set(want)), sorted(set(want) - set(got))
        diff = sorted(k for k in set(got) & set(want) if got[k] != want[k])
        if extra or missing or diff:
            problems.append({"run_id": r["run_id"], "extra": extra, "missing": missing, "different": diff})
    return problems


def check_control(cells: dict, rows: list[dict]) -> tuple[list, list, int, list]:
    """control_mismatch (D-046). Valid S1 run: complete = 1 and not the dropped_run (SW and T7 form)."""
    dropped = load_json(S1_RULE_INPUTS)["dropped_run"]
    dropped = set([dropped] if isinstance(dropped, str) else dropped)
    s1: dict[tuple, list[dict]] = {}
    for r in rows:
        if r["set"] == "S1" and r["arm"] == CONTROL and r["complete"] == "1":
            s1.setdefault((r["distribution"], int(r["seed"])), []).append(r)
    mismatch, info, n_compared = [], [], 0
    for (arm, d, s), (r, _) in sorted(cells.items()):
        if arm != CONTROL:
            continue
        for q in s1.get((d, s), []):
            pair = {"distribution": d, "seed": s, "s2_collected": int(num(r["collected"])),
                    "s1_collected": int(num(q["collected"])), "s1_run": q["run_id"]}
            if q["run_id"] in dropped:
                info.append({**pair, "why": "S1 run dropped by its own check rule, not a valid run"})
                continue
            n_compared += 1
            if pair["s2_collected"] != pair["s1_collected"]:
                mismatch.append(pair)
    return mismatch, info, n_compared, sorted(dropped)


def sw_cells(rows: list[dict], arm: str, blocks: dict) -> dict[tuple, list[dict]]:
    out: dict[tuple, list[dict]] = {}
    for r in rows:
        if r["set"] == "SW" and r["arm"] == arm:
            d, s = r["distribution"], int(r["seed"])
            if d in blocks and s in blocks[d]:
                out.setdefault((d, s), []).append(r)
    return out


def filled(attrs: dict) -> dict[str, str]:
    return {**BUILD_DEFAULTS, **attrs}


def check_start_config(cells: dict, rows: list[dict], blocks: dict) -> tuple[list, dict]:
    """start_config_mismatch. (a) qmap-s2c01 vs SW qmap-sw cpfa_attributes by numeric value, build defaults
    filled in on both sides (D-069 a). (b) collected equal per (distribution, seed), all 70 pairs.
    An SW cell that is not one row, or an S2 cell that is not usable, cannot be confirmed: listed here."""
    start = CONFIGS[0]
    problems: list = []
    sw = sw_cells(rows, "qmap-sw", blocks)
    s2_sets = {json.dumps(m.get("params", {}).get("cpfa_attributes", {}), sort_keys=True)
               for (a, _d, _s), (_r, m) in cells.items() if a == start}
    sw_sets = set()
    for found in sw.values():
        for q in found:
            man = RUNS_DIR / "SW" / q["run_id"] / "manifest.json"
            if man.is_file():
                sw_sets.add(json.dumps(load_json(man).get("params", {}).get("cpfa_attributes", {}), sort_keys=True))
            else:
                problems.append(f"(a) SW manifest absent: {q['run_id']}")
    if not s2_sets or not sw_sets:
        problems.append(f"(a) attribute sets to compare: S2 {len(s2_sets)}, SW {len(sw_sets)}")
    for a_txt in s2_sets:
        for b_txt in sw_sets:
            a, b = filled(json.loads(a_txt)), filled(json.loads(b_txt))
            keys = sorted(set(a) | set(b))
            diff = [k for k in keys if not same_number(a.get(k), b.get(k))]
            if diff:
                problems.append({"part": "a", "different_keys": diff,
                                 "s2": {k: a.get(k) for k in diff}, "sw": {k: b.get(k) for k in diff}})
    n_equal, n_pairs = 0, 0
    for d in DISTS:
        for s in blocks[d]:
            n_pairs += 1
            found = sw.get((d, s), [])
            if len(found) != 1:
                problems.append(f"(b) SW qmap-sw {d}/s{s}: {len(found)} rows, cannot confirm")
                continue
            if (start, d, s) not in cells:
                problems.append(f"(b) S2 {start} {d}/s{s} not usable, cannot confirm")
                continue
            a, b = cells[(start, d, s)][0]["collected"], found[0]["collected"]
            if num(a) == num(b):
                n_equal += 1
            else:
                problems.append({"part": "b", "distribution": d, "seed": s, "s2_collected": num(a),
                                 "sw_collected": num(b), "sw_run": found[0]["run_id"]})
    return problems, {"pairs_equal": n_equal, "pairs_expected": n_pairs,
                      "n_attribute_sets": {"s2": len(s2_sets), "sw": len(sw_sets)}}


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
    """switch_not_reached counter source: manifest params first, else stdout.log IS_METRICS."""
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


def check_switch(cells: dict, blocks: dict, counters: dict) -> tuple[list, dict]:
    """switch_not_reached: any qmap config with n_switch_on_travel 0 in every one of its 70 runs, or the
    counter absent from both sources in every run."""
    pairs = [(d, s) for d in DISTS for s in blocks[d]]
    fired, detail = [], {}
    for arm in CONFIGS:
        vals = [counters.get((arm, d, s, "n_switch_on_travel")) for d, s in pairs if (arm, d, s) in cells]
        known = [v for v in vals if v is not None]
        st = {"n_runs": len(vals), "n_known": len(known), "sum": float(sum(known)),
              "all_absent": bool(vals) and not known,
              "zero_in_every_run": len(vals) == len(pairs) and len(known) == len(pairs) and all(v == 0 for v in known)}
        detail[arm] = st
        if st["all_absent"] or st["zero_in_every_run"]:
            fired.append(f"{arm}: n_switch_on_travel {'absent in every run' if st['all_absent'] else '0 in every run'}")
    return fired, detail


def check_xd_defined(cells: dict, blocks: dict) -> list[str]:
    return [d for d in GUARDED
            if not any((CONTROL, d, s) in cells and num(cells[(CONTROL, d, s)][0]["share_pheromone"]) == 0.0
                       for s in blocks[d])]


# ---------------------------------------------------------------- step 2: statistics (E1, E2, pick)

def column(cells: dict, arm: str, d: str, seeds: list[int], name: str) -> np.ndarray:
    return np.array([num(cells[(arm, d, s)][0][name]) for s in seeds], dtype=float)


def bootstrap(rng: np.random.Generator, diff: np.ndarray, n_res: int, level: float) -> tuple[float, float]:
    """SW form: a fresh index matrix per contrast."""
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


def n_changes(levels: dict[str, str]) -> int:
    return sum(not same_number(levels[f], str(START[f])) for f in TUNED)


def near_tie(rng: np.random.Generator, coll: dict, pick: str, others: list[str], n_res: int,
             level: float) -> list[dict]:
    """pick_rule.near_tie_band. k in NN order. Per draw, the 3 distributions in the order random, powerlaw,
    clustered, each resampled independently and paired across pick and k. S(k) = sum of the 3 paired means."""
    tail = (1.0 - level) / 2.0 * 100.0
    out = []
    for k in others:
        diffs = [coll[(pick, d)] - coll[(k, d)] for d in DISTS]
        stats = np.empty(n_res)
        for i in range(n_res):
            total = 0.0
            for diff in diffs:
                total += diff[rng.integers(0, diff.size, size=diff.size)].mean()
            stats[i] = total
        lo, hi = np.percentile(stats, [tail, 100.0 - tail])
        point = float(sum(diff.mean() for diff in diffs))
        out.append({"config": k, "S_point": point, "ci_low": float(lo), "ci_high": float(hi),
                    "in_band": bool(lo <= 0.0 <= hi)})
    return out


def stats_and_verdict(crit: dict, parsed: dict, cells: dict, blocks: dict, expansion: dict) -> dict:
    st, iv = crit["statistics"], crit["interval_settings"]
    rng = np.random.default_rng(iv["bootstrap_seed"])   # one generator, created once (interval_settings.order)
    n_res, level = iv["n_resamples"], iv["interval_level"]
    coll = {(a, d): column(cells, a, d, blocks[d], "collected") for a in ARMS for d in DISTS}
    sigma = {d: float(np.std(coll[(CONTROL, d)], ddof=1)) for d in DISTS}
    delta_d = {d: 2.0 * sigma[d] * math.sqrt(2.0 / st["delta_d"]["N_d"][d]) for d in DISTS}

    # 1 to 24: Delta_d(A - cpfa), A in NN order, distributions random, powerlaw, clustered within each A
    contrasts = []
    for a in CONFIGS:
        for d in DISTS:
            diff = coll[(a, d)] - coll[(CONTROL, d)]
            lo, hi = bootstrap(rng, diff, n_res, level)
            delta, line = float(diff.mean()), -delta_d[d]
            contrasts.append({
                "id": f"E1_{a}_{d}", "kind": "primary", "distribution": d, "a": a, "b": CONTROL,
                "N": int(diff.size), "delta": delta, "ci_low": lo, "ci_high": hi, "line": line,
                "passes": bool(delta >= line), "near_line": bool(lo < line < hi),
                "wins_losses_ties": [int((diff > 0).sum()), int((diff < 0).sum()), int((diff == 0).sum())],
                "per_seed_diff": diff.tolist()})

    x_d, flags = {}, {}
    for d in GUARDED:
        sp = column(cells, CONTROL, d, blocks[d], "share_pheromone")
        x_d[d] = {"X_d": parsed["X_factor"] * float(coll[(CONTROL, d)][sp == 0.0].mean()),
                  "n_cpfa_pheromone_zero": int((sp == 0.0).sum())}
        flags[d] = {a: coll[(a, d)] < x_d[d]["X_d"] for a in ARMS}

    lcm = math.lcm(*(len(blocks[d]) for d in DISTS))
    configs_out = {}
    for a in CONFIGS:
        prim = {r["distribution"]: r for r in contrasts if r["a"] == a}
        e1 = {d: {"passes": prim[d]["passes"], "delta": prim[d]["delta"], "line": prim[d]["line"],
                  "ci": [prim[d]["ci_low"], prim[d]["ci_high"]], "near_line": prim[d]["near_line"]} for d in DISTS}
        e2 = {}
        for d in GUARDED:
            b = int((~flags[d][CONTROL] & flags[d][a]).sum())
            c = int((flags[d][CONTROL] & ~flags[d][a]).sum())
            p = sign_test(b, c)
            e2[d] = {"X_d": x_d[d]["X_d"], "b": b, "c": c, "n": b + c, "p": p, "alpha": parsed["alpha"],
                     "passes": bool(not p < parsed["alpha"]),
                     "flagged_seeds_config": [s for s, f in zip(blocks[d], flags[d][a]) if f]}
        e1_pass = all(v["passes"] for v in e1.values())
        e2_pass = all(v["passes"] for v in e2.values())
        sums = {d: int(round(coll[(a, d)].sum())) for d in DISTS}
        configs_out[a] = {
            "levels": expansion[a], "n_changes_from_start": n_changes(expansion[a]),
            "E1": {"passes": e1_pass, "per_distribution": e1},
            "E2": {"passes": e2_pass, "per_distribution": e2},
            "eligible": bool(e1_pass and e2_pass),
            "failed": {"E1": [d for d, v in e1.items() if not v["passes"]],
                       "E2": [d for d, v in e2.items() if not v["passes"]]},
            "mean_collected": {d: float(coll[(a, d)].mean()) for d in DISTS},
            "score_3d": float(sum(coll[(a, d)].mean() for d in DISTS)),
            # exact tie on integers: lcm * score_3d = sum over d of sum_d * (lcm / N_d)
            "score_3d_times_lcm": sum(sums[d] * (lcm // len(blocks[d])) for d in DISTS)}

    eligible = [a for a in CONFIGS if configs_out[a]["eligible"]]
    pick, tied, band = None, [], []
    if eligible:
        best = max(configs_out[a]["score_3d_times_lcm"] for a in eligible)
        tied = [a for a in eligible if configs_out[a]["score_3d_times_lcm"] == best]
        pick = min(tied, key=lambda a: (configs_out[a]["n_changes_from_start"], CONFIGS.index(a)))
        band = near_tie(rng, coll, pick, [k for k in eligible if k != pick], n_res, level)
    state = "PICKED" if eligible else "NO_ELIGIBLE"
    frozen = pick if pick else CONFIGS[0]
    return {"state": state, "pick": pick, "fallback": None if pick else CONFIGS[0],
            "frozen_config": {"arm": frozen, "levels": expansion[frozen],
                              "why": "pick_rule.pick" if pick else "fallback (NO_ELIGIBLE): start values"},
            "eligible_configs": eligible, "tied_at_best": tied if len(tied) > 1 else [],
            "score_lcm": lcm,
            "near_tie": {"status": "report-only, never changes the pick (D-048)", "pick": pick, "band": band,
                         "in_band": [r["config"] for r in band if r["in_band"]]},
            "configs": configs_out, "lines": {"sigma_cpfa": sigma, "delta_d_S2": delta_d},
            "X_d": x_d, "rng": rng, "coll": coll, "flags": flags, "contrasts": contrasts}


# ---------------------------------------------------------------- step 3: report-only (report_only)

def paired_row(rng: np.random.Generator, diff: np.ndarray, n_res: int, level: float, cid: str, d: str, a: str, b: str) -> dict:
    lo, hi = bootstrap(rng, diff, n_res, level) if diff.size >= 2 else (float("nan"), float("nan"))
    return {"id": cid, "kind": "report_only", "distribution": d, "a": a, "b": b, "N": int(diff.size),
            "delta": float(diff.mean()) if diff.size else float("nan"), "ci_low": lo, "ci_high": hi,
            "line": None, "passes": None, "near_line": None}


def effects(rng: np.random.Generator, coll: dict, expansion: dict, n_res: int, level: float) -> list[dict]:
    """report_only.effects. Per seed: main effect of F = mean(high level of F) - mean(low level of F) over the
    4 + 4 configs. Interaction F x G = (mean(HH) + mean(LL) - mean(HL) - mean(LH)) / 2. Paired by seed."""
    lows = {f: min(float(expansion[a][f]) for a in CONFIGS) for f in TUNED}

    def high(a: str, f: str) -> bool:
        return float(expansion[a][f]) != lows[f]

    out = []
    for d in DISTS:
        m = np.vstack([coll[(a, d)] for a in CONFIGS])
        for f in TUNED:
            h = np.array([high(a, f) for a in CONFIGS])
            diff = m[h].mean(axis=0) - m[~h].mean(axis=0)
            out.append(paired_row(rng, diff, n_res, level, f"main_{f}", d, f"{f} high", f"{f} low"))
        for f, g in itertools.combinations(TUNED, 2):
            hf = np.array([high(a, f) for a in CONFIGS])
            hg = np.array([high(a, g) for a in CONFIGS])
            cell = lambda x, y: m[(hf == x) & (hg == y)].mean(axis=0)
            diff = (cell(True, True) + cell(False, False) - cell(True, False) - cell(False, True)) / 2.0
            out.append(paired_row(rng, diff, n_res, level, f"int_{f}x{g}", d, f"{f}x{g}", "half-difference"))
    return out


def collapse_block(rng: np.random.Generator, parsed: dict, cells: dict, blocks: dict, coll: dict, flags: dict,
                   x_d: dict, expansion: dict, n_res: int, level: float) -> dict:
    """report_only.collapse. Random is not guarded. Its count uses the X_d formula applied to the random
    control (labelled, no line, no action)."""
    fl = dict(flags)
    xr = {}
    sp = column(cells, CONTROL, "random", blocks["random"], "share_pheromone")
    if (sp == 0.0).any():
        xr = {"X_random_report_only": parsed["X_factor"] * float(coll[(CONTROL, "random")][sp == 0.0].mean()),
              "n_cpfa_pheromone_zero": int((sp == 0.0).sum())}
        fl["random"] = {a: coll[(a, "random")] < xr["X_random_report_only"] for a in ARMS}
    counts = {d: {a: int(fl[d][a].sum()) for a in ARMS} for d in fl}
    q_hi = [a for a in CONFIGS if float(expansion[a]["QMap"]) != 0.0]
    q_lo = [a for a in CONFIGS if float(expansion[a]["QMap"]) == 0.0]
    rows = []
    for d in DISTS:
        if d not in fl:
            continue
        diff = (np.sum([fl[d][a] for a in q_hi], axis=0) - np.sum([fl[d][a] for a in q_lo], axis=0)).astype(float)
        rows.append(paired_row(rng, diff, n_res, level, "collapse_QMap_0.5_vs_0", d,
                               f"collapse count over {q_hi}", f"collapse count over {q_lo}"))
    return {"X_d": x_d, "random": xr or {"X_random_report_only": None, "why": "no random cpfa run with share_pheromone 0"},
            "counts": counts, "qmap_contrast": rows}


def blocking(rng: np.random.Generator, coll: dict, flags: dict, blocks: dict, n_res: int, level: float) -> list[dict]:
    """report_only.blocking: Delta_d(A - cpfa) split by the control's regime per seed (X_d)."""
    rows = []
    for a in CONFIGS:
        for d in GUARDED:
            ctrl = flags[d][CONTROL]
            for name, sel in (("collapsed", ctrl), ("normal", ~ctrl)):
                diff = (coll[(a, d)] - coll[(CONTROL, d)])[sel]
                rows.append(paired_row(rng, diff, n_res, level, f"block_{name}", d, a, CONTROL))
    return rows


def columns_block(cells: dict, blocks: dict) -> dict:
    """report_only.columns. share_pheromone 'pooled' read as the mean of the per-run shares (labelled)."""
    out = {}
    for a in ARMS:
        out[a] = {}
        for d in DISTS:
            col = lambda n: column(cells, a, d, blocks[d], n)
            out[a][d] = {"collision_s_median": float(np.nanmedian(col("collision_s"))),
                         "share_pheromone_mean_of_runs": float(np.nanmean(col("share_pheromone"))),
                         "near_pickup_target_share_mean": float(np.nanmean(col("near_pickup_target_share")))
                         if not np.isnan(col("near_pickup_target_share")).all() else None}
    return out


def counters_block(cells: dict, blocks: dict, counters: dict) -> dict:
    out, nonzero_travel = {}, []
    for a in ARMS:
        out[a] = {}
        for d in DISTS:
            ent = {}
            for c in ("n_switch_on_travel", "n_map_arrivals", "n_travel_pickups"):
                vals = [counters.get((a, d, s, c)) for s in blocks[d]]
                ent[c] = {"sum": float(sum(v for v in vals if v is not None)),
                          "n_known": sum(v is not None for v in vals)}
            ent["n_halo_dropped_sum"] = float(np.nansum(column(cells, a, d, blocks[d], "n_halo_dropped")))
            out[a][d] = ent
            for s in blocks[d]:
                v = counters.get((a, d, s, "n_travel_pickups"))
                if v:
                    nonzero_travel.append({"arm": a, "distribution": d, "seed": s, "n_travel_pickups": v})
    return {"per_arm": out, "n_travel_pickups_nonzero": nonzero_travel}


def reproduction(cells: dict, rows: list[dict], blocks: dict) -> dict:
    """report_only.reproduction: S2 cpfa beside SW cpfa and T7 cpfa per (distribution, seed)."""
    lib = lambda m, k: m.get("params", {}).get("cpfa_attributes") if k == "cpfa_attributes" else m.get(k)
    out = {}
    for other in ("SW", "T7"):
        ref: dict[tuple, list[dict]] = {}
        for r in rows:
            if r["set"] == other and r["arm"] == CONTROL:
                ref.setdefault((r["distribution"], int(r["seed"])), []).append(r)
        equal, differ, absent = 0, [], []
        for d in DISTS:
            for s in blocks[d]:
                found = ref.get((d, s), [])
                if len(found) != 1:
                    absent.append(f"{d}/s{s} ({len(found)} rows)")
                    continue
                t = found[0]
                r, m = cells[(CONTROL, d, s)]
                if num(r["collected"]) == num(t["collected"]):
                    equal += 1
                    continue
                tp = RUNS_DIR / other / t["run_id"] / "manifest.json"
                tman = load_json(tp) if tp.is_file() else {}
                differ.append({"distribution": d, "seed": s, "s2": num(r["collected"]), other.lower(): num(t["collected"]),
                               "s2_run": r["run_id"], "other_run": t["run_id"],
                               "differing_keys": [k for k in REPRO_KEYS if lib(m, k) != lib(tman, k)]})
        out[other] = {"pairs_equal": equal, "pairs_differ": len(differ), "differences": differ, "absent": absent}
    return out


def sigma_diff(coll: dict) -> dict:
    return {a: {d: float(np.std(coll[(a, d)] - coll[(CONTROL, d)], ddof=1)) for d in DISTS} for a in CONFIGS}


def config_table(v: dict) -> list[dict]:
    """Task table (report-only): mean collected per distribution and % vs cpfa."""
    coll, out = v["coll"], []
    for a in ARMS:
        row = {"arm": a, "eligible": "" if a == CONTROL else v["configs"][a]["eligible"]}
        for d in DISTS:
            m, c = float(coll[(a, d)].mean()), float(coll[(CONTROL, d)].mean())
            row[f"mean_{d}"] = m
            row[f"pct_vs_cpfa_{d}"] = 100.0 * (m - c) / c if c else float("nan")
        row["score_3d"] = float(sum(coll[(a, d)].mean() for d in DISTS))
        out.append(row)
    return out


def write_rows(path: Path, keys: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(keys)
        for r in rows:
            w.writerow(["" if r.get(k) is None else py(r.get(k)) for k in keys])


CONTRAST_KEYS = ["id", "kind", "distribution", "a", "b", "N", "delta", "ci_low", "ci_high", "line", "passes", "near_line"]


# ---------------------------------------------------------------- main

def main() -> None:
    crit = load_json(CRITERIA)
    parsed = check_criteria_shape(crit)
    crit_sha = refuse_on_sha()
    blocks = seed_blocks(crit)
    expansion = expand_grid()
    expected = expected_attributes(expansion)
    warn_passes = bool(crit.get("check_warn_counts_as_pass", False))
    code_version = crit["code"]["code_version"]
    rows = read_csv(RUNS_CSV)
    header = {
        "title": "S2 tuning verdict", "mock": 0, "set": SET,
        "criteria_file": CRITERIA_REL, "criteria_sha256": crit_sha,
        "grid_file": GRID_REL, "grid_sha256": sha256(GRID),
        "rates_file": RATES_REL, "rates_file_sha256": sha256(RATES_FILE),
        "script": "results/real/S2/s2_verdict.py", "script_sha256": sha256(Path(__file__)),
        "runs_csv_sha256": sha256(RUNS_CSV), "s0v2_invariance_sha256": sha256(S0V2_FILE),
        "check_warn_counts_as_pass": warn_passes,
        "reading_choices": [
            "sha_mismatch is a refusal with no output (verdict_plan.md step 1), not a written no_verdict",
            "s0v2_not_passed: invariance.json pairs and criteria sha, and the S0v2 cpfa code_version v6. "
            "Commit equality with S2 is not required (code.precondition names v6 only). Shown as info",
            "build_mismatch: the manifest key is git_commit. runs.csv code_commit is checked too",
            "grid_mismatch: expansion re-implemented (make_runs.py form, JSON key order). configs.csv has no "
            "SwitchWithin column, so SwitchWithin is checked on the expansion only",
            "attribute_mismatch: exact string compare. start_config_mismatch (a): numeric, defaults filled both sides",
            "start_config_mismatch (b): an SW or S2 cell that is not one usable row cannot be confirmed and is listed",
            "control_mismatch: valid S1 run = complete 1 and not the dropped_run of prereg_rule_inputs.json",
            "switch_not_reached: '0 in every run' needs the counter known in all 70 runs",
            "near_line = ci_low < line < ci_high (strict, T7 and SW form)",
            "near-tie in_band = ci_low <= 0 <= ci_high (interval covers 0, closed)",
            "exact tie on integers: lcm * score_3d = sum over d of sum_d * (lcm / N_d)",
            "effects: main = mean(high) - mean(low) per seed. Interaction = half-difference of the 2x2 means",
            "collapse random: the X_d formula applied to the random control, report-only, no line",
            "share_pheromone 'pooled' read as the mean of per-run shares",
        ],
    }

    cells, cell_problems, notes, checker = check_cells(rows, blocks, warn_passes)
    build_problems, commits = check_build(cells, code_version)
    s0v2_problems, s0v2_info = check_s0v2(rows, commits, code_version)
    counters, counter_diffs, counter_sources = read_counters(cells)
    mismatch, control_info, n_control, s1_dropped = check_control(cells, rows)
    start_problems, start_info = check_start_config(cells, rows, blocks)
    switch_fired, switch_detail = check_switch(cells, blocks, counters)
    states = {
        "s0v2_not_passed": s0v2_problems,
        "build_mismatch": build_problems,
        "missing_cell": cell_problems,
        "grid_mismatch": check_grid(expansion),
        "attribute_mismatch": check_attributes(cells, expected),
        "control_mismatch": mismatch,
        "start_config_mismatch": start_problems,
        "switch_not_reached": switch_fired,
        "X_d_undefined": check_xd_defined(cells, blocks),
    }
    assert tuple(states) == GATE_ORDER
    fired = [k for k, v in states.items() if v]
    n_expected = len(ARMS) * sum(len(v) for v in blocks.values())
    gate = {"fired": fired, "details": states, "notes": notes, "checker": checker, "code_commit": commits,
            "n_cells_usable": len(cells), "n_cells_expected": n_expected,
            "evaluated_on_partial_cells": len(cells) < n_expected,
            "s0v2": s0v2_info, "expansion": expansion,
            "control": {"n_pairs_compared": n_control, "s1_dropped_runs": s1_dropped, "info": control_info},
            "start_config": start_info, "switch": switch_detail,
            "counters": {"sources": counter_sources, "manifest_vs_stdout_differences": counter_diffs}}
    if fired:
        write_json({**header, "state": "no_verdict", "no_verdict_reasons": fired, "pick": None,
                    "frozen_config": None, "gate": gate,
                    "note": "stopped before any Delta, sigma, X_d or collapse flag (no_verdict_states.rule). "
                            "Nothing is frozen (fallback.not_a_fallback)"})
        print(f"STATE no_verdict: {fired}. cells {len(cells)}/{n_expected}. Wrote {OUT_JSON}")
        return

    v = stats_and_verdict(crit, parsed, cells, blocks, expansion)
    rng, coll, flags = v["rng"], v["coll"], v["flags"]
    iv = crit["interval_settings"]
    n_res, level = iv["n_resamples"], iv["interval_level"]
    # report_only, in listed order, after the pick (interval_settings.order)
    eff = guarded("effects", effects, rng, coll, expansion, n_res, level)
    col = guarded("collapse", collapse_block, rng, parsed, cells, blocks, coll, flags, v["X_d"],
                  expansion, n_res, level)
    blk = guarded("blocking", blocking, rng, coll, flags, blocks, n_res, level)
    report = {"status": "report-only. No threshold, no verdict, no action (report_only.status)",
              "config_table": guarded("config_table", config_table, v),
              "effects": eff, "collapse": col, "blocking": blk,
              "columns": guarded("columns", columns_block, cells, blocks),
              "counters": guarded("counters", counters_block, cells, blocks, counters),
              "reproduction": guarded("reproduction", reproduction, cells, rows, blocks),
              "sigma_diff": guarded("sigma_diff", sigma_diff, coll)}

    contrasts = list(v["contrasts"])
    contrasts += [{"id": f"neartie_{r['config']}", "kind": "report_only", "distribution": "sum_3d",
                   "a": v["pick"], "b": r["config"], "N": None, "delta": r["S_point"], "ci_low": r["ci_low"],
                   "ci_high": r["ci_high"], "line": None, "passes": None, "near_line": None}
                  for r in v["near_tie"]["band"]]
    for block in (eff, col.get("qmap_contrast") if isinstance(col, dict) else None, blk):
        if isinstance(block, list):
            contrasts += block
    write_rows(OUT_CSV, CONTRAST_KEYS, contrasts)
    if isinstance(eff, list):
        write_rows(OUT_EFFECTS, CONTRAST_KEYS, eff)
    if isinstance(report["config_table"], list):
        keys = ["arm", "eligible", *(f"{p}_{d}" for d in DISTS for p in ("mean", "pct_vs_cpfa")), "score_3d"]
        write_rows(OUT_TABLE, keys, report["config_table"])

    write_json({**header, "state": v["state"], "pick": v["pick"], "fallback": v["fallback"],
                "frozen_config": v["frozen_config"], "eligible_configs": v["eligible_configs"],
                "tied_at_best": v["tied_at_best"], "near_tie": v["near_tie"],
                "configs": v["configs"], "lines": v["lines"], "X_d": v["X_d"], "score_lcm": v["score_lcm"],
                "contrasts": v["contrasts"], "report_only": report, "gate": gate})
    print(f"STATE {v['state']}. pick {v['pick']}. fallback {v['fallback']}. eligible {v['eligible_configs']}. "
          f"near-tie {v['near_tie']['in_band']}. Wrote {OUT_JSON}, {OUT_CSV}, {OUT_EFFECTS}, {OUT_TABLE}")


if __name__ == "__main__":
    main()
