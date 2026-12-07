"""Stage readers of `report.py --phase mvp2` (M2-13, M2 exit 8). Every stage shows REAL saved outputs.

Inputs, all under results/real/: mvp2/gate_log.txt (items 1, 2 and 7), S0/invariance.json,
mvp2/check_S1.log, runs.csv, S1/headroom.json. A missing or unreadable input makes the stage
"skipped" with the reason, and the script goes on. No number is typed here: each is read from a file.
Gate log form (the main session writes it, as in results/mock/mvp1/gate_log.txt): a header line
`## item <n> (expected exit <k>)`, command lines that start with `$ `, one `exit=<code>` line per command,
and for item 7 one line `item 7 count: verdict_files=<n>`.
"""
from __future__ import annotations

import json
import re
from typing import Callable

import analyze
import schema as S
from report_common import Paths, Stage, bar_figure, rel, skipped

__all__ = ["stage_build", "stage_determinism", "stage_invariance", "stage_check", "stage_collect",
           "stage_headroom", "stage_s3_guard"]

K = S.KIND_REAL
ITEM_HEADER = re.compile(r"^## item (\d+) \(expected exit (\d+)\)", re.MULTILINE)
EXIT_LINE = re.compile(r"^exit=(-?\d+)\s*$", re.MULTILINE)
VERDICT_COUNT = re.compile(r"^item 7 count: verdict_files=(\d+)\s*$", re.MULTILINE)
SUMMARY = re.compile(r"SUMMARY runs=(\d+) failed=(\d+) problems=(\d+)(?: warnings=(\d+))?")
PASS1_LOG = "x_gate_log_pass1.txt"   # the first gate pass: item 2b holds the S0det runs themselves (N7)
PASS1_RUNS = re.compile(r"^## item 2b.*?^SUMMARY ran=(\d+) failed=(\d+)", re.MULTILINE | re.DOTALL)
# TASKS.md M2 exit 5: S0det 2 runs. S0 and S1 come from schema.SET_CELLS (cells x 3 distributions).
S0DET_RUNS = 2
GATE_ITEM = {"build": 1, "determinism": 2, "s3_guard": 7}
# D-044, D-045: the original-rule reading governs. headroom.json is the D-043 reading (M2-17 keeps it byte-equal).
GOVERNING_FILE = "headroom_prereg_rule.json"
SENSITIVITY_LABEL = "sensitivity (D-043, not governing)"


def _expected_rows() -> dict[str, int]:
    rows = {s: len(arms) * sum(len(r) for r in seeds.values()) for s, (arms, seeds) in S.SET_CELLS.items()
            if s in ("S0", "S1")}
    return {"S0det": S0DET_RUNS, **rows}


def _gate_item(p: Paths, item: int) -> tuple[str, int, list[int], list[str]] | str:
    """(text, expected exit, every exit code, command lines) of one gate-log item, or the reason it is absent."""
    log = p.out / "gate_log.txt"
    if not log.is_file():
        return f"{rel(log)} is absent"
    text = log.read_text()
    heads = list(ITEM_HEADER.finditer(text))
    for i, m in enumerate(heads):
        if int(m[1]) == item:
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            body = text[m.start():end]
            codes = [int(c) for c in EXIT_LINE.findall(body)]
            if not codes:
                return f"item {item} of {rel(log)} has no exit= line"
            cmds = [ln[2:] for ln in body.splitlines() if ln.startswith("$ ")]
            return body, int(m[2]), codes, cmds
    return f"{rel(log)} has no item {item}"


def _exit_figure(p: Paths, key: str, title: str, codes: list[int]) -> str:
    fig = p.out / f"fig_stage_{key}.png"
    p.out.mkdir(parents=True, exist_ok=True)
    bar_figure([f"command {i}" for i in range(1, len(codes) + 1)], [float(c) for c in codes],
               "Exit code (0 = success)", title, fig, False)
    return fig.name


