# T7 screen memo (recover step 1, D-055)

- Criteria: `prereg/T7_screen.json` (sha256 in `T7_verdict.json` `criteria_sha256`).
- Script: `results/real/T7/t7_verdict.py` (sha256 in `script_sha256`).
- Output: `results/real/T7/T7_verdict.json`, `results/real/T7/T7_contrasts.csv`.
- Author role: data-analyst. Date: 2026-11-17.
- Status: template. The main session fills every `{...}` from `T7_verdict.json`. No value here is typed by hand.

## 0. Conclusion

**State `{state}`. Failed conditions `{failed_conditions}`, at `{failed_where}`.**

- Action: `{action}`.
- If `state` is `no_verdict`: fill §5 and skip §2 to §4.

## 1. Why, and the data

Why: decide if `sense_on_travel` = 1 is fixed in every S2 `qmap` config (D-055).
T7 lets a robot sense food every 0.5 s on the map out-leg.

| File | What it gives | Kind |
| --- | --- | --- |
| `results/real/runs.csv`, set T7 | `collected` and time columns, 210 runs | real |
| `runs/T7/*/manifest.json` | attributes, commit, `n_travel_pickups` | real |
| `runs/T7/*/check_result.json` | check verdict per run (D-051, D-052) | real |
| `results/real/S0v2/invariance.json` | precondition S0v2 on v5 | real |
| `runs/S1` rows in `runs.csv` | cpfa control check (D-046) | real |

```
cells: 3 arms x (random 10 + powerlaw 30 + clustered 30 seeds) = 210 runs
arms:  cpfa (switch off) | qmap-ref (map, T7 off) | qmap-t7 (map, T7 on)
pair:  same (distribution, seed) = same layout in all 3 arms
```

What the script does, in order:

1. Refuse if the criteria sha256 differs from any T7 manifest `prereg_sha`.
2. Run the 7 no-verdict checks. Any hit stops before any statistic.
3. Compute σ (ddof 1), the lines, C1, C2, C3.
4. Draw the bootstrap: one generator, seed 20261117, fixed contrast order.
5. Write report-only items, then the post hoc block.

## 2. PASS/FAIL per condition

Lines (`lines`): σ cpfa per distribution `{lines.sigma_cpfa}`.
Detectable size at 10 seeds `{lines.detectable_10}`. δ_d `{lines.delta_d_T7}`.

| Condition | Contrast | Value | Line | 95 % interval | Near line | Result |
| --- | --- | --- | --- | --- | --- | --- |
| C1 random | Δ(qmap-t7 − qmap-ref) | `{verdict.C1.delta}` | ≥ `{verdict.C1.line}` | `{verdict.C1.ci}` | `{verdict.C1.near_line}` | `{verdict.C1.passes}` |
| C2 powerlaw | Δ(qmap-t7 − cpfa) | `{verdict.C2.per_distribution.powerlaw.delta}` | ≥ `{verdict.C2.per_distribution.powerlaw.line}` | `{verdict.C2.per_distribution.powerlaw.ci}` | `{verdict.C2.per_distribution.powerlaw.near_line}` | `{verdict.C2.per_distribution.powerlaw.passes}` |
| C2 clustered | Δ(qmap-t7 − cpfa) | `{verdict.C2.per_distribution.clustered.delta}` | ≥ `{verdict.C2.per_distribution.clustered.line}` | `{verdict.C2.per_distribution.clustered.ci}` | `{verdict.C2.per_distribution.clustered.near_line}` | `{verdict.C2.per_distribution.clustered.passes}` |
| C3 powerlaw | sign test on b, c | p `{verdict.C3.per_distribution.powerlaw.p}` | p ≥ `{verdict.C3.per_distribution.powerlaw.alpha}` | none | none | `{verdict.C3.per_distribution.powerlaw.passes}` |
| C3 clustered | sign test on b, c | p `{verdict.C3.per_distribution.clustered.p}` | p ≥ `{verdict.C3.per_distribution.clustered.alpha}` | none | none | `{verdict.C3.per_distribution.clustered.passes}` |

- C3 detail per distribution: `X_d`, `b`, `c`, `flagged_runs` in `verdict.C3.per_distribution`.
- The point value decides. `near_line` is reported, not decisive.
- Verdict: PASS needs C1, C2 and C3 all to pass.

## 3. Report-only items (no threshold, no verdict)

