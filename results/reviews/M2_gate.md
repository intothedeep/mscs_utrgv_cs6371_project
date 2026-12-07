# M2 gate review (MVP2 baseline slice, real runs)

**Verdict: ISSUE.** 1 blocking finding (B1, ladder). M2 exits 0 to 8 reproduce and pass on the saved outputs. 13 non-blocking findings (N1 to N13).

- Date: 2026-11-16. Counters: cycle 1/2; recovery 0/2.
- Reviewed state: commit `caad2a3` (the main session committed during this review). The runs carry `5d42dd1`.
- No number in a saved output is wrong. B1 needs no simulator run.

## 1. Result table

| Item | Result | Note |
| --- | --- | --- |
| M2 exit 0 (pre-registrations committed, D-row) | PASS | both files in `b919da6`, unchanged since. D-031 |
| M2 exit 1 (build) | PASS | from the gate log. Not rebuilt here (rule: never build) |
| M2 exit 2 (determinism) | PASS | re-run on a scratchpad copy, exit 0 |
| M2 exit 3 (S0, 15 of 15) | PASS | re-run byte-equal. Independent recheck 15 of 15. N1, N2 |
| M2 exit 4 (S1 check, D-043) | PASS | on the amended line. 90 runs, 0 failed, 1 WARN. See B1, N5 |
| M2 exit 5 (122 rows) | PASS | re-run byte-equal. S0det 2, S0 30, S1 90 |
| M2 exit 6 (headroom) | PASS | re-run byte-equal. Independent recompute equal |
| M2 exit 7 (S3 guard, D-041) | PASS | exit 1, 0 `verdict*` files under `results/real/` |
| M2 exit 8 (stage reports) | PASS | 8 pages rendered and read. No overflow. N6, N7 |
| L1 schema is the single contract | ISSUE | B1. Shapes are equal. 5 real runs break `DESIGN.md:684` as written |
| L2 no pipeline before mocks | ISSUE | B1. The D-043 WARN path never ran on mock data |
| L3 mock isolation | PASS | real outputs carry `mock` 0. `report_mvp2.py` and `collect_runs.py` read no mock path (grep) |
| L4 previous phase closed | PASS | M1 approach 1 cycle 1 PASS (`M1_gate.md:464`). N12 |
| H1 trace | PASS | mission block in `PLAN.md` and `DESIGN.md` §0. Every task row tags a milestone. Counters within bounds. N9 |
| H2 decisions logged | PASS | D-043 written 17:50, pass 2 ran 17:52. N10 (Constraint against D-043, owner-level) |
| Manifests (code pinning) | PASS | code version, commit and lib shas present. `prereg_sha` is null in all 122 (N1). N3, N4 |

## 2. What was done

1. Read the role file, the ladder, the measurement rule, the M2 exit list, D-031, D-038, D-041, D-043, both gate logs, the memo and both pre-registrations.
2. Scanned all 122 manifests, `run.argos`, `stdout.log`, `forage_per_minute.csv` and the vendor `ForageData.txt` with an own script.
3. Copied `tools/`, `prereg/` and `runs/` to the scratchpad. Re-ran `check_runs.py`, `invariance.py` (both modes), `collect_runs.py`, `analyze.py --headroom` and the S3 guard call.
4. Compared the 3 outputs with the repo files by `cmp`: `runs.csv`, `S0/invariance.json`, `S1/headroom.json` are byte-equal.
5. Recomputed the headroom readings from `runs.csv` with an own script (ratio of sums, pooled share, σ with ddof 1, mid minus late).
6. Probed the D-043 bound and the invariance check by deliberate breakage on scratchpad copies.
7. Read the vendor code for the D-043 root cause and checked it against the saved `queries.csv` files.
8. Rendered the 8 pages with the `rules/answering.md` §3 Chrome command and read each screenshot.
9. Diffed mock and real shapes: `runs.csv` header, manifest keys, per-run file headers, verdict-file keys.

No build, no `argos3`, no edit to a repo file except this one.

## 3. Blocking finding

### B1. The D-043 rule is real-only checker code, and the contract text was not updated (ladder issue → `system-architect`)

- L2. All 428 mock runs have score minus last per-minute row = 0 (own scan of `mock/runs/`). So the WARN branch of `tools/check_runs.py` (`FINAL_STEP_GAP_MAX`, `score_issues`) has never run on mock data. No MVP1 stage shows a WARN line or a gap above the bound.
  - The role file calls MVP2 code for a path MVP1 never ran an ISSUE regardless of code quality. M1 was blocked on the same ground (B4, D-039).
