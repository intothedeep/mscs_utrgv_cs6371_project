# S2 verdict plan (M4 tuning pick)

- Written 2026-11-17, before any S2 run. Criteria: `prereg/S2_tuning.json` (the truth if this page differs).
- Pattern: `results/real/SW/verdict_plan.md`. Set name `S2` everywhere (D-060 lesson).

## 1. Result of this page

**After the 630 S2 runs (9 arms × 70, D-070) pass `tools/check_runs.py`, the data-analyst writes one script, `results/real/S2/s2_verdict.py`. It writes the pick or the fallback into `S2_verdict.json`.**

```
runs/S2/*  ──┐
runs.csv ────┼─> s2_verdict.py ─> 0 sha check ─> 1 no-verdict checks ─> 2 E1, E2 per config ─> 3 pick / fallback ─> 4 report-only
S2_grid.json ┤                                         │ any state hit
S0v2, S1, SW ┘                                         └─> S2_verdict.json state no_verdict, stop
```

- Caption: Figure 1 shows the binding order. Why: no Delta, sigma or X_d may exist before the no-verdict checks pass.

## 2. Script

| Item | Value |
| --- | --- |
| Path | `results/real/S2/s2_verdict.py` |
| Run | `OMP_NUM_THREADS=1 timeout 300 uv run python results/real/S2/s2_verdict.py`, from the project folder |
| Library | numpy only (D-011). `math.comb` for the sign test |
| Who | data-analyst, saved outputs only |
| Arms | `cpfa`, `qmap-s2c01` to `qmap-s2c08` (levels from the `prereg/S2_grid.json` expansion) |

## 3. Inputs

| File | Used for |
| --- | --- |
| `prereg/S2_tuning.json` | criteria. Its sha256 goes into the verdict |
| `prereg/S2_grid.json` | NN to levels (`expand_grid`), attribute check. Its sha256 goes into the verdict |
| `runs/S2/configs.csv` | cross-check of the expansion (`grid_mismatch`) |
| `results/real/runs.csv`, rows set = `S2` | `collected`, `share_pheromone`, report-only columns |
| `runs/S2/*/manifest.json` | `cpfa_attributes`, `code_version`, `code_commit`, `git_dirty`, `prereg_sha`, counters in `params` |
| `runs/S2/*/check_result.json` | pass filter (WARN counts as pass) |
| `runs/S2/*/stdout.log` | `IS_METRICS` counter fallback |
| `results/real/S0v2/invariance.json` (v6) | `s0v2_not_passed` |
| `results/real/S1/prereg_rule_inputs.json`, `results/real/S1/headroom_prereg_rule.json` | `control_mismatch` (D-046), valid S1 runs |
| `results/real/runs.csv` rows set = `SW`, `runs/SW/*/manifest.json` | `start_config_mismatch` (D-068, D-069 a) |

## 4. Steps (binding order)

1. Refuse if the criteria sha differs from `prereg_sha` in the S2 manifests.
2. No-verdict checks, batch-wide, in the file's order:
   - `s0v2_not_passed`
   - `build_mismatch` (v6, one commit, clean)
   - `missing_cell` (all 630)
   - `grid_mismatch` (`qmap-s2c01` = start levels, `configs.csv` = expansion)
   - `attribute_mismatch`
   - `control_mismatch` (S2 `cpfa` vs S1)
   - `start_config_mismatch` (`qmap-s2c01` vs SW `qmap-sw`: values with defaults filled, then `collected` on 70 pairs)
   - `switch_not_reached` (any config with `n_switch_on_travel` 0 in all 70 runs)
   - `X_d_undefined`
3. Lines from the S2 `cpfa` control: δ_d = 2 · σ_d · √(2 / N_d), ddof 1. X_d = 0.6 · mean `collected` of control runs with `share_pheromone` = 0.
4. Per config: E1 (Δ_d ≥ −δ_d on all 3), E2 (sign test p ≥ 0.05 on powerlaw and clustered).
5. Bootstrap: 10,000 resamples, 95 % percentile, `bootstrap_seed` 20261119, draw order as listed in the file.
6. Near-line flag per Δ_d. Reported, never decisive.
7. Batch state: `PICKED` (largest `score_3d`; exact tie by fewer changes, then lower NN) or `NO_ELIGIBLE` (freeze `qmap-s2c01`).
8. Near-tie set beside the pick (report-only, D-048).
9. Report-only block: main effects, interactions, collapse counts, blocking, counters.

## 5. Outputs (all in `results/real/S2/`)

| File | Content |
| --- | --- |
| `S2_verdict.json` | state, per-config E1 and E2 values, lines, intervals, near-line flags, b, c, p, X_d, `score_3d`, pick or fallback, near-tie set, criteria, grid and script sha256 |
| `S2_contrasts.csv` | one row per contrast and distribution, primary and report-only |
| `S2_effects.csv` | main effects and two-factor interactions (report-only) |
| `s2_verdict.py` | the script itself, saved beside its output |
| `S2_memo.md` | root-cause memo (`NO_ELIGIBLE` or no_verdict only) |

## 6. Not in this script

- No run, no model load, no pass over raw data beyond `runs/S2/*` saved files.
- No change to `prereg/S2_tuning.json` or `prereg/S2_grid.json` after the first S2 run.
- The halo idea reading is a separate script (`prereg/idea_halo_v2.json`).
