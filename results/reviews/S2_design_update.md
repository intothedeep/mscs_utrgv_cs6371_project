# S2 design update after the S1 headroom memo (input to M4-01)

- Author role: system-architect. Date: 2026-11-16.
- Status: draft options and recommendation. No code, `prereg/`, DESIGN or living doc is changed.
- Serves: M4 → S1 → G2 (`PLAN.md` mission block). Vision line "Each failure has a cause".
- Decides nothing. Fable logs the picks (repo-root `CLAUDE.md`, 2026-11-10). Draft D-rows: §7.
- All derived numbers below are hand arithmetic from the named saved keys. Each is labelled.
- Logged inputs this note follows (`DECISIONS.md`):
  - D-044: S1 readings recomputed under the original check rule.
  - D-045: under that rule, powerlaw S1 is `not_evaluated` (29 of 30 runs, `results/real/S1/headroom_prereg_rule.json`). So S1 gives no powerlaw σ.
  - D-045: δ_d for every distribution comes from the **S2 shared `cpfa` control** on the tuning seeds, pre-registered in `prereg/S2_tuning.json`.
  - Random and clustered S1 readings and the Table 8 actions stand.
- Consequence: every S1 powerlaw number below (σ 46.4, regimes, collapse count) is the D-043 reading. It is a labelled **preview or sensitivity**, never an input to a rule.

## 0. Mission block (quoted verbatim from `PLAN.md` lines 9 to 27, the lines this note cites)

- Mission: Find ground no robot has searched, so the swarm collects more in 12 minutes. Keep server cost small as swarms and arenas grow. (Fable, owner-delegated, 2026-11-12, D-003)
- Vision: One page shows 3-distribution box plots with % improvement over original CPFA and its interval. A query-cost vs arena-size chart sits beside the student grid. Each failure has a cause. (Fable, owner-delegated, 2026-11-12, D-004)
- Constraints:
  - Local runs: one core, `timeout`, sequential, main session only (D-002). Agents never build, run or commit.
  - Vendor code `vendor/Collision_Free_CPFA/` at `9480f2e` is never edited (D-001).
  - Switch off (`InformedSearch="0"`) gives runs identical to the vendor build (DESIGN §4.3).
  - Criteria are pre-registered before the run. They never change after a run (`rules/measurement.md` §1).
- G2: By 2026-11-27, 300 evaluation runs done. Measure: runs passing checks out of 300, plus a per-distribution improvement table. (Fable, owner-delegated, 2026-11-12, D-005)
- G3: By 2026-11-27, a committed `verdict.json`, plus a root-cause memo for each distribution with no confirmed improvement. (Fable, owner-delegated, 2026-11-12, D-005)
- Goals (question-type): [RQ.md](./RQ.md): 3 open (D-005)
- M4 → S1 → G2: S2 tuning (270 runs), freeze, S3 pre-registration committed, by 2026-11-23. Exit: TASKS.md "M4 exit". cycle 1/2; recovery 0/2
  - Kill R10: M3 not done by 2026-11-22 → S2 skipped, start values frozen, D-row.

## 1. Result first

```
            S1 cpfa, 30 seeds per distribution (results/real/runs.csv, set S1)

 collected   random      powerlaw              clustered
   200 ┤   ●●●●●●●     ●●●●●●●●●●●●
       ┤   200-218     189-216 (25 runs)
   160 ┤                 ○ 180               ●●●●●●●●  normal 114-170 (15 runs)
   120 ┤                 ○ 137               ○○○ late onset 114-154 (3 runs)
       ┤- - - - - - - - - X_pl = 122.9 - - - - X_clu = 86.0 (§3.3) - - -
    80 ┤                 ✕ 80
    40 ┤                 ✕✕ 44, 49            ✕✕✕✕✕✕✕✕✕✕✕✕  collapse 39-70 (12 runs)
       └──────────────────────────────────────────────────
          ✕ = collapse (pheromone captures the swarm)   ○ = pheromone, partial or late
```