- L1. `DESIGN.md:684` (§6.6 item 2) still says `manifest.metrics.collected` equals the score line and the last per-minute row. 5 of the 122 saved real runs break that line as written. All 428 mock runs satisfy it. The checker now accepts a gap of 0 to 3, so the contract text and the checker disagree.
  - The M2 exit line "unchanged since M1" was the L1 guard. It was amended in the open (TASKS.md M2 exit 4, D-043). That part is honest: the diff of `check_runs.py` between `5d42dd1` and `caad2a3` holds the WARN rule only, and `schema.py` has no diff.
- Slice that returns to MVP1: the run check (`check_runs.py` score rule) and the mock generator. The 122 runs and the 3 real outputs stand.
- A related Constraint question is N10. It is a hierarchy matter, not a ladder one.
- What is not wrong: the root cause holds (section 5), the rule is bounded and it works (section 5), and the amendment is logged.
- To close (no simulator needed):
  1. One mock case with a gap inside the bound and one outside it, shown by an MVP1 stage or a selfcheck.
  2. `DESIGN.md` §6.6 item 2 states the D-043 rule.
- Routing: `system-architect` decides the mock case and the DESIGN line. `product-manager` writes the task rows.

## 4. Non-blocking findings

### N1. `invariance.json` does not follow the pre-registered output clause (implementation → `developer`, before S0v2)

- `prereg/S0_invariance.json` `output` asks for `collected_vendor`, `collected_cpfa`, `first_differing_minute` per pair, and "this file path and its sha256".
- `results/real/S0/invariance.json` has `equal` and the 2 run names per pair. It has no collected values and no criteria path or sha. `rules/measurement.md` §4.1 asks for the criteria file in each verdict entry.
- `prereg_sha` is `null` in all 122 manifests (`run_argos.py:125`, by design: TASKS.md:368 fills it for S3 to S5 only). So for S0 no saved file links the verdict to its criteria. S1 is linked through `headroom.json` `criteria_sha256` (matches `daea89f1c084…`).
- Why not blocking: the verdict can be re-derived without a run. The pre-registration is committed once and unchanged, and the manifests hold the collected values. The mock twin `invariance_MOCK.json` has the same shape, so the fix can ride the B1 round.

### N2. `invariance.py` does not check that the 2 arms used different builds (implementation → `developer`)

- Checked by hand here: 17 vendor manifests carry `lib_sha` `e15edb31ac69` / `58f299b54133` (the `build_baseline` files). 105 `cpfa` manifests carry `1394a59f2998` / `a01bb0e52715` / `58db459e7a9f` (the `build_ours` files). Every `run.argos` points to the matching build folder. `stdout.log` shows the loaded library path.
- A pair of 2 runs from one build would pass the tool today.

### N3. The recorder that wrote the manifests is not pinned (implementation → `developer`)

- `git_dirty` 0 covers `src/` only (`run_argos.py:237`). The pass-1 log header says "dirty files 9".
- `tools/run_argos.py` was edited at 17:37, before the runs at 17:39, and was not in `5d42dd1`. No manifest holds its sha (`rules/measurement.md` §2.4). The edit is a literal-to-constant refactor (diff read).
- `src/` has no diff between `5d42dd1` and `caad2a3`, and `code_sha` `bed698b08f4c` equals the current `CPFA_loop_functions.cpp`. The simulation code is pinned.

### N4. Manifest details (implementation → `developer`)

- `env.argos` holds terminal colour codes: `"\u001b[1;32mARGOS_VERSION=3.0.0-beta59\u001b[0m"`.
- The `build_ours` libraries were relinked at 17:52 (pass 2), after the runs. The evidence that the runs used this code is that the current file shas equal the manifest shas, and the object files date from 14:23.
- Real manifests add `params.cpfa_attributes`. Mock manifests do not have it.

### N5. The memo and D-043 undercount the gap runs, and the gate checked S1 only (gate log → main session)

- `root_cause_item4c.md` says "1 in 1 of 90 runs". That is S1. Over all 122 runs the gap is 1 in 5 runs: S1 powerlaw 1029, S0 random 3001 (both arms) and both S0det runs. These are 2 distinct simulations of 105.
- `check_runs.py` on `runs/S0` gives 2 WARN, on `runs/S0det` 2 WARN (scratchpad run). The gate did not run it there, and no exit line asks for it.
- Exit 4 "unchanged since M1, except D-043" has no evidence line in the pass-2 log. Pass 1 printed an empty value. Verified here by `git diff 5d42dd1 caad2a3`: `check_runs.py` holds the WARN rule only, `schema.py` has no diff.
- The bound 3 is called "deliveries possible in one step, with margin". No derivation is given. A gap above 3 still fails loudly, so the bound errs on the safe side.

