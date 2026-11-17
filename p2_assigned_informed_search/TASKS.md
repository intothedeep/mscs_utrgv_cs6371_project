> Split from `PLAN.md` (rules/docs.md §1). The PLAN.md stub is the truth if
> the two disagree; update both in the same edit.

# Tasks: p2_assigned_informed_search

Mission block, task format, run forms and fixed paths: [PLAN.md](./PLAN.md).
Roles: developer (code, static AC only), data-analyst (pre-registrations, memos), sonnet-writer (prose), product-manager (D-rows, living docs), main session (every build and run, D-002).

## M1: MVP1 shape (mock end-to-end, by 2026-11-14)

### M1 exit (runnable, runner: main session)

Cycle 1/2 gave ISSUE (`results/reviews/M1_gate.md`). Recover approach 0 extends this exit (`results/reviews/M1_recover_architect.md` §8, D-038, D-039). No old item is removed or loosened.

1. `tools/make_mock_runs.py` writes 428 runs under `mock/runs/`: S0 30, S0det 2, S1 90, S2 6, S3 300. Every runid starts `MOCK_`. Each set folder holds `configs.csv`.
2. `tools/check_runs.py mock/runs` exits 0 on all 428 runs.
3. `tools/collect_runs.py mock/runs --out results/mock/runs.csv` writes 428 rows with the DESIGN §6.5 header (45 columns).
   - `n_block_tour` and `n_block_cells_reached` are non-empty only in `qmap-s2c90` rows.
   - `n_crowd_switch` is non-empty only in `qmap-s2c91` rows.
4. `tools/analyze.py --set S3 --criteria prereg/S3_eval_MOCK.json results/mock/runs.csv` writes `fig_boxplot_3dist_MOCK.png`, `fig_paired_diff_MOCK.png`, `fig_branch_shares_MOCK.png`, `improvement_MOCK.csv`, `verdict_MOCK.json` under `results/mock/S3/`.
   - `verdict_MOCK.json` passes the B1 check text of `results/reviews/M1_recover_analyst.md` §3.
5. `tools/analyze.py --selfcheck` exits 0 (hand-worked Wilcoxon and Holm examples, bootstrap cases A to D).
6. Breakage, each on a scratchpad copy. Each exits nonzero and names the cause:
   - a renamed `forage_per_minute.csv` column (`check_runs.py`),
   - a manifest `collected` that differs from the score line (`check_runs.py`),
   - one root holding a `mock` = 1 and a `mock` = 0 run (`check_runs.py`),
   - B3 probe: mock `runs.csv` copied into `results/real/`, then `analyze.py --set S3` and `--headroom`. No new file or folder appears,
   - `invariance.py` on mock S0 with `--out results/real/S0/x.json`,
   - one edited `cpfa` per-minute row in mock S0: `invariance.py` names the pair and minute,
   - `n_block_cells_reached` > 4 · `n_block_tour` in one mock S2 manifest (`check_runs.py`).
7. `tools/report.py --phase mvp1` writes 7 stage reports and `results/mock/mvp1/index.html`.
   - Stage 7 reads the real benchmark outputs. Its title says REAL. Its file name has no `_MOCK`.
   - Rendered with the `rules/answering.md` §3 command: no horizontal scroll, no overlap.
8. `invariance.py mock/runs/S0 --out results/mock/S0/invariance_MOCK.json` reports 15 of 15 pairs equal.
9. `invariance.py --determinism <S0det run a> <S0det run b>` exits 0.
10. `analyze.py --headroom --criteria prereg/S1_headroom_MOCK.json results/mock/runs.csv` writes `results/mock/S1/headroom_MOCK.json`. All 3 distributions are complete.
11. `analyze.py --bench results/real/bench/bench.csv` re-writes `G1_verdict.json` with the helper shas. Its `G1` value equals `x_G1_verdict_v1.json`.
12. Gate log: `results/mock/mvp1/gate_log.txt` is rewritten whole. Full lines, run order of M1-14, PLAN command form (N1).
13. Gate review: reviewer, `cycle 2/2; recovery 0/2`. A second ISSUE fires K1 (`skills/recover`).

### Tactic: schema first, mock fills it (kill: a column the mock cannot fill without changing DESIGN §6.5)

- [x] M1-01 → M1: Python project files and `.gitignore` (developer, U1 part)
  - Static: `p2_assigned_informed_search/pyproject.toml` per `rules/development/python.md`: `[tool.uv] python-downloads = "never"`. Dependencies numpy and matplotlib only (D-011).
  - Static: `submodule_project/.gitignore` adds `p2_assigned_informed_search/mock/runs/` and `p2_assigned_informed_search/build_ours/`. Existing lines for `vendor/`, `build_baseline/`, `runs/` stay. `prereg/`, `results/`, `src/` are not ignored.
  - Gate: main session runs `uv sync` once before M1 exit 1.
  - Depends on: none.
- [x] M1-02 → M1: `tools/schema.py` (developer, U1)
  - Static: `SCHEMA_VERSION = 2` (D-026). `RUNS_COLUMNS` lists the DESIGN §6.5 columns in table order.
  - Static: `QUERIES_COLUMNS` lists DESIGN §5.1 columns. `FORAGE_COLUMNS = ("minute", "collected")`. `POINTS_COLUMNS = ("t_s", "robot", "x", "y", "kind")` (D-026).
  - Static: `RUN_FILES` lists the 6 files of DESIGN §6.4 (`run.argos`, `stdout.log`, `manifest.json`, `forage_per_minute.csv`, `queries.csv`, `points.csv`).
  - Static: `MANIFEST_KEYS` holds the DESIGN §6.4 keys plus `code_version`, `code_sha`, `params`, `env`, `metrics` (`rules/measurement.md` §2.1).
  - Static: `ARMS`, `DISTRIBUTIONS` (`random`, `powerlaw`, `clustered`), `SCORE_PATTERN` = the DESIGN §6.4 regex, `RUNID_PATTERN`.
  - Static: `SETS` = `S0` to `S5` plus `S0det` (determinism pair), `S0v2` (S0 re-run on the M3 build), `SMK` (M3 `qmap` smoke). Each set has its own run root (PLAN fixed paths).
  - Static: `METRICS_TAG` = the prefix of the one `stdout.log` line our build prints with run totals. `SCORE_PATTERN` cannot match it.
  - Static: no other file in `tools/` holds a column literal (grep each name of `RUNS_COLUMNS` in `tools/*.py`, only `schema.py` matches).
  - Depends on: M1-01.
