# SMK diagnosis and candidate steps (recover steps 1 and 2)

- Author role: system-architect. Date: 2026-11-16. Status: draft for Fable. No code, no run, no criterion changed.
- Milestone: M4 → S1 → G2. Recover approach 0 continues. No K1 to K3 stop fired, so the counters stay (`cycle 1/2; recovery 0/2`).
- Hand arithmetic: no shell was used. Every derived number is hand arithmetic or a Grep count on saved files. The scripted pass in §7 wins on any difference.
- Code citations: `ctrl.cpp:N` = `src/source/CPFA/CPFA_controller.cpp`, `inf.cpp:N` = `src/source/CPFA/CPFA_controller_informed.cpp`, `lf.cpp:N` = `src/source/CPFA/CPFA_loop_functions.cpp`, `base.cpp:N` = `src/source/Base/BaseController.cpp`. These are our tracked copy, not the vendor line numbers DESIGN uses.

## 0. Mission block (excerpt, full text in `PLAN.md` lines 7 to 28)

> - Mission: Find ground no robot has searched, so the swarm collects more in 12 minutes. Keep server cost small as swarms and arenas grow. (Fable, owner-delegated, 2026-11-12, D-003)
> - Vision: One page shows 3-distribution box plots with % improvement over original CPFA and its interval. A query-cost vs arena-size chart sits beside the student grid. Each failure has a cause. (Fable, owner-delegated, 2026-11-12, D-004)
> - Criteria are pre-registered before the run. They never change after a run (`rules/measurement.md` §1).
> - G2: By 2026-11-27, 300 evaluation runs done. Measure: runs passing checks out of 300, plus a per-distribution improvement table. (Fable, owner-delegated, 2026-11-12, D-005)
> - S1 → G1, G2, G3: option B, region quadtree with availability summaries and reservation. Option A (fine grid) stays as fallback behind the same interface (picked: B of A/B/C, Fable owner-delegated 2026-11-12, D-010). Listed alternatives: A, C.
> - M4 → S1 → G2: S2 tuning (1,750 runs, or 1,820 with T6, D-046), freeze, S3 pre-registration committed, by 2026-11-23. Exit: TASKS.md "M4 exit". cycle 1/2; recovery 0/2

## 1. Conclusion

**Robots reach their map targets and find food there in half the search time. But a trip costs about 16 s more. The out-leg is driven blind (about +25 s). The return is also slower (about +9 s). Net: 35 and 39 items lost on random and powerlaw.**

**No pre-registered trigger fired. R4 and R13 read SMK and stay silent. Table 8 reads S1 only. So `dist_cap` stays off and `r_res` stays 1.0 m.**

**No S2 factor reduces map use on random. If the SMK gap holds over seeds, every S2 config fails the random no-harm guard (inference). So act before the S2 pre-registration.**

```
Figure 1. One trip, cpfa vs qmap, random seed 1001
(per-trip split: inference from 3 robots' traces plus runs.csv totals, §3.4)

 cpfa:  nest ─out ~5 s─> SEARCH (walk, senses food) ~31 s ─find─> survey + return ~33 s     ≈ 69 s
 qmap:  nest ─out ~30 s, NO sensing─> SEARCH at fresh cell ~13 s ─find─> survey + return ~42 s ≈ 85 s

 per collected item (evidence, runs.csv):
        cpfa  travel 40.2 s ███████████████   search 44.6 s █████████████████   = 84.8 s
        qmap  travel 79.9 s ██████████████████████████████   search 21.0 s ████████ = 100.9 s (+19 %)
```

- Caption: Figure 1 shows where the time goes. Why: the map halves search time per item, but travel doubles and outweighs it.

## 2. Data used

