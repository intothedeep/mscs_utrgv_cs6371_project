"""Build runs.csv from run folders (DESIGN 6.5, D-013).

Usage: collect_runs.py <root> --out <csv>
One row per run, exactly schema.RUNS_COLUMNS. A column with no data in the run is empty.
The same code path serves mock and real roots. Only the --out guard looks at the root kind.
Run check_runs.py first: this tool trusts the files it reads.
"""
from __future__ import annotations

import argparse
import csv
import math
import statistics
import sys
from pathlib import Path
from typing import Any

import run_io
import schema as S

__all__ = ["build_row"]

NEAR_PICKUP_M = 1.0     # prereg/S1_headroom.json pickup_clustering_share (D-030)
TARGET_NEAR_M = 0.6     # DESIGN 5.1: a map target this close to an earlier pickup (D-026)
MID_MINUTE, LATE_MINUTE = 4, 8   # D-026, D-027


def _cell(value: str, typ: type) -> Any:
    return None if value == "" else typ(value)


def read_queries(path: Path) -> list[dict[str, Any]]:
    header, rows = run_io.read_csv(path)
    return [{c: _cell(v, S.QUERIES_TYPES[c]) for c, v in zip(header, row)} for row in rows]


def column(rows: list[dict[str, Any]], name: str) -> list[Any]:
    """Non-empty values of one queries column."""
    return [r[name] for r in rows if r[name] is not None]


def last(rows: list[dict[str, Any]], name: str) -> Any:
    """Last non-empty value of one queries column, or None."""
    return (column(rows, name) or [None])[-1]


def read_points(path: Path) -> list[dict[str, Any]]:
    header, rows = run_io.read_csv(path)
    return [{c: S.POINTS_TYPES[c](v) for c, v in zip(header, row)} for row in rows]


