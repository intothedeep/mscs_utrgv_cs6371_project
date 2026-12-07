# Recover step 2 after the T7 FAIL: trip decomposition and the next screen batch

- Author role: system-architect. Date: 2026-11-17. Status: draft for Fable. No code, no run, no criterion changed.
- Milestone: M4 → S1 → G2. Recover approach 0 continues (`skills/recover` steps 1 and 2). Counters unchanged: `cycle 1/2; recovery 0/2`.
- Inputs: `results/real/T7/root_cause.md`, `results/real/T7/root_cause_numbers.json` (cited as `rcn`), `results/real/T7/T7_verdict.json` (cited as `verdict`), `results/reviews/SMK_diagnosis.md`, `results/real/S1/headroom_memo.md`, `DESIGN.md` §2 F4, §3, §6.3, Table 9, `prereg/T7_screen.json`, `DECISIONS.md` D-022, D-046, D-055, D-061.
- Numbers come from `rcn` and `verdict` keys, named beside each value. Arithmetic on them is shown, one step per line.
- Code citations: `ctrl.cpp` = `src/source/CPFA/CPFA_controller.cpp`, `inf.cpp` = `src/source/CPFA/CPFA_controller_informed.cpp`, `base.cpp` = `src/source/Base/BaseController.cpp`.

## 0. Mission block (excerpt of `PLAN.md` lines 9 to 26; Constraints condensed, `PLAN.md` is the truth)

> - Mission: Find ground no robot has searched, so the swarm collects more in 12 minutes. Keep server cost small as swarms and arenas grow. (Fable, owner-delegated, 2026-11-12, D-003)
> - Vision: One page shows 3-distribution box plots with % improvement over original CPFA and its interval. A query-cost vs arena-size chart sits beside the student grid. Each failure has a cause. (Fable, owner-delegated, 2026-11-12, D-004)
> - Constraints: local runs one core, `timeout`, sequential, main session only (D-002). Vendor code never edited (D-001). Switch off gives runs identical to the vendor build. Criteria are pre-registered before the run and never change after a run.
> - G2: By 2026-11-27, 300 evaluation runs done. Measure: runs passing checks out of 300, plus a per-distribution improvement table. (D-005)
> - G3: By 2026-11-27, a committed `verdict.json`, plus a root-cause memo for each distribution with no confirmed improvement. (D-005)
> - S1 → G1, G2, G3: option B, region quadtree with availability summaries and reservation. Option A stays as fallback (D-010). Listed alternatives: A, C.
> - M4 → S1 → G2: S2 tuning (1,750 runs, or 1,820 with T6, D-046), freeze, S3 pre-registration committed, by 2026-11-23. cycle 1/2; recovery 0/2
>   - Kill R10: M3 not done by 2026-11-22 → S2 skipped, start values frozen, D-row.

## 1. Result

**A map trip is not slow because the target is far. It carries a fixed cost of about 21 s before the find, at every target distance. The return is also about 8 s slower at equal distance.**

**DistCap 1.5 m and q_rand 0.5 cannot reach the random allowance. Short map trips are not cheaper, so both only mix in vendor trips. Both are dropped.**

**One candidate can plausibly pass: a vendor switch-to-search test on the map out-leg (`qmap-sw`). It passes by becoming almost `cpfa`. A second arm (`qmap-sw1`) keeps the map steering for the first metre-plus and tests whether steering adds value. A third arm (`qmap-arr`) loosens the 0.05 m arrival test. Its share of the cost cannot be read from saved data, so the batch measures it.**

**Batch: 5 arms × 70 seeds = 350 runs, plus S0v2 30 runs. About 38 min at 6 s per run. No stop now. If every tactic arm fails C1 against `cpfa`, K1 fires (same failure signature twice). §6 holds the stop report draft.**

**New code finding: T7 does not stop the robot at an out-leg find. The pending outward drive runs on (code inference, consistent with the T7 return-leg fit). The T7 verdict stands. Re-admitting a fixed T7 is an owner question (§6.4).**

