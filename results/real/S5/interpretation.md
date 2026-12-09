# S5 interpretation memo: cause split of the qmap gain (RQ3) and S3 replication (RQ1)

Written 2026-12-08 by data-analyst, from saved files only. No run was made for this memo.

## 0. Conclusion

**On powerlaw and clustered, skipping the pheromone branch alone (C1) gives a gain. The map heading on top (C2) adds no resolved gain. Powerlaw is case A, clustered is "other", random has no gain to explain.**

```
qmap gain over cpfa  =  skip part (C1: qmap-nomap - cpfa)  +  map part (C2: qmap - qmap-nomap)
powerlaw                 gain                                  none
clustered                gain                                  not resolved   -> "other"
random                   none                                  not resolved   -> random line
```

- Words: `results/real/S5/verdict.json` `primary_family_RQ3`, `results/real/S5/analyze_log.txt` lines 1 to 6.
- R1 (qmap vs cpfa, S3 rules): random not resolved, powerlaw not resolved, clustered improves (`analyze_log.txt` lines 7 to 9).
- Two of three S3 words did not repeat. Clustered improves now. By `R1_reading`, the S3 clustered "not resolved" was a pair-count limit.

## 1. Why S5 was run

- Question: RQ3 in `RQ.md`. "Does the effect come from target choice or from the departure-rule change?"
- Why it matters: D-085 escalated a finding to the owner. The gain may come from skipping the pheromone branch, not from new ground. S5 tests that with a pre-registered ablation.
- Second job: a powered replication of the S3 contrast on new seeds (RQ1, H3 in `prereg/S5_ablation.json`).
- Decisions: D-092 (size, arms, seeds), D-094 (run now), D-095 (precheck readings).

## 2. Data used

| Item | Value | Source |
| --- | --- | --- |
| Set | S5, real runs, `mock` 0 | `verdict.json` |
| Arms | `cpfa`, `qmap`, `qmap-q0`, `qmap-q1`, `qmap-nomap` | `prereg/S5_ablation.json` `arms.list` |
| Seeds | random 4001 to 4210 (210), powerlaw 4001 to 4100 (100), clustered 4001 to 4390 (390). New block | prereg `seeds` |
| Runs | 3,500 kept, 0 failed. Check: 3,468 PASS, 32 WARN, 0 FAIL | `precheck.json`, `run_log.txt` line 11 |
| Precheck | `set_state` checked, no state fired | `precheck.json` |
| Verdict | `set_state` complete, every contrast at full pair count | `verdict.json` |
| Build | one commit `1204c84`, `git_dirty` 0, code v7 | `run_log.txt` line 2 |
| Gates | S0v2 15 of 15 equal, S3 replay 18 cells PASS, nomap smoke 3 cells PASS | `run_log.txt` lines 6 to 8 |
| Metric | `collected` at 720 s, paired by seed | prereg `primary_metric` |

## 3. What was done

1. The main session ran the 3,500 runs and the tools (`run_log.txt`). This memo reads their saved outputs.
2. Read each C1 and C2 word from `verdict.json`. The rules are prereg `decision_rule.primary_family_RQ3` (level 0.9917, line_d).
3. Mapped each powerlaw and clustered word pair to `outcome_table` A to E. A pair that matches no case is "other", written as found. Random is read on its own `outcome_table.random` line.
4. Read R1 against `results/real/S3/verdict.json` by `outcome_table.R1_reading`.
5. Listed report-only quantities. They carry no word.
6. Wrote one root-cause memo per "not resolved" word and per "other" pair (G3, repo `CLAUDE.md` "each fail gets a root-cause memo").
7. Pair counts in §7 are hand arithmetic on saved numbers. They are planning estimates, not results. §10 asks for a scripted check.

## 4. Primary family (RQ3): words and outcome-table case per distribution

Purpose: split the qmap gain into its two parts and name the case.

Rules (prereg `decision_rule.primary_family_RQ3.words`):

- gain: `ci_low > 0`. loss: `ci_high < 0`.
- none: read only if neither holds, and the interval lies inside ±line_d.
- Any other interval: not resolved.
- Interval: paired percentile bootstrap at level 0.9917 (Bonferroni over 6 intervals).

Values from `results/real/S5/contrasts.csv`, rounded to 2 decimals. Unit: items.