| File | What it gives | Kind |
| --- | --- | --- |
| `results/real/runs.csv`, rows `SMK qmap * s1001` | collected, branch shares, `travel_s`, `search_s`, `n_giveup`, `targets_reached_share`, minute 4 and 8 counts | real, 3 runs, code `8b6e46c`, `git_dirty` = 1 |
| same file, rows `S1 cpfa * s1001` | baseline on the same seed and layout (`layout_sha` equal) | real, 3 runs |
| `runs/SMK/*/queries.csv` | one row per map query: time, robot, target, `dist_m`, `reached` | real, 561 map rows |
| `runs/SMK/20261116-230216_qmap_random_s1001/points.csv` | pickup times and positions | real |
| `runs/S1/20261116-174159_cpfa_random_s1001/{queries,points}.csv` | baseline nest decisions and pickups | real |
| `runs/SMK/*/run.argos` | speeds, tolerances, CPFA rates | real |
| `ctrl.cpp`, `inf.cpp`, `lf.cpp`, `base.cpp` | where time is counted, where food is sensed | code |
| `results/real/S1/headroom.json` | S1 σ and search/travel ratio | real |

- One seed per distribution. No claim of effect is made from SMK (DESIGN §6.3 item 8).

## 3. Diagnosis

### 3.1 Time budget per trip and per item (evidence, hand arithmetic)

Trips = `n_departures` (nest decisions) + 24 first departures. Check: random 171 + 24 = 195 = `queries.csv` rows.

| Reading | qmap random | cpfa random | qmap powerlaw | cpfa powerlaw | qmap clustered | cpfa clustered |
| --- | --- | --- | --- | --- | --- | --- |
| collected | 165 | 200 | 162 | 201 | 123 | 55 |
| trips | 195 | 246 | 191 | 254 | 176 | 89 |
| `search_s / travel_s` | 0.26 | 1.11 | 0.37 | 1.33 | 0.82 | 1.31 |
| travel s per trip | 67.6 | 32.7 | 63.4 | 28.7 | 52.2 | 50.0 |
| search s per trip | 17.8 | 36.3 | 23.5 | 38.1 | 42.8 | 65.7 |
| travel s per item | 79.9 | 40.2 | 74.8 | 36.2 | 74.6 | 80.9 |
| search s per item | 21.0 | 44.6 | 27.7 | 48.2 | 61.3 | 106.3 |
| `n_giveup` | 6 | 22 | 5 | 31 | 29 | 10 |
| collected per 4 min (0-4, 4-8, 8-12) | 58, 54, 53 | 61, 64, 75 | 57, 56, 49 | 61, 69, 71 | 26, 44, 53 | 31, 12, 12 |

Table 1. Time budget, seed 1001. Why: the score is robot time divided by time per item.

How to read it:

- Random: travel per item doubles (79.9 vs 40.2 s). Search per item halves (21.0 vs 44.6 s). Net time per item +19 %.
- Powerlaw: same shape. Travel 74.8 vs 36.2 s. Search 27.7 vs 48.2 s.
- Clustered: `cpfa` s1001 is a pheromone-collapse run (S1 memo Table 2). Its `travel_s + search_s` is 10,296 of 17,280 robot-seconds. The comparison is not like for like.
- The gap grows late on random and powerlaw. Minutes 8 to 12: 53 vs 75 and 49 vs 71.
- Break-even on random (inference): with search per item at 21.0 s, travel per item must fall to 84.8 − 21.0 = 63.8 s. That is 20 % less than today.
- `search_s` holds the survey turns after a pickup (`ctrl.cpp:520`). `travel_s` holds both legs: out-leg at arrival (`inf.cpp:139`), return at the nest (`ctrl.cpp:622`).

### 3.2 Robot-to-target distance over time (evidence, hand sums of `dist_m`, random)

`dist_m` is measured from the robot at query time, not from the nest. After t = 0.5 every query runs inside the nest (`ctrl.cpp:537`), so the nest distance differs by up to the nest radius 0.456 m. At t = 0.5 robots stand at their start positions.

```
Figure 2. Mean dist_m of map queries (robot → target), random s1001

  3.0 m |      ███ 3.05 (n 14)
  2.5 m |      ███
  2.0 m |      ███                                    ███ 2.02 (n 56)
  1.5 m | ███  ███   ███ 1.54 (n 45)   ███ 1.84 (n 56) ███
  1.0 m | ███ 1.24 ███   ███             ███            ███
        +--------------------------------------------------------
          t=0.5  0.5-60 s   60-240 s      240-480 s      480-720 s
          (start positions)                             all 195: 1.83 m
```

