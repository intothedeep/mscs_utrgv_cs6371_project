# S1 headroom memo (M2-11)

- Task: `TASKS.md` M2-11 → M2 → RQ1.
- Author role: data-analyst. Date: 2026-11-16.
- Status: report-only. It changes no criterion, no DESIGN line and no D-row.

## 0. Conclusion

**No search/travel action fires, so `dist_cap` stays off. The share_random row keeps the S2 `q_map` levels.**

**On powerlaw and clustered, S1 runs split into two regimes. The split may drive most of σ.**

**D-044: under the original check rule, powerlaw is incomplete and no Table 8 action is evaluated (§7).**

| Question | Short answer | Section |
| --- | --- | --- |
| 1. Table 8 action | share row: keep the S2 `q_map` levels. Search/travel: `no_listed_action` | §2 |
| 2. Random share near 1 | Real central-place foraging algorithm (CPFA) behaviour. The branch log follows the vendor branches | §3 |
| 3. σ, δ_d, detectable size | Guard is tight on random and loose on powerlaw and clustered | §4 |
| 4. Diagnostics | No depletion tail. Pickup share is saturated. R14 is not testable in S1 | §5 |

## 1. Why, and the data

Why: S1 routes the S2 batch (DESIGN Table 8) and sets the S3 noise line.
The D-023 guard and the S3 detectable size both use σ from S1.

| File | What it gives | Kind |
| --- | --- | --- |
| `results/real/S1/headroom.json` | Table 8 readings, σ, diagnostics | real, 90 runs |
| `results/real/runs.csv` | per-run rows, sets S0det, S0, S1 | real, 122 runs |
| `runs/S1/*/queries.csv` | one row per nest decision | real, 90 folders |
| `prereg/S1_headroom.json` | criteria, written before S1 | fixed, not changed |
| `vendor/Collision_Free_CPFA/source/CPFA/CPFA_controller.cpp` | vendor decision code | read only |
| `patches/ours.diff` | where our build logs branches | read only |
| `results/real/mvp2/gate_log.txt` | M2 gate items 1 to 8 | real |
| `results/real/mvp2/root_cause_item4c.md` | the S1 gap run, D-043. Over all sets: 5 of 122 runs, 2 distinct simulations (§7.4) | real |

Steps:

1. Read the Table 8 block of `headroom.json`.
2. Count branch rows in `runs/S1/*/queries.csv` with grep.
3. Match the log calls in `patches/ours.diff` to the vendor branches.
4. Read the 90 S1 rows and 30 S0 rows of `runs.csv`.
5. Do the δ_d and detectable-size arithmetic from saved σ.

Hand arithmetic note:

- This memo was written without a shell. Derived numbers in §2 to §5 are hand arithmetic.
- Their saved source is `results/real/S1/headroom_memo_derived.py`.
- It writes `results/real/S1/headroom_memo_derived.json`. That file wins on any difference.
- Script covers: Table 1 gate values, branch totals, `n_departures` sums, Table 2, Table 3, regime counts in §2 and §5.
- Not covered: pheromone row times (§3.4). Those come from grep of `runs/S1/*/queries.csv`.
- Status: run once by the main session, 2026-11-16. Output: `results/real/S1/headroom_memo_derived.json`.
- Record: `STATUS.md` 2026-11-16 check line ("JSON equals memo Tables 2 and 3").
- The M2-17 gate log (`results/real/mvp2/gate_log.txt`) does not run this script.

## 2. Question 1: the Table 8 action that fired

Read every value from `results/real/S1/headroom.json`. No number is retyped here.

| Table 8 row | Key in `headroom.json` | Action fired |
| --- | --- | --- |
| `share_random` | `table_8.per_distribution.<d>.share_random_row.action`, d = random, powerlaw, clustered | the "≥ 20 %" row on all three |
| `search_s / travel_s` | `table_8.per_distribution.<d>.search_travel_row` | `null` on all three |
| Swarm rule | `table_8.swarm.rule` and `table_8.swarm.action` | `no_listed_action` |

