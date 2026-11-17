# T7 screen: root-cause memo (fail memo)

- Author role: data-analyst. Date: 2026-11-17. Post hoc, no verdict, no criterion changed.
- Verdict read: `results/real/T7/T7_verdict.json`, state FAIL, D-061. Failed: C1 on random, C2 on powerlaw.
- Required by `prereg/T7_screen.json` `fail_meaning.memo` and the repo-root `CLAUDE.md` (2026-11-11).
- Hand arithmetic: no shell was used. Hand sums come from the `runs.csv` rows of set T7 and from `T7_verdict.json`.
- Grep counts come from `runs/T7/*/queries.csv`.
- Script: `results/real/T7/root_cause_numbers.py` writes `root_cause_numbers.json`. That file wins on any difference.
- Cells marked "pending" name the JSON key that fills them. No mechanism below rests on a pending cell.

## 0. Result

**C1 failed on random: `qmap-t7` minus `qmap-ref` is −5.2 items, line +7.77. Out-leg sensing fires, but trips do not get shorter.**

**C2 failed on powerlaw: `qmap-t7` minus `cpfa` is −42.2, line −23.97. About 85 % of it is the random-type trip cost on healthy layouts.**

**Clustered passed C2 (+14.6) only because `cpfa` collapses (a pheromone run) on 8 seeds where `qmap-t7` does not.**

**Steps 2 and 3 build on `qmap-ref` (T7 off). On random, a linear mix leaves about −27 (q_rand 0.5) and at worst −20 (cap). The allowance is 5.55 (inference).**

```
Figure 1. One trip on random, 10 seeds per arm (evidence: runs.csv set T7, hand sums)

            booked s per trip          items per trip   trips per run   collected
 cpfa     ██████████████ 65.6 s          0.821            256.8           210.9
 qmap-ref ███████████████████ 89.4 s     0.843            185.1           156.1
 qmap-t7  ████████████████████ 91.3 s    0.837            180.2           150.9
                                         ^ same yield per trip: the loss is trip length
```

- Caption: Figure 1 shows that every arm brings back about 0.83 items per trip. Why: so the score gap is the trip duration, not the find rate.

## 1. Why, and the data

Why: the owner rule asks for a root cause for each fail, read from saved outputs. Step 2 opens next, so its design needs these readings.

| File | What it gives | Kind |
| --- | --- | --- |
| `results/real/T7/T7_verdict.json` | contrasts, lines, per-seed `collected`, collapse flags, `travel_search`, `post_hoc_rca` | real, 210 runs |
| `results/real/runs.csv`, set T7 | `n_departures`, `travel_s`, `search_s`, `collision_s`, `n_giveup`, `share_pheromone`, minute 4 and 8 counts | real, 210 rows |
| `runs/T7/*/queries.csv` | one row per nest decision: branch, target, `dist_m`, `reached` | real, 210 folders |
| `runs/T7/*/points.csv` | pickup times and positions | real |
| `runs/T7/*/manifest.json` | `params.n_travel_pickups` | real |
| `src/source/CPFA/CPFA_controller.cpp`, `CPFA_controller_informed.cpp` | branch order, time booking, out-leg scan | code, read only |
| `results/reviews/SMK_diagnosis.md`, `results/real/S1/headroom_memo.md` | earlier diagnosis, pheromone regime | memos |

- Seeds: random 1001 to 1010, powerlaw and clustered 1001 to 1030. These are tuning seeds (D-022). No improvement is claimed.
- `QMap` is 0 in all qmap arms (`prereg/T7_screen.json` `table_6_start_values_from_build_defaults`). So the vendor pheromone branch runs before the map (`CPFA_controller.cpp:583-617`).

## 2. Question 1: random. Where does the time go?

### 2.1 Trip budget (evidence)