### N6. Stage 4 page hides the WARN (implementation → `developer`)

- The page says "90 of 90 runs passed, 0 problems" and "no FAIL line". The 1 WARN line of `check_S1.log` is not shown. The stage report field "what was bad or good" should name it.

### N7. Stage page details (implementation → `developer`)

- Stage 7 figure: the verdict-file count is drawn as "command 2" on an "Exit code" axis.
- Stage 2 reads the pass-2 log, where `run_argos.py` printed `ran=0`. The 2 runs are in the pass-1 log (`x_gate_log_pass1.txt`, item 2b). The page does not say so.
- Stage 6 figure shows the routing reading (`share_random`). The primary metric of the pre-registration is `search_travel_ratio`. Random share prints as 1.000 for 0.99986.
- Stages 1, 2 and 7 give no input counts.

### N8. `CHANGELOG.md` is stale (docs → `product-manager`)

- "Runs affected" says "none yet (no run)" for v3. 105 runs now carry `code_version` v3.
- "Invariance evidence" says "not measured". `results/real/S0/invariance.json` now holds it.

### N9. `PLAN.md` task-list stub is stale (docs → `product-manager`)

- Line 74 still says "Next: M2-12 cleanup, then M2 gate". The stub is the truth (`rules/docs.md` §1).

### N10. D-043 against the Constraint "criteria never change after a run" (hierarchy → `product-manager`, owner-level)

- Line 1: `PLAN.md` Constraints, "Criteria are pre-registered before the run. They never change after a run".
- Line 2: D-043, which changes what "pass check_runs.py" means after the S1 run.
- `prereg/S1_headroom.json` `failure_condition.incomplete` counts runs "that pass check_runs.py". With the checker as it was at S1 run time, powerlaw had 29 passing runs. D-043 and the memo do not name this clause.
- Size: no number moves. σ and both Table 8 readings use the score line (`collected`). Only `collected_4min` and `collected_8min` read per-minute rows, at minutes 4 and 8.
- Needed: a D-row that picks one reading of the clause and lists the rejected one. `rules/core.md` Decision hierarchy sends a conflict with a Constraint to the owner.

- `rules/core.md` gives loosening an exit criterion to the owner. D-043 cites the owner's delegation. The DECISIONS.md header dates that rule 2026-11-12. The repo-root `CLAUDE.md` line is dated 2026-11-10 and sits under the `01_pheromone` lines.
- The change is to a data-integrity check, not to an evaluation criterion, and the cause is shown from code and data. Report it to the owner in the next summary.

### N11. M2-10 second Gate line has no record (docs → `product-manager`)

- "Records whether the vendor build accepts our attributes (DESIGN §10)". The vendor `run.argos` files carry no added attribute, so the question was not tested. No file records an answer. `prereg/S0_invariance.json` lists it under `reported_not_decisive`.
- Per `rules/docs.md` §7 the unmet line becomes its own row, or DESIGN §10 closes it as "not tested, vendor arm runs without the attributes".

### N12. S0 ran on the v3 build, which already holds the M3 hooks (note → `system-architect`)

- `CHANGELOG.md` v2 and v3 are M3-05 and D-037 code. The 15 `cpfa` runs of S0 used that build with the switch off. The result is stronger for it. M3 exit 6 (S0v2 "on the new build") should say which build change it then tests.

### N13. `analyze.py --headroom` does not consult `check_runs.py` (reasoning → `data-analyst`)

- The pre-registered completeness clause names runs "that pass check_runs.py and have complete = 1". `analyze_modes.py:85-90` counts rows with `complete` = 1 only.
- Evidence: in the pass-1 log, item 6 printed the powerlaw σ right after item 4c had failed that run.
- The gate order (check, then collect, then analyze) is the only link today. Decide whether the tool or the clause states the rule.

## 5. Evidence

### Runs and manifests (122)

| Set | Arm | Runs | `lib_sha` (controller, loop, map) | `code_version` | `code_sha` | `complete` |
| --- | --- | --- | --- | --- | --- | --- |
| S0det | vendor | 2 | `e15edb31ac69`, `58f299b54133`, none | vendor | `beb0d1487d9a` | 1 |
| S0 | vendor | 15 | same as above | vendor | `beb0d1487d9a` | 1 |
| S0 | cpfa | 15 | `1394a59f2998`, `a01bb0e52715`, `58db459e7a9f` | v3 | `bed698b08f4c` | 1 |
| S1 | cpfa | 90 | same as above | v3 | `bed698b08f4c` | 1 |

