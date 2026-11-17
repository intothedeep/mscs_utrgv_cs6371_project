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

### Rows from the M2 cycle 2 review: archived (2026-11-17)

> M2-21, M2-24, M2-25, M2-26 done, 4 rows, checked at the M3 gate (M3 PASS cycle 2/2). <!-- ARCHIVE: history-only -->
> Detail: [_archive/tasks.M3.md](./_archive/tasks.M3.md)

### Open items from the M2 cycle 2 review (non-blocking)

- C6 (open item, M3 gate): no real manifest carries `params.tool_sha` yet. M3-08 checks it on the SMK and S0v2 manifests (Gate line there). Reviewer found 33 of 33 (`results/reviews/M3_gate.md` "Pinning"). The logged scan is M3-13 (N1).
- C7 (open item, system-architect): the same-build refusal has no breakage line in the M1 chain. The next M1 chain re-run adds one mock same-build breakage line (`results/reviews/M2_gate.md` C2.4 probe).
- C8 (open item, main session): `results/real/S0/x_samebuild_probe.json` is a probe output inside the repo. It already carries `x_`. The owner removes it. Later probes write `--out` to the scratchpad.
- C11 (open item, system-architect): `DESIGN.md:550` §6.2 item 8 still takes the noise line "from S1". D-045 says the S3 `cpfa` arm's own σ. The architect updates item 8 before M4-05. That point passed unchecked: now before the M5 gate (M4 review C2-N9).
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

### Closed M3 rows: archived (2026-11-17)

> M3-01 to M3-15 and M3-18 done, 16 rows. M3 closed PASS, cycle 2/2 (`results/reviews/M3_gate.md`). M3-08 and M3-13 AC PARTIALLY MET, remainder M3-16. <!-- ARCHIVE: history-only -->
> Detail: [_archive/tasks.M3.md](./_archive/tasks.M3.md)

### Open items from the M3 cycle 1 review (non-blocking)

- N3: closed by D-053 (c) (filter scope) and M3-12 (`warn_runs`).
- N4 (open item, data-analyst): equivalence covers synthetic input only, every query from the nest. Before M5-07, data-analyst states whether the G1 scope (`prereg/G1_bench.json` `judged_scope`) needs a replay case. A new benchmark run needs its own pre-registration.
  - Correction 2026-11-17 (M3 review cycle 2 C10): "synthetic input only" is stale. 3 replay cases (SMK `points.csv`) ran at the cycle-2 gate, all "A and B equal". They sit inside the committed criteria ("reported, not judged"), so no D-row. Still open before M5-07: are queries that all start at the nest enough.
- N8: fixed. `PLAN.md` stub refreshed 2026-11-16.
- N10 (open item, main session): commit the v4 source and tools with no `src/` edit before M3-13, so later manifests carry a `git_commit` that holds v4.
- N11: M3 exit 9.

### Rows from the M3 cycle 2 review

Review: `results/reviews/M3_gate.md` "Cycle 2 (2026-11-17)", PASS, non-blocking C1 to C14. M3 closed 2026-11-17. Each row tags the milestone whose gate checks it. M3-18 is archived (`_archive/tasks.M3.md`). <!-- ARCHIVE: history-only -->

- [x] M3-16 → M4: M3-13 remainder, S1 check results and the unlogged Gate lines (main session, review C6) (closed at M4-16: `results/real/M4/gate_log.txt`, M4 review C2.3. Gate line 1 also at `results/real/T7/run_log.txt:229-233`, `results/real/T7/check_S1.log`. "<v5 library>" read as the current v6 library)
  - Gate: `check_runs.py runs/S1 --write-results` exits 0. `runs/S1` then holds 90 `check_result.json` (review probe: 1 WARN).
  - Gate: this runs before any analysis that reads `runs/S1` (D-053 (b)). Until then a real `analyze.py --headroom` refuses (review probe, exit 1).
  - Gate: `find src -newer <v5 library>`, the 3 B2 greps of M3 exit 11, and the `params.tool_sha` scan of every SMK and S0v2 manifest are re-run and logged whole.
  - Gate: log to the M4 gate log, whole output (M1-17).
  - Depends on: none. Done before any S1 re-analysis and before M4-03.
