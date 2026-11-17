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

### Closed M1 rows: archived (2026-11-16)

> M1-01 to M1-17 done, 17 rows; M1 closed PASS (approach 1 cycle 1). <!-- ARCHIVE: history-only -->
> Detail: [_archive/tasks.M1-M2.md](./_archive/tasks.M1-M2.md)

- N15 (open item): PLAN stub and exit 12, 13 wording refreshed at M1 close (main session, 2026-11-16).
- N16, N17, N10 (accepted or folded): archived with the rows.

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

### Closed M2 rows: archived (2026-11-16)

> M2-01 to M2-20, M2-22, M2-23 done, 22 rows; M2 closed PASS (cycle 2/2). M2-22 AC PARTIALLY MET, remainder M2-26. M2-20 AC PARTIALLY MET (Gate line unlogged, M3 review N13), remainder in M3-13. <!-- ARCHIVE: history-only -->
> Detail: [_archive/tasks.M1-M2.md](./_archive/tasks.M1-M2.md)

### Rows from the M2 cycle 2 review

Review: `results/reviews/M2_gate.md` "Cycle 2 (2026-11-16)", PASS, non-blocking C1 to C11. Each row tags the milestone whose gate checks it.

- [x] M2-21 → M3: N5 remainder of M2-16, `root_cause_item4c.md` count and bound (data-analyst, review C3)
  - Static: `results/real/mvp2/root_cause_item4c.md` gives the gap count over all 122 real runs (S1, S0, S0det), read from `results/real/S1/prereg_rule_inputs.json`. No retyped number.
  - Static: the bound 3 has a derivation, or the label "chosen with margin, no derivation".
  - Static: `grep -n 'Observed gap: 1 in 1 of 90 runs' results/real/mvp2/root_cause_item4c.md` exits 1.
  - Depends on: none. Done before M3-08.
- [x] M2-24 → M3: headroom memo status lines (data-analyst, review C2)
  - Static: `grep -nE 'not yet run|\*\*pending\*\*|expected equal' results/real/S1/headroom_memo.md` exits 1. Each line names the M2-17 result and its path (`results/real/mvp2/gate_log.txt`).
  - Static: the §2 and §4 D-043 powerlaw rows carry the label "sensitivity (D-043), not governing (D-045)" and link `headroom_prereg_rule.json`.
  - Depends on: none. Done before M3-08.
- [x] M2-25 → M3: `DESIGN.md` §6 manifest key differences (system-architect, review C10)
  - Static: `grep -n 'real runs only' DESIGN.md` exits 1. `DESIGN.md:652` says `params.cpfa_attributes` is in mock and real manifests (N4 fix).
  - Static: the same bullet lists the mock-only key `mock_generator_seed`. It says `params.tool_sha` and `params.tools_dirty` are in mock and real manifests (33 of 33 SMK and S0v2 manifests, `results/reviews/M3_gate.md` "Pinning"; C6 closed there). AC reworded 2026-11-16 (pm, M3 review B2).
  - Static: DESIGN text only. No schema change in this row.
  - Depends on: none. Done before M3-08.
- [x] M2-26 → M3: M2-22 Gate remainder, logged (main session, M3 review B1, D-053)
  - Gate, on scratchpad copies: one real run set to FAIL is dropped with a NOTE.
  - Gate: the real re-run gives per-distribution completeness equal to `results/real/S1/headroom_prereg_rule.json`.
  - Gate: the mock FAIL case runs on a scratchpad copy only, so `check_runs.py mock/runs` still exits 0 (M1 exit 2).
  - Gate: M1 exit 10 re-runs on `mock/runs` (gap run now in mock S2, D-053 (a)) and gives 3 complete distributions.
  - Gate: the real lines go to `results/real/mvp3/gate_log.txt`, the mock lines to `results/mock/mvp1/gate_log.txt`, whole output (M1-17). Runs inside M3-13.
  - Depends on: M3-12.

### Open items from the M2 cycle 2 review (non-blocking)

