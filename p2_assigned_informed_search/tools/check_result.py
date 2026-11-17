"""The per-run check result (N13, headroom_memo.md 7.7, D-044). Written by check_runs.py, read by analyze.py.

`check_runs.py <root> --write-results` writes `check_result.json` into each run folder: the verdict
(PASS, WARN or FAIL), the rule version and the sha256 of the checker that gave it. The file holds no
time stamp, so two checks of one folder are byte-equal. It is not one of schema.RUN_FILES.
The analysis reads these files. It never imports check_runs.py: a current checker would bake its own
rule into a reading made under an older one (the N10 question).
Whether a WARN counts as a pass is not decided here. The criteria file of the set decides (analyze_modes).
"""
from __future__ import annotations

import json
from pathlib import Path

import schema as S

__all__ = ["FILE_RESULT", "PASS", "WARN", "FAIL", "RULE_VERSION", "write_results", "usable_rows"]

FILE_RESULT = "check_result.json"
PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
# Version of the rule text in check_runs.py: D-043 final-step gap, 0 clean, 1 to 3 WARN, else FAIL.
RULE_VERSION = "D-043 final-step gap band"
KEY_VERDICT, KEY_RULE, KEY_SHA = "verdict", "rule_version", "checker_sha256"


def write_results(run_dirs: list[Path], failed: set[str], warned: set[str], checker_sha: str) -> None:
    """One file per run folder. `failed` and `warned` hold run folder names."""
    for d in run_dirs:
        verdict = FAIL if d.name in failed else WARN if d.name in warned else PASS
        (d / FILE_RESULT).write_text(json.dumps(
            {KEY_VERDICT: verdict, KEY_RULE: RULE_VERSION, KEY_SHA: checker_sha}, indent=2) + "\n")


def usable_rows(rows: list[dict[str, str]], set_name: str, runs_root: Path, warn_passes: bool
                ) -> tuple[list[dict[str, str]], list[str], dict]:
    """Rows of the set whose run passed, a NOTE per dropped run, and the summary to record.

    A row with no result file raises ValueError, which names the first such run (refuse, 7.7 item 2).
    Rows of other sets stay as they are."""
    kept, notes, count, shas, rules = [], [], {PASS: 0, WARN: 0, FAIL: 0}, set(), set()
    for r in rows:
        if r[S.C.set] != set_name:
            kept.append(r)
            continue
        path = runs_root / set_name / r[S.C.run_id] / FILE_RESULT
        if not path.is_file():
            raise ValueError(f"no check result for run {r[S.C.run_id]}: {path} is absent. "
                             f"Run check_runs.py with --write-results first")
        saved = json.loads(path.read_text())
        count[saved[KEY_VERDICT]] += 1
        shas.add(saved[KEY_SHA])
        rules.add(saved[KEY_RULE])
        if saved[KEY_VERDICT] == PASS or (saved[KEY_VERDICT] == WARN and warn_passes):
            kept.append(r)
        else:
            notes.append(f"NOTE run dropped, check {saved[KEY_VERDICT]}: {r[S.C.run_id]}")
    return kept, notes, {"warn_counts_as_pass": warn_passes, "counts": count,
                         "checker_sha256": sorted(shas), "rule_versions": sorted(rules)}