- Powerlaw cells of this table: sensitivity (D-043), not governing (D-045).
- Governing reading: [`headroom_prereg_rule.json`](./headroom_prereg_rule.json). Powerlaw incomplete, swarm `not_evaluated` (§7.3).

Reading:

1. share_random row: the action string is the prereg wording, "keep the round-2 list".
2. DESIGN Table 8 now words the same row "keep the S2 `q_map` levels" (D-029).
3. Same row, same meaning. So S2 keeps `q_map` at 0 and 0.5 (DESIGN Table 6).
4. Search/travel: every distribution sits in the band with no Table 8 row.
5. So `dist_cap` 3 m is **not** added by Table 8 (DESIGN §6.3 item 2).
6. "keep T1" also does not fire. It needs all three at or above its line.
7. The point value decides. Intervals are printed beside it (`prereg/S1_headroom.json` `noise_basis`).

What S1 cannot say:

- R4 and R13 read `targets_reached_share` and the fallback share.
- Both are empty in the `cpfa` arm. They wait for the smoke run (SMK, DESIGN §6.3 item 2).

Caveat on the ratio (report-only, no action):

- The ratio of sums weights each run by its `travel_s`.
- Low runs of §3.4 have about as much `travel_s` as normal runs, but less `search_s`.
- So they pull the pooled ratio down, mainly on clustered.
- Per run, the ratio is below 1 in most low runs (e.g. powerlaw s1002, s1020, clustered s1002).
- Some clustered low runs stay above 1 (s1001, s1021, s1029).
- `travel_s + search_s` is smaller in low runs. Powerlaw low runs: about half. Clustered: about 60 to 75 %.
- The uncounted time is not in the ratio. The pre-registered action still stands.

## 3. Question 2: is share_random near 1 real?

**Answer: yes. The logged branches follow the vendor code. Fidelity and pheromone rarely pass the vendor gate.**

### 3.1 Where the branches are logged

```
nest decision (ctrl.cpp:489)
  │  NumDepartures++                         ours.diff:135
  ├─ updateFidelity && P_fid(k) > r2 ──► LogDecision "fidelity"    ours.diff:156 (ctrl.cpp:526)
  ├─ SetTargetPheromone() true       ──► LogDecision "pheromone"   ours.diff:164 (ctrl.cpp:533)
  └─ else                            ──► LogDecision "random"      ours.diff:175 (ctrl.cpp:539-541)
                                         switch off only
```

Figure 1. The three vendor branches and our log calls. Why: one log call per branch, so rows count branches. Source: `patches/ours.diff`, vendor `CPFA_controller.cpp`.

- First departure and wall reach (`ctrl.cpp:290-291`) are not logged when the switch is off (`ours.diff:69-74`).
- So the `cpfa` denominator is nest decisions only. The switch-on arm logs `map` there too (D-034 item 2).

### 3.2 Row counts match `runs.csv`

| Run | `runs.csv` columns | grep count in `queries.csv` |
| --- | --- | --- |
| random s1019 | `n_departures`, `share_fidelity` | 1 `fidelity` row |
| powerlaw s1002 | `n_departures`, `share_pheromone` | 33 `pheromone` rows |
| clustered s1004 | `n_departures`, `share_pheromone`, `share_fidelity` | 39 `pheromone`, 4 `fidelity` rows |

- In each run, row count / `n_departures` equals the `runs.csv` share (hand check).

Totals over 30 runs per distribution (grep, `runs/S1/*_<d>_*/queries.csv`):

| Distribution | `fidelity` rows | `pheromone` rows | Runs with any `pheromone` row |
| --- | --- | --- | --- |
| random | 1 | 0 | 0 |
| powerlaw | 10 | 154 | 5 |
| clustered | 22 | 435 | 15 |

### 3.3 Why fidelity and pheromone rarely fire

Vendor gate (`ctrl.cpp:492-493`, `ctrl.cpp:877-887`):

