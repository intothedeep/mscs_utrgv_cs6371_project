# S1 powerlaw incomplete under the pre-registered rule: root cause

- Pre-registered rule (`prereg/S1_headroom.json`): a distribution needs 30 runs that pass `check_runs.py`. An incomplete distribution gets no reading and needs a root-cause memo (`failure_condition.incomplete`).
- Under that rule (D-044, original rule governs), powerlaw has 29 of 30 runs. Reading: `results/real/S1/headroom_prereg_rule.json` (powerlaw incomplete, swarm `not_evaluated`).
- The missing run is `runs/S1/20261116-174159_cpfa_powerlaw_s1029`. Its score line exceeds its last per-minute row by 1.
- Cause: the vendor logger samples minute 12 in `PreStep` before the final step. A delivery in that step reaches the score only (`vendor/Collision_Free_CPFA/source/CPFA/CPFA_loop_functions.cpp:171-176`, `:196-208`). Full evidence: `results/real/mvp2/root_cause_item4c.md`.
- It is a logging property of the professor's code in both arms, not a run failure. 5 of 122 real runs show it, all with gap 1 (`results/real/S1/headroom_memo.md` §7).
- Consequence and handling: D-045.