- All carry `git_commit` `5d42dd1`, `git_dirty` 0 (scope: N3), `schema_version` 2, `mock` 0, `prereg_sha` null (N1).
- The lib shas equal `shasum -a 256` of the current files in `build_baseline/` and `build_ours/`.
- `build_baseline/CMakeCache.txt` source is `vendor/Collision_Free_CPFA`. The vendor clone is at `9480f2e` with a clean status. `beb0d1487d9a` is the vendor `CPFA_loop_functions.cpp`.
- `cpfa` runs carry `InformedSearch="0"`. Vendor files carry no added attribute. A pair's `run.argos` files differ in the 2 library paths and that attribute only.
- S1 has 30 seeds (1001 to 1030) per distribution and 90 distinct `layout_sha` values.

### Invariance is real

- Own recheck: 15 of 15 pairs equal in all 12 per-minute rows and in the score. `collision_s` and `nest_radius_eff` are also equal in each pair.
- `invariance.py` compares the per-minute rows, then `collected` (`compare_runs`).
- Breakage on scratchpad copies of `runs/S0`:

| Edit to `cpfa_powerlaw_s3003` | Result |
| --- | --- |
| minute 5 row 84 → 85 | FAIL, "differ at minute 5", 14 of 15, exit 1 |
| minute 12 row 204 → 203 | FAIL, "differ at minute 12", 14 of 15, exit 1 |
| manifest `collected` 204 → 205 | FAIL, "collected 204 != 205" |
| run folder moved away | FAIL, "missing run" |

- Determinism: the 2 S0det runs have equal rows, equal score 216 and byte-equal `run.argos`.

### D-043 root cause

- `CPFA_controller.cpp:506-508`: `currNumCollectedFood++` and `setScore` sit together in the control step. So the per-minute counter and the score move at the same moment.
- `CPFA_loop_functions.cpp:169-177` (`PreStep`): the minute increment is pushed when the clock reaches a whole minute. `PreStep` runs before the control step.
- `CPFA_loop_functions.cpp:199-204` (`IsExperimentFinished`): the run ends when the clock reaches `MaxSimTime`, which is that same step.
- The order "PreStep, control step, end check" is ARGoS core behaviour. It is not in `vendor/`. So the code alone shows the mechanism, and the saved data confirm it:
  - Of 105 `cpfa` runs, exactly 2 have a `queries.csv` nest-decision row at `t_s` 720.000. They are the 2 `cpfa` runs with a gap (S1 powerlaw 1029, S0 random 3001). The other 103 have none and a gap of 0.
  - The vendor `ForageData.txt` of S1 powerlaw 1029 sums to 198. Its score line is `199.000000, 720.000000, 1029`.
- Rate check: about 200 deliveries over 23,040 steps gives about 0.9 % per step. 2 of 105 distinct simulations is in line with a one-step window.

### D-043 bound, tested on scratchpad copies of S1 powerlaw 1029 (score 199)

| Last per-minute row | Gap | Result |
| --- | --- | --- |
| 199 | 0 | no WARN, no FAIL line for the score |
| 198 (as saved) | 1 | WARN |
| 196 | 3 | WARN |
| 195 | 4 | FAIL |
| 200 | −1 | FAIL |

### Headroom, recomputed from `results/real/runs.csv` (S1 rows, own script)

| Distribution | Runs | `search_s / travel_s` | `share_random` pooled | σ collected | mid minus late |
| --- | --- | --- | --- | --- | --- |
| random | 30 | 1.2583 | 0.99986 | 5.766 | +1.43 |
| powerlaw | 30 | 1.2889 | 0.97375 | 46.420 | +4.50 |
| clustered | 30 | 1.5142 | 0.88077 | 45.361 | −3.57 |

- Each value equals `results/real/S1/headroom.json`. Swarm action there: `no_listed_action`, as the pre-registered rule gives for ratios between 1.0 and 2.0.
- `headroom.json` records the criteria sha, the `runs.csv` sha and the 7 module shas.

### Mock against real shapes (L1)

- `runs.csv` header: equal (45 columns). The always-empty columns per arm are the same in mock and real.
- `queries.csv`, `points.csv`, `forage_per_minute.csv` headers: equal.
- Manifest keys: equal, except `params.cpfa_attributes` (real only) and `params.mock_generator_seed` (mock only).
- `headroom.json` and `invariance.json` top-level keys equal their `_MOCK` twins.