- [x] M3-17 → M4: M2-26 comparison with the right key (main session, review C3) (closed at M4-16: `results/real/M4/gate_log.txt`, M4 review C2.3)
  - Gate, on a scratchpad copy: the comparison of per-distribution `is_complete` and `n_runs` against `results/real/S1/headroom_prereg_rule.json` prints no `None` field.
  - Gate: the log prints the "NOTE run dropped" lines from `headroom.json` `notes`.
  - Gate: logged whole to the M4 gate log.
  - Depends on: M3-16.
- [x] M3-19 → M4: mvp3 report wording and columns (developer, review C7) (closed at M4-16: 6-stage re-run in `results/real/M4/gate_log.txt:118-126`. Static lines checked in M4 review C2.6. The browser render is not logged, C2-N5)
  - Static: stage 3 page and the index name 18 synthetic cases and 3 replay cases, read from `results/real/bench/bench.csv`. No count is typed in code.
  - Static: stage 5 shows a per-query cost column (`nodes_visited`) beside `n_queries`.
  - Static: `grep -n 'M3 build' tools/report_mvp3.py` exits 1. Stage 1 and stage 6 name the build by `code_version` read from the manifests.
  - Gate: the main session re-renders mvp3 at the M4 gate (`rules/answering.md` §3 command). No developer runs `report.py` (review C11).
  - Depends on: none.

### Open items from the M3 cycle 2 review (non-blocking)

- C1 (closed at the M4 review, "Carried M3 items": T7 `qmap-ref` ran on v5, 70 runs pass, s1001 equals SMK on 3 of 3): M3 exit 5 rests on the 3 v4 SMK runs (D-054), not on a v5 `qmap` run. The review's reasoning: the v4 to v5 diff adds `SenseFoodOnTravel`, called only behind `sense_on_travel == 1` (default 0), plus one counter and one `IS_METRICS` field. The 15 v5 `cpfa` S0v2 runs pass `check_runs.py`, so the new field parses. So exit 5 holds by v4 runs plus a static argument. The T7 `qmap-ref` arm (v5, T7 off) is the first v5 `qmap` evidence. The M4 gate reads it under L4.
- C2: closed. M3-15 ticked (D-058, D-059), M3-13 annotated.
- C4: fixed at M3 close. `CHANGELOG.md` v5 row and invariance evidence row (2026-11-17).
- C5: fixed at M3 close. `PLAN.md` M3 line and stub. v5 row M3-18 (2026-11-17).
- C8 (open item, main session): "clean tree" means `src/` and `tools/` clean (`git_stamp` reads `git status -- src`). The next gate log header says so, beside the dirty-file count.
- C9 (open item, system-architect): `tools/schema.py` changed after M3-12 (D-057, sha `cbc4b3dc7a95` to `a3201ef9bea7`). Column lists have no diff. The SMK manifests pin the old sha. The architect states in `DESIGN.md` §6 that a `SET_CELLS`-only change keeps old manifests valid, before M4-05. That point passed unchecked: now before the M5 gate (M4 review C2-N9).
- C11 (open item, main session): a developer re-ran `report.py` after the cycle-2 gate run. At every later gate the main session runs and renders every report page. M3-19 carries the Gate line.
- C12 (folded into M4 review N1 and N9): set T7 has no mock set (D-057 (c)). The T7 screen started before M3 closed. The M4 gate checks it under L2 and L4.
- C13 (closed at the M4 review, cycle 1 "Carried M3 items": S0v2 re-ran on v6 at `c2ff72c`, no `src/` diff to `4415d22`): M3 exit 6 names the build at the `prereg/S2_tuning.json` commit. That file does not exist yet. S0v2 15 of 15 holds for the v5 `lib_sha` only. A `src/` change before the M4-08 commit re-runs S0v2 (`DESIGN.md:753` trigger). The main session logs `find src -newer <v5 library>` before the M4-08 commit.
- C14 (open item, system-architect): real S0v2 `cpfa` manifests carry `params.n_travel_pickups` (D-056) and 8 more `params.cpfa_attributes` keys than mock S0. `DESIGN.md:651-653` names one allowed difference. The architect updates that bullet or the mock, before M4-05. That point passed unchecked: now before the M5 gate (M4 review C2-N9). Top-level keys are equal.
- T7 prereg path (closed by D-060, found at M3 close): `prereg/T7_screen.json` has `set` T7 (D-057), but `input.rows` says `set = SMK` and `output.folder` is `results/real/SMK/T7_screen/`. The file cannot change after the first run (`change_rule`). M4-11 handles the reading.

