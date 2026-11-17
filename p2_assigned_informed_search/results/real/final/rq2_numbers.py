"""RQ2 numbers: does map query cost follow visited area or arena size? Post hoc, no verdict.

numpy only (D-011). Reads saved outputs only. No model, no simulator, no raw-data pass.
Serves results/real/final/rq2_query_cost.md. Nothing here touches G1_verdict.json or any verdict.

Inputs:
  results/real/bench/bench.csv            benchmark rows, 10 to 320 m (reported, not judged except 80 m)
  results/real/bench/G1_verdict.json      line 1 value and G1 word, for the reproduction self-check
  results/real/mvp3/stage_5_smoke.html    SMK mean nodes visited per query (3 runs, 10 m)
  runs/S3/*_qmap_*/queries.csv            in-run cost per query, 150 qmap runs at 10 m

Reading rule for the S3 part, written before the first run of this script (2026-11-17):
  - Arena side is fixed (10 m), so S3 speaks to visited area only, never to arena size.
  - Primary subset: rows with t_s >= 1.0 (key s3_in_run.<d>.primary). First-departure rows sit on a
    near-empty map (nodes_total 1 to about 230) and would drive the low tercile. All rows: sensitivity
    only (key all_rows). nodes_total may plateau late in a run while points keep growing.
  - Also reported: rho of nodes_visited with dist_m (target distance), a second confounder.
  - Map size proxy: nodes_total at query time. Visited-path proxy: points_inserted_total.
  - rho = Spearman rank correlation of nodes_visited with nodes_total, pooled per distribution.
  - rho >= 0.3 and tercile medians rising low -> high: "cost tracks map size inside one arena".
  - |rho| < 0.1: "cost does not track map size at 10 m".
  - Otherwise: "weak link". Time is a confounder: nodes_total grows with simulated time.
  - Every S3 number is descriptive. No interval, no verdict.

Run from the project folder (submodule_project/p2_assigned_informed_search/):
    unset VIRTUAL_ENV; OMP_NUM_THREADS=1 timeout 300 uv run python results/real/final/rq2_numbers.py
Writes results/real/final/rq2_numbers.json only.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np

__all__ = ["main"]

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BENCH = ROOT / "results" / "real" / "bench" / "bench.csv"
G1 = ROOT / "results" / "real" / "bench" / "G1_verdict.json"
STAGE5 = ROOT / "results" / "real" / "mvp3" / "stage_5_smoke.html"
S3_ROOT = ROOT / "runs" / "S3"
OUT = HERE / "rq2_numbers.json"

S_MIN = 0.3125          # minimum cell side, m (method.md, frozen values)
NODE_BYTES = 16         # bytes per quadtree node (final index Figure 2)
DISTS = ("random", "powerlaw", "clustered")
STRUCTS = ("flat", "grid12", "grid_eq", "A", "B", "B_nomerge")
CONST_AREA_ARENAS = (80.0, 160.0, 320.0)   # visited area is constant here (self-check below)
FIRST_DEPARTURE_T = 1.0  # rows before 1 s are first departures (root_cause_numbers.py, same value)
RUN_RE = re.compile(r"_qmap_(random|powerlaw|clustered)_s(\d+)$")
STAGE5_RE = re.compile(
    r"<tr><td>(random|powerlaw|clustered)</td><td>(\d+)</td><td>(\d+)</td><td>([\d.]+)</td></tr>")


def py(x: object) -> object:
    if isinstance(x, dict):
        return {str(k): py(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [py(v) for v in x]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return None if math.isnan(float(x)) else round(float(x), 4)
    return x


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def log2_slope(x: list[float], y: list[float]) -> float:
    """Slope of log2(y) on log2(x). 0 = flat, 1 = linear in x, 2 = quadratic in x."""
    if len(x) < 2 or min(y) <= 0:
        return math.nan
    return float(np.polyfit(np.log2(x), np.log2(y), 1)[0])


def rank_avg(a: np.ndarray) -> np.ndarray:
    """Average ranks with ties (the 'average' method), 1-based."""
    sorter = np.argsort(a, kind="mergesort")
    inv = np.empty(sorter.size, dtype=np.intp)
    inv[sorter] = np.arange(sorter.size)
    s = a[sorter]
    obs = np.r_[True, s[1:] != s[:-1]]
    dense = obs.cumsum()[inv]
    count = np.r_[np.nonzero(obs)[0], len(obs)]
    return 0.5 * (count[dense] + count[dense - 1] + 1)


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    if x.size < 3:
        return math.nan
    rx, ry = rank_avg(x), rank_avg(y)
    if rx.std() == 0 or ry.std() == 0:
        return math.nan
    return float(np.corrcoef(rx, ry)[0, 1])


def bench_section(rows: list[dict[str, str]]) -> dict:
    syn = [r for r in rows if r["input"] == "synthetic"]
    cell = {(r["structure"], float(r["arena_m"]), int(r["rec_period_s"])): r for r in syn}
    arenas = sorted({float(r["arena_m"]) for r in syn})
    recs = sorted({int(r["rec_period_s"]) for r in syn})

    def visited_cells(arena: float, rec: int) -> float:
        # G1_bench.json line_3: cells touched comes from structure A on the synthetic input
        pct = float(cell[("A", arena, rec)]["cells_touched_pct"])
        return pct / 100.0 * (arena / S_MIN) ** 2

    table: dict[str, dict] = {}
    for rec in recs:
        per_arena = {}
        for a in arenas:
            vc = visited_cells(a, rec)
            per_arena[str(int(a))] = {
                "visited_cells": vc,
                "visited_area_m2": vc * S_MIN ** 2,
                "arena_area_m2": a * a,
                **{f"{s}_ops_median": float(cell[(s, a, rec)]["ops_per_query_median"]) for s in STRUCTS},
                **{f"{s}_ops_max": float(cell[(s, a, rec)]["ops_per_query_max"]) for s in STRUCTS},
                **{f"{s}_memory_bytes": float(cell[(s, a, rec)]["memory_bytes"]) for s in STRUCTS},
                "B_nodes": float(cell[("B", a, rec)]["memory_bytes"]) / NODE_BYTES,
            }
        table[f"rec{rec}"] = per_arena

    # Arena contrast at constant visited area: 80 -> 160 -> 320 m
    arena_contrast = {}
    for rec in recs:
        xs = list(CONST_AREA_ARENAS)
        vcs = [table[f"rec{rec}"][str(int(a))]["visited_cells"] for a in xs]
        entry = {"visited_cells_rel_spread": (max(vcs) - min(vcs)) / float(np.mean(vcs))}
        for s in ("flat", "grid_eq", "A", "B"):
            ops = [table[f"rec{rec}"][str(int(a))][f"{s}_ops_median"] for a in xs]
            mem = [table[f"rec{rec}"][str(int(a))][f"{s}_memory_bytes"] for a in xs]
            entry[s] = {
                "ops_ratio_320_over_80": ops[-1] / ops[0] if ops[0] else math.nan,
                "ops_log2_slope_vs_side": log2_slope(xs, ops),
                "memory_ratio_320_over_80": mem[-1] / mem[0] if mem[0] else math.nan,
                "memory_log2_slope_vs_side": log2_slope(xs, mem),
            }
        arena_contrast[f"rec{rec}"] = entry

    # Visited-area contrast at fixed arena: the rec_period axis (confounded with point density)
    area_contrast = {}
    for a in CONST_AREA_ARENAS:
        vcs = [table[f"rec{r}"][str(int(a))]["visited_cells"] for r in recs]
        ops = [table[f"rec{r}"][str(int(a))]["B_ops_median"] for r in recs]
        area_contrast[str(int(a))] = {
            "rec_period_s": recs,
            "visited_cells": vcs,
            "B_ops_median": ops,
            "B_ops_log2_slope_vs_visited_cells": log2_slope(vcs, ops),
            "note": "rec_period changes visited area and point density together (confounded)",
        }

    # Saturated rows: B median 0 means the merged tree has no available cell (D-036 degenerate rows)
    saturated = [f"{int(a)} m rec {r}" for a in arenas for r in recs
                 if float(cell[("B", a, r)]["ops_per_query_median"]) == 0.0]

    replay = {}
    for r in rows:
        if r["input"].startswith("replay:") and r["structure"] in ("A", "B"):
            replay.setdefault(r["input"].split("_qmap_")[-1], {})[r["structure"]] = {
                "ops_median": float(r["ops_per_query_median"]),
                "ops_max": float(r["ops_per_query_max"]),
                "cells_touched_pct": float(r["cells_touched_pct"]),
            }
    return {"table": table, "arena_contrast_const_visited": arena_contrast,
            "visited_contrast_fixed_arena": area_contrast, "saturated_B_rows": saturated,
            "replay_10m": replay}


def stage5_section() -> dict:
    text = STAGE5.read_text()
    out = {m[0]: {"collected": int(m[1]), "n_queries": int(m[2]), "nodes_per_query_mean": float(m[3])}
           for m in STAGE5_RE.findall(text)}
    return out


def summarize(c: dict[str, np.ndarray], run_ids: np.ndarray) -> dict:
    """Descriptive cost readings for one row subset. The reading word follows the docstring rule."""
    nv, nt, pts, dist, br, rch = c["nv"], c["nt"], c["pts"], c["dist"], c["branch"], c["reached"]
    if nv.size == 0:
        return {"n_rows": 0}
    edges = np.quantile(nt, [1 / 3, 2 / 3])
    bins = np.digitize(nt, edges)
    terciles = {name: {"nodes_total_median": float(np.median(nt[bins == k])),
                       "nodes_visited_median": float(np.median(nv[bins == k])),
                       "n": int((bins == k).sum())}
                for k, name in enumerate(("low", "mid", "high")) if (bins == k).any()}
    rho = spearman(nv, nt)
    is_rising = (len(terciles) == 3 and terciles["low"]["nodes_visited_median"]
                 < terciles["high"]["nodes_visited_median"])
    if not math.isnan(rho) and rho >= 0.3 and is_rising:
        reading = "cost tracks map size inside one arena"
    elif not math.isnan(rho) and abs(rho) < 0.1:
        reading = "cost does not track map size at 10 m"
    else:
        reading = "weak link"
    run_rho, run_mean = [], []
    for rid in np.unique(run_ids):
        sel = run_ids == rid
        run_mean.append(float(nv[sel].mean()))
        run_rho.append(spearman(nv[sel], nt[sel]))
    rr = np.array([x for x in run_rho if not math.isnan(x)])
    has_dist = np.isfinite(dist)
    has_rch = np.isfinite(rch)
    return {
        "n_rows": int(nv.size),
        "n_rows_by_branch": {b: int((br == b).sum()) for b in sorted(set(br.tolist()))},
        "nodes_visited_median": float(np.median(nv)),
        "nodes_visited_mean": float(np.mean(nv)),
        "nodes_visited_p95": float(np.percentile(nv, 95)),
        "nodes_visited_max": float(nv.max()),
        "nodes_total_median": float(np.median(nt)),
        "nodes_total_max": float(nt.max()),
        "visited_over_total_max": float(np.max(nv / np.maximum(nt, 1))),
        "visited_over_total_median": float(np.median(nv / np.maximum(nt, 1))),
        "share_rows_over_4000": float((nv > 4000).mean()),
        "spearman_visited_vs_nodes_total": rho,
        "spearman_visited_vs_points_inserted": spearman(nv, pts),
        "spearman_visited_vs_dist_m": (spearman(nv[has_dist], dist[has_dist])
                                       if has_dist.sum() > 2 else math.nan),
        "per_run_spearman_median": float(np.median(rr)) if rr.size else math.nan,
        "per_run_mean_nodes_visited_median": float(np.median(run_mean)),
        "terciles_by_nodes_total": terciles,
        "dist_m_median": float(np.median(dist[has_dist])) if has_dist.any() else math.nan,
        "dist_m_max": float(dist[has_dist].max()) if has_dist.any() else math.nan,
        "reached_share": float(rch[has_rch].mean()) if has_rch.any() else math.nan,
        "reading": reading,
    }


def s3_section() -> tuple[dict, dict]:
    """Primary subset: t_s >= FIRST_DEPARTURE_T. First-departure rows sit on a near-empty map."""
    files = sorted(S3_ROOT.glob("*_qmap_*/queries.csv"))
    cols = ("t", "nv", "nt", "pts", "dist", "reached", "branch", "run")
    by_dist: dict[str, dict[str, list]] = {d: {k: [] for k in cols} for d in DISTS}
    n_files = {d: 0 for d in DISTS}
    for f in files:
        m = RUN_RE.search(f.parent.name)
        if not m:
            continue
        d = m.group(1)
        n_files[d] += 1
        b = by_dist[d]
        for r in read_csv(f):
            if r.get("nodes_visited", "") == "":
                continue  # rows with no map query carry empty cost columns
            b["t"].append(float(r["t_s"]))
            b["nv"].append(float(r["nodes_visited"]))
            b["nt"].append(float(r["nodes_total"]))
            b["pts"].append(float(r["points_inserted_total"]))
            b["dist"].append(float(r["dist_m"]) if r.get("dist_m", "") != "" else math.nan)
            b["reached"].append(float(r["reached"]) if r.get("reached", "") != "" else math.nan)
            b["branch"].append(r["branch"])
            b["run"].append(f.parent.name)

    out = {}
    for d in DISTS:
        c = {k: np.array(v) for k, v in by_dist[d].items()}
        if c["nv"].size == 0:
            out[d] = {"n_runs": n_files[d], "primary": {"n_rows": 0}, "all_rows": {"n_rows": 0}}
            continue
        keep = c["t"] >= FIRST_DEPARTURE_T
        sub = {k: v[keep] for k, v in c.items()}
        out[d] = {
            "n_runs": n_files[d],
            "n_first_departure_rows": int((~keep).sum()),
            "primary": summarize(sub, sub["run"]),      # t_s >= 1.0, the named reading
            "all_rows": summarize(c, c["run"]),         # sensitivity: first departures included
        }
    return out, n_files


def main() -> None:
    rows = read_csv(BENCH)
    g1 = json.loads(G1.read_text())
    bench = bench_section(rows)
    stage5 = stage5_section()
    s3, n_files = s3_section()

    b80 = bench["table"]["rec2"]["80"]["B_ops_median"]
    spreads = [v["visited_cells_rel_spread"] for v in bench["arena_contrast_const_visited"].values()]
    selfcheck = {
        "s3_files_per_dist": n_files,
        "s3_files_ok": all(n == 50 for n in n_files.values()),
        "line1_repro": {"bench_B_80_rec2": b80, "G1_line_1_value": g1["lines"]["line_1"]["value"],
                        "ok": b80 == float(g1["lines"]["line_1"]["value"])},
        "G1_word": g1.get("G1"),
        "visited_constant_80_320": {"max_rel_spread": max(spreads), "ok": max(spreads) < 0.01},
        "stage5_rows": len(stage5),
        "stage5_ok": len(stage5) == 3,
    }
    result = {
        "title": "RQ2 query cost numbers (post hoc, descriptive, no verdict)",
        "inputs_sha256": {str(p.relative_to(ROOT)): sha256(p) for p in (BENCH, G1, STAGE5)},
        "script_sha256": sha256(Path(__file__)),
        "selfcheck": selfcheck,
        "bench": bench,
        "smk_stage5": stage5,
        "s3_in_run": s3,
    }
    OUT.write_text(json.dumps(py(result), indent=2) + "\n")
    bad = [k for k in ("s3_files_ok", "stage5_ok") if not selfcheck[k]]
    bad += [k for k in ("line1_repro", "visited_constant_80_320") if not selfcheck[k]["ok"]]
    print(f"wrote {OUT.relative_to(ROOT)}; selfcheck {'clear' if not bad else 'FAILED: ' + ', '.join(bad)}")
    for d in DISTS:
        x = s3.get(d, {}).get("primary", {})
        print(f"S3 {d} primary: rows {x.get('n_rows')}, median {x.get('nodes_visited_median')}, "
              f"max {x.get('nodes_visited_max')}, rho {x.get('spearman_visited_vs_nodes_total')}, "
              f"{x.get('reading')}")
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
