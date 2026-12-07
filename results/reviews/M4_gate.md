# M4 gate review (tuning, freeze, final pre-registration, S3 and S4 runs)

- Date: 2026-11-17. Reviewer gate, `cycle 1/2`. Recovery: the dispatch says 1/2, `PLAN.md` says 0/2 (see B2).
- Target: `TASKS.md` "M4 exit", the rows tagged `→ M4`, and the S3 and S4 runs that followed.
- State reviewed: git `f5af006`. Untracked during the review: `results/real/S3/root_cause.md` and `root_cause_numbers.py` (M5-03 work of another session, not reviewed).
- Method: saved outputs only. No build and no ARGoS run. Python ran on a scratchpad copy.
- Scope: procedure only. The size of the score is not judged.

## Verdict: ISSUE

The measurement procedure holds. The 8 dispatch checks pass on the saved data. B3 is a record error found beside checks 2 and 7.
The gate fails on 3 blocking findings in the living docs and the decision log. None needs a new run.

| ID | Blocking finding | Class | Route |
| --- | --- | --- | --- |
| B1 | "M4 exit" items 1 and 3 name files and counts that do not exist. No D-row re-cuts them | hierarchy (H1, exit criterion) | product-manager |
| B2 | 9 rows tagged `→ M4` are open. M4-06 is ticked with 2 unmet AC lines | hierarchy (H1, task level) | product-manager |
| B3 | 4 records say an edit came "before the first commit". Git shows a second commit. One T7 no-verdict state moved to report-only in that edit, with no D-row | hierarchy (H2) | product-manager |

Non-blocking findings: 11 (N1 to N11).

## The 8 dispatch checks

| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Order: criteria committed before the runs | PASS | Table "Order" below |
| 2 | No criteria change after a run | PASS | Manifest `prereg_sha` equals the current file hash in all 5 sets |
| 3 | Freeze matches | PASS | S3 and S4 `qmap` attributes equal S2 `qmap-s2c07` in 150 + 150 manifests |
| 4 | Seeds 2001 to 2050 unused before S3 and S4 | PASS | `runs.csv`: 300 S3 rows and 300 S4 rows, no other set |
| 5 | Verdict code is faithful | PASS | 5 re-runs byte-equal, plus an independent recomputation |
| 6 | Pinning | PASS, with N3 | `git_dirty` 0, one commit per set, one `lib_sha` across SW, S2, S3, S4 |
| 7 | Main-session mistakes recorded | PASS for the 2 named mistakes | `STATUS.md:116`, `STATUS.md:120`, D-070. A further record error is B3 |
| 8 | Figures | PASS | `results/real/S3/fig_boxplot_3dist.png` read |

### Order (check 1)

| Set | Criteria file | Commit of the file | Run folders start | Manifest `git_commit` |
| --- | --- | --- | --- | --- |
| T7 | `prereg/T7_screen.json` | `367ba0d`, 03:34:12 | 03:40:37 | `367ba0d` (210) |
| SW | `prereg/step2_screen.json` | `c2ff72c`, 05:10:01 | 05:12:45 | `c2ff72c` (420) |
| S2 | `prereg/S2_tuning.json`, `S2_grid.json` | `4036f0b`, 08:34:10 | 08:34:26 | `4036f0b` (630) |
| S3 | `prereg/S3_eval.json` | `4415d22`, 09:34:31 | 09:34:45 | `4415d22` (300) |
| S4 | `prereg/S4_eval.json` | `4415d22`, 09:34:31 | 09:58:21 | `4415d22` (300) |

- `prereg/frozen_qmap.json` and `params_qmap_frozen.json` entered git at `f21ac6a` (09:24:32), before the S3 criteria commit.
- The arm params files entered git with their criteria file: `params_qmap_t7.json` at `367ba0d`, the 4 SW files at `c2ff72c`.
- No T7, SW, S2, S3 or S4 run folder exists under `x_runs_archive/`. The archive holds S0v2 only.

### No change after runs (check 2)

