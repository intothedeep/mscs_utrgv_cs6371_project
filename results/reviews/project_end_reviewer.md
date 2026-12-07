# Project-end review: reviewer (build, acceptance criteria, MVP ladder)

- Reviewer part of the project-end review (`TASKS.md` "M5 exit" item 6). Date: 2026-11-17.
- State reviewed: git `a1bf703`, clean tree. M5 counters: `cycle 1/2; recovery 0/2`.
- Method: saved outputs only. No build and no ARGoS run. Python ran as `OMP_NUM_THREADS=1 timeout 300 uv run python ...`.
- Nothing was fixed. Each finding names a class and a route.

## 1. Verdict: PASS

**The deliverable holds. Every number checked equals its source file. No blocking finding.**

- Blocking findings: 0.
- Non-blocking findings: 17 (E1 to E17, §8).
- Ladder: L1 PASS, L2 ISSUE (non-blocking, N9), L3 PASS, L4 ISSUE (non-blocking, N1).
- Three items the owner should read first:
  1. E1: the headline result uses the nest reading with effective radius 0.456 m. Under the literal 0.25 m reading (S4) only clustered improves.
  2. E2: open item N9 has no consequence line in `TASKS.md`.
  3. E3: six open items passed their due point and are still open.

## 2. Check 1: "M5 exit" items

| Item | Result | Evidence |
| --- | --- | --- |
| 1. 300 S3 runs pass `check_runs.py` (G2) | PASS | `results/real/S3/check_S3.log`: `runs=300 failed=0 problems=0 warnings=0`. `runs.csv` set S3: 300 rows, `complete` 1 on all, 720 s on all |
| 2. `verdict.json` and `improvement.csv` committed (G3) | PASS | Both in commit `f5af006`. `runs_csv_sha256` in both verdict files equals `shasum` of `results/real/runs.csv`. `criteria_sha256` equals `shasum` of `prereg/S3_eval.json` and `prereg/S4_eval.json` |
| 3. Root-cause memo per `worse` or `not resolved` cell (G3) | PASS | `S3/root_cause_clustered.md`, `S4/root_cause_random.md`, `S4/root_cause_powerlaw.md`. Each cites `queries.csv` (5 times) and `reached` (10 or 11 times) by path (M5-03 AC) |
| 4. S4 reported as sensitivity. S5 if run | PASS | Final page §4 and `S4/sensitivity_note.md`. No `prereg/S5_ablation.json`, no `runs/S5`. D-081 defers S5. See E4 |
| 5. `report.py --phase final` writes the page with the Vision items | PASS | §4 below. Page holds the 3-distribution box plot with % and interval, the cost chart with both student-grid lines, and 4 memo links |
| 6. Project-end review | this file | PASS for the reviewer part |
| Kill R7 | not fired | S4 ran 300 runs |
| Kill R9 | not fired | `layout_sha` equal in 150 of 150 S3 pairs and 150 of 150 S4 pairs (reviewer count from `runs.csv`) |

M5 rows against their AC:

| Row | Result | Note |
| --- | --- | --- |
| M5-01, M5-02, M5-04 | PASS | Ran before the M4 gate (N1, §7) |
| M5-03 | PASS | 3 memos plus the index `S3/root_cause.md` |
| M5-05 | open, deferred | D-081. See E4 |
| M5-06 | PASS, with E5 | One number in `method.md` is not from a saved output |
| M5-07 | PASS, with E6 | All 7 listed parts are on the page |
| M5-08 | PASS, with E7 | Reviewer render: Chrome, 1040 px, first screen. No horizontal scroll, no overlap |
| M5-09 | PASS, with E8 | Goal lines carry status and paths. `RQ.md` rows carry evidence paths |

## 3. Check 2: numbers against source files

Reviewer script recomputed means, medians, differences and improvement from `results/real/runs.csv`.
The interval ends were read from `improvement.csv`. The M4 review cycle 1 recomputed the intervals with a second script.

