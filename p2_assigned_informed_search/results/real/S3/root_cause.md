# S3 and S4: root-cause memo for the three unresolved cells

- Author role: data-analyst. Date: 2026-11-17. Post hoc. No verdict is changed or reread (D-073).
- Cells: S3 clustered `not resolved` +6.43 % [−3.18, +17.98]. S4 random `not resolved` +0.48 %. S4 powerlaw `not resolved` −1.14 %.
- Required by the repo-root `CLAUDE.md` (2026-11-11) and G3. `verdict_plan.md` §6 names one file per distribution. This file is the index and the shared method (M5-03).

## Index (2026-11-17)

| Cell | Verdict | Root-cause file |
| --- | --- | --- |
| S3 clustered | `not resolved` | [`results/real/S3/root_cause_clustered.md`](root_cause_clustered.md) |
| S4 random | `not resolved` | [`results/real/S4/root_cause_random.md`](../S4/root_cause_random.md) |
| S4 powerlaw | `not resolved` | [`results/real/S4/root_cause_powerlaw.md`](../S4/root_cause_powerlaw.md) |

- `root_cause_numbers.json` now exists (`run_log.txt` lines 663-666, all self-checks clear). The three files read it. They add branch shares and the `queries.csv` `reached` rate.
- Cells below still marked "pending" are filled in those files. On any difference, the JSON and those files win.
- Corrected from the JSON: S3 powerlaw "neither flagged" is 34 seeds, mean −2.15 (was 32, −2.28). S2 clustered unflagged mean is −7.29.
- Reconciled with the JSON: S3 clustered, S3 powerlaw, S4 random and S4 powerlaw blocks, and Table 10. S4 clustered (Table 9) checked 2026-11-17: all cells match. X rounds to 60.78 (was 60.79, Tables 1 and 9).
- S4 word change note for random and powerlaw: [`results/real/S4/sensitivity_note.md`](../S4/sensitivity_note.md).
- Hand arithmetic: no shell was used. Hand sums come from `results/real/runs.csv` rows (sets S2, S3, S4), read by Grep.
- Script: `results/real/S3/root_cause_numbers.py` writes `root_cause_numbers.json`. That file wins on any difference.
- A cell marked "pending" names the JSON key that fills it. No headline below rests on a pending cell.

## 0. Result

**S3 clustered: all of the +7.98 items comes from 10 seeds where `cpfa` collapses and `qmap` does not. On the 38 seeds with no collapse, `qmap` is not better (−6.6 items, not resolved: rough 95 % range −15.0 to +1.8, post hoc split).**

**The interval is wide because of the collapse regime. `cpfa` scores split in two: 11 runs at 42 to 83 items, 38 runs at 120 or more.**

**The paired differences form a tight core near 0 with two tails. 66 % of their spread sits on the 12 flagged seeds.**

**S4 powerlaw: a `cpfa` pheromone run costs 5.5 items in S4, against 113.9 in S3. So the S3 gain source is gone (inference from that drop).**

**S4 random: the data do not show a lost gain. The S3 result, +2.64 %, lies inside the S4 interval [−4.65, +5.75] %.**

**S4 clustered still improves, because a collapse gap survives there (8 `cpfa`-only vs 2 `qmap`-only flagged seeds).**

**Tuning vs evaluation, powerlaw: healthy seeds agree (−2.83 vs −2.15 items). The swing is the count of `cpfa`-only collapses: 1 of 30 vs 12 of 50.**

```
Figure 1. Where the S3 clustered mean difference (+7.98 items, 50 seeds) comes from
(evidence: runs.csv set S3, hand sums, post hoc line X = 85.46)

 only cpfa flagged (10)   ██████████████▊ +14.84
 both flagged      (1)    ▏ −0.12
 only qmap flagged (1)    █▋ −1.72          (s2006)
 neither, qmap pheromone (9)   █████▌ −5.56
 neither, quiet    (29)   ▌ +0.54
                          ─────────────────
 total                    +7.98
```

- Caption: Figure 1 splits the paired mean into seed groups. Why: it shows the gain is the collapse group only.
- Bars show contribution = group sum / 50. "Quiet" means no flag and no pheromone in either arm.

## 1. Why, and the data

Why: the owner rule asks for a root cause for each cell that did not improve. The causes come from saved outputs only.