- [x] M1-03 → M1: `tools/check_runs.py` (developer, U1, DESIGN §6.6)
  - Static: `check_runs.py <root>` checks items 1 to 6 of DESIGN §6.6. Item 5 and 6 run only for S3 and S4 runs.
  - Static: header-only `queries.csv` and `points.csv` pass only when manifest `arm` = `vendor` (PLAN open item).
  - Static: runid prefix `MOCK_` exactly when `mock` = 1. Runid matches `schema.RUNID_PATTERN`.
  - Static: exits nonzero on any failure and prints run, file and column or key. Prints the missing-cell list for item 4.
  - Gate: M1 exit 2 and 6.
  - Depends on: M1-02.
- [x] M1-04 → M1: `tools/collect_runs.py` (developer, pm proposal, PLAN open item)
  - Static: `collect_runs.py <root> --out <csv>` reads each run folder and writes one row per run with exactly `schema.RUNS_COLUMNS`.
  - Static: non-applying columns are empty, not 0 (DESIGN §6.5). `share_*` come from `queries.csv` `branch` rows. `ops_per_query_*` come from `nodes_visited`.
  - Static: refuses an `--out` path outside `results/mock/` for mock roots and outside `results/real/` for real roots.
  - Static: the same code path serves mock and real (no `if mock` branch for column values).
  - Gate: M1 exit 3.
  - Depends on: M1-02.
- [x] M1-05 → M1: `tools/make_mock_runs.py` (developer, U2)
  - Static: writes only under `mock/runs/`. A different root makes it exit nonzero before writing.
  - Static: S1 = arm `cpfa` × 3 distributions × seeds 1001 to 1030. S3 = arms `cpfa`, `qmap` × 3 distributions × seeds 2001 to 2050.
  - Static: each run folder holds the 6 `schema.RUN_FILES`. `run.argos` and `stdout.log` are stub text that starts `MOCK`. `mock` = 1 in the manifest.
  - Static: the score line in `stdout.log` matches `schema.SCORE_PATTERN` and equals manifest `collected` and the last per-minute row.
  - Static: `layout_sha` is equal across arms for each (distribution, seed). Fixed generator seed, so two calls give identical files.
  - Static: mock `qmap` means differ by distribution (one up, one flat, one down), so all 3 verdict words can appear.
  - Gate: M1 exit 1 and 2.
  - Depends on: M1-02.
- [x] M1-06 → M1: `tools/analyze.py` statistics (developer, U3, DESIGN §6.2 items 3 to 8)
  - Static: improvement = `100 · (mean_qmap − mean_cpfa) / mean_cpfa`. 95 % percentile bootstrap, 10,000 resamples of the seed index, paired, fixed bootstrap seed.
  - Static: verdict per distribution: `improves`, `worse`, `not resolved` by the interval rule only.
  - Static: Wilcoxon signed-rank in numpy (normal approximation, tie correction), Holm over 3 distributions, medians, detectable size from S1 σ. These go to `improvement.csv` only, never into the verdict (D-011).
  - Static: `verdict.json` holds per comparison: arms, pairs, paired differences, statistics, verdict, criteria file path and sha, `analyze.py` sha (`rules/measurement.md` §4.1). It also holds the helper shas of the B1 check text (`results/reviews/M1_recover_analyst.md` §3).
  - Static: `--selfcheck` runs the hand-worked Wilcoxon and Holm examples and bootstrap cases A to D of `results/reviews/M1_recover_analyst.md` §1.4. A to C assert the improvement interval within 1e-9. B and C also assert the difference interval. D asserts: same seed gives the same output, and a changed seed or resample count changes it. Exits nonzero on mismatch.
  - Static: outside the valid range of §1.3 (level, resample count), `--selfcheck` exits 1 and names the range.
  - Static: deliberate breakage. Each of the 5 interval mutants of `results/reviews/M1_gate.md` §3, made alone in a scratchpad copy, makes `--selfcheck` exit 1. The failure line names the case.
  - AC PARTIALLY MET (cycle 1 review, B1 and B2): helper shas and bootstrap cases A to D are open in M1-13.
  - Static: stops on a mixed `mock` column. Mock output names end `_MOCK`. Missing cells are listed and the script continues.
  - Static: resample count, bootstrap seed, interval level and verdict rule are read from the criteria file passed by `--criteria`. None is typed in the script.
  - Gate: M1 exit 4 and 5.
  - Depends on: M1-04, M1-10.
- [x] M1-07 → M1: `tools/analyze.py` figures and `tools/plot_style.py` (developer, U3, DESIGN §6.7)
  - Static: `plot_style.py` holds the arm → color map (`cpfa` gray) and the font list of `rules/figures.md` §5. Every figure imports it.
  - Static: `fig_boxplot_3dist`: 3 distributions on one x axis, `cpfa` gray and `qmap` colored, 50 points overlaid. % improvement and interval above each pair.
  - Static: `fig_paired_diff`: mean paired difference per distribution, 95 % interval, zero line. `fig_branch_shares`: departures per branch, both arms.
  - Static: legend outside, above the axes (`fig.legend(loc="outside upper center")`, `layout="constrained"`). Mock titles contain "MOCK DATA".
  - Gate: M1 exit 4. Main session opens each PNG and checks no overlap.
  - Depends on: M1-06.
- [x] M1-08 → M1: `tools/report.py` (developer, U4)
  - Static: `--phase <name>` reads saved outputs only (manifests, `runs.csv`, check and analyze logs, figures). No number is typed into the script.
  - Static: one report per stage with the fields of `.claude/CLAUDE.md` "System build phasing", one figure and one table.
  - Static: a stage with no saved output is reported as skipped with the reason. The script continues.
  - Static: `index.html` links every stage report and uses `skills/html-theme/theme.css`.
  - Gate: M1 exit 7. Main session renders `index.html` with the `rules/answering.md` §3 Chrome command.
  - Depends on: M1-07.
- [x] M1-09 → M1: M1 gate run (main session)
  - Gate: M1 exit 1 to 7 run in order. Command lines and exit codes go into `results/mock/mvp1/gate_log.txt`.
  - Depends on: M1-01 to M1-08, M1-10.
  - AC PARTIALLY MET (cycle 1 review, N1): cut last line, exit 7 before exit 6, no PLAN command form. Open in M1-14.
- [x] M1-10 → M1: mock criteria file `prereg/S3_eval_MOCK.json` (data-analyst)
  - Static: same keys as DESIGN §6.2 items 1 to 8, values from DESIGN §6.2. Top-level `"mock": true` and "MOCK" in its title field.
  - Static: M4-05 later writes the real `prereg/S3_eval.json` with the same keys. The mock file is never cited by a real verdict.
  - Depends on: none.

### Tactic: recover approach 0, one fix round then one gate run (kill: K1, a second gate ISSUE)

Plan: `results/reviews/M1_recover_architect.md` §6. Cases and AC lines: `results/reviews/M1_recover_analyst.md`.