| Item | JSON key |
| --- | --- |
| Δ(qmap-t7 − qmap-ref), powerlaw and clustered | `contrasts` id `R_t7_vs_ref` |
| Δ(qmap-t7 − cpfa), random | `contrasts` id `R_t7_vs_cpfa` |
| Δ(qmap-ref − cpfa), all 3 distributions | `contrasts` id `R_ref_vs_cpfa` |
| `n_travel_pickups` mean, min, max per arm | `report_only.n_travel_pickups.per_arm` |
| Manifest vs `IS_METRICS` differences | `report_only.n_travel_pickups.manifest_vs_stdout_differences` |
| search/travel, travel s per item, search s per item | `report_only.travel_search` |
| Collapse count per arm, b and c | `report_only.collapse_count` |
| `n_giveup` mean | `report_only.n_giveup_mean` |
| SMK reproduction, seed 1001 | `report_only.smk_reproduction` |
| `targets_reached_share` (qmap-t7 not comparable) | `report_only.targets_reached_share_mean` |
| Detectable size from S1 σ, labelled preview | `report_only.detectable_10_preview_S1` |

- Expected: `n_travel_pickups` is 0 in qmap-ref and cpfa. A non-zero value there is a finding.

## 4. If FAIL: root-cause plan (post hoc, `post_hoc_rca`)

FAIL keeps `sense_on_travel` = 0 and opens recover step 2 (DistCap 1.5 m).
That step gets its own criteria file before its runs (D-055, D-056).
The memo must name the failed check and the distribution (`failed_where`).

All readings below are post hoc and not pre-registered. They explain, they do not decide.

| Step | Question | Key in `post_hoc_rca.per_distribution.<d>` | Reading |
| --- | --- | --- | --- |
| 1 | Does T7 help only on some layouts (for example clustered)? | `1_effect_sign_t7_vs_ref` | wins, losses, ties per distribution |
| 2 | Does the out-leg sense fire, and does it pay? | `2_travel_pickup_share_of_items_t7`, `2_pearson_travel_pickups_vs_delta_ref` | high share and no gain: finds replace later finds |
| 3 | Where does the time go? | `3_paired_mean_t7_minus_ref` | travel_s down and search_s up: T7 shortens trips but robots search more |
| 4 | When does the gain or loss happen? | `4_phase_gain_t7_minus_ref` | loss late only: slower recruitment, not the sense itself |
| 5 | Is the effect tied to the collapse layouts? | `5_by_cpfa_regime` | effect only where cpfa uses no pheromone |

Root-cause reading by failed check:

- **C1 fails (random):** T7 gives no gain over the same config. Read steps 2 and 3. If the pickup share is high but travel_s per item does not fall, the out-leg finds may only replace later finds.
- **C2 fails (powerlaw or clustered):** T7 loses to the cpfa control. Compare with `R_ref_vs_cpfa`. If qmap-ref already loses by a similar amount, the loss belongs to the map config, not to T7.
- **C3 fails:** qmap-t7 collapses on seeds where cpfa does not. Read `flagged_seeds` and step 5.

Per-seed data for every step: `per_seed` (all 70 pairs, run IDs included).

## 5. If no_verdict

- Reasons are in `{no_verdict_reasons}`.
- Details are in `gate.details`.
- No PASS or FAIL is written. Step 2 does not open.
- The script stopped before any Δ, σ, X_d or collapse flag. So the affected runs may be rerun under this criteria file.
- This section becomes the root-cause memo: name each reason and the runs it lists.

## 6. Deviations from the criteria text (D-060)

- `input.rows` says set SMK. Rows are read with set T7 (D-057, D-060).
- `output.folder` says `results/real/SMK/T7_screen/`. Files are in `results/real/T7/` (D-060).
- Valid S1 run for `control_mismatch`: `runs/S1` has no `check_result.json`. Valid means `complete` = 1 and not the `dropped_run` of `results/real/S1/prereg_rule_inputs.json`.
- `near_line` uses strict bounds: ci_low < line < ci_high.
- `s0v2_not_passed`: code_version v5 is required of the S0v2 cpfa arm only. The vendor manifest says `vendor` by design.
- Full list: `deviations` in `T7_verdict.json`.

## 7. Reproduction note (M4 review N4, 2026-11-17)

`t7_verdict.py` does not reproduce on today's tree. It needs the input state of its commit.

| Input the script reads | State it needs | Where that state is now |
| --- | --- | --- |
| `results/real/runs.csv` | the file at commit `c2ff72c` | `git show c2ff72c:results/real/runs.csv` |
| `runs/S0v2/` | the S0v2 v5 run folders | `x_runs_archive/S0v2_v5` |
| `results/real/S0v2/invariance.json` | the v5 invariance file | `x_invariance_v5.json` |

- Put each saved state at the path the script reads, on a scratchpad copy. Do not edit the repo.
- With these inputs, a scratchpad re-run gave byte-equal `T7_verdict.json` and `T7_contrasts.csv` (2 of 2).
- Source: `results/reviews/M4_gate.md` check 5 and item N4.
- The two moves are logged in `results/real/SW/run_log.txt` line 1 (2026-11-17 05:07).
