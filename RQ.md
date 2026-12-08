> Completed items live in `_archive/` (cold storage, do not read unless
> investigating history). This doc holds the active + planned log only.

# Research questions: p2_assigned_informed_search

| ID | Question | Serves | Status | Evidence | Opened | Changed | By |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RQ1 | Does map-based targeting change 12-minute collection per distribution? | Mission. Informs G2, G3 | partly answered (S3: random and powerlaw improve, clustered not resolved, no distribution worse. In S3 clustered and powerlaw the gain comes from seeds where `cpfa` collapses; on seeds with no collapse `qmap` is not better (post hoc split: a seed is flagged by its own `collected`, `results/reviews/project_end_analyst.md` §1.4, §2). S4 sensitivity differs: only clustered improves) | `results/real/S3/verdict.json`, `results/real/S4/verdict.json`, `results/real/S3/root_cause.md`, `results/real/S4/sensitivity_note.md`, `results/real/final/index.html` §1, §2, D-073, `results/real/S5/verdict.json` (`replication_RQ1`, S5 R1 replication), `results/real/S5/interpretation.md` §5, §7.4, §7.5 | 2026-11-12 | 2026-12-08 | Fable, owner-delegated (D-005) |
| RQ2 | Does query cost follow visited area or arena size? | Mission. Informs G1 | partly answered (the final page states, for memory: "cell size follows the robots' paths, so memory does not grow with arena area" (method text, Figure 2). For query cost, the RQ2 memo reads the benchmark rows: option B cost does not grow with arena size at constant visited area. "Follows visited area" holds in direction only, confounded with point density. Scope: synthetic input, queries from the nest, arenas other than 80 m reported, not judged. Real runs exist at 10 m only. Memo Table 4 in-run cells still read "pending") | `results/real/final/rq2_query_cost.md` §0, `results/real/final/rq2_numbers.json`, `results/real/final/rq2_run_log.txt`, `results/real/final/index.html` §5 Figure 2 text, `results/real/bench/G1_verdict.json` (`reported_not_judged`), `results/real/bench/fig_cost_vs_arena.png`, `results/reviews/M3_gate.md` | 2026-11-12 | 2026-11-17 | Fable, owner-delegated (D-005) |
| RQ3 | Does the effect come from target choice or from the departure-rule change? | Vision. Informs G3 | partly answered (S5, D-094: powerlaw case A, the departure-rule change. Clustered: the skip alone is a gain, the map part is not separated, pair "other". Random: no gain to explain. Open: the clustered map part, memo §8 "Still open") | `results/real/S5/verdict.json` (`primary_family_RQ3`), `results/real/S5/interpretation.md` §4, §7, §8 | 2026-11-12 | 2026-12-08 | Fable, owner-delegated (D-005) |

## Proposed

| Proposer | Date | Source | Question |
| --- | --- | --- | --- |