Figure 1. S1 splits into a normal and a collapse regime on powerlaw and clustered. Why: the collapse runs carry σ, so they decide the S2 guard and pick.

| Item | Pick | Why, one line |
| --- | --- | --- |
| 1. Seeds | **D: random 10, powerlaw 30, clustered 30 (seeds 1001 to 1030)** | δ_d now comes from the S2 control's own N_d runs. At 10 seeds the powerlaw σ̂ rests on one seed (s1002): 48.7 with it, 5.9 without (§2.3) |
| 2. Guard | **Mean guard with δ_d from the S2 control (D-045) at N_d, plus a paired collapse guard. Pick rule unchanged. Near-tie set report-only** | the collapse guard trips at 5 flips on clustered, the mean guard at 9, and gains on other seeds cannot mask it |
| 3. Lever | **Keep `q_map` {0, 0.5}. Pre-register the collapse count and the `q_map` contrast. No new tactic** | the factorial already tests the inference causally. A trail cap leaves the strategy |
| 4. Risks | **Add R15 (pheromone collapse). Amend R14** | Table 9 has no row for the main noise source |

Run budget (hand arithmetic, §2.3): 1,750 runs, 175 min at 6 s. With T6: 1,820 runs, 182 min.

## 2. Item 1: S2 seed count and blocking

### 2.1 Verified findings (with corrections)

Source: `results/real/S1/headroom_memo_derived.json` (`per_distribution.<d>.regimes`, `.noise`, `.branches`) and the S1 rows of `results/real/runs.csv` (rows 34 to 93).

| Finding as handed | Saved value | Status |
| --- | --- | --- |
| Random share about 100 %, 97 % powerlaw, 88 % clustered | `results/real/S1/headroom.json` `distributions.<d>.share_random_pooled.value` | holds |
| Collapse in powerlaw 5 of 30, clustered 15 of 30, collected 39 to 80 | 5 and 15 are runs **with any pheromone row** (`regimes.pheromone_used.n_runs`). Collapse is **3 of 30** on powerlaw (44, 49, 80) and **12 of 30** on clustered (39 to 70). The other pheromone runs score 137 and 180 (powerlaw) and 114 to 154 (clustered, late onset, memo §3.4) | corrected |
| Bimodality carries σ: 46 and 45 vs 5.8 | σ without pheromone runs: powerlaw 6.4, clustered 15.9 (`regimes.pheromone_zero.collected_sd_ddof1`), against 46.4 and 45.4 (`noise.sigma`) | holds |
| Tuning seeds hold 4 clustered and 1 powerlaw collapse | clustered s1001, s1002, s1004, s1010. Powerlaw s1002 | holds |
| detectable(10) about 58 and 57, δ_d about 41 | `noise.detectable_n10`, `noise.delta_d` | clustered holds. Powerlaw is the D-043 reading only: `headroom_prereg_rule.json` `distributions.powerlaw.is_complete` = false (missing run s1029, `results/real/S1/root_cause_powerlaw_incomplete.md`) |
| δ_d guard is weak where it should protect | D-045 moves δ_d to the S2 control. The weakness stays: it is a property of the bimodal σ, whoever measures it | holds |

### 2.2 What more seeds buy (hand arithmetic, formulas DESIGN §6.2 item 8 and §6.3 item 4)

- detectable(n) = 2.8 · √2 · σ / √n = 3.960 · σ / √n.
- δ_d(n) = 2 · σ · √(2/n).

| n | δ_d powerlaw | δ_d clustered | detectable powerlaw | detectable clustered |
| --- | --- | --- | --- | --- |
| 10 | 41.5 | 40.6 | 58.1 | 56.8 |
| 20 | 29.4 | 28.7 | 41.1 | 40.2 |
| 30 | 24.0 | 23.4 | 33.6 | 32.8 |

