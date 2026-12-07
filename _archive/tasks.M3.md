> Completed items live in `_archive/` (cold storage, do not read unless
> investigating history). This doc holds the active + planned log only.

# Archived tasks: closed M3 rows (archived 2026-11-17)

Moved from `TASKS.md` at the M4 cycle 1 recover (`results/reviews/M4_gate.md` B2). Text unchanged. Open rows M3-16, M3-17, M3-19 stay live in `TASKS.md`.

## M2: rows from the M2 cycle 2 review (all closed, checked at the M3 gate)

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

## M3: tactic, one pure map module, two structures, one query rule (kill: R6)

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

## M3: tactic, recover approach 0, one fix round then one gate run (kill: K1, a second gate ISSUE)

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

## M3: rows from the M3 cycle 2 review (closed rows only)

- [x] M3-18 → M3: v5 `src/` change, T7 `sense_on_travel` (developer, D-055, D-056; row added after the fact, review C5)
  - Static: `SenseOnTravel` is read in `src/source/InformedSearch/informed_params.h` (default 0). `sense_on_travel` is used in `CPFA_controller_informed.cpp` and `CPFA_controller.h`. `n_travel_pickups` is written in `CPFA_loop_functions.cpp`.
  - Static: `CHANGELOG.md` has the v5 row. `patches/x_ours_v4.diff` holds the v4 diff. Added RNG lines stay 3.
  - Evidence: `STATUS.md` 2026-11-16 v5 lines, `results/real/mvp3/gate_log.txt` (v5 build, S0v2 15 of 15 on v5).
