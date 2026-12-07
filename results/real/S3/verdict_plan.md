# S3 and S4 verdict plan (M4-05, final evaluation)

- Written 2026-11-17, before any S3 or S4 run.
- Criteria: `prereg/S3_eval.json` (primary) and `prereg/S4_eval.json` (sensitivity). Each file is the truth if this page differs.
- Pattern: `results/real/S2/verdict_plan.md`. Set name `S3` or `S4` in every field (D-060 lesson).

## 1. Result of this page

**After 300 S3 runs and 300 S4 runs pass `tools/check_runs.py`, `tools/analyze.py` writes one verdict per distribution and set. S3 decides G2. S4 is printed beside it and never replaces it.**

```
runs/S3/* ─┐                                         any state hit
runs/S4/* ─┼─> check_runs ─> collect_runs ─> eval_precheck ──────────────> no_verdict, exit 1, memo
           │   --write-results                │ all pass
           │                                  v
prereg ────┘                      analyze.py --set S3|S4
                                     │ pass filter
                                     │ pairs < 50 ─> incomplete, exit 1
                                     v
                         paired bootstrap of improvement
                                     v
                         improves | worse | not resolved
```

- Caption: Figure 1 shows the binding order. Why: no mean, interval or sigma may exist before the no-verdict checks pass.

## 2. Sets

| Item | S3 (primary) | S4 (sensitivity) |
| --- | --- | --- |
| Criteria | `prereg/S3_eval.json` | `prereg/S4_eval.json` |
| Nest `NestRadius` (XML) | 0.25 | 0.137 |
| Effective radius | about 0.456 m | about 0.25 m |
| Arms | `cpfa`, `qmap` (frozen `qmap-s2c07`, D-071) | same |
| Seeds | 2001 to 2050, each distribution | same |
| Runs | 3 × 50 × 2 = 300 | 3 × 50 × 2 = 300 |
| Bootstrap seed | 20261120 | 20261121 |
| Output folder | `results/real/S3/` | `results/real/S4/` |
| Role | the G2 claim | beside S3, never replaces it |

- Nest radius mechanism: `tools/make_runs.py` line 237 writes 0.137 when the set name is `S4`, else 0.25.
- No flag or arm-params key sets it. The manifest copies it from `run.argos` (`tools/run_argos.py` line 110).
- `qmap` attributes: `prereg/params_qmap_frozen.json` (`SwitchWithin` 1000, `RHalo` 0.6, `QMap` 0.5, `TRes` 60).

## 3. Commands (main session)

| Step | Command |
| --- | --- |
| Plan S3 | `tools/make_runs.py --set S3 --arm cpfa,qmap --seeds 2001-2050 --arm-params qmap=prereg/params_qmap_frozen.json` |
| Plan S4 | `tools/make_runs.py --set S4 --arm cpfa,qmap --seeds 2001-2050 --arm-params qmap=prereg/params_qmap_frozen.json` |
| Check | `tools/check_runs.py --write-results` on `runs/S3` and `runs/S4` |
| Collect | `tools/collect_runs.py` to `results/real/runs.csv` |
| Precheck | `results/real/S3/eval_precheck.py --set S3`, then `--set S4` |
| Verdict | `tools/analyze.py --set S3 --criteria prereg/S3_eval.json results/real/runs.csv`, then the same for S4 |

- Every analysis command runs as `OMP_NUM_THREADS=1 timeout 300 uv run python ...`.
- Wall time: 300 × 4.74 s = 1,422 s, about 24 min per set (SW rate). S4 may be slower.

## 4. Inputs

| File | Used for |
| --- | --- |
| `prereg/S3_eval.json`, `prereg/S4_eval.json` | criteria. sha256 equals manifest `prereg_sha` |
| `prereg/params_qmap_frozen.json`, `prereg/frozen_qmap.json` | frozen attributes, `frozen_mismatch` |
| `results/real/S2/S2_verdict.json` | `frozen_config.levels`, `frozen_mismatch` |
| `prereg/step2_screen.json` | `xml10_rates_all_arms` for the attribute check |
| `runs/S3/*/manifest.json`, `runs/S4/*/manifest.json` | `prereg_sha`, `git_commit`, `git_dirty`, `code_version`, `lib_sha`, `layout_sha`, `nest_radius_xml`, `nest_radius_eff`, `params.cpfa_attributes` |
| `runs/S3/*/check_result.json`, `runs/S4/*/check_result.json` | pass filter. WARN counts as pass |
| `results/real/runs.csv`, rows set = `S3` or `S4` | `collected`, branch shares |

