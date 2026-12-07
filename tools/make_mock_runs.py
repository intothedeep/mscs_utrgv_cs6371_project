"""MOCK generator (U2): 428 fake runs (S0 30, S0det 2, S1 90, S2 6, S3 300) that satisfy the run schema.

Every value here is invented. Nothing is simulated. The runs exist to prove the flow
(check, collect, analyze, report) before any real pipeline exists (MVP1).
Safety: writes only to mock/runs/. Any other --out exits before writing.
Each set folder also gets configs.csv, written by make_runs.write_configs (D-033, D-039).
Determinism: all random streams derive from GEN_SEED, so two calls give identical files.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

import make_runs
import schema as S

OUT_ROOT = Path(__file__).resolve().parent.parent / S.KIND_MOCK / "runs"
GEN_SEED = 20261112
STAMP = "20261112-000000"   # fixed, so runids repeat between generator calls
# check_runs.py keys runs by folder name, so S0det needs stamps that S0 never uses (its vendor cell is also in S0).
SET_STAMP = {"S0det": "20261112-000100"}
N_ROBOTS = 24
ARENA_HALF_M = 5.0
SEED_SD, NOISE_SD = 12.0, 6.0   # shared seed effect, then per-arm noise (invented)
# Invented mean of `collected` per distribution: (cpfa, qmap). One up, one flat, one down,
# so all 3 verdict words can appear. These are not predictions.
MOCK_MEAN = {"random": (240.0, 258.0), "powerlaw": (300.0, 300.0), "clustered": (360.0, 338.0)}
# Invented branch mix of departures per arm.
BRANCH_P = {
    "cpfa": {"fidelity": 0.35, "pheromone": 0.35, "random": 0.30},
    "qmap": {"fidelity": 0.25, "pheromone": 0.25, "map": 0.35, "fallback_random": 0.05,
             "random": 0.10},
}
MOCK_SETS = ("S0", "S0det", "S1", "S2", "S3")
PREREG_SETS = ("S3",)
# S0det and S2 are absent from schema.SET_CELLS (they have no fixed cell list), so the cells sit here.
S0DET_CELL, S0DET_RUNS = ("vendor", "random", 3001), 2     # one cell run twice: the determinism pair
# D-044 (M2 gate B1): the one mock run whose score line exceeds its last per-minute row, so check_runs.py
# shows its WARN branch (D-043) on mock data. The gap is 1, inside the bound (0 to 3).
# It sits in S2, not in S1 (M3 gate B1): the headroom run reads mock S1 and needs 3 complete distributions.
GAP_RUN, FINAL_STEP_GAP = ("S2", f"{S.S2_ARM_PREFIX}90", "powerlaw", 1001), 1
# The two arms of an invariance pair must come from different builds (N2). Mock marks, 12 characters.
MOCK_BUILD = {"vendor": S.MOCK_MARK + "baseline", "ours": S.MOCK_MARK + "ours"}
S2_SEED = 1001                                                # first S2 tuning seed (DESIGN 6.1)
# Arm numbers 90 and 91 lie outside Table 6b on purpose. Values are the XML attributes of run.argos.
S2_ARM_PARAMS = {
    f"{S.S2_ARM_PREFIX}90": {"SearchMode": "walk", "RHalo": "0", "QMap": "0.5", "TRes": "60", "BlockTour": "1"},
    f"{S.S2_ARM_PREFIX}91": {"SearchMode": "hybrid", "RHalo": "0.6", "QMap": "0.5", "TRes": "60", "BlockTour": "0"},
}
TOOL_NAMES = ("run_argos", "make_runs", "schema")   # keys of params.tool_sha (N3)
BLOCK_ARM, HYBRID_ARM = list(S2_ARM_PARAMS)


# ---- pure builders ---------------------------------------------------------------

def mock_cells(set_name: str) -> list[tuple[str, str, int]]:
    """(arm, distribution, seed) of every run of a mock set. report.py counts against this list."""
    if set_name == "S0det":
        return [S0DET_CELL] * S0DET_RUNS
    if set_name == "S2":
        return [(a, d, S2_SEED) for a in S2_ARM_PARAMS for d in S.DISTRIBUTIONS]
    arms, seeds_of = S.SET_CELLS[set_name]
    return [(a, d, s) for a in arms for d in S.DISTRIBUTIONS for s in seeds_of[d]]


def cpfa_attributes(arm: str) -> dict[str, str]:
    """The <CPFA> attributes of the run.argos a real run of this arm would carry. The vendor has none."""
    if arm == S.ARMS[0]:
        return {}
    return {make_runs.SWITCH: "1" if make_runs.is_informed(arm) else "0", **S2_ARM_PARAMS.get(arm, {})}


def stream_arm(arm: str) -> str:
    """The arm whose invented distribution a run copies. The vendor build equals cpfa with the switch off."""
    if arm == S.ARMS[0]:
        return S.ARMS[1]
    return S.ARMS[2] if arm.startswith(S.ABLATION_ARM_PREFIX) else arm


def build_queries(arm: str, n_dep: int, rng: np.random.Generator) -> list[list]:
    """One row per departure. Cost columns are filled only on rows that asked the map."""
    p = BRANCH_P[arm]
    branches = rng.choice(list(p), size=n_dep, p=list(p.values()))
    times = np.sort(rng.uniform(0, S.SIM_SECONDS, n_dep)).round(2)
    rows, n_points = [], 0
    for i, (t, branch) in enumerate(zip(times, branches)):
        n_points += int(rng.integers(0, 4))
        base = [float(t), f"R{int(rng.integers(0, N_ROBOTS))}", str(branch)]
        if branch in S.QUERY_ANSWER_BRANCHES:
            leaves = 1 + i // 4
            cost = [int(rng.integers(10, 80)), 2 * leaves + 1, leaves, n_points,
                    round(float(rng.uniform(1, 30)), 1),
                    *np.round(rng.uniform(-ARENA_HALF_M, ARENA_HALF_M, 2), 2).tolist(),
                    round(float(rng.uniform(0.5, 8)), 2), int(rng.random() < 0.8)]
            if branch == "fallback_random":   # N14: the logger leaves target, distance and reached empty
                cost[-4:] = [""] * 4          # when the query has no answer (run_logger.h LogMapQuery)
        else:
            cost = [""] * (len(S.QUERIES_COLUMNS) - len(base))
        rows.append(base + cost)
    return rows


def build_points(n_rows: int, kind: str, rng: np.random.Generator) -> list[list]:
    t = np.sort(rng.uniform(0, S.SIM_SECONDS, n_rows)).round(2)
    xy = rng.uniform(-ARENA_HALF_M, ARENA_HALF_M, (n_rows, 2)).round(2)
    return [[float(a), f"R{int(rng.integers(0, N_ROBOTS))}", float(x), float(y), kind]
            for a, (x, y) in zip(t, xy)]


def build_arm_points(arm: str, collected: int, n_dep: int, rng: np.random.Generator) -> list[list]:
    """Every arm logs pickups. Only qmap uploads visits (D-030). Time order, as the logger writes."""
    rows = build_points(collected + int(rng.integers(0, 20)), S.POINT_KINDS[1], rng)
    if arm == "qmap":
        rows += build_points(min(n_dep, 150), S.POINT_KINDS[0], rng)
    return sorted(rows, key=lambda r: r[0])


def layout_sha(distribution: str, seed: int) -> str:
    """Same for both arms of a (distribution, seed). Starts MOCK so it cannot pass for a hash."""
    digest = hashlib.sha256(f"{GEN_SEED}/{distribution}/{seed}".encode()).hexdigest()
    return S.MOCK_MARK + digest[:12 - len(S.MOCK_MARK)]


def build_run(set_name: str, arm: str, distribution: str, seed: int, stamp: str = STAMP) -> dict:
    """One run. `vendor` keeps the draws of cpfa and drops what the vendor build never writes."""
    dist_i, base = S.DISTRIBUTIONS.index(distribution), stream_arm(arm)
    is_vendor = arm == S.ARMS[0]

    def ours(value: Any) -> Any:   # the vendor build prints no IS_METRICS line (D-014): null for the vendor arm
        return None if is_vendor else value

    arm_mean = MOCK_MEAN[distribution][S.ARMS.index(base) - 1]   # cpfa -> 0, qmap -> 1
    cfg = [int(arm.removeprefix(S.S2_ARM_PREFIX))] if arm.startswith(S.S2_ARM_PREFIX) else []
    key = [GEN_SEED, seed, dist_i, S.ARMS.index(base), *cfg]
    seed_effect = np.random.default_rng([GEN_SEED, seed, dist_i, 99]).normal(0, SEED_SD)
    rng = np.random.default_rng(key)
    collected = max(0, round(arm_mean + seed_effect + rng.normal(0, NOISE_SD)))
    per_minute = np.cumsum(rng.multinomial(collected, np.full(12, 1 / 12))).tolist()
    if (set_name, arm, distribution, seed) == GAP_RUN:
        collected += FINAL_STEP_GAP   # a delivery in the final step: the score line is ahead of minute 12
    build = MOCK_BUILD["vendor" if is_vendor else "ours"]
    n_dep = 2 * collected + int(rng.integers(0, 100))
    queries = build_queries(base, n_dep, rng)
    new_rng = np.random.default_rng([*key, 2])                      # schema v2 values
    t6_rng = np.random.default_rng([*key, 3])                       # T6 and hybrid values (D-039)
    runid = f"{S.MOCK_PREFIX}{stamp}_{arm}_{distribution}_s{seed}"
    wall_s = round(float(rng.normal(6, 1)), 2)
    travel_s, search_s = round(float(rng.normal(4300, 150)), 1), round(float(rng.normal(8600, 300)), 1)
    collision_s = round(float(new_rng.normal(900, 60)), 1)
    n_giveup = int(new_rng.integers(10, 40))                        # invented; both mock arms run our build
    points = build_arm_points(base, collected, n_dep, new_rng)
    n_crowd = int(t6_rng.integers(5, 30)) if arm == HYBRID_ARM else None
    n_halo = int(t6_rng.integers(20, 200)) if arm == HYBRID_ARM else 0
    n_spiral = n_crowd + int(t6_rng.integers(0, 10)) if n_crowd is not None else 0
    n_tour = int(t6_rng.integers(20, 80)) if arm == BLOCK_ARM else None
    n_cells = max(1, int(n_tour * t6_rng.uniform(2.0, 4.0))) if n_tour is not None else None
    manifest = {
        S.K.schema_version: S.SCHEMA_VERSION, S.K.mock: 1, S.K.set: set_name, S.K.arm: arm,
        S.K.distribution: distribution, S.K.seed: seed,
        S.K.git_commit: S.MOCK_MARK, S.K.git_dirty: 0,
        S.K.lib_sha: {S.L.controller: build, S.L.loop: build, S.L.map: ours(build)},
        S.K.xml_sha: S.MOCK_MARK, S.K.prereg_sha: S.MOCK_MARK if set_name in PREREG_SETS else None,
        S.K.nest_radius_xml: 0.25, S.K.nest_radius_eff: 0.456, S.K.respawn: 1,
        S.K.param_set: "xml10", S.K.layout_sha: ours(layout_sha(distribution, seed)),
        S.K.wall_s: wall_s,
        S.K.code_version: S.MOCK_MARK, S.K.code_sha: S.MOCK_MARK,
        S.K.params: {S.PA.random_seed: seed, S.PA.max_sim_time_s: S.SIM_SECONDS,
                     S.PA.food_distribution: S.DISTRIBUTION_CODES[distribution],
                     "mock_generator_seed": GEN_SEED,
                     "cpfa_attributes": cpfa_attributes(arm),   # as a real manifest (N4)
                     make_runs.TOOL_SHA_KEY: {k: S.MOCK_MARK for k in TOOL_NAMES},
                     make_runs.TOOLS_DIRTY_KEY: 0},
        S.K.env: {S.E.machine: S.MOCK_MARK, S.E.argos: S.MOCK_MARK, S.E.threads: 0},
        S.K.metrics: {
            S.MT.collected: collected, S.MT.sim_time_s: float(S.SIM_SECONDS), S.MT.complete: 1,
            S.MT.n_departures: ours(n_dep), S.MT.travel_s: ours(travel_s), S.MT.search_s: ours(search_s),
            S.MT.collision_s: collision_s,   # read from the vendor iAntTagData file, every arm
            S.MT.n_crowd_switch: n_crowd,    # hybrid only
            S.MT.n_halo_dropped: ours(n_halo), S.MT.n_giveup: ours(n_giveup),
            S.MT.n_spiral_start: ours(n_spiral),
            S.MT.n_block_tour: n_tour, S.MT.n_block_cells_reached: n_cells},   # block_tour = 1 only
    }
    return {
        "runid": runid, "manifest": manifest,
        S.FILE_ARGOS: "MOCK stub: not an ARGoS experiment file. No simulator ran.\n",
        S.FILE_STDOUT: (f"MOCK stub stdout. No simulator ran.\n"
                        f"{collected:.6f}, {S.SIM_SECONDS:.6f}, {seed}\n"
                        f"NestRadius={manifest[S.K.nest_radius_eff]}\n"),
        S.FILE_FORAGE: [[m + 1, v] for m, v in enumerate(per_minute)],
        S.FILE_QUERIES: [] if is_vendor else queries,
        # Own stream: the v1 columns keep their values. cpfa writes pickups only (D-030).
        S.FILE_POINTS: [] if is_vendor else points,
    }


# ---- I/O edge --------------------------------------------------------------------

def write_csv(path: Path, header: tuple[str, ...], rows: list[list]) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def write_run(root: Path, set_name: str, run: dict) -> None:
    folder = root / set_name / run["runid"]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / S.FILE_ARGOS).write_text(run[S.FILE_ARGOS])
    (folder / S.FILE_STDOUT).write_text(run[S.FILE_STDOUT])
    (folder / S.FILE_MANIFEST).write_text(json.dumps(run["manifest"], indent=2) + "\n")
    write_csv(folder / S.FILE_FORAGE, S.FORAGE_COLUMNS, run[S.FILE_FORAGE])
    write_csv(folder / S.FILE_QUERIES, S.QUERIES_COLUMNS, run[S.FILE_QUERIES])
    write_csv(folder / S.FILE_POINTS, S.POINTS_COLUMNS, run[S.FILE_POINTS])


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT_ROOT,
                    help="must be mock/runs (anything else is refused)")
    args = ap.parse_args(argv)
    if args.out.resolve() != OUT_ROOT.resolve():
        print(f"refused: --out must be {OUT_ROOT}, got {args.out.resolve()}")
        return 1
    n = 0
    for set_name in MOCK_SETS:
        seen: Counter = Counter()
        for arm, distribution, seed in mock_cells(set_name):
            seen[(arm, distribution, seed)] += 1   # a repeated cell gets a later stamp (S0det)
            first = SET_STAMP.get(set_name, STAMP)
            stamp = f"{first[:-2]}{int(first[-2:]) + seen[(arm, distribution, seed)] - 1:02d}"
            write_run(OUT_ROOT, set_name, build_run(set_name, arm, distribution, seed, stamp))
            n += 1
        arms = list(dict.fromkeys(a for a, _, _ in mock_cells(set_name)))
        make_runs.write_configs(OUT_ROOT / set_name, arms, S2_ARM_PARAMS)
    print(f"wrote {n} MOCK runs to {OUT_ROOT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
