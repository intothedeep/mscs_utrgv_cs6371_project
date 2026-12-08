"""No-verdict checks of set S5, before any mean, interval or sigma (prereg/S5_ablation.json no_verdict_states).

Usage: s5_precheck.py               reads saved outputs, writes results/real/S5/precheck.json
       s5_precheck.py --selfcheck   synthetic in-memory runs, reads only prereg files, writes nothing
Inputs: results/real/runs.csv (set S5), runs/S5/<run>/manifest.json and check_result.json, the criteria file,
prereg/step2_screen.json (the 8 xml10 rates). Kept run = latest complete run of a cell whose check result passes
(WARN counts as pass, criteria file). The same path as tools/analyze_s5.py: usable_rows, then pick_cells, no arm filter.
All six states are evaluated and listed in prereg order. Any fired state: set_state no_verdict, exit 1.
The first action writes precheck.json with set_state refused. A refusal (unreadable input, no kept run), a crash
or a timeout leaves that value, so an older "checked" file never survives a new run. tools/analyze_s5.py proceeds only on set_state "checked".
The primary metric (collected) is never read here. nomap_not_engaged reads share_map and share_random only.
Model: results/real/S3/eval_precheck.py.
"""
from __future__ import annotations

import argparse
import copy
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

SET_NAME = "S5"
CRITERIA = PROJECT / "prereg" / "S5_ablation.json"
RATES_FILE = PROJECT / "prereg" / "step2_screen.json"
RUNS_CSV, RUNS_ROOT = PROJECT / "results/real/runs.csv", PROJECT / "runs"
OUT_DIR = PROJECT / "results/real" / SET_NAME
CHECK_LOG = OUT_DIR / "check_S5.log"          # provenance only, never a state
CHECKED, NO_VERDICT, REFUSED = "checked", "no_verdict", "refused"
NEST_XML_S5 = 0.25                            # no_verdict_states.nest_mismatch, text only in the criteria file
NOMAP_ARM = "qmap-nomap"
# arms.cpfa_attributes_exact as literals, so a wrong params file cannot pass by itself. --selfcheck compares
# them with str() of each arms.params_files JSON, the form make_runs.py writes into run.argos.
FROZEN = {"SwitchWithin": "1000", "RHalo": "0.6", "QMap": "0.5", "TRes": "60"}
ARM_KEYS = {
    "cpfa": {"InformedSearch": "0"},
    "qmap": {"InformedSearch": "1", **FROZEN},
    "qmap-q0": {"InformedSearch": "1", **FROZEN, "QMap": "0"},
    "qmap-q1": {"InformedSearch": "1", **FROZEN, "QMap": "1.0"},
    "qmap-nomap": {"InformedSearch": "1", **FROZEN, "MapTarget": "0"},
}
Cells = dict[tuple[str, str, int], dict[str, str]]
Manifests = dict[str, dict[str, Any]]


def read_json(path: Path) -> Any:
    return json.loads(path.read_text())


def expected_attributes(rates: dict[str, str]) -> dict[str, dict[str, str]]:
    """Exact cpfa_attributes per arm: the 8 xml10 rates plus the arm keys, as strings."""
    return {arm: {**rates, **keys} for arm, keys in ARM_KEYS.items()}


# ---- pure checks, one per state ------------------------------------------------------

def check_sha(manifests: Manifests, crit_sha: str) -> list[str]:
    """A null prereg_sha differs from any sha256, so it counts as a mismatch."""
    return [f"{run}: prereg_sha {m[S.K.prereg_sha]!r}" for run, m in sorted(manifests.items())
            if m[S.K.prereg_sha] != crit_sha]


def check_build(kept: Cells, manifests: Manifests, version: str) -> list[str]:
    commits = {r[S.C.code_commit] for r in kept.values()} | {m[S.K.git_commit] for m in manifests.values()}
    libs = {tuple(m[S.K.lib_sha][k] for k in S.LIB_SHA_KEYS) for m in manifests.values()}
    out = [f"more than one code_commit: {sorted(commits, key=str)}"] if len(commits) > 1 else []
    out += [f"{run}: git_dirty {m[S.K.git_dirty]!r}" for run, m in sorted(manifests.items())
            if m[S.K.git_dirty] != 0]
    out += [f"{run}: code_version {m[S.K.code_version]!r}, criteria {version!r}"
            for run, m in sorted(manifests.items()) if m[S.K.code_version] != version]
    if len(libs) > 1:
        out.append(f"more than one lib_sha tuple {S.LIB_SHA_KEYS}: {sorted(libs, key=str)}")
    return out