## M4: tuning, freeze, pre-registration (by 2026-11-23)

### M4 exit (runnable, runner: main session)

Cycle 1/2 gave ISSUE (`results/reviews/M4_gate.md`, B1 to B3, N1 to N11). Recover approach 0 continues. D-067 "approach 0 closes" meant the T7 and SW recover loop ended in a PASS. It opened no new approach. A gate ISSUE opens none either (`skills/recover` step 3), so recovery stays 0/2. Items 1 and 3 are re-cut to the files that exist (D-076, D-077). No check is removed. Items 5 to 8 are added (D-075). D-075 to D-080 are logged (M4-14). M4 closed 2026-11-17: cycle 2/2 PASS (`results/reviews/M4_gate.md` "Cycle 2").

1. ~~`results/real/S2/tuning_table.csv` holds every round and candidate (270 runs, or the R10 path).~~ Replaced by 1a to 1c (D-076). Design changes behind it: D-029 (one batch), D-068, D-070 (9 configs).
   - 1a. S2 ran as one factorial batch: 9 configs (8 `qmap` + `cpfa`), 630 runs, check 0 failed (`results/real/S2/run_log.txt`, `check_S2.log`).
   - 1b. `results/real/S2/S2_config_table.csv` holds every config. `S2_verdict.json` holds the pick. `results/real/S2/s2_verdict.py` wrote both. It replaces `tune.py`, `pick.py`, `tuning_table.csv` and `pick.json`.
   - 1c. The two screens before S2 have verdicts and logs: T7 (`results/real/T7/T7_verdict.json`, `run_log.txt`, `check_T7.log`) and SW (`results/real/SW/SW_verdict.json`, `run_log.txt`, `check_SW.log`). Each verdict file names its criteria sha and script sha.
