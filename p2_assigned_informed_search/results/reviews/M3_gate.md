# M3 gate review (MVP3: map and benchmark)

- Date: 2026-11-16. Reviewer gate, `cycle 1/2; recovery 0/2`.
- Target: `TASKS.md` "M3 exit" items 0 to 8 and the rows tagged `→ M3`.
- State reviewed: git `8b6e46c`, working tree dirty (v4 source, tools and outputs not committed).
- Method: saved outputs only. No build, no ARGoS run, no benchmark run. Python tools ran on scratchpad copies.

## Verdict: ISSUE

The M3 product itself is sound: build, benchmark, A and B equivalence, G1, the `qmap` cost columns and S0v2 invariance all check out against saved outputs.
The gate fails on 2 blocking findings that sit beside the product.

| ID | Blocking finding | Class | Route |
| --- | --- | --- | --- |
| B1 | The check-result path (D-051, D-052, M2-22) breaks the MVP1 mock chain and never ran on mock data | ladder (L2, L4) | `system-architect`, then `product-manager` for the M2-22 AC |
| B2 | M2-21, M2-24 and M2-25 are open, tagged `→ M3`, their static AC fail, and M3-08 is ticked on top of them | hierarchy (task AC) | `product-manager` (owners: data-analyst, system-architect) |

Non-blocking findings: 14 (N1 to N14).

## Exit items

| Item | Result | Evidence |
| --- | --- | --- |
| 0 prereg committed, D-row | PASS | `prereg/G1_bench.json` in commit `b919da6`, no diff since. D-031. See N7 |
| 1 build | PASS | gate log item 1, exit 0. `visit_map.cpp`, `bench_visit_map.cpp`, 3 controller files and the loop functions compile. No `src/` file is newer than the built libraries |
| 2 benchmark rows | PASS | `bench.csv`: 108 rows, 6 structures × 6 arenas (10 to 320 m) × 3 recording periods. Exit 0 |
| 3 A and B equivalence | PASS | 18 of 18 cases equal, 4,000 queries each. See "Equivalence" |
| 4 G1 verdict | PASS | own recompute from `bench.csv` gives the same 3 lines. See "G1" |
| 5 SMK smoke | PASS | 3 runs, `check_runs.py` 0 failed, 0 warnings. Cost columns filled. See "SMK" |
| 6 S0v2 invariance | PASS | 15 of 15 on 2 builds, on the v4 build. Own recompute agrees. See "S0v2", N3, N9 |
| 7 report | PASS | 6 stage pages and `index.html`. Rendered and read here. See "Pages", N5, N6 |

## G1 (exit 4, D-012)

- `G1_verdict.json` records `criteria_file` `prereg/G1_bench.json` and its sha256 `92ab5325…`. The file on disk has the same sha256.
- The gate command gave no `--criteria`. `analyze.py:345` defaults to `prereg/G1_bench.json` for `--bench`. The verdict file confirms it.
- Thresholds come from the criteria file: line 1 threshold 4000, line 3 limit 37 % parsed from the selector sentence, judged arena 80 m from `primary_metric.arena_side_m`. `check_rule_texts` refuses a changed rule text.
- Judged row: synthetic input, 80 m, recording period 2 s (400,000 points). This matches the criteria `judged_scope.input`.

| Line | Value from `bench.csv` | Rule | Own result |
| --- | --- | --- | --- |
| 1 | B median 133 operations | ≤ 4000 | pass |
| 2 | B 133 vs `grid_eq` 582,088 | strict less | pass |
| 3 | 80 m selected (cells touched 22.16 %, 40 m has 83.61 %). B 157,456 vs A 524,288 bytes | strict less | pass |

- D-012 holds: only 80 m is judged. 160 m and 320 m are reported, not judged. Line 3 candidates stop at 80 m.
- The v4 `bench.csv` equals `x_bench_v3.csv` in every operation and memory column. Only the timing column differs. The 4 `x_G1_verdict_*` files and the current one give the same line values.
- `bench_csv_sha256` in the verdict equals the file on disk (`07fc9825…`).

## Equivalence (exit 3)

- `bench_visit_map.cpp:372-397` compares every answer of A with B and with B merge off, per query. Any difference sets exit 1.
- `bench_log.txt`: 18 lines "A and B equal", 0 "DIFFER". 18 cases × 6 structures = 108 rows, so every case in `bench.csv` is covered.
- Limits, both non-blocking (N4): no replay case ran, and every query starts at the nest.