Table 1. Allowance and detectable size by seed count, preview with the S1 σ (`noise.sigma`, powerlaw = D-043 sensitivity). Why: seeds shrink both by √3 at most, so seeds alone do not fix clustered.

- Under D-045 the real δ_d uses σ̂ of the S2 control on its N_d seeds, not the S1 σ.
- If `cpfa` reproduces S1 per seed (§2.4 check), the 30-seed σ̂ equals the S1 values above. Table 1 then holds at n = 30.

- Clustered at 30 seeds still detects only about 31 % of its mean, 106.7 (`noise.mean_collected`).
- These are normal-theory numbers on a two-regime mixture. The paired σ_diff from S2 is the real scale (§3.4).

### 2.3 Options and cost

- Cost = configs × seeds summed over distributions × seconds per run.
- 25 configs, 26 with T6 (DESIGN Table 6b).
- 6 s per run is the DESIGN §6.1 inference. S1 `cpfa` rows show about 5 s (`wall_s`, `runs.csv` rows 34 to 36).
- No `qmap` or SMK row exists yet. So the `qmap` wall time is unknown.

| Option | Seeds (random / powerlaw / clustered) | Runs (25 / 26 configs) | Minutes at 6 s | Collapse in the seed block (S1 share: powerlaw 3/30, clustered 12/30) |
| --- | --- | --- | --- | --- |
| A stable | 10 / 10 / 10 | 750 / 780 | 75 / 78 | powerlaw 1/10, clustered 4/10 |
| B | 20 / 20 / 20 | 1,500 / 1,560 | 150 / 156 | powerlaw 3/20 (all 3 collapses), clustered 8/20 |
| C | 30 / 30 / 30 | 2,250 / 2,340 | 225 / 234 | equal to S1. **Over the 3 h cap** |
| **D (recommended)** | 10 / 30 / 30 | 1,750 / 1,820 | 175 / 182 | equal to S1 on both bimodal layouts |
| E | 10 / 20 / 30 | 1,500 / 1,560 | 150 / 156 | powerlaw over-weights collapse (3/20) |

```
seed block 1001 ─────── 1010 ─────────────────────── 1030
random       [■■■■■■■■■■]                                 10 seeds, σ 5.8 needs no more
powerlaw     [■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■]              30 seeds = S1 block
clustered    [■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■]              30 seeds = S1 block
idea preregs [■■■■■■■■■■]  seed_rules: 1001-1010 only (nested, no re-issue)
```

Figure 2. Option D seed layout. Why: nested seeds keep the three idea preregs valid.

Why D:

0. D-045 makes δ_d depend on σ̂ of the control's own N_d runs. A 10-seed σ̂ of a two-regime mixture is unstable. Preview from S1 rows 34 to 93 (hand, assumes the control reproduces S1):

| Control seeds | σ̂ clustered | δ_d clustered | σ̂ powerlaw | δ_d powerlaw |
| --- | --- | --- | --- | --- |
| 1001 to 1010 | 41.9 | 37.5 | 48.7 | 43.6 |
| 1001 to 1010 without s1002 (what-if) | | | 5.9 | 5.6 at n = 9 |
| 1001 to 1030 | 45.4 | 23.4 | 46.4 | 24.0 |

Table 1b. δ_d from the control, preview. Why: at 10 seeds one powerlaw seed sets the allowance 8-fold.

   - At 30 seeds the σ̂ includes all 3 powerlaw and 12 clustered collapses. It no longer hinges on one seed.

1. Random needs no more seeds. δ_d(10) is 5.2 items, 2.5 % of the mean (`noise.delta_d_share_of_mean`).
2. Seeds 1001 to 1030 are the full S1 block. So the control's collapse share equals the S1 share by construction. No seed is selected on an outcome.
3. The idea preregs stay valid.
   - `prereg/idea_search_mode.json` pins `seeds` 1001 to 1010.
   - `prereg/idea_halo.json` and `prereg/idea_block_tour.json` say "Seeds 1001 to 1010 only" in `seed_rules`.
   - But their `rows` keys select `set = S2` with no seed filter. Each idea analysis must filter to 1001 to 1010 by `seed_rules` (follow-up §6 item 5).
