# Project-end review: system-architect (Final Project 2)

- Date: 2026-11-17. State reviewed: HEAD `a1bf703`. Role: system-architect, project-end review (`.claude/CLAUDE.md` Workflow step 4).
- Remit: does the build still match `DESIGN.md` and the schema contract? What must go back to minimum viable product phase 1 (MVP1)?
- MVP1 is the mock-data phase of the build ladder (`.claude/CLAUDE.md` "System build phasing").
- Method: I read the saved files only. No build, no ARGoS run, no Python run, no commit.
- Tags: [E] = evidence, with a path. [I] = inference, with the reason.

## 0. Result

**The build matches the design's data structures. The frozen behaviour does not match the design's body text.**

**The visit map, availability, `q_map` and the halo are built as designed. With `SwitchWithin` 1000, the map target is a heading, not a destination. The `DESIGN.md` body still describes a destination.**

**Switch-off invariance holds at v6 on the measured scope: S0v2 gave 15 of 15 equal pairs on a clean v6 commit. Its library hashes equal those of S3 and S4.**

**The `runs.csv` contract is intact: one header, 45 columns, schema v2, the same in mock and real. There are no forks. There are 3 drifts outside `runs.csv`.**

**No MVP1 return is needed now. One return is needed only if candidate 3 (§3) opens.**

**`method.md` is right on the evaluation protocol. It overstates the map's role in 4 places, and it omits the measured gain path.**

```
Figure 1. What the frozen qmap arm does on one trip (S3 clustered, means per run)

 nest decision ──(QMap 0.5 draw)──┬── map first: skip the pheromone branch ◄── measured gain path
                                  │
                                  v
                   query + reserve (171.48 queries)
                                  │
                drive toward the target cell, 2.31 m away
                                  │
            vendor switch test every 5 s, p = 0.723
                    │                          │
       switch on the way (166.24)       arrival (4.84)
                    v                          v
           vendor walk = search          vendor walk = search
```

- Caption: Figure 1 shows that about 97 % of map trips become search before arrival. Why: it locates the design gap that §1 and §3 describe.
- Source: `results/real/S3/root_cause_numbers.json` `trip_table.S3|qmap|clustered` (`n_queries_mean`, `n_switch_on_travel_mean`, `n_map_arrivals_mean`, `map_dist_m_mean`). The p value is from `runs/S0v2/*/manifest.json` `ProbabilityOfSwitchingToSearching`. [E]

## 1. Question 1: design vs build

### 1.1 Parts that match (evidence)

| Part | `DESIGN.md` | Code | Match |
| --- | --- | --- | --- |
| Quadtree visit map (option B) | §3.3: node of 16 bytes, `a_min`, split copies times, merge keeps oldest `t_last` | `visit_map.h:173-178`, `visit_map.cpp:163-199`. `MapGrid` 0 picks B (`CPFA_loop_functions.cpp:693-698`) | yes |
| Query rule | §3.1: box distance, tie row then column, cell centre, nest and range excluded | `visit_map.cpp:294-330`, `visit_map.h:69-82` | yes |
| Availability | §3.1 step 3: `avail_at = max(t_last + T_stale, t_res_until)`, `T_stale` ∞ | `visit_map.h:86-91`. `TStale` ≤ 0 means ∞ (`informed_params.h:46-49`) | yes |
| Reservation | §3.1 step 4: cells within `r_res` of the answer, until `now + t_res` | `CPFA_controller_informed.cpp:107`, `visit_map.cpp:237-267` | yes |
| `q_map` | §3.1 step 6: draw before the pheromone branch, robots without fidelity, own random category | `CPFA_controller.cpp:583-585`, `:850`. Category `q_map` at seed + 1 (`CPFA_loop_functions.cpp:702-713`) | yes |
| `RHalo` (T5) | §3.1 steps 1 and 2: drop buffered visit points within `r_halo`. Do not insert the pickup | `CPFA_controller_informed.cpp:28-39` | yes |
| `TRes` | Table 6: 60 s | attribute read, used at `CPFA_controller_informed.cpp:107` | yes |
| `SwitchWithin` | Table 6 and §6.3: vendor switch test on the out-leg. 1000 means anywhere | `CPFA_controller_informed.cpp:128-139`. It reuses the `Departing()` draw, so it adds no random draw | yes |
| Frozen values | D-071: `InformedSearch` 1, `SwitchWithin` 1000, `RHalo` 0.6, `QMap` 0.5, `TRes` 60 | `prereg/frozen_qmap.json`. Same values in `runs/S3/*_qmap_random_s2001/manifest.json` lines 38-42 | yes |