```
Figure 1. One find trip on random, mean of all find trips, 10 seeds per arm
(rcn legs.<arm>|random; leg1 = nest decision -> pickup, leg2 = pickup -> next nest decision)

            leg1: out + search                 leg2: survey + return        pickup radius
 cpfa       ███████████████████  38.6 s        ██████████████████  35.9 s     2.81 m
 qmap-ref   ██████████████████████████████ 59.3 s  ██████████████████████ 44.9 s   2.93 m
                                 └─ +20.7 s ─┘                    └ +9.0 s ┘
 leg1 of qmap-ref by target distance (robot -> target), rcn leg_fits.qmap-ref|random.leg1_by_dist_bin_arrived:
   0-0.5 m 58.6 | 0.5-1 67.4 | 1-1.5 55.7 | 1.5-2 55.8 | 2-2.5 61.4 | 2.5-3 59.0 | >3 m 59.9 s
   flat: a 0.3 m target costs as much as a 3 m target
```

- Caption: Figure 1 splits a find trip at the pickup. Why: it shows which half of the trip a fix must shorten, and that distance is not the driver.

## 2. Question 1: why is a map trip about 24 s longer on random?

### 2.1 Data used

| File | What it gives | Kind |
| --- | --- | --- |
| `rcn` `trip_table` | booked s per trip, items per trip, `n_giveup`, collision s per trip | real, set T7, 210 runs |
| `rcn` `legs`, `leg_fits` | leg1 and leg2 per find trip, by branch, fits against distance | real, from `queries.csv` and `points.csv` |
| `rcn` `distance_over_time` | target radius and pickup radius per time bin | real |
| `rcn` `swept_targets`, `outleg_geometry` | targets on ground an out-leg passed, out-leg find geometry | real |
| `ctrl.cpp`, `inf.cpp`, `base.cpp` | switch test, arrival test, motion stack | code, read only |

- Tuning seeds only: random 1001 to 1010 (D-022, D-046). No improvement is claimed.
- `rcn` is the scripted pass named in `root_cause.md` §7. It fills the pending cells there and wins over hand values.

### 2.2 The decomposition

| Reading, random | `cpfa` | `qmap-ref` | Difference | Key |
| --- | --- | --- | --- | --- |
| booked s per trip, all trips | 65.57 | 89.37 | +23.80 | `trip_table.<arm>\|random.booked_s_per_trip` |
| items per trip | 0.821 | 0.843 | same | `trip_table...items_per_trip` |
| leg1, find trips | 38.62 | 59.30 | +20.69 | `legs.cpfa\|random.random`, `legs.qmap-ref\|random.arrived` |
| leg2, find trips | 35.90 | 44.91 | +9.01 | same keys |
| pickup radius from nest | 2.81 m | 2.93 m | +0.12 m | `r_pick_mean_m` |
| leg2 fit at 2.9 m pickup radius | 36.53 | 44.91 | +8.38 | `leg_fits.<arm>\|random.leg2_vs_r_pick_all_finds` |
| leg1 slope against target distance | (no target) | −0.56 s/m | flat | `leg_fits.qmap-ref\|random.leg1_vs_dist_m_arrived` |
| give-ups per trip | 22.6 / 256.8 = 8.8 % | 5.3 / 185.1 = 2.9 % | fewer | `n_giveup_mean`, `trips_mean` |
| collision s per trip (overlaps other columns) | 4.38 | 8.67 | +4.28 | `collision_s_per_trip_overlaps_other_columns` |

Table 1. Trip decomposition on random. Why: it places the extra time on a leg.

Leg2 fit arithmetic (pickup radius 2.9 m):

- `cpfa`: 22.01 + 5.008 · 2.9 = 36.53 s
- `qmap-ref`: 27.20 + 6.109 · 2.9 = 44.91 s

How to read it:

- Out-leg plus search (leg1): +20.7 s per find trip. It does not grow with target distance (Figure 1 bins, slope −0.56 s/m). So it is a fixed cost per map trip, not a distance cost (evidence).
- Return (leg2): +8.4 s at the same pickup radius. The return code is the vendor code in both arms (`ctrl.cpp:532-649`). So the extra time comes from the environment, not the controller. Collision time per trip doubles. Crowding is the likely cause (inference, the column overlaps travel and search).
- Give-ups: rarer in the map arm (2.9 % vs 8.8 % of trips). Search at the target ends at a find, not at a give-up (`SMK_diagnosis.md` §3.5). Give-up is not the driver (evidence).
- Yield per trip is equal. So the whole −54.8 (`verdict` `R_ref_vs_cpfa` random) is trip time.

