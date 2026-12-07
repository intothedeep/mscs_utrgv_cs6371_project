# S3 clustered: root cause of `not resolved`

- Author role: data-analyst. Date: 2026-11-17. Post hoc. The verdict stands (D-073).
- Index and shared method: `results/real/S3/root_cause.md`. This file holds the clustered cell only.
- Numbers: `results/real/S3/root_cause_numbers.json` (run: `results/real/S3/run_log.txt` lines 663-666, exit 0, all self-checks clear).
- Every claim carries a tag: **[E]** evidence from a saved file, **[I]** inference.

## 0. Result

**The +7.98-item gain comes from 10 seeds (+14.84). The other 40 seeds net −6.86, so there `qmap` is not better. That subgroup difference is not resolved, and the split is post hoc. The interval cannot resolve the total either.**

- Verdict: `not resolved`, +6.43 % [−3.18, +17.98], 50 pairs (`results/real/S3/improvement.csv` row `clustered`). [E]
- Observed paired difference 7.98 items. Pre-registered detectable size 19.97 items (same row). [E]
- Root cause, part 1: the gain comes only from seeds where `cpfa` collapses into pheromone crowding and `qmap` does not. [E for the split, I for "crowding"]
- Root cause, part 2: on the 29 quiet seeds the arms differ by +0.93 items, with no difference outside about ±5 items (rough 95 % range −4.1 to +5.9, sd 13.8). Trips, items per trip and out leg match. [E for the values, I for the range]
- Root cause, part 3: 8 seeds where only `qmap` follows pheromone cost −7.92 items. They offset the gain. [E]
- So the effect is a rare-event effect with heavy tails. 50 pairs cannot bound it above 0. [I from the numbers above]

```
S3 clustered, mean paired difference qmap − cpfa = +7.98 items (50 seeds)
(contribution = group sum / 50, key collapse.S3|clustered.by_collapse_flag)

 only cpfa collapsed (10)   ██████████████▊ +14.84
 both collapsed       (1)   ▏ −0.12
 only qmap collapsed  (1)   █▋ −1.72
 neither collapsed   (38)   █████ −5.02
                            ───────────────
 total                      +7.98
```

- Caption: Figure 1 splits the gain by collapse group. Why: it shows where the gain lives.
- Collapse line X = 85.46 items: 0.6 · mean `collected` of 37 `cpfa` runs with no pheromone (`collapse.S3|clustered.X_d`). Post hoc. [E]

## 1. Why, and the data

- Why: the repo-root `CLAUDE.md` (2026-11-11) asks for a root cause for each non-improving cell. `verdict_plan.md` §6 names this path.

| File | What it gives | Kind |
| --- | --- | --- |
| `results/real/S3/improvement.csv` | verdict, interval, detectable size | verdict file |
| `results/real/runs.csv`, set S3, clustered | `collected`, `share_*`, `travel_s`, `search_s`, `n_departures` per run | real, 100 rows |
| `runs/S3/*_clustered_*/queries.csv` | `branch` and `reached` per nest departure | real, 100 files |
| `runs/S3/*_clustered_*/points.csv` | pickup times for the leg split | real |
| `runs/S3/*_qmap_clustered_*/manifest.json` `params` | `n_switch_on_travel`, `n_map_arrivals` | real |
| `results/real/S3/fig_branch_shares.png` | branch shares, both arms | figure from `runs.csv` `share_*` |

- Branch-share chain: `tools/collect_runs.py` lines 104-108 count `queries.csv` `branch` rows per run. That fills `runs.csv` `share_*`. Both `fig_branch_shares.png` and JSON `share_*_mean` average those per-run shares. [E]
- Reached rate: the script reads `queries.csv` `reached` directly. It keeps `map` rows with `t_s` ≥ 1.0, so the 24 first departures drop out (`root_cause_numbers.py` `map_rows`). [E]

## 2. Branch shares and reached rate

