"""Derived numbers for results/real/S1/headroom_memo.md (task M2-11).

Reads saved outputs only: results/real/S1/headroom.json and results/real/runs.csv.
Writes results/real/S1/headroom_memo_derived.json. No model, no simulator, numpy only.

Run from the project folder:
    unset VIRTUAL_ENV; OMP_NUM_THREADS=1 timeout 300 uv run python results/real/S1/headroom_memo_derived.py

The memo's section 3 and section 2 tables were first computed by hand. This script is
the saved source for them. If a value here differs from the memo, this file wins.
"""

import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
HEADROOM = HERE / "headroom.json"
RUNS = PROJECT / "results" / "real" / "runs.csv"
OUT = HERE / "headroom_memo_derived.json"

DISTS = ("random", "powerlaw", "clustered")
N_TUNE = 10   # DESIGN 6.3 item 3: seeds 1001 to 1010
N_EVAL = 50   # DESIGN 6.1: seeds 2001 to 2050
Z_SUM = 2.8   # DESIGN 6.2 item 8: 80 % power, alpha 0.05
TURNOVER_DEN = 256.0  # headroom.json turnover.denominator
TUNE_SEEDS = range(1001, 1011)
LAMBDA_FID = 14.1514206414   # RateOfSiteFidelity
LAMBDA_LAY = 14.7027566005   # RateOfLayingPheromone
DECAY = 0.0245057227138      # RateOfPheromoneDecay
K_TABLE = (1, 2, 3, 4, 8, 12)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def noise_numbers(sigma: float, mean: float) -> dict:
    # DESIGN 6.3 item 4: delta_d = 2 * sigma_d * sqrt(2/10)
    delta = 2.0 * sigma * math.sqrt(2.0 / N_TUNE)
    # DESIGN 6.2 item 8: 2.8 * sigma_diff / sqrt(n), sigma_diff stand-in = sqrt(2) * sigma
    det = {n: Z_SUM * math.sqrt(2.0) * sigma / math.sqrt(n) for n in (N_TUNE, N_EVAL)}
    return {
        "sigma": sigma,
        "mean_collected": mean,
        "delta_d": delta,
        "delta_d_share_of_mean": delta / mean,
        "detectable_n10": det[N_TUNE],
        "detectable_n10_share_of_mean": det[N_TUNE] / mean,
        "detectable_n50": det[N_EVAL],
        "detectable_n50_share_of_mean": det[N_EVAL] / mean,
    }


def poisson_cdf(k: int, lam: float) -> float:
    # Same sum as vendor CPFA_controller::GetPoissonCDF (ctrl.cpp:877-887).
    total, term = 1.0, 1.0
    for i in range(1, k + 1):
        term *= lam / i
        total += term
    return math.exp(-lam) * total


def branch_totals(rows: list) -> dict:
    # share * n_departures per run gives the row count of each branch in queries.csv.
    out = {"n_departures": sum(int(r["n_departures"]) for r in rows)}
    for b in ("fidelity", "pheromone", "random"):
        out[f"rows_{b}"] = int(round(sum(float(r[f"share_{b}"]) * int(r["n_departures"])
                                          for r in rows)))
    out["runs_with_pheromone"] = sum(1 for r in rows if float(r["share_pheromone"]) > 0.0)
    return out


def regime_split(rows: list) -> dict:
    # Post hoc split by share_pheromone > 0, chosen after seeing S1. Report-only.
    out = {}
    for label, keep in (("pheromone_zero", lambda r: float(r["share_pheromone"]) == 0.0),
                        ("pheromone_used", lambda r: float(r["share_pheromone"]) > 0.0)):
        part = [r for r in rows if keep(r)]
        col = np.array([float(r["collected"]) for r in part])
        coll = np.array([float(r["collision_s"]) for r in part])
        ratio = np.array([float(r["search_s"]) / float(r["travel_s"]) for r in part])
        busy = np.array([float(r["search_s"]) + float(r["travel_s"]) for r in part])
        mid = np.array([float(r["collected_8min"]) - float(r["collected_4min"]) for r in part])
        late = np.array([float(r["collected"]) - float(r["collected_8min"]) for r in part])
        same = np.array([float(r["pickup_near_prev_same_robot_share_1m"]) for r in part])
        out[label] = {
            "n_runs": len(part),
            "seeds": sorted(int(r["seed"]) for r in part),
            "n_in_tuning_seeds": sum(1 for r in part if int(r["seed"]) in TUNE_SEEDS),
            "collected_mean": float(col.mean()) if len(part) else None,
            "collected_min": float(col.min()) if len(part) else None,
            "collected_max": float(col.max()) if len(part) else None,
            "collected_sd_ddof1": float(col.std(ddof=1)) if len(part) > 1 else None,
            "collision_s_min": float(coll.min()) if len(part) else None,
            "collision_s_max": float(coll.max()) if len(part) else None,
            "search_over_travel_per_run_min": float(ratio.min()) if len(part) else None,
            "search_over_travel_per_run_max": float(ratio.max()) if len(part) else None,
            "n_runs_search_over_travel_below_1": int((ratio < 1.0).sum()),
            "search_plus_travel_s_mean": float(busy.mean()) if len(part) else None,
            "n_runs_late_ge_mid": int((late >= mid).sum()),
            "mean_mid_minus_late": float((mid - late).mean()) if len(part) else None,
            "same_robot_share_mean": float(same.mean()) if len(part) else None,
            "same_robot_share_min": float(same.min()) if len(part) else None,
            "same_robot_share_max": float(same.max()) if len(part) else None,
        }
    return out


def main() -> None:
    head = json.loads(HEADROOM.read_text())
    with RUNS.open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["set"] == "S1" and r["arm"] == "cpfa"]

    result = {
        "inputs": {
            "headroom_json": str(HEADROOM.relative_to(PROJECT)),
            "headroom_json_sha256": sha256(HEADROOM),
            "runs_csv": str(RUNS.relative_to(PROJECT)),
            "runs_csv_sha256": sha256(RUNS),
            "script_sha256": sha256(Path(__file__).resolve()),
        },
        "note": "report-only. No threshold, no verdict, no action. Feeds headroom_memo.md",
        "per_distribution": {},
        # Rates from research/baseline_code_map.md (xml10). Pheromone life = ln(1/0.001) / decay.
        "poisson_gate": {
            "lambda_site_fidelity": LAMBDA_FID,
            "lambda_laying_pheromone": LAMBDA_LAY,
            "p_fid": {k: poisson_cdf(k, LAMBDA_FID) for k in K_TABLE},
            "p_lay": {k: poisson_cdf(k, LAMBDA_LAY) for k in K_TABLE},
            "pheromone_life_s": math.log(1000.0) / DECAY,
        },
    }
    for d in DISTS:
        dist_rows = [r for r in rows if r["distribution"] == d]
        sigma = head["distributions"][d]["sigma_collected"]
        mean = head["distributions"][d]["turnover"]["mean"] * TURNOVER_DEN
        col = np.array([float(r["collected"]) for r in dist_rows])
        result["per_distribution"][d] = {
            "n_runs": len(dist_rows),
            "check_mean_from_runs_csv": float(col.mean()),
            "check_sigma_from_runs_csv": float(col.std(ddof=1)),
            "noise": noise_numbers(sigma, mean),
            "branches": branch_totals(dist_rows),
            "regimes": regime_split(dist_rows),
        }

    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
