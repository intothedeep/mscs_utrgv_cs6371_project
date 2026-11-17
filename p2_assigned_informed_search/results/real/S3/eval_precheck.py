"""No-verdict checks of an evaluation set, before any mean, interval or sigma (prereg/S3_eval.json no_verdict_states).

Usage: eval_precheck.py --set S3|S4
Reads saved outputs only: results/real/runs.csv, runs/<set>/<run>/manifest.json and check_result.json,
the criteria file and the frozen files. Writes results/real/<set>/precheck.json. Exit 1 on any state.
Kept run = latest complete run of a cell whose check result passes (kept_run). A cell with no kept run is a
missing cell for analyze.py, not a state here.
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

NEST_XML_S3 = 0.25                      # S3 file states it in text only; S4 file has nest_radius.xml_value
CHECK_WARN_KEY = "check_warn_counts_as_pass"
INPUT_FILES = ("prereg/frozen_qmap.json", "prereg/params_qmap_frozen.json", "results/real/S2/S2_verdict.json",
               "prereg/step2_screen.json")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text())


def expected_attributes() -> dict[str, dict[str, str]]:
    """Exact cpfa_attributes per arm: the 8 xml10 rates plus the arm keys, as strings."""
    rates = read_json(PROJECT / "prereg/step2_screen.json")["arms"]["xml10_rates_all_arms"]
    frozen = {k: str(v) for k, v in read_json(PROJECT / "prereg/params_qmap_frozen.json").items()}
    return {"cpfa": {**rates, "InformedSearch": "0"}, "qmap": {**rates, "InformedSearch": "1", **frozen}}


def check_sha(manifests: dict[str, dict], crit_sha: str) -> list[str]:
    return [f"{run}: prereg_sha {m['prereg_sha']!r}" for run, m in manifests.items() if m["prereg_sha"] != crit_sha]


def check_build(kept: dict, manifests: dict[str, dict], crit: dict) -> list[str]:
    version = crit["arms"]["frozen"]["code_version"]
    commits = {r[S.C.code_commit] for r in kept.values()} | {m["git_commit"] for m in manifests.values()}
    libs = {tuple(m["lib_sha"][k] for k in S.LIB_SHA_KEYS) for m in manifests.values()}
    out = []
    if len(commits) > 1:
        out.append(f"more than one code_commit: {sorted(commits)}")
    out += [f"{run}: git_dirty 1" for run, m in manifests.items() if m["git_dirty"] != 0]
    out += [f"{run}: code_version {m['code_version']!r}" for run, m in manifests.items()
            if m["code_version"] != version]
    if len(libs) > 1:
        out.append(f"more than one lib_sha tuple {S.LIB_SHA_KEYS}: {sorted(libs)}")
    return out


def check_layout(kept: dict, manifests: dict[str, dict], crit: dict) -> list[str]:
    con = crit["primary_contrast"]
    out = []
    for run, m in manifests.items():
        if not m["layout_sha"]:
            out.append(f"{run}: layout_sha empty")
    for (arm, d, s), row in sorted(kept.items()):
        other = kept.get((con["treatment_arm"], d, s))
        if arm != con["control_arm"] or other is None:
            continue
        a, b = manifests[row[S.C.run_id]]["layout_sha"], manifests[other[S.C.run_id]]["layout_sha"]
        if a != b:
            out.append(f"{d} seed {s}: layout_sha {a!r} (cpfa) vs {b!r} (qmap)")
    return out


def check_nest(manifests: dict[str, dict], expected_xml: float) -> list[str]:
    return [f"{run}: nest_radius_xml {m['nest_radius_xml']!r}" for run, m in manifests.items()
            if m["nest_radius_xml"] != expected_xml]


def check_attributes(kept: dict, manifests: dict[str, dict]) -> list[str]:
    want = expected_attributes()
    out = []
    for (arm, d, s), row in sorted(kept.items()):
        run = row[S.C.run_id]
        if arm not in want:
            out.append(f"{run}: arm {arm!r} is not in the criteria arms")
        elif manifests[run]["params"]["cpfa_attributes"] != want[arm]:
            out.append(f"{run}: cpfa_attributes {manifests[run]['params']['cpfa_attributes']} != {want[arm]}")
    return out


def check_frozen() -> list[str]:
    params = {k: str(v) for k, v in read_json(PROJECT / "prereg/params_qmap_frozen.json").items()}
    attrs = {k: str(v) for k, v in read_json(PROJECT / "prereg/frozen_qmap.json")["attributes"].items()
             if k != "InformedSearch"}
    levels = {k: str(v) for k, v in read_json(PROJECT / "results/real/S2/S2_verdict.json")["frozen_config"]["levels"].items()}
    return [f"{name}: {other} != params_qmap_frozen {params}"
            for name, other in (("frozen_qmap.json attributes", attrs), ("S2_verdict.json frozen_config.levels", levels))
            if other != params]


def run(set_name: str) -> int:
    criteria = PROJECT / "prereg" / f"{set_name}_eval.json"
    crit = read_json(criteria)
    if crit[S.C.set] != set_name:
        print(f"refused: criteria file set {crit[S.C.set]} differs from --set {set_name}")
        return 1
    runs_csv = PROJECT / "results/real/runs.csv"
    try:
        rows, notes, _ = check_result.usable_rows(read_runs(runs_csv), set_name, PROJECT / "runs",
                                                  bool(crit.get(CHECK_WARN_KEY, False)))
    except (ValueError, OSError) as err:
        print(f"refused: {err}")
        return 1
    kept, pick_notes = pick_cells(rows, crit, set_name)
    # A key is a cell, but the layout and attribute checks need one row per run folder.
    manifests = {r[S.C.run_id]: read_json(PROJECT / "runs" / set_name / r[S.C.run_id] / S.FILE_MANIFEST)
                 for r in kept.values()}
    expected_xml = crit.get("nest_radius", {}).get("xml_value", NEST_XML_S3)
    # Order of no_verdict_states. Frozen files are read after the manifest checks: they do not depend on runs.
    states = {
        "sha_mismatch": check_sha(manifests, sha256_of(criteria)),
        "build_mismatch": check_build(kept, manifests, crit),
        "layout_mismatch": check_layout(kept, manifests, crit),
        "nest_mismatch": check_nest(manifests, expected_xml),
        "attribute_mismatch": check_attributes(kept, manifests),
        "frozen_mismatch": check_frozen(),
    }
    if not kept:
        states["no_kept_runs"] = [f"no kept run of set {set_name} in {rel(runs_csv)}"]
    other_set = {"S3": "S4", "S4": "S3"}[set_name]
    libs = lambda rs: {(r[S.C.lib_sha_controller], r[S.C.lib_sha_loop]) for r in rs}  # noqa: E731
    other_rows = [r for r in read_runs(runs_csv) if r[S.C.set] == other_set]
    fired = [k for k, v in states.items() if v]
    out = {
        "set": set_name, "set_state": "no_verdict" if fired else "checked", "states_fired": fired,
        "states": states, "n_kept_runs": len(kept), "superseded_and_failed": notes + pick_notes,
        "input_sha256": {rel(criteria): sha256_of(criteria),
                         **{f: sha256_of(PROJECT / f) for f in INPUT_FILES}},
        "runs_csv": rel(runs_csv), "runs_csv_sha256": sha256_of(runs_csv),
        "nest_radius_eff_seen": sorted({r[S.C.nest_radius_eff] for r in kept.values()}),
        "lib_sha_differs_from_other_set": {other_set: bool(other_rows) and libs(other_rows) != libs(kept.values())},
    }
    folder = PROJECT / "results/real" / set_name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "precheck.json").write_text(json.dumps(out, indent=2) + "\n")
    for name, found in states.items():
        print(f"{name}: {'FIRED ' + str(len(found)) + ', first: ' + found[0] if found else 'clear'}")
    print(f"SET_STATE {out['set_state']} kept={len(kept)} out={rel(folder / 'precheck.json')}")
    return 1 if fired else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--set", required=True, choices=("S3", "S4"))
    return run(ap.parse_args(argv).set)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