## SMK (exit 5, M3-06)

- `queries.csv`: every `map` row has `nodes_visited`, `nodes_total`, `leaves_total`, `points_inserted_total`, `query_us`, target and `reached`. 0 empty cost cells in 561 map rows (175, 191, 195).
- `runs.csv` rows 154 to 156: `n_queries`, `points_inserted`, `nodes_total_end`, `leaves_total_end`, `ops_per_query_median`, `ops_per_query_max`, `us_per_query_median`, `targets_reached_share` are filled.
- Cross-check, random run: `reached` 1 in 182 of 195 rows = 0.9333, the `runs.csv` value.
- Cross-check: last `points_inserted_total` minus the visit rows of `points.csv` equals `collected` in all 3 runs (925 − 760 = 165, 1,318 − 1,156 = 162, 2,721 − 2,598 = 123). Pickups are logged at pickup time and counted at upload (`CPFA_controller_informed.cpp:60-70`).
- Branch counts agree with the baseline at the start value `q_map` 0: the `cpfa` S1 runs at seed 1001 are all `random` on random and powerlaw, and the `qmap` runs are all `map`. The map replaces the random branch only, as `DESIGN.md:183` says.
- Out of scope, not judged: the SMK scores.

## S0v2 (exit 6)

- All 15 `cpfa` manifests: `code_version` v4, `code_sha` `b20e23db0cd8`, `lib_sha` controller `29378e69a4e4`, loop `a54086bb9a38`, map `2cd9b65ece1f`.
- These equal the sha256 of the files on disk: `src/source/CPFA/CPFA_loop_functions.cpp` and the 3 libraries in `build_ours/`.
- All 15 vendor manifests: `code_version` vendor, `lib_sha` `e15edb31ac69`, `58f299b54133`, equal to the `build_baseline/` libraries.
- The S0 (v3) manifests carry other library hashes (`1394a59f2998`, `a01bb0e52715`, `58db459e7a9f`). So S0v2 tests a new build, not a repeat.
- Own recompute: `cmp` of `forage_per_minute.csv` and the score line for each pair. 15 of 15 equal.
- `invariance.json`: `pairs_pass` 15, `build_differs` true in every pair, criteria sha256 equal to the manifest `prereg_sha`.
- `patches/ours.diff` equals the live diff of `vendor/…/source` against `src/source`. Added RNG lines: 3, as `CHANGELOG.md` says.

## Pinning

| Check | Result |
| --- | --- |
| `code_version` v4 in SMK and S0v2 `cpfa` manifests, and in the `IS_METRICS` line | 18 of 18 |
| `params.tool_sha` (12 hex each for `run_argos`, `schema`, `make_runs`) and `params.tools_dirty` | 33 of 33 manifests. Values equal the files on disk |
| `prereg_sha` | S0v2: 30 of 30, equal to `prereg/S0_invariance.json`. SMK: null in 3 of 3 (N2) |
| No tool file changed after the first M3 run | true (`find tools -newer runs/SMK/configs.csv` is empty) |

## Pages (exit 7)

- Rendered here with the `rules/answering.md` §3 command at 1040 px, all 7 pages, and read.
- No horizontal scroll, no overlap. 6 of 6 stages "ran".
- Numbers on the pages equal the saved files. Wording findings: N5, N6.

## Blocking findings

### B1. The check-result path breaks the mock chain (ladder, L2 and L4)

- D-051 and D-052 added `check_runs.py --write-results`, `check_result.json` per run, and `check_result.usable_rows` in `analyze.py --headroom`. The code changed at 22:55, after the last mock chain run (18:24).
- `mock/runs/` holds 0 `check_result.json` in 428 runs. `runs/S1`, `runs/S0` and `runs/S0det` hold 0 as well. Only SMK (3) and S0v2 (30) have them.
- Scratchpad run, copy of `tools/`, `prereg/`, `mock/runs/`, `results/mock/runs.csv`:
  - M1 exit 10 as the repo stands: `refused: no check result for run MOCK_…_cpfa_clustered_s1001`.
  - After `check_runs.py mock/runs --write-results` (428 runs, 0 failed, 1 WARN): `powerlaw: incomplete, 29 runs`, swarm action `not_evaluated`. M1 exit 10 asks for 3 complete distributions.