- Caption: Figure 2 shows distances stay near 2 m, with a jump in the first minute. Why: it tests whether targets drift far.
- Reservation wave (evidence): from 19.6 s to 60.0 s every target is ≥ 2.43 m. At 61.4 s a 0.36 m target appears.
  - The 24 first-departure reservations end at 0.5 + 60 = 60.5 s (`t_res` 60, `r_res` 1.0 m).
  - So for one minute the inner ring is locked, and 14 trips go about 3 m out.
- Targets ≥ 3 m (Grep count on `dist_m`): random 13 of 195, powerlaw 14 of 191, clustered 30 of 175.
- Targets ≤ 1.5 m (Grep count): random 66 of 195.
- Clustered targets drift out late: from 603.7 s on, most are 3.0 to 4.2 m.
- So "far targets" is not the random and powerlaw problem. Targets sit near 2 m. The cost is blind travel and slow legs (§3.3, §3.4).

### 3.3 Do robots search on the way to the target? No (evidence, code)

| Arm | Out-leg | Food sensed on the out-leg? | Source |
| --- | --- | --- | --- |
| `cpfa` | wall point, switch test every 5 s with p = 0.723 | yes, after the switch the walk senses every 0.5 s | `ctrl.cpp:283-308`, `run.argos` `ProbabilityOfSwitchingToSearching` |
| `qmap` | drive to the map target, no switch test (T1) | no. `SetHoldingFood()` runs only in `Searching()` | `ctrl.cpp:286-288`, `ctrl.cpp:345-346`, `inf.cpp:122-131` |

- So a `cpfa` robot starts searching within about 5 to 10 s of leaving (inference: first test at the next 5 s tick).
- A `qmap` robot drives about 1.8 m blind, then searches.
- Food under one out-leg, random (inference):
  - density 256 / 97 m² = 2.6 per m²
  - strip 2 × 0.13 m = 0.26 m
  - length outside the food exclusion disk (0.506 m, `lf.cpp:571`): about 1.3 to 1.7 m
  - expected items 0.9 to 1.2, so about 6 in 10 out-legs pass over food

### 3.4 Where the extra trip time goes (hand traces, partly inference)

Out-legs where the pickup is within 0.10 m of the target (search was likely one or two steps):

| Robot | Query t (s) | `dist_m` | Pickup t (s) | Pickup to target | Query to pickup | Implied speed |
| --- | --- | --- | --- | --- | --- | --- |
| F10 | 19.625 | 2.689 | 86.0 | 0.08 m | 66.4 s | 0.040 m/s |
| F00 | 90.219 | 1.446 | 116.5 | 0.07 m | 26.3 s | 0.055 m/s |
| F24 | 38.656 | 3.230 | 69.0 | 0.02 m | 30.3 s | 0.107 m/s |
| F20 | 43.375 | 3.277 | 83.5 | 0.04 m | 40.1 s | 0.082 m/s |
| F33 | 50.406 | 3.068 | 90.0 | 0.04 m | 39.6 s | 0.077 m/s |
| F24 | 96.875 | 1.237 | 108.5 | 0.05 m | 11.6 s | 0.107 m/s |

Table 2. Six `qmap` out-legs, random. Why: the nominal speed is 0.16 m/s (`RobotForwardSpeed` 16 cm/s). These run at 0.04 to 0.11 m/s.

Per-robot traces, both arms, random s1001. Leg 1 = nest decision → next pickup (out-leg plus search). Leg 2 = pickup → next nest decision (survey plus return). First departures and give-up trips are left out.

| Robot | Arm | Leg 1 mean (n) | Leg 2 mean (n) | Leg 2 mean pickup distance from nest |
| --- | --- | --- | --- | --- |
| F00 | `qmap` | 41.7 s (7) | 49.5 s (8) | 2.12 m |
| F00 | `cpfa` | 53.6 s (8) | 33.8 s (8) | 3.36 m |
| F10 | `qmap` | 69.0 s (6) | 37.8 s (7) | 2.31 m |
| F10 | `cpfa` | 42.8 s (8) | 31.2 s (9) | 2.24 m |
| F03 | `qmap` | 39.1 s (8) | 40.5 s (9) | 2.82 m |
| F03 | `cpfa` | 43.9 s (8) | 34.8 s (9) | 2.63 m |

Table 3. Three robots, hand traces from `queries.csv` and `points.csv`. Why: it splits a trip into the part before and after the find.