### 2.3 Out-leg against the vendor departure

```
Figure 2. Departure, vendor vs map (code: ctrl.cpp:283-308, inf.cpp:122-131; times are inference)

 cpfa:  nest ─drive to wall point─┬ 5 s tick: p 0.723 switch ─> Stop(), SEARCHING walk, senses food
                                  └ mean 2.5 + 5 · 0.277 / 0.723 = 4.4 s of blind drive
 map:   nest ─drive to cell centre, no switch test, no sensing─> |d| < 0.05 m ─> Stop(), SEARCHING walk
                                  arrival needs 0.05 m (TargetDistanceTolerance, run.argos)

 where food is found vs where the map sends robots (rcn distance_over_time, random, nest-centred):
   time bin            60-240 s   240-480 s   480-720 s
   qmap-ref target r     1.82        2.00        2.19 m    <- stays near 2 m
   qmap-ref pickup r     3.00        2.82        3.01 m
   cpfa pickup r         2.44        2.85        3.16 m    <- the harvested disk grows outward
```

- Caption: Figure 2 shows that `cpfa` searches about 4 s after leaving, while a map robot drives blind to a cell inside the disk that is already harvested. Why: it explains a fixed cost that does not follow distance.

Readings:

- The map target stays near 2 m (dispatch fact, confirmed above). Pickups land about 0.8 to 1.0 m beyond it. Median pickup-to-target distance on arrived trips: 0.98 m (`outleg_geometry.qmap-ref|random.pick_to_target_m_arrived_median`).
- The `cpfa` pickup radius grows from 2.44 to 3.16 m. Food near the nest thins out over the run. The nearest unvisited cell lies inside that thinned disk (inference).
- So a map robot pays a blind drive plus an exact arrival, then walks out of the thinned disk to find food. A `cpfa` robot walks the same ground while sensing (inference).
- Swept targets do not explain it on `qmap-ref`: leg1 60.4 s swept vs 57.9 s not swept (`swept_targets.qmap-ref|random`). Without out-leg sensing, an out-leg removes no food.

### 2.4 What the saved data cannot split

- `queries.csv` has no arrival time. So leg1 cannot be split into "drive and arrive" and "walk after arrival".
- Booked search per trip (18.3 s) sits oddly beside a 0.98 m median pickup-to-target distance. A vendor walk step is 0.08 m. The booking may place part of the walk in travel, or the walk may move faster than a step model suggests. Not resolved. No mechanism below rests on this split.
- Two report-only counters close it without any file-contract change: `n_map_arrivals` and `map_outleg_ticks_sum` (ticks from the map query to arrival, arrived trips only). They go in the metrics line and manifest `params`, as D-056 did for `n_travel_pickups`. No `runs.csv` or `queries.csv` column.
- Mean drive-and-arrive time per arrived trip = `map_outleg_ticks_sum` / `n_map_arrivals` / ticks per second. Leg1 minus that is the walk after arrival. The batch logs both counters in every `qmap` arm.

### 2.5 T7: why out-leg sensing did not shorten trips (code finding)

| Item | Content |
| --- | --- |
| Code | `SenseFoodOnTravel()` (`inf.cpp:138-155`) calls `SetHoldingFood()`, which sets `SURVEYING`. Neither calls `Stop()` |
| Motion | `Move()` runs a `FORWARD` until `TicksToWaitWhileMoving` reaches 0 (`base.cpp:409-416`). A new target is taken only at `STOP` (`base.cpp:161`) |
| So | after an out-leg find, the robot keeps driving toward the old map target, then surveys, then returns (code inference) |
| Vendor contrast | the vendor switch block calls `Stop()` (`ctrl.cpp:293`). `StartUninformedSearch()` too (`inf.cpp:160`) |
| Evidence that fits | `qmap-t7` out-leg finds: pickup radius 1.78 m, target 2.39 m from the robot, leg2 51.6 s (`legs.qmap-t7\|random.outleg_find`) |
| | `qmap-ref` leg2 fit at 1.78 m: 27.20 + 6.109 · 1.78 = 38.07 s. So T7 out-leg finds return 13.5 s slower |
| | `qmap-t7` leg2 fit: intercept 45.6 s, slope 1.79 s/m (`leg_fits.qmap-t7\|random`). Return time hardly depends on where the item was found |
| Status | code inference, consistent with three saved readings. Not a trace |
| Consequence | the T7 verdict stands (Constraints). `fail_meaning.action` keeps `sense_on_travel` 0. A fixed T7 is a new tactic that the recover carve-out does not let the team open (§6.4) |
| Design rule taken | any new out-leg change below calls `Stop()` first, as the vendor block does |