def _log_counts(p: Paths, body: str, codes: list[int]) -> str:
    return f"{len(codes)} command(s), {len(body.splitlines())} log lines"


def _determinism_counts(p: Paths, body: str, codes: list[int]) -> str:
    """The 2 runs were made in pass 1 (item 2b). Item 2 of the pass-2 log only compares them (N7)."""
    pass1 = p.out / PASS1_LOG
    made = PASS1_RUNS.search(pass1.read_text()) if pass1.is_file() else None
    if made is None:
        return _log_counts(p, body, codes)
    return (f"{made[1]} S0det runs made in {PASS1_LOG} item 2b (ran={made[1]} failed={made[2]}), "
            f"compared by {len(codes)} command(s) here")


def _guard_counts(p: Paths, body: str, codes: list[int]) -> str:
    rows = p.results / "runs.csv"
    n_rows = len(analyze.read_runs(rows)) if rows.is_file() else None
    return (f"{n_rows if n_rows is not None else 'an unread number of'} real runs.csv rows with the mock "
            f"S3 criteria file, {len(codes)} command(s)")


def _gate_stage(p: Paths, key: str, title: str, what: str, why: str, item: int, good: str, bad: str,
                last_only: bool = False, counts: Callable[[Paths, str, list[int]], str] = _log_counts) -> Stage:
    """Stage that shows the exit codes of one gate-log item. `last_only` judges the last command alone."""
    got = _gate_item(p, item)
    if isinstance(got, str):
        return skipped(key, title, what, why, got, K)
    body, expected, codes, cmds = got
    judged = codes[-1:] if last_only else codes
    is_good = all(c == expected for c in judged)
    rows = [[c, str(n)] for c, n in zip(cmds or ["(no command line)"] * len(codes), codes)]
    fig = _exit_figure(p, key, title, codes)
    return Stage(
        key, title, what, why, kind=K,
        input=f"The saved gate log, item {item}: {counts(p, body, codes)} (real run, measured).",
        output=f"{rel(p.out / 'gate_log.txt')}, item {item}: {len(codes)} command(s).",
        result=[f"Exit codes {codes}. Expected {expected}."],
        note=good if is_good else bad,
        table=(["command", "exit"], rows, f"Commands of gate-log item {item} and their exit codes."),
        figure=(fig, f"Exit code of each command in item {item}. Why: the gate reads exit codes first. "
                f"Source: {rel(p.out)}"))


def stage_build(p: Paths) -> Stage:
    return _gate_stage(
        p, "build", "Build of our code",
        "Build build_ours/ from src/ with the baseline configure command.",
        "M2 exit 1: no real run can start before our build works.", GATE_ITEM["build"],
        "Good: the build exits 0.", "Bad: the build exits nonzero.")


def stage_determinism(p: Paths) -> Stage:
    return _gate_stage(
        p, "determinism", "Determinism of S0det",
        "Run one vendor cell twice and compare the two runs.",
        "M2 exit 2 (kill R1): a paired design needs a run that repeats exactly.", GATE_ITEM["determinism"],
        "Good: the 2 runs match (exit 0).", "Bad: the 2 runs differ or a command failed (kill R1).",
        last_only=True, counts=_determinism_counts)