| Contrast | Distribution | Pairs | Paired mean | 0.9917 interval | line_d | Word |
| --- | --- | --- | --- | --- | --- | --- |
| C1 skip (qmap-nomap - cpfa) | random | 210 | 0.00 | [0.00, 0.00] | 2.03 | none |
| C1 skip | powerlaw | 100 | 8.28 | [4.40, 12.76] | 20.59 | gain |
| C1 skip | clustered | 390 | 12.65 | [9.96, 15.53] | 8.35 | gain |
| C2 map (qmap - qmap-nomap) | random | 210 | -0.40 | [-2.51, 1.71] | 2.03 | not resolved |
| C2 map | powerlaw | 100 | 2.30 | [-10.65, 15.20] | 20.59 | none |
| C2 map | clustered | 390 | 3.36 | [-1.69, 8.47] | 8.35 | not resolved |

### 4.1 Case per distribution

| Distribution | C1, C2 | Case | Prereg meaning |
| --- | --- | --- | --- |
| powerlaw | gain, none | **A** | "the gain is the pheromone skip. The method acts as a recruitment throttle" |
| clustered | gain, not resolved | **other** | matches no case A to E. Written as found (§7.3) |
| random | none, not resolved | **random line**, C2 reading not listed | see below (§7.1) |

Why clustered is "other":

- A needs C2 none. C2 is not resolved.
- B needs C1 none or not resolved. C1 is gain.
- C needs C2 gain. D needs C2 loss.
- E needs C1 not resolved. C1 is gain.
- The prereg forbids rereading a word (`outcome_table.other`). So the pair stays "other".
- As found: the skip part is a gain. The map part is not separated from 0 and not shown inside ±line_d.

Random, read on `outcome_table.random`:

- C1 none matches the expectation "C1 is expected near 0". In fact every one of the 210 paired differences is 0 (`verdict.json`).
- The random line lists two C2 readings: gain, or none. C2 is not resolved. Neither listed reading applies. It is written as found, with a root-cause memo (§7.1).

## 5. R1 replication against the S3 words

Purpose: test H3, "the S3 words of qmap vs cpfa repeat on seeds never run before".

Rule: exactly `prereg/S3_eval.json`. 95 % paired percentile bootstrap of the improvement. improves `ci_low > 0`, worse `ci_high < 0`, else not resolved.

| Distribution | S3 pairs | S3 improvement % [95 %] | S3 word | S5 pairs | S5 improvement % [95 %] | S5 word |
| --- | --- | --- | --- | --- | --- | --- |
| random | 50 | 2.64 [0.19, 6.33] | improves | 210 | -0.19 [-0.92, 0.54] | not resolved |
| powerlaw | 50 | 12.58 [2.92, 24.36] | improves | 100 | 6.11 [-0.56, 13.76] | not resolved |
| clustered | 50 | 6.43 [-3.18, 17.98] | not resolved | 390 | 13.77 [9.31, 18.59] | improves |

Same contrast in items (paired mean, 95 % interval):

| Distribution | S3 | S5 |
| --- | --- | --- |
| random | 5.46 [0.40, 12.64] | -0.40 [-1.95, 1.14] |
| powerlaw | 21.02 [5.24, 37.36] | 10.58 [-1.03, 22.50] |
| clustered | 7.98 [-4.18, 20.74] | 16.02 [11.13, 20.96] |

Sources: `results/real/S3/improvement.csv`, `results/real/S5/improvement.csv`, rounded to 2 decimals.

Reading by `outcome_table.R1_reading`:

- Clustered improves. Prereg reading: "the S3 not resolved was a pair-count limit".
- `R1_reading` gives no reading for random and powerlaw. H3 fails there: the S3 words did not repeat.
- Random: the S5 95 % interval in items ends at 1.14. The S3 point value 5.46 lies outside it.
- Powerlaw: the S5 interval [-1.03, 22.50] still holds the S3 point value 21.02. S5 does not exclude it.
- S3 and S5 words are not pooled and S3 words are not changed (prereg `set_role`).
- Root-cause memos: random §7.4, powerlaw §7.5.

## 6. Report-only quantities (no words)

All rows here are **report-only**. They carry no word and change no word (prereg `binding_order` 5).

