> Completed items live in `_archive/` (cold storage, do not read unless
> investigating history). Split detail, if any, is linked from stubs below;
> a stub's state is the truth if it and the detail disagree.

# Plan: p2_assigned_informed_search (informed search for CPFA swarms)

## Mission block

- Mission: Find ground no robot has searched, so the swarm collects more in 12 minutes. Keep server cost small as swarms and arenas grow. (Fable, owner-delegated, 2026-11-12, D-003)
- Vision: One page shows 3-distribution box plots with % improvement over original CPFA and its interval. A query-cost vs arena-size chart sits beside the student grid. Each failure has a cause. (Fable, owner-delegated, 2026-11-12, D-004)
- Constraints:
  - Local runs: one core, `timeout`, sequential, main session only (D-002). Agents never build, run or commit.
  - Vendor code `vendor/Collision_Free_CPFA/` at `9480f2e` is never edited (D-001).
  - Switch off (`InformedSearch="0"`) gives runs identical to the vendor build (DESIGN §4.3).
  - Criteria are pre-registered before the run. They never change after a run (`rules/measurement.md` §1).
- G1: By 2026-11-21, benchmark verdict. Measure: at 80 m and 400,000 points, option B median operations per query ≤ 1 % of a flat-list scan, and below the student grid at the same resolution. Memory line per DESIGN §5.2. (Fable, owner-delegated, 2026-11-12, D-005)
  - Status 2026-11-17 (M5-09): MET. Lines 1 to 3 pass, `"G1": "pass"`; the M3 gate recomputed it, cycle 2 "G1 unchanged". Evidence: `results/real/bench/G1_verdict.json`, `results/reviews/M3_gate.md` (exit item 4, "Benchmark replay and G1"), `results/real/final/index.html` §3.
- G2: By 2026-11-27, 300 evaluation runs done. Measure: runs passing checks out of 300, plus a per-distribution improvement table. (Fable, owner-delegated, 2026-11-12, D-005)
  - Status 2026-11-17 (M5-09): MET. S3 `set_state` complete, 50 of 50 pairs per distribution (300 runs), improvement table on the final page. Evidence: `results/real/S3/verdict.json` (`completeness`), `results/real/S3/check_S3.log` (300 runs, 0 failed), `results/real/S3/improvement.csv`, `results/real/final/index.html` §1, D-073.
- G3: By 2026-11-27, a committed `verdict.json`, plus a root-cause memo for each distribution with no confirmed improvement. (Fable, owner-delegated, 2026-11-12, D-005)
  - Status 2026-11-17 (M5-09): MET. Verdicts in commit `f5af006`; memos for the 3 non-improving cells (S3 clustered, S4 random, S4 powerlaw, D-073) in commit `b9f7a54` (per reflog message; the M5 gate confirms the tree). Evidence: `results/real/S3/verdict.json`, `results/real/S4/verdict.json`, `results/real/S3/root_cause_clustered.md`, `results/real/S4/root_cause_random.md`, `results/real/S4/root_cause_powerlaw.md`, index `results/real/S3/root_cause.md`.
- Goals (question-type): [RQ.md](./RQ.md): 0 open, 3 partly answered (D-005; 2026-11-17: RQ1, RQ2 partly answered; 2026-12-08: RQ3 partly answered by S5)
- S1 → G1, G2, G3: option B, region quadtree with availability summaries and reservation. Option A (fine grid) stays as fallback behind the same interface (picked: B of A/B/C, Fable owner-delegated 2026-11-12, D-010). Listed alternatives: A, C.
- M1 → S1: MVP1 shape, mock end-to-end, by 2026-11-14. Exit: TASKS.md "M1 exit". Closed 2026-11-16: approach 1 cycle 1 PASS (results/reviews/M1_gate.md). Approach 0 stopped by K1 (D-042). cycle 1/2; recovery 1/2
- M2 → S1 → RQ1: MVP2 baseline slice (invariance, headroom, S1 noise, 90 runs), by 2026-11-18. Exit: TASKS.md "M2 exit". Cycle 1 ISSUE, recover approach 0 (D-044). Closed 2026-11-16: cycle 2/2 PASS (results/reviews/M2_gate.md). cycle 2/2; recovery 0/2
- M3 → S1 → G1, RQ2: MVP3 map and benchmark, `qmap` smoke runs, by 2026-11-21. Exit: TASKS.md "M3 exit". Cycle 1 ISSUE, recover approach 0 (D-053). Closed 2026-11-17: cycle 2/2 PASS (results/reviews/M3_gate.md). cycle 2/2; recovery 0/2
  - Kill R6: A and B equivalence fails on 2026-11-21 → ship A, D-row.