- C6 (open item, M3 gate): no real manifest carries `params.tool_sha` yet. M3-08 checks it on the SMK and S0v2 manifests (Gate line there). Reviewer found 33 of 33 (`results/reviews/M3_gate.md` "Pinning"). The logged scan is M3-13 (N1).
- C7 (open item, system-architect): the same-build refusal has no breakage line in the M1 chain. The next M1 chain re-run adds one mock same-build breakage line (`results/reviews/M2_gate.md` C2.4 probe).
- C8 (open item, main session): `results/real/S0/x_samebuild_probe.json` is a probe output inside the repo. It already carries `x_`. The owner removes it. Later probes write `--out` to the scratchpad.
- C11 (open item, system-architect): `DESIGN.md:550` §6.2 item 8 still takes the noise line "from S1". D-045 says the S3 `cpfa` arm's own σ. The architect updates item 8 before M4-05.
- C9: fixed at M2 close. `CHANGELOG.md` lines 13 and 25 and M3 exit 6 updated (2026-11-16).
- C5: fixed at M2 close. `PLAN.md` M2 line and stub updated (2026-11-16).
- N10 owner report (M2 cycle 1 open items below) goes to the owner in the next summary (review C2.8).

### Open items from the M2 cycle 1 review (non-blocking)

- N10 (open item, owner-level, handled by D-044): D-043 changed what "passes check_runs.py" means after the S1 run. Handling: M2-16 reports the reading under the original rule beside the D-043 reading. The original rule governs if they differ. `prereg/S1_headroom.json` is not edited. D-045 records the consequence (powerlaw `not_evaluated`, `results/real/S1/headroom_prereg_rule.json`). Not resolved at owner level. It is reported to the owner in the next summary (`results/reviews/M2_gate.md` N10).
- N10 (open item, owner report): D-043 cites the owner's delegation as repo-root `CLAUDE.md` 2026-11-12. The `DECISIONS.md` header dates that rule 2026-11-12. The repo-root line is dated 2026-11-10, under the `01_pheromone` lines. Reported to the owner in the next summary.

## M3: MVP3 map and benchmark (by 2026-11-21)

### M3 exit (runnable, runner: main session)

Cycle 1/2 gave ISSUE (`results/reviews/M3_gate.md`). Recover approach 0 extends this exit with items 9 to 12 (D-053). No old item is removed or loosened.

0. Precondition: `prereg/G1_bench.json` is committed and its D-row exists (M3-10).
1. `build_ours/` builds `visit_map`, `bench_visit_map` and the hooked controller with no error.
2. `OMP_NUM_THREADS=1 timeout 300 build_ours/.../bench_visit_map --out results/real/bench/bench.csv` writes rows for arenas 10 to 320 m.
3. A and B equivalence holds on every query (benchmark exit 0).
4. `analyze.py --bench --criteria prereg/G1_bench.json` writes `fig_cost_vs_arena.png` and `G1_verdict.json` under `results/real/bench/`.
5. `make_runs.py --set SMK --arm qmap --seeds 1001`, then `run_argos.py runs/SMK`: 3 runs, one per distribution, start values. `check_runs.py runs/SMK` exits 0.
6. `make_runs.py --set S0v2 --arm vendor,cpfa --seeds 3001-3005` on the build at the `prereg/S2_tuning.json` cut-off (every `src/` change after v3, or a repeat of S0 if none, reported as such, `DESIGN.md:753`), then `run_argos.py runs/S0v2`. `invariance.py runs/S0v2 --out results/real/S0v2/invariance.json` reports 15 of 15.
7. `report.py --phase mvp3` writes `results/real/mvp3/index.html`.
8. Gate review: reviewer, `cycle 1/2; recovery 0/2`.
9. Collect (N11). After exit 5 and before exit 7: `check_runs.py runs/SMK --write-results` (D-053 (b)), then `collect_runs.py runs --out results/real/runs.csv`. The SMK rows are in `runs.csv`. Rows of sets not re-run in this gate are unchanged.
10. Mock chain (B1, D-053 (a), (b)). After `make_mock_runs.py` re-writes `mock/runs/` and `check_runs.py mock/runs --write-results`:
    - M1 exits 1 to 10 re-run in order and pass, logged whole to `results/mock/mvp1/gate_log.txt`.
    - M1 exit 2 shows the gap run `WARN` in mock S2 (`qmap-s2c90`).
    - M1 exit 10 `headroom_MOCK.json` reports 3 complete distributions.
    - One mock same-build breakage line on a scratchpad copy: `invariance.py` exits nonzero and names the pair (M2 review C7).
    - The M2-26 Gate lines are logged.