- Leg 2 (return) is longer in `qmap` for all 3 robots: +6 to +16 s at similar or shorter distance (evidence, 3 robots).
- Leg 1 is mixed: longer for F10, shorter for F00 and F03 (evidence, 3 robots).
- Per-trip split (inference, Table 3 means plus Table 1 totals):

| Part of a trip | `qmap` | `cpfa` | Difference |
| --- | --- | --- | --- |
| out-leg travel | about 30 s | about 5 s | about +25 s |
| search before the find | about 13 s | about 31 s | about −18 s |
| survey plus return | about 42 s | about 33 s | about +9 s |
| trip | 85.4 s | 69.0 s | +16.4 s (evidence: Table 1 sums) |

Table 4. Trip split. Why: it tells which leg a fix must shorten. Out-leg = travel per trip − return travel. Return travel = Leg 2 − about 5 s survey.

- Cause of slow legs: not shown. Inference: turns at the nest and crowding near the nest. Nearest-first targets put searchers in the ring around the nest, on the return path. `collision_s` is similar in total (1,540 vs 1,482), so crowding is not proven.
- The scripted pass (§7) replaces Table 3 and Table 4 with all 24 robots.

### 3.5 Is search at the target too short? No (evidence)

- The give-up test runs only at a reached step target and only on a 5 s tick (`ctrl.cpp:373`). p = 0.01476 (`run.argos`).
- So the hazard is at most 0.0148 per 5 s. Mean search before a give-up is at least 5 / 0.01476 = 339 s (inference).
- Observed `qmap` search per trip: 17.8 s random, 23.5 s powerlaw. Give-ups: 6 of 195 and 5 of 191 trips.
- So search ends at a find, not at a give-up. Short search time is the map's benefit (fresh cells), not a defect.
- Clustered differs: 29 give-ups in 176 trips, and 61.3 s search per item. Map targets often land on empty ground between clusters (inference). `near_pickup_target_share` is 0.42 there, against 0.70 on random.

### 3.6 Branches and the `q_map` interaction (evidence, code and runs.csv)

| Distribution | `share_map` | `share_pheromone` | `share_random` (holds `fallback_random`, D-016) | `fallback_random` rows (Grep) |
| --- | --- | --- | --- | --- |
| random | 1.00 | 0 | 0 | 0 |
| powerlaw | 1.00 | 0 | 0 | 0 |
| clustered | 0.99 | 0 | 0 | 0 (1 `fidelity` row) |

- The random branch always calls `SetMapTarget()` when the switch is on (`ctrl.cpp:603-612`).
- `q_map` only moves the map before the pheromone branch (`ctrl.cpp:583-585`). It never sends a departure to the vendor wall point.
- Random has no pheromone (S1: 0 pheromone rows in 30 runs). So on random, `q_map` 0 and 0.5 give the same branch: map (inference from code).
- So no S2 factor (Table 6b: `search_mode`, `r_halo`, `q_map`, `t_res`, T6) changes the out-leg. All act at or after arrival, or on branch order.
- Clustered `qmap` s1001 followed no pheromone, while `cpfa` s1001 did (`share_pheromone` 0.40). One seed. Not shown whether the map prevents the collapse.

### 3.7 Claim register

| # | Claim | Status |
| --- | --- | --- |
| 1 | Travel per item doubles, search per item halves (random, powerlaw) | evidence (runs.csv) |
| 2 | Map targets are reached. Every `reached` = 0 row is a robot's last row, cut at 720 s | evidence: random 13 of 13, powerlaw 8 of 8, clustered 11 of 11 |
| 3 | `qmap` senses no food on the out-leg | evidence (code) |
| 4 | About 6 in 10 out-legs pass over food on random | inference |
| 5 | Out-legs run below nominal speed | evidence on 6 hand samples. Cause: inference |
| 6 | Returns are slower in `qmap` | evidence on 3 robots only |
| 7 | Give-up does not cut search short on random and powerlaw | evidence (counts, code) |
| 8 | `q_map` cannot reduce map use on random | evidence (code), plus S1 pheromone count |
| 9 | SMK random 165 and powerlaw 162 lie below every S1 `cpfa` run of the same regime (200 to 218, 189 to 216) | evidence (S1 memo Table 2). One seed |
| 10 | Every S2 config would fail the random no-harm guard | inference (claims 8 and 9, δ_random about 5 from S1) |