| File | What it gives | Kind |
| --- | --- | --- |
| `results/real/runs.csv`, sets S3 and S4 | per run: `collected`, `share_pheromone`, `travel_s`, `search_s`, `collision_s`, `n_departures`, `n_queries`, `layout_sha` | real, 600 rows |
| `results/real/runs.csv`, set S2, arms `cpfa` and `qmap-s2c07` | tuning runs of the frozen config | real, 140 rows |
| `results/real/S3/improvement.csv`, `results/real/S4/improvement.csv`, `verdict.json` | means, medians, intervals, paired differences | verdict files |
| `results/real/S2/S2_verdict.json` | X_d, flagged seeds, `sigma_diff`, E2 b and c | verdict file |
| `runs/S3/*/manifest.json`, `runs/S4/*/manifest.json` | `n_switch_on_travel`, `n_map_arrivals`, `map_outleg_ticks_sum` | real |
| `runs/S3/*_qmap_*/queries.csv`, `runs/S4/*_qmap_*/queries.csv` | map target distance, reached share | real |
| `src/source/CPFA/CPFA_controller.cpp` lines 581-585, 850 | the `QMap` draw skips the pheromone branch | code, read only |

Collapse line (post hoc):

- `prereg/S3_eval.json` and `prereg/S4_eval.json` define no collapse line (Grep: no match).
- This memo uses the S2 and T7 form: X = 0.6 · mean `collected` of the set's own `cpfa` runs with `share_pheromone` 0.
- A run is flagged when `collected` < X. The line is computed per set and per distribution.

| Set, distribution | `cpfa` runs with no pheromone | their mean | X |
| --- | --- | --- | --- |
| S3 clustered | 37 | 142.4 | 85.46 |
| S3 powerlaw | 35 | 201.2 | 120.74 |
| S4 clustered | 36 | 101.3 | 60.78 |
| S4 powerlaw | 40 | 72.9 | 43.74 |
| S2 powerlaw, clustered (saved) | 25, 15 | | 122.95, 86.04 |

Table 1. Post hoc collapse lines. Why: every split below uses them.

Source: `runs.csv` hand sums. S2 values: `S2_verdict.json` `X_d`. Script key: `collapse.<set>|<d>.X_d`. Sensitivity under the S2 line: `collapse_sensitivity_S2_X_d`.

## 2. Question 1: S3 clustered

### 2.1 Collapses per arm and the split of the gain (evidence)

| Seed group (X = 85.46) | n | mean `qmap` − `cpfa` | contribution |
| --- | --- | --- | --- |
| only `cpfa` flagged | 10 | +74.2 | +14.84 |
| both flagged (s2020) | 1 | −6.0 | −0.12 |
| only `qmap` flagged (s2006) | 1 | −86.0 | −1.72 |
| neither flagged | 38 | −6.6 | −5.02 |
| all | 50 | +7.98 | +7.98 |

Table 2. S3 clustered paired difference by collapse flag. Why: it answers "does the gain come from fewer `cpfa` collapses".

Source: `runs.csv` set S3 clustered, hand sums. `diff_mean` 7.98 matches `results/real/S3/improvement.csv`. Script key: `collapse.S3|clustered.by_collapse_flag`.

- Collapses: `cpfa` 11 of 50, `qmap` 2 of 50.
- `cpfa` flagged seeds: 2005, 2015, 2020, 2021, 2024, 2032, 2034, 2037, 2038, 2039, 2050.
- Every flagged run in both arms has `share_pheromone` > 0. Same pattern as S1 and T7.
- So the whole gain is fewer `cpfa` collapses (+14.84 of +7.98). On the 38 unflagged seeds `qmap` is not better: −6.6 items, not resolved (rough 95 % range −15.0 to +1.8 from sd 26.5, Table 5, normal approximation, post hoc). The subset is selected on the outcome, so it is not "the map's own effect" (`results/reviews/project_end_analyst.md` §1.4).

### 2.2 Where the healthy-seed loss sits (evidence)

| Unflagged seeds | n | mean `qmap` − `cpfa` | contribution |
| --- | --- | --- | --- |
| `qmap` used pheromone (s2007, 2013, 2016, 2019, 2026, 2027, 2029, 2031, 2033) | 9 | −30.9 | −5.56 |
| quiet: no pheromone in either arm | 29 | +0.9 | +0.54 |

Table 3. Unflagged seeds split by `qmap` pheromone use. Why: it locates the −5.02 of Table 2.