### Rendered pages

- `index.html` and 7 stage pages at 1040 px: no horizontal scroll, no overlap. Each stage page has What, Why, Input data, Output data, Result, Result note, Status, one figure and one table.
- Numbers on stages 3, 5 and 6 equal the saved files (15 of 15; 2, 30, 90; the headroom table above).

## 6. What cycle 2 will check

1. B1: a mock gap case exists and an MVP1 stage or selfcheck shows the WARN and the FAIL. `DESIGN.md` §6.6 item 2 states the rule.
2. The M1 exits still pass after the mock change (`check_runs.py` on the mock root, the mvp1 report).
3. The 3 saved real outputs stay byte-equal, unless N1 is fixed in the same round. Then `invariance.json` is checked against the pre-registered output clause.
4. N-items fixed in the round are checked. The rest stay open items with a task row.

## 7. Routing

| Finding | Class | To |
| --- | --- | --- |
| B1 | ladder (L1, L2) | `system-architect`, then `developer`, D-row by `product-manager` |
| N1, N2, N3, N4, N6, N7 | implementation | `developer` |
| N5 | gate log, memo | main session |
| N8, N9, N11 | docs | `product-manager` |
| N10 | hierarchy | `product-manager`, owner-level |
| N13 | reasoning | `data-analyst` |
| N12 | note | `system-architect` |

## Cycle 2 (2026-11-16)

**Verdict: PASS.** B1 is closed. M2 exits 0 to 11 pass on the saved outputs. 0 blocking findings. 11 non-blocking findings (C1 to C11).

- Counters: cycle 2/2. Recovery 0/2. Reviewed state: commit `8b6e46c`, clean tree.
- Verdict standard, set before the checks and the same as cycle 1. Blocking: B1 open, an exit item that fails on saved outputs, an L or H check that fails, or the D-043 reading used as governing.
- No number in a saved output is wrong. C1 is the finding closest to the line. It is explained in C1.

### C2.1 Result table

| Item | Result | Note |
| --- | --- | --- |
| B1 mock gap | CLOSED | 1 mock gap run, WARN shown in the check and on the page. Gap 4 and gap −1 FAIL. DESIGN §6.6 item 2 states the rule |
| M2 exit 0 (pre-registrations) | PASS | both files have 1 commit (`b919da6`). sha `daea89f1c084…` and `eda225f0a4a2…` |
| M2 exit 1 (build) | PASS | gate log exit 0. Not rebuilt here. The 5 library shas still equal the manifest `lib_sha` after the relink |
| M2 exit 2 (determinism) | PASS | re-run on the scratchpad copy, exit 0 |
| M2 exit 3 (S0, 15 of 15) | PASS | re-run byte-equal. 15 of 15 on 2 builds. Output clause met (N1) |
| M2 exit 4 (S1 check) | PASS | 90 runs, 0 failed, 1 WARN. `check_runs.py` and `schema.py` have no diff from `caad2a3` to `8b6e46c` |
| M2 exit 5 (122 rows) | PASS | re-run byte-equal to the repo file and to the `caad2a3` file |
| M2 exit 6 (headroom) | PASS | re-run byte-equal to the repo file and to the `caad2a3` file |
| M2 exit 7 (S3 guard) | PASS | exit 1, 0 `verdict*` files under `results/real/` |
| M2 exit 8 (stage reports) | PASS | regenerated on the scratchpad copy. 8 mvp2 pages byte-equal. 8 pages rendered and read. C1 |
| M2 exit 10 (mock gap) | PASS | own probes below |
| M2 exit 11 (different builds) | PASS | own probes below, real and mock |
| Prereg-rule reading (D-044, D-045) | PASS | script and tool re-run. 3 files byte-equal to the saved files |
| L1 schema is the single contract | PASS | top-level manifest keys equal. `schema.py` unchanged. `params` differences: mock has `tool_sha`, `tools_dirty` and `mock_generator_seed`, the 122 real manifests predate the first 2. C6, C10 |
| L2 no pipeline before mocks | PASS | WARN and FAIL branches of the D-043 rule now run on mock data. 2 real-only branches were added this round, both judged non-blocking below. C6, C7 |
| L3 mock isolation | PASS | no `*MOCK*` file under `results/real/`. Mock `invariance_MOCK.json` records no criteria file. Mock outputs to a real path are refused (mvp1 gate log b4, b5) |
| L4 previous phase closed | PASS | M1 chain re-run on the new mock, exits 1 to 11, all as expected (`results/mock/mvp1/gate_log.txt`) |
| H1 trace | PASS | counters within bounds. New rows tag `→ M2`. C5 |
| H2 decisions logged | PASS | D-044 and D-045 name a mission-block line, the rejected options and a saved file |