| # | Number on the page | Page | Source | Equal |
| --- | --- | --- | --- | --- |
| 1 | S3 random means 206.88, 212.34 | final §1, site Table 1 (both languages) | `runs.csv` recompute, `S3/improvement.csv` | yes |
| 2 | S3 random +2.6 % [+0.2, +6.3] | same | 2.639, 0.190, 6.332 | yes |
| 3 | S3 powerlaw 167.04, 188.06, +12.6 % [+2.9, +24.4] | same | 12.584, 2.917, 24.358 | yes |
| 4 | S3 clustered 124.14, 132.12, +6.4 % [-3.2, +18.0] | same | 6.428, -3.177, 17.979 | yes |
| 5 | S4 random 62.50, 62.80, +0.5 % [-4.6, +5.8] | final §4, site Table 2 | 0.480, -4.648, 5.752 | yes |
| 6 | S4 powerlaw 71.80, 70.98, -1.1 % [-8.5, +7.0] | same | -1.142, -8.546, 6.999 | yes |
| 7 | S4 clustered 91.00, 101.38, +11.4 % [+3.7, +20.0] | same | 11.407, 3.729, 20.048 | yes |
| 8 | "+14.84 of +7.98", "38 unflagged seeds", "6.6 items lower" | final §2 | `S3/root_cause.md:107`, Table rows `:94`, `:97`, `:98` | yes |
| 9 | Quadtree 133, flat list 200,000, grid at equal resolution 582,088 | site Step 4 | `bench/G1_verdict.json` `b_ops_median`, `flat_ops_median`, `grid_eq_ops_median` | yes |
| 10 | Memory 157,456 < 524,288, ratio 0.0665 % | site Tables 5, 6 | `G1_verdict.json` lines 53-54, 105 | yes |
| 11 | Student grid n = 12: 1,156 operations, 576 bytes | site Table 5 | `G1_verdict.json` lines 125, 128 | yes |
| 12 | Invariance 15 of 15 pairs, vendor ranges 204-223, 200-223, 44-175 | site Table 8 | `S0v2/invariance.json`, `runs.csv` sets S0, S0v2 | yes for the counts. Build label wrong: E9 |
| 13 | S1 mean 210.2, σ 5.77 (random). σ 46.42, 45.36. Departures 6,899, 6,248, 3,833 | site Tables 9 to 11 | `runs.csv` set S1 recompute | yes |
| 14 | Smoke 165 vs 200, 162 vs 201, 123 vs 55. Pheromone share 0.40 | site Table 12 | `runs.csv` sets SMK, S1 seed 1001 | yes |
| 15 | 9 gate reviews, 5 ISSUE | site Step 2 | `results/reviews/M1_gate.md` to `M4_gate.md` | yes |
| 16 | Effective radius 0.456 m and about 0.25 m | final §5.1 | `runs.csv` `nest_radius_eff` 0.455654 (S3), 0.249698 (S4) | yes |

- Korean and English site pages: Tables 1 and 2 and the summary lines read the same values.
- Site figure copies equal their sources by sha: `img/fig_boxplot_3dist.png` and `fig_cost_vs_arena.png`.
- Mismatches found: E5, E9, E10, E11.

## 4. Check 3: re-render from the committed tree

| Step | Result |
| --- | --- |
| `git archive HEAD` into the scratchpad, theme file copied beside it | done |
| `uv run python tools/report.py --phase final` on the copy | exit 0, "wrote results/real/final/index.html" |
| `diff` committed page against re-rendered page | byte-equal |
| Work tree page against HEAD | byte-equal |

- Caveat (E12): `tools/report_common.py:18` reads the theme from the parent repo (`.claude/skills/html-theme/theme.css`). A clone of the submodule alone gets "refused: theme file ... is missing".

## 5. Check 4: assignment requirements

Source: `docs/Autonomous_Mobile_Robot_Programming_Final Project 2.pdf`, Table 1 and task 3.
Reviewer tally over all 600 `run.argos` files of `runs/S3` and `runs/S4` (not from prose).