| Reading, S3 clustered, all 50 seeds | `cpfa` | `qmap` | Tag |
| --- | --- | --- | --- |
| share `random` (incl. `fallback_random`) | 0.886 | 0.000 | E |
| share `map` | 0.000 | 0.931 | E |
| share `pheromone` | 0.106 | 0.064 | E |
| share `fidelity` | 0.007 | 0.005 | E |
| runs with any pheromone row | 13 | 17 | E |
| mean `share_pheromone` in those runs | 0.409 | 0.188 | E |
| `map` rows after first departure | | 7,374 | E |
| `map` reached share after first departure | | 0.71 % | E |
| map target distance, mean | | 2.31 m | E |
| `n_queries` per run | | 171.5 | E |
| `n_switch_on_travel` per run | | 166.2 | E |
| `n_map_arrivals` per run | | 4.84 | E |

Table 1. Branches and reached rate. Why: it shows what the map does on a trip.

Source keys: `trip_table.S3|cpfa|clustered`, `trip_table.S3|qmap|clustered` (`share_*_mean`, `runs_with_pheromone`, `map_*`, `n_*_mean`). Pheromone-run shares: `collapse.S3|clustered.per_arm.*.share_pheromone_mean_in_pheromone_runs`.

How to read Table 1:

- `qmap` replaces the random branch with the map on 93 % of departures. [E]
- The map target is almost never reached: 0.71 % of rows after first departure. [E]
- 166.2 of 171.5 queries per run end in the switch to search on the way. [E]
- So the map acts as a heading, not a destination. This is the design since D-068 (`DESIGN.md` line 580). [E]
- The low reached rate is not the cause of this verdict. It is 0.26 % to 1.10 % in every cell, improving cells included (`trip_table.*|qmap|*.map_reached_share`). [E]
- `qmap` touches pheromone in more runs (17 vs 13), but with half the share per run (0.19 vs 0.41). [E]
- Code: with `QMap` 0.5 the map draw runs before the pheromone branch (`src/source/CPFA/CPFA_controller.cpp` lines 581-585, 850). [E]
- So `qmap` turns full pheromone captures into partial ones. [I]
- Caveat on `reached`: `targets_reached_share` in `runs.csv` counts all rows and is higher. Example: 0.012 on `S3` `qmap` random s2001 (`runs.csv` line 1034). Most reached rows are first departures. [E for the value, I for "most"]

## 3. Quiet seeds: no difference outside about ±5 items (evidence)

| Reading, 29 quiet seeds | `cpfa` | `qmap` | difference |
| --- | --- | --- | --- |
| `collected` per run | 139.45 | 140.38 | +0.93 |
| trips per run (`n_departures` + 24) | 192.5 | 194.1 | +1.6 |
| items per trip | 0.724 | 0.723 | −0.001 |
| out leg, s (decision to pickup) | 59.6 | 59.5 | −0.1 |
| return leg, s (pickup to next decision) | 33.0 | 32.6 | −0.4 |
| `collision_s` per trip | 2.47 | 2.39 | −0.08 |
| `map` reached share after first departure | | 0.49 % | |

Table 2. Quiet seeds only. Why: it isolates the map from the collapse regime.

Source keys: `trip_table_quiet_seeds.S3|cpfa|clustered`, `trip_table_quiet_seeds.S3|qmap|clustered`. Quiet = neither arm flagged, no pheromone row in either arm. Paired difference on these seeds: mean +0.93, standard deviation 13.8 (`collapse.S3|clustered.width.mean_quiet`, `paired_sd_quiet`).

- Off the collapse regime the two arms are close on every reading (point values, post hoc subset). [E]
- The heading the map gives does not shorten the out leg on clustered food. [E]
- Why not: a heading toward a past pickup 2.4 m away may point at an emptied cluster. Respawns are uniform (`DESIGN.md` line 67). [I]

## 4. Where the gain and the loss sit (evidence)

| Seed group, by pheromone use | n | mean `qmap` − `cpfa` | contribution |
| --- | --- | --- | --- |
| neither arm used pheromone | 29 | +0.93 | +0.54 |
| only `qmap` used pheromone | 8 | −49.5 | −7.92 |
| only `cpfa` used pheromone | 4 | +109.0 | +8.72 |
| both used pheromone | 9 | +36.9 | +6.64 |
| all | 50 | +7.98 | +7.98 |