- [x] M1-11 → M1: DESIGN contract fixes (system-architect, N5, N9)
  - Static: every row of architect §5 is applied. DESIGN §0 quotes the `PLAN.md` mission block.
  - Static: DESIGN §6.5 lists 45 columns. `n_block_tour`, `n_block_cells_reached` sit after `n_spiral_start`.
  - Static: DESIGN §6.4 holds the D-038 isolation rule as one bullet.
  - Static: `grep -nE 'report\.html|results/bench/bench\.csv|No .PLAN\.md. exists|\| S0 to S5 \||loop functions, 12 hex\)' DESIGN.md` exits 1.
  - Depends on: D-038, D-039.
- [x] M1-12 → M1: mock criteria file `prereg/S1_headroom_MOCK.json` (data-analyst)
  - Static: its keys equal the keys of `prereg/S1_headroom.json`. Only `mock` (`true`) and `title` (holds "MOCK") differ in value.
  - Static: `git diff prereg/S1_headroom.json` is empty.
  - Depends on: D-039.
- [x] M1-13 → M1: one developer round: B1, B2, B3, B4, T6 columns, N7 (developer)
  - Scope: architect §6 step 2, §2 (B3 rule), §3 (mock sets S0, S0det, S2, `configs.csv`), §4 (T6). Bootstrap cases: analyst §1.4.
  - Static: `grep -n 'def out_kind_refusal' tools/*.py` prints exactly 1 line, in `tools/run_io.py`. This AC fixes the function name.
  - Static: `grep -n 'is_relative_to' tools/*.py` prints exactly 1 line, inside that function. `collect_runs.out_guard` calls it.
  - Static: callers are `collect_runs.py`, `analyze.py` (set, `--headroom`, `--bench`), `invariance.py` root mode, `report.py`. Each calls it before any mkdir.
  - Static: B1 check text of analyst §3 holds for the S3 verdict, `G1_verdict.json` and `headroom.json` writers. `invariance.json` records `invariance.py` and `run_io.py` shas.
  - Static: the 4 stale sentences of analyst §3 (`analyze.py:9`, `:14`, `analyze_io.py:65`, `analyze_modes.py:4`) are rewritten to be true.
  - Scope: where architect step 2 and analyst §3 differ on the B1 module list, analyst §3 holds.
  - Static: M1-06 `--selfcheck` lines (cases A to D, range guard) are in the code. The run checks are in M1-14 (developers never run).
  - Static: the 5 surviving mutants of `results/reviews/M1_gate.md` §3 B2 are written as scratchpad patch notes for M1-14.
  - Static: `schema.RUNS_COLUMNS` has 45 names. Its order equals DESIGN §6.5 (program diff, empty). `METRICS_KEYS` adds the 2 T6 keys after `n_spiral_start`.
  - Static: `check_runs.py` refuses one of the 2 T6 values set and the other null. It refuses `n_block_cells_reached` > 4 · `n_block_tour`.
  - Static: no `mock/runs` file is edited by hand. The twice-run identity check is in M1-14.
  - Static: `report.py` has 7 stages in the architect §1 order. Per-stage kind replaces the fixed `True` and `_MOCK` (N7). Stage 7 Why says M3.
  - Static: the index title names the phase passed by `--phase`. `fig_paired_diff_MOCK.png` and `fig_branch_shares_MOCK.png` are linked from a stage page (N7).
  - Static: `tools/schema.py:84` and `:121` stale comments are removed or corrected.
  - Depends on: M1-11, M1-12, a D-row for the B1 module list (analyst §3 B1-a or B1-b) and the range guard (analyst §1.3 G-a).
- [x] M1-14 → M1: M1 gate re-run, cycle 2 (main session)
  - Gate, first, on a scratchpad copy: architect §6 step 2 checks 3, 4 and 6. `--selfcheck` exits 0 on the new code. Each of the 5 mutants makes it exit 1. `make_mock_runs.py` twice gives identical files (`diff -rq`). A disagreeing hand value goes back to data-analyst (analyst §1.5). A surviving mutant sends M1-13 back to the developer.
  - Gate: architect §6 step 3 items 0 to 11, in that order, with the exit codes written there. This runs M1 exit 1 to 12.
  - Gate: item 0 renames `mock/runs/` to `mock/x_runs_v2/` and `results/mock/` to `results/x_mock_v2/`. No `rm`.
  - Gate: item 9 renames `results/real/bench/G1_verdict.json` to `x_G1_verdict_v1.json` first. A changed `G1` value gets a root-cause memo.
  - Gate: a failed item gets a root-cause memo next to the gate log. The gate review still runs (M1 exit 13).
  - Depends on: M1-13.

- [x] M1-15 → M1: approach 1 fixes (developer, D-042)
  - Static: C2 fixed in `tools/report_common.py` `bar_figure`: no x-label overlap in any stage figure with the 7 mock sets (rendered PNG checked).
  - Static: N11 `invariance.py` refuses a mock output name without `_MOCK`. N13 `fig_paired_diff_MOCK.png` and `fig_branch_shares_MOCK.png` are linked from stage 6.
  - Depends on: M1-14.
- [x] M1-16 → M1: M1 gate re-run, approach 1 cycle 1 (main session, D-042) (AC PARTIALLY MET: breakage output filtered with head -3, N14; see M1-17)
  - Gate: architect §6 step 3 items 0 to 11 in that order, full command lines with `OMP_NUM_THREADS=1 timeout 300`, no truncated output, every stage page rendered and read. Old outputs renamed `mock/x_runs_v3/`, `results/x_mock_v3/`.
  - Then reviewer, `cycle 1/2; recovery 1/2`.
  - Depends on: M1-15.
- [x] M1-17 → M2: breakage and gate scripts log whole output, no grep or head filter (main session, M1 review N14). Applies from the M2 gate on.
- N15 (open item): PLAN stub and exit 12, 13 wording refreshed at M1 close (main session, 2026-11-16).
- N16 (open item): M1 exit 11 compared G1 with x_G1_verdict_v2.json, not v1; both pass. Accepted.
- N17 (open item): figure captions lack "Source:" in 2 places; invariance.py docstring stale. Folded into M2-12.
- N10 (open item, non-blocking): a level 0.90 mutant passes `--selfcheck`, since hand cases B and C hold for 0.8906 to 0.9785. Accepted limit (D-040 G-a); M4-05 fixes the real level.

### Open items from the M1 cycle 1 review (non-blocking)

- N9: 7 Evidence cells name an owner message or a developer report, not a file path (`DECISIONS.md` lines 26, 30, 31, 38, 41, 43, 45). The main session gives a path. Then pm appends a correcting row (`rules/docs.md` §8).
- N9: the M1 date (2026-11-14) has passed. A new date needs a D-row. Not moved here.
- N9: mission and vision lines are tagged "Fable, owner-delegated". Reported for the owner's view.
- `prereg/S3_eval_MOCK.json` `"schema_version": 1` is the file's own version. data-analyst names the key clearly in the next criteria file (architect §5).

