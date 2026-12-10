"""The two file-to-file modes of analyze.py: --bench (G1, D-012) and --headroom (S1, D-027).

Reads the saved CSV, calls the decision function that analyze.py passes in, writes the verdict file.
The decisions are not here: analyze.py owns them. Its sha and the sha of every module on the path
(analyze_io.HASHED_MODULES) are the recorded rule.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Callable

import analyze_bench
import analyze_figures
import analyze_headroom
import check_result
from analyze_io import (CRIT_MOCK, CRIT_SET, MOCK_SUFFIX, load_rows, pick_cells, provenance, rel,
                        sha256_of)
import run_io
import schema as S

__all__ = ["run_bench", "run_headroom"]

CODE = Path(__file__).resolve().with_name("analyze.py")
# Optional criteria key: true if a run with check verdict WARN counts as passing. Absent means false (D-044).
CHECK_WARN_KEY = "check_warn_counts_as_pass"
FIGURE_NAME, VERDICT_NAME = "fig_cost_vs_arena.png", "G1_verdict.json"


def run_bench(args: argparse.Namespace, judge_g1: Callable[[dict, dict], dict]) -> int:
    crit = json.loads(args.criteria.read_text())
    try:
        analyze_bench.check_rule_texts(crit)
        rows = analyze_bench.read_bench(args.runs_csv)
        values = analyze_bench.judged_values(rows, crit)
        extra = analyze_bench.reports(rows, crit)
    except ValueError as err:
        print(f"refused: {err}")
        return 1
    out = args.runs_csv.parent
    refusal = run_io.out_kind_refusal(out, bool(crit[CRIT_MOCK]))
    if refusal:
        print(f"refused: {refusal}")
        return 1
    result = judge_g1(values, crit)
    judged = {"input": crit["primary_metric"]["input"], "arena": values["arena_m"],
              "rec": float(crit["reported_not_decisive"]["rec_period_axis"]["values_s"][0])}
    analyze_figures.cost_vs_arena(rows, judged, float(crit["lines"]["line_1"]["threshold"]),
                                  out / FIGURE_NAME)
    verdict = {"title": crit["title"], CRIT_MOCK: int(crit[CRIT_MOCK]), "bench_csv": rel(args.runs_csv),
               "bench_csv_sha256": sha256_of(args.runs_csv),
               **provenance(args.criteria, CODE), "judged_values": values, **result,
               "reported_not_judged": extra,
               "precondition_equivalence": "not read here: bench_log.txt and the benchmark exit code carry it"}
    (out / VERDICT_NAME).write_text(json.dumps(verdict, indent=2) + "\n")
    ls = result["lines"]
    print(f"line_1: {ls['line_1']['verdict']}, B median {ls['line_1']['value']:g} operations, "
          f"limit {ls['line_1']['threshold']}")
    print(f"line_2: {ls['line_2']['verdict']}, B median {ls['line_2']['value']:g} "
          f"vs grid_eq {ls['line_2']['grid_eq_value']:g}")
    l3 = ls["line_3"]
    print(f"line_3: {l3['verdict']}, selected arena {l3['selected_arena_m']} m"
          + (f", B {l3['b_memory_bytes']:g} vs A {l3['a_memory_bytes']:g} bytes" if l3["selected_arena_m"] else ""))
    print(f"G1: {result['G1']}")
    print("degenerate B rows (all cells visited): "
          + (", ".join(f"{r['arena_m']:g} m" for r in extra["degenerate_b_rows"]) or "none"))
    return 0


def run_headroom(args: argparse.Namespace, table8_actions: Callable[[dict, dict], dict]) -> int:
    crit = json.loads(args.criteria.read_text())
    try:
        rows, is_mock = load_rows(args.runs_csv, crit)
    except ValueError as err:
        print(f"refused: {err}")
        return 1
    suffix, set_name, arm = (MOCK_SUFFIX if is_mock else ""), crit[CRIT_SET], crit[S.C.arm]
    out = args.runs_csv.parent / set_name
    refusal = run_io.out_kind_refusal(out, is_mock)
    if refusal:
        print(f"refused: {refusal}")
        return 1
    # N13: only runs whose check result passes are counted. A WARN passes only if the criteria file
    # says so. The criteria file is silent today, so the original rule holds: a WARN does not pass (D-044).
    runs_root = run_io.PROJECT / (f"{S.KIND_MOCK}/runs" if is_mock else "runs")
    try:
        rows, check_notes, check_summary = check_result.usable_rows(
            rows, set_name, runs_root, bool(crit.get(CHECK_WARN_KEY, False)))
    except (ValueError, OSError) as err:
        print(f"refused: {err}")
        return 1
    cells, lines = pick_cells(rows, crit, set_name)
    lines = check_notes + lines
    seeds = range(crit["seeds"]["first"], crit["seeds"]["last"] + 1)
    runs_by = {d: [cells[(arm, d, s)] for s in seeds if (arm, d, s) in cells] for d in crit["distributions"]}
    done = {d: r for d, r in runs_by.items() if len(r) == len(seeds)}
    dists: dict[str, Any] = {d: {"n_runs": len(r), "is_complete": False,
                                 "why": f"fewer than {len(seeds)} complete runs: no reading (failure_condition)"}
                             for d, r in runs_by.items() if d not in done}
    is_all_done = len(done) == len(runs_by)
    try:
        dists.update({d: {"is_complete": True, **analyze_headroom.distribution_readings(r, crit)}
                      for d, r in done.items()})
        contrasts = analyze_headroom.late_phase_contrasts(done, crit) if is_all_done else []
    except ValueError as err:
        print(f"refused: {err}")
        return 1
    actions = (table8_actions(dists, crit) if is_all_done else
               {"swarm": {"rule": "not_evaluated", "action": "a distribution is incomplete"}})
    payload = {"title": ("MOCK DATA. " if is_mock else "") + crit["title"], CRIT_MOCK: int(is_mock),
               CRIT_SET: set_name, "runs_csv": rel(args.runs_csv), "runs_csv_sha256": sha256_of(args.runs_csv),
               **provenance(args.criteria, CODE), "check_results": check_summary, "notes": lines, "distributions": dists,
               "late_phase_contrasts": contrasts, "table_8": actions,
               "noise_line_for_S3": {d: r["sigma_collected"] for d, r in dists.items() if r["is_complete"]}}
    out.mkdir(parents=True, exist_ok=True)
    (out / f"headroom{suffix}.json").write_text(json.dumps(payload, indent=2) + "\n")
    for d, r in dists.items():
        if r["is_complete"]:
            sh, tr = r["share_random_pooled"], r["search_travel_ratio"]
            print(f"{d}: share_random {sh['value']:.3f} [{sh['ci_low']:.3f}, {sh['ci_high']:.3f}] "
                  f"search/travel {tr['value']:.3f} [{tr['ci_low']:.3f}, {tr['ci_high']:.3f}] "
                  f"sigma {r['sigma_collected']:.2f}{' ZERO SPREAD' if r['is_zero_spread'] else ''}")
        else:
            print(f"{d}: incomplete, {r['n_runs']} runs")
    for c in contrasts:
        print(f"{c['contrast']}: {c['value']:+.2f} [{c['ci_low']:+.2f}, {c['ci_high']:+.2f}], {c['reading']}")
    print(f"swarm action: {actions['swarm']['rule']}: {actions['swarm']['action']}")
    return 0