def stage_invariance(p: Paths) -> Stage:
    what = "Check that the switch-off arm cpfa equals the vendor arm on set S0."
    why = "M2 exit 3 (kill R2): every later gain is measured against this equality."
    title = "Invariance of S0"
    path = p.results / "S0" / "invariance.json"
    if not path.is_file():
        return skipped("invariance", title, what, why, f"{rel(path)} is absent", K)
    saved = json.loads(path.read_text())
    by_dist = {d: [x for x in saved["pairs"] if x[S.K.distribution] == d] for d in S.DISTRIBUTIONS}
    rows = [[d, str(len(v)), str(sum(x["equal"] for x in v))] for d, v in by_dist.items()]
    fig = p.out / "fig_stage_invariance.png"
    p.out.mkdir(parents=True, exist_ok=True)
    bar_figure(list(by_dist), [sum(x["equal"] for x in v) for v in by_dist.values()],
               "Equal pairs", "Vendor and cpfa pairs that are equal", fig, False)
    n_pass = saved.get("pairs_pass", saved["pairs_equal"])   # a file from before D-044 has no build check
    is_good = n_pass == saved["pairs_total"]
    return Stage(
        "invariance", title, what, why, kind=K,
        input=f"{saved['pairs_total']} vendor and cpfa pairs of set S0 (real runs).",
        output=f"{rel(path)}.",
        result=[f"{n_pass} of {saved['pairs_total']} pairs equal."],
        note=("Good: every pair is equal." if is_good else "Bad: a pair differs (kill R2: no S3 run)."),
        table=([S.C.distribution, "pairs", "equal"], rows, "Pairs per distribution."),
        figure=(fig.name, f"Equal vendor and cpfa pairs per distribution. Why: switch off must equal the "
                f"vendor build. Source: {rel(path.parent)}"))


def stage_check(p: Paths) -> Stage:
    what = "Check every S1 run folder against the schema."
    why = "M2 exit 4: the headroom reading trusts only checked runs."
    title = "S1 run check"
    log = p.out / "check_S1.log"
    if not log.is_file():
        return skipped("check", title, what, why, f"{rel(log)} is absent", K)
    text = log.read_text()
    m = SUMMARY.search(text)
    if m is None:
        return skipped("check", title, what, why, f"{rel(log)} has no SUMMARY line", K)
    runs, failed, problems = map(int, m.groups()[:3])
    warns = [ln for ln in text.splitlines() if ln.startswith("WARN")]
    fig = p.out / "fig_stage_check.png"
    p.out.mkdir(parents=True, exist_ok=True)
    bar_figure(["passed", "failed"], [runs - failed, failed], "Runs", "S1 run check result", fig, False)
    fails = [ln for ln in text.splitlines() if ln.startswith("FAIL")][:5]
    return Stage(
        "check", title, what, why, kind=K,
        input=f"{runs} run folders of set S1 (real runs).", output=f"Log {rel(log)}.",
        result=[f"{runs - failed} of {runs} runs passed, {problems} problems, {len(warns)} warnings.",
                *[ln.removeprefix("WARN ") for ln in warns]],
        note=(("Good: no run breaks the schema." if problems == 0 else f"Bad: {failed} runs fail.")
              + (f" {len(warns)} WARN line(s) stay: a delivery in the final step, inside the bound (D-043)."
                 if warns else "")),
        table=(["log line"], [[ln] for ln in (fails + warns or ["no FAIL or WARN line"])],
               "FAIL lines (first 5), then every WARN line."),
        figure=(fig.name, f"Runs that passed and failed the check. Why: the analysis trusts only checked "
                f"runs. Source: {rel(log.parent)}"))