| Reading, random, 10 seeds | `cpfa` | `qmap-ref` | `qmap-t7` |
| --- | --- | --- | --- |
| collected, mean per run | 210.9 | 156.1 | 150.9 |
| trips per run (`n_departures` + 24) | 256.8 | 185.1 | 180.2 |
| items per trip | 0.821 | 0.843 | 0.837 |
| booked s per trip (`travel_s` + `search_s`) | 65.6 | 89.4 | 91.3 |
| `travel_s` per trip | 29.1 | 71.0 | 73.8 |
| `search_s` per trip | 36.5 | 18.3 | 17.6 |
| booked s per item | 79.8 | 106.0 | 109.1 |
| out-leg finds per run (`n_travel_pickups`) | 0 | 0 | 65.4 |
| out-leg finds, share of trips | 0 | 0 | 36 % (654 of 1,802) |
| `n_giveup`, mean | 22.6 | 5.3 | 5.5 |
| collected in min 0-4, 4-8, 8-12 | 70.8, 71.5, 68.6 | 55.4, 52.4, 48.3 | 54.4, 45.4, 51.1 |

Table 1. Trip budget per arm. Why: it splits the score into trips and yield per trip.

Source: `results/real/runs.csv` (set T7, random rows), `T7_verdict.json` `report_only.travel_search` and `report_only.n_travel_pickups`. Per-trip values are hand sums. Script key: `trip_table`.

How to read it:

- Yield per trip is flat: 0.82 to 0.84. So the whole −60 against `cpfa` is trip duration.
- A map trip is about 24 s longer than a `cpfa` trip (89.4 vs 65.6 s).
- T7 makes 36 % of trips end in an out-leg find. Yet booked time per trip rises by 1.9 s, and trips fall by 4.9 per run.
- So T7 swaps a find at the target for a find on the path. It does not shorten the cycle.
- "Travel doubles, search halves" is partly a relabel. The map arm books the outward drive as travel. The `cpfa` arm books most of it as search after the switch.
- The loss to `qmap-ref` sits in minutes 4 to 8 (−7.0). Source: `post_hoc_rca.per_distribution.random.4_phase_gain_t7_minus_ref`.
- `post_hoc_rca` reports Pearson 0.82 between out-leg finds and the gain over ref. It is mechanical: finds are a near-constant 43 % of `qmap-t7` items, so the count follows the score. Do not read it as "finds help". The share-based value is pending (`travel_pickup_share_corr`).

### 2.2 Out-leg finds: where and how fast (evidence on 8 hand traces, seed 1001)

| Robot | Query t (s) | Target from nest (m) | Pickup t (s) | Pickup from nest (m) | Pickup / target radius | Query to pickup (s) |
| --- | --- | --- | --- | --- | --- | --- |
| F21 | 151.1 | 3.17 | 164.0 | 2.06 | 0.65 | 12.9 |
| F23 | 197.0 | 2.33 | 212.0 | 1.70 | 0.73 | 15.0 |
| F15 | 145.2 | 1.77 | 168.5 | 0.72 | 0.40 | 23.3 |
| F13 | 132.7 | 2.58 | 164.0 | 2.59 | 1.00 | 31.3 |
| F24 | 128.0 | 2.88 | 171.5 | 1.70 | 0.59 | 43.5 |
| F00 | 169.0 | 1.30 | 230.0 | 1.23 | 0.94 | 61.0 |
| F12 | 161.7 | 1.96 | 247.5 | 1.29 | 0.66 | 85.8 |
| F34 | 150.5 | 2.83 | 270.5 | 1.05 | 0.37 | 120.0 |

Table 2. Eight out-leg finds, `qmap-t7` random s1001. Why: it shows how far along the path the find happens, and how long it took.

Source: `runs/T7/20261117-034037_qmap-t7_random_s1001/queries.csv` (rows with `reached` 0 and a later row of the same robot) and `points.csv` (`pickup` rows). Script keys: `outleg_geometry`, `legs`, `leg_fits` (all 70 `qmap-t7` runs, pending).

