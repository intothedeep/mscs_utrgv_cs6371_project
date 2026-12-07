# S4 powerlaw: root cause of `not resolved`

- Author role: data-analyst. Date: 2026-11-17. Post hoc. The verdict stands (D-073).
- Index and shared method: `results/real/S3/root_cause.md`. This file holds the S4 powerlaw cell only.
- Numbers: `results/real/S3/root_cause_numbers.json` (run: `results/real/S3/run_log.txt` lines 663-666, exit 0, all self-checks clear).
- Every claim carries a tag: **[E]** evidence from a saved file, **[I]** inference.
- S3 powerlaw improved and has no memo. So the `verdict_plan.md` §6 `sensitivity_note.md` condition is met. That file is not written under M5-03.

## 0. Result

**The S3 gain came from `cpfa` collapses. In S4 a `cpfa` pheromone run costs only 5.5 items, so no run collapses and the gain source is gone.**

- Verdict: `not resolved`, −1.14 % [−8.55, +7.00], 50 pairs (`results/real/S4/improvement.csv` row `powerlaw`). [E]
- S3 powerlaw: `improves`, +12.58 % [+2.92, +24.36] (`results/real/S3/improvement.csv`). [E]
- Root cause, part 1: in S3, 12 `cpfa`-only collapses gave +25.12 of the +21.02 items. [E]
- Root cause, part 2: in S4 no run in either arm falls below the collapse line. [E]
- Root cause, part 3: the small nest drops healthy `cpfa` runs from 201 to 73 items. Pheromone runs drop only from 87 to 67. [E]
- Root cause, part 4: off the collapse regime the map gives about nothing on powerlaw, in any set (−2.15 S3, −0.82 S4 items). [E]
- Why the collapse vanishes: the whole run is already nest-bound, so pheromone crowding adds little. [I]

```
Mean paired difference qmap − cpfa, powerlaw, by collapse group (contribution, items)
(keys q3_tuning_vs_eval.powerlaw.S3_cells, collapse.S4|powerlaw.by_collapse_flag)

                         S3 (X = 120.74)          S4 (X = 43.74)
 only cpfa collapsed     ████████████▌ +25.12     (0 seeds)  0
 both collapsed          █ +1.94                  (0 seeds)  0
 only qmap collapsed     ██▎ −4.58                (0 seeds)  0
 neither collapsed       ▋ −1.46 (34 seeds)       ▍ −0.82 (50 seeds)
                         ─────────────            ─────────────
 total                   +21.02                   −0.82
```

- Caption: Figure 1 compares the gain source in both sets. Why: the S3 source is empty in S4.
- Collapse line X = 0.6 · mean `collected` of the set's own `cpfa` runs with no pheromone. Post hoc (`collapse.<set>|powerlaw.X_d`). [E]

## 1. Why, and the data

- Why: the repo-root `CLAUDE.md` (2026-11-11) asks for a root cause for each non-improving cell. `verdict_plan.md` §6 names this path.

| File | What it gives | Kind |
| --- | --- | --- |
| `results/real/S4/improvement.csv`, `results/real/S3/improvement.csv` | verdicts, intervals, detectable sizes | verdict files |
| `results/real/runs.csv`, sets S2, S3, S4, powerlaw | `collected`, `share_*`, `layout_sha`, trip columns | real, 260 rows |
| `runs/S4/*_powerlaw_*/queries.csv`, `runs/S3/*_powerlaw_*/queries.csv` | `branch`, `reached`, `dist_m` per departure | real, 200 files |
| `runs/S4/*_powerlaw_*/points.csv` | pickup times for the leg split | real |
| `runs/S4/*_qmap_powerlaw_*/manifest.json` `params` | `n_switch_on_travel`, `n_map_arrivals` | real |
| `results/real/S4/fig_branch_shares.png` | branch shares, both arms | figure from `runs.csv` `share_*` |

- Branch-share chain: `tools/collect_runs.py` lines 104-108 count `queries.csv` `branch` rows per run. That fills `runs.csv` `share_*`. The figure and JSON `share_*_mean` average those per-run shares. [E]
- Reached rate: read from `queries.csv` `reached`, `map` rows with `t_s` ≥ 1.0 only. First departures drop out. [E]

## 2. Branch shares and reached rate