| Requirement | Result | Evidence |
| --- | --- | --- |
| Arena 10 × 10 m | PASS | `<arena size="10.0, 10.0, 1">` in 600 of 600 files |
| Collection zone radius 0.25 m | PASS with E1 | S3: `NestRadius` 0.25, effective 0.456 m. S4: `NestRadius` 0.137, effective 0.25 m. Both ran in full. D-006 picks S3 as primary |
| 256 resources | PASS | `FoodItemCount="256"` in 600 of 600 |
| Random, Powerlaw, Clustered | PASS | `FoodDistribution` 0, 2, 1 match the run-id labels in every cell. `src/source/CPFA/CPFA_loop_functions.cpp:365-372`: 0 random, 1 cluster, 2 powerlaw |
| 24 robots | PASS | 4 entity groups of 6 in 600 of 600 |
| 12 minutes | PASS | `MaxSimTimeInSeconds="720"`. `sim_time_s` 720.0 in 600 rows |
| 50 runs per distribution | PASS | 50 seeds (2001 to 2050) per arm per distribution, both sets. `random_seed` equals the run-id seed in 600 of 600 |
| Compare with the original CPFA | PASS | `cpfa` arm has `InformedSearch="0"`. S3 and S4 library hashes (`d150647346`, `2c6ed9daa1`) equal the S0v2 `cpfa` arm. S0v2 at `c2ff72c` (v6): 15 of 15 pairs equal the vendor build |
| Box plot of the three distributions | PASS | `results/real/S3/fig_boxplot_3dist.png`: 2 boxes per distribution, 50 points each, legend above the axes, no overlap |
| Percentage improvement | PASS | Final page §1 and the labels on the box plot |
| Organise locations better than the grid (task 1) | PASS | G1 `pass` in `bench/G1_verdict.json`. Cost chart on the final page §3 |

## 6. Check 5: open items N1 and N9

| Item | Consequence stated | Reviewer reading |
| --- | --- | --- |
| N1 (L4) | Yes. `TASKS.md:312-315`, 3 lines, with "did not fire" | Still true. S3 and S4 manifests pin `4415d22`, `git_dirty` 0. `prereg/`, `src/`, `runs.csv` and both verdict files have no diff from `e5234e1` to HEAD. The verdicts keep their basis |
| N9 (L2) | No. `TASKS.md:321` says only "The M5 gate reads this under L2" | ISSUE, E2. Reviewer reading in §7 |

## 7. Check 6: MVP ladder and hierarchy

| Check | Result | Note |
| --- | --- | --- |
| L1 schema is the single contract | PASS | `results/real/runs.csv` and `results/mock/runs.csv` have the same 45-column header. No schema or `src/` diff since the M4 gate. Open architect notes: E3 (C9, C14) |
| L2 no pipeline before mocks | ISSUE, non-blocking | N9 stands. New at M5: `tools/report_final.py` (phase `final`) is real-only and never ran on mock data. See below |
| L3 mock unmistakable and isolated | PASS | `mock` is 0 in 2,015 of 2,015 real rows. Mock files carry `_MOCK`. `run_io.out_kind_refusal` guards the output folder. The final page reads `results/real` only |
| L4 previous exit closed first | ISSUE, non-blocking | N1. M5-01, M5-02 and M5-04 ran before the M4 gate. The consequence did not fire |
| H1 trace | PASS, with E3, E13 | Mission block in `PLAN.md` and `DESIGN.md` §0. M5 rows tag `→ M5`. Counters inside their limits. No `budget:` line |
| H2 decisions logged | PASS, with E8 | D-081 to D-083 since the M4 gate. Each Why names a line |

L2 reading of N9:

- Paths that never ran on mock: sets T7 and SW, `s2_verdict.py`, `eval_precheck.py`, and now `report_final.py`.
- No S3 or S4 table number passes through them. `tools/analyze*.py` do not read `precheck.json` or the S2 verdict.
- The S3 analysis path (`analyze.py`) ran on mock in M1 and again at the M4 gate.
- One indirect link: `s2_verdict.py` picked the frozen arm `qmap-s2c07` (D-071). Tuning seeds carry no claim (D-022).
- Ground for non-blocking: these stages have real data and no back end (`.claude/CLAUDE.md` "First end-to-end cycle").
- Consequence the record should state: a defect in a real-only script would change which arm was frozen, not the S3 verdict arithmetic.

## 8. Non-blocking findings