## 4. The triggers, read as written

| Trigger | Where written | Reads | Value on SMK | Line | Fires? | Action |
| --- | --- | --- | --- | --- | --- | --- |
| R4 | DESIGN Table 9, §6.3 item 2 | `targets_reached_share`, SMK start config | 0.933 / 0.958 / 0.937 | < 0.50 | no | none |
| R13 | DESIGN Table 9, §6.3 item 2 | `fallback_random` share, SMK | 0 rows of 561 map queries. 0 % under either open denominator (`prereg/S1_headroom.json` `open_for_S2_tuning_json`) | > 20 % | no | none |
| Table 8 search/travel | DESIGN Table 8, §6.3 item 2 ("in S1") | `cpfa` arm, S1 pooled | random 1.258 (`headroom.json`). Powerlaw `not_evaluated` under D-044 | < 1 | no (D-045) | none |

- Wording: `prereg/S1_headroom.json` `round_1_rules_verbatim` reads R4 and R13 on "round 1". DESIGN §6.3 item 2 (after D-029) reads them on "SMK (start config)". Neither reading fires.
- So R4 and R13 may fire on a one-seed SMK. They did not.
- Table 8 cannot fire on SMK. It reads the S1 baseline only. Using the SMK ratio 0.26 as a Table 8 input would change a criterion after a run. The Constraints forbid it.
- So the pre-registered action is: none. `dist_cap` stays off (D-034 item 1: the stub throws). `r_res` stays 1.0 m.

Why the triggers missed the failure (design gap, owned by the architect):

- R4 measures reachability, not cost. Its `reached` = 0 rows are trips cut by the 720 s end (claim 2). So R4 sits near 0.93 whatever the distance.
- Table 8 measures the baseline. It cannot see a cost that only the map arm pays.
- Neither line is edited (Constraints). The fix is a new decision with its own D-row (§6), labelled post hoc on SMK.
- New report-only reading for S2, no schema change: `travel_s / collected` per config and distribution, from `runs.csv`.
- Pin the SMK readings to the 3 run IDs `20261116-230216_qmap_{random,powerlaw,clustered}_s1001`. Later screen rows also land in set SMK (§5.3). R4, R13 and the D-046 `wall_s` median must not read them.

## 5. Candidate steps (≤ 3)

### 5.1 Screened and dropped

| Candidate | Verdict | Why |
| --- | --- | --- |
| (a) DistCap 3 m, as designed | not first. Moved to step 2 at a binding level | binds on 13 of 195 random queries (§3.2). It cannot move a 1.83 m mean |
| (b) nearest-to-robot instead of nearest-to-nest | dropped | the query already starts at the robot position (`inf.cpp:79-88`). Every non-first query runs inside the nest (`ctrl.cpp:537`). They differ only on the 24 rows at t = 0.5 |
| (c2) next target from the give-up point | dropped | give-ups are 6 of 195 trips on random. A give-up still returns to the nest (`ctrl.cpp:377-384`) |

### 5.2 Order

- Ranked by the decision hierarchy first, simplicity second (`rules/core.md`).
- Step 1 is the only candidate that can lift the score above `cpfa` (Mission). Steps 2 and 3 only cut harm. At their limit they become `cpfa` plus logging.
- Step 1 targets the largest term of Table 4 (out-leg, about +25 s). It does not touch the return leg (about +9 s).
- Step 1 is also small: controller only, no `visit_map` change, no new random draw.

```
Figure 3. Recover loop for this approach

 step 1: T7 sense on travel ──PASS──> fixed in every S2 qmap config ──> Δ_random(vs cpfa) < −δ_random? ──yes──> step 2 on top
            │                                                              └─no──> S2 pre-registration
            └─FAIL──> step 2: DistCap 1.5 m ──PASS──> fixed ──> S2 pre-registration
                        └─FAIL──> step 3: q_rand 0.5 ──PASS──> fixed
                                    └─FAIL──> none left: K1 to K3 decide (recover)
```

- Caption: Figure 3 shows the order and the extend rule. Why: each step is checked before the next opens.

### 5.3 Shared screen rules (written now, before any run)