### 6.1 Report-only pairs (paired mean, 95 % interval, items)

Source: `results/real/S5/contrasts.csv` rows 8 to 19, rounded to 2 decimals.

| Pair | Meaning (prereg note) | random | powerlaw | clustered |
| --- | --- | --- | --- | --- |
| qmap-q1 - qmap | dose of the skip, with the map | 0.20 [0.00, 0.53] | 19.53 [12.36, 27.49] | 19.59 [16.69, 22.63] |
| qmap-q0 - cpfa | map heading, no skip | -0.60 [-2.25, 1.01] | 1.91 [-11.43, 15.37] | 2.76 [-3.08, 8.53] |
| qmap-q1 - qmap-q0 | skip dose inside the map arms | 0.40 [0.00, 1.07] | 28.20 [18.06, 39.26] | 32.85 [28.39, 37.54] |
| qmap-nomap - qmap-q0 | skip without map vs map without skip | 0.60 [-1.01, 2.25] | 6.37 [-5.10, 18.20] | 9.90 [5.02, 14.84] |

Observed paired standard deviation of the primary contrasts, beside the stand-in sqrt(2) × sigma_cpfa:

| Contrast | random | powerlaw | clustered |
| --- | --- | --- | --- |
| sigma_cpfa (`sigma_control`) | 7.44 | 52.01 | 41.64 |
| stand-in sqrt(2) × sigma_cpfa (hand) | 10.52 | 73.55 | 58.88 |
| C1 observed paired standard deviation | 0.00 | 15.93 | 20.91 |
| C2 observed paired standard deviation | 11.56 | 48.98 | 38.08 |

- The stand-in was conservative for C1 everywhere and for C2 on powerlaw and clustered.
- On random, the C2 observed value (11.56) is above the stand-in (10.52). §7.1 shows why this matters.

Unadjusted 95 % intervals of the primary contrasts (`report_ci_low`, `report_ci_high`):

| Contrast | random | powerlaw | clustered |
| --- | --- | --- | --- |
| C1 | [0.00, 0.00] | [5.35, 11.55] | [10.64, 14.75] |
| C2 | [-1.95, 1.14] | [-7.38, 11.93] | [-0.30, 7.11] |

### 6.2 Collapse counts and sign tests

Collapse flag: `collected < X_d`, with X_d = 0.6 × mean `cpfa` collected on seeds with no pheromone use (D-047). Source: `verdict.json` `report_only.collapse`.

| Distribution | X_d | cpfa | qmap | qmap-q0 | qmap-q1 | qmap-nomap |
| --- | --- | --- | --- | --- | --- | --- |
| random (210 seeds) | 127.13 | 0 | 0 | 0 | 0 | 0 |
| powerlaw (100 seeds) | 120.90 | 22 | 12 | 18 | 0 | 15 |
| clustered (390 seeds) | 86.73 | 116 | 30 | 113 | 0 | 36 |

Exact one-sided sign test against `cpfa` on discordant seeds (cpfa only / arm only, p):

| Arm | powerlaw | clustered |
| --- | --- | --- |
| qmap | 17 / 7, p 0.032 | 103 / 17, p 1.7e-16 |
| qmap-q0 | 16 / 12, p 0.29 | 74 / 71, p 0.43 |
| qmap-q1 | 22 / 0, p 2.4e-07 | 116 / 0, p 1.2e-35 |
| qmap-nomap | 7 / 0, p 0.0078 | 80 / 0, p 8.3e-25 |

- Random: 0 discordant seeds in every arm. Counts only (fewer than `min_discordant` 5).
- Pattern: every arm with the skip has fewer collapses than `cpfa`. The arm with the map and no skip (`qmap-q0`) does not.

### 6.3 Branch shares (mean share of departure decisions)

Source: `verdict.json` `report_only.branch_shares`, rounded to 3 decimals.