## M2: MVP2 baseline slice (by 2026-11-18)

### M2 exit (runnable, runner: main session)

Cycle 1/2 gave ISSUE (`results/reviews/M2_gate.md`). Recover approach 0 extends this exit with items 10 and 11 (D-044). No old item is removed or loosened.

0. Precondition: `prereg/S0_invariance.json` and `prereg/S1_headroom.json` are committed and their D-row exists (M2-08).
1. `build_ours/` builds from `src/` with the same configure command used for `build_baseline/`, with no error.
2. Determinism: `make_runs.py --set S0det --arm vendor --dist random --seeds 3001 --repeat 2`, then `run_argos.py runs/S0det`. Then `invariance.py --determinism` on the 2 runs exits 0.
3. S0: `make_runs.py --set S0 --arm vendor,cpfa --seeds 3001-3005`, then `run_argos.py runs/S0`. `invariance.py runs/S0 --out results/real/S0/invariance.json` reports 15 of 15 pairs equal.
4. S1: `make_runs.py --set S1 --arm cpfa --seeds 1001-1030`, then `run_argos.py runs/S1` (90 runs). `check_runs.py runs/S1` exits 0 with `check_runs.py` and `schema.py` unchanged since M1, except the D-043 final-step WARN rule.
5. `collect_runs.py runs --out results/real/runs.csv` writes one row per run under `runs/` (S0det 2, S0 30, S1 90).
6. `analyze.py --headroom results/real/runs.csv` writes `results/real/S1/headroom.json` (Table 8 readings, σ per distribution).
7. `analyze.py --set S3 --criteria prereg/S3_eval_MOCK.json results/real/runs.csv` exits nonzero (mock criteria on real rows, D-038), and no `verdict*.json` appears under `results/real/` (D-041).
8. `report.py --phase mvp2` writes the stage reports and `results/real/mvp2/index.html`.
9. Gate review: reviewer, `cycle 1/2; recovery 0/2`.
10. B1 mock gap (D-043 rule on mock data, D-044). After `make_mock_runs.py` re-writes `mock/runs/`:
    - `check_runs.py mock/runs` exits 0 and prints at least 1 `WARN` line for a score minus last per-minute gap of 1 to 3.
    - On a scratchpad copy of that mock run, a gap of 4 makes `check_runs.py` exit nonzero and name the score. A gap of −1 does the same.
    - `DESIGN.md` §6.6 item 2 states the D-043 rule (bound 3, WARN, else FAIL).
11. N2 different builds. `invariance.py runs/S0` refuses a pair whose 2 arms carry the same `lib_sha`. Breakage on a scratchpad copy: one `cpfa` manifest given the vendor `lib_sha` makes it exit nonzero and name the pair. Mock S0 still reports 15 of 15 (M1 exit 8).
- Kill R1: exit 2 fails → stop, root-cause memo, no paired design until fixed.
- Kill R2: exit 3 has any mismatch → no S3 run until fixed.
- A schema change needed by real code sends that slice back to M1 (bump `schema_version`, regenerate the mock).

### Tactic: copy the vendor once, add a switch that does nothing when off (kill: build fails after 2 fix cycles on the BCM §6 risks)

- [x] M2-01 → M2: `src/` copy, CMake fixes, `patches/ours.diff`, `CHANGELOG.md` (developer, U5 part 1)
  - Static: `src/` is a copy of `vendor/Collision_Free_CPFA/` `source/`, `CMakeLists.txt` and `experiments/Random_CPFA_r24_tag256_10by10.xml`. No vendor file is edited.
  - Static: no build edit up front. The vendor tree already built in `build_baseline/`. Build edits from BCM §6 are made only after M2 exit 1 fails, each with a WHY comment.
  - Static: the main session passes the `build_baseline/` configure command in the dispatch. The task writes it into `src/BUILD.md` for `build_ours/`.
  - Static: `patches/ours.diff` = `diff -ru` of vendor vs `src/`. It is empty at this point, except new files.
  - Static: `CHANGELOG.md` is one table (`rules/measurement.md` §2.2) with a `v1` row. `CODE_VERSION` constant in `CPFA_loop_functions.cpp`.
  - Gate: M2 exit 1.
  - Depends on: none.
- [x] M2-02 → M2: switch plumbing and new parameters (developer, U5 part 2, DESIGN §4.1)
  - Static: `<CPFA>` attribute `InformedSearch` read with `GetNodeAttributeOrDefault`, default `0`. Every DESIGN Table 6 parameter is read the same way with its start value.
  - Static: with the switch off, no new code draws random numbers. Grep `RNG->` and `CreateCategory` in the added lines of `patches/ours.diff`: every match sits inside an `if (InformedSearch)` block. The vendor draws are `RNG->Uniform` and `RNG->Gaussian` (`ctrl.cpp:259` to `792`, `lf.cpp:356` to `481`).
  - Static: with the switch off, `Returning()` decision order and `SetRandomSearchLocation()` match the vendor lines (`ctrl.cpp:526-544`, `ctrl.cpp:578-605`) byte for byte in the diff.
  - Gate: M2 exit 3.
  - Depends on: M2-01.
- [x] M2-03 → M2: run logger (developer, U5 part 3, DESIGN §5.1)
  - Static: the loop functions write `queries.csv` with `schema` columns in both switch states. In `cpfa`, one row per nest decision with `branch` set, cost columns empty.
  - Static: `branch` values `fidelity`, `pheromone`, `random` come from the existing `Returning()` branches (`ctrl.cpp:530`, `535`, `542`). Logging reads state only.
  - Static: in our build, `points.csv` holds `kind = pickup` rows in both switch states. `visit` rows stay empty when the switch is off (D-030, D-034 item 4).
  - Static: at run end, the loop functions print one `stdout.log` line that starts with `schema.METRICS_TAG`. It holds swarm totals of `travelingTime` and `searchingTime` (`ctrl.h:69-70`, in ticks), the departure count and `layout_sha`.
  - Static: `layout_sha` = sha256[:12] of the initial `FoodList` (`lf.h:116`) after layout, read only, in both switch states.
  - Static: the C++ code never writes `manifest.json`. `run_argos.py` (M2-05) is the one writer.
  - Static: logging never draws random numbers and never writes state a controller reads (DESIGN §4.1).
  - Gate: M2 exit 3 and 4.
  - Depends on: M2-02.