11. B2 greps exit 1: the Static grep lines of M2-21, M2-24 and M2-25.
12. Gate review: reviewer, `cycle 2/2; recovery 0/2`. A second ISSUE fires K1 (`skills/recover`).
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
- [x] M3-06 → M3: cost logging and the `qmap` arm in the harness (developer)
  - Static: `queries.csv` fills `nodes_visited`, `nodes_total`, `leaves_total`, `points_inserted_total`, `query_us`, target and `reached` in `qmap` runs. `points.csv` gets every upload.
  - Static: `make_runs.py` accepts `--arm qmap` with a parameter file. `collect_runs.py` fills the cost columns.
  - Depends on: M3-05, M2-05.
- [x] M3-07 → M3: `analyze.py --bench` (developer)
  - Static: reads `bench.csv` only. Writes `fig_cost_vs_arena.png` (log scale) and `G1_verdict.json` with criteria path and sha.
  - Static: thresholds are read from `prereg/G1_bench.json`.
  - Depends on: M3-03, M3-04.
- [x] M3-08 → M3: M3 gate run (main session) (AC PARTIALLY MET: B2 dependencies M2-21, M2-24, M2-25 open; second Gate line, the `tool_sha` scan, has no log line, review N1; see D-053, M3-13)
  - Gate: M3 exit 0 to 7 in order. Log to `results/real/mvp3/gate_log.txt`.
  - Gate: every SMK and S0v2 manifest carries `params.tool_sha` (12 hex per tool) and `params.tools_dirty`. Own scan, logged whole (review C6, `check_runs.py` does not ask for the key).
  - Depends on: M3-01 to M3-07, M3-10, M3-11, M2-14, M2-20, M2-21, M2-22, M2-24, M2-25, M2 gate PASS (2026-11-16).
- [x] M3-09 → M3 → G1: G1 root-cause memo, only if a G1 line fails (data-analyst) (not triggered: G1 passes on all 3 lines, `results/real/bench/G1_verdict.json`, M3 review cycle 2 "Benchmark replay"; closed at M3 close 2026-11-17)
  - Static: `results/real/bench/root_cause.md` names the failed line, the cause and the evidence paths.
  - Depends on: M3-08.
- [x] M3-10 → M3: D-row for `prereg/G1_bench.json` (product-manager)
  - Static: one `DECISIONS.md` row cites the file path and sha before the first benchmark run.
  - Depends on: M3-04.
- [x] M3-11 → M3: `report.py --phase mvp3` with 6 real stages (developer; M3 exit 7 had no task)
  - Static: `tools/report.py` `PHASE_KIND`, `PHASE_TITLE` and the stage tuple (`:185`) gain `mvp3`, kind real. Stages in this order: build, benchmark (`bench.csv`), A and B equivalence (benchmark exit code), G1 verdict (`G1_verdict.json`, `fig_cost_vs_arena.png`), SMK smoke check (`check_runs.py runs/SMK` output), S0v2 invariance (`results/real/S0v2/invariance.json`).
  - Static: each stage page has the fields of `.claude/CLAUDE.md` "System build phasing", one figure and one table. Numbers are read from saved outputs only.
  - Static: a missing input gives a "skipped" stage with the reason. The script continues and still writes `results/real/mvp3/index.html`.
  - Static: no output name ends `_MOCK` (D-038). Mock roots are refused by the existing out guard (`run_io.out_kind_refusal`).
  - Gate: M3 exit 7. The main session renders the index and each stage page (`rules/answering.md` §3 command) and reads them.
  - Depends on: M2-13 (same file).