Source: `runs.csv`, hand sums. Script key: `collapse.S3|clustered.by_pheromone_use`, `width.mean_quiet`.

| Arm, S3 clustered | runs with pheromone | `collected`, pheromone runs | `collected`, no pheromone | cost of a pheromone run |
| --- | --- | --- | --- | --- |
| `cpfa` | 13 | 72.1 | 142.4 | 70.3 |
| `qmap` | 17 | 110.1 | 143.5 | 33.4 |

Table 4. Pheromone use against score. Why: `qmap` follows pheromone more often but loses less per run.

Source: `runs.csv`, hand sums. Script key: `collapse.S3|clustered.per_arm`.

How to read Tables 3 and 4:

- `qmap` touches pheromone in more runs (17 vs 13). Its share per run is lower: 0.07 to 0.36 vs 0.16 to 0.69 (hand reading).
- With `QMap` 0.5, a robot draws the map before the pheromone branch. Then `SetTargetPheromone()` returns false (`CPFA_controller.cpp:584`, `:850`). This is code evidence.
- So `qmap` turns full captures into partial ones (inference). A partial capture still costs about 31 items (Table 3).
- Support from the tuning grid: `QMap` 0.5 vs 0 raised clustered by +16.45 items [9.77, 23.46] (`S2_effects.csv` `main_QMap`).
- Collapse counts by `QMap` level: `S2_verdict.json` `report_only.collapse.counts`. Clustered: 3, 8, 5, 8 at 0.5 vs 12, 12, 11, 13 at 0.
- Same-layout reading: `collapse.S3|clustered.by_pheromone_use.cpfa_pher_yes__treat_pher_yes` (pending).
- On quiet seeds the two arms tie: +0.9 items per seed.

### 2.3 Why the interval is wide (evidence)

| Reading, S3 clustered | value |
| --- | --- |
| paired standard deviation, all 50 seeds | 45.1 |
| paired standard deviation, 38 unflagged seeds | 26.5 |
| paired standard deviation, 29 quiet seeds | 13.8 |
| share of the centred sum of squares from the 12 flagged seeds | 66 % |
| pre-registered detectable size | 19.97 items |
| observed mean difference | 7.98 items |

Table 5. Spread of the paired differences. Why: it shows which seeds make the interval wide.

Source: `runs.csv` hand sums. `detectable_diff` from `improvement.csv`. Script key: `collapse.S3|clustered.width`.

- The differences form a tight core near 0 (quiet seeds, standard deviation 13.8).
- Two tails sit on it. Positive: `cpfa` collapses, +30 to +141. Negative: `qmap` pheromone runs, −101 to −48.
- Per arm, `cpfa` scores are bimodal: 11 runs at 42 to 83, one at 89, 38 at 120 or more.
- The paired differences are a core plus two tails. So yes, the width comes from the collapse regime.
- The observed 7.98 is below the detectable 19.97. The pre-registered design could not resolve an effect this size.
- Crowding link: flagged runs have high `collision_s` (s2005 `cpfa`: 2,781 s vs about 480 s on healthy seeds). That pheromone causes the crowding stays inference (`S1/headroom_memo.md` §3.5).

## 3. Question 2: S4 against S3

### 3.1 The small nest lowers healthy runs to the collapse floor (evidence)

| Distribution | arm | S4 / S3 mean `collected` | healthy `cpfa` mean, S3 → S4 | `cpfa` pheromone-run mean, S3 → S4 | `cpfa` cost of a pheromone run, S3 → S4 |
| --- | --- | --- | --- | --- | --- |
| random | `cpfa` | 0.30 | 209.7 → 61.9 | 67 → 91 (1 run each) | none |
| random | `qmap` | 0.30 | | | |
| powerlaw | `cpfa` | 0.43 | 201.2 → 72.9 | 87.3 → 67.4 | 113.9 → 5.5 |
| powerlaw | `qmap` | 0.38 | | | |
| clustered | `cpfa` | 0.73 | 142.4 → 101.3 | 72.1 → 64.5 | 70.3 → 36.8 |
| clustered | `qmap` | 0.77 | | | |

Table 6. Score levels by set. Why: it shows how much room a collapse leaves in each set.

Source: `improvement.csv` means (both sets), `runs.csv` hand sums. Script keys: `S4_over_S3_collected`, `collapse.<set>|<d>.per_arm.cpfa.pheromone_cost_items`.