| Distribution | Arm | random | map | pheromone | fidelity |
| --- | --- | --- | --- | --- | --- |
| random | cpfa | 1.000 | 0.000 | 0.000 | 0.000 |
| random | qmap | 0.000 | 0.999 | 0.001 | 0.000 |
| random | qmap-q0 | 0.000 | 0.999 | 0.001 | 0.000 |
| random | qmap-q1 | 0.000 | 1.000 | 0.000 | 0.000 |
| random | qmap-nomap | 1.000 | 0.000 | 0.000 | 0.000 |
| powerlaw | cpfa | 0.908 | 0.000 | 0.089 | 0.002 |
| powerlaw | qmap | 0.000 | 0.954 | 0.044 | 0.002 |
| powerlaw | qmap-q0 | 0.000 | 0.932 | 0.066 | 0.002 |
| powerlaw | qmap-q1 | 0.000 | 0.999 | 0.000 | 0.001 |
| powerlaw | qmap-nomap | 0.945 | 0.000 | 0.053 | 0.002 |
| clustered | cpfa | 0.836 | 0.000 | 0.158 | 0.006 |
| clustered | qmap | 0.000 | 0.920 | 0.075 | 0.005 |
| clustered | qmap-q0 | 0.000 | 0.875 | 0.118 | 0.006 |
| clustered | qmap-q1 | 0.000 | 0.996 | 0.000 | 0.004 |
| clustered | qmap-nomap | 0.909 | 0.000 | 0.087 | 0.005 |

- `qmap-nomap` has map share 0 and random share above 0 everywhere. The arm ran without the map (`precheck.json` `nomap_not_engaged` empty).
- On random, `cpfa` and `qmap-nomap` shares are equal to every printed digit. This fits the 210 zero differences of C1 random.
- Pheromone share falls with the skip dose: `cpfa` and `qmap-q0` highest, `qmap` and `qmap-nomap` middle, `qmap-q1` 0.

### 6.4 Random cross-check: qmap-q0 vs qmap per seed

- Prereg expectation: equal per seed on random (S2 main_QMap random 0.0).
- Found: `verdict.json` `random_cross_check_q0_vs_qmap` lists seeds **4081 and 4103**. All other 208 seeds are equal.
- At those two list positions (index 80 and 102), qmap - cpfa reads -5 and -40. qmap-q0 - cpfa reads -25 and -62. So qmap - qmap-q0 is +20 and +22 (hand subtraction).
- The position-to-seed match assumes the lists run in seed order 4001 upward. The cross-check key and the only two differing positions agree with that.
- qmap-q1 - qmap is also nonzero only at the same two positions (15 and 27).
- Collapse is 0 in every random arm. These two seeds are not collapses.
- Likely cause (may): on random, `qmap` and `qmap-q0` still use the pheromone branch rarely (shares 0.001). On a seed where a pheromone exists, the QMap level changes one departure. After that the runs diverge. This is consistent with all three QMap levels differing on the same two seeds only. Not verified per run.

## 7. Root-cause memos

One memo per "not resolved" word and per "other" pair (G3). Five memos:

| Memo | Word or pair | Short cause |
| --- | --- | --- |
| 7.1 | C2 random, not resolved | true effect near 0. Observed paired standard deviation above the stand-in, so "none" is out of reach at any pair count |
| 7.2 | C2 clustered, not resolved | the map part is small (3.36 items). N was sized for 7.98 items |
| 7.3 | clustered pair (gain, not resolved), other | the C2 word of 7.2 |
| 7.4 | R1 random, not resolved | the S3 random gain did not repeat. S5 interval excludes the S3 point value |
| 7.5 | R1 powerlaw, not resolved | point value about half of S3. The map heading adds spread, not mean |

Pair-count formula, as prereg `seeds.why_these_N`:

```
pairs = (m · paired_sd / effect)^2
m = 2.8    at level 0.95   (80 % power, alpha 0.05 two-sided)
m = 3.48   at level 0.9917 (2.64 + 0.84, prereg)
```

All pair counts below are hand arithmetic on saved numbers. They are planning estimates, not results (§10, request 1).

### 7.1 C2 random: not resolved

Numbers (`verdict.json`, C2_map random):

- Paired mean -0.40 items. Interval at 0.9917: [-2.51, 1.71].
- line_d 2.03. Observed paired standard deviation 11.557. Pairs 210.
- Not gain (`ci_low` < 0). Not loss (`ci_high` > 0). Not none (`ci_low` -2.51 is below -2.03).

Pairs needed:

- For gain or loss at the observed mean 0.4048:
  - pairs = (3.48 · 11.557 / 0.4048)^2
  - pairs ≈ 9,873 (scripted, M5-11; hand value 9,870)