- M4 → S1 → G2: S2 tuning (~~1,750 runs, or 1,820 with T6, D-046~~ one batch of 630 runs, D-070), freeze, S3 and S4 pre-registration committed, by 2026-11-23. Exit: TASKS.md "M4 exit" (re-cut D-076, D-077). Cycle 1 ISSUE, recover approach 0 continues (D-075). recovery stays 0: a gate ISSUE opens no new approach (skills/recover step 3). Closed 2026-11-17: cycle 2/2 PASS (results/reviews/M4_gate.md "Cycle 2"). cycle 2/2; recovery 0/2
  - Kill R10: M3 not done by 2026-11-22 → S2 skipped, start values frozen, D-row.
- M5 → S1 → G2, G3, RQ1, RQ3: S3 (300), S4 (300), S5 if time, verdict, report, by 2026-11-27. Exit: TASKS.md "M5 exit". cycle 1/2; recovery 0/2
  - S5 done 2026-12-08: 3,500 runs, precheck `checked`, `set_state` `complete` (M5-05, D-094, commit `7472f7f`). Evidence: `results/real/S5/verdict.json`, `results/real/S5/interpretation.md`.
  - Kill R7: S4 median run > 60 s → S4 reduced to 20 seeds, D-row.

Design: [DESIGN.md](./DESIGN.md). Decisions: [DECISIONS.md](./DECISIONS.md). Questions: [RQ.md](./RQ.md). Progress: [STATUS.md](./STATUS.md). Code facts: `research/baseline_code_map.md`.

## How tasks close

- Format: `[ ]` TODO, `[~]` IN PROGRESS, `[x]` DONE.
- One task = one dispatch. Gate review only, at each milestone exit (no per-task review).
- "Static AC": the developer checks it (file exists, grep, read). Developers never build or run.
- "Gate AC": checked at the gate run. The runner is the main session (D-002).
- Python tool form: `OMP_NUM_THREADS=1 timeout 300 uv run python tools/<script> ...`.
- Run drivers `run_argos.py` and `tune.py` are exempt from the 300 s cap (S1 alone takes about 540 s). Form: `OMP_NUM_THREADS=1 uv run python tools/run_argos.py <root>`. Each `argos3 -n -c run.argos` call has its own `timeout 120`, one run at a time.
- No `*.test.*` files. Behavior is checked by self-check modes and deliberate breakage at the gate. Breakage copies go to the session scratchpad, never into the repo.
- Every measured set has its pre-registration file committed and a D-row written before its first run.
- Every gate run writes its stage reports (fields: `.claude/CLAUDE.md` "System build phasing").
- Every gate runs `check_runs.py <root> --write-results` before any analysis of that set (D-053 (b)).

## Fixed paths (all tasks use these)

| What | Path | Git |
| --- | --- | --- |
| Vendor clone, `9480f2e` | `vendor/Collision_Free_CPFA/` | ignored (D-001) |
| Vendor build | `build_baseline/` | ignored |
| Our tracked source copy | `src/` | committed |
| Our diff vs vendor | `patches/ours.diff` | committed |
| Our build | `build_ours/` | ignored (M1-01 adds it) |
| Base experiment file | `vendor/Collision_Free_CPFA/experiments/Random_CPFA_r24_tag256_10by10.xml` (`xml10`) | ignored, read only |
| Python tools | `tools/` | committed |
| Mock runs | `mock/runs/<set>/<runid>/`, runid starts `MOCK_` | ignored (M1-01 adds it) |
| Real runs | `runs/<set>/<runid>/`, sets `S0det`, `S0`, `S1`, `SMK`, `S0v2`, `S2` to `S5` | ignored |
| Mock criteria file (M1 only) | `prereg/S3_eval_MOCK.json` | committed |
| Per-run summary (single contract) | `results/<mock\|real>/runs.csv` | committed |
| Stage reports and pages | `results/<mock\|real>/<phase>/` | committed |
| Benchmark outputs | `results/real/bench/` (`bench.csv`, `fig_cost_vs_arena.png`, `G1_verdict.json`) | committed |
| Headroom readings (S1) | `results/real/S1/headroom.json` | committed |
| Invariance verdict (S0, M3 re-run S0v2) | `results/real/S0/invariance.json`, `results/real/S0v2/invariance.json` | committed |
| Screens and tuning (T7, SW, S2) | `results/real/<set>/` (`<set>_verdict.json`, `run_log.txt`, `check_<set>.log`). S2 adds `S2_config_table.csv`. ~~`tuning_table.csv`, `pick.json`~~ (D-076) | committed |
| Frozen `qmap` arm | `prereg/frozen_qmap.json`, `prereg/params_qmap_frozen.json` (D-071) | committed |
| Evaluation outputs (S3, S4, S5) | `results/real/<set>/` (`improvement.csv`, `verdict.json`, figures) | committed |
| Root-cause memos | `results/real/<set>/root_cause_<distribution>.md` | committed |
| Pre-registrations | `prereg/` (`S0_invariance.json`, `S1_headroom.json`, `G1_bench.json`, `T7_screen.json`, `step2_screen.json`, `S2_tuning.json`, `S2_grid.json`, `S3_eval.json`, `S4_eval.json`). `S5_ablation.json` only before any S5 run (D-077) | committed |
| Code version ledger | `CHANGELOG.md` | committed |