Table 1. Design parts against the code. Why: it answers "is the frozen arm built as designed". [E]

### 1.2 Mismatches

| # | Mismatch | Kind | Where |
| --- | --- | --- | --- |
| 1 | The design body says a map robot skips the switch test and drives to the target (T1 "on, part of the method"). The frozen arm runs the switch test on the whole out-leg. 166.24 of 171.48 queries per run end on the way | stale design text. The behaviour follows D-064, D-067, D-068 | `DESIGN.md` §3.1 step 5 (lines 178-181), §3.6 T1 row (line 311), §4.2 Travel row (line 444), Figure 1 (line 48) |
| 2 | "Map target = a search location the map gives a robot". In the frozen arm, only 0.26 % to 1.10 % of map targets are reached after the first departure | stale word definition | `DESIGN.md` line 14. Evidence: `root_cause_numbers.json` `trip_table.*\|qmap\|*.map_reached_share` (0.0026 to 0.011) |
| 3 | The reservation's stated purpose is to cover "travel plus the first search" at the target. Almost no robot arrives. The reserved disk only changes the next robots' answers, so it acts as a heading spreader | purpose changed. Table 6 notes this ("it acts at the query"). §3.6 line 318 does not | `DESIGN.md` §3.6 line 318, Table 6 line 570 |
| 4 | With `isMapFirst`, `SetTargetPheromone()` returns at line 850. It skips the weight loop and the `RNG->Uniform` draw at line 866. The design does not state this side effect | undocumented, harmless. The `argos` stream then diverges between arms, which §4.3 "pairing limit" already covers | `CPFA_controller.cpp:850` against `DESIGN.md` §3.1 step 6 |
| 5 | The halo acts only on the robot's own buffer since its last upload. Earlier uploads by other robots near the find stay in the map | matches the design text. `method.md` claims more (§5, item 4) | `CPFA_controller_informed.cpp:28-39` |
| 6 | The merge rule has an extra condition for finite `T_stale`: equal `t_res_until` in the 4 children | not in the design. Inert at `T_stale` ∞ | `visit_map.cpp:195` against `DESIGN.md` §3.3 line 243 |
| 7 | Table 7 M3 row ends at "S0v2 re-runs on v5". S0v2 re-ran on v6 | stale design text | `DESIGN.md` line 783. Evidence: `STATUS.md` line 117 |
| 8 | `CHANGELOG.md` v6 row says "no ARGoS run yet". "Invariance evidence" ends at v5 and labels `invariance.json` as v5. The file is the v6 run | stale record | `CHANGELOG.md` lines 12 and 30. Evidence: `runs/S0v2/*_cpfa_*/manifest.json` (`code_version` v6, `git_commit` `c2ff72c`) |

Table 2. Mismatches between the design, the code and the records. Why: the remit asks for each one.

- Mismatches 1 to 3 are logged decisions, not defects.
- SMK reached 0.93 to 0.96 of targets and still lost (D-054).
- Why: robots did not sense food on the way to the target.
- SW then picked the switch (D-067).
- So the code follows `DECISIONS.md`. The design body was not brought up to date after D-068. [E]
- I did not edit `DESIGN.md`, `CHANGELOG.md` or `STATUS.md`. Each stale line is listed above for `product-manager`.

## 2. Question 2: switch invariance at v6