| Reading, powerlaw, all 50 seeds | S3 `cpfa` | S3 `qmap` | S4 `cpfa` | S4 `qmap` |
| --- | --- | --- | --- | --- |
| share `random` (incl. `fallback_random`) | 0.895 | 0.000 | 0.934 | 0.000 |
| share `map` | 0.000 | 0.961 | 0.000 | 0.978 |
| share `pheromone` | 0.101 | 0.037 | 0.063 | 0.020 |
| share `fidelity` | 0.004 | 0.002 | 0.003 | 0.002 |
| runs with any pheromone row | 15 | 11 | 10 | 8 |
| mean `share_pheromone` in those runs | 0.337 | 0.168 | 0.317 | 0.127 |
| `map` rows after first departure | | 10,140 | | 4,040 |
| `map` reached share after first departure | | 0.52 % | | 0.37 % |
| map target distance, mean | | 2.42 m | | 1.58 m |
| `n_queries` per run | | 226.8 | | 104.8 |
| `n_switch_on_travel` per run | | 221.2 | | 100.5 |
| `n_map_arrivals` per run | | 4.84 | | 4.08 |

Table 1. Branches and reached rate. Why: it shows how often each arm meets pheromone.

Source keys: `trip_table.<set>|<arm>|powerlaw`, `collapse.<set>|powerlaw.per_arm.*.share_pheromone_mean_in_pheromone_runs`. Figure: `results/real/S4/fig_branch_shares.png`, panel powerlaw (pheromone 6 / 2, map 98, random 93).

How to read Table 1:

- `qmap` cuts the pheromone share to about a third in both sets: 0.037 vs 0.101, 0.020 vs 0.063. [E]
- So the branch effect the method relies on survives in S4. [E]
- `cpfa` follows pheromone somewhat less in S4: 10 runs vs 15, share 0.063 vs 0.101. [E]
- The map target is reached on 0.37 % of S4 rows after first departure. 96 % of queries end in a switch on the way. [E]
- So the map gives a heading only, in both sets (D-068, `DESIGN.md` line 580). [E]
- The reached share is low in all six `qmap` cells, improving cells included. It does not separate this cell. [E]
- The larger change is what a pheromone run costs: 114.0 → 5.5 items (§3). [E]
- Caveat on `reached`: `targets_reached_share` in `runs.csv` counts all rows and is higher (0.022 on S4 `qmap` random s2001, `runs.csv` line 1334). Most reached rows are first departures. [E for the value, I for "most"]

## 3. A pheromone run no longer costs much (evidence)

| Reading, powerlaw | S3 `cpfa` | S3 `qmap` | S4 `cpfa` | S4 `qmap` |
| --- | --- | --- | --- | --- |
| `collected`, no pheromone | 201.2 | 203.5 | 72.9 | 70.9 |
| `collected`, pheromone runs | 87.3 | 133.5 | 67.4 | 71.6 |
| cost of a pheromone run | 114.0 | 70.0 | 5.5 | −0.8 |
| flagged runs (below X) | 14 | 4 | 0 | 0 |
| `collision_s` per trip, all runs | 6.5 | 4.6 | 24.1 | 24.6 |

Table 2. Cost of a pheromone run. Why: it shows the collapse regime is gone in S4.

Source keys: `collapse.<set>|powerlaw.per_arm`, `trip_table.<set>|<arm>|powerlaw.collision_s_per_trip_overlaps_other_columns`.

| Same-layout check (`layout_sha` equal in S3 and S4) | value |
| --- | --- |
| powerlaw seeds with the same layout | 27 |
| S3 `cpfa` flagged seeds among them | 11 |
| of those, flagged again in S4 | 0 |
| of those, with pheromone rows in S4 | 5 (2026, 2032, 2034, 2039, 2044) |

Table 3. Same layout, both sets. Why: it removes layout as an explanation.

Source key: `layout_S3_vs_S4.powerlaw`.

- On the same food layout, 5 `cpfa` runs follow pheromone again in S4. None collapses. [E]
- So the S4 setting removes the collapse, not the layout. [E for the counts, I for the cause]
- In S4 every run carries high `collision_s`: 24 s per trip against 6.5 in S3. [E]
- A nest-bound swarm loses little more when pheromone draws it together. [I]

## 4. Off the collapse regime the map gives nothing (evidence)

