"""T7 root-cause numbers (post hoc, no verdict). numpy only (D-011). Reads saved outputs only.

Serves results/real/T7/root_cause.md. Not pre-registered: every reading here is post hoc and carries no
threshold. It never touches T7_verdict.json or the verdict generator.

Inputs: results/real/runs.csv (set T7), runs/T7/<run_id>/{queries.csv, points.csv, manifest.json},
results/real/T7/T7_verdict.json (flagged seeds, lines).

Run from the project folder:
    unset VIRTUAL_ENV; OMP_NUM_THREADS=1 timeout 300 uv run python results/real/T7/root_cause_numbers.py
Writes results/real/T7/root_cause_numbers.json.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNS_CSV = ROOT / "results" / "real" / "runs.csv"
RUNS_DIR = ROOT / "runs" / "T7"
VERDICT = HERE / "T7_verdict.json"
OUT = HERE / "root_cause_numbers.json"

ARMS = ("cpfa", "qmap-ref", "qmap-t7")
DISTS = ("random", "powerlaw", "clustered")
N_ROBOTS = 24            # stdout.log "Number of robots=24"
SIM_S = 720.0            # manifest max_sim_time_s
CAP_M = 1.5              # step 2 level (SMK_diagnosis.md 5.5)
FIRST_DEPARTURE_T = 1.0  # rows at t = 0.5 are first departures from start positions, not from the nest
TIME_BINS = ((0.0, 1.0), (1.0, 60.0), (60.0, 240.0), (240.0, 480.0), (480.0, 720.5))
DIST_EDGES = (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 99.0)
SWEEP_WINDOW_S = 120.0   # post hoc choice: an out-leg in the last 2 min counts as "passed"
SWEEP_RADIUS_M = 0.3     # post hoc choice: about one map cell (MapCellSize 0.3125)


def py(x: object) -> object:
    if isinstance(x, dict):
        return {str(k): py(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [py(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return None if math.isnan(float(x)) else round(float(x), 4)
    return x


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def mean(v: list[float]) -> float:
    return float(np.mean(v)) if v else float("nan")


def fit(x: list[float], y: list[float]) -> dict:
    """Least-squares line y = slope * x + intercept. Tests 'leg time is linear in distance'."""
    if len(x) < 3:
        return {"n": len(x), "slope_s_per_m": None, "intercept_s": None}
    slope, icpt = np.polyfit(np.array(x), np.array(y), 1)
    return {"n": len(x), "slope_s_per_m": slope, "intercept_s": icpt,
            "implied_speed_m_per_s": (1.0 / slope) if slope > 0 else None}


# ---------------------------------------------------------------- per-run trips

def run_trips(run_id: str) -> tuple[list[dict], list[dict], list[dict]]:
    """Join nest decisions (queries.csv) with pickups (points.csv) per robot.
    Leg 1 = decision -> first pickup before the next decision. Leg 2 = pickup -> next decision."""
    folder = RUNS_DIR / run_id
    queries = read_csv(folder / "queries.csv")
    pickups = [r for r in read_csv(folder / "points.csv") if r["kind"] == "pickup"]
    by_robot_p: dict[str, list[tuple[float, float, float]]] = {}
    for r in pickups:
        by_robot_p.setdefault(r["robot"], []).append((float(r["t_s"]), float(r["x"]), float(r["y"])))
    by_robot_q: dict[str, list[dict]] = {}
    for r in queries:
        by_robot_q.setdefault(r["robot"], []).append(r)
    trips = []
    for robot, rows in by_robot_q.items():
        rows.sort(key=lambda r: float(r["t_s"]))
        picks = sorted(by_robot_p.get(robot, []))
        for i, q in enumerate(rows):
            t0 = float(q["t_s"])
            t_next = float(rows[i + 1]["t_s"]) if i + 1 < len(rows) else None
            end = t_next if t_next is not None else SIM_S + 0.5
            hit = next((p for p in picks if t0 < p[0] <= end), None)
            has_target = q["branch"] == "map" and q["target_x"] != ""
            tx, ty = (float(q["target_x"]), float(q["target_y"])) if has_target else (math.nan, math.nan)
            if q["branch"] == "map":
                kind = "outleg_find" if (q["reached"] == "0" and hit) else ("arrived" if q["reached"] == "1" else "cut_at_end")
            else:
                kind = q["branch"]
            if hit is None and t_next is not None:
                kind = "giveup_" + kind
            trips.append({
                "robot": robot, "t": t0, "kind": kind, "branch": q["branch"], "first": t0 < FIRST_DEPARTURE_T,
                "complete": t_next is not None,
                "dist_m": float(q["dist_m"]) if has_target else math.nan,
                "r_target": math.hypot(tx, ty), "tx": tx, "ty": ty,
                "t_pick": hit[0] if hit else math.nan,
                "px": hit[1] if hit else math.nan, "py": hit[2] if hit else math.nan,
                "r_pick": math.hypot(hit[1], hit[2]) if hit else math.nan,
                "leg1": (hit[0] - t0) if hit else math.nan,
                "leg2": (t_next - hit[0]) if (hit and t_next is not None) else math.nan,
            })
    pick_rows = [{"t": t, "r": math.hypot(x, y)} for t, x, y in
                 ((float(r["t_s"]), float(r["x"]), float(r["y"])) for r in pickups)]
    return trips, pick_rows, queries


def mark_swept(trips: list[dict]) -> None:
    """For each non-first map trip: did any out-leg of the last SWEEP_WINDOW_S pass within SWEEP_RADIUS_M of
    its target? Out-leg = straight segment nest (0,0) -> pickup (out-leg find) or -> target (other map trips).
    Same geometry in both qmap arms. Only qmap-t7 senses on that segment, so ref is the blind control."""
    map_trips = [tr for tr in trips if tr["branch"] == "map" and not tr["first"]]
    times = np.array([tr["t"] for tr in map_trips], dtype=float)
    ends = np.array([(tr["px"], tr["py"]) if tr["kind"] == "outleg_find" else (tr["tx"], tr["ty"])
                     for tr in map_trips], dtype=float).reshape(-1, 2)
    for tr in trips:
        tr["swept"] = None
    for tr in map_trips:
        mask = (times >= tr["t"] - SWEEP_WINDOW_S) & (times < tr["t"])
        if not mask.any():
            tr["swept"] = False
            continue
        e = ends[mask]                                   # segments from the nest centre (0,0) to e
        p = np.array((tr["tx"], tr["ty"]))
        den = (e * e).sum(axis=1)
        s = np.clip(np.where(den > 0, (e @ p) / np.where(den > 0, den, 1.0), 0.0), 0.0, 1.0)
        dist = np.linalg.norm(p - s[:, None] * e, axis=1)
        tr["swept"] = bool((dist <= SWEEP_RADIUS_M).any())


# ---------------------------------------------------------------- summaries

def leg_summary(trips: list[dict]) -> dict:
    out = {}
    kinds = sorted({t["kind"] for t in trips})
    for k in kinds:
        sel = [t for t in trips if t["kind"] == k and not t["first"]]
        out[k] = {"n": len(sel),
                  "leg1_mean_s": mean([t["leg1"] for t in sel if not math.isnan(t["leg1"])]),
                  "leg2_mean_s": mean([t["leg2"] for t in sel if not math.isnan(t["leg2"])]),
                  "r_pick_mean_m": mean([t["r_pick"] for t in sel if not math.isnan(t["r_pick"])]),
                  "dist_m_mean": mean([t["dist_m"] for t in sel if not math.isnan(t["dist_m"])])}
    return out


def outleg_geometry(trips: list[dict]) -> dict:
    finds = [t for t in trips if t["kind"] == "outleg_find" and not t["first"]]
    arrived = [t for t in trips if t["kind"] == "arrived" and not t["first"]]
    frac = [t["r_pick"] / t["r_target"] for t in finds if t["r_target"] > 0]
    d_find = [math.hypot(t["px"] - t["tx"], t["py"] - t["ty"]) for t in finds]
    d_arr = [math.hypot(t["px"] - t["tx"], t["py"] - t["ty"]) for t in arrived if not math.isnan(t["px"])]
    q = lambda v: [float(x) for x in np.percentile(v, [25, 50, 75])] if v else None
    return {"n_outleg_finds": len(finds),
            "frac_r_pick_over_r_target_q25_50_75": q(frac),
            "share_find_within_0.3m_of_target": (float(np.mean(np.array(d_find) <= 0.3)) if d_find else None),
            "pick_to_target_m_outleg_find_median": (float(np.median(d_find)) if d_find else None),
            "pick_to_target_m_arrived_median": (float(np.median(d_arr)) if d_arr else None),
            "leg1_vs_r_pick_outleg_find": fit([t["r_pick"] for t in finds], [t["leg1"] for t in finds])}


def leg_fits(trips: list[dict]) -> dict:
    done = [t for t in trips if not t["first"] and not math.isnan(t["leg2"])]
    arrived = [t for t in trips if t["kind"] == "arrived" and not t["first"] and not math.isnan(t["leg1"])]
    return {"leg2_vs_r_pick_all_finds": fit([t["r_pick"] for t in done], [t["leg2"] for t in done]),
            "leg1_vs_dist_m_arrived": fit([t["dist_m"] for t in arrived], [t["leg1"] for t in arrived]),
            "leg1_by_dist_bin_arrived": {f"{a}-{b}": {"n": len(v), "leg1_mean_s": mean(v)}
                                         for a, b in zip(DIST_EDGES[:-1], DIST_EDGES[1:])
                                         for v in [[t["leg1"] for t in arrived if a <= t["dist_m"] < b]]}}


def swept_summary(trips: list[dict]) -> dict:
    out = {}
    for flag in (True, False):
        # Only trips that ended in a pickup. A last trip cut at 720 s has no pickup and no leg 1.
        sel = [t for t in trips if t.get("swept") is flag and t["kind"] in ("arrived", "outleg_find")
               and not math.isnan(t["leg1"])]
        arr = [t for t in sel if t["kind"] == "arrived"]
        out["swept" if flag else "not_swept"] = {
            "n_map_trips": len(sel),
            # Segments all start at the nest, so near targets are swept more often: compare distances too.
            "dist_m_mean": mean([t["dist_m"] for t in sel]),
            "arrived_dist_m_mean": mean([t["dist_m"] for t in arr]),
            "share_outleg_find": (len(sel) - len(arr)) / len(sel) if sel else None,
            "arrived_leg1_mean_s": mean([t["leg1"] for t in arr]),
            "arrived_pick_to_target_m_mean": mean([math.hypot(t["px"] - t["tx"], t["py"] - t["ty"]) for t in arr])}
    n_all = sum(v["n_map_trips"] for v in out.values())
    out["share_of_targets_swept"] = out["swept"]["n_map_trips"] / n_all if n_all else None
    return out


def time_bins(trips: list[dict], picks: list[dict]) -> dict:
    out = {}
    for a, b in TIME_BINS:
        q = [t for t in trips if t["branch"] == "map" and a <= t["t"] < b and not math.isnan(t["dist_m"])]
        p = [x["r"] for x in picks if a <= x["t"] < b]
        out[f"{a:g}-{b:g}"] = {"n_map_queries": len(q),
                               "dist_m_mean": mean([t["dist_m"] for t in q]),
                               "r_target_mean": mean([t["r_target"] for t in q]),
                               "share_dist_over_cap": (float(np.mean([t["dist_m"] > CAP_M for t in q])) if q else None),
                               "n_pickups": len(p), "r_pick_mean": mean(p)}
    q_all = [t for t in trips if t["branch"] == "map" and not math.isnan(t["dist_m"])]
    q_nest = [t for t in q_all if not t["first"]]
    out["share_dist_over_cap_all_rows"] = float(np.mean([t["dist_m"] > CAP_M for t in q_all])) if q_all else None
    out["share_dist_over_cap_nest_rows"] = float(np.mean([t["dist_m"] > CAP_M for t in q_nest])) if q_nest else None
    out["n_map_rows"] = len(q_all)
    return out


def unflagged_rows(rows: list[dict], verdict: dict, d: str) -> list[dict]:
    """Rows of seeds where neither cpfa nor qmap-t7 is collapse-flagged (healthy layouts)."""
    c3 = verdict["verdict"]["C3"]["per_distribution"]
    if d not in c3:
        return rows
    bad = set(c3[d]["flagged_seeds"]["cpfa"]) | set(c3[d]["flagged_seeds"]["qmap-t7"])
    return [r for r in rows if int(r["seed"]) not in bad]


def trip_table(rows: list[dict]) -> dict:
    col = lambda name: np.array([float(r[name]) for r in rows])
    trips = col("n_departures") + N_ROBOTS
    booked = col("travel_s") + col("search_s")
    return {"n_runs": len(rows), "collected_mean": col("collected").mean(), "trips_mean": trips.mean(),
            "items_per_trip": col("collected").sum() / trips.sum(),
            "booked_s_per_trip": booked.sum() / trips.sum(),
            "travel_s_per_trip": col("travel_s").sum() / trips.sum(),
            "search_s_per_trip": col("search_s").sum() / trips.sum(),
            "booked_s_per_item": booked.sum() / col("collected").sum(),
            "unbooked_s_per_run": (N_ROBOTS * SIM_S - booked).mean(),
            "collision_s_per_trip_overlaps_other_columns": col("collision_s").sum() / trips.sum(),
            "n_giveup_mean": col("n_giveup").mean(),
            "share_pheromone_mean": col("share_pheromone").mean(),
            "share_fidelity_mean": col("share_fidelity").mean(),
            "runs_with_pheromone": int((col("share_pheromone") > 0).sum())}


# ---------------------------------------------------------------- regimes (powerlaw, clustered)

def regimes(rows_by: dict, verdict: dict) -> dict:
    out = {}
    c3 = verdict["verdict"]["C3"]["per_distribution"]
    for d in ("powerlaw", "clustered"):
        seeds = sorted(int(r["seed"]) for r in rows_by[("cpfa", d)])
        get = lambda arm, name: {int(r["seed"]): float(r[name]) for r in rows_by[(arm, d)]}
        coll = {a: get(a, "collected") for a in ARMS}
        pher = {a: get(a, "share_pheromone") for a in ARMS}
        flag = {a: set(c3[d]["flagged_seeds"][a]) for a in ARMS}
        n = len(seeds)
        cells_flag, cells_pher = {}, {}
        for cf in (False, True):
            for tf in (False, True):
                sel = [s for s in seeds if (s in flag["cpfa"]) == cf and (s in flag["qmap-t7"]) == tf]
                diff = [coll["qmap-t7"][s] - coll["cpfa"][s] for s in sel]
                cells_flag[f"cpfa_{'flag' if cf else 'ok'}__t7_{'flag' if tf else 'ok'}"] = {
                    "n": len(sel), "seeds": sel, "mean_delta": mean(diff), "contribution_to_delta": sum(diff) / n}
                sel = [s for s in seeds if (pher["cpfa"][s] > 0) == cf and (pher["qmap-t7"][s] > 0) == tf]
                diff = [coll["qmap-t7"][s] - coll["cpfa"][s] for s in sel]
                cells_pher[f"cpfa_{'pher' if cf else 'none'}__t7_{'pher' if tf else 'none'}"] = {
                    "n": len(sel), "mean_delta": mean(diff), "contribution_to_delta": sum(diff) / n}
        pher_flag_overlap = {a: {"pheromone_runs": sorted(s for s in seeds if pher[a][s] > 0),
                                 "flagged_runs": sorted(flag[a]),
                                 "flagged_without_pheromone": sorted(flag[a] - {s for s in seeds if pher[a][s] > 0})}
                             for a in ARMS}
        b = len(flag["qmap-ref"] - flag["cpfa"])
        c = len(flag["cpfa"] - flag["qmap-ref"])
        p = sum(math.comb(b + c, k) for k in range(b, b + c + 1)) / 2 ** (b + c) if b + c else 1.0
        out[d] = {"by_collapse_flag_t7_vs_cpfa": cells_flag, "by_pheromone_use_t7_vs_cpfa": cells_pher,
                  "pheromone_vs_flag": pher_flag_overlap,
                  "posthoc_C3_form_ref_vs_cpfa": {"label": "post hoc, C3 form applied to qmap-ref, no verdict",
                                                  "b": b, "c": c, "p": p}}
    return out


def projections(tables: dict, verdict: dict, cap_share: dict) -> dict:
    """Inference only: linear mix of qmap-ref and cpfa scores by share s of vendor departures. No interaction."""
    lines = verdict["lines"]
    sigma_r = lines["sigma_cpfa"]["random"]
    allowance = {"random": 2.0 * sigma_r * math.sqrt(2.0 / 10.0), **lines["delta_d_T7"]}
    out = {"label": "inference: linear mix by departure share, no interaction term, not a prediction",
           "allowance_items": allowance}
    for d in DISTS:
        gap = tables[("qmap-ref", d)]["collected_mean"] - tables[("cpfa", d)]["collected_mean"]
        s_cap = cap_share[("qmap-ref", d)]
        out[d] = {"ref_minus_cpfa": gap, "s_q_rand_0.5": 0.5, "proj_q_rand_0.5": 0.5 * gap,
                  "s_cap_1.5_ref_nest_rows": s_cap, "proj_cap_1.5": (1.0 - s_cap) * gap if s_cap is not None else None,
                  "s_needed_for_allowance": max(0.0, 1.0 - allowance[d] / abs(gap)) if gap < 0 else 0.0}
    return out


# ---------------------------------------------------------------- main

def main() -> None:
    verdict = json.loads(VERDICT.read_text())
    rows = [r for r in read_csv(RUNS_CSV) if r["set"] == "T7"]
    rows_by = {(a, d): [r for r in rows if r["arm"] == a and r["distribution"] == d] for a in ARMS for d in DISTS}
    tables, legs, geom, fits, bins, swept, cap_share = {}, {}, {}, {}, {}, {}, {}
    selfcheck, share_corr = [], {}
    tables_healthy = {}
    for (a, d), rs in rows_by.items():
        tables[(a, d)] = trip_table(rs)
        tables_healthy[(a, d)] = trip_table(unflagged_rows(rs, verdict, d))
        all_trips, all_picks = [], []
        for r in rs:
            trips, picks, _ = run_trips(r["run_id"])
            mark_swept(trips)
            if a != "cpfa":
                man = json.loads((RUNS_DIR / r["run_id"] / "manifest.json").read_text())
                n_man = man["params"].get("n_travel_pickups", 0)
                n_found = sum(t["kind"] == "outleg_find" for t in trips)
                if n_found != n_man:
                    selfcheck.append({"run_id": r["run_id"], "manifest": n_man, "joined": n_found})
            all_trips += trips
            all_picks += picks
        legs[(a, d)] = leg_summary(all_trips)
        fits[(a, d)] = leg_fits(all_trips)
        bins[(a, d)] = time_bins(all_trips, all_picks)
        if a != "cpfa":
            geom[(a, d)] = outleg_geometry(all_trips)
            swept[(a, d)] = swept_summary(all_trips)
            cap_share[(a, d)] = bins[(a, d)]["share_dist_over_cap_nest_rows"]
    for d in DISTS:
        t7 = {int(r["seed"]): r for r in rows_by[("qmap-t7", d)]}
        ref = {int(r["seed"]): r for r in rows_by[("qmap-ref", d)]}
        seeds = sorted(t7)
        share = np.array([float(json.loads((RUNS_DIR / t7[s]["run_id"] / "manifest.json").read_text())
                                ["params"]["n_travel_pickups"]) / float(t7[s]["collected"]) for s in seeds])
        diff = np.array([float(t7[s]["collected"]) - float(ref[s]["collected"]) for s in seeds])
        share_corr[d] = {"pearson_travel_pickup_share_vs_delta_ref": float(np.corrcoef(share, diff)[0, 1])
                         if share.std() > 0 and diff.std() > 0 else None,
                         "share_mean": float(share.mean())}
    key = lambda k: f"{k[0]}|{k[1]}"
    out = {"label": "post hoc root-cause numbers, not pre-registered, no verdict",
           "script": "results/real/T7/root_cause_numbers.py",
           "settings": {"cap_m": CAP_M, "time_bins": TIME_BINS, "dist_edges": DIST_EDGES,
                        "sweep_window_s": SWEEP_WINDOW_S, "sweep_radius_m": SWEEP_RADIUS_M,
                        "origin_of_nest_legs": "nest centre (0,0). Queries after t = 0.5 run inside the nest (radius 0.456)"},
           "selfcheck_outleg_finds_vs_manifest": {"mismatches": selfcheck},
           "trip_table": {key(k): v for k, v in tables.items()},
           "trip_table_unflagged_seeds": {key(k): v for k, v in tables_healthy.items()},
           "legs": {key(k): v for k, v in legs.items()},
           "leg_fits": {key(k): v for k, v in fits.items()},
           "outleg_geometry": {key(k): v for k, v in geom.items()},
           "swept_targets": {key(k): v for k, v in swept.items()},
           "distance_over_time": {key(k): v for k, v in bins.items()},
           "travel_pickup_share_corr": share_corr,
           "regimes": regimes(rows_by, verdict),
           "step_projections": projections(tables, verdict, cap_share)}
    OUT.write_text(json.dumps(py(out), indent=2) + "\n")
    print(f"Wrote {OUT}. outleg-find mismatches: {len(selfcheck)}")


if __name__ == "__main__":
    main()
