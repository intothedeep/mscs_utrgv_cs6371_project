"""File helpers shared by analyze.py and analyze_modes.py: runs.csv rows, cells, hashes, provenance."""
from __future__ import annotations

import csv
import hashlib
from pathlib import Path
from typing import Any

import schema as S

__all__ = ["PROJECT", "MOCK_SUFFIX", "CRIT_SET", "CRIT_MOCK", "sha256_of", "rel", "read_runs",
           "load_rows", "pick_cells", "provenance", "HASHED_MODULES"]

PROJECT = Path(__file__).resolve().parent.parent
MOCK_SUFFIX = "_MOCK"
# First-party modules that read rows, pick pairs, or hold a decision or its inputs (D-040, B1-a).
# Every verdict file records the sha of all of them, so a change anywhere on the path shows.
HASHED_MODULES = ("analyze_io", "analyze_modes", "analyze_bench", "analyze_headroom",
                  "analyze_figures", "check_result", "plot_style", "schema")
# The criteria file reuses the run-column names `set` and `mock` as its own keys (S.C.set).
CRIT_SET, CRIT_MOCK = S.C.set, S.C.mock


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_runs(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh))


def load_rows(path: Path, crit: dict) -> tuple[list[dict[str, str]], bool]:
    """Rows of runs.csv and whether they are mock. A mix, or a mismatch with the criteria, raises."""
    rows = read_runs(path)
    kinds = {r[S.C.mock] for r in rows}
    if len(kinds) != 1:
        raise ValueError(f"mock column holds {sorted(kinds) or 'no rows'}, one value is required")
    is_mock = kinds == {"1"}
    if is_mock != bool(crit[CRIT_MOCK]):
        raise ValueError(f"runs.csv mock={int(is_mock)} but the criteria file mock={crit[CRIT_MOCK]}")
    return rows, is_mock


def pick_cells(rows: list[dict[str, str]], crit: dict, set_name: str
               ) -> tuple[dict[tuple[str, str, int], dict[str, str]], list[str]]:
    """Complete runs of the set by (arm, distribution, seed). A later duplicate wins (6.6 item 4)."""
    cells: dict[tuple[str, str, int], dict[str, str]] = {}
    notes: list[str] = []
    for r in sorted((r for r in rows if r[S.C.set] == set_name), key=lambda r: r[S.C.run_id]):
        if r[S.C.complete] != "1":
            notes.append(f"NOTE incomplete run ignored: {r[S.C.run_id]}")
            continue
        key = (r[S.C.arm], r[S.C.distribution], int(r[S.C.seed]))
        if key in cells:
            notes.append(f"NOTE duplicate cell {key}: {cells[key][S.C.run_id]} replaced by {r[S.C.run_id]}")
        cells[key] = r
    return cells, notes


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(PROJECT))
    except ValueError:
        return str(path.resolve())


def provenance(criteria: Path, code: Path) -> dict[str, str]:
    """Criteria, code and module hashes (rules/measurement.md 4.1). Key: <module>_sha256."""
    tools = Path(__file__).resolve().parent
    return {"criteria_file": rel(criteria), "criteria_sha256": sha256_of(criteria),
            "code_file": rel(code), "code_sha256": sha256_of(code),
            **{f"{m}_sha256": sha256_of(tools / f"{m}.py") for m in HASHED_MODULES}}
