# M2 gate item 4c: one S1 run failed `check_runs.py`

- Run: `runs/S1/20261116-174159_cpfa_powerlaw_s1029`. 1 of 90 runs.
- Failure: `forage_per_minute.csv` last row 198, score line 199 (`results/real/mvp2/check_S1.log`).

## Evidence

| Source | Value |
| --- | --- |
| vendor `ForageData.txt` per-minute increments | 14, 23, 16, 15, 17, 18, 13, 17, 17, 12, 19, 17 (sum 198) |
| vendor score line (`stdout.log`) | 199 |
| vendor code `CPFA_loop_functions.cpp:171-176` (`PreStep`) | the minute-12 increment is pushed when the clock reaches 720 s, before that step's deliveries |
| vendor code `CPFA_loop_functions.cpp:196-208` (`IsExperimentFinished`) | the run ends after that same step, so a delivery in the last step is in the score only |

## Root cause

- The check rule "last per-minute row equals the score" came from the mock design. The vendor logger samples the per-minute count one step before the final score.
- A delivery in the final step makes score − last row = 1. This is the professor's code, unchanged, and the same in both arms.
- The score line is the scored number (assignment, `PrintFinalScore`). The per-minute rows feed report-only diagnostics (`collected_4min`, `collected_8min`).

## Fix (D-043)

- `check_runs.py` accepts 0 ≤ score − last per-minute row ≤ 3, as a WARN line naming the run and the gap. Anything else stays FAIL.
- The bound 3: chosen with margin, no derivation. No saved file counts the deliveries possible in one step.
- Gap count over all real runs (S1, S0, S0det): 5 of 122, each gap 1.
- Source: `results/real/S1/prereg_rule_inputs.json` keys `gaps.n_gap_runs`, `gaps.n_runs_scanned`, `gaps.gap_runs[].gap`.
- The 5 runs are 2 distinct simulations: S1 powerlaw s1029, and random s3001 (S0 and S0det). Table: `results/real/S1/headroom_memo.md` §7.4.