## 3. Candidates (mechanism level)

### 3.1 The line every candidate must clear

- Random allowance: 5.553 items (`rcn` `step_projections.allowance_items.random`).
- Share of the `cpfa` mean: 5.553 / 210.9 = 2.6 %.
- At equal yield per trip, a map-arm trip must cost at most 65.57 · 1.026 = 67.3 s booked (inference). Today: 89.37 s.
- Powerlaw and clustered also need Δ ≥ −δ_d and the collapse guard (D-047). The T7-off base fails that guard post hoc on powerlaw (p 0.0195, `rcn` `regimes.powerlaw.posthoc_C3_form_ref_vs_cpfa`). So a random pass alone is not enough.

### 3.2 Screened and dropped

| Candidate | Verdict | Why (saved reading) | Code |
| --- | --- | --- | --- |
| DistCap 1.5 m (D-055 step 2) | dropped | Map trips to near targets are not cheaper (Figure 1 bins). So the cap only swaps about 68 % of departures for vendor trips (`distance_over_time.qmap-ref\|random.share_dist_over_cap_nest_rows` 0.683). Projection −17.3 against −5.55 (`step_projections.random.proj_cap_1.5`). The memo hoped the kept short trips were cheaper. The bins say no | yes |
| q_rand 0.5 (D-055 step 3) | dropped | Projection −27.4 (`step_projections.random.proj_q_rand_0.5`). Passing needs a vendor share of 0.90 (`s_needed_for_allowance`), which is `cpfa` with a map label | yes |
| Smaller `r_res` | dropped | R13 never fired (0 `fallback_random` rows, `SMK_diagnosis.md` §4). Reservation is not the bottleneck. It does not touch the fixed cost | no (attribute) |
| Map only within X m | dropped | Same mechanism as DistCap. Same flat bins | yes |
| Looser arrival test | kept as the third arm (§3.4) | Its share of leg1 cannot be read (§2.4). It is not predictable either way. It costs 70 runs and about 3 lines of code. A batch FAIL ends the approach, so an untested cheap arm would be lost | yes |
| Frontier-block query (nearest available 2 × 2 block, quadtree-native) | dropped | Aims at the thinned disk (Figure 2). But it changes `visit_map` A and B and reruns the G1 equivalence bench. No saved reading predicts a pass: leg1 is flat in distance, so a farther target saves nothing unless the walk after arrival shrinks, and that part is not measured yet (§2.4). Revisit after the counters exist | yes, `visit_map` |
| T7 with `Stop()` | not a team option | `fail_meaning` closed T7 (§2.5, §6.4) | yes |

- Linear mixes are inference (no interaction term). The flat bins remove the one reason to read the cap projection as pessimistic.

### 3.3 Kept: vendor switch test on the map out-leg (one mechanism, two levels)

```
Figure 3. qmap-sw and qmap-sw1 (one attribute pair, one code path)

 nest decision ─ map query (unchanged) ─ reserve (unchanged) ─ drive toward cell
     │
     ├─ qmap-sw : from the start, at each 5 s tick, p 0.723 ─> Stop(); SEARCHING walk; row reached = 0
     ├─ qmap-sw1: same test, but only when |robot - target| <= 1.0 m
     └─ no switch before arrival ─> as today (arrive within 0.05 m, walk)
```

- Caption: Figure 3 shows the only change: the vendor switch test also runs on a map out-leg. Why: `cpfa` starts searching about 4 s after leaving. The map arm never does.