- [x] M2-04 → M2: `tools/make_runs.py` (developer, U6 part 1)
  - Static: flags `--set`, `--arm` (comma list), `--dist` (default all 3), `--seeds` (list or range), `--repeat` (S0det only). Any set outside `schema.SETS` is refused.
  - Static: `--set <set> --arm <arm>` writes `runs/<set>/<runid>/run.argos` from `xml10` with: `FoodDistribution` 0, 1, 2 per distribution, `MaxSimTimeInSeconds="720"`, `NestRadius` per D-006, `random_seed` per run, `length="0"`.
  - Static: library paths are absolute, to `build_ours/` or `build_baseline/`.
  - Static: seeds 0 and 1 are refused. Tuning and evaluation seed blocks never overlap (DESIGN §6.1).
  - Static: the `vendor` arm file carries no attribute our build adds (DESIGN §10 open item), unless M2-10 shows beta59 accepts them.
  - Depends on: M1-02, M2-01.
- [x] M2-05 → M2: `tools/run_argos.py` (developer, U6 part 2)
  - Static: runs one folder at a time: creates `results/`, calls `timeout 120 argos3 -n -c run.argos` with the run folder as working directory, saves `stdout.log`.
  - Static: parses the score by `schema.SCORE_PATTERN`, not "last line". Converts the vendor `ForageData.txt` to `forage_per_minute.csv`.
  - Static: the only writer of `manifest.json`, with all `schema.MANIFEST_KEYS`. `nest_radius_eff` parsed from the `NestRadius=` log line (`lf.cpp:112`). `lib_sha` = sha256[:12] of both libraries.
  - Static: parses the `schema.METRICS_TAG` line. `travel_s`, `search_s` = ticks / `ticks_per_second` read from `run.argos` (32 in `xml10`).
  - Static: for `arm = vendor`, writes header-only `queries.csv` and `points.csv`. `layout_sha` and the time totals stay empty (the vendor prints no tag line).
  - Static: exempt from the 300 s Python cap. Form: `OMP_NUM_THREADS=1 uv run python tools/run_argos.py <root>`. Each `argos3` call has its own `timeout 120`.
  - Static: exits nonzero if a library is missing. Runs are sequential, no worker pool.
  - Gate: M2 exit 2 to 4.
  - Depends on: M2-04.
- [x] M2-06 → M2: `tools/invariance.py` (developer, U7, DESIGN §4.3)
  - Static: `--determinism <run_a> <run_b>` compares collected and every per-minute row.
  - Static: `<root>` pairs vendor and `cpfa` runs by (distribution, seed) and writes `results/real/S0/invariance.json` with each pair and a pass count.
  - Static: exits nonzero on any mismatch and names the pair and the first differing minute.
  - Gate: M2 exit 2 and 3. Breakage: a scratchpad copy with one edited per-minute row fails.
  - Depends on: M2-05.
- [x] M2-07 → M2: pre-registrations `prereg/S0_invariance.json`, `prereg/S1_headroom.json` (data-analyst)
  - Static: each file has the 4 lines of `rules/measurement.md` §1 (metric, threshold, contrast, failure condition) and names its goal or RQ.
  - Static: `S1_headroom.json` copies DESIGN Table 8 readings and actions, plus the R4 and R13 round-1 rules, word for word.
  - Depends on: none.
- [x] M2-08 → M2: D-row for the S0 and S1 pre-registrations (product-manager)
  - Static: one `DECISIONS.md` row cites both file paths before any S0 or S1 run.
  - Depends on: M2-07.
- [x] M2-09 → M2: `analyze.py --headroom` (developer)
  - Static: reads `runs.csv` S1 rows only. Writes `results/real/S1/headroom.json`: `share_random` per distribution, `search_s / travel_s`, σ of `collected`, and the Table 8 action that fires.
  - Static: thresholds are read from `prereg/S1_headroom.json`, never typed in the script.
  - Gate: M2 exit 6.
  - Depends on: M1-06, M2-07.
- [ ] M2-14 → M3: remove remaining quoted RUNS_COLUMNS literals from analyze*.py, invariance.py, report_stages.py (developer, M2-12 finding; M1-02 grep)
- [x] M2-13 → M2: `report.py --phase mvp2` with 7 real stages (build, determinism, invariance, S1 check, collect, headroom, S3 guard), missing input = skipped (developer; gap found before the M2 gate: M2 exit 8 had no task)
  - Static: `report.py --phase mvp2` on a scratchpad real-kind copy writes index.html and 7 stage pages, no `_MOCK` in names (D-038).
  - Depends on: M2-12.
- [x] M2-12 → M2: column literals out of `tools/run_argos.py` (developer, M1 review N4)
  - Static: the `tools/run_argos.py` literals (`"n_departures"`, `"layout_sha"`, `"n_crowd_switch"`, `"n_halo_dropped"`, `"n_giveup"`, `"n_spiral_start"`, `"nest_radius_xml"`, `"nest_radius_eff"`, `"wall_s"`) come from `schema.py` names.
  - Static: the M1-02 grep passes: each name of `RUNS_COLUMNS` as a quoted literal in `tools/*.py` matches only `schema.py`.
  - Depends on: M1-13 (same file, T6 edit).
- [x] M2-10 → M2: M2 gate run (main session) (AC PARTIALLY MET: second Gate line has no record, N11; see M2-18)
  - Gate: M2 exit 0 to 8 in order. S0 is 30 runs. S0det is 2 runs. S1 is 90 runs. Log to `results/real/mvp2/gate_log.txt`.
  - Gate: records whether the vendor build accepts our attributes (DESIGN §10).
  - Depends on: M2-01 to M2-09, M2-12, M1 gate PASS.
- [x] M2-11 → M2 → RQ1: headroom memo (data-analyst)
  - Static: `results/real/S1/headroom_memo.md` names the Table 8 action that fired, with paths to `headroom.json`. No retyped number.
  - Depends on: M2-10.

### Tactic: recover approach 0, one fix round then one gate run (kill: K1, a second gate ISSUE)

Review: `results/reviews/M2_gate.md` (cycle 1/2 ISSUE, B1 and N1 to N13). Handling: D-044. No architect plan file exists for this round. D-044 and the review "To close" text are the plan.