### Tactic: recover approach 0, one fix round then one gate run (kill: K1, a second gate ISSUE)

Review: `results/reviews/M3_gate.md` (cycle 1/2 ISSUE, B1, B2, N1 to N14). Handling: D-053. Doc rows of B2: M2-21, M2-24, M2-25. M2-22 remainder: M2-26.

- [x] M3-12 → M3: one developer round: D-053 B1 (a) and (c), N2 reason, N5, N6, N14 mock side (developer)
  - Static B1 (a): `tools/make_mock_runs.py` `GAP_RUN` sits in set S2, arm `qmap-s2c90`. No mock S0, S0det or S1 run carries a gap. Run count stays 428 (M1 exit 1).
  - Static B1 (c): `invariance.py` compares every run of a pair with no check-result filter. Its json has `warn_runs`, read from each run's `check_result.json` (D-053 (c)).
  - Static N5: `grep -rn 'replay cell' tools/` exits 1. Stage 3 and index text say the 18 cases are synthetic.
  - Static N6: stage 6 shows `code_version` and `lib_sha` of the tested build and the `WARN` lines of `check_S0v2.log`. Stage 5 shows a cost column. Stage 2 chart uses a log axis.
  - Static N2: `tools/make_runs.py` writes the reason a SMK manifest has a null `prereg_sha` (`make_runs.py:192`). The D-row for N2 is M3-15.
  - Static N14: mock `fallback_random` rows leave target and `reached` empty, as the v4 logger does (`make_mock_runs.py:103`, `run_logger.h:67-68`). The DESIGN text is M3-14.
  - Static: a `src/` edit is named in the developer report (N9). Then M3-13 re-runs S0v2. `schema.py` has no diff (L1).
  - Static: developers never run. Every run check is a Gate line in M3-13.
  - Depends on: D-053.
- [x] M3-13 → M3: M3 gate re-run, cycle 2 (main session, D-053) (AC PARTIALLY MET: ticked while dependency M3-15 was open, M3 review cycle 2 C2; M3-15 closed 2026-11-17. No log line for `find src -newer`, the 3 B2 greps (exit 11) and the N1 `tool_sha` scan; `check_runs.py runs/S1 --write-results` ran on a scratchpad copy only, so `runs/S1` holds 0 of 90 check results, review C6. Remainder: M3-16)
  - Gate, first: renames, no `rm`. `mock/runs/` → `mock/x_runs_v5/`, `results/mock/` → `results/x_mock_v5/` (v4 is taken by M2-17; check the suffix is free). `results/real/mvp3/gate_log.txt` → `x_gate_log_cycle1.txt`. `results/real/S0v2/invariance.json` → `x_invariance_v1.json`.
  - Gate: log `find src -newer <v4 library>` whole. S0v2 runs re-run (M3 exit 6) only if a `src/` file changed or a library sha differs from the S0v2 manifests (N9). Otherwise exits 1 to 5 reuse their saved outputs, and the log says so.
  - Gate: `check_runs.py --write-results` on every set an analysis in this gate reads (`runs/S1`, `runs/SMK`, `runs/S0v2`), before that analysis (D-053 (b)).
  - Gate: `invariance.py runs/S0v2 --out results/real/S0v2/invariance.json` on the saved runs (tool changed in M3-12). 15 of 15. `warn_runs` lists the 2 WARN runs of `check_S0v2.log`.
  - Gate: M3 exit 9, 10 (with M2-26) and 11, in that order.
  - Gate N1: scan of every SMK and S0v2 manifest for `params.tool_sha` (12 hex per tool) and `params.tools_dirty`, logged whole.
  - Gate N13: `report.py --phase mvp2` re-run. Stage 6 and the index rendered (`rules/answering.md` §3 command) and read. Logged.
  - Gate: `report.py --phase mvp3` re-written (M3 exit 7). Every page rendered and read. No page says "replay cell" (N5).
  - Gate N12: if S0v2 is not re-run, `CHANGELOG.md` line 26 "re-measured on a clean committed tree" is corrected to say what ran.
  - Gate: log to `results/real/mvp3/gate_log.txt`, whole output (M1-17). A failed item gets a root-cause memo.
  - Then reviewer, `cycle 2/2; recovery 0/2` (M3 exit 12).
  - Depends on: M3-12, M3-14, M3-15, M2-21, M2-24, M2-25, N10 commit (open item below).