**It holds at v6 on the measured scope. "Guaranteed" is too strong. The correct statement is "measured equal on 15 pairs, plus a static diff check, at `NestRadius` 0.25".**

| Evidence | Value | Source |
| --- | --- | --- |
| Pairs equal | 15 of 15. `first_differing_minute` null in every pair | `results/real/S0v2/invariance.json` lines 5-7 |
| Build | `code_version` v6, `git_commit` `c2ff72c`, `git_dirty` 0 | `runs/S0v2/20261117-051024_cpfa_random_s3001/manifest.json` lines 8-9, 23 |
| Library hashes, S0v2 `cpfa` | controller `d15064734690`, loop `2c6ed9daa159`, map `2cd9b65ece1f` | same manifest, lines 11-13 |
| Same hashes in the evaluation | S3 `qmap` and S4 `cpfa`: equal on all 3 | `runs/S3/20261117-093445_qmap_random_s2001/manifest.json` lines 11-13, `runs/S4/20261117-095821_cpfa_powerlaw_s2001/manifest.json` lines 11-13 |
| Added random-stream lines | 4: the walk-start `Gaussian`, `CreateCategory`, `CreateRNG`, the `q_map` draw. All are inside `if(InformedSearch)` | `patches/ours.diff` lines 468, 701, 702, 710 |
| Removed vendor lines | 4: the CMake `Nest)` line and 3 whitespace lines | `patches/ours.diff` lines 27, 213, 619, 630 |
| Diff is current | `ours.diff` contains `SwitchWithin` (5 hits). File stamps are 2026-11-17 05:01 | `patches/ours.diff` |

Table 3. Invariance evidence at v6. Why: it answers whether the `cpfa` arm still stands for the vendor build.

- The 4 added lines do not conflict with the logged "3 lines". `CreateRNG` is the 4th match because my pattern included it. [E]
- The S0det runs (vendor twice) exist from the M2 gate (`CHANGELOG.md` v3 row). I did not open their determinism result. [E for the runs, not for the result]
- Limit 1: S0v2 ran at `NestRadius` 0.25 only. The S4 `cpfa` arm (0.137) has no vendor pair. The static diff argument covers it. No run measured it. [E for the gap]
- Limit 2: 15 pairs test the paths those seeds visited. A path no seed visited is covered by the static check only. [I]

## 3. Question 3: design lessons

### 3.1 What the root cause says about the design

| Design assumption | What the frozen arm shows | Tag |
| --- | --- | --- |
| Robots waste time re-searching ground. A map of searched ground fixes it | On the 29 quiet S3 clustered seeds the arms tie: +0.93 items per seed, out-leg 59.6 s vs 59.5 s | E: `root_cause_clustered.md` Table 2 |
| A map target is a place to search | It is a heading. 0.26 % to 1.10 % of targets are reached | E: `trip_table.*\|qmap\|*.map_reached_share` |
| The gain comes from the map | The gain sits on seeds where `cpfa` collapses under pheromone recruitment and `qmap` does not | E: `root_cause.md` Table 2 (+14.84 of +7.98 items) |
| `q_map` is a side lever for the headroom gate | `q_map` is the lever that acts. It skips the pheromone branch for half of the robots without fidelity | E: code `CPFA_controller.cpp:584`, `:850`. I: that this causes the fewer collapses (`root_cause.md` claim 7) |

Table 4. Assumptions against the results. Why: it shows which part of the design carried the effect.

Why the reach share is so low (inference, from saved values):

1. The vendor switch test runs every 5 s, with p = 0.723 (`manifest.json` `ProbabilityOfSwitchingToSearching`).
2. At 16 cm/s (`Random_CPFA_r24_tag256_10by10.xml` line 32, `RobotForwardSpeed`) a robot covers 0.8 m per test.
3. The first test comes 0 to 5 s after departure. So the out-leg before a switch is about 0.7 m on average.
4. The mean target distance is 2.31 m (`map_dist_m_mean`). So a robot must pass 2 or 3 tests.
5. Survival is 0.277² ≈ 7.7 % to 0.277³ ≈ 2.1 %. The measured 0.26 % to 1.10 % is lower still. Turns and collisions may add tests.