4. Budget against the 3 h cap (10,800 s):
   - 25 configs: 1,750 runs fit while the median run is ≤ 6.2 s.
   - 26 configs (T6): 1,820 runs fit while the median run is ≤ 5.9 s. At 6 s it is 182 min, just over.
   - At the S1 `cpfa` speed (about 5 s) it is 146 to 152 min.
5. Fallback rule: read the SMK `wall_s` median before the prereg commit. If it is over 10,800 / runs (6.2 s, or 5.9 s with T6), powerlaw drops to 1001 to 1020 (option E).

### 2.4 Blocking

- Block only on the **control's** S1 regime per seed. It is fixed before treatment, since `cpfa` is deterministic per seed (S0det, `results/real/mvp2/gate_log.txt`).
- Do not stratify on a config's own collapse. That is a post-treatment outcome.
- With D, blocking is report-only: Δ_d split by control regime (normal, collapse) beside the pick.
- Free check: the S2 `cpfa` control on the M3 build must equal S1 `collected` per (distribution, seed). That gives 69 cross-build equality checks (powerlaw s1029 has no valid S1 run under D-044). Any mismatch stops S2 as R2.
- Rejected: reuse S1 rows as the control. It saves 70 runs (7 min). It loses the check and breaks the D-022 shared in-batch control.

## 3. Item 2: the D-023 guard and the pick

### 3.1 Trip points under regime flips, at the recommended N = 30 (hand arithmetic)

- Model: a config flips k normal control seeds into collapse. Other seeds keep d_s ≈ 0.
- Clustered: one flip ≈ 85 items (normal mean 143.4, collapse mean about 55, `regimes.*.collected_mean`, S1 rows). Per seed: 85 / 30 = 2.8 items. δ_d(30) = 23.4. Normal control seeds: 18.
- Powerlaw (D-043 preview, not a rule input): one flip ≈ 147 items (205 vs about 58). Per seed: 4.9 items. δ_d(30) = 24.0. Normal control seeds: 27.

```
flips k needed before each rule makes the config ineligible (N = 30)

                    clustered (18 normal seeds)      powerlaw (27 normal seeds)
 mean Δ ≥ −δ_d     ████████▌ k = 9                   ████▌ k = 5
 10 % trimmed mean ██████████ k = 10                 ████████ k = 8
 median d_s        ███████████████ k = 15            ███████████████ k = 15
 sign test, p<.05  ████▌ k = 5                       ████▌ k = 5
```

Figure 3. Trip points (hand). Why: robust statistics trip later than the mean, not earlier.

- Trimmed mean: 3 seeds cut from each end, mean of 24. It trips when −85 · (k − 3) / 24 < −23.4 (clustered) or −147 · (k − 3) / 24 < −24.0 (powerlaw).
- Median: it moves only once half the 30 seeds flip.
- Sign test: k of k discordant seeds one way. 5 of 5 gives p = 0.031.
- At N = 10 every rule trips at k = 5 on clustered (mean −42.5 against δ 40.6). So N = 10 gives no difference between rules.

Reading:

1. A median or a trimmed mean treats a flip as an outlier. A flip is the harm. Both are rejected.
2. They would also hide a real gain if `q_map` cuts collapse. That is the lever under test (§4).
3. The collapse guard moves the clustered trip point from 9 to 5 flips. On powerlaw it adds nothing in this model (5 and 5).
4. Its second gain is masking. Example on clustered: +10 items on the 18 normal seeds and 9 flips give Δ = (180 − 765) / 30 = −19.5. The mean guard passes it. The sign test fails it (9 of 9, p = 0.002).