- [x] M3-14 → M3: architect notes: D-053 B1 design note, N9, N14 (system-architect)
  - Static B1: `DESIGN.md` §6.6 states D-053: (a) the mock gap run sits in mock S2; (b) every gate runs `check_runs.py --write-results` before analysis; (c) the pass filter covers statistical readings only, `invariance.py` lists WARN runs.
  - Static N9: `DESIGN.md:753` names the build S0v2 tested (`code_version` v4, `lib_sha` by manifest path). It names the trigger that re-runs S0v2 (a `src/` change before the `prereg/S2_tuning.json` commit).
  - Static N14: `DESIGN.md` §5.1 gives one `fallback_random` row shape (target, `reached`) for mock and real. If the 2 sides differ, it names which side changes. A schema change sends that slice back to M1.
  - Static: DESIGN text only. No schema change in this row.
  - Depends on: D-053.
- [x] M3-15 → M3: D-rows for N2 and N7 (product-manager) (D-058 N2, D-059 N7, 2026-11-17)
  - Static N2: one `DECISIONS.md` row states the D-052 scope as built: S0v2 reuses `prereg/S0_invariance.json` (no key, absent = false), SMK has no criteria file. It lists the options (new criteria files after the run are not allowed, `rules/measurement.md` §1). Supersedes the D-052 clause, not the row.
  - Static N7: one correcting row cites `prereg/G1_bench.json` with its sha256, read from `results/real/bench/G1_verdict.json` `criteria_sha256` (M3-10 AC). Names D-031.
  - Depends on: D-053.

### Open items from the M3 cycle 1 review (non-blocking)

- N3: closed by D-053 (c) (filter scope) and M3-12 (`warn_runs`).
- N4 (open item, data-analyst): equivalence covers synthetic input only, every query from the nest. Before M5-07, data-analyst states whether the G1 scope (`prereg/G1_bench.json` `judged_scope`) needs a replay case. A new benchmark run needs its own pre-registration.
  - Correction 2026-11-17 (M3 review cycle 2 C10): "synthetic input only" is stale. 3 replay cases (SMK `points.csv`) ran at the cycle-2 gate, all "A and B equal". They sit inside the committed criteria ("reported, not judged"), so no D-row. Still open before M5-07: are queries that all start at the nest enough.
- N8: fixed. `PLAN.md` stub refreshed 2026-11-16.
- N10 (open item, main session): commit the v4 source and tools with no `src/` edit before M3-13, so later manifests carry a `git_commit` that holds v4.
- N11: M3 exit 9.

### Rows from the M3 cycle 2 review

Review: `results/reviews/M3_gate.md` "Cycle 2 (2026-11-17)", PASS, non-blocking C1 to C14. M3 closed 2026-11-17. Each row tags the milestone whose gate checks it.

- [x] M3-18 → M3: v5 `src/` change, T7 `sense_on_travel` (developer, D-055, D-056; row added after the fact, review C5)
  - Static: `SenseOnTravel` is read in `src/source/InformedSearch/informed_params.h` (default 0). `sense_on_travel` is used in `CPFA_controller_informed.cpp` and `CPFA_controller.h`. `n_travel_pickups` is written in `CPFA_loop_functions.cpp`.
  - Static: `CHANGELOG.md` has the v5 row. `patches/x_ours_v4.diff` holds the v4 diff. Added RNG lines stay 3.
  - Evidence: `STATUS.md` 2026-11-16 v5 lines, `results/real/mvp3/gate_log.txt` (v5 build, S0v2 15 of 15 on v5).