- For none, normal approximation. Half-width ≈ 2.64 · sd / sqrt(N). line_d = 2.8 · sqrt(2) · sigma_cpfa / sqrt(N).
  - Both shrink with sqrt(N). So N cancels.
  - none needs, even at mean 0: sd ≤ 2.8 · sqrt(2) · 7.436 / 2.64
  - limit ≈ 11.15. Observed 11.557 is above it.
  - So "none" cannot be read at any N with this spread.
  - Check: observed half-width (1.71 + 2.51) / 2 ≈ 2.11, above line_d 2.03.

Most likely cause, with evidence:

1. C1 random is 0 on all 210 seeds. So `qmap-nomap` equals `cpfa` per seed on random. C2 random is then the same data as R1 random (qmap - cpfa). Both have paired mean -0.40476 (`verdict.json`).
2. The true map effect on random is small. The R1 95 % interval in items is [-1.95, 1.14].
3. Pairing gives no gain in precision here. The map heading takes 0.999 of departures in `qmap` (§6.3). So a `qmap` run may stop tracking the `cpfa` run of the same seed. Observed 11.557 is above the independent-run stand-in 10.52.
4. Prereg gap: `noise_line.sigma_diff_note` calls the stand-in conservative. On random it was not. The "none" rule leaves room only up to about 1.06 × the stand-in (2.8 / 2.64). This is a design limit of the frozen rule, not a run fault.

### 7.2 C2 clustered: not resolved

Numbers (`verdict.json`, C2_map clustered):

- Paired mean 3.36 items. Interval at 0.9917: [-1.69, 8.47].
- line_d 8.35. Observed paired standard deviation 38.079. Pairs 390.
- Not gain (`ci_low` < 0). Not none (`ci_high` 8.47 is above line_d 8.35).
- The unadjusted 95 % interval [-0.30, 7.11] also holds 0.

Pairs needed:

- For gain at the observed mean 3.3615:
  - pairs = (3.48 · 38.079 / 3.3615)^2
  - pairs ≈ 1,554
  - Planned: 387 pairs, for an effect of 7.98 at paired standard deviation 45.08 (prereg `why_these_N`).
- For none at the observed mean, normal approximation:
  - none needs 3.3615 + 2.64 · 38.079 / sqrt(N) ≤ 2.8 · sqrt(2) · 41.636 / sqrt(N)
  - (164.87 - 100.53) / sqrt(N) ≥ 3.3615
  - N ≤ about 366
  - At N 390, "none" needed a mean below about 3.26. The mean was 3.36.
  - More pairs at this mean move the word toward gain, never toward none.

Most likely cause, with evidence:

1. The map part is small. Paired means add: R1 16.02 = C1 12.65 + C2 3.36 (identity of paired means, `contrasts.csv`, `improvement.csv`).
2. N was sized for the whole qmap - cpfa effect (7.98), not for one part of it (prereg `why_these_N` "Limit").
3. The map alone does little on clustered: `qmap-q0` - `cpfa` is 2.76 [-3.08, 8.53]. Collapses 113 vs 116, sign test p 0.43 (§6.1, §6.2).
4. With the skip, the map may add a little: collapses `qmap` 30 vs `qmap-nomap` 36 (report-only, no test between these two arms). May: the map heading helps only after the skip removes pheromone pile-ups. Not tested.
5. The map heading adds spread: C2 paired standard deviation 38.08 vs C1 20.91.

### 7.3 Clustered pair (C1 gain, C2 not resolved): other

- As found: the skip part is a gain, 12.65 [9.96, 15.53]. The map part is not separated: 3.36 [-1.69, 8.47].
- Nearest cases: A (needs C2 none) and C (needs C2 gain). The prereg forbids a reread. The pair stays "other".
- Cause: the C2 word, §7.2.
- What would place it: a new criteria file on a new seed block for C2 clustered (about 1,554 pairs for gain at the observed mean, hand). S5 is not extended (prereg `seeds.no_extension`).

### 7.4 R1 random: not resolved

Numbers (`results/real/S5/improvement.csv`, random):