### 3.2 Options

| Option | Rule | Gain | Cost |
| --- | --- | --- | --- |
| A stable | D-045 as logged, 10 seeds: δ_d = 2 · σ̂_d · √(2/10), σ̂ from the 10 control runs | no new seed count | powerlaw δ_d hinges on s1002 (Table 1b) |
| B | D-045 with N_d seeds: δ_d = 2 · σ̂_d · √(2/N_d), σ̂ from the N_d control runs | same rule, stable σ̂ at 30 | trips at 9 flips on clustered. Can be masked |
| C robust | median or 10 % trimmed mean of d_s ≥ −δ_d | less pull from one seed | trips later (Figure 3). Rejected |
| **D (recommended)** | B plus a paired collapse guard on powerlaw and clustered | clustered trip 9 → 5. Not maskable | about 30 lines in `analyze.py`, one prereg block |

### 3.3 Recommended rule text (for `prereg/S2_tuning.json`)

1. Collapse flag per run: `collapse = collected < X_d`.
   - X_d = 0.6 · mean `collected` of the S2 `cpfa` control runs of d with `share_pheromone` = 0, on its N_d seeds.
   - Same source as δ_d (D-045), so powerlaw never reads the `not_evaluated` S1 set.
   - The formula is fixed in the prereg before S2. Only the control fills it.
   - `share_pheromone` is safe here: in the `cpfa` arm it keeps its vendor meaning.
   - Preview (S1 rows, assumes the control reproduces S1): X_clustered = 0.6 · 143.4 = 86.0. X_powerlaw = 0.6 · 204.9 = 122.9 (D-043 sensitivity).
   - The factor 0.6 is post hoc on S1, labelled so. S1 gaps: clustered 70 to 114, powerlaw 80 to 137. Both previews sit inside.
   - Random has no S1 collapse. It is reported, not guarded.
   - Why `collected` for configs: it measures the harm itself. `collision_s` and `share_pheromone` change meaning in `qmap` arms (spiral contacts, map branch).
2. Mean guard (D-023, D-045): Δ_d ≥ −δ_d for all 3 distributions.
   - δ_d = 2 · σ̂_d · √(2/N_d). σ̂_d = standard deviation (ddof 1) of the S2 control's `collected` over its N_d seeds.
   - Name it `delta_d_S2`.
3. Collapse guard, d ∈ {powerlaw, clustered}:
   - b = seeds where the control is normal and the config collapses. c = the reverse.
   - Exact one-sided sign test: P(X ≥ b | n = b + c, p = 0.5) < 0.05 → ineligible.
   - numpy or `math.comb` only (D-011).
   - Examples: 5 of 5 → p = 0.031, ineligible. 6 of 7 → p = 0.0625, eligible.
4. Pick: DESIGN §6.3 item 5, unchanged.
5. Tie: DESIGN §6.3 item 6, unchanged.
6. Report beside the pick, never part of it:
   - collapse count per config and distribution
   - Δ_d by control regime
   - the near-tie set (§3.5)
   - `collision_s` median, `share_pheromone` pooled, `near_pickup_target_share`

### 3.4 Effect on the idea preregs and S3

- `prereg/idea_search_mode.json` H1 and the halo and T6 `small_n_note` use δ_d = 2 · σ_d · √(2/10), with σ_d from `results/real/S1/headroom.json`.
- Under D-045 that file's powerlaw σ is the D-043 reading. For their powerlaw rows the idea files have no valid S1 σ.
- These files are not re-issued by this note. Their owners decide before S2 (follow-up §6 item 7). Two clean choices:
  - a. re-issue with δ_d from the S2 control on seeds 1001 to 1010 (same source as D-045)
  - b. keep the file, label the powerlaw δ_d as D-043 sensitivity in each memo