| Item | `qmap-sw` | `qmap-sw1` |
| --- | --- | --- |
| Tactic (inside option B) | the map picks the heading, the vendor picks when to search | the map steers the robot to within 1.0 m of the cell, then the vendor test runs |
| Attributes (fixed, `params.cpfa_attributes`) | `SwitchOnTravel` 1 | `SwitchOnTravel` 1, `SwitchWithin` 1.0 |
| Switch action | `Stop()`, close the travel interval, vendor walk start, `isMapTarget` false, query row resolves `reached` = 0 | same |
| Random draws | none new. The test reads the `randomNumber` that `Departing()` already draws every tick (`ctrl.cpp:272`). The walk start draw is the vendor one | same |
| Why not T7 renamed | T7 keeps driving and only senses. This ends the drive and starts the vendor search state, as the vendor does. `SenseOnTravel` stays 0 | same |
| Expected switch before a 1.9 m target | a 1.9 m drive at 0.16 m/s takes about 12 s plus a turn. P(no switch in 2 ticks) = 0.277² = 7.7 %. In 3 ticks: 2.1 %. So most trips switch early (inference) | the first ~0.9 m stays blind (arrived `dist_m_mean` 1.91 − 1.0) |
| Mechanism expected | trip becomes `cpfa`-like. Leg1 fixed cost and the ring crowding should fall toward `cpfa` | tests whether steering past the thinned disk is worth a short blind drive |
| Chance at the random allowance | plausible. It passes by converging to `cpfa`, not by beating it | unknown. No saved reading gives the cost of the blind metre (leg1 is flat in distance) |
| Mission value | small: the map only sets a heading, and records visits | larger: the map chooses the region |
| Expected on clustered | near `cpfa`, including its collapse rate. The T7 clustered gain came from out-leg finds at patch edges (`root_cause.md` §4). This arm does not reproduce it (inference) | between `cpfa` and `qmap-ref` |
| Code | about 15 lines C++ in `TravelToMapTarget()` and the attribute parse, a counter `n_switch_on_travel` in the metrics line and manifest `params` (D-056 path). Code version v6. Default 0 keeps v5 behaviour | same code |

- Side effect: a robot that switches leaves its reservation in place for `t_res` 60 s. Other targets move out by up to `r_res` meanwhile. Accepted. The reservation already spreads headings.
### 3.4 Kept: looser arrival test (`qmap-arr`)

| Item | Content |
| --- | --- |
| Tactic | a map out-leg ends when the robot is within `ArriveRadius` of the cell centre, then `StartUninformedSearch()` as today (it calls `Stop()`) |
| Today | 0.05 m (`TargetDistanceTolerance`, `run.argos`), checked on the half-second tick (`inf.cpp:124`) |
| Level | 0.224 m. Why: the vendor walk already treats a step target as reached at this distance (`ctrl.cpp:369`, √0.05). A robot inside it stands in or next to the 0.3125 m cell |
| Attribute | `ArriveRadius` 0.224, fixed. Default absent = 0.05 keeps v5 |
| Mechanism tested | the hunt for an exact point in a crowd at the end of the drive (inference, not shown) |
| Chance at the random allowance | unknown. The counters of §2.4 show what share of leg1 it removed |
| Code | about 3 lines in `TravelToMapTarget()` plus the attribute parse |

- S2 note, all tactic arms: T4 `search_mode`, T5 halo and T6 act at arrival. With `qmap-sw` few trips arrive, so those factors engage less (inference). The idea preregs need a re-issue that names the new attributes, as for T7.

## 4. The batch (one combined screen, D-022)

| Item | Content |
| --- | --- |
| Set | `SW` (new `schema.SET_CELLS` entry, the D-057 (b) path). Criteria file `prereg/SW_screen.json`, committed with its arm-params files before planning |
| Arms | `cpfa` (shared control), `qmap-ref` (start config, T7 off), `qmap-sw`, `qmap-sw1`, `qmap-arr`. Names pass `ABLATION_ARM_PREFIX` `qmap-` |
| Arm params | `prereg/params_qmap_sw.json` = `{"SwitchOnTravel": 1}`. `prereg/params_qmap_sw1.json` = `{"SwitchOnTravel": 1, "SwitchWithin": 1.0}`. `prereg/params_qmap_arr.json` = `{"ArriveRadius": 0.224}`. `qmap-ref` and `cpfa` get none (T7 screen form) |
| Seeds | D-046 tuning allocation: random 1001 to 1010, powerlaw and clustered 1001 to 1030. 70 per arm |
| Runs | 5 × 70 = 350. Wall time 350 · 6 s = 2,100 s = 35 min. Plus S0v2 on the v6 commit: 30 runs, about 3 min. Total 380 runs, about 38 min |
| Counters (report-only, manifest `params`, D-056 path) | `n_switch_on_travel`, `n_map_arrivals`, `map_outleg_ticks_sum` in every `qmap` arm |
| Build | one v6 commit, `git_dirty` 0. Main session runs, one core, `timeout`, sequential (D-002) |
| Control check | `cpfa` equals S1 `collected` per (distribution, seed) where S1 has a valid run, else no_verdict (D-046, R2) |
| Reproduction, report-only | `qmap-ref` per seed beside T7 `qmap-ref`. Default attributes keep v5 behaviour, so equal values are expected. A difference is listed with the manifest keys that differ |
| σ, δ_d | from this set's own `cpfa` arm, ddof 1 (D-045). δ_d = 2 · σ_d · √(2 / N_d). T7 values are a labelled preview only (random 5.55) |