| ID | Finding | Class | Route |
| --- | --- | --- | --- |
| E1 | The headline (`improves` for random and powerlaw) holds under the S3 nest reading, effective 0.456 m. The assignment table says 0.25 m. Under the literal reading (S4) random and powerlaw are `not resolved` and clustered `improves`. The page shows both (§4, §5.1). D-006 logged the choice and its risk. The owner should confirm which table leads the presentation | reasoning, owner decision | main session to owner |
| E2 | N9 has no "Consequence" line. N1 has three | hierarchy (H1) | system-architect states it, product-manager writes it |
| E3 | Open items past their due point. C9 and C14: "before the M5 gate" (`TASKS.md:175`, `:179`), no `DESIGN.md` note on old manifests. N4 and C2-N7: "before M5-07", and M5-07 is ticked. C2-N5, C2-N6, C2-N8: no `STATUS.md` line. The C11 line (`TASKS.md:96`) looks stale: `DESIGN.md` §6.2 item 8 already reads the S3 `cpfa` arm | hierarchy (H1) | system-architect (C9, C11, C14), data-analyst (N4, C2-N7), main session (C2-N5, C2-N6), developer (C2-N8), product-manager re-dates |
| E4 | M5-05 is the one open row. D-081 gives it until 2026-11-27. RQ3 stays open. M5 cannot close before that row is run or marked skipped with its reason | hierarchy (H1) | product-manager |
| E5 | `method.md` §2 says "n = 256 ... 65,536 counters". `bench.csv` `grid_eq` at 80 m has 260,100 bytes and side 0.3131 m, which is 255 × 255 = 65,025 counters. The 65,536 comes from `DESIGN.md:290`, not from a saved output (M5-06 AC) | reasoning | data-analyst |
| E6 | `final/index.html:303` prints the literal text `<code>NestRadius</code>` in a table header. `report_final.py` escapes header cells and skips the inline step | implementation | developer |
| E7 | No M5 gate log exists (`results/real/M5/`). The M5-08 render result is a `STATUS.md` line only. C2-N5 asked for the render result in the gate log | implementation | main session |
| E8 | M5-09 added status lines to the mission block goal lines. `rules/docs.md` §8 lists "a mission-block edit" as a row. The last row is D-083. The scoping of the honest-reading line to "clustered and powerlaw" also has no row | hierarchy (H2) | product-manager |
| E9 | Site Table 8 and its note say "S0v2 (build v4)". The cited `results/real/S0v2/invariance.json` holds the `c2ff72c` runs, which is v6. The counts are right | implementation | developer |
| E10 | Site `index.html` (both languages) says "5 open (all M5: M5-03, M5-05, M5-07, M5-08, M5-09), 82 done". `PLAN.md:79` says 1 open, 86 done | implementation | developer |
| E11 | Site Table 13 has an empty "R4 line" cell in all 3 rows | implementation | developer |
| E12 | The final page builds only inside the parent repo (theme path, §4) | implementation | developer |
| E13 | `PLAN.md` "Open items for the architect" still lists "DESIGN §0 holds draft goal IDs". `DESIGN.md:17-22` now quotes the mission block. Stale line | hierarchy (H1) | product-manager |
| E14 | Final page figures and tables have no numbers. The 6 method tables have empty captions (`rules/visualization.md` §3) | implementation | developer |
| E15 | The final page does not state the G2 count (300 of 300 runs pass) or that S5 was not run. `PLAN.md:19` cites the page for G2 | implementation | developer |
| E16 | The final page §2 quotes the memo numbers for clustered only. The powerlaw support (−2.15 items on 34 no-flag seeds) is in `S4/sensitivity_note.md` Table 2, not on the page | reasoning | data-analyst |
| E17 | `S4/check_S4.log` has 1 WARN (final-step delivery, D-043). Inside the bound. Recorded only | implementation | none |

## 9. Probe record (scratchpad, repo untouched)

- Folder: `/private/tmp/claude-501/-Users-tio-Documents-mscs-utrgv-mscs-utrgv-cs6371-robot/37b0c89a-c3e4-4f26-9f13-ad875c334080/scratchpad/end_rev/`.
- `r/sub/p2/`: `git archive HEAD` copy for the re-render. `index_committed.html`: the committed page.
- `indep.py`, `s0.py`: recompute from `runs.csv` and `bench.csv`. `argos.py`: tally of 600 `run.argos` files.
- `dump.py`, `nums.py`, `en.txt`, `ko.txt`: site page text. `shots/final.png`: Chrome render.
- `git status` after the probes: this file only.