- The S2 guard value has its own name, `delta_d_S2`. So no idea file is silently redefined.
- S2 gives the paired σ_diff (`cpfa` vs each config, per seed). Report it for the S3 noise line (memo §4.5 option B). It does not change S2.

### 3.5 The pick and luck: why the near-tie band stays report-only

- The pick takes the top of 24 sums. A lucky collapse draw can lift a config.
- A near-tie band would tie every config whose summed paired difference to the best has a 95 % bootstrap interval covering 0. The tie rule then picks the simplest.
- Band width with the √2 · σ stand-in (hand, option D, S1 σ as preview, powerlaw = D-043 sensitivity):
  - variance = 2 · 5.766² / 10 + 2 · 46.42² / 30 + 2 · 45.36² / 30
  - = 6.6 + 143.7 + 137.2 = 287.5
  - half-width = 1.96 · √287.5 = 33.2 items
- A real `q_map` effect of 3 fewer collapses in 30 on clustered is about 3 · 85 / 30 = 8.5 items.
- So the band would tie nearly every config. The pick would fall to the start values (`q_map` 0), the config that keeps the collapse.
- Decision: the band is report-only. The tied set is printed beside the pick. The pick stays DESIGN §6.3 item 5.
- Remaining luck exposure is accepted. S3 on 50 fresh seeds is the test, and no gain is claimed from S2 (D-022).

## 4. Item 3: crowding as a score lever

### 4.1 Does `q_map` > 0 reduce the collapse? (inference)

```
nest decision, robot without fidelity
        │
        ├── q_map = 0   : pheromone active? ── yes ──► follow trail  (every robot → collapse)
        │                                     no  ──► map target
        │
        └── q_map = 0.5 : draw < 0.5 ──► map target (reserved, spread by r_res)
                          else      ──► pheromone active? ── yes ──► follow trail
```

Figure 4. T2 branch order (`patches/ours.diff:148-152`, memo §5.5). Why: `q_map` cuts the inflow onto one trail.

- `SetTargetPheromone()` returns true while any pheromone is active (memo §3.4). At `q_map` 0 the map waits for an empty list. So the 12 configs at `q_map` 0 inherit the collapse.
- At `q_map` 0.5 about half of those departures go to map targets. Inflow to the trail halves (inference).
- It may not prevent collapse, since half the swarm still follows. A halo config may also send map targets back near the cluster (memo §5.4, new hurt path).
- The S2 factorial is the causal test: collapse count at `q_map` 0.5 vs 0, paired by seed, pooled over the other 3 factors. Pre-register it as report-only.

### 4.2 Logging: no schema change

| Indicator | Field (schema v2, DESIGN §6.5) | Use |
| --- | --- | --- |
| Collapse flag | `collected` | guard and count (§3.3) |
| Contact time | `collision_s` | report-only. Meaning shifts with spiral |
| Trail capture | `share_pheromone` | report-only |
| Map engagement | `share_map`, `targets_reached_share` | report-only |
| Map targets near food | `near_pickup_target_share` | R14 (§5) |

- All fields exist. No column is added. So S2 sends no slice back to MVP1.

### 4.3 Lever options

| Option | Form | Gain | Cost |
| --- | --- | --- | --- |
| **A (recommended)** | Keep `q_map` {0, 0.5}. Pre-register the collapse count and the `q_map` contrast | follows the fired Table 8 action and D-029. Tests the inference | no direct crowd control |
| B | Add `q_map` 1.0 | removes trail capture for robots without fidelity | departs from the fired Table 8 action, "keep the S2 `q_map` levels" (`results/real/S1/headroom.json` `table_8`). 36 `qmap` configs + control = 37: 1,110 runs at 10 seeds fits, 2,590 runs (about 4.3 h) at option D does not. Gain would come from switching off CPFA recruitment |
| C cutting-edge | Trail cap: at most k robots per pheromone | direct cure of the collapse | strategy change (below) |

Trail cap (option C):