- Improvement -0.19 % [-0.92, 0.54]. In items -0.40 [-1.95, 1.14].
- Line (`detectable_diff`) 2.03 items. Observed paired standard deviation 11.557 (same data as C2 random, §7.1).
- S3: improves, 5.46 items [0.40, 12.64] on 50 pairs (`results/real/S3/improvement.csv`).

Pairs needed (level 0.95, m = 2.8):

- At the S3 point value 5.46:
  - pairs = (2.8 · 11.557 / 5.46)^2
  - pairs ≈ 35. S5 had 210. So S5 had ample power for the S3 effect.
- At the observed mean 0.4048:
  - pairs = (2.8 · 11.557 / 0.4048)^2
  - pairs ≈ 6,391 (scripted, M5-11; hand value 6,390)

Most likely cause, with evidence:

1. The true random effect is below the S3 point value. The S5 95 % interval ends at 1.14 items, below 5.46.
2. The S3 random word may have rested on a few seeds. The S3 list holds one difference of 141 items (seed 2014, `results/real/S3/verdict.json`). With 50 pairs, that one seed moves the mean by 141 / 50 ≈ 2.8 items (hand).
3. S3 control spread was larger: sigma_cpfa random 21.70 in S3 vs 7.44 in S5 (`sigma_s1`). S3 paired standard deviation 22.39 (prereg `why_these_N`) vs S5 11.56. May: S3 held one or more outlier seeds that S5 does not. Not checked per seed (§10, request 3).
4. No collapse in any S5 random arm (§6.2). The collapse mechanism of powerlaw and clustered does not act here.

### 7.5 R1 powerlaw: not resolved

Numbers (`results/real/S5/improvement.csv`, powerlaw):

- Improvement 6.11 % [-0.56, 13.76]. In items 10.58 [-1.03, 22.50].
- Line (`detectable_diff`) 20.59 items.
- S3: improves, 21.02 items [5.24, 37.36] on 50 pairs.
- The R1 paired standard deviation is not saved. Normal approximation from the saved interval:
  - sd ≈ sqrt(100) · (22.50 + 1.03) / (2 · 1.96)
  - sd ≈ 60.0 (hand, approximate. §10, request 2)

Pairs needed (level 0.95, m = 2.8, sd ≈ 60.0):

- At the S3 point value 21.02: pairs = (2.8 · 60.0 / 21.02)^2 ≈ 64.
- At the observed mean 10.58: pairs = (2.8 · 60.0 / 10.58)^2 ≈ 252.

Most likely cause, with evidence:

1. The observed mean (10.58) is about half the S3 point value (21.02). S5 does not exclude 21.02. At 80 % power, a true 21.02 still misses one time in five.
2. The S3 point value may be high. It came from 50 pairs with a wide interval [5.24, 37.36]. A word read as "improves" tends to carry a point value above the true one. Inference, not tested.
3. The map heading adds spread, not mean, on powerlaw:
   - R1 10.58 = C1 8.28 + C2 2.30 (identity of paired means).
   - C1 resolves (gain) at paired standard deviation 15.93. Most C1 differences are 0 (`verdict.json`).
   - C2 adds a paired standard deviation of 48.98 and a mean of 2.30 (word none).
   - So the qmap - cpfa contrast carries the skip gain inside a noise level about four times larger.
4. Heavy tails from collapse seeds: `cpfa` collapses on 22 of 100 seeds, `qmap` on 12 (sign test p 0.032). C2 powerlaw differences run from -121 to 115 items. A few seeds move the mean.

## 8. What answers RQ3 now, and what stays open

RQ3: "Does the effect come from target choice or from the departure-rule change?"

Answered now:

- Powerlaw: the departure-rule change. Case A. The skip alone is a gain (8.28 items). The map heading on top is none, inside ±20.59 items.
- Clustered: the skip alone is a gain (12.65 items). It is most of the qmap gain (16.02 items). The map part (3.36 items) is not separated. Pair "other".
- Report-only support, no word: more skip means more collected and fewer collapses (§6.1, §6.2). `qmap-q1` collapses on 0 seeds in every distribution. The map without the skip (`qmap-q0`) shows no collapse drop.
- Random: no gain to explain. R1 random is not resolved, and C1 is 0 on every seed.

Still open:

