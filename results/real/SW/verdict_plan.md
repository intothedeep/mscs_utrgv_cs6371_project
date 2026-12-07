# SW verdict plan (recover step 2)

- Written 2026-11-17, before any SW run. Criteria: `prereg/step2_screen.json` (the truth if this page differs).
- Pattern: `results/real/T7/t7_verdict.py`. Set name `SW` everywhere (D-060 lesson).

## 1. Result of this page

**After the 420 SW runs pass `tools/check_runs.py`, the data-analyst writes one script, `results/real/SW/sw_verdict.py`. It writes `SW_verdict.json` and `SW_contrasts.csv` in `results/real/SW/`.**

```
runs/SW/*  ─┐
runs.csv ───┼─> sw_verdict.py ─> 0 sha check ─> 1 no-verdict checks ─> 2 C1..C3 per arm ─> 3 pick / K1 ─> 4 report-only
S0v2, S1 ───┘                                         │ any state hit
                                                      └─> SW_verdict.json state no_verdict, stop
```

- Caption: Figure 1 shows the binding order. Why: no Delta, sigma or X_d may exist before the no-verdict checks pass.

## 2. Script

| Item | Value |
| --- | --- |
| Path | `results/real/SW/sw_verdict.py` |
| Run | `OMP_NUM_THREADS=1 timeout 300 uv run python results/real/SW/sw_verdict.py`, from the project folder |
| Library | numpy only (D-011). `math.comb` for the sign test |
| Who | data-analyst, saved outputs only |
| Arms constant | `cpfa`, `qmap-ref`, `qmap-sw`, `qmap-sw1`, `qmap-arr`, `qmap-t7b` |

## 3. Inputs

| File | Used for |
| --- | --- |
| `prereg/step2_screen.json` | criteria. Its sha256 goes into the verdict |
| `prereg/params_qmap_{sw,sw1,arr,t7b}.json` | attribute check |
| `results/real/runs.csv`, rows set = `SW` | `collected`, `share_pheromone`, pass filter |
| `runs/SW/*/manifest.json` | `cpfa_attributes`, `code_version`, `code_commit`, `git_dirty`, counters in `params` |
| `runs/SW/*/check_result.json` | pass filter (WARN counts as pass) |
| `runs/SW/*/stdout.log` | `IS_METRICS` counters, cross-check against the manifest |
| `runs/SW/*/queries.csv` | report-only trip readings (the `root_cause_numbers.py` form) |
| `results/real/S0v2/invariance.json` (v6 rerun) | `s0v2_not_passed` |
| `results/real/S1/prereg_rule_inputs.json` | `control_mismatch` (D-046) |
| `results/real/runs.csv`, rows set = `T7` | report-only T7 reproduction. `qmap-t7` rows also feed the `qmap-t7b` `switch_not_reached` check |
| `results/real/S1/headroom_prereg_rule.json` | dropped-run rule for valid S1 runs (as `t7_verdict.py`) |

## 4. Steps (binding order)

1. Refuse if the criteria sha differs from the sha in the SW manifests (`prereg_sha`).
2. No-verdict checks, batch-wide, in the file's order:
   - `s0v2_not_passed`
   - `control_mismatch`
   - `build_mismatch` (v6, one commit, clean)
   - `missing_cell` (all 420)
   - `attribute_mismatch`
   - `switch_not_reached` (per arm rule)
   - `X_d_undefined`
3. Per tactic arm: C1 random, C2 powerlaw and clustered, C3 collapse guard, all against `cpfa`.
4. Lines: δ_d = 2 · σ_cpfa,d · √(2 / N_d), σ from the SW `cpfa` arm, ddof 1.
5. Bootstrap: 10,000 resamples, 95 % percentile, `bootstrap_seed` 20261118, draw order as listed in the file.
6. Near-line flag: the 95 % interval contains the line (T7 form). Reported, never decisive.
7. Batch state, then pick (`score_3d`, tie order `qmap-arr`, `qmap-t7b`, `qmap-sw1`, `qmap-sw`), then the K1 signature flag.
8. Report-only block.

## 5. Outputs (all in `results/real/SW/`)

| File | Content |
| --- | --- |
| `SW_verdict.json` | state, per-arm C1 to C3 values, lines, intervals, near-line flags, b, c, p, X_d, `score_3d`, winner, K1 flag, criteria sha256, script sha256 |
| `SW_contrasts.csv` | one row per contrast and distribution, primary and report-only |
| `sw_verdict.py` | the script itself, saved beside its output |
| `SW_memo.md` | root-cause memo per failed arm and check (FAIL or no_verdict only) |

## 6. Not in this script

- No run, no model load, no pass over raw data beyond `runs/SW/*` saved files.
- No change to `prereg/step2_screen.json` after the first SW run.
