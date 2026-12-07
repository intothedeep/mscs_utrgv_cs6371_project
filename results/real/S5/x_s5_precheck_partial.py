"""No-verdict checks of set S5, before any mean, interval or sigma (prereg/S5_ablation.json no_verdict_states).

Usage: s5_precheck.py [--set S5]
Reads saved outputs only: results/real/runs.csv, runs/S5/<run>/manifest.json and check_result.json,
the criteria file and prereg/step2_screen.json. Writes results/real/S5/precheck.json. Exit 1 on any state.
Kept run = latest complete run of a cell whose check result passes (WARN counts as pass, criteria file).
A cell with no kept run is a missing cell for completeness_rule, never a state. Counts, seed ranges,
duplicates and missing cells are written to a report-only block that never changes set_state.
The primary metric is never read here. The nomap state reads share_map and share_random only.
Model: results/real/S3/eval_precheck.py (same CLI shape, output keys and exit codes).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "tools"))

import check_result  # noqa: E402
import schema as S  # noqa: E402
from analyze_io import pick_cells, read_runs, rel, sha256_of  # noqa: E402

__all__ = ["main"]

CRITERIA_OF_SET = {"S5": "S5_ablation.json"}
NEST_XML_S5 = 0.25                      # no_verdict_states.nest_mismatch states it in text only
CHECK_WARN_KEY = "check_warn_counts_as_pass"
NOMAP_ARM = "qmap-nomap"
RATES_FILE = "prereg/step2_screen.json"
# arms.cpfa_attributes_exact, typed as literals so a wrong params file cannot pass by itself.
# The 8 xml10 rates come from RATES_FILE, as in the S3 precheck.
FROZEN = {"SwitchWithin": "1000", "RHalo": "0.6", "QMap": "0.5", "TRes": "60"}
ARM_KEYS = {
    "cpfa": {"InformedSearch": "0"},
    "qmap": {"InformedSearch": "1", **FROZEN},
    "qmap-q0": {"InformedSearch": "1", **FROZEN, "QMap": "0"},
    "qmap-q1": {"InformedSearch": "1", **FROZEN, "QMap": "1.0"},
    "qmap-nomap": {"InformedSearch": "1", **FROZEN, "MapTarget": "0"},
}
Cells = dict[tuple[str, str, int], dict[str, str]]


def read_json(path: Path) -> Any:
    return json.loads(path.read_text())


def expected_attributes() -> dict[str, dict[str, str]]:
    """Exact cpfa_attributes per arm: the 8 xml10 rates plus the arm keys, as strings."""
    rates = read_json(PROJECT / RATES_FILE)["arms"]["xml10_rates_all_arms"]
    return {arm: {**rates, **keys} for arm, keys in ARM_KEYS.items()}


def check_sha(manifests: dict[str, dict], crit_sha: str) -> list[str]:
    """A null prereg_sha differs from any sha256, so it counts as a mismatch."""
    return [f"{run}: prereg_sha {m['prereg_sha']!r}" for run, m in manifests.items() if m["prereg_sha"] != crit_sha]


def check_build(kept: Cells, manifests: dict[str, dict], crit: dict) -> list[str]:
    version = crit["arms"]["code_version"]
    commits = {r[S.C.code_commit] for r in kept.values()} | {m["git_commit"] for m in manifests.values()}
    libs = {tuple(m["lib_sha"][k] for k in S.LIB_SHA_KEYS) for m in manifests.values()}
    out = []
    if len(commits) > 1:
        out.append(f"more than one code_commit: {sorted(commits)}")
    out += [f"{run}: git_dirty {m['git_dirty']}" for run, m in manifests.items() if m["git_dirty"] != 0]
    out += [f"{run}: code_version {m['code_version']!r}" for run, m in manifests.items()
            if m["code_version"] != version]
    if len(libs) > 1:
        out.append(f"more than one lib_sha tuple {S.LIB_SHA_KEYS}: {sorted(libs, key=str)}")
    return out


def check_layout(kept: Cells, manifests: dict[str, dict]) -> list[str]:
    """Every arm of one (distribution, seed) must carry the same, non-empty layout_sha."""
    out = [f"{run}: layout_sha empty" for run, m in manifests.items() if not m["layout_sha"]]
    by_pair: dict[tuple[str, int], dict[str, str]] = {}
    for (arm, d, s), row in kept.items():
        by_pair.setdefault((d, s), {})[arm] = manifests[row[S.C.run_id]]["layout_sha"]
    for (d, s), shas in sorted(by_pair.items()):
        if len(set(shas.values())) > 1:
            out.append(f"{d} seed {s}: layout_sha differs between arms {dict(sorted(shas.items()))}")
    return out


def check_nest(manifests: dict[str, dict]) -> list[str]:
    return [f"{run}: nest_radius_xml {m['nest_radius_xml']!r}" for run, m in manifests.items()
            if m["nest_radius_xml"] != NEST_XML_S5]


def check_attributes(kept: Cells, manifests: dict[str, dict]) -> list[str]:
    """Any extra, missing or different key. MapTarget on any arm but qmap-nomap is an extra key."""
    want = expected_attributes()
    out = []
    for (arm, _, _), row in sorted(kept.items()):
        run = row[S.C.run_id]
        got = manifests[run]["params"]["cpfa_attributes"]
        if arm not in want:
            out.append(f"{run}: arm {arm!r} is not in the criteria arms")
        elif got != want[arm]:
            out.append(f"{run}: cpfa_attributes {got} != {want[arm]}")
    return out


def check_nomap(kept: Cells) -> list[str]:
    """share_map > 0 or share_random = 0 on a kept qmap-nomap run. Empty shares are refused by the caller."""
    out = []
    for (arm, _, _), row in sorted(kept.items()):
        if arm != NOMAP_ARM:
            continue
        share_map, share_random = float(row[S.C.share_map]), float(row[S.C.share_random])
        if share_map > 0 or share_random == 0:
            out.append(f"{row[S.C.run_id]}: share_map {share_map}, share_random {share_random}")
    return out


def empty_nomap_shares(kept: Cells) -> list[str]:
    return [row[S.C.run_id] for (arm, _, _), row in sorted(kept.items())
            if arm == NOMAP_ARM and "" in (row[S.C.share_map], row[S.C.share_random])]


def completeness_report(kept: Cells, crit: dict, runs_root: Path) -> dict[str, Any]:
    """Report-only (completeness_rule): never a state, never changes set_state."""
    arms, seeds = crit["arms"]["list"], crit["seeds"]
    ranges = {d: range(seeds[d]["first"], seeds[d]["last"] + 1) for d in S.DISTRIBUTIONS}
    per_cell, missing = {}, {}
    for arm in arms:
        for d in S.DISTRIBUTIONS:
            found = {s for (a, dd, s) in kept if a == arm and dd == d and s in ranges[d]}
            per_cell[f"{arm}|{d}"] = {"kept": len(found), "expected": seeds[d]["N"]}
            gone = [s for s in ranges[d] if s not in found]
            if gone:
                missing[f"{arm}|{d}"] = gone
    out_of_range = sorted(f"{a}|{d}|{s}" for (a, d, s) in kept if d not in ranges or s not in ranges[d])
    stray_arms = sorted({a for (a, _, _) in kept if a not in arms})
    folder = runs_root / crit[S.C.set]
    renamed = sorted(p.name for p in folder.iterdir() if p.name.startswith("x_")) if folder.is_dir() else []
    return {"n_kept_expected": crit["n_runs"], "n_kept_in_range": sum(c["kept"] for c in per_cell.values()),
            "per_arm_distribution": per_cell, "missing_cells": missing,
            "out_of_range_seeds": out_of_range, "stray_arms": stray_arms,
            "renamed_x_folders": renamed}


def run(set_name: str) -> int:
    criteria = PROJECT / "prereg" / CRITERIA_OF_SET[set_name]
    crit = read_json(criteria)
    if crit[S.C.set] != set_name:
        print(f"refused: criteria file set {crit[S.C.set]} differs from --set {set_name}")
        return 1
    runs_csv, runs_root = PROJECT / "results/real/runs.csv", PROJECT / "runs"
    try:
        rows, notes, check_summary = check_result.usable_rows(read_runs(runs_csv), set_name, runs_root,
                                                              bool(crit.get(CHECK_WARN_KEY, False)))
    except (ValueError, OSError) as err:
        print(f"refused: {err}")
        return 1
    kept, pick_notes = pick_cells(rows, crit, set_name)
    try:
        manifests = {r[S.C.run_id]: read_json(runs_root / set_name / r[S.C.run_id] / S.FILE_MANIFEST)
                     for r in kept.values()}
    except (ValueError, OSError) as err:
        print(f"refused: a kept run has no readable manifest: {err}")
        return 1
    empty = empty_nomap_shares(kept)
    if empty:
        print(f"refused: {len(empty)} kept {NOMAP_ARM} runs have an empty share_map or share_random, "
              f"first {empty[0]}")
        return 1
    # Order of no_verdict_states in the criteria file.
    states = {
        "sha_mismatch": check_sha(manifests, sha256_of(criteria)),
        "build_mismatch": check_build(kept, manifests, crit),
        "layout_mismatch": check_layout(kept, manifests),
        "nest_mismatch": check_nest(manifests),
        "attribute_mismatch": check_attributes(kept, manifests),
        "nomap_not_engaged": check_nomap(kept),
    }
    if not kept:
        states["no_kept_runs"] = [f"no kept run of set {set_name} in {rel(runs_csv)}"]
    fired = [k for k, v in states.items() if v]
    out = {
        "set": set_name, "set_state": "no_verdict" if fired else "checked", "states_fired": fired,
        "states": states, "n_kept_runs": len(kept), "superseded_and_failed": notes + pick_notes,
        "check_result_summary": check_summary,
        "completeness_report_only": completeness_report(kept, crit, runs_root),
        "input_sha256": {rel(criteria): sha256_of(criteria), RATES_FILE: sha256_of(PROJECT / RATES_FILE)},
        "code_file": rel(Path(__file__)), "code_sha256": sha256_of(Path(__file__)),
        "runs_csv": rel(runs_csv), "runs_csv_sha256": sha256_of(runs_csv),
        "nest_radius_eff_seen": sorted({r[S.C.nest_radius_eff] for r in kept.values()}),
    }
    folder = PROJECT / "results/real" / set_name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "precheck.json").write_text(json.dumps(out, indent=2) + "\n")
    for name, found in states.items():
        print(f"{name}: {'FIRED ' + str(len(found)) + ', first: ' + found[0] if found else 'clear'}")
    report = out["completeness_report_only"]
    print(f"report-only: kept in range {report['n_kept_in_range']} of {report['n_kept_expected']}, "
          f"cells with missing seeds {len(report['missing_cells'])}, out-of-range {len(report['out_of_range_seeds'])}, "
          f"stray arms {len(report['stray_arms'])}, x_ folders {len(report['renamed_x_folders'])}")
    print(f"SET_STATE {out['set_state']} kept={len(kept)} out={rel(folder / 'precheck.json')}")
    return 1 if fired else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--set", default="S5", choices=tuple(CRITERIA_OF_SET))
    return run(ap.parse_args(argv).set)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
