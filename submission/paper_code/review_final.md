# Review: paper_code package (Variant B, slides 12 to 18)

- Date: 2026-12-10.
- Reviewer: reviewer agent. Read-only. Nothing in the package was fixed.
- Scope: completeness, `reproduce.sh`, README accuracy, Variant B parameters, leftovers, numeric correctness.
- Not run: build, ARGoS, full mode, `--bench` (owner's execution rules).
- Severity: blocker (a grader cannot reproduce, or a number is wrong), should-fix, nit.

## Summary

| Severity | Count |
| --- | --- |
| blocker | 0 |
| should-fix | 7 |
| nit | 9 |

- Verdict: PASS with should-fix items. No finding changes a slide number.
- `./reproduce.sh --from-saved` ran once: exit 0, `OK: matches the saved results`.
- Every package file was byte-identical before and after that run (1,358 files, sha1 list diff empty).
- The figures re-drew byte-identical. The only new item is `.venv/`, which `.gitignore` covers.

## Checks run

| ID | Check | Result |
| --- | --- | --- |
| C1 | Imports of `tools/*.py` and `make_figures.py` resolve inside `tools/` | PASS |
| C2 | No `/Users`, `/home`, `~/` or `../` path in code, scripts, XML, CMake | PASS (2 dead doc links, N6) |
| C3 | `bash -n reproduce.sh` | PASS |
| C4 | `ast.parse` of all 16 Python files | PASS |
| C5 | `uv lock --check --offline` | PASS (12 packages resolved) |
| C6 | `--from-saved` run, file hashes before and after | PASS, 0 files changed |
| C7 | `params_qmap_frozen.json` = what `make_runs.py` writes | PASS (V1) |
| C8 | Nest radius XML 0.137 for S4 | PASS (V2) |
| C9 | 50 seeds x 3 distributions x 2 arms, all `prereg_sha` = sha256 of `prereg/S4_eval.json` | PASS |
| C10 | Check verdicts: 599 PASS, 1 WARN (`cpfa_powerlaw_s2007`), WARN counts as pass in `S4_eval.json` | PASS, powerlaw keeps 50 pairs |
| C11 | Leftovers: no `x_*`, no `__pycache__`, no secrets, no file over 1 MB, size 7.2 MB | PASS |
| C12 | README numbers: 300 runs x 4.8 s = 24 min. Manifest `wall_s` 4.86 | PASS |

### Verified facts behind C7 to C9

- V1: `make_runs.py:244-245` copies every pair of the arm-params file onto `<CPFA>`.
- V1: All 150 S4 `qmap` manifests hold `SwitchWithin 1000, RHalo 0.6, QMap 0.5, TRes 60, InformedSearch 1`.
- V1: All 150 `cpfa` manifests hold `InformedSearch 0` and none of the four keys.
- V1: The four names are `ReadParam` names in `informed_params.h:53-75`. `load_arm_params` refuses any other name.
- V2: `make_runs.py:50,240` sets 0.137 when `set_name == "S4"`. All 300 manifests hold `nest_radius_xml 0.137`, `nest_radius_eff 0.249698`.
- V2: 0.137 x sqrt(log2 10) = 0.137 x 1.8226 = 0.2497. This matches `CPFA_loop_functions.cpp:115-122`.

## Findings

### Should-fix

**S1. README states that the S4 `verdict.json` differs only in `runs_csv_sha256`. This is false.**
- Where: `README.md:80`. Related: `reproduce.sh:33-44`.
- Evidence: the saved `results/real/S4/verdict.json` holds `code_sha256 d3f33b9e…`. The shipped `tools/analyze.py` is `b07d4a2d…`.
- Also different: `analyze_figures_sha256` (`691ae774…` vs `62fcd002…`) and `schema_sha256` (`e05d4634…` vs `d3477160…`).
- The saved `G1_verdict.json` also differs in `code_sha256` and `schema_sha256`.
- `same_json` hides this. It drops every `*_sha256` key, `criteria_sha256` included.
- Risk: a grader who checks hashes finds 4 mismatches that the README denies.
- Fix: in README line 80, list the 4 differing keys and why (tools edited after the run for S5 prep, values unchanged).
- Fix: in `same_json`, skip only a named key list, not every `*_sha256` key.

**S2. README says G1 is compared byte-equal. The script compares values only.**
- Where: `README.md:79` vs `reproduce.sh:75`.
- Fix: write "`improvement.csv` byte-equal. `G1_verdict.json` and `verdict.json` value-equal (hash keys skipped)".

**S3. `--from-saved` does not restore the evidence when a step fails.**
- Where: `reproduce.sh:68-79`.
- Cause: `set -e` stops the script at the first failing step. The restore lines 78-79 never run.
- Case: `analyze.py` writes `verdict.json` and then returns 1 for an incomplete set (`analyze.py:372-384`).
- Result: the saved `verdict.json`, `analyze_log.txt` and the 3 S4 figures stay overwritten.
- Also: `$BEFORE` is never removed.
- Fix: after line 69, add `trap 'cp "$BEFORE"/S4/* results/real/S4/; cp "$BEFORE"/bench/* results/real/bench/; rm -rf "$BEFORE"' EXIT`. Remove lines 78-79.

**S4. A half-made `rerun/` is reused on the next call.**
- Where: `reproduce.sh:50`.
- Cause: the guard tests only `[ -d "$RERUN" ]`. If `cp` or `git commit` fails (for example, no git identity or no git), `rerun/` exists without `.git`.
- Result: the next call skips the snapshot. `run_argos.py` `git_stamp` then reads the parent repository, where `rerun/` is ignored. It records `git_dirty 0` and the parent commit. The provenance is wrong but no check fails.
- Fix: test `[ -d "$RERUN/.git" ]`. If `rerun/` exists without `.git`, stop with a message.

**S5. The "Single commands" section does not say where to run the commands.**
- Where: `README.md:105-115`.
- Risk: in the package root, `collect_runs.py --out results/real/runs.csv` overwrites the shipped 600-row `runs.csv` with S4 rows only.
- In the root, `make_runs.py` refuses (the stub cells exist). `check_runs.py` refuses a dirty tree. So the grader gets errors, not results.
- Fix: add one line: "The script runs these inside `rerun/` (full mode). Do not run them in the package root."

**S6. The shipped C++ code is `v7`, not the `v6` that made the S4 runs. README does not say this.**
- Where: `src/source/CPFA/CPFA_loop_functions.cpp:6`, `CPFA_controller.cpp:311,607-611`, `informed_params.h:42-43,81-82`.
- Evidence: `git diff 4415d22:p2_assigned_informed_search/src HEAD:submission/paper_code/src` shows the S5 switch `MapTarget` (default 1). All 300 S4 manifests say `code_version v6`.
- With `MapTarget 1` the code takes the v6 path. VERIFIED.md reports the full rerun byte-identical, which supports this.
- Risk: a grader's rerun manifests say `v7`. The saved ones say `v6`.
- Fix: one README line: "Code is v7 (adds `MapTarget` for S5, default 1 = v6 path). Rerun manifests show v7. VERIFIED.md shows the results equal."

**S7. The exact Python pin can stop a grader before any analysis.**
- Where: `.python-version` (`3.12.12`), `pyproject.toml` (`python-downloads = "never"`), `README.md:49`.
- Risk: without exactly 3.12.12 installed, `uv run` fails. `--from-saved` then cannot start.
- Fix: write `3.12` in the shipped `.python-version`. Or in README add: "No 3.12.12? Run `uv run --python 3.12 ...`, or `pyenv install 3.12.12`."

### Nits

**N1. `src/BUILD.md:3` points outside the package.**
- It says "Same configure command as the vendor build in `README.md`" and "Run by hand from the project root `submodule_project/` (D-087)".
- Neither the vendor README nor that root is in the package.
- Fix: "Run from the package root. Then see README.md, Build."

**N2. README does not say how ARGoS must be installed.**
- Where: `README.md:47`.
- `run_argos.py:357-358` needs `argos3` on `PATH`. The CMake step needs the ARGoS headers and the `qtopengl` plugin.
- Fix: add "`argos3 --version` must print 3.0.0-beta59 before `cmake`".

**N3. README says the saved `bench.csv` has 3 replay rows. It has 18.**
- Where: `README.md:103`.
- Evidence: 3 replay runs x 6 rows = 18 rows, plus 108 synthetic rows.
- Fix: "18 replay rows (3 runs x 6 rows)".

**N4. The bench comparison does not catch missing rows.**
- Where: `reproduce.sh:98-109`.
- It loops over the new rows only. A rerun with fewer synthetic rows still prints 0 differences.
- Fix: before `sys.exit`, add `n_old = sum(k[2] == "synthetic" for k in old)`. Count it as bad when `n != n_old`.

**N5. `need_build` checks the controller library only.**
- Where: `reproduce.sh:60-63`.
- `--bench` then fails with a bare "No such file" if `bench_visit_map` is missing.
- Fix: in the `--bench` branch, add `[ -x "$BENCH" ] || { echo "stop: $BENCH missing"; exit 2; }`.

**N6. Two dead links in shipped notes.**
- `results/real/S4/sensitivity_note.md:5` links `../S3/root_cause.md`.
- `results/real/S4/sensitivity_note.md:6` names `results/real/S3/root_cause_numbers.json`.
- Neither file is in the package.
- Fix: add a line "(not in this package)", or remove the links.

**N7. The usage line hides the full mode.**
- Where: `reproduce.sh:127`.
- Fix: `usage: $0 [--from-saved | --bench]   (no argument: full S4)`.

**N8. A second full run stops with exit 2. README does not say this.**
- Where: `reproduce.sh:116`. The message is clear.
- `--bench` has no such guard. After an edit to `src/`, it reuses the old `rerun/` snapshot without notice.
- Fix: README (b): "To run again, rename `rerun/` first."

**N9. Leftover internal references in the shipped tools.**
- `tools/make_runs.py:51-53,76` and `tools/schema.py` name S5 sets and `prereg/S5_ablation.json`. That file is not shipped.
- Many docstrings cite `D-0xx` and `DESIGN` sections. The grader has neither.
- No effect on S4 numbers. Checked: the `make_runs.py` and `schema.py` diff from the run version (`ece3c3d`) to the shipped version (`ab65c08`) only adds S5 sets.
- Fix: none needed. Optional README line: "`D-0xx` tags point to the project decision log, not shipped."

### Checked, no issue

- Pairing: `analyze.py:163-167` (`paired_seeds`) pairs by seed inside 2001 to 2050 only. `analyze.py:228` sets `incomplete` below 50 pairs.
- Dropped runs: `check_result.usable_rows` drops FAIL runs with a NOTE. An absent `check_result.json` refuses the run.
- Seeds: `make_runs.check_seeds` refuses seeds outside 2001 to 2050 for S4.
- Duplicates: `pick_cells` keeps the latest `run_id`. Each cell has one run.
- `sigma_line` (`analyze.py:187`) reads all control runs of the distribution, not only paired seeds. Each S4 cell has one run, so the value does not change.
- Exit codes: the last line returns `$FAILED`. `|| FAILED=1` and `[ ] && ... || ...` are safe under `set -e`.
- `.gitignore` covers `build_ours/`, `rerun/`, `x_*`, `__pycache__/`, `.venv/`.

## Notes for the main session

- This file (`review_final.md`) is untracked in the package. Decide if it ships.
- The parent repository shows `M submodule_project`. The submodule pointer is not bumped to `c8b909c` yet.