- [ ] M3-16 → M4: M3-13 remainder, S1 check results and the unlogged Gate lines (main session, review C6)
  - Gate: `check_runs.py runs/S1 --write-results` exits 0. `runs/S1` then holds 90 `check_result.json` (review probe: 1 WARN).
  - Gate: this runs before any analysis that reads `runs/S1` (D-053 (b)). Until then a real `analyze.py --headroom` refuses (review probe, exit 1).
  - Gate: `find src -newer <v5 library>`, the 3 B2 greps of M3 exit 11, and the `params.tool_sha` scan of every SMK and S0v2 manifest are re-run and logged whole.
  - Gate: log to the M4 gate log, whole output (M1-17).
  - Depends on: none. Done before any S1 re-analysis and before M4-03.
- [ ] M3-17 → M4: M2-26 comparison with the right key (main session, review C3)
  - Gate, on a scratchpad copy: the comparison of per-distribution `is_complete` and `n_runs` against `results/real/S1/headroom_prereg_rule.json` prints no `None` field.
  - Gate: the log prints the "NOTE run dropped" lines from `headroom.json` `notes`.
  - Gate: logged whole to the M4 gate log.
  - Depends on: M3-16.
- [ ] M3-19 → M4: mvp3 report wording and columns (developer, review C7)
  - Static: stage 3 page and the index name 18 synthetic cases and 3 replay cases, read from `results/real/bench/bench.csv`. No count is typed in code.
  - Static: stage 5 shows a per-query cost column (`nodes_visited`) beside `n_queries`.
  - Static: `grep -n 'M3 build' tools/report_mvp3.py` exits 1. Stage 1 and stage 6 name the build by `code_version` read from the manifests.
  - Gate: the main session re-renders mvp3 at the M4 gate (`rules/answering.md` §3 command). No developer runs `report.py` (review C11).
  - Depends on: none.

### Open items from the M3 cycle 2 review (non-blocking)

- C1 (open item, system-architect): M3 exit 5 rests on the 3 v4 SMK runs (D-054), not on a v5 `qmap` run. The review's reasoning: the v4 to v5 diff adds `SenseFoodOnTravel`, called only behind `sense_on_travel == 1` (default 0), plus one counter and one `IS_METRICS` field. The 15 v5 `cpfa` S0v2 runs pass `check_runs.py`, so the new field parses. So exit 5 holds by v4 runs plus a static argument. The T7 `qmap-ref` arm (v5, T7 off) is the first v5 `qmap` evidence. The M4 gate reads it under L4.
- C2: closed. M3-15 ticked (D-058, D-059), M3-13 annotated.
- C4: fixed at M3 close. `CHANGELOG.md` v5 row and invariance evidence row (2026-11-17).
- C5: fixed at M3 close. `PLAN.md` M3 line and stub. v5 row M3-18 (2026-11-17).
- C8 (open item, main session): "clean tree" means `src/` and `tools/` clean (`git_stamp` reads `git status -- src`). The next gate log header says so, beside the dirty-file count.
- C9 (open item, system-architect): `tools/schema.py` changed after M3-12 (D-057, sha `cbc4b3dc7a95` to `a3201ef9bea7`). Column lists have no diff. The SMK manifests pin the old sha. The architect states in `DESIGN.md` §6 that a `SET_CELLS`-only change keeps old manifests valid, before M4-05.
- C11 (open item, main session): a developer re-ran `report.py` after the cycle-2 gate run. At every later gate the main session runs and renders every report page. M3-19 carries the Gate line.
- C12 (open item, system-architect): set T7 has no mock set (D-057 (c)). The T7 screen started before M3 closed. The M4 gate checks it under L2 and L4.
- C13 (open item, system-architect): M3 exit 6 names the build at the `prereg/S2_tuning.json` commit. That file does not exist yet. S0v2 15 of 15 holds for the v5 `lib_sha` only. A `src/` change before the M4-08 commit re-runs S0v2 (`DESIGN.md:753` trigger). The main session logs `find src -newer <v5 library>` before the M4-08 commit.
- C14 (open item, system-architect): real S0v2 `cpfa` manifests carry `params.n_travel_pickups` (D-056) and 8 more `params.cpfa_attributes` keys than mock S0. `DESIGN.md:651-653` names one allowed difference. The architect updates that bullet or the mock, before M4-05. Top-level keys are equal.
- T7 prereg path (open item, data-analyst, found at M3 close): `prereg/T7_screen.json` has `set` T7 (D-057), but `input.rows` says `set = SMK` and `output.folder` is `results/real/SMK/T7_screen/`. The file cannot change after the first run (`change_rule`). M4-11 handles the reading.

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
  - Static: every S2 `qmap` config states `SenseOnTravel` as the M4-12 D-row sets it (added 2026-11-17).
  - Depends on: M2-11, M4-12.