- Every manifest `prereg_sha` equals the sha256 of today's file: T7 `78ce65e0`, SW `237a2d63`, S2 `4cbde22a`, S3 `c8004c09`, S4 `01861afb`.
- D-060: `prereg/T7_screen.json` did not change after `367ba0d`. The reading "set T7" changes no threshold, arm or seed. PASS.
- D-072 bracket fix: `S3_eval.json` has one commit, so the fix came before it. PASS.
- D-063 changes the next step that `T7_screen.json` `fail_meaning.action` names. It changes no threshold of a run. It is logged before the SW criteria commit (N8).
- The edits that came before the runs are in B3.

### Freeze (check 3)

- `S2_verdict.json` `frozen_config.levels`: `SwitchWithin` 1000, `RHalo` 0.6, `QMap` 0.5, `TRes` 60.
- `prereg/frozen_qmap.json` and `prereg/params_qmap_frozen.json` hold the same 4 values.
- S2 `qmap-s2c07` (70 manifests), S3 `qmap` (150) and S4 `qmap` (150) carry one identical `cpfa_attributes` set each. The three sets are equal.
- S3 and S4 `cpfa` manifests equal the S2 `cpfa` set.
- Nest radius: S3 0.25 in 300 manifests, S4 0.137 in 300 manifests.

### Seeds (check 4)

- `results/real/runs.csv`: seeds 2001 to 2050 appear in sets S3 and S4 only.
- `runs/` and `x_runs_archive/`: no other manifest has a seed in that range.
- Mock S3 (generated data, `mock/`) uses the same seed numbers. It is not a real run.
- Scratchpad: 2 stub folders (`m2tools/runs/S4`, `env.argos` "stub", `wall_s` 0.01) and 1 plan-only folder (`m2rec/plan_runs/S3`, no output). No ARGoS run.

### Verdict code (check 5)

Re-runs on the scratchpad copy. The repo stayed untouched.

| Script | Input state | Outputs compared | Result |
| --- | --- | --- | --- |
| `eval_precheck.py --set S3`, `analyze.py --set S3` | current | `precheck.json`, `verdict.json`, `improvement.csv`, `analyze_log.txt`, 3 figures | byte-equal (7 of 7) |
| `eval_precheck.py --set S4`, `analyze.py --set S4` | current | the same 7 files | byte-equal (7 of 7) |
| `s2_verdict.py` | `runs.csv` of `f21ac6a` | `S2_verdict.json`, `S2_config_table.csv`, `S2_contrasts.csv`, `S2_effects.csv` | byte-equal (4 of 4) |
| `sw_verdict.py` | `runs.csv` of `c19a621` | `SW_verdict.json`, `SW_contrasts.csv` | byte-equal (2 of 2) |
| `t7_verdict.py` | `runs.csv` of `c2ff72c`, S0v2 v5 folders and `x_invariance_v5.json` | `T7_verdict.json`, `T7_contrasts.csv` | byte-equal (2 of 2) |

- The script hashes in the 3 screen verdict files equal the files in the repo.
- Independent recomputation (reviewer script, numpy, from `runs.csv` only):
  - S3 and S4: improvement, both interval ends and the verdict word match in 6 of 6 cells.
  - S2: all 8 configs pass E1 and E2. The largest `score_3d` is `qmap-s2c07`.
  - SW: only `qmap-sw` passes C1, C2 and C3.
  - T7: C1 random −5.20 against the line 7.77 fails. C2 powerlaw −42.20 against −23.97 fails.
- `analyze.py` changed after `4415d22` (N2). `bootstrap_interval`, `improvement` and `decide` have no diff since `1baad3b`.
- `eval_precheck.py` checks the 6 states in the listed order, with exact string compare.
- The copy outputs carry re-run file times (12:07), so the compare is not of untouched copies.
- Limit: the no-verdict states of T7, SW and S2 were re-run, not recomputed by a second script. The S2 `qmap-s2c01` and SW `qmap-sw` contrasts are equal in the recomputation (+7.20, −11.70, −5.80).

### Pinning (check 6)