- P(k) = e^(−λ) · Σ_{i ≤ k} λ^i / i!, a Poisson cumulative probability.
- k = `ResourceDensity`. It is 1 plus food within 0.283 m of the pickup (`ctrl.cpp:699-706`).
- λ_fid = `RateOfSiteFidelity` 14.15. λ_lay = `RateOfLayingPheromone` 14.70 (`research/baseline_code_map.md`).

| k | P_fid(k), site fidelity | P_lay(k), lay a pheromone |
| --- | --- | --- |
| 1 | 1.1e-5 | 6.5e-6 |
| 2 | 8.2e-5 | 5.1e-5 |
| 3 | 4.2e-4 | 2.7e-4 |
| 4 | 1.6e-3 | 1.1e-3 |
| 8 | 0.058 | script |
| 12 | 0.34 | script |

Table 1. Poisson gate values (hand arithmetic). Why: only dense food spots pass the gate.

Expected count on random (inference):

1. Disc area = π · 0.08 m² = 0.251 m².
2. Other food in the disc = 255 · 0.251 / 97 = 0.66 on average.
3. So k is mostly 1 or 2.
4. Mean P_fid over k ≈ 1.5e-4 per nest decision.
5. Nest decisions on random ≈ 6,900 over 30 runs (from the pooled share).
6. Expected fidelity rows ≈ 1. Observed: 1.
7. Expected pheromones laid on random is also about 1. Observed follows: 0. Both fit.

Clustered and powerlaw have dense groups, so k is larger there. Pheromones get laid.

### 3.4 One laid pheromone captures the swarm

- `SetTargetPheromone()` returns true whenever any active pheromone exists (`ctrl.cpp:778-808`).
- So every non-fidelity decision follows it until its weight falls below 0.001.
- Lifetime = ln(1000) / 0.0245 ≈ 282 s (`Pheromone.cpp`, `RateOfPheromoneDecay`).
- powerlaw s1002: `pheromone` rows run without a gap from 30.0 s to 304.3 s. No `random` row between.
- clustered s1004: `pheromone` rows from 64.9 s to 366.0 s, with one `fidelity` row inside.
- That span is longer than 282 s. A second pheromone was probably laid (inference).
- Weight decays as `weight *= exp(−decay · Δt)`, threshold 0.001 (`Pheromone.cpp:26-38`, `:80-82`).

Departure weighting:

- `share_random_pooled` weights each run by `n_departures`.
- Low runs have few departures. So the pooled share under-weights them.

Regime split of S1 by `share_pheromone` > 0 (hand reading of `runs.csv`).
The split variable was chosen **after** seeing S1 (post hoc).

| Distribution | Runs with pheromone | `collected`, no pheromone | `collected`, pheromone | `collision_s`, pheromone | In tuning seeds 1001 to 1010 |
| --- | --- | --- | --- | --- | --- |
| random | 0 of 30 | 200 to 218 | none | none | 0 |
| powerlaw | 5 of 30 | 189 to 216 | 44 to 180 | 1,194 to 3,065 | 1 (s1002) |
| clustered | 15 of 30 | 114 to 170 | 39 to 154 | 618 to 2,764 | 4 (s1001, s1002, s1004, s1010) |

Table 2. S1 runs split by pheromone use (post hoc). Why: this split may drive most of σ.

- No-pheromone `collision_s`: clustered 378 to 611, powerlaw 657 to 1,096.
- Random runs reach up to about 1,480 with no pheromone. So `collision_s` alone is not a regime flag.
- Clustered: 12 runs have `share_pheromone` ≥ 0.33. All 12 collect 70 or fewer.
- Clustered: 3 runs have `share_pheromone` 0.11 to 0.20. They collect 114 to 154.
- In those 3 runs (s1017, s1027, s1028), the first `pheromone` row is after 500 s.
- So their high score is late onset, not a mild regime (grep of their `queries.csv`).
- Pending check: `regimes.pheromone_zero.collected_sd_ddof1` in the script output. A small value confirms the split drives σ.
- The vendor build shows the same regime. S0 clustered s3001 has equal `collected` and `collision_s` in `vendor` and `cpfa`.
- Gate item 3 passed 15 of 15 pairs (`results/real/mvp2/gate_log.txt`).