def pickups_of(points: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted((p for p in points if p[S.P.kind] == S.POINT_KINDS[1]), key=lambda p: p[S.P.t_s])


def is_within(a_x: float, a_y: float, b_x: float, b_y: float, radius: float) -> bool:
    return math.hypot(a_x - b_x, a_y - b_y) <= radius


def pickup_near_shares(pickups: list[dict[str, Any]]) -> tuple[float | None, float | None]:
    """(any robot, same robot) share of pickups within NEAR_PICKUP_M of an earlier pickup.

    Definition: prereg/S1_headroom.json pickup_clustering_share. Earlier = strictly smaller t_s.
    The first pickup (of the run, or of a robot) counts as not near and stays in the count."""
    if not pickups:
        return None, None
    near_any = near_same = 0
    for p in pickups:
        before = [q for q in pickups if q[S.P.t_s] < p[S.P.t_s]]
        near_any += any(is_within(p[S.P.x], p[S.P.y], q[S.P.x], q[S.P.y], NEAR_PICKUP_M) for q in before)
        mine = [q for q in before if q[S.P.robot] == p[S.P.robot]]
        if mine:
            prev = mine[-1]   # pickups are sorted by time, so the last one is the latest
            near_same += is_within(p[S.P.x], p[S.P.y], prev[S.P.x], prev[S.P.y], NEAR_PICKUP_M)
    return near_any / len(pickups), near_same / len(pickups)


def near_pickup_target_share(queries: list[dict[str, Any]], pickups: list[dict[str, Any]]) -> float | None:
    """Share of map targets within TARGET_NEAR_M of an earlier pickup (DESIGN 5.1). None: no map target."""
    targets = [r for r in queries if r[S.Q.branch] == S.QUERY_ANSWER_BRANCHES[0]
               and r[S.Q.target_x] is not None and r[S.Q.target_y] is not None]
    if not targets:
        return None
    near = sum(any(q[S.P.t_s] < r[S.Q.t_s]
                   and is_within(r[S.Q.target_x], r[S.Q.target_y], q[S.P.x], q[S.P.y], TARGET_NEAR_M)
                   for q in pickups) for r in targets)
    return near / len(targets)


def collected_at_minute(forage: list[list[str]], minute: int) -> int | None:
    """Cumulative collected at the end of a minute (forage_per_minute.csv row), None if the run was shorter."""
    for row in forage:
        if int(row[0]) == minute:
            return int(row[1])
    return None


def build_row(m: dict, run_id: str, queries: list[dict[str, Any]], points: list[dict[str, Any]],
              forage: list[list[str]]) -> dict[str, Any]:
    """One runs.csv row. Manifest gives identity and totals. The run's CSV files give the rest."""
    met = m[S.K.metrics]
    pickups = pickups_of(points)
    near_any, near_same = pickup_near_shares(pickups)
    shares = {c: None for c in set(S.SHARE_COLUMN_OF_BRANCH.values())}
    if queries:
        shares = {c: 0.0 for c in shares}
        for r in queries:
            shares[S.SHARE_COLUMN_OF_BRANCH[r[S.Q.branch]]] += 1 / len(queries)
    ops, us = column(queries, S.Q.nodes_visited), column(queries, S.Q.query_us)
    reached = column(queries, S.Q.reached)
    row = {
        S.C.schema_version: m[S.K.schema_version], S.C.mock: m[S.K.mock], S.C.run_id: run_id,
        S.C.set: m[S.K.set], S.C.arm: m[S.K.arm], S.C.distribution: m[S.K.distribution],
        S.C.seed: m[S.K.seed], S.C.collected: met[S.MT.collected],
        S.C.sim_time_s: met[S.MT.sim_time_s], S.C.complete: met[S.MT.complete],
        S.C.code_commit: m[S.K.git_commit], S.C.git_dirty: m[S.K.git_dirty],
        S.C.lib_sha_controller: m[S.K.lib_sha][S.L.controller],
        S.C.lib_sha_loop: m[S.K.lib_sha][S.L.loop],
        S.C.nest_radius_xml: m[S.K.nest_radius_xml], S.C.nest_radius_eff: m[S.K.nest_radius_eff],
        S.C.layout_sha: m[S.K.layout_sha], S.C.n_departures: met[S.MT.n_departures],
        **shares,
        S.C.travel_s: met[S.MT.travel_s], S.C.search_s: met[S.MT.search_s],
        S.C.n_queries: len(ops) or None, S.C.points_inserted: last(queries, S.Q.points_inserted_total),
        S.C.nodes_total_end: last(queries, S.Q.nodes_total), S.C.leaves_total_end: last(queries, S.Q.leaves_total),
        S.C.ops_per_query_median: statistics.median(ops) if ops else None,
        S.C.ops_per_query_max: max(ops) if ops else None,
        S.C.us_per_query_median: statistics.median(us) if us else None,
        S.C.targets_reached_share: sum(reached) / len(reached) if reached else None,
        S.C.collision_s: met[S.MT.collision_s],
        S.C.collected_4min: collected_at_minute(forage, MID_MINUTE),
        S.C.collected_8min: collected_at_minute(forage, LATE_MINUTE),
        S.C.near_pickup_target_share: near_pickup_target_share(queries, pickups),
        S.C.n_crowd_switch: met[S.MT.n_crowd_switch], S.C.n_halo_dropped: met[S.MT.n_halo_dropped],
        S.C.n_giveup: met[S.MT.n_giveup], S.C.n_spiral_start: met[S.MT.n_spiral_start],
        S.C.n_block_tour: met[S.MT.n_block_tour],
        S.C.n_block_cells_reached: met[S.MT.n_block_cells_reached],
        S.C.pickup_near_share_1m: near_any, S.C.pickup_near_prev_same_robot_share_1m: near_same,
        S.C.wall_s: m[S.K.wall_s],
    }
    if row.keys() != set(S.RUNS_COLUMNS):  # a column added to schema.py must be filled here
        raise ValueError(f"row columns differ from schema: {row.keys() ^ set(S.RUNS_COLUMNS)}")
    return row


def out_guard(manifests: list[dict], out: Path) -> str | None:
    """None when --out sits in results/mock for a mock root or results/real for a real root (run_io)."""
    kinds = {m[S.K.mock] for m in manifests}
    if len(kinds) != 1:
        return f"root holds {len(kinds)} kinds of run (mock and real mixed, or no run)"
    return run_io.out_kind_refusal(out, kinds == {1})


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    if not args.root.is_dir():
        print(f"refused: root {args.root} is not a folder")
        return 1
    run_dirs = run_io.find_run_dirs(args.root)
    manifests = [run_io.read_manifest(d) for d in run_dirs]
    refusal = out_guard(manifests, args.out)
    if refusal:
        print(f"refused: {refusal}")
        return 1
    rows = [build_row(m, d.name, read_queries(d / S.FILE_QUERIES), read_points(d / S.FILE_POINTS),
                      run_io.read_csv(d / S.FILE_FORAGE)[1])
            for d, m in zip(run_dirs, manifests)]
    rows.sort(key=lambda r: (r[S.C.set], r[S.C.run_id]))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=S.RUNS_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