- Criteria file: `prereg/SMK_screen.json`, committed before the first screen run. It holds the checks of §5.4 to §5.6 and `check_warn_counts_as_pass: true` (D-052).
- Who computes: data-analyst, one script saved beside its output under `results/real/SMK/`. Analysis of saved outputs only. The verdict file records the criteria hash and the script sha (`rules/measurement.md` §4.1).
- Set: `SMK`. Seeds per D-046: random 1001 to 1010, powerlaw and clustered 1001 to 1030. That is 70 runs per arm. These are tuning seeds. No improvement is claimed from them (D-022).
- Arms: `qmap-ref` (start config on the new build), `qmap-tv`, `qmap-cap`, `qmap-qr`.
  - The names pass `check_runs.py` (`ABLATION_ARM_PREFIX`, line 111). Extra SMK cells are allowed (`cell_problems` lists only missing cells, line 226).
  - `qmap-ref` is not named `qmap`. A `qmap` s1001 rerun would replace the SMK row through `keep_latest`.
- One build, one clean commit (`git_dirty` = 0). Main session runs, one core, `timeout`, sequential (D-002).
- Reference for "vs `cpfa`": S1 `cpfa` rows on the same seeds. D-046 makes the S2 control equal to them.
- σ_r = `distributions.random.sigma_collected` in `results/real/S1/headroom.json`.
- detectable(10) = 2.8 · √2 · σ_r / √10. Preview 7.22 (S1 memo §4.2).
- δ_d = 2 · σ̂_d · √(2/N_d). σ̂_d = sample SD (ddof 1) of S1 `cpfa` `collected` on the N_d seeds. This is D-047 (a).
- Collapse guard = D-047 (b): flag `collected < X_d`, exact one-sided sign test on discordant seeds, p < 0.05 fails.
- Δ values are paired means over the N_d seeds.
- Every new parameter is a fixed value, recorded in `params.cpfa_attributes`. It is not a `CONFIG_COLUMNS` factor. So no schema change and no MVP1 return.
- Any `src/` change reruns S0v2 at the S2 cut-off build: 30 runs, about 3 min (M3 exit note). Counted once below.

### 5.4 Step 1: T7 `sense_on_travel` (food scan on the map out-leg)

| Item | Content |
| --- | --- |
| What | While `isMapTarget`, call the vendor food scan every 0.5 s in `Departing()`. A find runs the vendor path: `SURVEYING`, then `RETURNING`. Close the travel interval first (`travelingTime += tick − startTime`), so `SetHoldingFood()` does not book the out-leg as search |
| Pickup handling | Same as `Searching()`: `LogPickup`, `RecordVisit(true)`, clear `isMapTarget` |
| `reached` under T7 | An out-leg find resolves the open query row as `reached` = 0. So `targets_reached_share` then means "trips that reached the target before a find". It is no longer comparable to the SMK value. R4 is closed and does not read it |
| Not done | Travel points are not recorded as visits. Why: recording pushes targets outward and lengthens trips. Left as a later variant |
| Values | 0 (off) or 1. Switch off runs none of it. No new random draw |
| Hypothesis | The out-leg becomes search, as in `cpfa`. Travel per item falls. Search per item stays near the map level |
| Primary check | C1: Δ_random(`qmap-tv` − `qmap-ref`) ≥ detectable(10) |
| Guard | C2: for powerlaw and clustered, Δ_d(`qmap-tv` − `qmap-ref`) ≥ −δ_d, and the collapse guard does not fail |
| Verdict | PASS = C1 and C2. FAIL = C1 fails (the fix does not work), or C2 fails (harm elsewhere) |
| Report only | Δ_d vs `cpfa`. `travel_s / collected`, `search_s / collected`. `n_giveup`. Out-leg finds = `reached` = 0 rows that are not a robot's last row (`queries.csv`) |
| Cost | Code about 15 lines C++, 1 attribute read. Runs: `qmap-ref` 70 + `qmap-tv` 70 = 140, about 14 min. Plus S0v2 30, about 3 min |
| S2 entry | PASS: `sense_on_travel` = 1 fixed in all 24 configs and the T6 config (§6.3 item 2). "Start values" (§6.3 item 7) then include it. S2 stays 1,750 or 1,820 runs. FAIL: 0, and step 2 opens |
| What S2 can then show | `search_mode` (T4) and T6 act only at arrival. If most trips find food on the way, fewer trips arrive, and those factors show less. The run count stays, the engagement drops (inference) |
| Idea pre-registrations | `prereg/idea_block_tour.json` (`conditional_on.fixed_values`, `shared_levels`) and `prereg/idea_search_mode.json` (`conditional_on`) name only `r_res` and `dist_cap`. Both need a re-issue before the S2 commit that names `sense_on_travel`. Their engagement hypotheses were reasoned without out-leg finds. `prereg/idea_halo.json` names no fixed value. The halo acts at a pickup, and the out-leg buffer is empty, so no re-issue is needed (inference) |
| Rejected entries | As a 2-level factor: 48 configs, about 3,430 runs, over the 10,800 s cap (D-046). As one extra config: the other 24 still pay the travel cost and fail the random guard (claim 10) |
| D-row | yes (D-054). No strategy change: a tactic on top of option B |
| RQ3 note | A gain may come from straight-line sensing, not from the map. The S5 ablation `qmap-tv` with wall-point targets would separate them. Report only |

