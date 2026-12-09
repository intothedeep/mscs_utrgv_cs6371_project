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
- C11 (open item, system-architect): `DESIGN.md:550` §6.2 item 8 still takes the noise line "from S1". D-045 says the S3 `cpfa` arm's own σ. The architect updates item 8 before M4-05. That point passed unchecked: now before the M5 gate (M4 review C2-N9). Still open at the project-end review. The reviewer reads this line as stale (E3). Re-dated: before M5 close.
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
- N4 (closed 2026-11-17, D-085): no replay case needed. G1 is judged at 80 m on synthetic input only, replay input exists at 10 m only, nest-origin queries are the method's usual case, and `queries.csv` holds no robot position to replay origins. Limit stated, not fixed: G1 holds for nest-origin queries on synthetic input (`results/reviews/project_end_analyst.md` §3).
  - Original text: equivalence covers synthetic input only, every query from the nest. Before M5-07, data-analyst states whether the G1 scope (`prereg/G1_bench.json` `judged_scope`) needs a replay case. A new benchmark run needs its own pre-registration.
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
- C9 (open item, system-architect): `tools/schema.py` changed after M3-12 (D-057, sha `cbc4b3dc7a95` to `a3201ef9bea7`). Column lists have no diff. The SMK manifests pin the old sha. The architect states in `DESIGN.md` §6 that a `SET_CELLS`-only change keeps old manifests valid, before M4-05. That point passed unchecked: now before the M5 gate (M4 review C2-N9). Still open at the project-end review (E3). Re-dated: before M5 close.
- C11 (open item, main session): a developer re-ran `report.py` after the cycle-2 gate run. At every later gate the main session runs and renders every report page. M3-19 carries the Gate line.
- C12 (folded into M4 review N1 and N9): set T7 has no mock set (D-057 (c)). The T7 screen started before M3 closed. The M4 gate checks it under L2 and L4.
- C13 (closed at the M4 review, cycle 1 "Carried M3 items": S0v2 re-ran on v6 at `c2ff72c`, no `src/` diff to `4415d22`): M3 exit 6 names the build at the `prereg/S2_tuning.json` commit. That file does not exist yet. S0v2 15 of 15 holds for the v5 `lib_sha` only. A `src/` change before the M4-08 commit re-runs S0v2 (`DESIGN.md:753` trigger). The main session logs `find src -newer <v5 library>` before the M4-08 commit.
- C14 (open item, system-architect): real S0v2 `cpfa` manifests carry `params.n_travel_pickups` (D-056) and 8 more `params.cpfa_attributes` keys than mock S0. `DESIGN.md:651-653` names one allowed difference. The architect updates that bullet or the mock, before M4-05. That point passed unchecked: now before the M5 gate (M4 review C2-N9). Top-level keys are equal. Still open at the project-end review (E3, architect drift 1). Re-dated: before M5 close.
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

### Closed M4 rows: archived (2026-11-17)

> M4-01 to M4-16 done, 16 rows (M4-02 superseded, D-076). M4 closed PASS, cycle 2/2 (`results/reviews/M4_gate.md` "Cycle 2"). M4-01, M4-05, M4-06, M4-09 AC PARTIALLY MET. Remainders: M4-14 (M4-01, M4-09), M4-13 (M4-06), and M5-05 first Static line (M4-05, D-077, still open). <!-- ARCHIVE: history-only -->
> Detail: [_archive/tasks.M4-M5.md](./_archive/tasks.M4-M5.md)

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
  - Consequence (added 2026-11-17, project-end review E2): `tools/report_final.py` also never ran on mock data. No S3 or S4 table number passes through these scripts. A defect in one would change which arm was frozen (D-071), not the S3 verdict arithmetic. Tuning seeds carry no claim (D-022) (`results/reviews/project_end_reviewer.md` §7).
- N10 (closed at M4-16): mock verdict re-written, keys equal the real file (M4 review C2.7).
- N11 (closed by D-080): D-065 supersedes D-062 in part. `qmap-t7b` failed under its own pre-registration (D-067), so no claim rests on it.

### Open items from the M4 cycle 2 review (non-blocking)

Review: `results/reviews/M4_gate.md` "Cycle 2", PASS, C2-N1 to C2-N9. M4 closed 2026-11-17. Carried to the M5 gate: N1 (L4) and N9 (L2) above.