- [ ] M4-08 → M4: D-row for `prereg/S2_tuning.json` (product-manager)
  - Static: one `DECISIONS.md` row cites the file path before round 1.
  - Depends on: M4-01.
- [ ] M4-02 → M4: `tools/tune.py` and `tools/pick.py` (developer, U11)
  - Static: `tune.py --round k` writes the round's candidates as runs on seeds 1001 to 1010. It refuses a candidate that changes more than one parameter from the current best.
  - Static: `pick.py` reads saved runs only and writes `tuning_table.csv` and `pick.json` by the pre-registered rule.
  - Depends on: M3-06, M4-01.
- [x] M4-03 → M4: S2 rounds 1 to 3 (main session)
  - Gate: each round runs, then `pick.py`. M4 exit 1. `tune.py` uses the `run_argos.py` form (no 300 s cap, `timeout 120` per run).
  - Depends on: M4-02, M4-08, M4-12, M3-16, M3 gate PASS (2026-11-17).
- [ ] M4-04 → M4: freeze D-row (product-manager)
  - Static: one row with the frozen values and the `pick.json` path. M4 exit 2.
  - Depends on: M4-03.
- [ ] M4-05 → M4 → RQ1, RQ3: `prereg/S3_eval.json`, `S4_sens.json`, `S5_ablation.json` (data-analyst, U12)
  - Static: S3 holds DESIGN §6.2 items 1 to 9. S4 differs only in nest radius (D-006). S5 lists one ablation arm per tactic.
  - Static: S3 names the fewer-pairs rule: N6-a, N6-b (with `n_pairs_min` and its reason) or N6-c of `results/reviews/M1_recover_analyst.md` §2.2. The pick has a D-row before M4-06 starts (M1 review N6).
  - Static: `n_pairs` equals `seeds.last − seeds.first + 1`.
  - Static: S3 `noise_line.sigma_source` names the S3 `cpfa` arm, never set S1 (D-045, M2 review C11).
  - Static: `prereg/S3_eval_MOCK.json:67` names the same S3 `cpfa` source. No other key of the mock file changes (M2-23).
  - Depends on: M4-04.
- [ ] M4-06 → M4: pre-registration stamp and self-check (developer, U12)
  - Static: `make_runs.py` writes `prereg_sha` into every S3, S4, S5 manifest. `analyze.py` refuses a set whose runs carry another sha.
  - Static: `analyze.py --prereg-selfcheck <file>` runs bootstrap cases A to D of `results/reviews/M1_recover_analyst.md` §1.4 with that file's level, resample count and seed, plus the control inputs of `rules/research.md` §7 item 3 (clear gain, identical arms, clear loss). It asserts intervals, not only words. A file outside the §1.3 range fails.
  - Static: deliberate breakage. Each of the 5 interval mutants of `results/reviews/M1_gate.md` §3 makes `--prereg-selfcheck` exit 1 on the real S3 file.
  - Static: `analyze.py` enforces the M4-05 fewer-pairs rule. If the pick is N6-a, it pairs only seeds in the criteria range. `verdict.json` records `n_pairs_expected`, `n_pairs`, `missing_cells` (analyst §2.2).
  - Static: `analyze.py` refuses any value other than the implemented one for each key of analyst §2.3 (exit 1).
  - Depends on: M4-05, M2-23.
