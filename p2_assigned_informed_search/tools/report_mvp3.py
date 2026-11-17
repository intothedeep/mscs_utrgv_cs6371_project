"""Stage readers of `report.py --phase mvp3` (M3-11). Every stage shows REAL saved outputs.

Inputs, all under results/real/: mvp3/gate_log.txt (item 1), bench/bench.csv, bench/bench_log.txt,
bench/G1_verdict.json, mvp3/check_SMK.log with runs.csv (set SMK rows), S0v2/invariance.json.
The main session writes the gate log and check_SMK.log (check_runs.py --log). A missing or unreadable
input makes the stage "skipped" with the reason, and the script goes on. No number is typed here.
Gate log form: as in report_mvp2.py (`## item <n> (expected exit <k>)`, `$ ` command lines, `exit=<code>`).
"""
from __future__ import annotations

import json
import re

import analyze
import analyze_bench
import run_io
import report_mvp2 as M2
import schema as S
from report_common import PROJECT, Paths, Stage, bar_figure, rel, skipped

__all__ = ["stage_build", "stage_benchmark", "stage_equivalence", "stage_g1", "stage_smoke", "stage_s0v2"]

K = S.KIND_REAL
BENCH_DIR = "bench"
SMK_SET, S0V2_SET = "SMK", "S0v2"
EQUIVALENCE = re.compile(r"^synthetic arena=(\S+) rec_period=(\S+) queries=(\d+) A and B equal\s*$")
ARENA_LINE = re.compile(r"^synthetic arena=")


def _bench(p: Paths, name: str):
    return p.results / BENCH_DIR / name


def stage_build(p: Paths) -> Stage:
    return M2._gate_stage(
        p, "build", "Build of our code (M3 version)",
        "Build build_ours/ from src/ with the baseline configure command, with the M3 logger and the map query.",
        "M3 exit 1: no qmap run can start before the build works.", 1,
        "Good: the build exits 0.", "Bad: the build exits nonzero.")


def stage_benchmark(p: Paths) -> Stage:
    what = "Read the benchmark table: query cost per structure and arena side."
    why = "M3: goal G1 asks whether the server cost stays small as arenas grow."
    title = "Benchmark table (REAL data)"
    path = _bench(p, "bench.csv")
    if not path.is_file():
        return skipped("benchmark", title, what, why, f"{rel(path)} is absent", K)
    try:
        rows = analyze_bench.read_bench(path)
    except ValueError as err:
        return skipped("benchmark", title, what, why, f"{rel(path)} is unreadable: {err}", K)
    by_structure: dict[str, list[dict]] = {}
    for r in rows:
        by_structure.setdefault(r["structure"], []).append(r)
    table = [[s, str(len(v)), f"{min(r['arena_m'] for r in v):g} to {max(r['arena_m'] for r in v):g}",
              f"{max(r[S.C.ops_per_query_median] for r in v):g}"] for s, v in by_structure.items()]
    fig = p.out / "fig_stage_benchmark.png"
    p.out.mkdir(parents=True, exist_ok=True)
    bar_figure(list(by_structure), [max(r[S.C.ops_per_query_median] for r in v) for v in by_structure.values()],
               "Largest median operations per query (log axis)", "Query cost per structure", fig, False,
               log=True)
    return Stage(
        "benchmark", title, what, why, kind=K,
        input=f"{len(rows)} rows of {rel(path)} (measured by the benchmark, not generated).",
        output=f"{rel(path)}, {len(by_structure)} structures.",
        result=[f"{len(rows)} rows, {len(by_structure)} structures."],
        note=f"Good: the table reads, with no repeated cell and the expected header ({len(rows)} rows).",
        table=(["structure", "rows", "arena side (m)", "largest median operations"], table,
               "Rows per structure, the arena range and the largest median operation count."),
        figure=(fig.name, "Largest median operations per query of each structure. Why: it shows which "
                f"structure grows with the arena. Source: {rel(path.parent)}"))