Table 3. Paired difference by pheromone use. Why: every non-zero contribution sits on a pheromone seed.

Source key: `collapse.S3|clustered.by_pheromone_use`.

| Arm | `collected`, pheromone runs | `collected`, no pheromone | cost of a pheromone run | flagged runs |
| --- | --- | --- | --- | --- |
| `cpfa` | 72.1 | 142.4 | 70.4 | 11 of 50 |
| `qmap` | 110.1 | 143.5 | 33.3 | 2 of 50 |

Table 4. Cost of a pheromone run per arm. Why: `qmap` loses half as much per pheromone run.

Source key: `collapse.S3|clustered.per_arm`. Every flagged run in both arms has pheromone rows (`flagged_without_pheromone` empty). [E]

- The gain: when both arms follow pheromone, `qmap` loses less (+36.9 per seed). [E]
- The loss: 8 seeds where only `qmap` follows pheromone cost −49.5 per seed. [E]
- Net of pheromone seeds: +7.44. Quiet seeds add +0.54. [E]
- Whether a `qmap` pheromone run is a new event, or the same layout's hazard, is not shown per seed. [I]

## 5. Why the interval is wide (evidence)

| Reading | value |
| --- | --- |
| paired standard deviation, 50 seeds | 45.1 |
| paired standard deviation, 38 unflagged seeds | 26.5 |
| paired standard deviation, 29 quiet seeds | 13.8 |
| share of the centred sum of squares on 12 flagged seeds | 66 % |
| paired difference, 5th / 50th / 95th percentile | −64.2 / +3.5 / +100.1 |
| observed difference / detectable size | 7.98 / 19.97 items |

Table 5. Spread of the paired differences. Why: the collapse seeds set the width.

Source keys: `collapse.S3|clustered.width`, `improvement.csv` `detectable_diff`.

- A tight core near 0 with two tails. The tails are pheromone seeds. [E]
- The design sized 50 pairs for 19.97 items. The real effect is 7.98. [E]
- Tuning predicted +17.03 items on 30 seeds (`q3_tuning_vs_eval.clustered.S2_delta_items`). [E]
- The gap S3 − S2 is −9.05 items, −0.70 standard errors. Within noise. [E]
- c07 was the top tuning config. Picking a maximum inflates its tuning effect. [I]

## 6. Claim register

| # | Claim | Tag | Path or key |
| --- | --- | --- | --- |
| 1 | Verdict `not resolved`, +6.43 % [−3.18, +17.98] | E | `S3/improvement.csv` |
| 2 | `qmap` uses the map on 93 % of departures | E | `trip_table.S3|qmap|clustered.share_map_mean`, `runs/S3/*_qmap_clustered_*/queries.csv` |
| 3 | Map reached share 0.71 %, quiet seeds 0.49 % | E | `...map_reached_share`, `queries.csv` `reached` |
| 4 | 97 % of map queries end in a switch on the way | E | `n_switch_on_travel_mean` / `n_queries_mean` |
| 5 | Low reached share is common to all cells, so not the cause | E | `trip_table.*|qmap|*.map_reached_share` |
| 6 | Quiet seeds tie on score, trips, items per trip and legs | E | `trip_table_quiet_seeds.S3|*|clustered` |
| 7 | All gain and loss sit on pheromone seeds | E | `collapse.S3|clustered.by_pheromone_use` |
| 8 | `cpfa` pheromone run costs 70.4, `qmap` 33.3 | E | `collapse.S3|clustered.per_arm` |
| 9 | `QMap` 0.5 makes pheromone captures partial | I | code lines 581-585, 850, and claim 8 |
| 10 | Pheromone crowding causes the collapse | I | `S1/headroom_memo.md` §3.5 |
| 11 | 66 % of the spread sits on 12 seeds | E | `collapse.S3|clustered.width` |
| 12 | Effect 7.98 below detectable 19.97 | E | `S3/improvement.csv` |
| 13 | A map heading may point at an emptied cluster | I | `DESIGN.md` line 67 |
| 14 | Selection on tuning inflated the predicted effect | I | `q3_tuning_vs_eval.clustered` |