def check_layout(kept: Cells, manifests: Manifests) -> list[str]:
    """Every arm of one (distribution, seed) carries the same, non-empty layout_sha."""
    out = [f"{run}: layout_sha empty" for run, m in sorted(manifests.items()) if not m[S.K.layout_sha]]
    by_pair: dict[tuple[str, int], dict[str, str]] = {}
    for (arm, d, s), row in kept.items():
        by_pair.setdefault((d, s), {})[arm] = manifests[row[S.C.run_id]][S.K.layout_sha]
    for (d, s), shas in sorted(by_pair.items()):
        if len(set(shas.values())) > 1:
            out.append(f"{d} seed {s}: layout_sha differs between arms {dict(sorted(shas.items()))}")
    return out


def check_nest(manifests: Manifests) -> list[str]:
    return [f"{run}: nest_radius_xml {m[S.K.nest_radius_xml]!r}" for run, m in sorted(manifests.items())
            if m[S.K.nest_radius_xml] != NEST_XML_S5]


def check_attributes(kept: Cells, manifests: Manifests, want: dict[str, dict[str, str]]) -> list[str]:
    """Any extra, missing or different key. MapTarget on any arm but qmap-nomap is an extra key."""
    out = []
    for (arm, _, _), row in sorted(kept.items()):
        run = row[S.C.run_id]
        got = manifests[run][S.K.params]["cpfa_attributes"]
        if arm not in want:
            out.append(f"{run}: arm {arm!r} is not in the criteria arms")
        elif got != want[arm]:
            extra, missing = sorted(got.keys() - want[arm].keys()), sorted(want[arm].keys() - got.keys())
            differ = sorted(k for k in got.keys() & want[arm].keys() if got[k] != want[arm][k])
            out.append(f"{run}: cpfa_attributes extra {extra}, missing {missing}, different {differ}")
    return out


def check_nomap(kept: Cells) -> list[str]:
    """share_map > 0 or share_random = 0. An empty share (no query row) cannot show engagement: it fires too."""
    out = []
    for (arm, _, _), row in sorted(kept.items()):
        if arm != NOMAP_ARM:
            continue
        share_map, share_random = row[S.C.share_map], row[S.C.share_random]
        if "" in (share_map, share_random) or float(share_map) > 0 or float(share_random) == 0:
            out.append(f"{row[S.C.run_id]}: share_map {share_map!r}, share_random {share_random!r}")
    return out


def evaluate(kept: Cells, manifests: Manifests, crit: dict, crit_sha: str, rates: dict[str, str]
             ) -> dict[str, list[str]]:
    """The six no_verdict_states, in the order of the criteria file. Empty list = clear."""
    states = {
        "sha_mismatch": check_sha(manifests, crit_sha),
        "build_mismatch": check_build(kept, manifests, crit["arms"]["code_version"]),
        "layout_mismatch": check_layout(kept, manifests),
        "nest_mismatch": check_nest(manifests),
        "attribute_mismatch": check_attributes(kept, manifests, expected_attributes(rates)),
        "nomap_not_engaged": check_nomap(kept),
    }
    listed = [k for k in crit["no_verdict_states"] if k != "rule"]
    if list(states) != listed:   # a state renamed or reordered in the criteria file must stop the check
        raise ValueError(f"state order {list(states)} differs from the criteria file {listed}")
    return states


# ---- self-check on synthetic runs ------------------------------------------------------