def stage_collect(p: Paths) -> Stage:
    what = "Collect one runs.csv row per real run."
    why = "M2 exit 5: runs.csv is the single source of every number in this report."
    title = "Collect runs.csv"
    path = p.results / "runs.csv"
    if not path.is_file():
        return skipped("collect", title, what, why, f"{rel(path)} does not exist", K)
    rows = analyze.read_runs(path)
    header = tuple(rows[0]) if rows else ()
    counts: dict[str, int] = {}
    for r in rows:
        counts[r[S.C.set]] = counts.get(r[S.C.set], 0) + 1
    want = _expected_rows()
    table_rows = [[s, str(counts.get(s, 0)), str(n)] for s, n in want.items()]
    n_mock = sum(r[S.C.mock] != "0" for r in rows)
    is_good = header == S.RUNS_COLUMNS and all(r[1] == r[2] for r in table_rows) and n_mock == 0
    fig = p.out / "fig_stage_collect.png"
    p.out.mkdir(parents=True, exist_ok=True)
    bar_figure(list(want), [counts.get(s, 0) for s in want], "Rows", "Rows per set", fig, False)
    return Stage(
        "collect", title, what, why, kind=K,
        input=f"{len(rows)} run rows read from run folders (real runs).",
        output=f"{rel(path)}, {len(rows)} rows, {len(header)} columns.",
        result=[f"{len(rows)} rows, {n_mock} with mock not 0. The header "
                f"{'equals' if header == S.RUNS_COLUMNS else 'differs from'} schema.RUNS_COLUMNS."],
        note=("Good: the header, the row counts and the mock flag all match." if is_good
              else "Bad: the header, a row count or the mock flag differs."),
        table=([S.C.set, "rows", "expected"], table_rows, "Rows per set against the M2 exit 5 count."),
        figure=(fig.name, f"Rows per set. Why: a missing run would break the headroom reading. "
                f"Source: {rel(path.parent)}"))


def _cell(value: dict | None, key: str, spec: str) -> str:
    return format(value[key], spec) if value else "n/a"


def _reading_rows(dists: dict) -> list[list[str]]:
    """One table row per complete distribution of a headroom file."""
    rows = []
    for d, r in dists.items():
        if not r["is_complete"]:
            continue
        clustering = r["pickup_clustering"]
        near = clustering[S.C.pickup_near_share_1m] if clustering["available"] else None
        rows.append([d, f"{r['share_random_pooled']['value']:.5f}", f"{r['search_travel_ratio']['value']:.3f}",
                     f"{r['sigma_collected']:.2f}", f"{r['late_phase']['mean_mid_minus_late']:+.2f}",
                     _cell(near, "mean", ".3f")])
    return rows


def stage_headroom(p: Paths) -> Stage:
    what = "Read the S1 headroom numbers and the report-only diagnostics per distribution."
    why = "M2 exit 6: Table 8 reads these numbers to decide what round 2 builds."
    title = "S1 headroom"
    path = p.results / "S1" / "headroom.json"
    rule_path = p.results / "S1" / GOVERNING_FILE
    absent = [rel(f) for f in (rule_path, path) if not f.is_file()]
    if absent:
        return skipped("headroom", title, what, why, f"{', '.join(absent)} is absent", K)
    gov, sens = json.loads(rule_path.read_text()), json.loads(path.read_text())
    gov_dists, sens_dists = gov["distributions"], sens["distributions"]
    done = {d: r for d, r in gov_dists.items() if r["is_complete"]}
    gaps = [f"{d}: {r['n_runs']} complete runs, {r['why']}" for d, r in gov_dists.items() if not r["is_complete"]]
    fig = p.out / "fig_stage_headroom.png"
    p.out.mkdir(parents=True, exist_ok=True)
    bar_figure(list(done), [round(r["search_travel_ratio"]["value"], 3) for r in done.values()],
               "Search time / travel time", "Search to travel ratio (primary metric, governing reading)",
               fig, False)
    gov_swarm, sens_swarm = gov["table_8"]["swarm"], sens["table_8"]["swarm"]
    actions = [f"{d}: {a['action']}" for d, rr in sens["table_8"]["per_distribution"].items()
               for a in (rr["share_random_row"], rr["search_travel_row"]) if a]
    header = [S.C.distribution, "random share", "search/travel", "sigma (items)",
              "mid minus late (items)", "pickup near share 1 m"]
    sens_sigma = {d: f"{r['sigma_collected']:.2f}" for d, r in sens_dists.items() if r["is_complete"]}
    sens_rows = _reading_rows(sens_dists)
    is_good = len(done) == len(gov_dists)
    return Stage(
        "headroom", title, what, why, kind=K,
        input=f"{sum(r['n_runs'] for r in gov_dists.values())} cpfa runs of set S1 (real runs). "
              f"Criteria: {gov['criteria_file']}.",
        output=f"{rel(rule_path)} (governing), {rel(path)} ({SENSITIVITY_LABEL}), "
               "with the shas of the criteria file and the analysis modules.",
        result=[f"GOVERNING reading (original check rule, D-044, D-045), {rel(rule_path)}: "
                f"{len(done)} of {len(gov_dists)} distributions complete.", *gaps,
                f"Swarm rule: {gov_swarm['rule']} ({gov_swarm['action']}).",
                f"{SENSITIVITY_LABEL}, {rel(path)}: {sum(r['is_complete'] for r in sens_dists.values())} of "
                f"{len(sens_dists)} distributions complete, powerlaw sigma {sens_sigma.get('powerlaw', 'n/a')}, "
                f"swarm rule {sens_swarm['rule']}.", *[f"{SENSITIVITY_LABEL}: {a}" for a in actions]],
        note=("Good: all distributions have a governing reading." if is_good
              else f"Bad: {len(gov_dists) - len(done)} distribution(s) incomplete under the governing rule, "
                   f"swarm rule {gov_swarm['rule']}. The D-043 reading below is a sensitivity, not governing."),
        table=(header, _reading_rows(gov_dists) + [[f"{SENSITIVITY_LABEL}: {r[0]}", *r[1:]] for r in sens_rows],
               "Governing readings first (incomplete distributions have none). Then the D-043 reading, "
               "labelled as a sensitivity. Search/travel is the primary metric. Random share has 5 digits. "
               "The last 2 columns are report-only diagnostics."),
        figure=(fig.name, "Search to travel ratio per complete distribution, governing reading, the "
                "pre-registered primary metric. Why: Table 8 reads it first. "
                f"Source: {rel(path.parent)}"))