- So the MVP1 flow no longer runs with the current tools. This is the same class as M2 cycle 1 B1.
- M2-22 is ticked. Its AC is unmet in 2 places:
  - Static: "the D-row states how M1 exit 10 still reads 3 complete distributions with the mock WARN run". D-051 and D-052 do not state it.
  - Gate: the 4 Gate lines (real FAIL probe, real re-run equal to `headroom_prereg_rule.json`, mock FAIL probe, M1 exit 10 re-run) have no log line in `results/real/mvp3/gate_log.txt`, `results/real/mvp2/gate_log.txt` or `results/mock/mvp1/gate_log.txt`.
- Route: `system-architect` decides how the mock chain carries the check result (for example a mock criteria key, or a mock chain step that writes the results). Then `product-manager` re-opens M2-22 or opens the remainder as its own row (`rules/docs.md` §7). The fix ends with a logged M1 chain re-run.
- Not affected: the M3 product outputs. No M3 exit item reads `usable_rows`.

### B2. Three `→ M3` rows are open and their AC fail (hierarchy, task level)

| Row | AC checked here | Result |
| --- | --- | --- |
| M2-21 | `grep -n 'Observed gap: 1 in 1 of 90 runs' results/real/mvp2/root_cause_item4c.md` exits 1 | fails: line 24 still holds the text |
| M2-24 | `grep -nE 'not yet run\|\*\*pending\*\*\|expected equal' results/real/S1/headroom_memo.md` exits 1 | fails: lines 53, 351, 382, 383 |
| M2-25 | `grep -n 'real runs only' DESIGN.md` exits 1 | fails: line 652 |

- Each row says "Done before M3-08". M3-08 lists all three under "Depends on" and is ticked `[x]`.
- `TASKS.md:327` says each of these rows is checked by the gate of the milestone it tags. That gate is this one.
- Route: `product-manager` dispatches the rows (data-analyst for M2-21 and M2-24, system-architect for M2-25). Document edits only. No run is needed.

## Non-blocking findings

| ID | Finding | Class | Route |
| --- | --- | --- | --- |
| N1 | M3-08 Gate line 2 asks for a `tool_sha` scan "logged whole". The gate log has none. Own scan here: 33 of 33 | implementation | main session |
| N2 | D-052 says new criteria files for S0v2 and SMK state `check_warn_counts_as_pass`. No such file exists. S0v2 reuses `prereg/S0_invariance.json` (no key). SMK has no criteria file, `prereg_sha` null | hierarchy (H2) | `product-manager` |
| N3 | D-051 says every analysis that reads a set uses passing runs only. Only `--headroom` calls `usable_rows`. `invariance.py` does not. S0v2 has 2 WARN runs (random s3001, both arms). Under the literal D-051 rule that pair would drop. Exit 6 was read under the criteria file alone, which has no check clause. The D-row needs its scope stated | hierarchy (H2) | `product-manager` |
| N4 | Equivalence covers synthetic input only. No `--replay` case ran, though D-036 and the criteria file describe replay rows. Every benchmark query starts at the nest | reasoning | `data-analyst` |
| N5 | Stage 3 page and the index say "replay cell" 5 times. The 18 cases are synthetic | implementation | `developer` |
| N6 | Stage 6 page shows neither the build it tested (`code_version`, `lib_sha`) nor the 2 WARN lines of `check_S0v2.log`. Stage 5 shows no cost column, the M3-06 subject. Stage 2 chart uses a linear axis, so 5 of 6 bars are invisible | implementation | `developer` |
| N7 | M3-10 AC: the D-row "cites the file path and sha". D-031 cites the path only | hierarchy (H2) | `product-manager` |
| N8 | `PLAN.md` stub (line 74) is stale: "1 in progress (M3-06)", "Next: … M3-08 gate". `TASKS.md` has both ticked. The stub is the truth (`rules/docs.md` §1) | hierarchy (H1) | `product-manager` |
| N9 | Exit 6 names "the build at the `prereg/S2_tuning.json` cut-off". That file does not exist yet. The 15 of 15 holds for the `lib_sha` above only. Any later `src/` change re-opens exit 6 | ladder (L4 note) | `system-architect` |
| N10 | The gate ran on a dirty tree. Manifests carry `git_commit` `8b6e46c` with `git_dirty` 1, and that commit does not hold the v4 source. Identity rests on `code_sha`, `lib_sha` and `patches/ours.diff`. `code_sha` covers 1 file | implementation | main session (commit without a `src/` edit) |
| N11 | Exit 5 has no `collect_runs.py` step, yet stage 5 needs the SMK rows in `runs.csv`. The gate log shows stage 5 "skipped" first, then a collect and a second report run | hierarchy (exit text) | `product-manager` |
| N12 | `CHANGELOG.md` "Invariance evidence" still says "Measured on v3". The v4 result (`results/real/S0v2/invariance.json`) is not in the table (`rules/measurement.md` §2.2) | implementation | main session |
| N13 | M2-20 Gate line (re-run `report.py --phase mvp2`, render stage 6 and index, read) has no log line. The mvp2 pages were rewritten at 22:54, after the last mvp2 gate log (18:24) | implementation | main session |
| N14 | Row shape of `fallback_random` differs. Mock rows carry a target and `reached` (`mock/runs/S2/…/queries.csv`). The v4 logger leaves both empty for a query with no answer (`run_logger.h:67-68`). No real run has produced such a row yet (0 in 561 SMK rows), so the real shape is untested | ladder (L1 note) | `system-architect` |