- Form: loop functions keep a count per pheromone. `SetTargetPheromone()` skips a full trail. The robot falls to the map, else random.
- Switch-off path: gated by `InformedSearch`, so it can stay untouched. S0v2 must show it again.
- Schema: an engagement count (`n_trail_capped`) is a new column. That sends schema v2 back to MVP1 (D-026 precedent). Without it, no engagement check can fire.
- Code: about 60 C++ lines (count map, increment, decrement on return or expiry, skip) and 15 Python lines. Plus the M1 gate re-run.
- Date: the code-ready bound is the prereg commit, M4 by 2026-11-23. It competes with M3 (2026-11-21) and the T6 bound.
- D-009: it changes a vendor mechanism in our arm only. The F4 equal-budget logic then asks whether the baseline gets the same cap.
- Mission: the gain would come from crowd control, not from finding unsearched ground. S3 compares against unmodified CPFA, so it would count as "our method".
- Verdict: a strategy-level change. It needs a D-row and an S line update. Not recommended now.

## 5. Item 4: Table 9

Proposed new row (DESIGN Table 9):

| ID | Risk | Response | Kill or switch condition (written now) |
| --- | --- | --- | --- |
| R15 | One laid pheromone captures every robot without fidelity. Robots crowd and `collected` collapses on powerlaw and clustered. It carries most of σ (`results/real/S1/headroom_memo.md` §3.4) | `q_map` factor. Collapse flag on `collected`. Paired collapse guard in S2. Collapse count per arm in S3 | S2: a config ineligible only by the collapse guard is reported as such. No eligible config → DESIGN §6.3 item 7. S3: a distribution `worse` or `not resolved` → the root-cause memo cites the collapse count per arm |

Proposed R14 change:

| Column | Now | Proposed |
| --- | --- | --- |
| Response | T5 halo factor, D-023 guard, `near_pickup_target_share` | T5 halo factor, D-023 guard with δ_d from the S2 control at N_d (D-045), collapse guard, `near_pickup_target_share` read first in S2 (no S1 value, memo §5.4) |
| Kill | Clustered `worse` in S3 → memo cites `near_pickup_target_share` and the D-027 reading | unchanged. The memo also cites the collapse count, since a halo config may cause collapse at the cluster |

- D-027 reading: no late slowdown on clustered (`headroom.json` `late_phase_contrasts[1]`). So the depletion path H4 is less likely. R14 keeps its row.

## 6. Follow-ups for product-manager (not done here)

1. DESIGN §2 F4 budget line, §6.1 S2 row, §6.3 items 3 and 4, Table 6b, Figure 6: 750 to 780 runs become 1,750 to 1,820.
2. `PLAN.md` M4 line says "S2 tuning (270 runs)". It is already stale against 750.
3. Table 9: R15 and the R14 change.
4. `prereg/S2_tuning.json` (M4-01) takes §3.3 items 1 to 6 and the §4.1 report-only contrast.
5. Each idea analysis filters S2 rows to seeds 1001 to 1010 (`seed_rules`). The `rows` keys of the halo and T6 files do not filter by seed.
6. Before the prereg commit: read the SMK `wall_s` median and apply the §2.3 fallback rule.
7. Idea preregs: H1 of `idea_search_mode.json` and the halo and T6 `small_n_note` cite S1 σ. Pick §3.4 choice a or b before S2.
8. DESIGN §6.3 item 4 still says "σ_d = S1 standard deviation". It needs the D-045 wording and N_d.

## 7. Draft D-rows for Fable

IDs follow D-045, the last logged row. Evidence is paths only.