### 5.5 Step 2: DistCap at a binding level, 1.5 m

| Item | Content |
| --- | --- |
| What | The D-034 item 1 form: the query skips cells farther than `dist_cap` from the robot. No cell within the cap: vendor wall point, logged `fallback_random`. The vendor switch test then runs, so the robot searches soon after leaving |
| Level | 1.5 m. Why: break-even needs about 20 % less travel (§3.1). 1.83 m · 0.8 ≈ 1.47 m (inference, travel linear in distance). Without a cap, 66 of 195 random queries were ≤ 1.5 m (Grep count) |
| Why not 3 m | binds on 13 of 195 random queries (§3.2). Predicted inert |
| Primary check | C1: Δ_random(`qmap-cap` − `cpfa`) ≥ −δ_random. This mirrors the S2 random guard |
| Guard | C2: for powerlaw and clustered, Δ_d(`qmap-cap` − `cpfa`) ≥ −δ_d, and the collapse guard does not fail |
| Verdict | PASS = C1 and C2. FAIL otherwise |
| Report only | share of `fallback_random` rows. This is not R13. R13 was read on SMK start config and is closed |
| Cost | Code about 25 lines: `visit_map` A and B, the attribute, `Read()` stops throwing. A and B equivalence rerun on the bench (no simulator). Runs: 70, about 7 min. If step 1 passed, the arm is T7 plus cap |
| S2 entry | PASS: `dist_cap` 1.5 m fixed in every config (§6.3 item 2). The idea re-issues of §5.4 name it too |
| D-row | yes (D-055, logged only when the step opens). Supersedes D-029 in part (the 3 m level and its trigger route) and D-034 item 1 in part |

### 5.6 Step 3: `q_rand`, a share of random-branch departures

| Item | Content |
| --- | --- |
| What | New parameter `q_rand`. In the random branch, with probability `q_rand` the robot takes the map, else the vendor wall point. Today the value is in effect 1 (§3.6) |
| Draw | own random category, as `DrawQMap`. Not in the `argos` stream |
| Level | 0.5. Why: halfway between today and `cpfa`. No saved reading fixes a better value |
| Checks | same C1 and C2 as step 2, arm `qmap-qr` |
| Cost | Code about 10 lines. Runs: 70, about 7 min |
| S2 entry | PASS: `q_rand` 0.5 fixed in every config |
| Interaction | `q_map` keeps its meaning (map before pheromone). `q_rand` acts only after the pheromone branch says no. They do not overlap |
| D-row | yes (D-056, logged only when the step opens) |

### 5.7 Cost summary

| Step | New runs | Minutes at 6 s | Code | Changes `visit_map` |
| --- | --- | --- | --- | --- |
| 1 | 140 (+ 30 S0v2, once) | 14 (+ 3) | about 15 lines | no |
| 2 | 70 | 7 | about 25 lines, bench equivalence rerun | yes |
| 3 | 70 | 7 | about 10 lines | no |
| All | at most 310 | at most 31 | | |

- All steps fit before the R10 bound (2026-11-22) and the M4 date (2026-11-23).
- None changes the S2 batch size or `CONFIG_COLUMNS`.

