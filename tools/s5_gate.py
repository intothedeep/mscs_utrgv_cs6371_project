"""Reads of the two S5 build gates (D-092, prereg/S5_ablation.json gates_before_planning items 3 and 4).

Usage: s5_gate.py replay [--runs-csv results/real/runs.csv]
       s5_gate.py smoke  [--runs-csv results/real/runs.csv]
replay: every cell of set S5GATE (cpfa, qmap, seeds 2001 to 2003, 3 distributions, 18 cells) has the same
`collected` as the saved S3 run of that cell. Any difference or missing cell: exit 1, stop as R2.
smoke: every cell of set S5SMK (qmap-nomap, seed 1001, 3 distributions) has share_map = 0 and share_random > 0.
These sets are gates, not evidence. No word, no interval, no S3 or S5 verdict is read or written here.
Cells and sets come from tools/schema.py SET_CELLS. Saved outputs only, standard library plus tools/analyze_io.py.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import schema as S
from analyze_io import PROJECT, pick_cells, read_runs

__all__ = ["main"]

REPLAY_SET, SMOKE_SET, SAVED_SET = "S5GATE", "S5SMK", "S3"
Cells = dict[tuple[str, str, int], dict[str, str]]


def expected_cells(set_name: str) -> list[tuple[str, str, int]]:
    arms, seeds_of = S.SET_CELLS[set_name]
    return [(a, d, s) for a in arms for d in S.DISTRIBUTIONS for s in seeds_of[d]]


def replay_lines(gate: Cells, saved: Cells) -> list[str]:
    """One line per cell. FAIL when the cell is missing or collected differs."""
    out = []
    for cell in expected_cells(REPLAY_SET):
        new, old = gate.get(cell), saved.get(cell)
        if new is None or old is None:
            out.append(f"FAIL {cell}: missing {'S5GATE run' if new is None else 'saved S3 run'}")
        elif new[S.C.collected] != old[S.C.collected]:
            out.append(f"FAIL {cell}: collected {new[S.C.collected]} on the S5 build, {old[S.C.collected]} saved in S3")
        else:
            out.append(f"ok   {cell}: collected {new[S.C.collected]}")
    return out


def smoke_lines(gate: Cells) -> list[str]:
    """One line per cell. FAIL when share_map is not 0 or share_random is not above 0."""
    out = []
    for cell in expected_cells(SMOKE_SET):
        row = gate.get(cell)
        if row is None:
            out.append(f"FAIL {cell}: missing {SMOKE_SET} run")
        elif row[S.C.share_map] == "" or row[S.C.share_random] == "":
            out.append(f"FAIL {cell}: share_map or share_random is empty")
        elif float(row[S.C.share_map]) != 0.0 or float(row[S.C.share_random]) <= 0.0:
            out.append(f"FAIL {cell}: share_map {row[S.C.share_map]}, share_random {row[S.C.share_random]}")
        else:
            out.append(f"ok   {cell}: share_map {row[S.C.share_map]}, share_random {row[S.C.share_random]}")
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("gate", choices=("replay", "smoke"))
    ap.add_argument("--runs-csv", type=Path, default=PROJECT / "results" / "real" / "runs.csv")
    args = ap.parse_args(argv)
    rows = read_runs(args.runs_csv)
    if args.gate == "replay":
        lines = replay_lines(pick_cells(rows, {}, REPLAY_SET)[0], pick_cells(rows, {}, SAVED_SET)[0])
    else:
        lines = smoke_lines(pick_cells(rows, {}, SMOKE_SET)[0])
    failed = sum(line.startswith("FAIL") for line in lines)
    print("\n".join(lines))
    print(f"GATE {args.gate} cells={len(lines)} failed={failed} -> {'PASS' if not failed else 'STOP'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