- Median pickup / target radius: about 0.65. Finds happen two thirds of the way out (8 samples).
- Query to pickup: 13 to 120 s for 0.7 to 2.6 m from the nest. Nominal speed is 0.16 m/s (`run.argos` `RobotForwardSpeed` 16).
- So legs are slow and vary a lot. A large fixed part per leg is likely (inference). `outleg_geometry.*.leg1_vs_r_pick_outleg_find` and `leg_fits.*.leg2_vs_r_pick_all_finds` test it (pending).

### 2.3 Why sensing on the out-leg does not recover the loss

| # | Candidate | Status | Basis |
| --- | --- | --- | --- |
| 1 | The out-leg is too short to sense food | rejected | 36 % of trips end in an out-leg find. Finds are 43 % of items (`post_hoc_rca...2_travel_pickup_share_of_items_t7` 0.433) |
| 2 | A find substitutes for the target find, it does not add one | evidence | items per trip 0.843 vs 0.837 (Table 1) |
| 3 | The find comes late on the leg, so little out-leg time is saved | evidence on 8 traces, inference for all | Table 2, median ratio about 0.65 |
| 4 | Leg time has a large fixed part (leaving and entering the nest) | inference | Table 2: 13 to 120 s for similar distances. Test: `leg_fits` intercepts |
| 5 | Trips that reach the target now search longer | inference | search per non-find trip about (31,651 − 654 · 5) / 1,148 ≈ 24.7 s vs 18.3 s in ref. The 5 s survey per find is the SMK estimate |
| 6 | Map targets sit on ground already swept by out-legs | inference | Out-leg path points are not recorded as visits (D-054, `CPFA_controller_informed.cpp:138-155`). The map still sees that ground as fresh. Test: `swept_targets`. Near targets are swept more often, so read the swept minus not-swept gap in arrived leg 1 for t7, minus the same gap for ref (the blind control), and check `dist_m_mean` per cell |
| 7 | More crowding | weak evidence | `collision_s` t7 − ref +249 s per seed (`post_hoc_rca...3_paired_mean_t7_minus_ref`). The column overlaps travel and search, so it cannot be added to them |

Table 3. Candidate causes for C1. Why: it marks which causes the saved data show and which are inference.

Source: `T7_verdict.json` `post_hoc_rca.per_distribution.random`, `runs.csv`, code lines named.

- Root cause (evidence): a map trip is about 24 s longer than a `cpfa` trip at the same yield. T7 does not shorten it.
- Mechanism for "does not shorten" (inference, ranked): rows 3, 4, 5 and 6. The script tests 4 and 6.
- Target distance over time: SMK s1001 gave a mean `dist_m` of 1.83 m and a 1 min reservation wave near 3 m (`SMK_diagnosis.md` §3.2). All seeds per time bin: `distance_over_time` (pending).

## 3. Question 2: powerlaw. Why is `qmap-t7` still 42 below `cpfa`?

| Seeds by collapse flag (`collected` < X_d 122.95) | n | mean `qmap-t7` − `cpfa` | contribution to −42.2 |
| --- | --- | --- | --- |
| neither arm flagged | 24 | −44.7 | −35.7 |
| only `cpfa` flagged (s1018, s1020) | 2 | +106.0 | +7.1 |
| both flagged (s1002) | 1 | +53.0 | +1.8 |
| only `qmap-t7` flagged (s1007, s1024, s1030) | 3 | −153.0 | −15.3 |
| all | 30 | −42.2 | −42.2 |

Table 4. Powerlaw shortfall split by collapse flag. Why: it separates the trip cost from the pheromone collapses.

Source: `T7_verdict.json` `per_seed` (`collected_cpfa`, `collected_qmap-t7`) and `verdict.C3.per_distribution.powerlaw.flagged_seeds`. Hand sums. Script key: `regimes.powerlaw.by_collapse_flag_t7_vs_cpfa`.

| Arm | runs with any `pheromone` row (of 30) | flagged runs | flagged runs with no `pheromone` row |
| --- | --- | --- | --- |
| `cpfa` | 5 | 3 | 0 |
| `qmap-ref` | 13 | 10 | 1 (s1003, 122 items, at the line) |
| `qmap-t7` | 4 | 4 | 0 |

