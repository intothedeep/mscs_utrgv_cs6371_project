# Archived task rows: M4 and M5 (closed rows only)

Moved from `TASKS.md` on 2026-11-17 (`rules/docs.md` §2). History only. M5-05 (open) stays live in `TASKS.md`.

## M4: tuning, freeze, pre-registration (closed 2026-11-17, cycle 2/2 PASS)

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

## M5: evaluation, verdict, report (closed rows only; M5 still open)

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