def stage_equivalence(p: Paths) -> Stage:
    what = "Check that the grid (A) and the quadtree (B) give the same answers on synthetic input."
    why = "M3: a cost comparison is valid only when both structures answer alike (G1 precondition)."
    title = "A and B equivalence"
    path = _bench(p, "bench_log.txt")
    if not path.is_file():
        return skipped("equivalence", title, what, why, f"{rel(path)} is absent", K)
    lines = [ln for ln in path.read_text().splitlines() if ARENA_LINE.match(ln)]
    if not lines:
        return skipped("equivalence", title, what, why, f"{rel(path)} has no 'synthetic arena=' line", K)
    equal = [m for ln in lines if (m := EQUIVALENCE.match(ln))]
    other = [ln for ln in lines if not EQUIVALENCE.match(ln)]
    queries = sum(int(m[3]) for m in equal)
    fig = p.out / "fig_stage_equivalence.png"
    p.out.mkdir(parents=True, exist_ok=True)
    bar_figure(["A and B equal", "other"], [len(equal), len(other)], "Synthetic cells", "Equivalence of A and B",
               fig, False)
    return Stage(
        "equivalence", title, what, why, kind=K,
        input=f"{len(lines)} synthetic cells in {rel(path)} (measured), {queries} queries in the equal cells.",
        output=f"{rel(path)}.",
        result=[f"{len(equal)} of {len(lines)} cells report A and B equal, {queries} queries."],
        note=("Good: every synthetic cell reports A and B equal." if not other
              else f"Bad: {len(other)} cell(s) do not report equal. First: {other[0]}"),
        table=(["arena side (m)", "rec period (s)", "queries"], [[m[1], m[2], m[3]] for m in equal],
               "Synthetic cells with A and B equal."),
        figure=(fig.name, "Synthetic cells with A and B equal, and the others. Why: any other cell voids "
                f"the cost comparison. Source: {rel(path.parent)}"))


def stage_g1(p: Paths) -> Stage:
    what = "Read the G1 verdict and chart the query cost against the arena side."
    why = "M3: the benchmark answers goal G1 (server cost stays small as arenas grow)."
    title = "G1 verdict (REAL data)"
    path, chart = _bench(p, "G1_verdict.json"), _bench(p, "fig_cost_vs_arena.png")
    absent = [rel(f) for f in (path, chart) if not f.is_file()]
    if absent:
        return skipped("g1", title, what, why, f"{', '.join(absent)} is absent", K)
    saved = json.loads(path.read_text())
    rows = [[name, line["verdict"]] for name, line in saved["lines"].items()]
    return Stage(
        "g1", title, what, why, kind=K,
        input=f"{saved['bench_csv']} (measured). Criteria: {saved['criteria_file']}.",
        output=f"{rel(path)} and the chart beside it. This stage writes no copy.",
        result=[f"G1: {saved['G1']}.", *(f"{n}: {v}." for n, v in rows)],
        note=(f"Good: G1 is {saved['G1']}." if saved["G1"] == "pass" else f"Bad: G1 is {saved['G1']}."),
        table=(["line", "verdict"], rows, "Verdict of each G1 line."),
        figure=(f"../{BENCH_DIR}/{chart.name}", "Query cost against arena size. Why: G1 asks that the cost "
                f"stays small as the arena grows. Source: {rel(chart.parent)}"))


