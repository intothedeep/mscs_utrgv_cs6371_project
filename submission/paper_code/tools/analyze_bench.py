"""Reading and reports of `analyze.py --bench` (DESIGN 5.2, 6.7; D-012, D-028, D-036).

This module reads bench.csv and picks the numbers. It decides nothing: the three G1 line
verdicts live in analyze.py, so the recorded analyze.py sha holds the rule. Every threshold
and name comes from prereg/G1_bench.json.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any
import schema as S

__all__ = ["BENCH_COLUMNS", "read_bench", "check_rule_texts", "cells_touched_limit",
           "judged_values", "reports"]

BENCH_COLUMNS = (
    "structure", "arena_m", "input", "rec_period_s", "region_side_m", "insert_ops_total",
    S.C.ops_per_query_median, "ops_per_query_p95", S.C.ops_per_query_max, "memory_bytes",
    S.C.us_per_query_median, "cells_touched_pct",
)
TEXT_COLUMNS = ("structure", "input")
ALL_CELLS_PCT = 100.0     # a structure that touched every cell answers from an empty map (D-036)
# The criteria file writes the 37 % inside the selector sentence. The sentence is the source.
CELLS_LIMIT_PATTERN = re.compile(r"cells touched < (\d+(?:\.\d+)?) %")
# Rule texts of the criteria file that analyze.py judge_g1 implements. Another text raises.
RULE_TEXTS = {
    "line_2": "B value < grid_eq value, strict",
    "line_3": "B (merge on) memory bytes < A memory bytes, strict, at the selected arena",
}
Key = tuple[str, float, str, float]   # (structure, arena_m, input, rec_period_s)


def read_bench(path: Path) -> list[dict[str, Any]]:
    """Rows of bench.csv with numbers as floats. A changed header or a repeated cell raises."""
    with path.open(newline="") as fh:
        reader = csv.DictReader(fh)
        if tuple(reader.fieldnames or ()) != BENCH_COLUMNS:
            raise ValueError(f"bench.csv header is {reader.fieldnames}, expected {list(BENCH_COLUMNS)}")
        rows = [{k: (v if k in TEXT_COLUMNS else float(v)) for k, v in r.items()} for r in reader]
    keys = [(r["structure"], r["arena_m"], r["input"], r["rec_period_s"]) for r in rows]
    dup = sorted({k for k in keys if keys.count(k) > 1})
    if dup:
        raise ValueError(f"bench.csv repeats cells: {dup}")
    return rows


def check_rule_texts(crit: dict) -> None:
    lines = crit["lines"]
    expected = {"line_1": f"value <= {lines['line_1']['threshold']}", **RULE_TEXTS}
    for name, text in expected.items():
        if lines[name]["test"] != text:
            raise ValueError(f"{name} test text is {lines[name]['test']!r}, analyze.py judges {text!r}")


def cells_touched_limit(crit: dict) -> float:
    selector = crit["lines"]["line_3"]["selector"]
    m = CELLS_LIMIT_PATTERN.search(selector)
    if m is None:
        raise ValueError(f"line_3 selector has no 'cells touched < N %' part: {selector!r}")
    return float(m[1])


def _base_rec(crit: dict) -> float:
    """The judged run uses the first rec_period of the axis. The other values are reported (D-028)."""
    return float(crit["reported_not_decisive"]["rec_period_axis"]["values_s"][0])


def _lookup(rows: list[dict[str, Any]], structure: str, arena: float, crit: dict) -> dict[str, Any]:
    scope = crit["primary_metric"]["input"]
    for r in rows:
        if (r["structure"], r["arena_m"], r["input"], r["rec_period_s"]) == (
                structure, arena, scope, _base_rec(crit)):
            return r
    raise ValueError(f"bench.csv has no row structure={structure} arena={arena} input={scope} "
                     f"rec_period_s={_base_rec(crit)}")


def judged_values(rows: list[dict[str, Any]], crit: dict) -> dict[str, Any]:
    """Numbers the 3 lines compare, from the judged input at the judged arena (D-012)."""
    arena = float(crit["primary_metric"]["arena_side_m"])
    scope = crit["judged_scope"]
    if arena not in [float(a) for a in scope["arena_side_m_judged"]]:
        raise ValueError(f"primary arena {arena} is not in arena_side_m_judged")
    names = scope["structure_names"]
    op = S.C.ops_per_query_median
    at = {s: _lookup(rows, s, arena, crit) for s in (crit["primary_metric"]["structure"], "flat", "grid_eq")}
    line3 = []
    for a in scope["line_3_candidate_arenas_m"]:
        a_row, b_row = _lookup(rows, "A", float(a), crit), _lookup(rows, "B", float(a), crit)
        line3.append({"arena_m": float(a), "a_cells_touched_pct": a_row["cells_touched_pct"],
                      "a_memory_bytes": a_row["memory_bytes"], "b_memory_bytes": b_row["memory_bytes"]})
    return {"arena_m": arena, "structure_names": names,
            "b_ops_median": at["B"][op], "flat_ops_median": at["flat"][op],
            "grid_eq_ops_median": at["grid_eq"][op], "line3_candidates": line3}


def reports(rows: list[dict[str, Any]], crit: dict) -> dict[str, Any]:
    """Report-only parts: all arenas, degenerate rows, the rec_period axis and replay rows."""
    judged = {float(a) for a in crit["judged_scope"]["arena_side_m_judged"]}
    base, scope = _base_rec(crit), crit["primary_metric"]["input"]
    keep = ("structure", "arena_m", "input", "rec_period_s", S.C.ops_per_query_median,
            "ops_per_query_p95", S.C.ops_per_query_max, "memory_bytes", S.C.us_per_query_median,
            "cells_touched_pct")
    table = [{**{k: r[k] for k in keep}, "judged": r["arena_m"] in judged and r["input"] == scope
              and r["rec_period_s"] == base} for r in rows]
    degenerate = [{"structure": r["structure"], "arena_m": r["arena_m"], "input": r["input"],
                   "rec_period_s": r["rec_period_s"], S.C.ops_per_query_median: r[S.C.ops_per_query_median],
                   "note": "all cells visited (D-036): the row is degenerate, not a measurement of search cost"}
                  for r in rows if r["structure"] == "B" and r["cells_touched_pct"] >= ALL_CELLS_PCT]
    axis = [float(v) for v in crit["reported_not_decisive"]["rec_period_axis"]["values_s"]]
    present = sorted({r["rec_period_s"] for r in rows if r["input"] == scope})
    flat = _lookup(rows, "flat", float(crit["primary_metric"]["arena_side_m"]), crit)
    b = _lookup(rows, "B", float(crit["primary_metric"]["arena_side_m"]), crit)
    return {
        "b_median_over_flat_median_at_judged_arena":
            b[S.C.ops_per_query_median] / flat[S.C.ops_per_query_median],
        "table": table, "degenerate_b_rows": degenerate,
        "rec_period_axis": {"judged": False, "values_in_criteria": axis,
                            "values_in_bench_csv": present,
                            "values_absent": [v for v in axis if v not in present],
                            "input": "synthetic only (D-036); replay rows, if any, run at the logged density"},
        "other_inputs": sorted({r["input"] for r in rows} - {scope}),
    }