### 3.5 What stays unproven

| Claim | Status | Why |
| --- | --- | --- |
| Logged branch = executed branch | shown by code and counts | not by a trace of r2 or k |
| The one random `fidelity` row | not explained | `ResourceDensity` is not logged |
| The vendor arm takes the same branches | not shown | the vendor arm has no branch log. S0 shows equal outputs only |
| Pheromone → crowding → low score | inference | high `collision_s` co-occurs. No causal test |
| Low score lasts after the pheromone expires | seen, not explained | powerlaw s1002 adds few items between 4 and 8 min |

## 4. Question 3: σ, the D-023 allowance and detectable sizes

Inputs (all from `results/real/S1/headroom.json`):

- σ_d: `distributions.<d>.sigma_collected`.
- mean_d: `distributions.<d>.turnover.mean` · `turnover.denominator` (256).

### 4.1 Formulas from DESIGN

- δ_d = 2 · σ_d · √(2/10) (DESIGN §6.3 item 4).
- detectable(n) = 2.8 · √2 · σ_d / √n (DESIGN §6.2 item 8).
- The n = 10 case reuses the §6.2 formula. DESIGN does not write it.

### 4.2 Steps

δ_d:

- √(2/10) = √0.2 = 0.4472
- 2 · 0.4472 = 0.8944
- δ_d = 0.8944 · σ_d

detectable at 50 seeds:

- √2 / √50 = √(2/50) = 0.2
- 2.8 · 0.2 = 0.56
- detectable(50) = 0.56 · σ_d

detectable at 10 seeds:

- √(2/10) = 0.4472
- 2.8 · 0.4472 = 1.2522
- detectable(10) = 1.2522 · σ_d

Random (σ 5.766, mean 210.2):

- δ = 0.8944 · 5.766 = 5.16
- detectable(10) = 1.2522 · 5.766 = 7.22
- detectable(50) = 0.56 · 5.766 = 3.23

Powerlaw (σ 46.42, mean 187.1). Sensitivity (D-043), not governing (D-045). Governing: [`headroom_prereg_rule.json`](./headroom_prereg_rule.json), no powerlaw σ:

- δ = 0.8944 · 46.42 = 41.52
- detectable(10) = 1.2522 · 46.42 = 58.13
- detectable(50) = 0.56 · 46.42 = 26.00

Clustered (σ 45.36, mean 106.7):

- δ = 0.8944 · 45.36 = 40.57
- detectable(10) = 1.2522 · 45.36 = 56.80
- detectable(50) = 0.56 · 45.36 = 25.40

### 4.3 Table

| Distribution | δ_d (items) | δ_d / mean | detectable(10) | / mean | detectable(50) | / mean |
| --- | --- | --- | --- | --- | --- | --- |
| random | 5.16 | 2.5 % | 7.22 | 3.4 % | 3.23 | 1.5 % |
| powerlaw: sensitivity (D-043), not governing (D-045) | 41.52 | 22.2 % | 58.13 | 31.1 % | 26.00 | 13.9 % |
| clustered | 40.57 | 38.0 % | 56.80 | 53.2 % | 25.40 | 23.8 % |

Table 3. D-023 allowance and detectable sizes (hand arithmetic). Why: relative to the mean, clustered is 15 times looser.

How to read it:

- Random: a config is ineligible if it loses more than about 5 items. That is a real guard.
- Clustered: a config may lose more than a third of the mean and stay eligible.
- So the guard is weakest where D-023 meant to protect (R14, clustered).
- With Δ_d = 0 and unpaired normal noise, P(Δ_d < −δ_d) is about 2.3 % per distribution (inference).
- S3 on clustered can only resolve effects near a quarter of the mean.

### 4.4 Caveats