### C2.2 What was done

1. Read the role file, the cycle-1 review, D-043 to D-050, the M2 exit list, rows M2-15 to M2-19, both gate logs, the memo §0 and §7, the root-cause memo and the prereg-rule file.
2. Copied `tools/`, `prereg/`, `runs/`, `mock/runs/` and `results/` to the scratchpad. Moved the copied outputs aside, then re-ran each tool there.
3. Compared each fresh output with the repo file by `cmp`. Compared `runs.csv` and `headroom.json` with `git show caad2a3`.
4. Scanned all 122 real and 428 mock manifests with an own script: keys, gaps, `lib_sha`, `params.tool_sha`.
5. Ran own breakage probes on scratchpad copies: mock gap 0, 3, 4, −1, and the same-build probe on real S0 and on mock S0.
6. Regenerated the mock (428 runs) and both reports on the scratchpad copy. Compared with the committed files.
7. Rendered 9 pages with the `rules/answering.md` §3 Chrome command and read each screenshot at full size.

No build, no `argos3`, no edit to a repo file except this one.

### C2.3 B1 evidence

| Probe (scratchpad copy of mock `cpfa_powerlaw_s1029`, score 295) | Gap | Result |
| --- | --- | --- |
| last per-minute row 295 | 0 | no WARN, no score FAIL |
| last per-minute row 294 (as generated) | 1 | WARN |
| last per-minute row 292 | 3 | WARN |
| last per-minute row 291 | 4 | FAIL, "last per-minute row 291 != score line 295" |
| last per-minute row 296 | −1 | FAIL, "last per-minute row 296 != score line 295" |

- Mock scan: 1 of 428 runs has a gap (S1 powerlaw 1029, gap 1). It is not in mock S0 or S0det.
- The generator makes it (`make_mock_runs.py` `GAP_RUN`). A fresh generation is byte-equal to `mock/runs/` (`diff -rq`, no line).
- `check_runs.py mock/runs`: 428 runs, 0 failed, 1 WARN, exit 0.
- mvp1 stage 2 page: the WARN line is in the Result row, the Result note and the table. The MOCK banner is shown. No overflow.
- `DESIGN.md:707` states the rule: 0, or 1 to 3 as a WARN, any other gap a FAIL.

### C2.4 Cycle-1 findings, one by one

| Finding | State | Evidence |
| --- | --- | --- |
| N1 output clause | fixed | `invariance.json` has the 6 per-pair fields, `criteria_file` and `criteria_sha256` `eda225f0a4a2…` (equals `shasum`) |
| N2 different builds | fixed | probe below. FAIL names the pair |
| N3 recorder pin | fixed in code, not yet exercised | `run_argos.py` writes `params.tool_sha` and `params.tools_dirty`. 0 of 122 real manifests carry them. C6 |
| N4 manifest details | fixed | colour codes stripped in code. Mock manifests now carry `params.cpfa_attributes` too. DESIGN §6.4 still calls it real-only (C10) |
| N5 gap count, bound | partly | S0 and S0det checks are in the gate log. The exit-4 diff is logged whole. Memo §7.4 gives 5 of 122. C3 |
| N6 stage 4 WARN | fixed | stage 4 shows the WARN in 3 places |
| N7 stage pages | fixed | stage 7 axis "Exit code, or file count". Stage 2 names `x_gate_log_pass1.txt` item 2b. Stage 6 draws `search_travel_ratio`. Stages 1, 2, 7 give input counts |
| N8 `CHANGELOG.md` | fixed | run columns and the invariance line updated. C9 |
| N9 `PLAN.md` stub | recurs | C5 |
| N10 Constraint against D-043 | handled, owner report open | section C2.5. Open items at `TASKS.md:329-330` |
| N11 vendor attributes | closed | gate log M2-18 line. `DESIGN.md:825` closed as "not tested" |
| N12 S0v2 build | closed | `DESIGN.md:753` names what S0v2 tests. C9 |
| N13 tool ignores the checker | analysed, no row | memo §7.7. C4 |

Same-build probe (one `cpfa` manifest given the vendor `lib_sha`, scratchpad copies):

| Root | Result |
| --- | --- |
| real `runs/S0` | FAIL "both arms used one build ('e15edb31ac69', '58f299b54133')", 14 of 15, exit 1 |
| mock `mock/runs/S0` | FAIL "both arms used one build ('MOCKbaseline', 'MOCKbaseline')", 14 of 15, exit 1 |