### 4.1 Checks, written now (per tactic arm A ∈ {`qmap-sw`, `qmap-sw1`, `qmap-arr`})

| Check | Contrast | Passes when |
| --- | --- | --- |
| C1 random | Δ_random(A − `cpfa`) | ≥ −δ_random |
| C2 powerlaw, clustered | Δ_d(A − `cpfa`) | ≥ −δ_d, both |
| C3 collapse guard | D-047 (b), A against `cpfa`, X_d = 0.6 · mean `cpfa` collected with `share_pheromone` 0 | sign-test p ≥ 0.05 on both |
| Arm PASS | | C1 and C2 and C3 |

- The point value of each paired mean decides. The bootstrap interval is printed beside it (T7 `interval_settings` form, new `bootstrap_seed`).
- No-verdict states: the T7 list (`s0v2_not_passed`, `control_mismatch`, `build_mismatch`, `missing_cell`, `attribute_mismatch`, `X_d_undefined`), plus `switch_not_reached`: `n_switch_on_travel` is 0 in every `qmap-sw` run, or `qmap-arr` equals `qmap-ref` in all 70 pairs.
- Report-only: Δ_d(A − `qmap-ref`) for all 3. Booked s per trip, items per trip, leg1 and leg2 (the `rcn` script form). `n_switch_on_travel` per trip. Share of map trips that arrive. Collapse count per arm.

### 4.2 Outcomes, written now

| Outcome | Action |
| --- | --- |
| One arm passes | its attributes are fixed in every S2 `qmap` config. Idea preregs re-issued to name them. S2 pre-registration follows |
| Two or three pass | pick the largest sum over 3 distributions of mean `collected` (DESIGN §6.3 item 5 form). Exact tie: the arm with more map use, in this order: `qmap-arr`, `qmap-sw1`, `qmap-sw` (Mission) |
| None passes, and every tactic arm fails C1 | failure signature S-trip: random Δ(arm − `cpfa`) < −δ_random. T7 showed it against `cpfa` too (`verdict` `R_t7_vs_cpfa` random −60.0, `R_ref_vs_cpfa` random −54.8, allowance 5.55). Seen twice, so K1. Approach 0 of M4 stops. §6 applies |
| None passes, and some arm passes C1 but fails C2 or C3 | a different signature (harm on powerlaw or clustered). K1 does not fire. Recover step 2 runs once more on that arm's failed check, within the M4 date |

## 5. Budget and order

```
Figure 4. Step 2 path (one batch)

 D-062..D-064 logged ─> prereg/SW_screen.json + params files committed ─> v6 build, S0v2 30
      ─> SW 350 runs ─> check_runs ─> SW verdict ─┬ PASS ─> S2 prereg (attributes fixed)
                                                 ├ FAIL on C1 everywhere ─> K1 ─> stop report (§6)
                                                 └ FAIL on C2/C3 only ─> one more step 2 pass
```

- Caption: Figure 4 shows the order. Why: criteria and D-rows come before any run (Constraints).
- Dates: today 2026-11-17. M4 date 2026-11-23. R10 bound 2026-11-22. A 38 min batch fits. The S2 batch (about 3 h) still fits after a PASS (inference).

## 6. The stop question

### 6.1 Is there a candidate that can plausibly reach the allowance?

- Yes, `qmap-sw`. It converges to `cpfa` on random, so its expected Δ is near 0 (inference). So no stop is raised now.
- Honest limit: if it passes, the gain it brings is also near 0. The Mission line is kept, but barely served.