1. σ comes from a two-regime mixture (Table 2). The normal-theory formulas are rough.
2. A seed's regime may flip between configs. One flip moves that seed's difference by about 70 to 90 items on clustered.
   - Δ_d is a mean over 10 seeds. So one flip moves Δ_d by about 7 to 9 items.
   - δ_d is about 41 on clustered. Five or six of the six normal tuning seeds must flip before the guard trips (inference).
   - So the guard catches a config that traps most seeds, not one that traps a few.
3. δ_d uses an unpaired form on paired seeds. σ_diff is unknown until S2.
4. Tuning seeds hold 4 pheromone runs of 10 on clustered and 1 of 10 on powerlaw.

### 4.5 Options for the guard (trade-offs only, no change made)

| Option | Gain | Cost |
| --- | --- | --- |
| A. Keep D-023 as written | prereg intact, no new D-row | weak guard on clustered and powerlaw |
| B. Read σ_diff from the S2 control-vs-config pairs, report beside δ_d | shows the paired scale | report-only. It cannot change the pick after the batch |
| C. Report the regime per (config, seed) beside the pick | explains large Δ_d | needs a regime rule written before S2 |

- Any change to the rule is a new pre-registration before S2 (`prereg/S1_headroom.json` `change_rule`).
- The pick between options is not this memo's.

## 5. Question 4: the report-only diagnostics

All values: `distributions.<d>.pickup_clustering`, `distributions.<d>.late_phase` and `late_phase_contrasts` in `headroom.json`.

### 5.1 `pickup_near_share_1m`

- Reading: lower on clustered than on random.
- Cause (inference): the share saturates with the count of earlier pickups (prereg `saturation_note`).
- Clustered runs collect fewer items, so they have fewer earlier pickups.
- So this share measures count, not layout. It does not separate the distributions.

### 5.2 `pickup_near_prev_same_robot_share_1m`

- Means are close on all three distributions.
- High per-run values sit in pheromone runs (e.g. clustered s1010, s1011, s1014, s1019).
- No-pheromone clustered runs sit near the random level (hand reading of `runs.csv`).
- Reading (inference): baseline robots rarely return to their own food area. Fidelity almost never fires (§3.3).

### 5.3 Late phase (D-027)

- powerlaw minus random: the interval covers 0. Key `late_phase_contrasts[0]`.
- clustered minus random: the interval is below 0. Key `late_phase_contrasts[1]`.
- Below 0 means clustered collects **more** late than mid. The criteria file has no word for it.
- It holds in no-pheromone clustered runs too. Late > mid in 13 of 15, equal in 1 (hand count).
- Script field: `regimes.pheromone_zero.n_runs_late_ge_mid`.
- Reading (inference): no depletion tail in 12 min. Uniform respawn may spread clustered food over time (R8).

### 5.4 What this suggests

| Item | Suggestion | Kind |
| --- | --- | --- |
| Halo (`research/ideas/halo.md`) §3 "fidelity and pheromone already return robots to clusters" | Mostly false in S1. Fidelity almost never fires. Pheromone fires in a crowding regime | evidence (§3) |
| Halo help path | Room exists: the map is the only steady route back to food areas | inference |
| Halo hurt path H4 "depleted cluster stays open" | Less likely in 12 min. No late slowdown on clustered | inference |
| New hurt path | Sending many robots to one food area may repeat the crowding of Table 2. `r_res` and `t_res` limit it only for `t_res` | inference |
| R14, map targets avoid food areas on clustered | Not testable in S1. The `cpfa` arm has no map. `near_pickup_target_share` is empty | fact |
| R14 root-cause memo input | The D-027 reading now exists. It says no depletion phase | evidence |

### 5.5 Proposal for the main session (no file changed)

- Table 9 has no row for the pheromone crowding regime (Table 2).
- It sets most of σ on clustered and powerlaw.
- It may also catch `qmap` configs at `q_map` = 0, since pheromone wins over the map then (`ours.diff:148-152`).
- Proposal: system-architect decides whether DESIGN gets a risk row and a logged regime flag.

## 6. Open items