- [x] M2-15 → M2: one developer round: B1 mock gap, N1, N2, N3, N4, N6, N7 (developer)
  - Static B1: `make_mock_runs.py` writes at least 1 mock run whose score line minus last `forage_per_minute.csv` row is 1 to 3, and all other mock runs keep gap 0. The generator makes it. No `mock/runs` file is edited by hand. Run count stays 428 (M1 exit 1).
  - Static B1: the gap run is not in mock S0 or S0det, so M1 exits 8 and 9 still compare equal runs.
  - Static N1: `invariance.py` root mode writes per pair the `prereg/S0_invariance.json` `output.per_pair_fields`: `distribution`, `seed`, `collected_vendor`, `collected_cpfa`, `first_differing_minute`, `equal`. It also writes the criteria file path and its sha256 (`rules/measurement.md` §4.1).
  - Static N1: the mock twin `invariance_MOCK.json` keeps the same keys. `prereg/` holds no `S0_invariance_MOCK.json` (checked 2026-11-16). The developer names the criteria path the mock output records, in the report.
  - Static N2: `invariance.py` root mode refuses a pair whose vendor and `cpfa` manifests carry the same `lib_sha` (controller or loop). The same check runs on mock and real. Mock S0 pairs carry arm-distinct marked `lib_sha` values (`MOCK_MARK` based, set in `make_mock_runs.py`), so M1 exit 8 still gives 15 of 15. `check_runs.py` skips `lib_sha` for mock runs (`check_runs.py:139`), so it needs no edit.
  - Static N3: new manifests pin the recorder: `params.tool_sha` (`run_argos`, `make_runs`, `schema`, 12 hex each) and `params.tools_dirty` (`tools/run_argos.py:12`). Mock manifests carry the same keys (`make_mock_runs.py` `TOOL_NAMES`). The 122 saved manifests are not edited. Whether these keys change the contract is M2-19 (architect).
  - Static N4: `run_argos.py` strips terminal colour codes before it writes `env.argos`. The 122 saved manifests are not edited. The real-only key `params.cpfa_attributes` is listed in the report for the architect.
  - Static B1 and N6: the mvp1 check stage page (`report.py --phase mvp1`) shows the `WARN` line count of the mock `check_runs.py` output in its "what was bad or good" field. The mvp2 stage 4 page does the same for `check_S1.log`.
  - Static N7: stage 7 figure axis matches what it draws. Stage 2 names `x_gate_log_pass1.txt` item 2b as the source of the 2 runs. Stage 6 figure shows `search_travel_ratio` (the pre-registered primary metric), and prints `share_random` with 4 decimals. Stages 1, 2 and 7 give input counts.
  - Static: `schema.py` and `check_runs.py` have no diff. If a fix needs either, the developer stops and hands it back (M2 exit 4). `results/real/` outputs are not edited (M2-17 re-runs them).
  - Static: developers never run. Every run check is a Gate line in M2-17.
  - Depends on: D-044.
- [x] M2-16 → M2 → RQ1: N10 sensitivity, N13, N5 memo fix (data-analyst)
  - Static N10: `results/real/S1/headroom_prereg_rule.json` (D-045 evidence) names the script that wrote it and gives the S1 Table 8 readings under the original rule: runs with score minus last per-minute row ≠ 0 do not pass `check_runs.py` (the rule at S1 run time). Beside it, the D-043 reading from `headroom.json`.
  - Static N10: it states per distribution whether the `failure_condition.incomplete` clause of `prereg/S1_headroom.json` fires under the original rule, and whether any Table 8 action differs. If any differs, the original-rule reading governs (D-044). Numbers come from saved files only (`runs.csv`, manifests, `forage_per_minute.csv`).
  - Static N10: `git diff prereg/S1_headroom.json results/real/S1/headroom.json` is empty.
  - Static N13: a section "N13" in `results/real/S1/headroom_memo.md` lists the options (the tool consults `check_runs.py`, or the clause rests on the gate order) with a pick. No `analyze*.py` edit in this row. A code change needs a D-row first, then its own row.
  - Static N5: `results/real/mvp2/root_cause_item4c.md` gives the gap count over all 122 runs (S1, S0, S0det) from saved outputs, and the derivation or the label "chosen with margin, no derivation" for the bound 3.
  - Depends on: D-044.
- [x] M2-17 → M2: M2 gate re-run, cycle 2 (main session)
  - Gate, first: renames, no `rm`. `mock/runs/` → `mock/x_runs_v4/`. `results/mock/` → `results/x_mock_v4/`. `results/real/S0/invariance.json` → `x_invariance_v1.json`. `results/real/mvp2/gate_log.txt` → `x_gate_log_cycle1.txt`.
  - Gate: M1 exits 1 to 10 re-run in order on the new mock and pass, logged whole to `results/mock/mvp1/gate_log.txt` (M1 exit 12 path). M1 exit 2 shows the gap run as `WARN`. The mvp1 check stage page shows it, rendered and read.
  - Gate: M2 exit 10 (mock gap WARN, gap 4 and gap −1 breakage on scratchpad copies) and M2 exit 11 (same-build breakage).
  - Gate: M2 exit 3 re-run. `invariance.json` meets the `prereg/S0_invariance.json` `output` clause (N1): per-pair fields, criteria path and sha256. 15 of 15.
  - Gate: `check_runs.py runs/S0` and `runs/S0det` run and logged (N5). The exit-4 evidence line is `git diff 5d42dd1 HEAD -- tools/check_runs.py tools/schema.py`, logged whole.
  - Gate: `runs.csv` and `S1/headroom.json` re-run byte-equal, unless a D-row changes their code first.
  - Gate: the script named in `results/real/S1/headroom_prereg_rule.json` re-run. Its output equals the saved file (`cmp`).
  - Gate: `report.py --phase mvp2` re-written. Pages rendered and read. M2-18 record in the gate log.
  - Gate: log to `results/real/mvp2/gate_log.txt`, whole output (M1-17). A failed item gets a root-cause memo.
  - Then reviewer, `cycle 2/2; recovery 0/2`. A second ISSUE fires K1 (`skills/recover`).
  - Depends on: M2-15, M2-16. M2-18 is written in this gate log.
- [x] M2-18 → M2: record of the M2-10 second Gate line, vendor attributes (main session, N11)
  - Gate: the M2-17 gate log has one line: "vendor attributes: not tested. The vendor arm ran without our attributes (M2-04 static AC). Evidence: vendor `run.argos` files carry no added attribute (`results/reviews/M2_gate.md` §5)."
  - Static: `DESIGN.md` §10 line 800 open item is closed by system-architect with the same words, or stays open with a pointer to this record (M2-19).
  - Depends on: none.
- [x] M2-19 → M2: architect notes from the M2 review: N3 pin key, N4 manifest key difference, N12, DESIGN §10 vendor attributes (system-architect)
  - Static N3: `DESIGN.md` states how the recorder `tools/run_argos.py` is pinned in a manifest. If that needs a new key, the DESIGN text marks it as a schema change that goes back to M1 (M2 exit last bullet).
  - Static N4: `DESIGN.md` §6 says whether `params.cpfa_attributes` (real only) and `params.mock_generator_seed` (mock only) are allowed differences of the single contract.
  - Static N12: M3 exit 6 (S0v2) names the build change it tests, since S0 already ran on v3 with the M3 hooks.
  - Static N11: `DESIGN.md` §10 line 800 is closed as "not tested, vendor arm runs without the attributes" or points to M2-18.
  - Static: these are DESIGN text edits only. A schema change is not made in this row.
  - Depends on: none. Done before the M3 runs (D-044).

### Open items from the M2 cycle 1 review (non-blocking)