def stage_smoke(p: Paths) -> Stage:
    what = "Check the SMK smoke runs of the qmap arm and read their collected items and query counts."
    why = "M3: a qmap run must produce items and map queries before any S2 run is planned."
    title = "SMK smoke check"
    log, runs = p.out / "check_SMK.log", p.results / "runs.csv"
    absent = [rel(f) for f in (log, runs) if not f.is_file()]
    if absent:
        return skipped("smoke", title, what, why, f"{', '.join(absent)} is absent", K)
    m = M2.SUMMARY.search(log.read_text())
    if m is None:
        return skipped("smoke", title, what, why, f"{rel(log)} has no SUMMARY line", K)
    n_runs, failed, problems = map(int, m.groups()[:3])
    rows = [r for r in analyze.read_runs(runs) if r[S.C.set] == SMK_SET]
    if not rows:
        return skipped("smoke", title, what, why, f"{rel(runs)} has no row of set {SMK_SET}", K)
    table = [[r[S.C.distribution], r[S.C.collected], r[S.C.n_queries] or "empty"] for r in rows]
    fig = p.out / "fig_stage_smoke.png"
    p.out.mkdir(parents=True, exist_ok=True)
    bar_figure([f"{r[S.C.distribution]} s{r[S.C.seed]}" for r in rows], [float(r[S.C.collected]) for r in rows],
               "Items collected", "SMK collected per distribution", fig, False)
    is_good = failed == 0 and all(r[S.C.n_queries] not in ("", "0") for r in rows)
    return Stage(
        "smoke", title, what, why, kind=K,
        input=f"{n_runs} SMK run folders checked in {rel(log)}, {len(rows)} rows of set {SMK_SET} in {rel(runs)} (real runs).",
        output=f"Log {rel(log)} and the rows of {rel(runs)}.",
        result=[f"{n_runs - failed} of {n_runs} runs passed the check, {problems} problems.",
                *(f"{r[S.C.distribution]}: collected {r[S.C.collected]}, n_queries {r[S.C.n_queries] or 'empty'}"
                  for r in rows)],
        note=("Good: every SMK run passes the check and made map queries." if is_good
              else "Bad: a SMK run fails the check or has no map query."),
        table=([S.C.distribution, S.C.collected, S.C.n_queries], table, "Collected items and map query count per run."),
        figure=(fig.name, "Items collected per SMK run. Why: a qmap run that collects nothing would "
                f"void every later set. Source: {rel(runs.parent)}"))


def _s0v2_facts(p: Paths) -> str:
    """The build the pairs ran on (manifest of one cpfa run) and the WARN lines of check_S0v2.log (M3 gate N6)."""
    facts = []
    root = PROJECT / "runs" / S0V2_SET   # real run folders sit in runs/, not in real/runs
    dirs = [d for d in run_io.find_run_dirs(root) if f"_{S.ARMS[1]}_" in d.name] if root.is_dir() else []
    if dirs:
        m = run_io.read_manifest(dirs[0])
        facts.append(f"Build: code_version {m[S.K.code_version]}, lib_sha {m[S.K.lib_sha]}.")
    log = p.out / "check_S0v2.log"
    if log.is_file():
        warns = [ln for ln in log.read_text().splitlines() if ln.startswith("WARN ")]
        facts += [f"Check log {rel(log)}: {len(warns)} WARN lines."] + warns
    return " ".join(facts)


def stage_s0v2(p: Paths) -> Stage:
    what = "Check that the switch-off arm still equals the vendor arm on the M3 build (set S0v2)."
    why = "M3 exit 6 (kill R2): the new build must not change the switch-off behavior."
    title = "Invariance of S0v2"
    path = p.results / S0V2_SET / "invariance.json"
    if not path.is_file():
        return skipped("s0v2", title, what, why, f"{rel(path)} is absent", K)
    saved = json.loads(path.read_text())
    by_dist = {d: [x for x in saved["pairs"] if x[S.K.distribution] == d] for d in S.DISTRIBUTIONS}
    rows = [[d, str(len(v)), str(sum(x["equal"] for x in v))] for d, v in by_dist.items()]
    fig = p.out / "fig_stage_s0v2.png"
    p.out.mkdir(parents=True, exist_ok=True)
    bar_figure(list(by_dist), [sum(x["equal"] for x in v) for v in by_dist.values()],
               "Equal pairs", "Vendor and cpfa pairs that are equal (S0v2)", fig, False)
    n_pass = saved["pairs_pass"]
    return Stage(
        "s0v2", title, what, why, kind=K,
        input=f"{saved['pairs_total']} vendor and cpfa pairs of set {S0V2_SET} (real runs). {_s0v2_facts(p)}",
        output=f"{rel(path)}.",
        result=[f"{n_pass} of {saved['pairs_total']} pairs equal."],
        note=("Good: every pair is equal." if n_pass == saved["pairs_total"]
              else "Bad: a pair differs (kill R2: no S3 run)."),
        table=([S.C.distribution, "pairs", "equal"], rows, "Pairs per distribution."),
        figure=(fig.name, "Equal vendor and cpfa pairs per distribution. Why: switch off must equal the "
                f"vendor build. Source: {rel(path.parent)}"))
