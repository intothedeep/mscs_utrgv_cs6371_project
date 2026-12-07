"""S3/S4 root-cause numbers (post hoc, no verdict). numpy only (D-011). Reads saved outputs only.

Serves results/real/S3/root_cause.md. Not pre-registered: the collapse line below is the S2/T7 form
(0.6 * mean collected of the set's own cpfa runs with share_pheromone = 0), applied post hoc. Neither
prereg/S3_eval.json nor prereg/S4_eval.json defines a collapse line. Nothing here touches a verdict.

Inputs: results/real/runs.csv (sets S2, S3, S4), runs/S3|S4/<run_id>/{manifest.json, queries.csv},
results/real/S3|S4/{verdict.json, improvement.csv}, results/real/S2/S2_verdict.json.

Run from the project folder:
    unset VIRTUAL_ENV; OMP_NUM_THREADS=1 timeout 300 uv run python results/real/S3/root_cause_numbers.py
Writes results/real/S3/root_cause_numbers.json.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNS_CSV = ROOT / "results" / "real" / "runs.csv"
OUT = HERE / "root_cause_numbers.json"
S2_VERDICT = ROOT / "results" / "real" / "S2" / "S2_verdict.json"

DISTS = ("random", "powerlaw", "clustered")
SETS = ("S3", "S4")
TREAT = {"S2": "qmap-s2c07", "S3": "qmap", "S4": "qmap"}
N_ROBOTS = 24        # stdout.log "Number of robots=24"
SIM_S = 720.0        # manifest max_sim_time_s
X_FACTOR = 0.6       # S2/T7 collapse form (D-047), post hoc here
FIRST_DEPARTURE_T = 1.0


def py(x: object) -> object:
    if isinstance(x, dict):
        return {str(k): py(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [py(v) for v in x]
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return None if math.isnan(float(x)) else round(float(x), 4)
    return x


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def fnum(v: str) -> float:
    return float(v) if v not in ("", None) else math.nan


def mean(v: list[float]) -> float:
    v = [x for x in v if not math.isnan(x)]
    return float(np.mean(v)) if v else math.nan


def sd(v: list[float]) -> float:
    return float(np.std(np.array(v, dtype=float), ddof=1)) if len(v) > 1 else math.nan


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fisher_two_sided(a: int, n1: int, c: int, n2: int) -> float:
    """Fisher exact test on [[a, n1-a], [c, n2-c]]: sum of tables no more likely than the observed one."""
    k, n = a + c, n1 + n2
    def p(x: int) -> float:
        return math.comb(n1, x) * math.comb(n2, k - x) / math.comb(n, k)
    p_obs = p(a)
    lo, hi = max(0, k - n2), min(k, n1)
    return float(min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= p_obs * (1 + 1e-9))))


# ---------------------------------------------------------------- per-seed tables

def by_seed(rows: list[dict], arm: str, d: str, col: str) -> dict[int, float]:
    return {int(r["seed"]): fnum(r[col]) for r in rows if r["arm"] == arm and r["distribution"] == d}


def x_line(rows: list[dict], d: str) -> tuple[float, int]:
    """Post hoc collapse line of a set: 0.6 * mean collected of its cpfa runs with share_pheromone = 0."""
    healthy = [fnum(r["collected"]) for r in rows
               if r["arm"] == "cpfa" and r["distribution"] == d and fnum(r["share_pheromone"]) == 0.0]
    return (X_FACTOR * mean(healthy) if healthy else math.nan), len(healthy)


def cells(seeds: list[int], diff: dict[int, float], a_flag: set[int], b_flag: set[int],
          a_name: str, b_name: str) -> dict:
    """Split the mean paired difference (treatment - cpfa) by two per-seed flags. Contributions sum to the mean."""
    n = len(seeds)
    out = {}
    for af in (False, True):
        for bf in (False, True):
            sel = [s for s in seeds if (s in a_flag) == af and (s in b_flag) == bf]
            dv = [diff[s] for s in sel]
            out[f"{a_name}_{'yes' if af else 'no'}__{b_name}_{'yes' if bf else 'no'}"] = {
                "n": len(sel), "seeds": sel, "mean_delta": mean(dv), "contribution": sum(dv) / n if n else None}
    return out


def width(seeds: list[int], diff: dict[int, float], discordant: set[int], quiet: set[int]) -> dict:
    """How much of the paired spread sits on few seeds. quiet = neither flagged and no pheromone in either arm."""
    d_all = np.array([diff[s] for s in seeds])
    dev2 = (d_all - d_all.mean()) ** 2
    disc = np.array([s in discordant for s in seeds])
    rest = [diff[s] for s in seeds if s not in discordant]
    calm = [diff[s] for s in seeds if s in quiet]
    return {"n": len(seeds), "diff_mean": d_all.mean(), "diff_median": float(np.median(d_all)),
            "paired_sd_all": sd(list(d_all)), "se_all": sd(list(d_all)) / math.sqrt(len(seeds)),
            "n_discordant_or_both": int(disc.sum()),
            "share_of_SS_from_discordant_or_both": float(dev2[disc].sum() / dev2.sum()) if dev2.sum() else None,
            "paired_sd_without_those": sd(rest), "mean_without_those": mean(rest),
            "n_quiet": len(calm), "paired_sd_quiet": sd(calm), "mean_quiet": mean(calm),
            "diff_quartiles": [float(x) for x in np.percentile(d_all, [5, 25, 50, 75, 95])]}


def collapse_block(rows: list[dict], set_name: str, d: str, x_override: float | None = None) -> dict:
    treat = TREAT[set_name]
    coll = {a: by_seed(rows, a, d, "collected") for a in ("cpfa", treat)}
    pher = {a: by_seed(rows, a, d, "share_pheromone") for a in ("cpfa", treat)}
    seeds = sorted(set(coll["cpfa"]) & set(coll[treat]))
    x, n_zero = x_line(rows, d)
    if x_override is not None:
        x = x_override
    flag = {a: {s for s in seeds if coll[a][s] < x} for a in coll}
    pset = {a: {s for s in seeds if pher[a][s] > 0} for a in coll}
    diff = {s: coll[treat][s] - coll["cpfa"][s] for s in seeds}
    disc = flag["cpfa"] | flag[treat]  # any flagged seed: only-cpfa, only-treatment or both
    quiet = {s for s in seeds if s not in disc and s not in pset["cpfa"] and s not in pset[treat]}
    per_arm = {}
    for a in coll:
        p_on = [coll[a][s] for s in seeds if s in pset[a]]
        p_off = [coll[a][s] for s in seeds if s not in pset[a]]
        per_arm[a] = {"n_flagged": len(flag[a]), "flagged_seeds": sorted(flag[a]),
                      "n_pheromone_runs": len(pset[a]), "pheromone_runs": sorted(pset[a]),
                      "collected_mean_pheromone_runs": mean(p_on), "collected_mean_no_pheromone": mean(p_off),
                      "pheromone_cost_items": mean(p_off) - mean(p_on) if p_on and p_off else None,
                      "share_pheromone_mean_in_pheromone_runs": mean([pher[a][s] for s in pset[a]]),
                      "flagged_without_pheromone": sorted(flag[a] - pset[a]),
                      "collected_mean": mean(list(coll[a].values()))}
    return {"label": "post hoc collapse line, S2/T7 form, no verdict",
            "X_d": x, "n_cpfa_pheromone_zero": n_zero, "n_pairs": len(seeds), "per_arm": per_arm,
            "by_collapse_flag": cells(seeds, diff, flag["cpfa"], flag[treat], "cpfa_flag", "treat_flag"),
            "by_pheromone_use": cells(seeds, diff, pset["cpfa"], pset[treat], "cpfa_pher", "treat_pher"),
            "width": width(seeds, diff, disc, quiet)}


# ---------------------------------------------------------------- trip budget (Q2)

def manifest(set_name: str, run_id: str) -> dict:
    p = ROOT / "runs" / set_name / run_id / "manifest.json"
    return json.loads(p.read_text()) if p.exists() else {}


def map_rows(set_name: str, run_id: str) -> list[dict]:
    p = ROOT / "runs" / set_name / run_id / "queries.csv"
    if not p.exists():
        return []
    return [r for r in read_csv(p) if r["branch"] == "map" and float(r["t_s"]) >= FIRST_DEPARTURE_T]


def legs(set_name: str, run_id: str) -> tuple[list[float], list[float]]:
    """Per robot: out leg = nest decision -> first pickup before the next decision.
    Return leg = that pickup -> next nest decision (drive home, nest entry, drop). T7 join, no first departures."""
    folder = ROOT / "runs" / set_name / run_id
    if not (folder / "queries.csv").exists() or not (folder / "points.csv").exists():
        return [], []
    picks: dict[str, list[float]] = {}
    for r in read_csv(folder / "points.csv"):
        if r["kind"] == "pickup":
            picks.setdefault(r["robot"], []).append(float(r["t_s"]))
    qs: dict[str, list[float]] = {}
    for r in read_csv(folder / "queries.csv"):
        qs.setdefault(r["robot"], []).append(float(r["t_s"]))
    out_leg, ret_leg = [], []
    for robot, ts in qs.items():
        ts.sort()
        p = sorted(picks.get(robot, []))
        for i, t0 in enumerate(ts[:-1]):
            if t0 < FIRST_DEPARTURE_T:
                continue
            hit = next((x for x in p if t0 < x <= ts[i + 1]), None)
            if hit is not None:
                out_leg.append(hit - t0)
                ret_leg.append(ts[i + 1] - hit)
    return out_leg, ret_leg


def trip_table(rs: list[dict], set_name: str) -> dict:
    if not rs:
        return {"n_runs": 0}
    col = lambda name: np.array([fnum(r[name]) for r in rs])
    trips = col("n_departures") + N_ROBOTS
    booked = col("travel_s") + col("search_s")
    mans = [manifest(set_name, r["run_id"]) for r in rs]
    par = lambda k: [float(m.get("params", {}).get(k)) for m in mans
                     if m.get("params", {}).get(k) is not None]
    out = {"n_runs": len(rs), "collected_mean": col("collected").mean(), "trips_mean": trips.mean(),
           "items_per_trip": col("collected").sum() / trips.sum(),
           "travel_s_per_trip": col("travel_s").sum() / trips.sum(),
           "search_s_per_trip": col("search_s").sum() / trips.sum(),
           "booked_s_per_trip": booked.sum() / trips.sum(),
           "travel_share_of_booked": col("travel_s").sum() / booked.sum(),
           "search_share_of_booked": col("search_s").sum() / booked.sum(),
           "unbooked_s_per_run": (N_ROBOTS * SIM_S - booked).mean(),
           "collision_s_per_run_overlaps_other_columns": col("collision_s").mean(),
           "collision_s_per_trip_overlaps_other_columns": col("collision_s").sum() / trips.sum(),
           "collected_0_4_4_8_8_12_min": [col("collected_4min").mean(),
                                          (col("collected_8min") - col("collected_4min")).mean(),
                                          (col("collected") - col("collected_8min")).mean()],
           "n_giveup_mean": col("n_giveup").mean(),
           "n_halo_dropped_mean": mean(list(col("n_halo_dropped"))),
           "n_queries_mean": mean(list(col("n_queries"))),
           "share_map_mean": col("share_map").mean(), "share_random_mean": col("share_random").mean(),
           "share_pheromone_mean": col("share_pheromone").mean(),
           "share_fidelity_mean": col("share_fidelity").mean(),
           "runs_with_pheromone": int((col("share_pheromone") > 0).sum()),
           "n_switch_on_travel_mean": mean(par("n_switch_on_travel")),
           "n_map_arrivals_mean": mean(par("n_map_arrivals")),
           "map_outleg_ticks_sum_mean": mean(par("map_outleg_ticks_sum")),
           "n_travel_pickups_mean": mean(par("n_travel_pickups")),
           "n_crowd_switch": "not collected (null in manifest metrics)"
           if all(m.get("metrics", {}).get("n_crowd_switch") is None for m in mans) else "present"}
    o_all, r_all = [], []
    for x in rs:
        o, r_ = legs(set_name, x["run_id"])
        o_all += o
        r_all += r_
    out["n_completed_trips_with_pickup"] = len(r_all)
    out["out_leg_s_mean"] = mean(o_all)
    out["return_leg_s_mean"] = mean(r_all)
    out["return_leg_s_median"] = float(np.median(r_all)) if r_all else None
    if rs[0]["arm"] != "cpfa":
        q = [r for x in rs for r in map_rows(set_name, x["run_id"])]
        dist = [fnum(r["dist_m"]) for r in q]
        out["map_rows_after_first_departure"] = len(q)
        out["map_dist_m_mean"] = mean(dist)
        out["map_dist_m_median"] = float(np.median([v for v in dist if not math.isnan(v)])) if dist else None
        out["map_reached_share"] = mean([float(r["reached"] == "1") for r in q])
    return out


# ---------------------------------------------------------------- main

def main() -> None:
    all_rows = read_csv(RUNS_CSV)
    rows = {s: [r for r in all_rows if r["set"] == s and r["arm"] in ("cpfa", TREAT[s])] for s in ("S2", *SETS)}
    csv_sha = sha256(RUNS_CSV)
    s2v = json.loads(S2_VERDICT.read_text())

    selfcheck = {"runs_csv_sha256": csv_sha, "rows_per_cell": {}, "verdict_sha_match": {}, "improvement_repro": {}}
    for s in SETS:
        v = json.loads((ROOT / "results" / "real" / s / "verdict.json").read_text())
        selfcheck["verdict_sha_match"][s] = v.get("runs_csv_sha256") == csv_sha
        imp = {r["distribution"]: r for r in read_csv(ROOT / "results" / "real" / s / "improvement.csv")}
        for d in DISTS:
            for a in ("cpfa", "qmap"):
                selfcheck["rows_per_cell"][f"{s}|{a}|{d}"] = sum(
                    1 for r in rows[s] if r["arm"] == a and r["distribution"] == d)
            c = by_seed(rows[s], "cpfa", d, "collected")
            t = by_seed(rows[s], "qmap", d, "collected")
            got = (mean(list(c.values())), mean(list(t.values())), mean([t[k] - c[k] for k in c if k in t]))
            want = tuple(float(imp[d][k]) for k in ("mean_control", "mean_treatment", "diff_mean"))
            selfcheck["improvement_repro"][f"{s}|{d}"] = {
                "ok": all(abs(g - w) < 1e-6 for g, w in zip(got, want)), "got": got, "want": want}

    # Q1, Q2, Q3 share one decomposition: per set and distribution, own post hoc line.
    collapse = {f"{s}|{d}": collapse_block(rows[s], s, d) for s in ("S2", *SETS) for d in DISTS}
    s2x = {d: s2v["X_d"][d]["X_d"] for d in ("powerlaw", "clustered")}
    collapse_sens = {f"{s}|{d}|S2_X_d": collapse_block(rows[s], s, d, s2x[d])["per_arm"]
                     for s in SETS for d in ("powerlaw", "clustered")}
    s2_flag_check = {}
    for d in ("powerlaw", "clustered"):
        saved = sorted(s2v["configs"]["qmap-s2c07"]["E2"]["per_distribution"][d]["flagged_seeds_config"])
        mine = collapse_block(rows["S2"], "S2", d, s2x[d])["per_arm"]["qmap-s2c07"]["flagged_seeds"]
        s2_flag_check[d] = {"saved": saved, "recomputed_with_saved_X_d": mine, "equal": saved == mine}

    # Q2: trip budget per set, arm, distribution. Healthy = neither arm flagged under the set's own line.
    trips, trips_quiet = {}, {}
    for s in SETS:
        for d in DISTS:
            blk = collapse[f"{s}|{d}"]
            bad = set(blk["per_arm"]["cpfa"]["flagged_seeds"]) | set(blk["per_arm"]["qmap"]["flagged_seeds"])
            pher = set(blk["per_arm"]["cpfa"]["pheromone_runs"]) | set(blk["per_arm"]["qmap"]["pheromone_runs"])
            for a in ("cpfa", "qmap"):
                rs = [r for r in rows[s] if r["arm"] == a and r["distribution"] == d]
                trips[f"{s}|{a}|{d}"] = trip_table(rs, s)
                trips_quiet[f"{s}|{a}|{d}"] = trip_table(
                    [r for r in rs if int(r["seed"]) not in bad | pher], s)

    # S4 / S3 ratios and layout identity of the same seed across sets.
    ratio, layout = {}, {}
    for d in DISTS:
        for a in ("cpfa", "qmap"):
            m3 = trips[f"S3|{a}|{d}"]["collected_mean"]
            m4 = trips[f"S4|{a}|{d}"]["collected_mean"]
            ratio[f"{a}|{d}"] = m4 / m3
        l3 = {int(r["seed"]): r["layout_sha"] for r in rows["S3"] if r["arm"] == "cpfa" and r["distribution"] == d}
        l4 = {int(r["seed"]): r["layout_sha"] for r in rows["S4"] if r["arm"] == "cpfa" and r["distribution"] == d}
        same = sorted(s for s in l3 if l4.get(s) == l3[s])
        f3 = set(collapse[f"S3|{d}"]["per_arm"]["cpfa"]["flagged_seeds"])
        f4 = set(collapse[f"S4|{d}"]["per_arm"]["cpfa"]["flagged_seeds"])
        p4 = set(collapse[f"S4|{d}"]["per_arm"]["cpfa"]["pheromone_runs"])
        tracked = sorted(f3 & set(same))
        layout[d] = {"n_same_layout_seeds": len(same),
                     "S3_cpfa_flagged_with_same_S4_layout": tracked,
                     "of_those_flagged_in_S4": sorted(set(tracked) & f4),
                     "of_those_with_pheromone_in_S4": sorted(set(tracked) & p4)}

    # Q3: tuning (S2 c07) against evaluation (S3), in items.
    q3 = {}
    for d in DISTS:
        w2, w3 = collapse[f"S2|{d}"]["width"], collapse[f"S3|{d}"]["width"]
        gap = w3["diff_mean"] - w2["diff_mean"]
        se = math.sqrt(w2["se_all"] ** 2 + w3["se_all"] ** 2)
        a2, a3 = collapse[f"S2|{d}"]["per_arm"], collapse[f"S3|{d}"]["per_arm"]
        n2, n3 = collapse[f"S2|{d}"]["n_pairs"], collapse[f"S3|{d}"]["n_pairs"]
        q3[d] = {"S2_delta_items": w2["diff_mean"], "S3_delta_items": w3["diff_mean"],
                 "S2_pct": 100 * w2["diff_mean"] / a2["cpfa"]["collected_mean"],
                 "S3_pct": 100 * w3["diff_mean"] / a3["cpfa"]["collected_mean"],
                 "S2_paired_sd": w2["paired_sd_all"], "S2_paired_sd_saved": s2v["report_only"]["sigma_diff"]
                 ["qmap-s2c07"][d], "S3_paired_sd": w3["paired_sd_all"],
                 "gap_items": gap, "gap_se": se, "gap_over_se": gap / se if se else None,
                 "cpfa_sigma_S2": sd(list(by_seed(rows["S2"], "cpfa", d, "collected").values())),
                 "cpfa_sigma_S3": sd(list(by_seed(rows["S3"], "cpfa", d, "collected").values())),
                 "cpfa_flag_rate": [a2["cpfa"]["n_flagged"], n2, a3["cpfa"]["n_flagged"], n3],
                 "treat_flag_rate": [a2["qmap-s2c07"]["n_flagged"], n2, a3["qmap"]["n_flagged"], n3],
                 "fisher_p_cpfa_flag_rate_S2_vs_S3": fisher_two_sided(a2["cpfa"]["n_flagged"], n2,
                                                                       a3["cpfa"]["n_flagged"], n3),
                 "fisher_p_treat_flag_rate_S2_vs_S3": fisher_two_sided(a2["qmap-s2c07"]["n_flagged"], n2,
                                                                        a3["qmap"]["n_flagged"], n3),
                 "S2_cells": {k: {"n": v["n"], "mean_delta": v["mean_delta"], "contribution": v["contribution"]}
                              for k, v in collapse[f"S2|{d}"]["by_collapse_flag"].items()},
                 "S3_cells": {k: {"n": v["n"], "mean_delta": v["mean_delta"], "contribution": v["contribution"]}
                              for k, v in collapse[f"S3|{d}"]["by_collapse_flag"].items()}}
    build = {s: sorted({(r["code_commit"], r["lib_sha_controller"], r["lib_sha_loop"], r["nest_radius_xml"])
                        for r in rows[s]}) for s in ("S2", *SETS)}

    out = {"label": "post hoc root-cause numbers, not pre-registered, no verdict",
           "script": "results/real/S3/root_cause_numbers.py",
           "settings": {"x_factor": X_FACTOR, "n_robots": N_ROBOTS, "sim_s": SIM_S,
                        "quiet_seed": "neither arm flagged and share_pheromone 0 in both arms"},
           "selfcheck": selfcheck, "S2_flag_check": s2_flag_check, "build": build,
           "collapse": collapse, "collapse_sensitivity_S2_X_d": collapse_sens,
           "trip_table": trips, "trip_table_quiet_seeds": trips_quiet,
           "S4_over_S3_collected": ratio, "layout_S3_vs_S4": layout, "q3_tuning_vs_eval": q3}
    OUT.write_text(json.dumps(py(out), indent=2) + "\n")
    bad = [k for k, v in selfcheck["improvement_repro"].items() if not v["ok"]]
    print(f"Wrote {OUT}. repro failures (binding): {bad}. "
          f"verdict sha match (report-only): {selfcheck['verdict_sha_match']}. "
          f"S2 flag check: {[d for d, v in s2_flag_check.items() if not v['equal']]}")


if __name__ == "__main__":
    main()