def stage_s3_guard(p: Paths) -> Stage:
    what = "Run the S3 analysis with mock criteria on real rows. It must refuse and write no verdict."
    why = "M2 exit 7 (D-041): no S3 verdict may exist before S3 data exists."
    title = "S3 guard"
    got = _gate_item(p, GATE_ITEM["s3_guard"])
    if isinstance(got, str):
        return skipped("s3_guard", title, what, why, got, K)
    text, _, codes, cmds = got
    count = VERDICT_COUNT.search(text)
    if count is None:
        return skipped("s3_guard", title, what, why,
                       f"item 7 of {rel(p.out / 'gate_log.txt')} has no 'item 7 count: verdict_files=<n>' line", K)
    n_verdict = int(count[1])
    refused = codes[-1] != 0
    fig = p.out / "fig_stage_s3_guard.png"
    p.out.mkdir(parents=True, exist_ok=True)
    bar_figure([*(f"exit of command {i}" for i in range(1, len(codes) + 1)), "verdict files (count)"],
               [float(c) for c in codes] + [float(n_verdict)], "Exit code, or file count", title, fig, False)
    rows = [[c, str(n)] for c, n in zip(cmds or ["(no command line)"] * len(codes), codes)]
    rows.append(["verdict*.json files under results/real/", str(n_verdict)])
    return Stage(
        "s3_guard", title, what, why, kind=K,
        input=f"The saved gate log, item 7: {_guard_counts(p, text, codes)} (real run, measured).",
        output=f"{rel(p.out / 'gate_log.txt')}, item 7.",
        result=[f"Exit {codes[-1]} ({'refused' if refused else 'accepted'}). {n_verdict} verdict files."],
        note=("Good: the analysis refused and no verdict file exists." if refused and n_verdict == 0
              else "Bad: the analysis exited 0 or a verdict file exists."),
        table=(["check", "value"], rows, "Exit code of the S3 call and the verdict file count."),
        figure=(fig.name, "Exit codes of item 7 and, in the last bar, the verdict file count. Why: both must show a refusal. "
                f"Source: {rel(p.out)}"))