def selfcheck() -> list[str]:
    """Failure lines. A clean synthetic set (5 arms, 1 seed) must be clear. Each mutation fires its state only."""
    crit, rates = read_json(CRITERIA), read_json(RATES_FILE)["arms"]["xml10_rates_all_arms"]
    bad = []
    if list(ARM_KEYS) != crit["arms"]["list"]:
        bad.append(f"ARM_KEYS arms {list(ARM_KEYS)} differ from arms.list {crit['arms']['list']}")
    for arm, path in crit["arms"]["params_files"].items():
        from_file = {k: str(v) for k, v in read_json(PROJECT / path).items()}
        literal = {k: v for k, v in ARM_KEYS[arm].items() if k != "InformedSearch"}
        if from_file != literal:
            bad.append(f"{arm}: {path} as strings {from_file} != literal {literal}")
    sha = "a" * 64
    kept: Cells = {}
    manifests: Manifests = {}
    for arm in ARM_KEYS:
        run = f"20990101-000000_{arm}_random_s4001"
        share_map = "0.0" if arm in ("cpfa", NOMAP_ARM) else "0.3"
        kept[(arm, "random", 4001)] = {S.C.run_id: run, S.C.code_commit: "c1",
                                       S.C.share_map: share_map, S.C.share_random: "0.9"}
        manifests[run] = {S.K.prereg_sha: sha, S.K.git_commit: "c1", S.K.git_dirty: 0,
                          S.K.code_version: crit["arms"]["code_version"],
                          S.K.lib_sha: {"controller": "l1", "loop": "l2", "map": "l3"}, S.K.layout_sha: "lay",
                          S.K.nest_radius_xml: 0.25,
                          S.K.params: {"cpfa_attributes": expected_attributes(rates)[arm]}}
    qmap_run, q1_run = (kept[(a, "random", 4001)][S.C.run_id] for a in ("qmap", "qmap-q1"))

    def mutated(edit: Any) -> tuple[Cells, Manifests]:
        k, m = copy.deepcopy(kept), copy.deepcopy(manifests)
        edit(k, m)
        return k, m

    def stray(k: Cells, m: Manifests) -> None:
        k[("qmap-x", "random", 4001)] = {**k[("qmap", "random", 4001)], S.C.run_id: "stray"}
        m["stray"] = copy.deepcopy(m[qmap_run])

    cases = [
        ("null prereg_sha", "sha_mismatch", lambda k, m: m[qmap_run].update({S.K.prereg_sha: None})),
        ("second commit", "build_mismatch", lambda k, m: (m[qmap_run].update({S.K.git_commit: "c2"}),
                                                           k[("qmap", "random", 4001)].update({S.C.code_commit: "c2"}))),
        ("git_dirty 1", "build_mismatch", lambda k, m: m[qmap_run].update({S.K.git_dirty: 1})),
        ("code_version v6", "build_mismatch", lambda k, m: m[qmap_run].update({S.K.code_version: "v6"})),
        ("map lib differs", "build_mismatch", lambda k, m: m[qmap_run][S.K.lib_sha].update({"map": "l9"})),
        ("layout differs", "layout_mismatch", lambda k, m: m[qmap_run].update({S.K.layout_sha: "other"})),
        ("layout empty", "layout_mismatch", lambda k, m: [mm.update({S.K.layout_sha: ""}) for mm in m.values()]),
        ("nest 0.3", "nest_mismatch", lambda k, m: m[qmap_run].update({S.K.nest_radius_xml: 0.3})),
        ("MapTarget on qmap", "attribute_mismatch",
         lambda k, m: m[qmap_run][S.K.params]["cpfa_attributes"].update({"MapTarget": "0"})),
        ("q1 QMap 1 not 1.0", "attribute_mismatch",
         lambda k, m: m[q1_run][S.K.params]["cpfa_attributes"].update({"QMap": "1"})),
        ("rate missing", "attribute_mismatch",
         lambda k, m: m[qmap_run][S.K.params]["cpfa_attributes"].pop("PrintFinalScore")),
        ("stray arm", "attribute_mismatch", stray),
        ("nomap share_map 0.1", "nomap_not_engaged",
         lambda k, m: k[(NOMAP_ARM, "random", 4001)].update({S.C.share_map: "0.1"})),
        ("nomap share_random 0", "nomap_not_engaged",
         lambda k, m: k[(NOMAP_ARM, "random", 4001)].update({S.C.share_random: "0.0"})),
        ("nomap share empty", "nomap_not_engaged",
         lambda k, m: k[(NOMAP_ARM, "random", 4001)].update({S.C.share_map: "", S.C.share_random: ""})),
    ]
    clean = [k for k, v in evaluate(kept, manifests, crit, sha, rates).items() if v]
    if clean:
        bad.append(f"clean set fired {clean}")
    for name, want, edit in cases:
        fired = [k for k, v in evaluate(*mutated(edit), crit, sha, rates).items() if v]
        if fired != [want]:
            bad.append(f"case {name}: fired {fired}, expected [{want!r}]")
    return bad


