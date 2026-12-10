# S4 sensitivity note: why random and powerlaw change words

- Author role: data-analyst. Date: 2026-11-17. Post hoc. No verdict is changed (D-073).
- Required by `results/real/S3/verdict_plan.md` §6: an S4 word differs from S3, and no S3 memo exists.
- Detail: [`root_cause_random.md`](root_cause_random.md), [`root_cause_powerlaw.md`](root_cause_powerlaw.md). Index: `results/real/S3/root_cause.md` (not in this package).
- Numbers: `results/real/S3/root_cause_numbers.json` (not in this package). Tags: **[E]** evidence from a saved file, **[I]** inference.

## 0. Result

**Both words change because S4 removes the `cpfa` collapse regime that the S3 gain partly rested on. The map's own effect stays near zero in both sets.**

| Distribution | S3 word, improvement | S4 word, improvement | S4 detectable size |
| --- | --- | --- | --- |
| random | `improves`, +2.64 % [+0.19, +6.33] | `not resolved`, +0.48 % [−4.65, +5.75] | 7.31 % |
| powerlaw | `improves`, +12.58 % [+2.92, +24.36] | `not resolved`, −1.14 % [−8.55, +7.00] | 10.70 % |

Table 1. Words per set. Why: it states the change this note explains.

Source: `results/real/S3/improvement.csv`, `results/real/S4/improvement.csv`. [E]

## 1. Why the words differ

| Reading, items | random S3 | random S4 | powerlaw S3 | powerlaw S4 |
| --- | --- | --- | --- | --- |
| paired difference, all 50 seeds | +5.46 | +0.30 | +21.02 | −0.82 |
| contribution of `cpfa`-only collapses | +2.82 (1 seed) | 0 | +25.12 (12 seeds) | 0 |
| paired difference, no-flag seeds | +2.69 (49) | +0.30 (50) | −2.15 (34) | −0.82 (50) |
| `cpfa` pheromone run vs no-pheromone mean | 67 vs 209.7 (s2014 only) | 91 vs 61.9 (s2014 only) | 87.3 vs 201.2 | 67.4 vs 72.9 |

Table 2. Gain source per set. Why: the collapse term is the part that disappears.

Source keys: `q3_tuning_vs_eval.<d>.S3_cells`, `collapse.S4|<d>.by_collapse_flag`, `collapse.<set>|<d>.per_arm.cpfa`. S3 random values: `root_cause.md` Table 6 and §3.1. [E]

1. Powerlaw: in S3, 12 `cpfa`-only collapses carried the whole gain. In S4 no run falls below the collapse line. [E]
2. Powerlaw: the small nest cuts healthy `cpfa` runs from 201.2 to 72.9 items. Pheromone runs fall only from 87.3 to 67.4. So a collapse costs little. [E]
3. Powerlaw: the same food layouts that collapsed in S3 (11 seeds) do not collapse in S4. 5 still follow pheromone (`layout_S3_vs_S4.powerlaw`). [E]
4. Random: half the S3 gain came from one `cpfa` pheromone pair, s2014. S4 has no such pair. [E]
5. Random: in percent, the no-flag effect is about the same in both sets (1.3 % S3, 1.2 % S4). The S3 point value lies inside the S4 interval. [E, point values]
6. Both: in S4 the return leg grows about fourfold (random 36 → 141 s, quiet seeds). The map sets only the out-leg heading. [E for legs, I for "only"]
7. Both: the map target is reached on 0.37 % to 0.43 % of rows after first departure. The same low rate holds in improving cells, so it does not explain the change. [E]
8. Cause of the vanished collapse: nest crowding binds every run in S4, so pheromone adds little (`collision_s` per trip 24 to 30 s, against 4 to 7 s in S3). [I]

## 2. What this means for the S3 words

- The S3 words stand. They are the pre-registered verdicts (D-073). [E]
- The S3 powerlaw gain depends on a collapse rate that S2 did not show (3 of 30 vs 14 of 50, Fisher p 0.089). [E]
- So the S3 powerlaw gain is setting-dependent, not a general effect of the map. [I]