Table 5. Pheromone use against collapse, powerlaw. Why: it tests whether collapse is pheromone capture in every arm.

Source: Grep count of `,pheromone,` rows in `runs/T7/*_powerlaw_*/queries.csv`, `T7_verdict.json` `flagged_seeds`. Script key: `regimes.powerlaw.pheromone_vs_flag`.

How to read it:

- Healthy layouts carry most of the loss: −44.7 per seed on 24 seeds (evidence).
- Its cause is likely the random trip cost again (random: −60.0). This is inference.
  - Pooled powerlaw `travel_s` per item: `cpfa` 37.0, `qmap-t7` 82.4. `search_s` per item: 47.7 and 27.0 (`report_only.travel_search`). Same shape as random, but the pool includes collapse runs.
  - Healthy-seed trip table: `trip_table_unflagged_seeds` (pending).
- `qmap-t7` collapses on 3 seeds where `cpfa` does not. That costs 15.3 of the 42.2.
- Counterfactual arithmetic only: without those 3 seeds the mean would be (−1,266 + 459) / 30 = −26.9. That is still below −23.97.
- The suggested cause, "the map pulls robots away from patches that `cpfa` exploits", conflicts with the data:
  - On the 5 seeds where `cpfa` follows pheromone, `qmap-t7` − `cpfa` is +52.4 (`post_hoc_rca...5_by_cpfa_regime.cpfa_pheromone_used`).
  - Collapse goes with pheromone: 47 of 48 flagged runs over all arms have `pheromone` rows (Tables 5 and 7). That is evidence in one direction only.
  - The reverse does not hold: clustered `qmap-ref` has 22 pheromone runs but 14 flagged. That pheromone causes the collapse stays inference (`headroom_memo.md` §3.5).
  - With `QMap` 0, the pheromone branch runs before the map in the qmap arms too. So the map cannot pull a robot off an active pheromone.
- Site fidelity: almost never fires in `cpfa` (`headroom_memo.md` §3.3). Per arm share: `trip_table.*.share_fidelity_mean` (pending).

## 4. Question 3: clustered. Why is `qmap-t7` +14.6 over `cpfa`?

| Seeds by collapse flag (`collected` < X_d 86.04) | n | mean `qmap-t7` − `cpfa` | contribution to +14.6 |
| --- | --- | --- | --- |
| neither arm flagged | 17 | −7.1 | −4.0 |
| only `cpfa` flagged | 8 | +76.8 | +20.5 |
| both flagged | 4 | +7.3 | +1.0 |
| only `qmap-t7` flagged (s1006) | 1 | −85.0 | −2.8 |
| all | 30 | +14.6 | +14.6 |

Table 6. Clustered result split by collapse flag. Why: it shows where the positive delta comes from.

Source: `T7_verdict.json` `per_seed` and `verdict.C3.per_distribution.clustered.flagged_seeds`. Hand sums. Script key: `regimes.clustered.by_collapse_flag_t7_vs_cpfa`.

| Arm | runs with any `pheromone` row (of 30) | flagged runs | flagged runs with no `pheromone` row |
| --- | --- | --- | --- |
| `cpfa` | 15 | 12 | 0 |
| `qmap-ref` | 22 | 14 | 0 |
| `qmap-t7` | 6 | 5 | 0 |

Table 7. Pheromone use against collapse, clustered. Why: it shows that T7 lowers pheromone capture.

Source: Grep count of `,pheromone,` rows in `runs/T7/*_clustered_*/queries.csv`, `T7_verdict.json` `flagged_seeds`. Script key: `regimes.clustered.pheromone_vs_flag`.

How to read it:

