"""Invariance check: switch off equals vendor (M2-06, DESIGN 4.3).

Usage:
  invariance.py --determinism <run_a> <run_b>
  invariance.py <root> --out results/real/S0/invariance.json     (S0v2 uses another --out)
  invariance.py mock/runs/S0 --out results/mock/S0/invariance_MOCK.json
--determinism compares two runs of one cell: collected and every per-minute row.
<root> pairs each vendor run with the cpfa run of the same (distribution, seed) and compares the
same values. The expected pairs come from schema.SET_CELLS for the set in the manifests, so a
missing run is a failure, never a quiet pass. A run marked failed by run_argos.py is a mismatch.
A pair also fails when both arms used one build (same controller and loop lib_sha, N2): equal rows from
one build prove nothing. Each pair records collected_vendor, collected_cpfa, first_differing_minute, equal and
build_differs. The json records the criteria file path and its sha256 (prereg/S0_invariance.json), and the
distinct prereg_sha values of the manifests (N1).
Every run of a pair is compared, with no check-result filter (M3 gate B1). A run whose check_result.json says WARN is listed
in the output line and in the json (`warn_runs`): the pair stays in the count, the reader sees the WARN. A mock root has no mock criteria file: those fields are null.
A root is mock or real, never both. --out must sit in results/mock for a mock root and in results/real
for a real root (run_io.out_kind_refusal, D-038). A mock --out name must end in _MOCK. The json records the sha of this file and of run_io.py.
Exit 0 only when every expected pair is equal on two builds. A failure names the pair and the first differing
minute. Standard library, schema.py, run_io.py, check_result.py and analyze_io.py only (no third-party package).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import check_result
import run_io
import schema as S
from analyze_io import MOCK_SUFFIX

__all__ = ["compare_runs", "determinism_line"]

PROJECT = Path(__file__).resolve().parent.parent
CRITERIA_FILE = "prereg/S0_invariance.json"   # the pre-registered S0 criteria (S0v2 reuses it)
MARK_FAILED = "failed"        # run_argos.py writes params.failed for a failed run
VENDOR, CPFA = S.ARMS[0], S.ARMS[1]


# ---- pure ------------------------------------------------------------------------

def first_difference(a: list[int], b: list[int]) -> int | None:
    """1-based minute of the first difference. A length difference counts. None when equal."""
    for i in range(max(len(a), len(b))):
        if i >= len(a) or i >= len(b) or a[i] != b[i]:
            return i + 1
    return None


def compare_runs(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    """Result of one pair. Each side: a dict of collected, per_minute, failed."""
    for side, run in (("a", a), ("b", b)):
        if run["failed"]:
            return {"equal": False, "reason": f"run {side} is marked failed: {run['failed']}"}
    if not a["per_minute"] or not b["per_minute"]:
        return {"equal": False, "reason": "a run has no per-minute row"}
    minute = first_difference(a["per_minute"], b["per_minute"])
    if minute is not None:
        return {"equal": False, "first_differing_minute": minute,
                "reason": f"per-minute rows differ at minute {minute}"}
    if a[S.C.collected] != b[S.C.collected]:
        return {"equal": False, "reason": f"collected {a[S.C.collected]} != {b[S.C.collected]}"}
    return {"equal": True}


def build_of(run: dict[str, Any]) -> tuple[Any, Any]:
    """The (controller, loop) lib_sha of a run: what identifies the build it ran."""
    lib = run["manifest"][S.K.lib_sha]
    return lib[S.L.controller], lib[S.L.loop]


def expected_pairs(manifests: list[dict]) -> list[tuple[str, int]]:
    """(distribution, seed) cells the sets in the root must hold, from schema.SET_CELLS."""
    sets = sorted({m[S.K.set] for m in manifests})
    cells: list[tuple[str, int]] = []
    for name in sets:
        if name not in S.SET_CELLS:
            raise ValueError(f"set {name} has no fixed cells in schema.SET_CELLS")
        cells += [(d, s) for d in S.DISTRIBUTIONS for s in S.SET_CELLS[name][1][d]]
    return cells


# ---- I/O edge --------------------------------------------------------------------

def load_run(run_dir: Path) -> dict[str, Any]:
    manifest = run_io.read_manifest(run_dir)
    _, rows = run_io.read_csv(run_dir / S.FILE_FORAGE)
    return {"folder": run_dir.name, "manifest": manifest,
            S.C.collected: manifest[S.K.metrics][S.MT.collected],
            "per_minute": [int(r[1]) for r in rows],
            "failed": manifest[S.K.params].get(MARK_FAILED),
            "check_verdict": read_verdict(run_dir)}


def read_verdict(run_dir: Path) -> str | None:
    """The saved check verdict of a run (check_runs.py --write-results), or None when the file is absent."""
    path = run_dir / check_result.FILE_RESULT
    return json.loads(path.read_text())[check_result.KEY_VERDICT] if path.is_file() else None


def determinism_line(path_a: Path, path_b: Path) -> tuple[bool, str]:
    """(is_equal, the line --determinism prints). report.py shows the same line."""
    a, b = load_run(path_a), load_run(path_b)
    cell = [(r["manifest"][S.K.arm], r["manifest"][S.K.distribution], r["manifest"][S.K.seed]) for r in (a, b)]
    if cell[0] != cell[1]:   # two runs of different cells are not a determinism pair
        return False, f"FAIL determinism {a['folder']} vs {b['folder']}: cells differ {cell[0]} vs {cell[1]}"
    result = compare_runs(a, b)
    return result["equal"], (f"{'PASS' if result['equal'] else 'FAIL'} determinism {a['folder']} vs "
                             f"{b['folder']}" + ("" if result["equal"] else f": {result['reason']}"))


def determinism(path_a: Path, path_b: Path) -> int:
    is_equal, line = determinism_line(path_a, path_b)
    print(line)
    return 0 if is_equal else 1


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pair_root(root: Path, out: Path) -> int:
    runs = [load_run(d) for d in run_io.find_run_dirs(root)]
    if not runs:
        print(f"FAIL root {root} holds no run")
        return 1
    kinds = {r["manifest"][S.K.mock] for r in runs}
    if len(kinds) != 1:
        print("FAIL root mixes mock and real runs. The check stops")
        return 1
    is_mock = kinds == {1}
    refusal = run_io.out_kind_refusal(out, is_mock)
    if refusal:
        print(f"FAIL refused: {refusal}")
        return 1
    if is_mock and not out.stem.endswith(MOCK_SUFFIX):
        print(f"FAIL refused: mock output file {out.name} must end in {MOCK_SUFFIX} before the extension")
        return 1
    by_cell: dict[tuple[str, str, int], dict[str, Any]] = {}
    for r in runs:
        m = r["manifest"]
        by_cell[(m[S.K.arm], m[S.K.distribution], m[S.K.seed])] = r
    pairs, lines = [], []
    for distribution, seed in expected_pairs([r["manifest"] for r in runs]):
        a, b = by_cell.get((VENDOR, distribution, seed)), by_cell.get((CPFA, distribution, seed))
        name = f"{S.K.distribution}={distribution} {S.K.seed}={seed}"
        if a is None or b is None:
            result = {"equal": False, "reason": f"missing run: {VENDOR} {a is not None}, {CPFA} {b is not None}"}
            build_differs = None
        else:
            result = compare_runs(a, b)
            build_differs = build_of(a) != build_of(b)
        pairs.append({S.K.distribution: distribution, S.K.seed: seed,
                      "run_vendor": a and a["folder"], "run_cpfa": b and b["folder"],
                      "collected_vendor": a and a[S.C.collected], "collected_cpfa": b and b[S.C.collected],
                      "first_differing_minute": result.get("first_differing_minute"),
                      "build_differs": build_differs, **result})
        if not result["equal"]:
            lines.append(f"FAIL pair {name}: {result['reason']}")
        elif not build_differs:
            lines.append(f"FAIL pair {name}: both arms used one build {build_of(a)}, equal rows prove nothing")
    warn_runs = sorted(r["folder"] for r in runs if r["check_verdict"] == check_result.WARN)
    n_equal = sum(p["equal"] for p in pairs)
    n_pass = sum(p["equal"] and p["build_differs"] for p in pairs)
    criteria = None if is_mock else PROJECT / CRITERIA_FILE
    out.parent.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve()
    out.write_text(json.dumps({
        "title": ("MOCK DATA. " if is_mock else "") + "Invariance: switch off equals vendor",
        S.K.mock: int(is_mock), "root": str(root), "pairs_total": len(pairs), "pairs_equal": n_equal,
        "pairs_pass": n_pass, "warn_runs": warn_runs, "criteria_file": None if is_mock else CRITERIA_FILE,
        "criteria_sha256": criteria and sha256_of(criteria),
        "manifest_prereg_sha": sorted({r["manifest"][S.K.prereg_sha] for r in runs}, key=str),
        "code_file": here.name, "invariance_sha256": sha256_of(here),
        "run_io_sha256": sha256_of(here.with_name("run_io.py")), "pairs": pairs}, indent=2) + "\n")
    lines += [f"WARN run {w}: check verdict WARN, the run is compared as any other" for w in warn_runs]
    print("\n".join(lines + [f"{'PASS' if n_pass == len(pairs) else 'FAIL'} "
                             f"{n_pass} of {len(pairs)} pairs equal on 2 builds, {len(warn_runs)} WARN runs "
                             f"listed, written to {out}"]))
    return 0 if n_pass == len(pairs) else 1


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", nargs="?", type=Path)
    ap.add_argument("--determinism", nargs=2, type=Path, metavar=("RUN_A", "RUN_B"))
    ap.add_argument("--out", type=Path, help="invariance.json, required with a root")
    args = ap.parse_args(argv)
    try:
        if args.determinism:
            return determinism(*args.determinism)
        if args.root is None or args.out is None:
            ap.error("give --determinism A B, or a root with --out")
        return pair_root(args.root, args.out)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as err:
        print(f"FAIL {type(err).__name__}: {err}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
