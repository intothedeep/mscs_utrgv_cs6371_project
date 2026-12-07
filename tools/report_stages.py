"""Stage readers of report.py for the M1 recover paths (D-039): invariance, headroom, benchmark.

Each reader shows saved outputs only and returns a skipped stage when they are absent.
The benchmark stage shows REAL data: its figure is the saved real chart, linked, never copied.
"""
from __future__ import annotations

import json

import invariance
import schema as S
from report_common import PROJECT, Paths, Stage, bar_figure, rel, skipped

__all__ = ["stage_invariance", "stage_headroom", "stage_cost"]

DETERMINISM_SET = "S0det"
INVARIANCE_SET, HEADROOM_SET = "S0", "S1"
BENCH_DIR = PROJECT / "results" / S.KIND_REAL / "bench"
BENCH_FILES = ("G1_verdict.json", "fig_cost_vs_arena.png")


def _determinism(p: Paths) -> str:
    """The line `invariance.py --determinism` prints for the two S0det runs, or why there is none."""
    folders = sorted(d for d in (p.runs / DETERMINISM_SET).glob(f"{S.MOCK_PREFIX}*") if d.is_dir())
    if len(folders) != 2:
        return f"no determinism pair: {len(folders)} runs under {rel(p.runs / DETERMINISM_SET)}"
    return invariance.determinism_line(*folders)[1]


def stage_invariance(p: Paths) -> Stage:
    what = "Check that the switch-off arm equals the vendor arm, and that one cell repeats exactly."
    why = "M2 exit 4 and 5 paths shown on mock first (D-039): the invariance check must run before a real run uses it."
    path = p.results / INVARIANCE_SET / f"invariance{p.suffix}.json"
    if not path.is_file():
        return skipped("invariance", "Invariance and determinism", what, why,
                       f"{rel(path)} is absent. Run invariance.py with --out {rel(path)}")
    saved = json.loads(path.read_text())
    pairs = saved["pairs"]
    by_dist = {d: [x for x in pairs if x[S.K.distribution] == d] for d in S.DISTRIBUTIONS}
    rows = [[d, str(len(v)), str(sum(x["equal"] for x in v))] for d, v in by_dist.items()]
    fig = p.out / f"fig_stage_invariance{p.suffix}.png"
    p.out.mkdir(parents=True, exist_ok=True)
    bar_figure(list(by_dist), [sum(x["equal"] for x in v) for v in by_dist.values()],
               "Equal pairs", "Vendor and cpfa pairs that are equal", fig, p.is_mock)
    line = _determinism(p)
    is_good = saved["pairs_pass"] == saved["pairs_total"] and line.startswith("PASS")
    return Stage(
        "invariance", "Invariance and determinism", what, why,
        input=f"{saved['pairs_total']} vendor and cpfa pairs of mock set {INVARIANCE_SET}, and the 2 runs of "
              f"{DETERMINISM_SET} (generated, mock).",
        output=f"{rel(path)}, with the sha of invariance.py and run_io.py.",
        result=[f"{saved['pairs_pass']} of {saved['pairs_total']} pairs equal on 2 builds.", line],
        note=("Good: every pair is equal and the repeated cell matches." if is_good
              else "Bad: a pair differs or the repeated cell does not match."),
        table=([S.C.distribution, "pairs", "equal"], rows, "Pairs per distribution."),
        figure=(fig.name, "Equal vendor and cpfa pairs per distribution. Why: switch off must equal the "
                f"vendor build. Source: {rel(path.parent)}"))


def stage_headroom(p: Paths) -> Stage:
    what = "Read the S1 headroom numbers: random share, search to travel ratio, noise per distribution."
    why = "M2 exit 6 path shown on mock first (D-039): the headroom mode must run before a real S1 runs it."
    path = p.results / HEADROOM_SET / f"headroom{p.suffix}.json"
    if not path.is_file():
        return skipped("headroom", "S1 headroom", what, why,
                       f"{rel(path)} is absent. Run analyze.py --headroom with the mock criteria file")
    saved = json.loads(path.read_text())
    dists = saved["distributions"]
    done = {d: r for d, r in dists.items() if r["is_complete"]}
    rows = [[d, f"{r['share_random_pooled']['value']:.3f}", f"{r['search_travel_ratio']['value']:.3f}",
             f"{r['sigma_collected']:.2f}"] for d, r in done.items()]
    fig = p.out / f"fig_stage_headroom{p.suffix}.png"
    p.out.mkdir(parents=True, exist_ok=True)
    bar_figure(list(done), [round(r["share_random_pooled"]["value"], 3) for r in done.values()],
               "Share of random departures", "Pooled random share per distribution", fig, p.is_mock)
    swarm = saved["table_8"]["swarm"]
    return Stage(
        "headroom", "S1 headroom", what, why,
        input=f"{sum(r['n_runs'] for r in dists.values())} cpfa runs of mock set {HEADROOM_SET} "
              f"(generated, mock). Criteria: {saved['criteria_file']}.",
        output=f"{rel(path)}, with the shas of the criteria file, analyze.py and its modules.",
        result=[f"{len(done)} of {len(dists)} distributions complete.", f"Swarm rule: {swarm['rule']}."],
        note=("Good: all distributions have a reading." if len(done) == len(dists)
              else "Bad: a distribution has fewer runs than the criteria file needs."),
        table=([S.C.distribution, "random share", "search/travel", "sigma (items)"], rows,
               "Readings per distribution (invented values)."),
        figure=(fig.name, "Pooled random share per distribution. Why: Table 8 reads this share first. "
                f"Source: {rel(path.parent)}"))


def stage_cost(p: Paths) -> Stage:
    what = "Chart query cost against arena size, from the saved real benchmark."
    why = "M3: the benchmark answers goal G1 (server cost stays small as arenas grow)."
    title = "Cost against arena size (REAL data)"
    absent = [f for f in BENCH_FILES if not (BENCH_DIR / f).is_file()]
    if absent:
        return skipped("cost_vs_arena", title, what, why,
                       f"saved real output absent under {rel(BENCH_DIR)}: {', '.join(absent)}", S.KIND_REAL)
    verdict = json.loads((BENCH_DIR / BENCH_FILES[0]).read_text())
    lines = verdict["lines"]
    rows = [[name, line["verdict"]] for name, line in lines.items()]
    figure = f"../../{S.KIND_REAL}/bench/{BENCH_FILES[1]}"   # linked from the page folder, never copied
    return Stage(
        "cost_vs_arena", title, what, why, kind=S.KIND_REAL,
        input=f"REAL data: {verdict['bench_csv']} (measured by the benchmark, not generated). "
              "No backend is needed, so MVP1 reads it as it is.",
        output=f"{rel(BENCH_DIR / BENCH_FILES[0])} and the chart beside it. This stage writes no copy.",
        result=[f"G1: {verdict['G1']}.", *(f"{n}: {v}." for n, v in rows)],
        note=f"Good: G1 is {verdict['G1']} on the saved real benchmark." if verdict["G1"] == "pass"
        else f"Bad: G1 is {verdict['G1']} on the saved real benchmark.",
        table=(["line", "verdict"], rows, "Verdict of each G1 line (REAL data)."),
        figure=(figure, "Query cost against arena size (REAL data). Why: G1 asks that the cost stays small "
                f"as the arena grows. Source: {rel(BENCH_DIR)}"))