| Set | `git_commit` | `git_dirty` | `code_version` | `lib_sha` tuples | `tools_dirty` |
| --- | --- | --- | --- | --- | --- |
| T7 | `367ba0d` | 0 | v5 | 1 | 0 |
| SW | `c2ff72c` | 0 | v6 | 1 | 0 |
| S2 | `4036f0b` | 0 | v6 | 1 | 0 |
| S3 | `4415d22` | 0 | v6 | 1 | 0 |
| S4 | `4415d22` | 0 | v6 | 1 | 1 (N3) |

- `git diff c2ff72c 4415d22 -- src` is empty. SW, S2, S3, S4 and S0v2 share one v6 `lib_sha`. So the clean S0v2 run covers all four.

### Mistakes recorded (check 7)

- D-068 smoke: `STATUS.md:120` is struck and marked superseded. D-070 withdraws the reading and drops the factor. PASS.
- Dirty S0v2 on v6: `STATUS.md:116` records it. The folder is `x_runs_archive/S0v2_v6dirty` (30 manifests, `git_dirty` 1). The verdict file is `x_invariance_v6dirty.json`. The clean re-run is at `c2ff72c`. PASS.
- `results/real/SW/run_log.txt` line 1 does not call the first pass dirty (N7).

### Figures (check 8)

- Assignment text: a box plot of the 3 distributions, 50 runs each, against the original CPFA, with the percentage improvement.
- `fig_boxplot_3dist.png` (S3): 3 distributions, gray `cpfa` box, blue `qmap` box, 50 points each, word and interval above each pair. No overlap.
- The printed values equal `improvement.csv`: +2.6 [+0.2, +6.3], +12.6 [+2.9, +24.4], +6.4 [−3.2, +18.0].
- `improvement.csv` holds means, medians, improvement, interval, verdict, Wilcoxon p, Holm p and the detectable size per distribution.

## Blocking findings

### B1. "M4 exit" text does not match the artifacts (hierarchy, H1)

| Exit item | As written | In the repo |
| --- | --- | --- |
| 1 | `results/real/S2/tuning_table.csv`, 270 runs, rounds | `S2_config_table.csv`, 630 runs, one factorial batch (D-068, D-070) |
| 2 | frozen values in a D-row | D-071. Met |
| 3 | `S3_eval.json`, `S4_sens.json`, `S5_ablation.json` committed, self-check passed before any S3 run | `S3_eval.json`, `S4_eval.json`. No S5 file. Self-check: one `STATUS.md:127` line, no saved output |
| 4 | gate review `recovery 0/2` | this review. Counter: see B2 |

- D-068, D-070 and D-072 change the design. No row re-cuts the exit items.
- `PLAN.md` "Fixed paths" still names `tuning_table.csv`, `pick.json`, `S4_sens.json` and `S5_ablation.json`.
- A changed exit criterion needs its own D-row (`rules/core.md` Decision hierarchy, "Log first").
- The self-check itself holds: the reviewer ran `analyze.py --selfcheck --criteria` on both real files, exit 0.
- Fix: one D-row that re-cuts items 1 and 3, states the S5 status, then the edited exit text.

### B2. Counters and task rows are stale (hierarchy, H1)

- Counter mismatch: the dispatch counts recovery 1/2. The `PLAN.md` M4 line says `recovery 0/2`. The `recover` skill step 3 counts the original approach as recovery 0, and D-067 calls the M4 recover "approach 0". The product-manager states which value holds.
- The `PLAN.md` stub still says "T7 verdict next" and "24 open".
- Open rows whose work is done or replaced: M3-16, M3-17, M3-19, M4-01, M4-02, M4-04, M4-07, M4-08, M4-09. M5-04 is open and S4 ran.
- M4-02 names `tune.py` and `pick.py`. Neither exists. `s2_verdict.py` replaced them without a row change.
- M4-06 is ticked, and 2 AC lines are unmet:
  - `analyze.py --prereg-selfcheck` does not exist. No 5-mutant breakage log exists for the real S3 file.
  - `analyze.py` has no `prereg_sha` refusal. `eval_precheck.py` `sha_mismatch` does that job.
