# S2 tuning memo (M4 pick)

- TEMPLATE. Written 2026-11-17, before any S2 result was read. No outcome is guessed here.
- Every `{{key}}` is a key path in `results/real/S2/S2_verdict.json`, unless another file is named.
- Fill each value from that file. Do not retype a number by hand (`rules/answering.md` §3).
- Keep only the section for the state the script wrote. Delete the other two.
- Criteria: `prereg/S2_tuning.json`, sha256 `{{criteria_sha256}}`. Grid: `prereg/S2_grid.json`, sha256 `{{grid_sha256}}`.
- Script: `results/real/S2/s2_verdict.py`, sha256 `{{script_sha256}}`. runs.csv sha256 `{{runs_csv_sha256}}`.

## 1. Conclusion

**State `{{state}}`. Frozen S3 qmap config: `{{frozen_config.arm}}` with levels `{{frozen_config.levels}}`.**

- On `no_verdict`, `frozen_config` is null. Nothing is frozen (`fallback.not_a_fallback`).

## 2. Why this batch ran

- M4 needs one method config for S3 (M4 → S1 → G2, RQ3).
- S2 picks it on tuning seeds 1001 to 1030. No improvement is claimed from these seeds (D-022).

## 3. Data used

| Item | Source |
| --- | --- |
| Usable cells | `{{gate.n_cells_usable}}` of `{{gate.n_cells_expected}}` |
| Check results | `{{gate.checker.counts}}`, WARN counts as pass: `{{check_warn_counts_as_pass}}` |
| Code commit | `{{gate.code_commit}}` |
| Arms | `cpfa` plus `qmap-s2c01` to `qmap-s2c08`, levels in `{{gate.expansion}}` |
| Seeds | random 1001 to 1010, powerlaw and clustered 1001 to 1030 |
| Data kind | real runs, set S2 (`mock` `{{mock}}`) |

## 4. What the script did

1. Refused if the criteria sha differed from the S2 manifests' `prereg_sha`.
2. Ran the no-verdict checks in the file's order. Fired: `{{gate.fired}}`.
3. Took σ̂ and δ_d from the S2 `cpfa` control: `{{lines.sigma_cpfa}}`, `{{lines.delta_d_S2}}`.
4. Took X_d from the control runs with `share_pheromone` 0: `{{X_d}}`.
5. Tested E1 and E2 per config.
6. Picked the largest `score_3d` among eligible configs, or fell back to `qmap-s2c01`.
7. Printed the near-tie band and the report-only blocks beside the pick.

## 5. Result and how to read it

### 5.1 State PICKED

| Config | E1 | E2 | Eligible | score_3d |
| --- | --- | --- | --- | --- |
| `qmap-s2c<NN>` | `{{configs.qmap-s2c<NN>.E1.passes}}` | `{{configs.qmap-s2c<NN>.E2.passes}}` | `{{configs.qmap-s2c<NN>.eligible}}` | `{{configs.qmap-s2c<NN>.score_3d}}` |

- One row per config, `qmap-s2c01` to `qmap-s2c08`.
- Pick: `{{pick}}`. Eligible: `{{eligible_configs}}`. Exact tie at the best: `{{tied_at_best}}`.
- Near-tie band (report-only, D-048): `{{near_tie.in_band}}`. Detail: `{{near_tie.band}}`.
- Near-line flags per distribution: `{{configs.qmap-s2c<NN>.E1.per_distribution.<d>.near_line}}`.
- Per-config means and % vs `cpfa`: `results/real/S2/S2_config_table.csv`.
- Next: a D-row freezes `{{frozen_config.levels}}` before any S3 run (`freeze.rule`).

### 5.2 State NO_ELIGIBLE (root-cause memo)

- Frozen: `qmap-s2c01`, the start values (`{{fallback}}`). A D-row logs it.
- Per config, the failed check and the distribution:

| Config | E1 failed on | E2 failed on | E2 b, c, p |
| --- | --- | --- | --- |
| `qmap-s2c<NN>` | `{{configs.qmap-s2c<NN>.failed.E1}}` | `{{configs.qmap-s2c<NN>.failed.E2}}` | `{{configs.qmap-s2c<NN>.E2.per_distribution.<d>}}` |

- Cause readings: fill from the report-only blocks below. Name which block supports each cause.

### 5.3 State no_verdict (root-cause memo)

- Reasons: `{{no_verdict_reasons}}`.
- Detail per reason: `{{gate.details.<reason>}}`.
- Partial batch: `{{gate.evaluated_on_partial_cells}}`.
- Fix rule: rerun under this file only if no Delta, sigma, X_d or flag was computed yet (`no_verdict_states.rule`).

## 6. Report-only blocks

- No threshold, no verdict, no action (`report_only.status`).

| Block | Key path |
| --- | --- |
| Main effects and two-factor interactions | `{{report_only.effects}}`, also `S2_effects.csv` |
| Collapse counts and the QMap 0.5 vs 0 contrast | `{{report_only.collapse}}` |
| Blocking by the control's regime | `{{report_only.blocking}}` |
| `collision_s`, `share_pheromone`, `near_pickup_target_share` | `{{report_only.columns}}` |
| Counters | `{{report_only.counters}}` |
| Reproduction vs SW and T7 `cpfa` | `{{report_only.reproduction}}` |
| Paired sd per config (S3 noise preview) | `{{report_only.sigma_diff}}` |

## 7. Reading choices

- The script lists them in `{{reading_choices}}`. Copy any one that changes a reading.