- The +14.6 comes from 8 seeds where `cpfa` collapses and `qmap-t7` does not (+20.5).
- On healthy seeds `qmap-t7` is 7.1 per seed below `cpfa`. The JSON regime split agrees: −15.0 where `cpfa` uses no pheromone, +44.2 where it does.
- So the owner's candidate fits the data: fewer collapses. Each collapse run here follows pheromone (Table 7). That pheromone crowding causes it is inference (`headroom_memo.md` §3.4, §3.5).
- Same pattern against ref: `qmap-t7` − `qmap-ref` is +32.2. `collision_s` is −413 s per seed (`post_hoc_rca...clustered.3_paired_mean_t7_minus_ref`).
- Do not read this as a win. The interval is −0.8 to 30.2 and the seeds are tuning seeds.
- Why T7 follows pheromone less (powerlaw 4 vs 13 runs, clustered 6 vs 22): not collected. `ResourceDensity` is not logged.
  - Inference: an out-leg find takes the first item met on the path, likely at a patch edge. Local count k is lower there. P_lay rises steeply in k (`headroom_memo.md` Table 1).
  - Test: log k per pickup. That is a code change and a new run set.

## 5. Question 4: what the data say about steps 2 and 3

### 5.1 Step 2, DistCap 1.5 m: share of queries a cap would affect

| Distribution | `qmap-ref`: map rows with `dist_m` > 1.5 m | share | `qmap-t7`: map rows with `dist_m` > 1.5 m | share |
| --- | --- | --- | --- | --- |
| random | 1,181 of 1,851 | 63.8 % | 1,153 of 1,802 | 64.0 % |
| powerlaw | 2,900 of 4,569 | 63.5 % | 3,332 of 5,134 | 64.9 % |
| clustered | 1,802 of 3,145 | 57.3 % | 3,050 of 4,673 | 65.3 % |

Table 8. Queries beyond 1.5 m from the robot. Why: a query with no cell within the cap falls back to the vendor wall point.

Source: Grep counts on `runs/T7/*_qmap-{ref,t7}_<d>_*/queries.csv`. All `map` rows, including the t = 0.5 first departures. Script keys: `distance_over_time.*.share_dist_over_cap_nest_rows` and the per-bin shares (pending).

- The query returns the nearest available cell (`CPFA_controller_informed.cpp:78-119`). So `dist_m` > 1.5 means no cell lies within 1.5 m.
- So a 1.5 m cap sends about 57 to 64 % of map departures to the vendor path on the `qmap-ref` base (evidence for the static share).
- The share may grow with time as inner cells fill (inference). Per-bin shares: pending.
- So step 2 behaves like a q_rand of about 0.6, decided by distance instead of a coin.

### 5.2 Steps 2 and 3 against their lines (inference)

| Distribution | `qmap-ref` − `cpfa` (evidence) | linear mix, q_rand 0.5 | linear mix, cap 1.5 m (share from Table 8) | allowance (−line) | vendor share needed |
| --- | --- | --- | --- | --- | --- |
| random | −54.8 | −27.4 | −19.8 | 5.55 | about 0.90 |
| powerlaw | −55.1 | −27.6 | −20.1 | 23.97 | about 0.57 |
| clustered | −17.6 | −8.8 | −7.5 | 23.42 | 0 |

Table 9. Linear-mix projection. Why: it shows how far a mix must go before the random guard can pass.

Source: `T7_contrasts.csv` (`R_ref_vs_cpfa`), `T7_verdict.json` `lines`. Allowance random = 2 · 6.208 · √(2/10) = 5.55. Script key: `step_projections` (pending).

- Label: inference. It assumes each departure costs its arm's mean trip time, with no interaction.
- q_rand 0.5 on random: about −27, far from −5.55. The coin does not pick trips by length, so the mean trip cost applies.
- Cap 1.5 m: the −19.8 is a pessimistic bound, not a central estimate. The cap removes the longest map trips. The trips it keeps are cheaper than the arm mean.
  - The reading that bounds it: `leg_fits.qmap-ref|<d>.leg1_by_dist_bin_arrived` (pending). Short-trip leg times near the `cpfa` trip time would move the cap case toward the line.