- M4-07 asks for the self-check output committed with the files. No such file exists.
- M4-10 names `results/real/T7/gate_log.txt`. The log is `run_log.txt`. M4-11 names `results/real/SMK/T7_screen/verdict.json`. The file is `results/real/T7/T7_verdict.json` (D-060 covers this one).
- The M3-17 and M3-19 Gate lines (M2-26 comparison, mvp3 re-render) have no log in the M4 files.
- Fix: close each row against its AC (`rules/docs.md` §7). An unmet line becomes its own row or gets a D-row.

### B3. "Before the first commit" is not true in 4 records (hierarchy, H2)

| Record | Claim | Git |
| --- | --- | --- |
| D-057 (b), D-060 | T7 file edited "before its first commit" | first commit `1baad3b` (2026-11-16 23:32), edit in `367ba0d` |
| D-070, `S2_tuning.json` `written_note` | S2 file revised "before its first commit" | first commit `b2adfda` (16 configs), revision in `4036f0b` |

- Both edits came before the first run of their set. So the constraint "never change after a run" holds.
- The T7 edit did more than the rename D-057 logs:
  - `smk_reproduction` moved from `no_verdict_states` to `report_only`.
  - The no-verdict fix rule got new wording.
  - A `prior_smoke` note was added. It says a scratchpad v5 smoke ran first and its random baseline differed from SMK.
- So a no-verdict state was removed after a smoke, before the screen, with no D-row.
- Effect on the T7 verdict: none. `T7_verdict.json` shows `qmap-ref` equal to SMK on 3 of 3 pairs (165, 162, 123). The removed state would not have fired.
- Fix: one correcting D-row. It states the two commits per file and lists the 3 T7 edits. The criteria files stay as they are.

## Non-blocking findings

| ID | Finding | Class | Route |
| --- | --- | --- | --- |
| N1 | S3 and S4 are M5 work (M5-01, M5-02, M5-04). They ran before this gate. M3 item C12 is the same pattern | ladder (L4) | system-architect |
| N2 | `tools/analyze.py` and `eval_precheck.py` entered git at `f5af006`, after the runs. File times: 09:35:45 and 09:36:39, 1 to 2 minutes after the first S3 run started. `S3_eval.json` `needs_code` names both changes in advance. The diff adds only the pass filter and the N6-a rule | implementation | developer |
| N3 | All 300 S4 manifests have `params.tools_dirty` 1. The cause is the N2 edit. The 3 `tool_sha` values equal S3. No criteria line reads `tools_dirty` | implementation | main session |
| N4 | `t7_verdict.py` and `sw_verdict.py` do not reproduce on today's tree. They need the `runs.csv` of their commit. T7 also needs the S0v2 v5 state. No note says so | implementation | data-analyst |
| N5 | The S2, SW and T7 verdict scripts entered git with their outputs, after the runs. Each file names its script and hash (`rules/measurement.md` §4.1), so the link holds | implementation | main session |
| N6 | S3 `binding_order` step 4 calls `analyze.py` "the only verdict writer". `S3_eval.json` `known_mismatch` notes the `sigma_s1` key name. Kept as written | reasoning | data-analyst |
| N7 | `results/real/SW/run_log.txt` line 1 does not label the 05:07 S0v2 pass as dirty. `STATUS.md:116` does | implementation | main session |
| N8 | D-063 drops the two steps that `T7_screen.json` `fail_meaning.action` names, after the T7 data. The row says so and gives the reason. It says "as the skill requires". The `recover` skill loop (steps 2 and 5) plans candidates before the run and has no line on a re-plan after data | hierarchy (H2), logged | product-manager |
| N9 | Set T7 and set SW have no mock set (D-057 (c)). `s2_verdict.py` and `eval_precheck.py` read `runs/` only and never ran on mock data. All are real-data stages with no back end | ladder (L2) | system-architect |
| N10 | The committed `results/mock/S3/verdict_MOCK.json` (`e5a872f`) lacks the 2 keys `set_state` and `completeness` that the real `verdict.json` has. The mock chain was not re-run after the `analyze.py` change (M4-07, second Gate line). Reviewer re-run on the copy: exit 0, top-level keys equal the real file, `improvement_MOCK.csv` byte-equal | ladder (L1) | main session |
| N11 | D-062 rejects "T7 with a fix in the batch". D-065 adds `qmap-t7b` to the batch. D-065 "Supersedes" says none | hierarchy (H2) | product-manager |