- C2-N1: fixed at M4 close. M3-16, M3-17, M3-19 and M4-07 notes name `results/real/M4/gate_log.txt`.
- C2-N2: fixed at M4 close. `PLAN.md` M4 line and stub, "M4 exit" preamble, N8 and N11 lines.
- C2-N3 (open item, Fable logs D-082): D-074 names 1 of the 3 T7 edits of B3 and no commit id. It does not say the edit came after the scratchpad smoke. pm draft D-082 completes D-074. D-074 is not struck.
- C2-N4 (open item, Fable logs a D-row): exit 3b counts the M4-07 post-hoc output as substitute evidence. D-077 lists the `STATUS.md` line and the commit order, not that output. A row adds `results/real/M4/selfcheck_S3.txt` and `selfcheck_S4.txt` to the D-077 evidence.
- C2-N5 (open item, main session): the mvp3 browser render is not in the gate log. The shots sit in the scratchpad only. At the M5 gate the render result goes into the gate log. Still open at the project-end review (E3, E7: no `results/real/M5/` gate log). Re-dated: before M5 close.
- C2-N6 (open item, main session): `m413/base` holds S3 and S4 analysis outputs from 12:29, before the gate. No record says who ran it. The main session states it in the next `STATUS.md` line. Still open at the project-end review (E3). Re-dated: before M5 close.
- C2-N7 (open item, data-analyst, before M5-07): a mutant with `pct = [5, 95]` (level 0.90) passes `--selfcheck` and `--prereg-selfcheck`. No effect on the S3 and S4 verdicts: the 3 interval functions are unchanged. data-analyst writes the self-check case that pins level 0.95. A developer row follows. Due point "before M5-07" passed (E3). Re-dated: before M5 close.
- C2-N8 (open item, developer): mvp3 stage 6 (`tools/report_mvp3.py`) prints `lib_sha` as a raw Python dict. Stage 1 does not say which build the saved M3 build log is. Still open at the project-end review (E3). Re-dated: before M5 close.
- C2-N9: open items C9, C11, C13 and C14 re-dated in place ("Open items from the M3 cycle 2 review", "M2 cycle 2"). C13 is done (M4 review cycle 1 "Carried M3 items"). C9, C11 and C14: system-architect, before the M5 gate. Re-dated 2026-11-17 (project-end E3): before M5 close.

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

### Closed M5 rows: archived (2026-11-17)

> M5-01 to M5-04 and M5-06 to M5-09 done, 8 rows. M5-01, M5-02, M5-04 ran before the M4 gate (M4 review N1). M5 stays open on M5-10 to M5-12 (M5-05 closed 2026-12-08, below). <!-- ARCHIVE: history-only -->
> Detail: [_archive/tasks.M4-M5.md](./_archive/tasks.M4-M5.md)

### Tactic: paired evaluation on fresh seeds, one decision rule (DESIGN §6.2)

- [x] M5-05 → M5 → RQ3: S5 ablation, only if time remains (main session) (deferred per D-081: after M5-08, only if the file and its D-row are committed by 2026-11-27, else skipped with that reason)
  - Static (M4-05 remainder, D-077): `prereg/S5_ablation.json` is committed and its D-row exists before any S5 run. No S5 run starts without both.
  - Gate: runs per `S5_ablation.json`, then analyze. Skipped → recorded with the reason.
  - Depends on: M5-04.
  - Closed 2026-12-08 (D-092, D-094, D-095; commit `7472f7f`). Skip path not taken: D-091 skip and D-093 deferral superseded by D-092 and D-094.
  - Static: met. Criteria committed at `ab65c08`, sha in `results/real/S5/run_log.txt` line 3 and `verdict.json` `criteria_sha256`. D-rows D-092, D-094 exist. pm did not check the commit order with git (no shell).
  - Gate: met. 3,500 runs, 0 failed, check 0 problems, precheck `checked`, `set_state` `complete` (`results/real/S5/run_log.txt` lines 10 to 13). Analysis: `verdict.json`, `contrasts.csv`, `improvement.csv`, memo `interpretation.md` with root-cause memos §7.
  - Follow-ups opened in this edit: M5-10, M5-11, M5-12.
- [x] M5-10 → M5: report and slides reflect S5 (owner decides whether to update; M5 exit item 4 "S5 is reported if run")
  - 2026-12-10: closed by D-096. Owner: S5 is not used; report and slides state the ablation as future work (main.tex 4 spots, slides.tex 5 spots, "not run" wording removed). Exit item 4 is met by the owner decision, not by reporting S5.
  - Now: `paper_report/main.tex` §Future work, lines 54, 558, 724 and `paper_report/slides/slides.tex` lines 362, 366, 389, 404 say the ablation was not run.
  - AC (if owner says update): a grep of `paper_report/` for "not run, for lack of time" and "We did not run the ablation" finds 0 hits. S5 numbers come from `results/real/S5/` files only.
  - AC (if owner says keep): the owner's words and a D-row are logged. The report states S5 ran after submission, or the D-row records why not.
- [x] M5-11 → M5 → RQ3: memo verification requests (main session, "Allowed locally" saved-output runs)
  - 2026-12-10: done. `results/real/S5/memo_checks.py` and `memo_checks.json`; 3 of 4 checks confirm, check 1 corrects 2 pair counts (9,873, 6,391), check 3 corrects the seed-2014 shift to 2.77; memo §11 added.
  - Source: `results/real/S5/interpretation.md` §10 items 1 to 4.
  - AC: each item has a saved output file under `results/real/S5/` and a one-line result in the memo §10. A result that contradicts §7 adds a memo correction.
- [ ] M5-12 → M5 → RQ3: next step after S5 per prereg case A (Fable picks, D-row first)
  - 2026-12-10: deferred by D-097. Listed as future work (options A to D, `results/real/S5/interpretation.md` §8). Picked after the team report is done.
  - Options: `results/real/S5/interpretation.md` §8 table, A to D.
  - AC: one D-row names the pick and rejects the rest with reasons. A pick of A, B or C has its criteria file committed before any run (PLAN "How tasks close"). The Mission line stays with the owner (D-085).