- Whether the map heading adds anything on clustered (§7.2, §7.3).
- Why the S3 random and powerlaw words did not repeat beyond the causes in §7.4 and §7.5.
- `qmap-q1` is a report-only arm. Its higher collected is not a word (D-049 rejected QMap 1.0 as a tuning level).

Suggested RQ3 status: partly answered. `product-manager` decides the `RQ.md` edit. This memo does not edit `RQ.md`.

Next step per prereg `next`:

- Powerlaw (case A): "QMap level tuning or the equal-budget baseline set B1. The Mission line goes to the owner (D-085)".
- Clustered (other): the prereg gives no `next` for "other". It asks for the memo only (done, §7.3).
- Random: the random line gives no `next`.
- The Mission line stays with the owner (D-085). This memo does not decide it.

Options within the analysis remit (Fable picks and logs, repo `CLAUDE.md`):

| Option | What | Gain | Cost or risk |
| --- | --- | --- | --- |
| A | Follow case A `next`: B1 equal-budget baseline | tests whether a plain throttle on `cpfa` matches `qmap` | new prereg and runs. Does not answer the clustered map part |
| B | Follow case A `next`: QMap level tuning | `qmap-q1` report-only rows point that way | needs a new criteria file. QMap 1.0 was rejected for S2 (D-049). Must be pre-registered, not read from S5 |
| C | New criteria file, new seed block, C2 clustered only | could place the clustered pair | about 1,554 pairs × 2 arms (hand). Likely a small effect even if resolved |
| D | Stop here | RQ3 partly answered with saved evidence | clustered map part stays open |

## 9. Table for reuse by the site

Source: `results/real/S5/analyze_log.txt`, `results/real/S3/verdict.json`, `prereg/S5_ablation.json` `outcome_table`.

| Distribution | C1 word (skip) | C2 word (map) | Case | R1 word (S5) | S3 word |
| --- | --- | --- | --- | --- | --- |
| random | none | not resolved | random line (C2 reading not listed) | not resolved | improves |
| powerlaw | gain | none | A | not resolved | improves |
| clustered | gain | not resolved | other | improves | not resolved |

## 10. Requests back to the main session

These need a computation not in the saved files. This memo did not run it (`~/.claude/CLAUDE.md` "No local execution"). Each fits "Allowed locally" (saved CSV and JSON only, no model, one core).

1. Scripted check of the hand pair counts in §7 (9,870, 1,554, 366, 35, 6,390, 64, 252) and the stand-in values in §6.1. Input: `verdict.json`, `contrasts.csv`.
2. Exact paired standard deviation of R1 powerlaw (and R1 clustered) from `verdict.json` `replication_RQ1` `paired_differences`. §7.5 uses an approximation (about 60.0).
3. Per-seed check of S3 random outliers: which S3 seeds drive the S3 random sigma_cpfa of 21.70 and the paired mean of 5.46. Input: `results/real/runs.csv` set S3. Supports or drops §7.4 item 3.
4. Per-run check of seeds 4081 and 4103 (random): pheromone share per arm from `results/real/runs.csv` set S5. Supports or drops the §6.4 "may" cause.

## 11. M5-11 check results (2026-12-10)

Source: `results/real/S5/memo_checks.json` (script `memo_checks.py`, saved outputs only).

| Check | Memo | Scripted | Verdict |
| --- | --- | --- | --- |
| §6.1 values, §7 supporting numbers | as written | equal at 2 decimals | confirmed |
| §7 pair counts | 9,870 / 6,390 | 9,873 / 6,391 (full-precision inputs) | corrected, conclusions hold |
| §7 pair counts | 1,554 / 366 / 35 / 64 / 252 | 1,554 / 366 / 35 / 64 / 252 (rounded) | confirmed |
| R1 powerlaw paired sd | about 60.0 | 59.92 | confirmed |
| R1 clustered paired sd | not given | 50.01 | new |
| S3 random seed 2014 | diff 141, moves the mean by about 2.8 | diff 141; mean 5.46 with it, 2.69 without (shift 2.77); cpfa sd 21.70 with it, 8.04 without | confirmed, shift corrected to 2.77 |
| §6.4 random seeds 4081, 4103 | pheromone used rarely | `share_pheromone` above 0 only in qmap and qmap-q0 on these 2 seeds | supports the "may" cause; departures not traced |