## 5. Steps (binding order)

1. Kept run per cell: the latest run that is complete and passes its check. A cell without one is missing (step 3), never a no-verdict state.
2. No-verdict states on kept runs, per set, in the file's order. A hit writes `precheck.json` only, exit 1, no `verdict.json`:
   - `sha_mismatch` (a null `prereg_sha` counts)
   - `build_mismatch` (one commit, clean, v6, one `lib_sha`, within the set)
   - `layout_mismatch` (`cpfa` = `qmap` per distribution and seed, within the set)
   - `nest_mismatch` (S3 0.25, S4 0.137)
   - `attribute_mismatch` (exact strings)
   - `frozen_mismatch` (params file = frozen file = S2 verdict levels)
   - Recovery: fix and re-run under the same file only if no statistic was computed yet.
3. Completeness (N6-a): pairs inside 2001 to 2050 with a kept run in both arms. WARN counts as pass.
   - Fewer than 50: word `incomplete`, `set_state` `incomplete`, exit 1.
   - A missing or failed cell may be re-run once, same commit and build.
   - Why: repeat runs of one cell matched in S2 (`control_mismatch` and `start_config_mismatch` empty, `results/real/S2/S2_verdict.json`).
   - The main session names how the old folder is set aside. `make_runs.py` refuses an occupied cell.
4. Per distribution: improvement = 100 · (mean_qmap − mean_cpfa) / mean_cpfa.
5. Paired percentile bootstrap: 10,000 resamples of the seed index, 95 %, fresh `default_rng(bootstrap_seed)` per distribution.
6. Verdict: `improves` if lower bound > 0, `worse` if upper bound < 0, else `not resolved`.
7. Report-only: Wilcoxon p (numpy), Holm p over 3 distributions, medians, paired mean difference, detectable size.
8. Detectable size: 2.8 · √2 · σ / √50, σ from the set's own `cpfa` arm, ddof 1 (D-045).

## 6. Outputs

| File | Content |
| --- | --- |
| `results/real/S3/precheck.json` | no-verdict checks, input shas (criteria, S2 verdict, frozen files) |
| `results/real/S3/verdict.json` | per distribution: pairs expected and found, missing cells, statistics, word, `set_state`, shas |
| `results/real/S3/improvement.csv` | means, medians, improvement, interval, word, Wilcoxon p, Holm p, detectable size |
| `results/real/S3/fig_boxplot_3dist.png` | the assignment figure: 50 runs per arm and distribution |
| `results/real/S3/fig_paired_diff.png`, `fig_branch_shares.png` | paired difference, branch shares |
| `results/real/S3/root_cause_<distribution>.md` | one per `worse`, `not resolved` or `incomplete` distribution (G3) |
| `results/real/S4/*` | the same files for S4 |
| `results/real/S4/sensitivity_note.md` | only when an S4 word differs from S3 and no S3 memo exists |

## 7. Code needed before planning (main session)

| Item | State |
| --- | --- |
| `tools/make_runs.py` `CRITERIA_OF_SET`: S3 → `S3_eval.json`, S4 → `S4_eval.json` | to add. Else `prereg_sha` is null |
| `tools/analyze.py` `--set` path: `check_result.json` pass filter | to add |
| `tools/analyze.py`: N6-a completeness, `incomplete`, exit 1, 3 fields in `verdict.json` | to add |
| `results/real/S3/eval_precheck.py --set S3\|S4` | data-analyst, after the runs |
| `tools/schema.py` `SET_CELLS` S3 and S4 | present |
| `tools/make_runs.py` nest radius by set name | present |
| `tools/check_runs.py` `pairing_problems` (DESIGN 6.6 items 5, 6) | present |

- Before commit: `tools/analyze.py --selfcheck --criteria prereg/S3_eval.json`, and the same for S4.

## 8. Not in this plan

- No run, no model load, no pass over raw data beyond `runs/S3/*` and `runs/S4/*` saved files.
- No change to either criteria file after its first run.
- No pooling of S3 and S4. No re-tuning on seeds 2001 to 2050.