### Open items from the project-end review (non-blocking)

Reviews: `results/reviews/project_end_reviewer.md` (PASS, E1 to E17), `project_end_architect.md`, `project_end_analyst.md`. Handling: D-084, D-085. Due point for every open item: before M5 close. Numbers stay in those files.

- Owner (open item): Mission line vs measured mechanism (D-085). The gain path is the `QMap` pheromone skip, not finding unsearched ground (architect §3.1). Only the owner keeps or rewords the Mission line.
- E1: closed by D-084. S3 leads, S4 is shown beside it with the nest reading stated.
- E2: closed 2026-11-17. N9 consequence line added (M4 cycle 1 open items).
- E3: re-dated in this edit on C9, C11, C14, C2-N5 to C2-N8 and C2-N9. N4 closed (D-085). The items stay open under their own owners.
- E4 (open item, main session): M5-05 unchanged (D-081). M5 cannot close before M5-05 runs or is recorded as skipped, by 2026-11-27.
  - 2026-12-08: M5-05 ran and closed (D-094). This blocker is gone. M5 now waits on M5-10 to M5-12.
- E5: closed 2026-11-17 by check. `method.md` no longer holds the untraced counter count (Grep `65,536`: 0 hits). Fix logged in `STATUS.md` line 147.
- E6 (open item, developer): `final/index.html` prints a literal `<code>` tag in one table header (`report_final.py` escape).
- E7 (open item, main session): no M5 gate log under `results/real/M5/`. The M5-08 render result goes there (C2-N5).
- E8 (open item, product-manager): the M5-09 mission-block status lines and the honest-reading scope have no D-row (`rules/docs.md` §8).
- E9 (open item, developer): site Table 8 labels S0v2 as build v4. The cited file holds the v6 runs.
- E10 (open item, developer): site `index.html` task counts differ from the `PLAN.md` stub.
- E11 (open item, developer): site Table 13 "R4 line" cells are empty.
- E12 (open item, developer): the final page builds only inside the parent repo (theme path, `tools/report_common.py:18`).
- E13 (open item, product-manager): `PLAN.md` "Open items for the architect" line on DESIGN §0 draft goal IDs is stale.
- E14 (open item, developer): final page figures and tables carry no numbers. 6 method tables have empty captions.
- E15 (open item, developer): final page states neither the G2 count nor that S5 was not run.
  - 2026-12-08: the S5 half is stale. S5 ran (M5-05). The final page and site should now report S5 results, not "not run". Not re-checked against the pages. The G2-count half is unchanged.
- E16 (open item, data-analyst): final page §2 quotes memo numbers for clustered only. Powerlaw support sits in `S4/sensitivity_note.md` Table 2.
- E17 (accepted, no owner): 1 WARN in `S4/check_S4.log`, inside the D-043 bound. Recorded only.
- Candidate 1 (open item, Fable picks): ablation `qmap-nomem` and `qmap-nores` with existing attributes. This is the S5 ablation of RQ3 (M5-05, D-081). No MVP1 return (architect §3.2 Table 5).
- Candidate 2 (open item, Fable picks): `MapTarget` 0, bypass without the map. About 10 lines of code. S0v2 re-runs on the new build. No MVP1 return.
- Candidate 3 (open item, Fable picks): measure `repeat_search_share` in the `cpfa` arm. Needs an MVP1 return: `runs.csv` v3 column, mock regenerated, M1 gate re-run (architect §4.3 Table 8).
- Architect hand-back (open item, product-manager and system-architect): stale `DESIGN.md` and `CHANGELOG.md` lines (architect Table 2 rows 1, 2, 3, 7, 8), stale comment `tools/schema.py:61` (Table 7 row 6), one D-row for the `queries.csv` reach reading (drift 2). Progress, 2026-11-17: drift 2 D-row closed by D-086. `DESIGN.md` now holds 8 "As built at v6" notes (`STATUS.md` line 147), not re-checked row by row. Still present by Grep: `tools/schema.py` "16 configs", `CHANGELOG.md` "no ARGoS run yet". Mock frozen attributes and `DESIGN.md` §6.4 real-only `params` keys (Table 8 row 2): developer after a pick.
- `method.md` fixes (open item, sonnet-writer): architect §5 Table 9, in the fix order given there. `STATUS.md` line 147 logs accuracy fixes. Not re-checked against Table 9 line by line.
- E6 still present by Grep on 2026-11-17 (`final/index.html:303`), after the `STATUS.md` line 147 fixes. Site items E9 to E11 not re-checked.
- Analyst fix list (open item, roles as listed): `project_end_analyst.md` §6 Table 6 items 1 to 4 and 7. Item 1: the script ran (`results/real/final/rq2_run_log.txt`). `rq2_query_cost.md` Table 4 cells still read "pending" (data-analyst). Items 5 and 6 are done in this edit (`RQ.md`, N4).