- N10 (open item, owner-level, handled by D-044): D-043 changed what "passes check_runs.py" means after the S1 run. Handling: M2-16 reports the reading under the original rule beside the D-043 reading. The original rule governs if they differ. `prereg/S1_headroom.json` is not edited. D-045 records the consequence (powerlaw `not_evaluated`, `results/real/S1/headroom_prereg_rule.json`). Not resolved at owner level. It is reported to the owner in the next summary (`results/reviews/M2_gate.md` N10).
- N10 (open item, owner report): D-043 cites the owner's delegation as repo-root `CLAUDE.md` 2026-11-12. The `DECISIONS.md` header dates that rule 2026-11-12. The repo-root line is dated 2026-11-10, under the `01_pheromone` lines. Reported to the owner in the next summary.

## M3: MVP3 map and benchmark (by 2026-11-21)

### M3 exit (runnable, runner: main session)

0. Precondition: `prereg/G1_bench.json` is committed and its D-row exists (M3-10).
1. `build_ours/` builds `visit_map`, `bench_visit_map` and the hooked controller with no error.
2. `OMP_NUM_THREADS=1 timeout 300 build_ours/.../bench_visit_map --out results/real/bench/bench.csv` writes rows for arenas 10 to 320 m.
3. A and B equivalence holds on every query (benchmark exit 0).
4. `analyze.py --bench --criteria prereg/G1_bench.json` writes `fig_cost_vs_arena.png` and `G1_verdict.json` under `results/real/bench/`.
5. `make_runs.py --set SMK --arm qmap --seeds 1001`, then `run_argos.py runs/SMK`: 3 runs, one per distribution, start values. `check_runs.py runs/SMK` exits 0.
6. `make_runs.py --set S0v2 --arm vendor,cpfa --seeds 3001-3005` on the new build, then `run_argos.py runs/S0v2`. `invariance.py runs/S0v2 --out results/real/S0v2/invariance.json` reports 15 of 15.
7. `report.py --phase mvp3` writes `results/real/mvp3/index.html`.
8. Gate review: reviewer, `cycle 1/2; recovery 0/2`.
- Kill R6: exit 3 fails on 2026-11-21 → ship A behind the same interface, D-row.

### Tactic: one pure map module, two structures, one query rule (kill: R6 above)

- [x] M3-01 → M3: `visit_map` interface and option A (developer, U8 part 1)
  - Static: `src/source/InformedSearch/visit_map.{h,cpp}` include no ARGoS header (grep `argos3` returns nothing).
  - Static: one interface: `InsertBatch`, `Reserve`, `NearestAvailable`, `Clear`, size getters, an operation counter.
  - Static: A = fine uniform grid, ring search. Query rule of DESIGN §3.1 (box distance, row then column tie, cell centre, nest disk and forage range excluded).
  - Depends on: none (may start during M1).
- [x] M3-02 → M3: option B region quadtree (developer, U8 part 2, DESIGN §3.3)
  - Static: node = 16 bytes (`first_child`, `t_last`, `t_res_until`, `a_min`). Insert splits, sets `t_last`, recomputes `a_min`, merges per §3.3.
  - Static: `NearestAvailable` is best-first by box distance, skips `a_min > now`, applies the same tie rule as A.
  - Static: merge can be switched off (benchmark structure 6).
  - Depends on: M3-01.
- [x] M3-03 → M3: `bench_visit_map` (developer, U9, DESIGN §5.2)
  - Static: links only `visit_map`. Structures 1 to 6 of DESIGN §5.2 behind one interface.
  - Static: synthetic generator (200 robots, 20 trips, 100 points per trip, fixed seed) and `points.csv` replay.
  - Static: writes the §5.2 output columns. Exits nonzero if A and B return a different cell for any query.
  - Static: CMake target in `src/`, built into `build_ours/`.
  - Depends on: M3-02.
- [x] M3-04 → M3 → G1, RQ2: `prereg/G1_bench.json` (data-analyst)
  - Static: G1 lines 1 to 3 of DESIGN §5.2. Which arenas decide G1 ("80 m" or "80 m and larger") follows the D-row of the main session pick (PLAN open item).
  - Static: the 4 lines of `rules/measurement.md` §1. A fail gets a root-cause memo, the line does not move.
  - Depends on: the G1-reading D-row.
- [x] M3-05 → M3: controller hooks (developer, U10, DESIGN §4.2)
  - Static: every hook row of DESIGN §4.2 exists, each inside `if (InformedSearch)`. New flag `isMapTarget`. `isInformed` is not assigned in new code.
  - Static: `SetMapTarget()` queries and reserves. No answer → `SetRandomSearchLocation()` and a `fallback_random` row.
  - Static: the `q_map` draw uses its own `CRandom::CreateCategory` stream.
  - Static: `patches/ours.diff` regenerated. `CHANGELOG.md` gets a `v2` row.
  - Depends on: M2-03, M3-02.
- [~] M3-06 → M3: cost logging and the `qmap` arm in the harness (developer)
  - Static: `queries.csv` fills `nodes_visited`, `nodes_total`, `leaves_total`, `points_inserted_total`, `query_us`, target and `reached` in `qmap` runs. `points.csv` gets every upload.
  - Static: `make_runs.py` accepts `--arm qmap` with a parameter file. `collect_runs.py` fills the cost columns.
  - Depends on: M3-05, M2-05.
- [x] M3-07 → M3: `analyze.py --bench` (developer)
  - Static: reads `bench.csv` only. Writes `fig_cost_vs_arena.png` (log scale) and `G1_verdict.json` with criteria path and sha.
  - Static: thresholds are read from `prereg/G1_bench.json`.
  - Depends on: M3-03, M3-04.
- [ ] M3-08 → M3: M3 gate run (main session)
  - Gate: M3 exit 0 to 7 in order. Log to `results/real/mvp3/gate_log.txt`.
  - Depends on: M3-01 to M3-07, M3-10, M2 gate PASS.
- [ ] M3-09 → M3 → G1: G1 root-cause memo, only if a G1 line fails (data-analyst)
  - Static: `results/real/bench/root_cause.md` names the failed line, the cause and the evidence paths.
  - Depends on: M3-08.
- [x] M3-10 → M3: D-row for `prereg/G1_bench.json` (product-manager)
  - Static: one `DECISIONS.md` row cites the file path and sha before the first benchmark run.
  - Depends on: M3-04.

## M4: tuning, freeze, pre-registration (by 2026-11-23)

### M4 exit (runnable, runner: main session)

1. `results/real/S2/tuning_table.csv` holds every round and candidate (270 runs, or the R10 path).
2. Frozen values are in a `DECISIONS.md` row.
3. `prereg/S3_eval.json`, `S4_sens.json`, `S5_ablation.json` are committed, and their self-check passed, before any S3 run.
4. Gate review: reviewer, `cycle 1/2; recovery 0/2`.
- Kill R10: M3 not done by 2026-11-22 → S2 skipped, start values frozen, D-row.
- These rows are re-cut after the M2 headroom memo (M2-11).