- Distribution codes in `xml10` `FoodDistribution`: 0 random, 1 clustered, 2 powerlaw (`lf.cpp:234-236`, `lf.cpp:336-342`).
- Run id: `<YYYYMMDD-HHMMSS>_<arm>_<dist>_s<seed>` (DESIGN §6.4).

### Task list: split out (2026-11-12)

> Current state (2026-12-08): 4 of 5 milestones closed (M1 PASS approach 1 cycle 1, M2 PASS cycle 2/2, M3 PASS cycle 2/2, M4 PASS cycle 2/2). M5 open, cycle 1/2; recovery 0/2. Project-end review done: reviewer PASS, 0 blocking, E1 to E17 non-blocking; architect and data-analyst reports filed (D-084, D-085). M5-05 (S5) done 2026-12-08 (D-094). 3 open (M5-10, M5-11, M5-12), 0 in progress, 87 done (83 archived). G1, G2, G3 met (M5-09, mission block). <!-- see TASKS.md -->
> Gating fact: M5 waits on (1) M5-10 report and slides update for S5, the owner decides, (2) M5-11 and M5-12, and (3) the owner question "Mission line vs measured mechanism" (D-085). Non-blocking open items: TASKS.md "Open items from the project-end review" (E15 S5 half now stale).
> Next: S5 done (`results/real/S5/interpretation.md`). Open: (1) memo §10 verification requests (M5-11, main session); (2) report and slides update, owner decides (M5-10); (3) next step per prereg case A, Fable picks from memo §8 options A to D and logs a D-row (M5-12). Still open from before: D-085 fix batch (E6, `schema.py` comment, `CHANGELOG.md` v6 line, `rq2_query_cost.md` pending cells), and the owner's Mission question.
> Detail: [TASKS.md](./TASKS.md). Closed rows: [_archive/tasks.M1-M2.md](./_archive/tasks.M1-M2.md), [_archive/tasks.M3.md](./_archive/tasks.M3.md), [_archive/tasks.M4-M5.md](./_archive/tasks.M4-M5.md) <!-- ARCHIVE: history-only -->

## Open items for the architect

- DESIGN §6.7 still recommends SciPy (option 1). D-011 picked numpy only. The architect updates §6.7.
- DESIGN §0 holds draft goal IDs. It should now quote this mission block.
- G1 wording: this block says "at 80 m". DESIGN §5.2 lines 1 and 2 say "80 m and larger". The main session picks the reading and logs a D-row before M3-04.
- The `build_baseline/` configure command is not written down. The main session passes it to M2-01.
- No design unit builds `runs.csv` from run folders. pm proposal: `tools/collect_runs.py`, used for mock and real (M1-04).
- The vendor build writes no `queries.csv` or `points.csv`. pm proposal: the harness writes them header-only for `arm = vendor`, and `check_runs.py` accepts header-only only for that arm (M1-03, M2-05).
- DESIGN Table 7 says "300 mock runs pass". The M1 mock writes S1 (90) and S3 (300), so the M1 exit counts 390. Superseded by D-039: 428 runs, DESIGN fix in M1-11.
- The M1 cycle has no mock benchmark stage. The M1 report lists the cost chart as "skipped, not built yet". A mock `bench.csv` can be added if the architect wants the chart shape proved in MVP1. Superseded by D-039: stage 7 runs on the real `bench.csv`.
- Table 8 headroom readings and Table 9 kill conditions have no D-row yet. M2-07 pre-registers Table 8. pm writes the D-row before the S1 run.