### C2.5 N10: did D-044 and D-045 handle the conflict honestly?

Yes, in the decisions and in the saved readings.

| Question | Answer | Evidence |
| --- | --- | --- |
| Criteria file unchanged? | yes | `prereg/S1_headroom.json` has 1 commit. Its sha equals `criteria_sha256` in both headroom files |
| Does the original rule govern? | yes | D-044 says so. D-045 picks `not_evaluated` for powerlaw and rejects the D-043 σ (option C) |
| Is the consequence reported? | yes | `headroom_prereg_rule.json`, `root_cause_powerlaw_incomplete.md`, memo §0 line 3 and §7, `STATUS.md` line 82 |
| Does the reading reproduce? | yes | own re-run byte-equal. Powerlaw 29 runs, incomplete. Swarm `not_evaluated`. No contrast. Noise line for random and clustered only |
| Do random and clustered change? | no | their blocks in the 2 files are equal (own script) |
| Is the gap count right? | yes | own scan: 5 of 122, each gap 1. Equals `prereg_rule_inputs.json` |
| Does S0 need the same treatment? | no | `prereg/S0_invariance.json` does not name `check_runs.py` |

- No rule reads the D-043 powerlaw σ as governing. `S2_design_update.md` uses 46.42 in a formula (line 234) under its own label "preview or sensitivity, never an input to a rule" (line 13).
- One code path can still read it later (C11). It cannot run in M2: exit 7 refuses S3 on real rows.
- The owner-level part stays open and is recorded (`TASKS.md:329-330`). It goes to the owner in the next summary.

### C2.6 Non-blocking findings

#### C1. The mvp2 stage 6 page and the index show the D-043 reading with no label (implementation → `developer`)

- Stage 6 says "3 of 3 distributions complete", "Swarm rule: no_listed_action" and powerlaw σ 46.42. The index says "Good: all distributions have a reading".
- D-045 says the powerlaw reading is `not_evaluated`, and the D-043 powerlaw σ "appears only as a labelled sensitivity". The page has no label and no link to `headroom_prereg_rule.json`.
- The page was written after D-045.
- Why not blocking, on the standard above ("used as governing"):
  - M2-17 requires `headroom.json` to stay byte-equal, and M2-16 names that file "the D-043 reading". So the D-045 label cannot sit in that file. Stage 6 only prints that file, and every printed value equals it.
  - The governing reading is decided (D-045) and saved (`headroom_prereg_rule.json`). No rule, criteria file or D-row takes its input from the page.
  - Cycle 1 classed the same defect type as non-blocking: N6, a stage page that hid a caveat in its good-or-bad field.
  - So the page shows the D-043 reading. It does not use it as governing. The defect is a missing label.
- Needed before the M3 gate: stage 6 shows both readings and names the governing one. One task row.

#### C2. The memo still says "pending" (reasoning → `data-analyst`)

- `headroom_memo.md:53` "not yet run". Line 351 "The recompute run is pending". Lines 382 and 383 "expected equal".
- The gate ran both scripts. The results are equal (this review).
- §2 and §4 still carry the D-043 powerlaw rows. Only §7.5 says they have no basis.

#### C3. M2-16 is ticked with its N5 line unmet (docs → `product-manager`)

- AC: `root_cause_item4c.md` gives the count over all 122 runs and a label for the bound 3.
- The file has no diff since `caad2a3`. It still says "1 in 1 of 90 runs" and "with margin".
- The count is in memo §7.4 and in `CHANGELOG.md`. The row needs "AC PARTIALLY MET" and a sibling row (`rules/docs.md` §7).

#### C4. N13 has no task row (docs → `product-manager`)

- Memo §7.7 proposes the fix. D-044 says N13 is fixed before the M3 runs.
- `TASKS.md` holds no row and no open item for it. A code change there needs a D-row first (M2-16 AC).

#### C5. `PLAN.md` stub and M2 line are stale (docs → `product-manager`)

- Stub (line 74): "26 open (M2 5 …)", "Next: M2-15 …". `TASKS.md` ticks M2-15 to M2-19. The stub is the truth (`rules/docs.md` §1).
- M2 line (line 22) shows `cycle 1/2`. This review is cycle 2.

#### C6. No real manifest carries the recorder pin yet (note → `developer`, M3 gate)