### Tactic: tune only the new parameters on tuning seeds (D-009)

- [ ] M4-01 → M4: `prereg/S2_tuning.json` (data-analyst)
  - Static: DESIGN §6.3 rounds, candidates, metric and tie rule, with the Table 8, R4 and R13 actions fired by `headroom.json`.
  - Depends on: M2-11.
- [ ] M4-08 → M4: D-row for `prereg/S2_tuning.json` (product-manager)
  - Static: one `DECISIONS.md` row cites the file path before round 1.
  - Depends on: M4-01.
- [ ] M4-02 → M4: `tools/tune.py` and `tools/pick.py` (developer, U11)
  - Static: `tune.py --round k` writes the round's candidates as runs on seeds 1001 to 1010. It refuses a candidate that changes more than one parameter from the current best.
  - Static: `pick.py` reads saved runs only and writes `tuning_table.csv` and `pick.json` by the pre-registered rule.
  - Depends on: M3-06, M4-01.
- [ ] M4-03 → M4: S2 rounds 1 to 3 (main session)
  - Gate: each round runs, then `pick.py`. M4 exit 1. `tune.py` uses the `run_argos.py` form (no 300 s cap, `timeout 120` per run).
  - Depends on: M4-02, M4-08, M3 gate PASS.
- [ ] M4-04 → M4: freeze D-row (product-manager)
  - Static: one row with the frozen values and the `pick.json` path. M4 exit 2.
  - Depends on: M4-03.
- [ ] M4-05 → M4 → RQ1, RQ3: `prereg/S3_eval.json`, `S4_sens.json`, `S5_ablation.json` (data-analyst, U12)
  - Static: S3 holds DESIGN §6.2 items 1 to 9. S4 differs only in nest radius (D-006). S5 lists one ablation arm per tactic.
  - Static: S3 names the fewer-pairs rule: N6-a, N6-b (with `n_pairs_min` and its reason) or N6-c of `results/reviews/M1_recover_analyst.md` §2.2. The pick has a D-row before M4-06 starts (M1 review N6).
  - Static: `n_pairs` equals `seeds.last − seeds.first + 1`.
  - Depends on: M4-04.
- [ ] M4-06 → M4: pre-registration stamp and self-check (developer, U12)
  - Static: `make_runs.py` writes `prereg_sha` into every S3, S4, S5 manifest. `analyze.py` refuses a set whose runs carry another sha.
  - Static: `analyze.py --prereg-selfcheck <file>` runs bootstrap cases A to D of `results/reviews/M1_recover_analyst.md` §1.4 with that file's level, resample count and seed, plus the control inputs of `rules/research.md` §7 item 3 (clear gain, identical arms, clear loss). It asserts intervals, not only words. A file outside the §1.3 range fails.
  - Static: deliberate breakage. Each of the 5 interval mutants of `results/reviews/M1_gate.md` §3 makes `--prereg-selfcheck` exit 1 on the real S3 file.
  - Static: `analyze.py` enforces the M4-05 fewer-pairs rule. If the pick is N6-a, it pairs only seeds in the criteria range. `verdict.json` records `n_pairs_expected`, `n_pairs`, `missing_cells` (analyst §2.2).
  - Static: `analyze.py` refuses any value other than the implemented one for each key of analyst §2.3 (exit 1).
  - Depends on: M4-05.
- [ ] M4-07 → M4: self-check run and commit (main session)
  - Gate: `--prereg-selfcheck` exits 0 for each file. Its output is committed with the files. M4 exit 3.
  - Depends on: M4-06.
- [ ] M4-09 → M4: D-row for `prereg/S3_eval.json`, `S4_sens.json`, `S5_ablation.json` (product-manager)
  - Static: one `DECISIONS.md` row cites the 3 paths and shas before any S3 run.
  - Depends on: M4-07.

## M5: evaluation, verdict, report (by 2026-11-27)

### M5 exit (runnable, runner: main session)

1. 300 S3 runs pass `check_runs.py` (G2).
2. `results/real/S3/verdict.json` and `improvement.csv` are committed (G3).
3. A root-cause memo exists for each distribution that is `worse` or `not resolved` (G3).
4. S4 is reported as sensitivity. S5 is reported if run.
5. `report.py --phase final` writes `results/real/final/index.html` with the Vision page items.
6. Project-end review: reviewer, system-architect, data-analyst.
- Kill R7: S4 median run > 60 s → S4 reduced to 20 seeds, D-row.
- Kill R9: `layout_sha` differs across arms → stop S3, root-cause memo.

### Tactic: paired evaluation on fresh seeds, one decision rule (DESIGN §6.2)

- [ ] M5-01 → M5 → G2: S3 runs (main session)
  - Gate: 300 runs, check, then `collect_runs.py runs --out results/real/runs.csv` (all sets in one file). M5 exit 1.
  - Depends on: M4-09.
- [ ] M5-02 → M5 → G3, RQ1: S3 analysis and verdict commit (main session)
  - Gate: `analyze.py --set S3` writes `verdict.json`, `improvement.csv`, figures. M5 exit 2.
  - Depends on: M5-01.
- [ ] M5-03 → M5 → G3: root-cause memos (data-analyst)
  - Static: one `root_cause_<distribution>.md` per non-improving distribution, citing `queries.csv` branch and `reached` evidence by path. M5 exit 3.
  - Depends on: M5-02.
- [ ] M5-04 → M5: S4 runs and analysis (main session)
  - Gate: 300 runs, or 120 under R7. Check, collect, analyze. M5 exit 4.
  - Depends on: M5-02.
- [ ] M5-05 → M5 → RQ3: S5 ablation, only if time remains (main session)
  - Gate: runs per `S5_ablation.json`, then analyze. Skipped → recorded with the reason.
  - Depends on: M5-04.
- [ ] M5-06 → M5: method section prose (sonnet-writer)
  - Static: `results/real/final/method.md` from DESIGN §1, §3.3, §4. No number that is not read from a saved output path.
  - Depends on: M3 gate PASS.
- [ ] M5-07 → M5: `report.py --phase final` (developer, U13)
  - Static: one page with the box plot, paired difference, cost-vs-arena chart, branch shares, `method.md`, memo links and the S4 table.
  - Depends on: M5-03, M5-06.
- [ ] M5-08 → M5: final report build and render check (main session)
  - Gate: M5 exit 5. Chrome render per `rules/answering.md` §3: no horizontal scroll, no overlap.
  - Depends on: M5-07.
- [ ] M5-09 → M5 → G1, G2, G3: goal check and RQ evidence (product-manager)
  - Static: mission block goal lines marked met or not, with paths. `RQ.md` rows get evidence paths.
  - Depends on: M5-08.