| Set, distribution | `cpfa` flagged | `qmap` flagged | only `cpfa` | only `qmap` | both | neither (mean diff) | `diff_mean` | mean shift / median shift |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S3 powerlaw | 14 | 4 | 12 (+25.12) | 2 (−4.58) | 2 (+1.94) | 34 (−2.15, contribution −1.46) | +21.02 | +21.0 / +5 |
| S4 powerlaw | 0 | 0 | 0 | 0 | 0 | 50 (−0.82) | −0.82 | −0.8 / −0.5 |
| S3 random | | | | | | | +5.46 | +5.5 / +1 |
| S4 random | | | | | | | +0.30 | +0.3 / +0.5 |
| S3 clustered | 11 | 2 | 10 (+14.84) | 1 (−1.72) | 1 (−0.12) | 38 (−6.61, contribution −5.02) | +7.98 | +8.0 / +2.5 |
| S4 clustered | 8 | 2 | 8 (+7.46) | 2 (−1.18) | 0 | 40 (+5.13, contribution +4.10) | +10.38 | +10.4 / +9 |

Table 7. Collapse split per set. Why: it compares the gain source in S3 and S4. Brackets give the contribution in items. Contributions sum to `diff_mean`.

Source: `runs.csv` hand sums. Median shift = median `qmap` − median `cpfa`, from `improvement.csv`. Script key: `collapse.<set>|<d>.by_collapse_flag`.

How to read Tables 6 and 7:

- Powerlaw S3: the +21.02 is a tail. +25.12 comes from 12 `cpfa`-only collapses. The median moves only 5.
- Powerlaw S4: healthy `cpfa` runs fall from 201 to 73 items. Pheromone runs stay near 67.
- So a pheromone run costs `cpfa` only 5.5 items in S4. No run falls below X (43.74). The regime `qmap` avoided in S3 no longer hurts.
- Healthy-seed effect is near zero in both sets (−2.15 vs −0.82). Powerlaw lost nothing the method controls.
- Line sensitivity: under the S2 lines (86.04, 122.95) the S3 flag counts stay the same (hand check). The S2 lines would flag nearly every S4 run, so S4 uses its own line.
- Random S4: the pre-registered metric is percent. S3 +2.64 % lies inside the S4 interval [−4.65, +5.75] %.
- Random S3: one pair, s2014, gives +141. Its `cpfa` run followed pheromone (`share_pheromone` 0.43, 67 items). It adds +2.82 of the +5.46.
- Detail only, the verdict stands: without s2014, S3 random gives +2.69 items per seed.
- Items do not compare well across a threefold score change. So the percent reading above is the main one.
- So random S4 shows no loss of gain. An effect of S3 size is below the S4 detectable size (7.3 %).
- Layouts: the same seed gives a different food layout in S4 for some seeds. Example: powerlaw s2003 (`14fc8e1e32db` vs `bc79c5f3c334`). Tracking an S3 collapse seed into S4 is only valid on matched layouts. Script key: `layout_S3_vs_S4`.

### 3.2 Trip budget per arm (evidence on 2 seeds, all seeds pending)

| Reading, seed 2001 | S3 random `cpfa` | S4 random `cpfa` | S3 random `qmap` | S4 random `qmap` |
| --- | --- | --- | --- | --- |
| `collected` | 209 | 67 | 208 | 55 |
| trips (`n_departures` + 24) | 257 | 102 | 260 | 90 |
| `travel_s` per trip | 29.0 | 100.2 | 28.5 | 112.2 |
| `search_s` per trip | 36.5 | 48.9 | 36.1 | 58.7 |
| unbooked s per run (24 · 720 − travel − search) | 462 | 2,063 | 485 | 1,904 |
| `collision_s` | 1,084 | 2,960 | 1,196 | 3,062 |
| `n_queries` (map queries) | none | none | 260 | 90 |
| `n_halo_dropped` | 0 | 0 | 412 | 181 |
| `n_giveup` | 24 | 12 | 29 | 12 |

Table 8. One random seed in both sets. Why: it shows where the S4 time goes.

Source: `runs.csv` rows `*_random_s2001` of sets S3 and S4, hand arithmetic. Seed 2002 shows the same shape. All-seed values: `trip_table.<set>|<arm>|<d>` and `trip_table_quiet_seeds` (pending).