- A pure mix needs about 90 % vendor departures on random. That is mostly `cpfa`.
- Mixing may do better than linear if vendor trips search the inner ring while map trips cover far ground. It may do worse if both crowd the nest. No saved run tests either.
- Collapse guard on the step base (post hoc, C3 form applied to `qmap-ref`, no verdict):
  - powerlaw: b = 8, c = 1, p = 10 / 512 = 0.020. Below 0.05.
  - clustered: b = 8, c = 6, p ≈ 0.40.
  - Steps 2 and 3 keep T7 off (`fail_meaning.action`). Neither step touches the pheromone branch. So the base keeps the collapse rate that T7 had lowered (inference).
  - Script key: `regimes.<d>.posthoc_C3_form_ref_vs_cpfa`.

### 5.3 Options for the step 2 criteria file (trade-offs only, the pick is not this memo's)

| Option | Gain | Cost |
| --- | --- | --- |
| A. Step 2 as written: `qmap-ref` plus cap 1.5 m | follows D-055 and `fail_meaning.action` | random projection −19.8. Powerlaw collapse guard at risk (p 0.020 on the base) |
| B. Cap on top of T7 (`qmap-t7` plus cap) | keeps the lower collapse rate | conflicts with `fail_meaning.action` ("sense_on_travel stays 0"). Not a team option: an owner-level line change. Random is still near −20 (inference) |
| C. Pre-register the vendor share as the tested quantity (cap level or q_rand near 0.9) | aims at the random allowance directly | 0.9 is derived post hoc from this screen. At that level the arm is mostly `cpfa`, so the mission gain shrinks |

## 6. Claim register

| # | Claim | Status |
| --- | --- | --- |
| 1 | Items per trip are equal across arms on random (0.82 to 0.84) | evidence (runs.csv, hand sums) |
| 2 | The random loss is trip duration: about 24 s more per map trip | evidence |
| 3 | T7 sensing fires: 36 % of trips, 43 % of items | evidence |
| 4 | T7 does not shorten trips: booked s per trip 91.3 vs 89.4 | evidence |
| 5 | Finds come about two thirds of the way out | evidence on 8 traces. All runs pending |
| 6 | Arrived trips search longer under T7 | inference (assumes 5 s survey) |
| 7 | Map targets sit on swept, unrecorded ground | inference. Test pending (`swept_targets`) |
| 8 | Powerlaw loss is mostly the healthy-layout trip cost (−35.7 of −42.2) | evidence (hand sums) |
| 9 | "Map pulls robots off pheromone patches" | contradicted (QMap 0 order, +52.4 on cpfa-pheromone seeds) |
| 10 | Flagged runs follow pheromone in all arms (47 of 48) | evidence (Grep, flagged seeds). Causal link: inference |
| 11 | T7 lowers pheromone capture (powerlaw 4 vs 13, clustered 6 vs 22 runs) | evidence. Cause not collected |
| 12 | Clustered +14.6 comes from `cpfa` collapses on 8 seeds | evidence |
| 13 | A 1.5 m cap reroutes about 57 to 64 % of map departures | evidence for the static share |
| 14 | q_rand 0.5 stays near −27 on random. Cap 1.5 m: −20 is a pessimistic bound | inference (linear mix) |

## 7. Script and open items

1. Main session runs, from `submodule_project/p2_assigned_informed_search/`:
   `unset VIRTUAL_ENV; OMP_NUM_THREADS=1 timeout 300 uv run python results/real/T7/root_cause_numbers.py`
2. Inputs are saved files only: `runs.csv`, `runs/T7/*/{queries,points}.csv`, manifests, `T7_verdict.json`. No model, no simulator.
3. Self-check: `selfcheck_outleg_finds_vs_manifest.mismatches` must be empty. The join must reproduce `n_travel_pickups` on every qmap run.
4. Then compare `trip_table` with Table 1, and `regimes` with Tables 4 to 7. Fix any differing cell.
5. Then fill the pending readings in one pass: claims 5 and 7, the distance-over-time bins, the leg-time fits, the cap shares by time and `trip_table_unflagged_seeds`. Until then the §2.3 mechanism and the §5 time trend are provisional.
6. `t7_verdict.py` needs no rerun. The script writes only `root_cause_numbers.json`.