| ID | Date | Decision | Why (line served) | Rejected | Decided by | Evidence | Supersedes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D-046 | 2026-11-16 | S2 seed allocation: random 1001 to 1010, powerlaw and clustered 1001 to 1030. 25 or 26 configs, 1,750 or 1,820 runs, about 175 to 182 min at 6 s. The D-045 control σ̂ and δ_d use these N_d seeds. Blocking is report-only on the control's regime. The S2 `cpfa` control must equal S1 `collected` per (distribution, seed) where S1 has a valid run, else stop as R2. If the SMK median `wall_s` exceeds 10,800 s / runs, powerlaw drops to 1001 to 1020. Idea analyses keep 1001 to 1010 | M4 → S1 → G2, Vision (cause per failure) | 10 seeds each (powerlaw σ̂ hinges on s1002, clustered detectable 57 items), 20 seeds each (powerlaw holds all 3 collapses), 30 seeds each (about 3.8 h, over the cap), S1 rows as control (loses the check, breaks D-022) | system-architect draft, Fable logs (owner-delegated) | `results/real/S1/headroom_prereg_rule.json`, `results/real/runs.csv`, `results/reviews/S2_design_update.md` §2 | D-029 (in part: 10 tuning seeds, 750 to 780 runs) |
| D-047 | 2026-11-16 | S2 eligibility, on top of D-045: (a) δ_d = 2 · σ̂_d · √(2/N_d), σ̂ from the S2 control's N_d runs, named `delta_d_S2`. (b) Collapse flag `collected < X_d`, X_d = 0.6 · mean `collected` of control runs with `share_pheromone` = 0 (factor post hoc on S1, formula fixed before S2). (c) Powerlaw and clustered: exact one-sided sign test on discordant seeds, p < 0.05 → ineligible. Pick and tie rules (DESIGN §6.3 items 5 and 6) unchanged | M4 → S1 → G2, Vision (cause per failure) | D-045 at 10 seeds only (unstable σ̂), median or trimmed mean (trip later than the mean, hide a real collapse cure), `collision_s` flag (meaning shifts in `qmap` arms), X_d from S1 powerlaw (`not_evaluated` under D-045) | system-architect draft, Fable logs (owner-delegated) | `results/real/S1/headroom_memo.md` §4.4, `results/reviews/S2_design_update.md` §3.1 to §3.3 | D-023 (in part: guard extended) |
| D-048 | 2026-11-16 | Near-tie band for the S2 pick is report-only: the set of configs whose summed paired difference to the best has a 95 % bootstrap interval covering 0 is printed beside the pick. It does not change the pick | M4 → S1 → G2 | band as a pick rule (half-width about 33 items against a 3-collapse `q_map` effect of about 8.5, so the pick would fall to `q_map` 0) | system-architect draft, Fable logs (owner-delegated) | `results/reviews/S2_design_update.md` §3.5 | none |
| D-049 | 2026-11-16 | Crowding lever: keep `q_map` {0, 0.5}, as the fired Table 8 action says. Pre-register report-only: collapse count per config, the `q_map` 0.5 vs 0 contrast on it, `collision_s`, `share_pheromone`, `near_pickup_target_share`. No schema change. Trail cap and `q_map` 1.0 are not added | M4 → S1 → G2, RQ3 | `q_map` 1.0 (departs from the fired Table 8 action, over the cap at option D, gain from switching off recruitment), trail cap (strategy change, schema return to MVP1, D-009 fairness question, misses the 2026-11-23 bound) | system-architect draft, Fable logs (owner-delegated) | `results/real/S1/headroom.json` `table_8`, `results/reviews/S2_design_update.md` §4 | none |
| D-050 | 2026-11-16 | Table 9 gains R15 (pheromone collapse) with its response and kill line. R14 response adds δ_d(N_d), the collapse guard and the S2 `near_pickup_target_share` reading. The R14 kill memo also cites the collapse count | Vision (cause per failure), G3 | no row (the main σ source has no kill line), fold into R14 (collapse also hits powerlaw and configs without halo, so it is not a halo risk) | system-architect draft, Fable logs (owner-delegated) | `results/real/S1/headroom_memo.md` §5.5, `results/reviews/S2_design_update.md` §5 | none |