- In S4, travel per trip more than triples on this seed: 29 → 100 s (`cpfa`), 28.5 → 112 s (`qmap`).
- `collision_s` almost triples. Unbooked time rises about fourfold.
- Evidence so far: travel per trip and `collision_s` rise, trips fall. `travel_s` does not split the out leg from the return leg.
- So "the return to the small nest is the bottleneck" is inference. The script splits the legs: `out_leg_s_mean`, `return_leg_s_mean` (pickup to next nest decision, T7 join), pending.
- If the return leg carries the rise, the map has little to shorten. It acts on the out leg and the search (inference).
- Map queries fall with trips: 260 → 90 on this seed. Per-trip use of the map stays near one query per trip.
- `collision_s` overlaps travel and search. It is never added to them.
- `n_crowd_switch` is null in the manifests: not collected. The switch count is `params.n_switch_on_travel` (key `n_switch_on_travel_mean`, pending).
- Map queries, target distance and reached share per set: `n_queries_mean`, `map_dist_m_mean`, `map_reached_share` (pending).

### 3.3 Why clustered still improves in S4

| Seed group, S4 clustered (X = 60.78) | n | mean `qmap` − `cpfa` | contribution |
| --- | --- | --- | --- |
| only `cpfa` flagged | 8 | +46.6 | +7.46 |
| only `qmap` flagged (s2024, s2050) | 2 | −29.5 | −1.18 |
| neither flagged | 40 | +5.1 | +4.10 |
| all | 50 | +10.38 | +10.38 |

Table 9. S4 clustered by collapse flag. Why: it shows two sources of the S4 gain.

Source: `runs.csv` set S4 clustered, hand sums. Script key: `collapse.S4|clustered.by_collapse_flag`.

- Clustered healthy runs lose least to the small nest (0.71 of S3). So a collapse gap survives: 101 vs 65 items.
- Collapses still split 8 to 2 in favour of `qmap`. That gives +7.46 (evidence).
- Healthy seeds add +5.1 per seed. In S3 they gave −6.6. The median also moves +9, so the whole body shifts.
- Why healthy seeds turn positive in S4 is not shown. Candidates: fewer nest returns per run on clustered, or less pheromone crowding. Both are inference. Test: `trip_table_quiet_seeds.S4|*|clustered` (pending).

## 4. Question 3: what the tuning seeds predicted

| Reading | random | powerlaw | clustered |
| --- | --- | --- | --- |
| S2 `qmap-s2c07` − `cpfa`, items (seeds) | +4.5 (10) | −4.67 (30) | +17.03 (30) |
| S3 `qmap` − `cpfa`, items (seeds) | +5.46 (50) | +21.02 (50) | +7.98 (50) |
| S2 paired standard deviation (saved) | 7.7 | 48.2 | 61.9 |
| S3 paired standard deviation | pending | about 58 | 45.1 |
| gap S3 − S2, items | +0.96 | +25.69 | −9.05 |
| gap / its standard error | pending | about 2.1 | about −0.7 |
| `cpfa` flagged, S2 → S3 | 0 of 10 → | 3 of 30 → 14 of 50 | 12 of 30 → 11 of 50 |
| treatment flagged, S2 → S3 | 0 of 10 → | 5 of 30 → 4 of 50 | 5 of 30 → 2 of 50 |
| only `cpfa` / only treatment flagged, S2 | | 1 / 3 | 11 / 4 |
| only `cpfa` / only treatment flagged, S3 | | 12 / 2 | 10 / 1 |
| mean diff on unflagged seeds, S2 → S3 | | −2.83 → −2.15 | −7.29 → −6.61 |

Table 10. Tuning effect against evaluation effect, in items. Why: percent moves with the `cpfa` collapse share, items do not.

Source: S2: `S2_verdict.json` `configs.qmap-s2c07.E1`, `E2` (b, c), `report_only.sigma_diff`, and `runs.csv` set S2 hand sums. S3: `improvement.csv`, `runs.csv` hand sums. "About" values use the interval width. Script key: `q3_tuning_vs_eval`.

How to read it:

- Powerlaw healthy seeds agree: −2.83 on S2, −2.15 on S3. The method effect off the collapse regime did not change.
- The whole swing is the discordant collapse count. S2 had 1 `cpfa`-only and 3 treatment-only seeds. S3 had 12 and 2.
- The `cpfa` collapse rate rose from 10 % (3 of 30) to 28 % (14 of 50). Fisher p for that change: 0.089 (`fisher_p_cpfa_flag_rate_S2_vs_S3`).
- One discordant seed moves the S2 mean by about 100 / 30 ≈ 3.4 items. Four seeds set the S2 sign.
- The gap is about 2.1 standard errors. With 3 distributions compared, that is weak evidence of a real change.
- So the tuning seeds could not predict powerlaw: S2 held too few collapse events (inference from counts).
- σ: `cpfa` powerlaw σ was 46.4 on S2 and 55.1 on S3. More collapses widen it (evidence: `S2_verdict.json` `lines.sigma_cpfa`, `improvement.csv` `sigma_s1`).
- Clustered shrinks from +17.03 to +7.98, about −0.7 standard errors: within noise.
- Selection: c07 had the top `score_3d` of 8 configs, and the top clustered mean (123.7). Picking a maximum inflates its tuning effect. That fits the clustered shrink. It does not explain the powerlaw rise (inference).
- Build: S2 ran at commit `4036f0b`, S3 at `4415d22`. Controller and loop `lib_sha` are equal (`d15064734690`, `2c6ed9daa159`). Script key: `build`. A different commit with equal library hashes is not shown to change behaviour.

## 5. Claim register

| # | Claim | Status |
| --- | --- | --- |
| 1 | S3 clustered: 10 `cpfa`-only collapses give +14.84 of +7.98 | evidence (hand sums) |
| 2 | S3 clustered: `cpfa` 11, `qmap` 2 flagged runs of 50 | evidence, post hoc line |
| 3 | Every flagged S3 clustered run has pheromone rows | evidence |
| 4 | Unflagged-seed loss sits on 9 `qmap` pheromone seeds (−30.9 each) | evidence |
| 5 | Quiet seeds tie (+0.9, standard deviation 13.8) | evidence |
| 6 | The interval is wide from the collapse regime: bimodal `cpfa` scores, two tails in the differences. 66 % of the sum of squares is on 12 seeds | evidence |
| 7 | `QMap` 0.5 makes pheromone captures partial | code path: evidence. Effect on collapse: inference |
| 8 | Pheromone causes the crowding and the low score | inference (S1 §3.5) |
| 9 | S4 powerlaw: no flagged run, pheromone cost 5.5 items | evidence, post hoc line |
| 10 | S4 powerlaw lost its gain because the collapse regime vanished | inference from 9 and Table 7 |
| 11 | S4 random shows no loss of gain: the S3 effect is inside the S4 interval | evidence |
| 12 | S3 random +5.46 includes +2.82 from one `cpfa` pheromone run (s2014) | evidence. The verdict stands |
| 13 | Travel per trip more than triples in S4 at the small nest | evidence on 2 seeds. All seeds pending |
| 14 | The return to the nest, not the search, limits S4 | inference |
| 15 | S4 clustered gain: collapses +7.46, healthy seeds +4.10 | evidence |
| 16 | Why S4 clustered healthy seeds turn positive | not shown. Pending |
| 17 | Powerlaw tuning vs evaluation: healthy seeds agree, discordant counts differ (1/3 vs 12/2) | evidence |
| 18 | Tuning seeds held too few collapse events to predict powerlaw | inference |
| 19 | Selection on `score_3d` inflates the clustered tuning effect | inference |

## 6. Script and open items

1. Main session runs, from `submodule_project/p2_assigned_informed_search/`:
   `unset VIRTUAL_ENV; OMP_NUM_THREADS=1 timeout 300 uv run python results/real/S3/root_cause_numbers.py`
2. Inputs are saved files only: `runs.csv`, `runs/S3|S4/*/{manifest.json,queries.csv}`, the verdict and improvement files. No model, no simulator.
3. Self-checks that must pass:
   - `selfcheck.rows_per_cell`: 50 in every cell.
   - `selfcheck.improvement_repro.*.ok`: true. Means and `diff_mean` match both `improvement.csv` files.
   - `S2_flag_check.*.equal`: true. The script reproduces the saved c07 flagged seeds.
   - Report-only: `selfcheck.verdict_sha_match`. A false value means `runs.csv` changed after the verdicts. Then `improvement_repro` decides.
4. Then compare `collapse` with Tables 1 to 4, 7 and 9. Fix any differing cell.
5. Then fill the pending cells in one pass: Table 8 for all seeds with the leg split, Table 10 standard errors and Fisher p, claims 14 and 16.
6. The script writes only `root_cause_numbers.json`. No verdict file is touched.