## MVP ladder

| Check | Result | Note |
| --- | --- | --- |
| L1 schema | PASS, N10 | `runs.csv` has one 45-column header for all 10 sets. New counters stay in manifest `params` (D-056, D-064). The changed code gives mock and real the same verdict keys. The committed mock verdict file is stale |
| L2 no pipeline before mocks | PASS, N9 | The S3 analysis path ran on mock in M1 and again in this review. The screen and precheck scripts have no mock run |
| L3 mock isolated | PASS | `runs.csv` `mock` is 0 in 2,015 rows. Real analyses read `runs/` only |
| L4 previous exit closed | ISSUE, non-blocking (N1) | M3 closed with PASS. M5 runs started before the M4 gate |

## Hierarchy

| Check | Result | Note |
| --- | --- | --- |
| H1 trace | ISSUE (B1, B2) | Mission block present. Rows tag milestones. The M4 counter and exit text are stale |
| H2 decisions logged | ISSUE (B3) | D-054 to D-073 cover every other choice. Each Why names a mission-block line |

## Carried M3 items

| Item | State at this gate |
| --- | --- |
| C1 (first v5 `qmap` evidence, L4) | Closed. T7 `qmap-ref` ran on v5: 70 runs pass the check, and seed 1001 equals SMK on 3 of 3 distributions |
| C8 (log header names the clean-tree scope) | Done in the S2 and S3 log headers ("src dirty files: 0"). Not in the T7 header |
| C12 (T7 has no mock, started before M3 closed) | Read under L2 and L4: N9, N1 |
| C13 (S0v2 re-run after a `src/` change) | Done. S0v2 re-ran on v6 at `c2ff72c`. `src/` has no diff from there to `4415d22` |
| C9, C14 (architect notes in `DESIGN.md`) | Not checked |

## What a re-review needs

1. The B1 D-row and the edited "M4 exit" text.
2. The recovery counter stated once (B2), the `PLAN.md` stub, and each `→ M4` row closed against its AC.
3. The B3 correcting D-row.
4. No new ARGoS run. The saved data and verdict files stay as they are. N10 needs one mock analysis re-run only.

## Probe record (scratchpad, repo untouched)

- Folder: `/private/tmp/claude-501/-Users-tio-Documents-mscs-utrgv-mscs-utrgv-cs6371-robot/37b0c89a-c3e4-4f26-9f13-ad875c334080/scratchpad/m4review/`.
- `scan.py`: manifest scan of 2,105 run folders (pinning, seeds, attributes).
- `indep.py`: independent recomputation of the deciding numbers.
- `copy/`: copy of `tools/`, `prereg/`, `runs/`, `x_runs_archive/`, `results/real/` for the 5 re-runs and the 2 self-checks.
- Form of every run: `OMP_NUM_THREADS=1 timeout 300 uv run python ...`, saved data only.
- `git status` after the probes: no tracked file changed.

## Cycle 2 (2026-11-17)

- Reviewer gate, `cycle 2/2; recovery 0/2` (D-075). State reviewed: git `e5234e1`, clean tree.
- Target: B1 to B3, "M4 exit" items 1 to 8, `results/real/M4/gate_log.txt`, the `tools/analyze.py` diff, the mvp3 pages, the open N items.
- Method: saved outputs only. No build and no ARGoS run. Python ran on a scratchpad copy.

### C2.1 Verdict: PASS

B1, B2 and B3 are closed. Every "M4 exit" item holds. No blocking finding.
Non-blocking findings: 9 (C2-N1 to C2-N9). Carried open: N1 and N9 of cycle 1.

Why the stale texts of C2-N1 and C2-N2 do not block, against the B2 standard of cycle 1:

| Point | Cycle 1 (B2) | Cycle 2 |
| --- | --- | --- |
| Work behind the rows | 5 Gate lines had never run | every Gate and Static line has a log line or a file (C2.3) |
| Unmet AC line with no row (`rules/docs.md` §7) | 2 lines of M4-06 | none found. Each remainder is a row (M4-13) or a D-row (D-076, D-077) |
| Counter value | two values, no rule cited | one value. D-075 cites `skills/recover` step 3 |
| What is left | open rows and missing work | 4 stale words "open" and one stale stub, both state text |

- The stub and the M4 line change again in the edit that closes M4. The product-manager fixes C2-N1 and C2-N2 in that same edit.

### C2.2 Blocking items of cycle 1

| ID | Result | Evidence |
| --- | --- | --- |
| B1 | CLOSED | D-076 re-cuts exit item 1. D-077 re-cuts item 3 and states the S5 status (3d). `TASKS.md` "M4 exit" holds 1a to 1c and 3a to 3d. `PLAN.md:64` strikes `tuning_table.csv` and `pick.json`. `PLAN.md:68` names `S4_eval.json` and limits `S5_ablation.json` |
| B2 | CLOSED, with C2-N1 and C2-N2 | Recovery stated once as 0/2 (D-075, `PLAN.md:25`, "M4 exit" preamble). All 19 rows tagged `→ M4` are `[x]`. M4-02 is struck as superseded (D-076). M4-01, M4-05, M4-06 and M4-09 carry `AC PARTIALLY MET` with a named remainder. M4-06 remainder is M4-13, and it ran |
| B3 | CLOSED, with C2-N3 | D-074 corrects the phrase to "before any run of the set" for D-057, D-060 and D-070. It logs the `smk_reproduction` move to report-only. It cites this file's B3 table for the commits |

### C2.3 "M4 exit" items

| Item | Result | Evidence |
| --- | --- | --- |
| 1a to 1c | PASS | Cycle 1 checks 1, 5 and 6. `results/real/S2`, `T7`, `SW` have no diff since `f5af006` except the 2 memos |
| 2 | PASS | D-071, cycle 1 check 3 |
| 3a | PASS | `4415d22`, cycle 1 "Order" |
| 3b | PASS by D-077 | D-077 exists. M4-07 is `[x]`. `selfcheck_S3.txt` and `selfcheck_S4.txt` each start with "post-hoc, after the S3 and S4 runs". See C2-N4 |
| 3c | PASS | Reviewer re-run: `analyze.py --set S3` and `--set S4` pass the new sha check on 300 + 300 manifests |
| 3d | PASS | No `prereg/S5_ablation.json`. No S5 run folder. M5-05 is open |
| 4 | done | Cycle 1 above |
| 5 | PASS | D-074 to D-080 are in `DECISIONS.md`. File time 12:28, before the gate run (12:32) |
| 6 | PASS, with C2-N1 | 19 of 19 rows `[x]`. Each AC line read against the log: table below |
| 7 | PASS | `results/real/M4/gate_log.txt`, 140 lines, commands with exit codes |
| 8 | this review | PASS |

AC lines of the rows closed at M4-16, read against `gate_log.txt`:

| Row | Line | Result |
| --- | --- | --- |
| M3-16 | S1 check, 90 result files | exit 0, 90 files, 1 WARN. `runs/S1` holds 90 `check_result.json` and `configs.csv` |
| M3-16 | `find src -newer`, 3 greps, `tool_sha` scan | no newer file. 3 greps exit 1, as the M2-21, M2-24 and M2-25 lines want. SMK 3 of 3, S0v2 30 of 30 |
| M3-17 | comparison prints no `None`, NOTE lines printed | "equal: True", "None present: False", 1 NOTE line |
| M4-07 | both self-checks, 2 files | exit 0 on both files, both commands |
| M4-07 | M1 exit 4 on the mock criteria | exit 0, 3 verdicts. Mock keys equal the real keys (reviewer diff: equal) |
| M4-13 | `--prereg-selfcheck`, range refusal | exit 0 on both files. Reviewer probe: level 0.5 exits 1 |
| M4-13 | 5 mutants exit 1 | 5 of 5. Each mutant folder differs from the tree in 1 or 2 lines of `bootstrap_interval` |
| M4-13 | sha refusal | exit 1, run named |
| M4-13 | verdict re-run equal | words and interval ends equal in 6 of 6 cells |
| M4-14 | 6 D-rows, D-078 shas | present. The 2 shas equal `shasum` of the criteria files |
| M4-15 | N4 and N7 notes | `T7_memo.md:125-127`, `SW_memo.md:101`, `:108-111` |
| M3-19 | page text and columns | C2.6 |