- This is inference. `MapOutlegTicksSum` counts arrivals only, so no saved value gives the distance before a switch. [I]
- `research/baseline_code_map.md` §1.4 says "about 1 to 2 m" (also `DESIGN.md` line 66 and `method.md` §2).
- That line uses 1.38 expected tests × 0.8 m = 1.1 m, an upper reading. My 0.7 m adds the 0 to 5 s first test. Both are inference. Both say the robot stops short of 2.31 m.

What this says about the design:

- The design put its effort in the server structure: the quadtree, availability and reservation.
- That part works. G1 passed on all 3 lines. [E: `results/real/bench/G1_verdict.json` key `G1`]
- The robot-side link that turns an answer into a search was the weak part. With T1 the robot reached the target but sensed nothing on the way (D-054). Without T1 it never reaches the target (D-067).
- Neither form made the map change where search happens. So the map's content mostly cannot affect the score. [I, from the quiet-seed tie]
- The measured gain path (pheromone bypass) does not serve the first Mission sentence, "find ground no robot has searched". It serves "collect more in 12 minutes".
- I flag this for the owner. Fable decides on the owner's behalf. I do not redraft the Mission line (`rules/core.md` Decision hierarchy).

### 3.2 Candidates for a next version (simplest first)

All candidates share the same base rules:

- The pre-registration file is written before any run (`rules/measurement.md` §1).
- The primary metric is `collected` at 720 s.
- Pairs are by seed.
- The interval is the 95 % paired percentile bootstrap, as in `prereg/S3_eval.json`.
- Each candidate keeps the frozen arm (D-071) as its reference.
- Collapse line per set and distribution: X_d = 0.6 · mean `collected` of that set's `cpfa` runs with `share_pheromone` 0. The form is D-047. The S3 values are in `root_cause_numbers.json` `collapse.S3|<d>.X_d`.
- Seeds, candidates 1 and 2: 2001 to 2050, as `DESIGN.md` §6.1 gives set S5. A new criteria file makes a new claim. The S3 verdict is not reread (`DESIGN.md` §6.2).
- Why these seeds: tuning seeds picked the frozen arm, so they favour it (`root_cause.md` claim 19). The S3 noise line is valid at 50 pairs only.
- Line: the S3 `detectable_diff` per distribution (`results/real/S3/improvement.csv`). It is computed for 50 pairs, so it holds for these seeds only.
- Seeds, candidate 3: S1 seeds 1001 to 1030, `cpfa` arm only. Its check compares with saved S1 rows.