1. Main session runs `unset VIRTUAL_ENV; OMP_NUM_THREADS=1 timeout 300 uv run python results/real/S1/headroom_memo_derived.py`.
2. Then compare `headroom_memo_derived.json` with Tables 2 and 3. Fix any differing cell.
3. The acceptance criterion (AC) asks for no retyped number. §4 shows σ and means as arithmetic inputs, by the task's request.
4. Run §7.6 and apply its checks. Under D-044, the §7 reading governs §2 and §4.

## 7. Protocol deviation (D-043, D-044)

**Under the original check rule, the Table 8 reading differs. Powerlaw is incomplete, so no Table 8 action is evaluated.**

Status: the M2-17 gate ran the §7.6 recompute (`results/real/mvp2/gate_log.txt`, item 6, "pre-registered-rule reading").
Its output equals `results/real/S1/headroom_prereg_rule.json` (log line "prereg-rule output equals ...: yes").
The run output wins over this section on any difference.

### 7.1 Why

- `prereg/S1_headroom.json` `failure_condition.incomplete` counts runs "that pass check_runs.py and have complete = 1".
- D-043 changed what "pass" means after S1 ran. The gap run now passes with a WARN.
- Under the checker as it was at S1 run time, `cpfa_powerlaw_s1029` fails (score line 199, last per-minute row 198).
- D-044: recompute without that run. If a Table 8 action differs, the original reading governs.

### 7.2 What the tool does with 29 powerlaw runs

```
runs_prereg_rule.csv ── powerlaw: 29 of 30 seeds
        │
analyze_modes.py:84   done = distributions with all 30 seeds  → random, clustered
analyze_modes.py:85   powerlaw → is_complete false, no readings
analyze_modes.py:92   late_phase_contrasts → [] (needs all three)
analyze_modes.py:96   table8_actions not called → swarm.rule "not_evaluated"
analyze_modes.py:102  noise_line_for_S3 → random, clustered only
```

Figure 2. Path of an incomplete distribution through `--headroom`. Why: one missing seed removes every Table 8 output. Source: `tools/analyze_modes.py`.

- Random and clustered rows are the same text in both inputs.
- Each reading uses a fresh generator seeded with `bootstrap_seed` (`analyze_headroom.py:38`).
- So their readings should equal `headroom.json` exactly.

### 7.3 Comparison

| Key | D-043 reading (`headroom.json`) | Original-rule reading (`headroom_prereg_rule.json`) |
| --- | --- | --- |
| random: share_random, search/travel, σ | present | equal. M2-17, `results/real/mvp2/gate_log.txt` item 6 |
| clustered: share_random, search/travel, σ | present | equal. M2-17, `results/real/mvp2/gate_log.txt` item 6 |
| powerlaw: share_random, search/travel, σ | present | none (`is_complete` false) |
| `table_8.per_distribution` | "≥ 20 %" share row on all three, search/travel row `null` | absent |
| `table_8.swarm.rule` | `no_listed_action` | `not_evaluated` |
| `late_phase_contrasts` | 2 contrasts | empty |
| `noise_line_for_S3` | random, powerlaw, clustered | random, clustered |

Table 4. The two readings, by key. Why: the swarm action label changes, so D-044 says the original reading governs.

### 7.4 Gap count (N5)

- Compared: score line in `stdout.log` against the minute-12 row of `forage_per_minute.csv`.
- Hand pass over all 122 runs, with `runs.csv` `collected` as the score: 5 gap runs, each gap 1.
- Score lines grepped in `stdout.log` for the 5 runs: they match `collected`.

| Set | Run | Same simulation as |
| --- | --- | --- |
| S1 | `cpfa_powerlaw_s1029` | none |
| S0 | `cpfa_random_s3001` | the random s3001 simulation |
| S0 | `vendor_random_s3001` | the random s3001 simulation |
| S0det | `173926_vendor_random_s3001` | the random s3001 simulation |
| S0det | `173927_vendor_random_s3001` | the random s3001 simulation |

