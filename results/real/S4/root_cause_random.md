# S4 random: root cause of `not resolved`

- Author role: data-analyst. Date: 2026-11-17. Post hoc. The verdict stands (D-073).
- Index and shared method: `results/real/S3/root_cause.md`. This file holds the S4 random cell only.
- Numbers: `results/real/S3/root_cause_numbers.json` (run: `results/real/S3/run_log.txt` lines 663-666, exit 0, all self-checks clear).
- Every claim carries a tag: **[E]** evidence from a saved file, **[I]** inference.
- S3 random improved and has no memo. So the `verdict_plan.md` §6 `sensitivity_note.md` condition is met. That file is not written under M5-03.

## 0. Result

**The data do not show a lost gain. S4 random has no collapse regime, and the small nest moves time into the return leg, which the map does not touch.**

- Verdict: `not resolved`, +0.48 % [−4.65, +5.75], 50 pairs (`results/real/S4/improvement.csv` row `random`). [E]
- S3 random: `improves`, +2.64 % [+0.19, +6.33] (`results/real/S3/improvement.csv`). [E]
- The S3 point value lies inside the S4 interval. The S4 detectable size is 7.31 %. [E]
- Root cause, part 1: S3 random was a small effect. Half of it came from one `cpfa` pheromone run (s2014, +2.82 of +5.46 items). [E]
- Root cause, part 2: S4 random has no `cpfa` collapse and no `qmap` pheromone run. [E]
- Root cause, part 3: in S4 the return leg is over twice the out leg. The map acts only on the out leg. [E for the legs, I for "only"]
- Root cause, part 4: on all 50 seeds `qmap` keeps a small per-trip edge (+1.4 %) but makes 0.8 % fewer trips. [E, point values without interval]

```
Trip time, quiet seeds, mean seconds per completed trip with a pickup
(keys trip_table_quiet_seeds.<set>|<arm>|random, out_leg_s_mean, return_leg_s_mean)

           out leg (map acts here)   return leg (nest)
 S3 cpfa   ███████▋ 38.1             ███████▏ 36.2
 S3 qmap   ███████▌ 37.7             ███████▎ 36.5
 S4 cpfa   █████████████ 65.2        ████████████████████████████▏ 141.0
 S4 qmap   ████████████▌ 62.5        ████████████████████████████▊ 143.8
           (1 block ≈ 5 s)
```

- Caption: Figure 1 shows the two legs per set and arm. Why: the S4 rise sits on the return leg.
- Legs: out leg = nest decision to the next pickup. Return leg = pickup to the next nest decision (T7 join, `root_cause_numbers.py` `legs`). Trips without a pickup are not in the legs.

## 1. Why, and the data

- Why: the repo-root `CLAUDE.md` (2026-11-11) asks for a root cause for each non-improving cell. `verdict_plan.md` §6 names this path.

| File | What it gives | Kind |
| --- | --- | --- |
| `results/real/S4/improvement.csv`, `results/real/S3/improvement.csv` | verdicts, intervals, detectable sizes | verdict files |
| `results/real/runs.csv`, sets S3 and S4, random | `collected`, `share_*`, `travel_s`, `search_s`, `n_departures` | real, 200 rows |
| `runs/S4/*_random_*/queries.csv`, `runs/S3/*_random_*/queries.csv` | `branch`, `reached`, `dist_m` per departure | real, 200 files |
| `runs/S4/*_random_*/points.csv` | pickup times for the leg split | real |
| `runs/S4/*_qmap_random_*/manifest.json` `params` | `n_switch_on_travel`, `n_map_arrivals` | real |
| `results/real/S4/fig_branch_shares.png` | branch shares, both arms | figure from `runs.csv` `share_*` |

- Branch-share chain: `tools/collect_runs.py` lines 104-108 count `queries.csv` `branch` rows per run. That fills `runs.csv` `share_*`. The figure and JSON `share_*_mean` average those per-run shares. [E]
- Reached rate: read from `queries.csv` `reached`, `map` rows with `t_s` ≥ 1.0 only. First departures drop out. [E]

## 2. Branch shares and reached rate

| Reading, random, all 50 seeds | S3 `cpfa` | S3 `qmap` | S4 `cpfa` | S4 `qmap` |
| --- | --- | --- | --- | --- |
| share `random` (incl. `fallback_random`) | 0.991 | 0.000 | 0.996 | 0.000 |
| share `map` | 0.000 | 0.999 | 0.000 | 1.000 |
| share `pheromone` | 0.009 | 0.001 | 0.004 | 0.000 |
| share `fidelity` | 0.000 | 0.000 | 0.000 | 0.000 |
| runs with any pheromone row | 1 | 1 | 1 | 0 |
| `map` rows after first departure | | 11,594 | | 3,706 |
| `map` reached share after first departure | | 0.26 % | | 0.43 % |
| map target distance, mean | | 2.45 m | | 1.45 m |
| `n_queries` per run | | 255.9 | | 98.1 |
| `n_switch_on_travel` per run | | 250.7 | | 93.8 |
| `n_map_arrivals` per run | | 4.42 | | 4.14 |

Table 1. Branches and reached rate. Why: it shows what each arm does at the nest.

Source keys: `trip_table.<set>|<arm>|random`. Figure: `results/real/S4/fig_branch_shares.png`, panel random (100 / 100).

How to read Table 1:

- Random food leaves no pheromone. Both arms use one branch on over 99 % of departures. [E]
- So the contrast is pure: map heading against a random wall point. [E]
- The map target is reached on 0.43 % of rows after first departure. 96 % of queries end in a switch on the way. [E]
- Caveat on `reached`: `targets_reached_share` in `runs.csv` counts all rows and is higher (0.022 on s2001, `runs.csv` line 1334). Most reached rows are first departures. [E for the value, I for "most"]
- So the map gives a heading only, in both sets (D-068, `DESIGN.md` line 580). [E]
- The reached share is low in all six `qmap` cells, improving cells included. It does not separate this cell. [E]
- S4 targets are nearer: 1.45 m vs 2.45 m. Fewer pickups give the map fewer far points. [E for the distance, I for the reason]

## 3. No collapse regime in either set (evidence)

| Reading, random | S3 | S4 |
| --- | --- | --- |
| collapse line X, items | 125.84 | 37.15 |
| `cpfa` flagged runs | 1 (s2014) | 0 |
| `qmap` flagged runs | 0 | 0 |
| `cpfa` pheromone runs | 1 (s2014, 67 items) | 1 (s2014, 91 items) |
| paired difference, all seeds | +5.46 | +0.30 |
| paired difference without s2014 | +2.69 (49 seeds) | +0.76 (49 seeds) |
| paired standard deviation | 22.39 | 11.91 |

Table 2. Collapse readings. Why: the collapse route that drives other cells is absent here.

Source keys: `collapse.<set>|random.X_d`, `q3_tuning_vs_eval.random.S3_cells`, `collapse.S4|random.per_arm`, `collapse.S4|random.by_pheromone_use`, `collapse.S4|random.width`. S3 s2014 values: `results/real/S3/root_cause.md` §3.1.

- S3 random gain: +2.82 items from s2014, +2.64 from 49 other seeds. [E]
- In S4 the s2014 `cpfa` pheromone run scores 91, above its arm's no-pheromone mean 61.9. It no longer hurts. [E]
- On 49 seeds without pheromone: +0.76 items, 1.2 % of the 61.9 base. [E]
- S3 on 49 seeds: +2.69 items, 1.3 % of the 206.9 base. [E]
- In percent the healthy-seed effect is about the same in both sets. [E, point values]
- So the S3 verdict leaned on one collapse pair. S4 has none to lean on. [I]

## 4. Where the S4 time goes (evidence)

| Reading, quiet seeds, random | S3 `cpfa` | S3 `qmap` | S4 `cpfa` | S4 `qmap` |
| --- | --- | --- | --- | --- |
| seeds | 48 | 48 | 49 | 49 |
| `collected` per run | 209.8 | 212.3 | 61.9 | 62.7 |
| trips per run | 256.0 | 256.0 | 98.5 | 98.0 |
| items per trip | 0.820 | 0.829 | 0.629 | 0.640 |
| out leg, s | 38.1 | 37.7 | 65.2 | 62.5 |
| return leg, s | 36.2 | 36.5 | 141.0 | 143.8 |
| `travel_s` per trip | 29.1 | 29.6 | 96.4 | 96.3 |
| `collision_s` per trip | 4.4 | 4.5 | 30.3 | 30.5 |

Table 3. Trip budget. Why: it locates the S4 loss of items.

Source keys: `trip_table_quiet_seeds.<set>|<arm>|random`. All-seed values: `trip_table.<set>|<arm>|random` (same shape, return leg 137.8 and 143.4 s in S4).

- The small nest roughly quadruples the return leg: 36 → 141 s. [E]
- The out leg grows less: 38 → 65 s. [E]
- `collision_s` per trip rises about 7 times: 4.4 → 30.3 s. [E]
- The map shortens the out leg by 2.7 s in S4. The return leg is 2.7 s longer in `qmap`. They cancel. [E]
- So the map acts where only a third of the trip is spent. [E for the shares, I for "acts"]
- Crowding at the small nest causes the return-leg rise. [I, supported by `collision_s`]
- `qmap` keeps +1.7 % items per trip on quiet seeds. Trips fall 0.5 %. Net +1.2 % (+0.76 items). [E, point values, no interval]

## 5. Claim register

| # | Claim | Tag | Path or key |
| --- | --- | --- | --- |
| 1 | Verdict `not resolved`, +0.48 % [−4.65, +5.75] | E | `S4/improvement.csv` |
| 2 | S3 +2.64 % lies inside the S4 interval | E | both `improvement.csv` |
| 3 | Both arms use one branch on over 99 % of departures | E | `trip_table.*|random.share_*_mean`, `runs/S4/*_random_*/queries.csv` |
| 4 | Map reached share 0.43 % in S4, 0.26 % in S3 | E | `...map_reached_share`, `queries.csv` `reached` |
| 5 | Low reached share is common to all cells, so not the cause | E | `trip_table.*|qmap|*.map_reached_share` |
| 6 | S4 random has no flagged run and no `qmap` pheromone run | E | `collapse.S4|random.per_arm` |
| 7 | Half the S3 gain came from s2014 | E | `q3_tuning_vs_eval.random.S3_cells` |
| 8 | Healthy-seed effect about 1.2 to 1.3 % in both sets | E | Table 2, point values |
| 9 | Return leg grows about fourfold in S4 | E | `trip_table_quiet_seeds.*|random.return_leg_s_mean` |
| 10 | Map out-leg saving cancels against a longer return leg | E | Table 3 |
| 11 | The map cannot act on the return leg | I | DESIGN §3.1, map sets the out-leg heading |
| 12 | Nest crowding causes the return-leg rise | I | `collision_s` per trip, Table 3 |
| 13 | The S3 verdict leaned on one collapse pair | I | claim 7 |