### C2.4 Gate log holds real outputs

- File times agree with the log header: commit `5a99bbb` 12:31:56, `runs/S1` results 12:32:03, self-check files 12:32:16, pages 12:32:21, log 12:32:44, commit `e5234e1` 12:33:08.
- Reviewer re-runs on `m4review2/copy` (tools, `prereg/`, `runs/S3`, `runs/S4`, `results/real`):

| Log line | Reviewer result |
| --- | --- |
| `--prereg-selfcheck` on S3 and S4 | "prereg selfcheck passed", exit 0, both |
| `--set S3`, `--set S4` | the same 6 printed lines as the log, exit 0 |
| verdict files | `improvement.csv`, `analyze_log.txt` and `fig_boxplot_3dist.png` byte-equal to the repo. `verdict.json` differs in `code_sha256` only |
| sha refusal | another run (`20261117-093445_cpfa_random_s2037`) given another sha: exit 1, run named |

- The log keeps one failed comparison (a traceback) and its corrected re-run at the end. Nothing is hidden.

### C2.5 `tools/analyze.py` since `f5af006`

- `git diff --numstat`: 27 added, 0 deleted.
- Added: `prereg_sha_mismatch`, the refusal block for real sets, the `--prereg-selfcheck` option.
- `decide`, `improvement` and `bootstrap_interval`: one sha256 of the 3 function texts at `1baad3b`, `f5af006` and `e5234e1`.
- `tools/analyze_selfcheck.py`: `selfcheck` has no diff. `prereg_selfcheck` is new and adds the identical-arms case.
- `CHANGELOG.md:23-24` records both tool changes and the `code_sha256` consequence.

### C2.6 mvp3 pages against M3-19

| Static item | Result | Evidence |
| --- | --- | --- |
| Stage 3 and the index name 18 synthetic and 3 replay cases, read from `bench.csv` | PASS | Both pages say so. Reviewer count from `bench.csv`: 18 and 3. `report_mvp3.py:87-94` counts, no typed number |
| Stage 5 shows a per-query cost column | PASS | Column "nodes visited per query (mean)" beside `n_queries` |
| `grep -n 'M3 build' tools/report_mvp3.py` exits 1 | PASS | exit 1 |
| Stage 1 and stage 6 name the build by `code_version` | PASS, with C2-N8 | Stage 1: "SMK runs: code_version v4. S0v2 runs: code_version v6". Stage 6: "code_version v6" |
| Re-render at the gate | PASS, with C2-N5 | 6 stages ran, page files 12:32 |

- Reviewer render (Chrome, 1040 px): index, stage 1, stage 3, stage 5. No horizontal scroll and no overlap.

### C2.7 N items of cycle 1

| ID | State | Record |
| --- | --- | --- |
| N1 | open, recorded | `TASKS.md` "Open items from the M4 cycle 1 review": 3 consequences. `PLAN.md:77` names it as the gating fact |
| N2, N3 | closed | `CHANGELOG.md:23` |
| N4, N7 | closed | M4-15 memos |
| N5, N6 | accepted | open-items list, with the reason |
| N8 | closed | D-079 |
| N9 | open, recorded | open-items list. The M5 gate reads it under L2 |
| N10 | closed | mock verdict re-written, keys equal |
| N11 | closed | D-080 |

N1 in this cycle:

- The record says S3 and S4 ran before the M4 gate, and M5-01 and M5-02 were ticked while M4-09 was open.
- Its second consequence did not fire. `prereg/`, `src/` and the S2, T7 and SW verdict files have no diff since `f5af006`.
- `runs/` is not in git. The reviewer re-run stands in: 600 manifests pass the sha check and both verdicts reproduce.
- So the freeze and the criteria that S3 and S4 rest on are unchanged by this recover.
- N1 stays an L4 finding. The M5 gate and the project-end review read it.