Table 5. Gap runs over all sets. Why: D-043 cites 1 in 90. The full count is 5 of 122, 2 distinct simulations.

- Script check: `prereg_rule_inputs.json` `gaps.n_gap_runs` (§7.6).
- Only the S1 run enters a pre-registered S1 reading. S0 and S0det have their own gates.

### 7.5 What changes and what does not

| Item | Changes? | Why |
| --- | --- | --- |
| `dist_cap` 3 m | no | not added under either reading. No action fires |
| S2 `q_map` levels | no | both share rows keep round 2 as listed (prereg `action_rule`) |
| Table 8 swarm label | yes | `no_listed_action` becomes `not_evaluated` |
| Powerlaw σ for S3 and D-023 δ | yes, lost | the clause gives no σ for an incomplete distribution |
| Root-cause memo for powerlaw | required | `failure_condition.incomplete` asks for one |

- §2 and §4 of this memo use the D-043 reading. Their powerlaw rows have no basis under D-044.
- They are not rewritten here. The pick below decides what replaces them.
- Sensitivity only: `prereg_rule_inputs.json` `powerlaw_29_sensitivity` gives 29-run point values. It is not a reading.

Options for the governing reading (trade-offs only, the pick is not this memo's):

| Option | Gain | Cost |
| --- | --- | --- |
| A. Accept `not_evaluated`. S2 runs as listed. Write the powerlaw root-cause memo. A new pre-registration supplies the powerlaw noise line | criteria unchanged | S3 and D-023 lack a powerlaw σ until the new file exists |
| B. Re-run powerlaw seed 1029 as a new run set under a new pre-registration | 30 seeds again under a stated rule | new set and new criteria file. The vendor gap may recur |
| C. Report both readings and use D-043 σ for S3 | no delay | conflicts with D-044 "original governs". Owner-level (N10) |

### 7.6 Run to close §7 (main session)

1. `unset VIRTUAL_ENV; OMP_NUM_THREADS=1 timeout 300 uv run python results/real/S1/prereg_rule_inputs.py`
2. `unset VIRTUAL_ENV; OMP_NUM_THREADS=1 timeout 300 uv run python tools/analyze.py --headroom results/real/S1/runs_prereg_rule.csv`
3. The tool writes `results/real/S1/S1/headroom.json` (D-038 allows it). It does not touch `headroom.json`.
4. Copy it to `results/real/S1/headroom_prereg_rule.json`. Rename the `S1/S1/` folder with an `x_` prefix.
5. Check: powerlaw `is_complete` false, `table_8.swarm.rule` `not_evaluated`, contrasts empty.
6. Check: random and clustered `distributions` blocks equal those in `headroom.json`.
7. Check: `n_gap_runs` is 5. Fix §7.3 and §7.4 on any difference.

### 7.7 N13: the tool does not consult the checker

What it means:

- `--headroom` counts rows with `complete` = 1 (`analyze_io.py:51`). It never reads a check result.
- The pre-registered clause also requires "pass check_runs.py".
- So the tool reads a distribution as complete even when the checker failed a run.
- Evidence: pass 1 printed powerlaw σ after item 4c failed (`results/reviews/M2_gate.md` N13).
- Only the gate order (check, collect, analyze) links them today.

Proposed fix (text for a developer):

1. `check_runs.py` writes a per-run result file into each run folder: verdict PASS, WARN or FAIL, the rule version, its own sha256.
2. `--headroom` requires that file for every run it counts. A missing file refuses the analysis.
3. A FAIL run is dropped with a NOTE line, as an incomplete run is now.
4. Whether a WARN counts as a pass comes from the criteria file of the set. It never comes from the checker's current code.
5. Do not import the current `check_runs.py` into the analysis. That would bake in the D-043 reading, the N10 question itself.
6. The output records the checker sha256 beside the other module hashes.
7. The mock set gains one FAIL run and one WARN run. The selfcheck shows each is handled by the criteria-file rule.

- A new `runs.csv` column instead of a file is a schema change. That is `system-architect`'s call.