- 122 of 122 real manifests have no `params.tool_sha`. They predate it, as DESIGN §6.4 says.
- The new writer path (`plan.json`, `tool_sha`, `prereg_sha`) has not written a real manifest. Every gate call printed `ran=0`.
- `check_runs.py` does not ask for the key. Mock manifests carry the mark `MOCK`, not 12 hex.
- First real evidence is the M3 smoke run. The M3 gate checks the key there.

- L2 call on the 2 real-only branches of this round:

| Branch | Ran on real | Ran on mock | Call |
| --- | --- | --- | --- |
| `invariance.py` criteria stamp (`None if is_mock`) | yes, gate item 3 | null by design, no mock S0 criteria file exists | non-blocking. Both outputs carry the same keys (own compare). No consumer branches on the value |
| `make_runs.py` `plan.json` → `run_argos.py` `tool_sha`, `prereg_sha` | no, `ran=0` in every gate call | mock manifests carry the same keys with the mark `MOCK` | non-blocking. The keys sit in the open `params` object. `check_runs.py`, `collect_runs.py` and `analyze*.py` do not read them (grep) |

#### C7. The same-build refusal has no breakage in the M1 chain (ladder note → `system-architect`)

- The M1 gate shows the pass branch on mock (15 of 15 on 2 builds). The refusal ran on a real copy only.
- Own probe on a mock copy refuses in the same way (table in C2.4). So mock and real behave the same.
- One breakage line in the M1 chain closes it.

#### C8. A failed probe output sits under `results/real/S0/` (gate log → main session)

- `x_samebuild_probe.json` holds a 14 of 15 FAIL made from an edited copy. The gate wrote it with `--out` inside the repo.
- Probe outputs belong in the scratchpad.

#### C9. Small stale text (docs → `product-manager`)

- `CHANGELOG.md`: "Output clause not yet met (N1, row M2-15)" and "contract question: M2-19". Both are now closed.
- `TASKS.md` M3 exit 6 still says "on the new build". `DESIGN.md:753` names the build change. M2-19 asked for it in the exit line.

#### C10. `DESIGN.md:652` is stale (contract text → `system-architect`)

- It says `params.cpfa_attributes` is "real runs only". Own scan: all 428 mock manifests now carry it (`make_mock_runs.py` `cpfa_attributes`, N4 fix).
- The real-only key set is empty today. The mock-only keys are `mock_generator_seed`, and `tool_sha` and `tools_dirty` until a new real run exists.

#### C11. The S3 noise line can still read the S1 rows (reasoning → `data-analyst`, before `prereg/S3_eval.json`)

- `analyze.py:151-163` (`sigma_line`) takes σ from the set named in the criteria file `noise_line.sigma_source`. It counts rows with `complete` = 1 only.
- `prereg/S3_eval_MOCK.json:67` names set S1. A real file with the same line gives the D-043 powerlaw σ (30 runs).
- D-045 says the S3 line uses the S3 `cpfa` arm's own σ. No task row carries that criteria line. It is the same root as N13 (C4).
- Out of M2 scope. It must be closed before the S3 pre-registration.

### C2.7 Pages rendered

| Page | Read | Note |
| --- | --- | --- |
| mvp2 `index.html` | yes | 7 of 7 stages ran. Stage 4 note names the WARN. C1 on the stage 6 note |
| `stage_1_build.html` | yes | 1 command, 154 log lines, exit 0 |
| `stage_2_determinism.html` | yes | names `x_gate_log_pass1.txt` item 2b. Long command wraps |
| `stage_3_invariance.html` | yes | 15 of 15. It does not show "on 2 builds" |
| `stage_4_check.html` | yes | 90 of 90, 1 WARN line shown |
| `stage_5_collect.html` | yes | 2, 30, 90 against the expected counts |
| `stage_6_headroom.html` | yes | values equal `headroom.json`. C1 |
| `stage_7_s3_guard.html` | yes | exit 1, 0 verdict files. Axis label fits |
| mvp1 `stage_2_check_MOCK.html` | yes | MOCK banner, 428 of 428, 1 WARN line shown |

- All 9 at 1040 px: no horizontal scroll, no overlap.

### C2.8 Routing

| Finding | Class | To |
| --- | --- | --- |
| C1 | implementation | `developer`, row by `product-manager` |
| C2 | reasoning | `data-analyst` |
| C3, C4, C5, C9 | docs | `product-manager` |
| C6 | note for the M3 gate | `developer` |
| C10 | contract text | `system-architect` |
| C11 | reasoning | `data-analyst` |
| C7 | ladder note | `system-architect` |
| C8 | gate log | main session |
| N10 owner report | hierarchy | owner, in the next summary |