### C2.8 Non-blocking findings

| ID | Finding | Class | Route |
| --- | --- | --- | --- |
| C2-N1 | M3-16, M3-17, M3-19 and M4-07 are `[x]`, and their notes still say "open ... Runs at M4-16". No note names `results/real/M4/gate_log.txt` | hierarchy (H1) | product-manager |
| C2-N2 | `PLAN.md:76-78` stub says "14 open (M4-tagged 8)" and "Next: Fable logs D-075". `TASKS.md` has 6 open rows, all M5. `PLAN.md:25` says `cycle 1/2`. The "M4 exit" preamble and the N8 and N11 lines still say "pm drafts". The 2 last commits ticked rows without the stub (`rules/docs.md` §1) | hierarchy (H1) | product-manager |
| C2-N3 | D-074 names 1 of the 3 T7 edits of B3 and no commit id. It does not say the edit came after the scratchpad smoke. The B3 table it cites holds all of it | hierarchy (H2) | product-manager |
| C2-N4 | Exit 3b lists the M4-07 post-hoc output as substitute evidence. D-077 lists the `STATUS.md` line and the commit order, not that output. D-077 was logged before M4-16 | hierarchy (H2) | product-manager |
| C2-N5 | The browser render of mvp3 is not in the gate log. `STATUS.md` says 7 pages checked. The shots are in the scratchpad only (`m416/shots`). The first mutant header points to the developer scratchpad | implementation | main session |
| C2-N6 | M4-13 says developers never run. `m413/base` holds S3 and S4 analysis outputs from 12:29, before the gate. The log calls `m413` "developer verification". No record says who ran it. Saved data, scratchpad copy | implementation | main session |
| C2-N7 | A mutant with `pct = [5, 95]` (level 0.90) passes `--selfcheck` and `--prereg-selfcheck`, exit 0 on the S3 file. The M1 cycle 2 note C2.5 asked for a case that pins 0.95. No effect on the S3 and S4 verdicts: the 3 functions are unchanged, and cycle 1 recomputed the intervals with a second script | reasoning | data-analyst |
| C2-N8 | Stage 6 prints `lib_sha` as a raw Python dict. The page had it before this render. Stage 1 names v4 and v6 from the manifests beside the saved M3 build log, and does not say which build that log is | implementation | developer |
| C2-N9 | Open items C9, C11, C13 and C14 still read "before M4-05" or "before the M4-08 commit". Both passed. Cycle 1 found C13 done. C9 and C14 were not checked in either cycle | hierarchy (H1) | system-architect |

### C2.9 Ladder and hierarchy

| Check | Result | Note |
| --- | --- | --- |
| L1 schema | PASS | N10 closed. Mock and real verdict files have equal top-level keys |
| L2 no pipeline before mocks | PASS, N9 open | unchanged from cycle 1 |
| L3 mock isolated | PASS | The mock re-run wrote under `results/mock/S3` only. The sha check skips mock sets by the mock mark |
| L4 previous exit closed | ISSUE, non-blocking (N1) | recorded with consequences |
| H1 trace | PASS, with C2-N1, C2-N2, C2-N9 | 19 of 19 rows tag `→ M4`. `cycle 2/2` and `recovery 0/2` do not pass their limits |
| H2 decisions logged | PASS, with C2-N3, C2-N4 | D-074 to D-080. Each Why names a mission-block line or Constraints |

### C2.10 Probe record (scratchpad, repo untouched)

- Folder: `/private/tmp/claude-501/-Users-tio-Documents-mscs-utrgv-mscs-utrgv-cs6371-robot/37b0c89a-c3e4-4f26-9f13-ad875c334080/scratchpad/m4review2/`.
- `copy/`: the re-runs of C2.4 and the sha refusal. `mut90/`: the level 0.90 mutant. `S3_badlevel.json`: the range probe. `shots/`: 5 page renders.
- Form of every run: `OMP_NUM_THREADS=1 timeout 300 uv run --project <repo> python ...`, saved data only.
- `git status` after the probes: this file only.