2. Frozen values are in a `DECISIONS.md` row. Met: D-071, `prereg/frozen_qmap.json`, `prereg/params_qmap_frozen.json`.
3. ~~`prereg/S3_eval.json`, `S4_sens.json`, `S5_ablation.json` are committed, and their self-check passed, before any S3 run.~~ Replaced by 3a to 3d (D-077).
   - 3a. `prereg/S3_eval.json` and `prereg/S4_eval.json` (the file named `S4_sens.json` before, D-072) are committed before any S3 or S4 run. Met: commit `4415d22` (`results/reviews/M4_gate.md` "Order").
   - 3b. Their self-check passed before any S3 run. Not met in form: the only record is `STATUS.md:127`, with no saved output. No later row can make it true. Fable decides the miss in D-077 (substitute evidence: the M4-07 post-hoc output, the reviewer's exit 0 in `M4_gate.md` B1, the sha equality of check 2). Pass condition: D-077 exists and M4-07 is `[x]`.
   - 3c. Every S3 and S4 manifest `prereg_sha` equals the sha256 of its committed criteria file (`results/reviews/M4_gate.md` check 2).
   - 3d. S5: no `prereg/S5_ablation.json` exists. S5 is not pre-registered. M5-05 runs S5 only after that file is committed and its D-row exists. Else M5-05 records the skip and its reason.
4. Gate review: reviewer, `cycle 1/2; recovery 0/2`. Done: ISSUE (`results/reviews/M4_gate.md`).
5. The D-rows of M4-14 exist in `DECISIONS.md`, with D-074 (B3).
6. Every row tagged `→ M4` is `[x]` with its evidence path. An unmet AC line is its own row (`rules/docs.md` §7).
7. M4-16 gate run logged whole to `results/real/M4/gate_log.txt` (M1-17 form).
8. Gate review: reviewer, `cycle 2/2; recovery 0/2`. A second ISSUE fires K1 (`skills/recover`). Done: PASS (`results/reviews/M4_gate.md` C2.1).
- Kill R10: M3 not done by 2026-11-22 → S2 skipped, start values frozen, D-row. Not fired: M3 closed 2026-11-17.
- ~~These rows are re-cut after the M2 headroom memo (M2-11).~~ Re-cut by D-029, D-068, D-070 (S2 design) and D-076, D-077 (exit text).

### Tactic: tune only the new parameters on tuning seeds (D-009)

- [x] M4-01 → M4: `prereg/S2_tuning.json` (data-analyst) (AC PARTIALLY MET, closed at M4 recover: file at `4036f0b`, `results/real/S2/run_log.txt:1`. Rounds re-cut to one factorial batch, D-029, D-068, D-070. Metric and tie rule: `pick_rule`, `:140-150`. `SenseOnTravel` 0: `fixed_base`, `:33`. Unmet: the file names no Table 8, R4 or R13 action. It cannot change after the runs. Remainder: M4-14, D-076 clause)
  - Static: DESIGN §6.3 rounds, candidates, metric and tie rule, with the Table 8, R4 and R13 actions fired by `headroom.json`.
  - Static: every S2 `qmap` config states `SenseOnTravel` as the M4-12 D-row sets it (added 2026-11-17).
  - Depends on: M2-11, M4-12.
- [x] M4-08 → M4: D-row for `prereg/S2_tuning.json` (product-manager) (closed at M4 recover: D-070 cites the file and accepts its choices. It precedes the S2 runs, `STATUS.md` lines 122 to 125)
  - Static: one `DECISIONS.md` row cites the file path before round 1.
  - Depends on: M4-01.
- [x] ~~M4-02 → M4: `tools/tune.py` and `tools/pick.py` (developer, U11)~~ SUPERSEDED, nothing built (D-076). One batch has no rounds (D-029), so no `tune.py`. `make_runs.py --grid prereg/S2_grid.json` plans the batch (D-069). `results/real/S2/s2_verdict.py` writes the pick in place of `pick.py`.
  - Static: `tune.py --round k` writes the round's candidates as runs on seeds 1001 to 1010. It refuses a candidate that changes more than one parameter from the current best.
  - Static: `pick.py` reads saved runs only and writes `tuning_table.csv` and `pick.json` by the pre-registered rule.
  - Depends on: M3-06, M4-01.
- [x] M4-03 → M4: S2 rounds 1 to 3 (main session) (AC re-cut by D-076: one batch of 630 runs, `s2_verdict.py` in place of `pick.py`. Evidence `results/real/S2/run_log.txt`, `S2_verdict.json`)
  - Gate: each round runs, then `pick.py`. M4 exit 1. `tune.py` uses the `run_argos.py` form (no 300 s cap, `timeout 120` per run).
  - Depends on: M4-02, M4-08, M4-12, M3-16, M3 gate PASS (2026-11-17).
- [x] M4-04 → M4: freeze D-row (product-manager) (closed at M4 recover: D-071 holds the frozen values. It cites `results/real/S2/S2_verdict.json` in place of `pick.json`, D-076)
  - Static: one row with the frozen values and the `pick.json` path. M4 exit 2.
  - Depends on: M4-03.
- [x] M4-05 → M4 → RQ1, RQ3: `prereg/S3_eval.json`, `S4_sens.json`, `S5_ablation.json` (data-analyst, U12) (AC PARTIALLY MET, M4 review B1: S5 line unmet, no `prereg/S5_ablation.json`. Remainder: M5-05 first Static line, D-077. S4 file is `prereg/S4_eval.json`, D-072)
  - Static: S3 holds DESIGN §6.2 items 1 to 9. S4 differs only in nest radius (D-006). S5 lists one ablation arm per tactic.
  - Static: S3 names the fewer-pairs rule: N6-a, N6-b (with `n_pairs_min` and its reason) or N6-c of `results/reviews/M1_recover_analyst.md` §2.2. The pick has a D-row before M4-06 starts (M1 review N6).
  - Static: `n_pairs` equals `seeds.last − seeds.first + 1`.
  - Static: S3 `noise_line.sigma_source` names the S3 `cpfa` arm, never set S1 (D-045, M2 review C11).
  - Static: `prereg/S3_eval_MOCK.json:67` names the same S3 `cpfa` source. No other key of the mock file changes (M2-23).
  - Depends on: M4-04.
- [x] M4-06 → M4: pre-registration stamp and self-check (developer, U12) (AC PARTIALLY MET, M4 review B2: `analyze.py --prereg-selfcheck` does not exist, so no 5-mutant breakage. `analyze.py` has no `prereg_sha` refusal. `results/real/S3/eval_precheck.py:123` `sha_mismatch` does that job today. Remainder: M4-13)
  - Static: `make_runs.py` writes `prereg_sha` into every S3, S4, S5 manifest. `analyze.py` refuses a set whose runs carry another sha.
  - Static: `analyze.py --prereg-selfcheck <file>` runs bootstrap cases A to D of `results/reviews/M1_recover_analyst.md` §1.4 with that file's level, resample count and seed, plus the control inputs of `rules/research.md` §7 item 3 (clear gain, identical arms, clear loss). It asserts intervals, not only words. A file outside the §1.3 range fails.
  - Static: deliberate breakage. Each of the 5 interval mutants of `results/reviews/M1_gate.md` §3 makes `--prereg-selfcheck` exit 1 on the real S3 file.
  - Static: `analyze.py` enforces the M4-05 fewer-pairs rule. If the pick is N6-a, it pairs only seeds in the criteria range. `verdict.json` records `n_pairs_expected`, `n_pairs`, `missing_cells` (analyst §2.2).
  - Static: `analyze.py` refuses any value other than the implemented one for each key of analyst §2.3 (exit 1).
  - Depends on: M4-05, M2-23.
- [x] M4-07 → M4: self-check run and commit (main session) (closed at M4-16: `results/real/M4/gate_log.txt`, `results/real/M4/selfcheck_S3.txt`, `selfcheck_S4.txt`, M4 review C2.3. N10 closed, C2.7)
  - Gate: `--prereg-selfcheck` exits 0 for each file. Its output is committed with the files. M4 exit 3.
  - Gate: the output files are `results/real/M4/selfcheck_S3.txt` and `selfcheck_S4.txt`. Each first line says "post-hoc, after the S3 and S4 runs" (M4 exit 3b, D-077).
  - Gate: each file holds the whole output of `OMP_NUM_THREADS=1 timeout 300 uv run python tools/analyze.py --selfcheck --criteria prereg/S3_eval.json` (S4: `prereg/S4_eval.json`), then the `--prereg-selfcheck` line of M4-13.
  - Gate: M1 exit 4 re-run on the M2-23 code and the M4-05 mock criteria line passes. Logged whole.
  - Gate N10: the re-written `results/mock/S3/verdict_MOCK.json` has the keys `set_state` and `completeness`. Its top-level keys equal those of `results/real/S3/verdict.json`.
  - Depends on: M4-06, M4-13.
- [x] M4-09 → M4: D-row for `prereg/S3_eval.json`, `S4_sens.json`, `S5_ablation.json` (product-manager) (AC PARTIALLY MET, M4 review B2: D-072 cites the S3 and S4 paths before any S3 run. It cites no sha. S5 has no file, D-077. Remainder: M4-14 sha row D-078)
  - Static: one `DECISIONS.md` row cites the 3 paths and shas before any S3 run.
  - Depends on: M4-07.

### Tactic: T7 screen, recover step 1 (D-055, D-057; kill: FAIL opens step 2, DistCap 1.5 m)

Criteria: `prereg/T7_screen.json` (committed `367ba0d`). Set `runs/T7`, 210 runs. Runs started 2026-11-17 (`results/real/T7/run_log.txt`).

- [x] M4-10 → M4: T7a, run and check the screen (main session) (log path is `results/real/T7/run_log.txt`, not `gate_log.txt`, M4 review B2. Same whole output. Recorded in D-075)
  - Gate: `runs/T7` holds 210 runs: arms `cpfa`, `qmap-ref`, `qmap-t7`. Seeds random 1001 to 1010, powerlaw and clustered 1001 to 1030 (`n_runs`).
  - Gate: `check_runs.py runs/T7 --write-results` exits 0. 210 `check_result.json` exist before any analysis (D-053 (b)).
  - Gate: every T7 manifest has `code_version` v5, one shared `git_commit`, `git_dirty` 0 (`code.rule`). A miss is listed, not fixed.
  - Gate: `collect_runs.py runs --out results/real/runs.csv` adds 210 rows with set T7. A diff shows no row of another set changed.
  - Gate: log to `results/real/T7/gate_log.txt`, whole output (M1-17).
  - Depends on: M3 gate PASS (2026-11-17), D-055, D-057.
- [x] M4-11 → M4: T7b, screen verdict (data-analyst) (output is `results/real/T7/T7_verdict.json` and `T7_contrasts.csv`, read per D-060)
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

### Tactic: recover approach 0, one fix round then one gate run (kill: K1, a second gate ISSUE)

Review: `results/reviews/M4_gate.md` (cycle 1/2 ISSUE). Handling: D-075. B1: M4 exit re-cut. B2: rows above and M4-13 to M4-16. B3: D-074. No new ARGoS run. Saved data and verdict files stay as they are.

- [x] M4-13 → M4: M4-06 remainder, `--prereg-selfcheck` and the `prereg_sha` refusal (developer)
  - As built: `analyze.py --selfcheck --criteria FILE` (`tools/analyze.py:6`) already runs cases A to D with that file's level, resample count and seed. It asserts intervals (`tools/analyze_selfcheck.py:28-73`). Keep it.
  - Static: `tools/analyze.py --prereg-selfcheck <file>` runs that same check. It adds any of the 3 control inputs of `rules/research.md` §7 item 3 (clear gain, identical arms, clear loss) that `analyze_selfcheck.py` lacks. The developer report lists which existed. A file outside the §1.3 range exits 1.
  - Static: `analyze.py --set` exits 1 with a named message when any run carries a `prereg_sha` other than the sha256 of the `--criteria` file. Today only `results/real/S3/eval_precheck.py:123` (`sha_mismatch`) refuses.
  - Static: `bootstrap_interval`, `improvement` and `decide` have no diff (M4 review check 5).
  - Static: this edit changes `analyze.py`, so the committed S3 and S4 `code_sha256` no longer match the tree. `results/real/S3/run_log.txt` gets no edit. `CHANGELOG.md` says byte-equal reproduction of the S3 and S4 verdicts holds at `f5af006`.
  - Static N2, N3: `CHANGELOG.md` gets a tools row. It says `analyze.py` and `eval_precheck.py` entered git at `f5af006`, after the first S3 run started. The diff adds only the pass filter and the N6-a rule that `S3_eval.json` `needs_code` names. This is why all 300 S4 manifests carry `params.tools_dirty` 1.
  - Static: developers never run. Every run check is a Gate line in M4-16.
  - Depends on: none.
- [x] M4-14 → M4: D-rows of the M4 recover (product-manager drafts, Fable logs)
  - Static: `DECISIONS.md` holds D-075 (handling), D-076 (M4 exit item 1), D-077 (M4 exit item 3 and S5), D-078 (S3 and S4 sha256 for D-072), D-079 (N8), D-080 (N11). IDs shift if another row lands first.
  - Static: D-076 states which Table 8, R4 and R13 actions governed S2, since `prereg/S2_tuning.json` names none (M4-01 remainder). Sources: D-045, D-049 (Table 8 levels), D-054 (no SMK trigger fired).
  - Static: D-077 decides exit 3b. It names the miss, the substitute evidence and the rejected options. The reviewer checks 3b against D-077.
  - Static: D-078 cites `prereg/S3_eval.json` and `prereg/S4_eval.json` with the sha256 read from `results/real/S3/verdict.json` and `results/real/S4/verdict.json` `criteria_sha256`. It names D-072.
  - Static: each row exists before M4-16 starts.
  - Depends on: none.
- [x] M4-15 → M4: N4 and N7 reproduction notes (data-analyst)
  - Static N4: `results/real/T7/T7_memo.md` and `results/real/SW/SW_memo.md` each name the `runs.csv` commit their verdict script needs. T7: `runs.csv` of `c2ff72c`, plus the S0v2 v5 folders and `x_invariance_v5.json`. SW: `runs.csv` of `c19a621`. Source: `results/reviews/M4_gate.md` check 5.
  - Static N7: `SW_memo.md` says the 05:07 S0v2 pass in `results/real/SW/run_log.txt` line 1 ran on a dirty tree (`STATUS.md:116`). The log is not edited.
  - Depends on: none.
- [x] M4-16 → M4: M4 recover gate run (main session, D-075)
  - Gate: log everything to `results/real/M4/gate_log.txt`, whole output (M1-17). The header names the clean-tree scope (`src/` and `tools/`, M3 review C8).
  - Gate, in order: M3-16 line 3 (on the current v6 library), M3-17, M4-07, then the M3-19 render.
  - Gate M4-13: `--prereg-selfcheck` exits 0 on `prereg/S3_eval.json` and `prereg/S4_eval.json`. Each of the 5 interval mutants of `results/reviews/M1_gate.md` §3 makes it exit 1 on a scratchpad copy of the S3 file.
  - Gate M4-13: on a scratchpad copy, one S3 manifest given another `prereg_sha` makes `analyze.py --set S3` exit 1 and name the run.
  - Gate M4-13: `analyze.py --set S3` and `--set S4` re-run on a scratchpad copy give the committed verdict word and interval ends per distribution. The repo verdict files are not re-written.
  - Then reviewer, `cycle 2/2; recovery 0/2` (M4 exit 8).
  - Depends on: M4-13, M4-14, M4-15, M3-19.

### Open items from the M4 cycle 1 review (non-blocking)

- N1 (open item, system-architect, M5 gate): S3 and S4 are M5 work (M5-01, M5-02, M5-04). They ran before the M4 gate. M3 item C12 was the same pattern.
  - Consequence: M5-01 and M5-02 are ticked while their dependency M4-09 was open.
  - Consequence: S3 and S4 rest on an M4 exit that had not closed. If the M4 cycle 2 review changes anything upstream of the freeze, the S3 and S4 verdicts lose their basis. A re-run then needs fresh seeds and a new criteria file (`rules/measurement.md` §1).
    - Did not fire (M4 review C2.7): `prereg/`, `src/` and the S2, T7 and SW verdict files have no diff since `f5af006`. 600 manifests pass the sha check.
  - Consequence: the M5 gate reads L4 on this. The M5 project-end review gets the same note.
- N2, N3: M4-13 `CHANGELOG.md` line. N3 (`tools_dirty` 1 on S4) reads no criteria line.
- N4, N7: M4-15.
- N5 (accepted): the S2, SW and T7 verdict scripts entered git with their outputs, after the runs. Each verdict file names its script and hash, so the link holds.
- N6 (accepted, data-analyst): `S3_eval.json` `binding_order` step 4 and the `sigma_s1` key name stay as written. `known_mismatch` records it.
- N8 (closed by D-079): D-063 "as the skill requires" withdrawn. The re-plan stands as a Fable choice.
- N9 (open item, system-architect, M5 gate): sets T7 and SW have no mock set (D-057 (c)). `s2_verdict.py` and `eval_precheck.py` never ran on mock data. All are real-data stages with no back end. The M5 gate reads this under L2.
- N10 (closed at M4-16): mock verdict re-written, keys equal the real file (M4 review C2.7).
- N11 (closed by D-080): D-065 supersedes D-062 in part. `qmap-t7b` failed under its own pre-registration (D-067), so no claim rests on it.

### Open items from the M4 cycle 2 review (non-blocking)

Review: `results/reviews/M4_gate.md` "Cycle 2", PASS, C2-N1 to C2-N9. M4 closed 2026-11-17. Carried to the M5 gate: N1 (L4) and N9 (L2) above.

- C2-N1: fixed at M4 close. M3-16, M3-17, M3-19 and M4-07 notes name `results/real/M4/gate_log.txt`.
- C2-N2: fixed at M4 close. `PLAN.md` M4 line and stub, "M4 exit" preamble, N8 and N11 lines.
- C2-N3 (open item, Fable logs D-082): D-074 names 1 of the 3 T7 edits of B3 and no commit id. It does not say the edit came after the scratchpad smoke. pm draft D-082 completes D-074. D-074 is not struck.
- C2-N4 (open item, Fable logs a D-row): exit 3b counts the M4-07 post-hoc output as substitute evidence. D-077 lists the `STATUS.md` line and the commit order, not that output. A row adds `results/real/M4/selfcheck_S3.txt` and `selfcheck_S4.txt` to the D-077 evidence.
- C2-N5 (open item, main session): the mvp3 browser render is not in the gate log. The shots sit in the scratchpad only. At the M5 gate the render result goes into the gate log.
- C2-N6 (open item, main session): `m413/base` holds S3 and S4 analysis outputs from 12:29, before the gate. No record says who ran it. The main session states it in the next `STATUS.md` line.
- C2-N7 (open item, data-analyst, before M5-07): a mutant with `pct = [5, 95]` (level 0.90) passes `--selfcheck` and `--prereg-selfcheck`. No effect on the S3 and S4 verdicts: the 3 interval functions are unchanged. data-analyst writes the self-check case that pins level 0.95. A developer row follows.
- C2-N8 (open item, developer): mvp3 stage 6 (`tools/report_mvp3.py`) prints `lib_sha` as a raw Python dict. Stage 1 does not say which build the saved M3 build log is.
- C2-N9: open items C9, C11, C13 and C14 re-dated in place ("Open items from the M3 cycle 2 review", "M2 cycle 2"). C13 is done (M4 review cycle 1 "Carried M3 items"). C9, C11 and C14: system-architect, before the M5 gate.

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

- [x] M5-01 → M5 → G2: S3 runs (main session) (ran before the M4 gate while M4-09 was open, M4 review N1, open item there)
  - Gate: 300 runs, check, then `collect_runs.py runs --out results/real/runs.csv` (all sets in one file). M5 exit 1.
  - Depends on: M4-09.
- [x] M5-02 → M5 → G3, RQ1: S3 analysis and verdict commit (main session) (before the M4 gate, M4 review N1)
  - Gate: `analyze.py --set S3` writes `verdict.json`, `improvement.csv`, figures. M5 exit 2.
  - Depends on: M5-01.
- [x] M5-03 → M5 → G3: root-cause memos (data-analyst)
  - Static: one `root_cause_<distribution>.md` per non-improving distribution, citing `queries.csv` branch and `reached` evidence by path. M5 exit 3.
  - Depends on: M5-02.
- [x] M5-04 → M5: S4 runs and analysis (main session) (300 runs, 0 failed, verdict D-073: `results/real/S3/run_log.txt` "S4 precheck and verdict", `results/real/S4/check_S4.log`, `verdict.json`, `improvement.csv`. Ran before the M4 gate, M4 review N1)
  - Gate: 300 runs, or 120 under R7. Check, collect, analyze. M5 exit 4.
  - Depends on: M5-02.
- [ ] M5-05 → M5 → RQ3: S5 ablation, only if time remains (main session) (deferred per D-081: after M5-08, only if the file and its D-row are committed by 2026-11-27, else skipped with that reason)
  - Static (M4-05 remainder, D-077): `prereg/S5_ablation.json` is committed and its D-row exists before any S5 run. No S5 run starts without both.
  - Gate: runs per `S5_ablation.json`, then analyze. Skipped → recorded with the reason.
  - Depends on: M5-04.
- [x] M5-06 → M5: method section prose (sonnet-writer)
  - Static: `results/real/final/method.md` from DESIGN §1, §3.3, §4. No number that is not read from a saved output path.
  - Depends on: M3 gate PASS.
- [x] M5-07 → M5: `report.py --phase final` (developer, U13)
  - Static: one page with the box plot, paired difference, cost-vs-arena chart, branch shares, `method.md`, memo links and the S4 table.
  - Depends on: M5-03, M5-06.
- [x] M5-08 → M5: final report build and render check (main session)
  - Gate: M5 exit 5. Chrome render per `rules/answering.md` §3: no horizontal scroll, no overlap.
  - Depends on: M5-07.
- [x] M5-09 → M5 → G1, G2, G3: goal check and RQ evidence (product-manager) (2026-11-17: G1, G2, G3 met; RQ1, RQ2 partly answered, RQ3 open and deferred per D-081; `PLAN.md` mission block, `RQ.md`)
  - Static: mission block goal lines marked met or not, with paths. `RQ.md` rows get evidence paths.
  - Depends on: M5-08.