| Reading, quiet seeds, powerlaw | S3 `cpfa` | S3 `qmap` | S4 `cpfa` | S4 `qmap` |
| --- | --- | --- | --- | --- |
| seeds | 29 | 29 | 36 | 36 |
| `collected` per run | 200.7 | 201.9 | 72.7 | 70.6 |
| trips per run | 247.4 | 249.6 | 110.1 | 107.5 |
| items per trip | 0.811 | 0.809 | 0.661 | 0.657 |
| out leg, s | 40.8 | 40.8 | 62.8 | 63.7 |
| return leg, s | 35.1 | 34.8 | 122.5 | 123.1 |
| `travel_s` per trip | 28.3 | 27.9 | 82.7 | 86.5 |

Table 4. Trip budget on quiet seeds. Why: it isolates the map from pheromone.

Source keys: `trip_table_quiet_seeds.<set>|<arm>|powerlaw`. Quiet = neither arm flagged, no pheromone row in either arm.

| Healthy-seed paired difference, items | S2 tuning | S3 | S4 |
| --- | --- | --- | --- |
| seeds with no flag in either arm | 24 | 34 | 50 |
| mean `qmap` − `cpfa` | −2.83 | −2.15 | −0.82 |
| quiet seeds only (no pheromone either arm) | −3.05 (20 seeds) | +1.21 (29 seeds) | −2.08 (36 seeds, standard deviation 20.7) |

Table 5. Healthy-seed effect across sets. Why: it shows the off-collapse effect stays near zero.

Source keys: `q3_tuning_vs_eval.powerlaw.S2_cells`, `.S3_cells`, `collapse.<set>|powerlaw.width.mean_quiet`, `collapse.S4|powerlaw.width`.

- The map does not shorten the out leg on powerlaw, in S3 or S4. [E]
- In S4 the return leg is about twice the out leg. The map acts on the out leg only. [E for legs, I for "only"]
- `qmap` spends 3.8 s more travel per trip on quiet S4 seeds and makes 2.3 % fewer trips. [E, point values]
- The healthy-seed effect stays within about 3 items of zero in all three sets. Its sign depends on the seed set. [E]
- So powerlaw lost nothing the map controls. It lost the collapse it used to avoid. [I from Tables 2 and 5]

## 5. What the tuning seeds said (evidence)

- S2 tuning: −4.67 items on 30 seeds. Discordant collapses: 1 `cpfa`-only, 3 treatment-only (`q3_tuning_vs_eval.powerlaw.S2_cells`). [E]
- S3: +21.02 items. Discordant: 12 `cpfa`-only, 2 treatment-only. [E]
- `cpfa` flag rate rose from 3 of 30 to 14 of 50. Fisher p = 0.089 (`fisher_p_cpfa_flag_rate_S2_vs_S3`). [E]
- So the S3 gain rested on a collapse rate that is itself uncertain. [I]
- S4 has no collapse gap at all. Its healthy effect is small and negative, like S2's. [E]

## 6. Claim register

| # | Claim | Tag | Path or key |
| --- | --- | --- | --- |
| 1 | Verdict `not resolved`, −1.14 % [−8.55, +7.00] | E | `S4/improvement.csv` |
| 2 | S3 gain: +25.12 of +21.02 from 12 `cpfa`-only collapses | E | `q3_tuning_vs_eval.powerlaw.S3_cells` |
| 3 | No flagged run in S4, either arm | E | `collapse.S4|powerlaw.per_arm` |
| 4 | `cpfa` pheromone-run cost 114.0 in S3, 5.5 in S4 | E | `collapse.<set>|powerlaw.per_arm` |
| 5 | `qmap` cuts the pheromone share to about a third in both sets | E | `trip_table.*|powerlaw.share_pheromone_mean`, `runs/S4/*_powerlaw_*/queries.csv` |
| 6 | Map reached share 0.37 % in S4, 0.52 % in S3 | E | `...map_reached_share`, `queries.csv` `reached` |
| 7 | Low reached share is common to all cells, so not the cause | E | `trip_table.*|qmap|*.map_reached_share` |
| 8 | Same layouts that collapsed in S3 do not collapse in S4 | E | `layout_S3_vs_S4.powerlaw` |
| 9 | Healthy-seed effect near zero (−3.1 to +1.2 items) in S2, S3, S4, sign varies | E | Table 5 |
| 10 | The map does not shorten the powerlaw out leg | E | `trip_table_quiet_seeds.*|powerlaw` |
| 11 | Nest-bound crowding makes the pheromone cost small | I | `collision_s` per trip, Table 2 |
| 12 | The S3 powerlaw gain rested on an uncertain collapse rate | I | Fisher p 0.089 |