- [ ] M4-07 → M4: self-check run and commit (main session)
  - Gate: `--prereg-selfcheck` exits 0 for each file. Its output is committed with the files. M4 exit 3.
  - Gate: M1 exit 4 re-run on the M2-23 code and the M4-05 mock criteria line passes. Logged whole.
  - Depends on: M4-06.
- [ ] M4-09 → M4: D-row for `prereg/S3_eval.json`, `S4_sens.json`, `S5_ablation.json` (product-manager)
  - Static: one `DECISIONS.md` row cites the 3 paths and shas before any S3 run.
  - Depends on: M4-07.

### Tactic: T7 screen, recover step 1 (D-055, D-057; kill: FAIL opens step 2, DistCap 1.5 m)

Criteria: `prereg/T7_screen.json` (committed `367ba0d`). Set `runs/T7`, 210 runs. Runs started 2026-11-17 (`results/real/T7/run_log.txt`).

- [x] M4-10 → M4: T7a, run and check the screen (main session)
  - Gate: `runs/T7` holds 210 runs: arms `cpfa`, `qmap-ref`, `qmap-t7`. Seeds random 1001 to 1010, powerlaw and clustered 1001 to 1030 (`n_runs`).
  - Gate: `check_runs.py runs/T7 --write-results` exits 0. 210 `check_result.json` exist before any analysis (D-053 (b)).
  - Gate: every T7 manifest has `code_version` v5, one shared `git_commit`, `git_dirty` 0 (`code.rule`). A miss is listed, not fixed.
  - Gate: `collect_runs.py runs --out results/real/runs.csv` adds 210 rows with set T7. A diff shows no row of another set changed.
  - Gate: log to `results/real/T7/gate_log.txt`, whole output (M1-17).
  - Depends on: M3 gate PASS (2026-11-17), D-055, D-057.
- [x] M4-11 → M4: T7b, screen verdict (data-analyst)
  - Static: before any number is computed, one D-row states how `input.rows` ("set = SMK") is read given `set` T7 (D-057). The output folder follows `output.folder` as written.
  - Static: the analysis script is saved beside its output. The main session runs it (D-002), in the PLAN Python tool form.
  - Static: the `no_verdict_states` are checked before C1 to C3, as the file orders.
  - Static: `results/real/SMK/T7_screen/verdict.json` holds `state` (PASS, FAIL or no_verdict), C1 to C3 values, lines, intervals, `near_line`, b, c, p, X_d, the criteria sha256 and the script sha256. `contrasts.csv` sits beside it.
  - Static: the criteria sha256 in `verdict.json` equals the sha256 of the committed `prereg/T7_screen.json`.
  - Static: FAIL or no_verdict gets a root-cause memo beside `verdict.json`. It names the failed check or state and the distribution.
  - Depends on: M4-10.
- [x] M4-12 → M4: T7c, apply the D-055 outcome to the S2 plan (product-manager or Fable)
  - Static: one D-row records the `verdict.json` state and path before M4-01 starts.
  - Static, PASS: `SenseOnTravel` 1 is fixed in every S2 `qmap` config, batch size unchanged. `prereg/idea_block_tour.json` and `prereg/idea_search_mode.json` are re-issued and name it.
  - Static, FAIL: `SenseOnTravel` stays 0. Step 2 (DistCap 1.5 m) opens as new rows with its own criteria file, written before its runs. Its D-row takes the next free ID (D-056 note).
  - Static, no_verdict: step 2 does not open. A fix row follows the `no_verdict_states.rule` (same file only if no Delta was computed, else a new file and a new set).
  - Depends on: M4-11.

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