# ---- run on saved outputs --------------------------------------------------------------

def write_out(out: dict[str, Any]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "precheck.json").write_text(json.dumps(out, indent=2) + "\n")


def run() -> int:
    # Write-first: any later crash or timeout leaves this placeholder, never an older "checked" file.
    write_out({"set": SET_NAME, "set_state": REFUSED, "refusal": "precheck started and did not finish"})
    crit = read_json(CRITERIA)
    base: dict[str, Any] = {
        "set": SET_NAME, "criteria_file": rel(CRITERIA), "criteria_sha256": sha256_of(CRITERIA),
        "code_file": rel(Path(__file__)), "code_sha256": sha256_of(Path(__file__)),
        "input_sha256": {rel(RATES_FILE): sha256_of(RATES_FILE)},
        "runs_csv": rel(RUNS_CSV), "runs_csv_sha256": sha256_of(RUNS_CSV) if RUNS_CSV.is_file() else None,
        "check_log": rel(CHECK_LOG), "check_log_sha256": sha256_of(CHECK_LOG) if CHECK_LOG.is_file() else None,
    }

    def refuse(reason: str) -> int:
        write_out({**base, "set_state": REFUSED, "refusal": reason})
        print(f"refused: {reason}")
        print(f"SET_STATE {REFUSED} out={rel(OUT_DIR / 'precheck.json')}")
        return 1

    if crit[S.C.set] != SET_NAME:
        return refuse(f"criteria file set {crit[S.C.set]!r} is not {SET_NAME}")
    try:
        rows, notes, summary = check_result.usable_rows(read_runs(RUNS_CSV), SET_NAME, RUNS_ROOT,
                                                        bool(crit["check_warn_counts_as_pass"]))
        kept, pick_notes = pick_cells(rows, crit, SET_NAME)
        manifests = {r[S.C.run_id]: read_json(RUNS_ROOT / SET_NAME / r[S.C.run_id] / S.FILE_MANIFEST)
                     for r in kept.values()}
        rates = read_json(RATES_FILE)["arms"]["xml10_rates_all_arms"]
        if not kept:
            return refuse(f"no kept run of set {SET_NAME} in {rel(RUNS_CSV)}")
        states = evaluate(kept, manifests, crit, base["criteria_sha256"], rates)
    except (ValueError, OSError, KeyError) as err:
        return refuse(f"{type(err).__name__}: {err}")
    fired = [k for k, v in states.items() if v]
    out = {**base, "set_state": NO_VERDICT if fired else CHECKED, "states_fired": fired,
           "first_state_fired": fired[0] if fired else None, "states": states,
           "n_kept_runs": len(kept), "superseded_and_failed": notes + pick_notes,
           "check_result_summary": summary,
           "nest_radius_eff_seen": sorted({r[S.C.nest_radius_eff] for r in kept.values()})}
    write_out(out)
    for name, found in states.items():
        print(f"{name}: {'FIRED ' + str(len(found)) + ', first: ' + found[0] if found else 'clear'}")
    print(f"SET_STATE {out['set_state']} kept={len(kept)} out={rel(OUT_DIR / 'precheck.json')}")
    return 1 if fired else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selfcheck", action="store_true", help="synthetic in-memory runs, reads no run, writes nothing")
    if ap.parse_args(argv).selfcheck:
        bad = selfcheck()
        print("\n".join(f"FAIL {line}" for line in bad) or "selfcheck passed")
        return 1 if bad else 0
    return run()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