## 6. D-row drafts for Fable

| ID | Date | Decision | Why (line served) | Rejected | Decided by | Evidence | Supersedes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D-053 | 2026-11-16 | SMK reading, pinned to runs `20261116-230216_qmap_{random,powerlaw,clustered}_s1001`: R4 does not fire (`targets_reached_share` 0.93 to 0.96). R13 does not fire (0 `fallback_random` rows of 561 map queries). Table 8 reads S1 only and stands as D-045. So `dist_cap` stays off and `r_res` stays 1.0 m. The D-046 `wall_s` median reads the same 3 runs. Recover opens on M4, approach 0, counters unchanged. R4 stays as written, but its statistic counts trips cut at 720 s and cannot see travel cost. S2 adds a report-only `travel_s / collected` per config and distribution (no schema change) | M4 → S1 → G2, Constraints (criteria never change after a run) | apply the Table 8 `dist_cap` action to the SMK ratio 0.26 (a criterion change after a run), edit R4 to a cost measure (same), skip recover and run S2 as listed (every config may fail the random guard, claim 10) | system-architect draft, Fable logs (owner-delegated) | `results/reviews/SMK_diagnosis.md` §3, §4, `results/real/runs.csv` | none |
| D-054 | 2026-11-16 | Recover step 1: T7 `sense_on_travel`. On the map out-leg the robot scans for food every 0.5 s. A find runs the vendor path and resolves the query row as `reached` = 0. The travel interval is closed before the scan. Travel points are not recorded. Screen in set SMK, arms `qmap-ref` and `qmap-tv`, D-046 seeds, 140 runs, criteria in `prereg/SMK_screen.json` committed first. PASS (C1: random Δ vs `qmap-ref` ≥ detectable(10) from S1 σ_r. C2: powerlaw and clustered Δ ≥ −δ_d and no collapse-guard fail) → `sense_on_travel` = 1 fixed in every S2 `qmap` config, and `idea_block_tour.json` and `idea_search_mode.json` are re-issued to name it. FAIL → 0 and step 2 opens. Post hoc on SMK, labelled so | Mission, M4 → S1 → G2 | DistCap 3 m first (binds on 13 of 195 random queries), T7 as an S2 factor (about 3,430 runs, over the cap), T7 as one extra config (the other configs still pay the travel cost), recording travel points (pushes targets outward), 10 seeds on every distribution (D-046 rejected it for powerlaw and clustered) | system-architect draft, Fable logs (owner-delegated) | `results/reviews/SMK_diagnosis.md` §3.1, §3.3, §3.4, §5.4 | none |
| D-055 (log only if step 2 opens) | | Recover step 2: build DistCap (D-034 item 1 form) at 1.5 m. Same screen form, arm `qmap-cap`, checks vs `cpfa`. PASS → `dist_cap` 1.5 m fixed in every config | M4 → S1 → G2 | 3 m (binds on 13 of 195), no cap (no harm limit) | system-architect draft, Fable logs | `results/reviews/SMK_diagnosis.md` §5.5 | D-029 (in part: `dist_cap` level and trigger route), D-034 (in part: item 1 build condition) |
| D-056 (log only if step 3 opens) | | Recover step 3: `q_rand` 0.5, own random category, map vs wall point inside the random branch. Same screen form, arm `qmap-qr`. PASS → fixed in every config | M4 → S1 → G2 | reuse `q_map` (cannot act on random, §3.6) | system-architect draft, Fable logs | `results/reviews/SMK_diagnosis.md` §5.6 | none |

## 7. Open items for the main session

1. Scripted pass (saved outputs only, allowed locally under `OMP_NUM_THREADS=1 timeout 300`). Inputs: the 3 SMK runs and the 3 S1 `cpfa` s1001 runs. Outputs:
   - per robot: Leg 1 and Leg 2 times, Leg 2 pickup distance from the nest (replaces Tables 3 and 4)
   - Figure 2 bins, with both robot-to-target and nest-to-target distance
   - Table 1 recomputed from `runs.csv`
2. product-manager: turn step 1 into `[ ]` rows (recover step 3), including `prereg/SMK_screen.json`. The S2 pre-registration waits for the step 1 verdict.