### 6.2 Which stop applies if the batch fails

| ID | Applies? | Why |
| --- | --- | --- |
| K1 | yes, on a FAIL with signature S-trip (§4.2) | same failure signature twice: random trip cost against `cpfa` (T7, then SW). Not counted as a gate cycle, so `cycle` stays 1/2 |
| K3 | no | M4 has one written kill, R10 (M3 not done by 11-22). M3 closed 2026-11-17. No approach kill condition was pre-registered for T7. Inventing one now would be post hoc |
| K5 | only for next way (c) below | a per-distribution switch conflicts with DESIGN F4. A strategy change to C is listed, so it is not K5 |
| K6 | for next way (b) below, in part | re-admitting T7 overrides a pre-registered `fail_meaning`. It touches the Constraint "criteria never change after a run" |

### 6.3 Per-distribution switch: does the assignment allow it?

- The task text does not forbid it. It asks for a comparison per distribution with the original CPFA (`docs/Autonomous_Mobile_Robot_Programming_Final Project 2.pdf` p. 3).
- It frames the arena as "a large unknown environment" (p. 1). A robot does not know the distribution in advance (inference).
- DESIGN F4 fixed one parameter set for all 3 distributions. Per-distribution tuning gives our arm knowledge the baseline lacks (DESIGN §2 F4).
- Data: with T7 off, the map arm loses on all 3 (`verdict` `R_ref_vs_cpfa`: random −54.8, powerlaw −55.1, clustered −17.6). A switch would pick `cpfa` everywhere: zero gain.
- With T7 on, only clustered is above `cpfa` (+14.6, `verdict` C2 clustered), on tuning seeds, interval −0.8 to 30.2.
- So the switch helps only together with T7 re-admission. Verdict: allowed by the task text, against F4. It needs a D-row that supersedes F4, which Fable should not take alone (owner-level, Vision: "% improvement over original CPFA").

### 6.4 Stop report draft (use only if the SW batch fails)

1. Stop: K1 on M4 → S1 → G2, approach 0. Failure signature: random trip cost, seen at T7 and SW.
2. Tried: SMK (`SMK_diagnosis.md`), T7 screen 210 runs (`results/real/T7/T7_verdict.json`, `root_cause.md`), SW screen 350 runs (its verdict file). Counters `cycle 1/2; recovery 0/2`.
3. Evidence: read from the verdict files and `root_cause_numbers.json`. Never retyped.
4. Next ways, simplest first:

| # | Way | Traces to | Kill condition (write before start) | Who decides |
| --- | --- | --- | --- | --- |
| a | S2 runs as listed (24 configs, start values, no step-2 attribute). DESIGN §6.3 item 7 then fires by its own rule if no config is eligible: freeze the start values, D-row, root-cause memo. S3 and S4 follow | G2, G3 (both need runs and memos, not a gain). Mission unmet, stated | the item 7 rule itself. Skipping S2 is not in this way: it changes the M4 exit line, and R10 does not cover it (owner) | team (Fable) |
| b | Re-admit T7 as T7b: out-leg sensing plus `Stop()` at the find (§2.5). New attribute value, new criteria file, new run set. T7 verdict untouched | Mission, M4 → S1 → G2 | T7b random Δ vs `cpfa` < −δ_random, or powerlaw guard fails → freeze as (a) | owner: it overrides `fail_meaning` |
| c | Per-distribution switch: T7b on clustered only, `cpfa` elsewhere | Mission on clustered, Vision table | clustered Δ interval covers 0 in S3 → report as not resolved | owner: supersedes DESIGN F4 |

5. The one question for the owner: "May the team re-admit out-leg sensing with a stop-at-find fix (T7b) under a new criteria file, although the T7 screen closed `sense_on_travel`?"

- Strategy notes: option A gives identical answers at 10 m (DESIGN §3.3), so it cannot change the score. Option C is listed, but nothing in the data points to yield scoring on random, where the guard binds (inference). Neither is proposed.
- Order: (a) needs no owner. It keeps G2 and G3 on date. (b) and (c) wait for the answer. They can enter only before the S2 pre-registration is committed.

## 7. D-row drafts for Fable