| # | Candidate | Code | `runs.csv` column? | MVP1 return? |
| --- | --- | --- | --- | --- |
| 1 | Ablation with existing attributes: `qmap-nomem` (`TStale` 1: visited cells free again after 1 s, reservation kept) and `qmap-nores` (`RRes` 0: only the answer cell is reserved, because the target is that cell's centre, `visit_map.cpp:244`) | none. Both attributes exist (`informed_params.h:46-50`). `Read()` throws on neither | no. Levels sit in manifest `params.cpfa_attributes`. `configs.csv` can carry them as unchecked extra columns (D-069 b precedent) | no |
| 2 | Bypass without the map: new attribute `MapTarget` 0. The `q_map` draw still skips the pheromone branch, but the target is the vendor random wall point | about 10 lines inside `if(InformedSearch)`. S0v2 must re-run on the new build (DESIGN Table 7 M3 rule) | no | no |
| 3 | Measure the Mission premise in the baseline: log visit points in the `cpfa` arm (read-only, no random draw). Add a repeat-search share per run | logging in the switch-off path. S0 and S0v2 must re-run, because the switch-off path changes | yes: `repeat_search_share` | yes (§4.3) |

Table 5. Next-version candidates. Why: each one tests one part of the root cause.

Pre-registrable check, candidate 1:

- Question: does the map's memory or the reservation add anything beyond the heading?
- Contrast: `qmap-nomem` − frozen `qmap`, and `qmap-nores` − frozen `qmap`, per distribution, in items.
- Reference rows: the S3 `qmap` runs, if the build is still v6 with the same `lib_sha` (Table 3). Else re-run the frozen arm.
- Outcomes per distribution, written before the run:
  1. "Part adds nothing": the interval lies inside ± line.
  2. "Part helps" (the fail condition of the idea that only the heading matters): the interval upper end < −line.
  3. "Part hurts": the interval lower end > +line.
  4. "Not resolved": any other interval.
- Collapse: count flagged runs per arm. Exact sign test on discordant seeds (D-047 c). Fewer than 5 discordant seeds: no sign-test verdict, report the counts.
- Gate before the batch: no saved run used a finite `TStale` (Grep of `runs/**/run.argos` and `prereg/*.json`: no value set). `TStale` 1 is the first use of the finite-time merge path (`visit_map.cpp:195`).
  - So run one seed per distribution at `TStale` 1 with `MapGrid` 1 and with `MapGrid` 0. `collected` must be equal. Else stop: option A and B differ on that path.
- This is the S5 ablation of RQ3. It fits D-081 (`prereg/S5_ablation.json` before any S5 run).

Pre-registrable check, candidate 2:

- Question: is the gain only the pheromone bypass?
- Contrasts: `qmap-nomap` − frozen `qmap`, and `qmap-nomap` − `cpfa`, per distribution.
- Prediction if the bypass is the whole gain:
  - (a) the `nomap` − `qmap` interval lies inside ± line on all 3 distributions.
  - (b) on powerlaw and clustered, `cpfa`-only collapses outnumber `nomap`-only collapses. Exact one-sided sign test, p < 0.05.
- Sign-test size: it needs at least 5 discordant seeds to reach p < 0.05 (D-047). 50 seeds gave 12 + 2 (powerlaw) and 10 + 1 (clustered) in S3 (`root_cause.md` Table 7). Fewer than 5: no verdict on (b), report the counts.
- Fail condition: `nomap` − `qmap` upper end < −line on any distribution. Then the map heading adds a gain.
- Other intervals: "not resolved" for that distribution.
- Gate before the batch:
  - S0v2 15 of 15 on the new build.
  - The new build reproduces S3 `cpfa` and frozen `qmap` `collected` per seed on 3 seeds per distribution. Else stop as R2 (D-068 form).
  - A 1-seed smoke per distribution: `share_map` = 0 and `share_random` > 0 in the `nomap` arm.
- If (a) and (b) hold, the method is a recruitment throttle. The Mission line then no longer describes it. That goes to the owner.

Pre-registrable check, candidate 3:

- Question: how much search time does the baseline spend on ground already searched?
- Metric: `repeat_search_share` = share of `cpfa` visit samples in a cell that an earlier sample of the same run already marked.
- Upper bound (inference): a perfect map can save at most `repeat_search_share` × the search share of booked time.
- The search share of booked time is already saved (`trip_table.S3|cpfa|*.search_share_of_booked`).
- Kill line, written before the run: the bound is below the S3 detectable size in percent (`detectable_diff` / `cpfa` mean, `improvement.csv`). Then drop "map as a destination" designs.
- Fail condition of the kill: the bound exceeds the line. Only then design a destination form again, for example T1 with in-travel sensing, under a new screen.
- Gate: the logging must not change behaviour. `collected` on S1 seeds 1001 to 1030 must equal the saved S1 rows (`results/real/runs.csv` set S1). Then S0 determinism and S0v2 15 of 15 again.

## 4. Question 4: schema contract

### 4.1 `runs.csv`: intact (evidence)

| Check | Result | Source |
| --- | --- | --- |
| Header, real | the exact 45 columns of `RUNS_COLUMNS` | `results/real/runs.csv` line 1 (full-line match) |
| Header, mock | the same 45 columns | `results/mock/runs.csv` line 1 (same match) |
| Schema version | 2. No bump since D-026, D-030, D-033, D-039 | `tools/schema.py:26` |
| New readings since v2 | kept outside `runs.csv` by decision: D-056 (`n_travel_pickups`), D-064 (switch counters), D-068, D-069 (b) | `DECISIONS.md` |
| Manifest top-level keys, S3 `qmap` s2001 | 22 keys, equal in mock and real | `mock/runs/S3/MOCK_20261112-000000_qmap_random_s2001/manifest.json`, `runs/S3/20261117-093445_qmap_random_s2001/manifest.json` |
| Manifest `metrics` keys | 13 keys, equal | same 2 files |
| Manifest `params` keys | differ: mock-only `mock_generator_seed` (allowed, `DESIGN.md` §6.4). Real-only `n_travel_pickups`, `n_switch_on_travel`, `n_map_arrivals`, `map_outleg_ticks_sum` | same 2 files. See drift 1 |
| Mock S3 verdict keys | equal to real | `results/real/M4/gate_log.txt` lines 71-81 (verdict keys, not manifest keys) |

Table 6. Contract checks. Why: the ladder invariant says mock and real satisfy one schema.

- No fork: no second schema file, no set-specific column list and no column added for real only. [E]

### 4.2 Drifts outside `runs.csv`

| # | Drift | Effect | Status |
| --- | --- | --- | --- |
| 1 | Mock `qmap` manifests carry `cpfa_attributes` = `{"InformedSearch": "1"}` only. Real carries 5 frozen attributes. Real `params` also carries 4 report counters the mock lacks | the mock is no longer the reference for the frozen arm's attribute set. `params` is an open object, so this is not a schema break | `mock/runs/S3/MOCK_*_qmap_random_s2001/manifest.json` line 31. `tools/make_mock_runs.py:74-78`. `DESIGN.md` §6.4 lines 681-684 list only the mock-only key, not these real-only keys |
| 2 | The root-cause readings (reach share, switch counts) come from run folders: `queries.csv` and manifest `params` | `DESIGN.md` §5.1 line 483 says no tool reads run folders for a report number (D-013). The manifest path is a logged exception (D-056, D-068 item 8). The `queries.csv` path has no D-row | `results/real/S3/root_cause.md` §6 item 2 |
| 3 | Two meanings of "reached": `runs.csv` `targets_reached_share` counts first departures. The root-cause key drops them | the two readings differ. Example: 0.012 on one run (S3 `qmap` random s2001) against the set mean 0.0026 without first departures | `root_cause_clustered.md` line 81, `root_cause_numbers.json` `trip_table.S3\|qmap\|random` |
| 4 | Real `runs/S2/configs.csv` has a 7th column `sense_on_travel` that `CONFIG_COLUMNS` does not check | logged (D-069 b) | `runs/S2/configs.csv` line 1 |
| 5 | Real sets with no mock run: S4, S0v2, SMK, T7, SW. Mock covers S2 with 6 runs only, outside the real config table (`MOCK_UNLISTED_SETS`) | no output of `s2_verdict.py` or `root_cause_numbers.py` exists under `results/mock/` (Grep: no match). So the mock chain did not show those paths. S4 uses the S3 verdict path with another criteria file | `results/mock/runs.csv` (306 rows of S2 and S3), `tools/check_runs.py:34`, `tools/schema.py:41-63` |
| 6 | Comment says "the control and 16 configs". The code has 8 (D-070) | stale comment | `tools/schema.py:61` |

Table 7. Drifts. Why: none breaks the contract, but each weakens the mock as its reference.

### 4.3 What goes back to MVP1

| When | What | Why |
| --- | --- | --- |
| Needed now | nothing | `runs.csv` has one contract in mock and real (Table 6) |
| Recommended now, no MVP1 return | `make_mock_runs.py` writes the frozen attributes for mock `qmap`. `DESIGN.md` §6.4 lists the 4 real-only `params` keys. A D-row covers the `queries.csv` reach reading (drift 2) | `params` is open, so these are record fixes, not schema changes |
| Only if a reach or switch reading becomes a primary or guard metric | `runs.csv` v3 columns `n_switch_on_travel`, `n_map_arrivals`, `map_reached_share_after_first`. Mock regenerated. M1 gate re-runs | ladder invariant: a schema change goes back to MVP1 (D-026 precedent) |
| Only if candidate 3 opens | `points.csv` visit rows for `cpfa` (changes `NO_VISIT_ARMS`, D-030). `runs.csv` v3 column `repeat_search_share`. Mock regenerated. M1 gate re-runs before any run | same invariant |
| Candidates 1 and 2 | no return | no new column. Levels sit in `params` and `configs.csv` extras |

Table 8. MVP1 returns. Why: the remit asks what must go back.

## 5. Question 5: `method.md` against the code

| `method.md` place | Claim | Code or saved file | Verdict |
| --- | --- | --- | --- |
| §5, §5.1 | 10,000 resamples, one index matrix, seeds 20261120 and 20261121, `incomplete` below 50 pairs, S4 `NestRadius` 0.137 | `tools/analyze.py:94-103`, `prereg/S3_eval.json` lines 101-122, `prereg/S4_eval.json` lines 116-137, `tools/make_runs.py:50`, `:237` | accurate |
| §4 | frozen values and defaults | `prereg/frozen_qmap.json`, S3 manifest lines 38-42 | accurate |
| §3.1, §3.3 | quadtree, merge, availability, nest and range exclusion | Table 1 | accurate |
| §3.4 `SwitchWithin` | vendor switch test on the whole out-leg | `CPFA_controller_informed.cpp:128-139` | accurate |
| §3.4 `QMap` | skips the pheromone branch with probability `q_map` | `CPFA_controller.cpp:584`, `:850` | accurate |
| §2 | an uninformed robot switches after "about 1 to 2 m" | inference in `research/baseline_code_map.md` §1.4. An upper reading. §3.1 here estimates about 0.7 m | label it as an estimate |
| Figure 1, last lines | "drive to target, search, return" | about 97 % switch to search on the way (Figure 1 here) | inaccurate |
| §3 opening | "three parts: visit map, reservation, availability" | the measured gain path is the `QMap` pheromone bypass (§3.1 here). The page does not say so | omission |
| §3.2 | the reservation "spreads the 24 robots" | robots rarely reach the reserved disk. It only changes the next robots' headings | overstated |
| §3.4 `RHalo` | "visited ground must not cover a food area" | the halo clears only the robot's own buffer. Other uploads near the find stay | overstated |
| §3.4 `TRes` | "covers travel plus the first search" | almost no robot arrives, so no first search happens at the target | stale |
| §3.3 | "smallest Euclidean distance to the robot" | distance to the cell box. The target is the cell centre | imprecise |
| §4 | "fixed in the code: `s_min`, `rec_period`, `T_stale`, `r_res`" | these are attribute defaults (`MapCellSize`, `RecPeriod`, `TStale`, `RRes`), not written in the experiment file | imprecise |
| §3.4 last paragraph | "with `InformedSearch` = 0 the code runs exactly as the vendor code" | measured on 15 pairs plus the static diff (§2) | write "measured equal" |

Table 9. `method.md` line by line. Why: the remit asks whether the page is accurate to the code.

- Fix order for `sonnet-writer`: first Figure 1 and the §3 opening, then §3.2, §3.4 and §4. The source for each fix is Table 9 above.

## 6. Hand-back

| To | Item |
| --- | --- |
| product-manager | stale lines: Table 2 rows 1, 2, 3, 7, 8 and Table 7 row 6. One D-row for drift 2 |
| sonnet-writer | `method.md` fixes, Table 9 |
| Fable (owner-delegated) | §3.1: the gain path does not serve the first Mission sentence. Decide whether to keep or redraft the line. Pick a candidate from Table 5 for S5 (D-081) |
| developer | only after a pick: candidate 2 code, or the mock attribute fix (Table 8 row 2) |