## MVP ladder

| Check | Result | Note |
| --- | --- | --- |
| L1 schema is the single contract | PASS | `tools/schema.py` sha `cbc4b3dc7a95` unchanged since M2. Real `queries.csv` and `runs.csv` headers equal the mock ones. `check_result.json` is outside `schema.RUN_FILES` (D-052) |
| L2 no pipeline before mocks | ISSUE | B1 |
| L3 mock unmistakable and isolated | PASS | `results/real/runs.csv`: 155 rows, `mock` 0 in all, no `MOCK` text. mvp3 pages name no mock path |
| L4 previous exit closed on a run | ISSUE | B1: the M1 chain no longer runs with the current tools. M2 itself closed on logged runs |

## Hierarchy

| Check | Result | Note |
| --- | --- | --- |
| H1 trace | PASS with N8 | `PLAN.md` and `DESIGN.md` §0 have the mission block. M3 line: `cycle 1/2; recovery 0/2`, M3 → S1 → G1, RQ2. No `budget:` |
| H2 decisions logged | PASS with N2, N3, N7 | D-051 and D-052 exist for the choices since the M2 gate. Their text and the built code differ in scope |

## What a re-review needs

1. B1: a D-row and a design note on the mock check result, the code or criteria change, and a logged M1 chain re-run where exit 10 holds. The M2-22 Gate lines logged.
2. B2: the 3 greps above exit 1.
3. No `src/` change. If `src/` changes, S0v2 re-runs first (N9).

## Probe record (scratchpad copies, repo untouched)

Copies under `<scratchpad>/m3review/proj/`: `tools/`, `prereg/`, `mock/runs/`, `runs/S1/`, both `runs.csv`.
Command form: `OMP_NUM_THREADS=1 timeout 300 uv run python tools/<script> …`.

| Probe | Exit | Output |
| --- | --- | --- |
| mock: `analyze.py --headroom --criteria prereg/S1_headroom_MOCK.json results/mock/runs.csv`, as the repo stands | 1 | `refused: no check result for run MOCK_20261112-000000_cpfa_clustered_s1001` |
| mock: `check_runs.py mock/runs --write-results` | 0 | 428 runs, 0 failed, 1 WARN (powerlaw s1029) |
| mock: the headroom command again | 0 | `powerlaw: incomplete, 29 runs`, swarm `not_evaluated`. Counts PASS 89, WARN 1, FAIL 0 |
| real: `analyze.py --headroom results/real/runs.csv`, as the repo stands | 1 | `refused: no check result for run 20261116-174159_cpfa_clustered_s1001` |
| real: `check_runs.py runs/S1 --write-results` | 0 | 90 runs, 0 failed, 1 WARN |
| real: the headroom command again | 0 | powerlaw 29 runs incomplete, random 30, clustered 30, swarm `not_evaluated`. Equal to `results/real/S1/headroom_prereg_rule.json` in completeness |

- Reading: the real side of M2-22 behaves as D-051 intends once the results are written. The mock side contradicts M1 exit 10. Neither step is in a gate log.

## Other checks

- `git diff HEAD --numstat -- results/real/runs.csv`: 33 lines added, 0 removed. The 122 earlier rows are unchanged.
- `prereg/G1_bench.json` entered git in `b919da6` (2026-11-16 12:15). `bench.csv` first entered git in `be02e22` (15:01). That commit `b919da6` holds no file under `results/real/bench/`.
- Files changed in the repo by this review: this file only.