| ID | Date | Decision | Why (line served) | Rejected | Decided by | Evidence | Supersedes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D-062 | 2026-11-17 | T7 stays off in the recover step 2 batch. D-061 left it to the architect. `prereg/T7_screen.json` `fail_meaning.action` says `sense_on_travel` stays 0. That clause is the screen's verdict consequence on the tested tactic, and it is kept. (Its second clause, which step opens next, is a forward plan. D-063 handles it.) The code finding (no `Stop()` at an out-leg find, `step2_design.md` §2.5) is recorded as a cause for the T7 memo. It does not reopen T7 | M4 → S1 → G2, Constraints | T7 on in the batch (overrides `fail_meaning`), T7 with a fix in the batch (new tactic the recover carve-out does not let the team open) | system-architect draft, Fable logs (owner-delegated) | `prereg/T7_screen.json`, `results/reviews/step2_design.md` §2.5 | D-061 (in part: the open clause on T7) |
| D-063 | 2026-11-17 | Drop DistCap 1.5 m and q_rand 0.5 from recover step 2. This departs from the wording of D-055, D-061 and `prereg/T7_screen.json` `fail_meaning.action` ("Recover step 2 opens: DistCap 1.5 m"). Allowed because that clause names the next candidate, not a threshold or a verdict. No criterion of a run changes. Recover step 2 is re-planned on the T7 data, as the skill requires. Basis, labelled inference: map trips to near targets are not cheaper (leg1 flat in target distance), so both act only as a vendor-trip mix. Linear projections −17.3 and −27.4 against a random allowance of 5.55. A pass needs a 0.90 vendor share | M4 → S1 → G2 | run them as D-055 and D-061 name them (31 min of runs with no plausible pass), cap at a larger share (becomes `cpfa`) | system-architect draft, Fable logs | `results/real/T7/root_cause_numbers.json` (`step_projections`, `leg_fits.qmap-ref\|random`), `results/reviews/step2_design.md` §3.2 | D-055 (in part: steps 2 and 3), D-061 (in part: the arms of the batch) |
| D-064 | 2026-11-17 | Recover step 2 batch: set `SW`, arms `cpfa`, `qmap-ref`, `qmap-sw` (`SwitchOnTravel` 1), `qmap-sw1` (`SwitchOnTravel` 1, `SwitchWithin` 1.0 m), `qmap-arr` (`ArriveRadius` 0.224 m). Vendor switch test on the map out-leg with `Stop()` at the switch, or a looser arrival test. No new random draw. Defaults keep v5. Report-only counters `n_switch_on_travel`, `n_map_arrivals`, `map_outleg_ticks_sum` in manifest `params` (D-056 path). D-046 seeds, 350 runs plus S0v2 30 on v6. Checks per arm against `cpfa`: C1 random Δ ≥ −δ_random, C2 powerlaw and clustered Δ ≥ −δ_d, C3 collapse guard. Several pass: largest 3-distribution sum, tie by more map use. Every arm fails C1: K1 (signature S-trip). Some arm passes C1 only: one more step 2 pass | Mission, M4 → S1 → G2 | DistCap, q_rand (D-063), frontier-block query (changes `visit_map` A and B and the G1 equivalence, no saved reading predicts a pass), T7 with `Stop()` (D-062) | system-architect draft, Fable logs | `results/reviews/step2_design.md` §3.3, §4 | none |
| D-065 (log only if SW fails with signature S-trip) | | Recover stop K1 on M4, approach 0: random trip-cost failure seen twice. Way (a) taken: S2 runs as listed, DESIGN §6.3 item 7 decides by its own rule, S3 and S4 proceed, root-cause memos. The owner gets the T7b question (`step2_design.md` §6.4) | M4 → S1 → G2, G3 | continue approach 0 (K1 fired), per-distribution switch without the owner (supersedes F4) | Fable logs, owner for (b) and (c) | the SW verdict file, `results/reviews/step2_design.md` §6 | none |

## 8. Open items for the main session

1. product-manager: turn D-064 into `[ ]` rows (recover step 3): code v6 with `SwitchOnTravel`, `SwitchWithin`, `ArriveRadius` and the 3 counters, `schema.SET_CELLS` entry `SW`, `prereg/SW_screen.json` with the §4.1 checks and §4.2 outcomes, the 3 params files, the analysis script.
2. No extra reading is needed before the batch. The batch counters close the §2.4 split.
