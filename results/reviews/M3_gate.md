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

## Cycle 2 (2026-11-17)

- Reviewer gate, `cycle 2/2; recovery 0/2`. Target: "M3 exit" items 0 to 12, rows M3-12, M3-13, M3-14, M2-21, M2-24, M2-25, M2-26.
- State reviewed: git `e5a872f`, working tree clean except `results/real/T7/` (not read, not judged).
- Method: saved outputs only. No build, no ARGoS run, no benchmark run. Python tools ran on scratchpad copies.
- Not judged: the T7 screen in `runs/T7`, and the SMK score level.

### Verdict: PASS

B1 and B2 are closed. S0v2 holds on v5. G1 is unchanged. Non-blocking findings: 13 (C1 to C13).

### Cycle-1 blocking findings

| ID | Result | Evidence |
| --- | --- | --- |
| B1 (a) gap run in mock S2 | closed | `mock/runs`: 428 `check_result.json`, 427 PASS, 1 WARN, the WARN is `S2/MOCK_…_qmap-s2c90_powerlaw_s1001`. `make_mock_runs.py:49` `GAP_RUN` is in S2 |
| B1 M1 exit 10, 3 complete | closed | `results/mock/S1/headroom_MOCK.json`: random, powerlaw, clustered each `is_complete` true, 30 runs. Own re-run on a copy gives a byte-equal json (after key sort) |
| B1 (b) write before analysis | closed | mock log item 2 (`--write-results`) precedes items 4, 6, 7. Real log: SMK and S0v2 written before `invariance.py` and `collect_runs.py`. See C6 for `runs/S1` |
| B1 (c) `invariance.py` lists, no filter | closed | `invariance.py:101-102, 166, 180`: reads the verdict, lists `warn_runs`, drops no run. Only `analyze_modes.py:88` calls `usable_rows`. `invariance.json` `warn_runs` holds the 2 WARN runs of `check_S0v2.log` |
| B1 design and decision | closed | D-053. `DESIGN.md:707` states (a), (b), (c) |
| B2 M2-21 grep | closed | exit 1 here. Line 24 gives the bound label "chosen with margin, no derivation". Line 26 names `prereg_rule_inputs.json` |
| B2 M2-24 grep | closed | exit 1 here. Sensitivity label at lines 67 and 266 |
| B2 M2-25 grep | closed | exit 1 here. `DESIGN.md:653` lists `mock_generator_seed` as the one mock-only key |

### Exit items 9 to 12 and the re-run items

| Item | Result | Evidence |
| --- | --- | --- |
| 1 build | PASS | log item 1, exit 0, `CODE_VERSION` v5. No `src/` file is newer than the libraries |
| 2, 3 benchmark and equivalence | PASS | 126 rows: 108 synthetic and 18 replay. 21 "A and B equal" lines, 0 differ. See "Benchmark replay" |
| 4 G1 | PASS | unchanged. See "Benchmark replay" |
| 5 SMK | PASS with C1 | the 3 v4 runs are kept (D-054). `check_runs.py` 0 failed, 0 warnings |
| 6 S0v2 | PASS | 15 of 15 on 2 builds, on v5. See "S0v2" |
| 7 report | PASS with C7 | 6 stage pages and the index, rendered and read here |
| 9 collect | PASS | `runs.csv` 155 rows. Diff `367ba0d`..`e5a872f`: 30 S0v2 rows replaced by 30 S0v2 rows, no other row touched |
| 10 mock chain | PASS | M1 items 1 to 11 logged, each with the expected exit. Gap WARN in S2. 3 complete distributions. C7 same-build line: exit 1, pair random 3001 named. M2-26 lines logged (C3) |
| 11 B2 greps | PASS with C6 | exit 1 for all 3 here. The gate log holds no line for them |

### S0v2 (exit 6)

- 15 `cpfa` manifests: `code_version` v5, `code_sha` `d42b18041645`, `lib_sha` controller `a61a5f2cb6f4`, loop `bb42b670c32c`, map `2cd9b65ece1f`. These equal the files on disk.
- 15 vendor manifests: `lib_sha` `e15edb31ac69`, `58f299b54133`, equal to `build_baseline/`.
- All 30: `git_commit` `367ba0d`, `git_dirty` 0, `tools_dirty` 0, `prereg_sha` equal to `prereg/S0_invariance.json`, `tool_sha` equal to the 3 tool files on disk.
- `git show 367ba0d:…/CPFA_loop_functions.cpp` has sha `d42b18041645`. So the commit holds the v5 source (N10 closed for S0v2). `src/` has no diff from `367ba0d` to `e5a872f`.
- The v4 runs sit in `x_runs_archive/S0v2_v4`, the v4 result in `results/real/S0v2/x_invariance_v4.json`.
- Own recompute: `cmp` of `forage_per_minute.csv`, `metrics.collected`, and the last 2 `stdout.log` lines without `IS_METRICS`, per pair. 15 of 15 equal.
- Own re-run of `invariance.py runs/S0v2` on a copy: json equal to the repo file after key sort. `build_differs` true in 15 pairs.
- `patches/ours.diff` equals the live diff of `vendor/…/source` against `src/source` (hunk hash `f404acdddabd` on both). Added RNG lines: 3.

### Benchmark replay (N4) and G1

- The 3 replay cases use `points.csv` of the 3 SMK runs: 10 m, recording period 2 s, 133, 137 and 132 queries. All "A and B equal".
- `prereg/G1_bench.json` `judged_scope.input_note` already says "Replay rows are reported, not judged". No criteria edit: the file has one commit (`b919da6`), sha256 `92ab5325…`, equal to `G1_verdict.json` `criteria_sha256`.
- The 108 synthetic rows equal `x_bench_m3c1.csv` in every column except the timing column.
- Own recompute from `bench.csv`, synthetic, 80 m, period 2 s: B median 133 (≤ 4000). B 133 vs `grid_eq` 582,088. A cells touched 22.16 % at 80 m and 83.61 % at 40 m, B 157,456 vs A 524,288 bytes. Same 3 lines as cycle 1.
- `G1_verdict.json` `bench_csv_sha256` equals the new `bench.csv` (`f166af4a…`). The verdict and line values equal `x_G1_verdict_m3c1.json`.
- Still open under N4: whether queries that all start at the nest are enough (C10).

### M2-26 lines

| Line | Result | Evidence |
| --- | --- | --- |
| Real FAIL case dropped | PASS | log: random 29 runs after `s1003` is set to FAIL. Own probe on a copy gives the same output. The NOTE text is in `headroom.json` `notes`, not in the log (C3) |
| Real completeness equals `headroom_prereg_rule.json` | PASS, by own check | first comparison printed `{}` and proves nothing, as the log says. The corrected one prints `(None, 29)`: the first field is None on both sides, so one key is still wrong (C3). Own `jq` on `is_complete` and `n_runs`: powerlaw false 29, random true 30, clustered true 30, on both files |
| Mock FAIL case on a copy | PASS | log: powerlaw 29 runs, `not_evaluated`. `check_runs.py mock/runs` in the repo: 428 runs, 0 failed (own re-run on a copy of the repo state) |
| M1 exit 10 re-run | PASS | see B1 |

### Cycle-1 non-blocking findings

| ID | State now |
| --- | --- |
| N1 | scan logged as one count line, "33 of 155" (C6). Own scan: 30 S0v2 and 3 SMK manifests carry 12-hex `tool_sha` per tool and `tools_dirty` |
| N2 | reason written by `make_runs.py:202-214`. D-row: open row M3-15 (C2) |
| N3 | closed by D-053 (c) and `warn_runs` |
| N4 | replay case ran. Remainder is an open item (C10) |
| N5 | fixed. `grep -rn 'replay cell' tools/ results/real/mvp3/*.html` finds nothing |
| N6 | stage 6 shows `code_version` v5, `lib_sha` and the 2 WARN lines. Stage 2 uses a log axis. Stage 5 shows `n_queries` only (C7) |
| N7 | open row M3-15 (C2) |
| N8 | recurs (C5) |
| N9 | `DESIGN.md:753` names the trigger and the v5 re-run. See C13 |
| N10 | closed for S0v2 (`git_dirty` 0, commit holds v5). SMK manifests keep `git_dirty` 1 (v4, fixed evidence) |
| N11 | exit 9 |
| N12 | partly fixed (C4) |
| N13 | `report.py --phase mvp2` re-run logged, exit 0 |
| N14 | mock `fallback_random` rows leave the last 4 columns empty (4,976 rows), as `run_logger.h` does. `DESIGN.md:479` gives the one shape. No real `fallback_random` row exists yet |

### Non-blocking findings, cycle 2

| ID | Finding | Class | Route |
| --- | --- | --- | --- |
| C1 | Exit 5 rests on the 3 v4 SMK runs. The gated build is v5. The v4 to v5 diff (`x_ours_v4.diff` vs `ours.diff`) adds `SenseFoodOnTravel`, called only behind `sense_on_travel == 1` (default 0), one counter and one `IS_METRICS` field. So exit 5 holds by v4 runs plus a static argument, not by a v5 `qmap` run | ladder (L4 note) | `system-architect` |
| C2 | M3-15 is open: `DECISIONS.md` has no row for N2 or N7. M3-13 lists M3-15 under "Depends on" and is ticked with no `AC PARTIALLY MET` note (`rules/docs.md` §7). Not blocking: it is not an exit item, both findings were non-blocking in cycle 1, and no judged result reads either row. M3-15 closes before `PLAN.md` marks M3 closed | hierarchy (H2) | `product-manager` |
| C3 | The corrected M2-26 comparison still reads one wrong key (`None`). The log proves equal run counts only. The log shows the drop, not the NOTE line | implementation | main session |
| C4 | `CHANGELOG.md`: the v5 row says "Not run yet". The evidence row gives `results/real/S0v2/invariance.json` as the v4 result. That file now holds v5. The v4 file is `x_invariance_v4.json` | implementation | main session |
| C5 | `PLAN.md:23` still reads `cycle 1/2` for M3. The stub (line 75) lists M2-21, M2-24, M2-25, M2-26, M3-13, M3-14 as open and M3-12 in progress. `TASKS.md` has them ticked. The v5 `src/` change (T7, D-055) has no `TASKS.md` row | hierarchy (H1) | `product-manager` |
| C6 | M3-13 Gate lines with no log line: `find src -newer`, the 3 B2 greps (exit 11), the `tool_sha` scan "logged whole". `check_runs.py runs/S1 --write-results` ran on a copy only. The repo has 0 of 90 results in `runs/S1`, so real `--headroom` still refuses in the repo | implementation | main session |
| C7 | Stage 3 page and the index say 18 synthetic cells. The 3 replay cases of `bench_log.txt` (21 lines) are on no page. Stage 5 shows `n_queries` but no per-query cost column. Stage 1 and 6 say "M3 build" beside `code_version` v5 | implementation | `developer` |
| C8 | "Clean tree" means `src/` and `tools/` clean. `git_stamp` reads `git status -- src`. The log header says 20 dirty files | implementation (wording) | main session |
| C9 | `tools/schema.py` changed after M3-12 (D-057): `SET_CELLS` takes a seed range per distribution, set T7 added. sha `cbc4b3dc7a95` → `a3201ef9bea7`. Column lists have no diff. The M1 chain re-ran on the new file. The SMK manifests pin the old sha | ladder (L1 note) | `system-architect` |
| C10 | The N4 open item still says "synthetic input only". The replay case ran without a D-row. It is inside the committed criteria ("reported, not judged"). The nest-start question stays open before M5-07 | reasoning | `data-analyst` |
| C11 | A developer re-ran `report.py` for mvp2 and mvp3 after the gate run (log, last block). M3-12 says developers never run. After that fix only stage 6 was rendered by the gate. All pages were rendered here | implementation (process) | main session |
| C12 | Set T7 has no mock set (D-057 (c)), and the T7 screen started before this gate closed. Not judged here. The M4 gate checks it under L2 and L4 | ladder (note) | `system-architect` |
| C13 | Exit 6 names the build at the `prereg/S2_tuning.json` commit. That file does not exist yet. The 15 of 15 holds for the v5 `lib_sha` above only | ladder (L4 note) | `system-architect` |

### MVP ladder

| Check | Result | Note |
| --- | --- | --- |
| L1 schema is the single contract | PASS with C9 | `runs.csv` and `queries.csv` headers equal on mock and real. `fallback_random` shape is one (N14) |
| L2 no pipeline before mocks | PASS with C12 | the check-result path ran on mock data: 428 results, headroom, and the mock FAIL case |
| L3 mock unmistakable and isolated | PASS | `results/real/runs.csv`: 0 `MOCK`. `results/mock/runs.csv`: `mock` 1 in 428 rows. Breakages b4 and b5 refuse a real output path for mock input. No mvp3 page names a mock path |
| L4 previous exit closed on a run | PASS with C1, C13 | the M1 chain re-ran whole with the current tools (mock log, 2026-11-17 03:34) |

### Hierarchy

| Check | Result | Note |
| --- | --- | --- |
| H1 trace | PASS with C5 | M3 → S1 → G1, RQ2. Counters within bounds. No `budget:` |
| H2 decisions logged | PASS with C2 | D-053 to D-057 cover the choices since cycle 1 |

### Pages

- Rendered here with the `rules/answering.md` §3 command at 1040 px and read: the mvp3 index, stages 1 to 6, and `results/mock/mvp1/stage_2_check_MOCK.html`.
- No horizontal scroll, no overlap. 6 of 6 stages "ran". The mock page carries the MOCK DATA banner and the S2 WARN line.
- Numbers equal the saved files: 126 rows, 21 rows per structure, 18 synthetic cells, G1 3 lines pass, SMK 123, 162, 165, S0v2 15 of 15.

### Probe record (scratchpad copies)

Copies under `<scratchpad>/m3review_c2/proj/`: `tools/`, `prereg/`, `mock/runs/`, `runs/S0`, `S0det`, `S0v2`, `S1`, `SMK`, both `runs.csv`.
Command form: `OMP_NUM_THREADS=1 timeout 300 uv run --project <repo> python tools/<script> …`.

| Probe | Exit | Output |
| --- | --- | --- |
| mock `analyze.py --headroom --criteria prereg/S1_headroom_MOCK.json` | 0 | 3 distributions with values, `no_listed_action` |
| mock `check_runs.py mock/runs` | 0 | 428 runs, 0 failed, 1 WARN (S2) |
| mock `invariance.py mock/runs/S0` | 0 | 15 of 15, 0 WARN runs |
| real `invariance.py runs/S0v2` | 0 | 15 of 15, 2 WARN runs listed |
| real `--headroom`, as the repo stands | 1 | `refused: no check result for run 20261116-174159_cpfa_clustered_s1001` |
| real `check_runs.py runs/S1 --write-results`, then `--headroom` | 0, 0 | 90 runs, 1 WARN. powerlaw 29 incomplete, random 30, clustered 30 |
| real FAIL probe, random `s1003` | 0 | random 29 and powerlaw 29 incomplete. `notes` holds 2 "NOTE run dropped" lines |

- Files changed in the repo by this review: this file only.
- One stray file outside the scratchpad: `/tmp/x` (a diff output, written by mistake). Not removed (no `rm`).

### Additions after the last checks (cycle 2)

- Count correction: non-blocking findings are 14 (C1 to C14).
- C1 addition: the 15 v5 `cpfa` runs of S0v2 pass `check_runs.py`, so the new `IS_METRICS` field parses.
- G1: `lines` and `judged_values` of `G1_verdict.json` and `x_G1_verdict_m3c1.json` have no diff (own `jq` diff).
- N14: 4,976 of 4,976 mock `fallback_random` rows end with 4 empty columns.
- M2-24: the status lines name M2-17 and `results/real/mvp2/gate_log.txt` (memo lines 55, 356, 389, 390).
- M2-25: `DESIGN.md:651-653` states `cpfa_attributes`, `tool_sha` and `tools_dirty` for mock and real, and the one mock-only key.
- Log item 10, `headroom_memo_derived.json`: the diff `367ba0d`..`e5a872f` is 1 line, `runs_csv_sha256`. No derived number moved. The script reads `headroom.json` and `runs.csv`, not `usable_rows`.

| ID | Finding | Class | Route |
| --- | --- | --- | --- |
| C14 | Manifest key paths, mock S0 `cpfa` vs real S0v2 `cpfa`: real has `params.n_travel_pickups` (D-056) and 8 more `params.cpfa_attributes` keys. Mock has `params.mock_generator_seed`. `DESIGN.md:651-653` names one allowed difference and says mock `cpfa_attributes` has the same keys. All differences sit inside the open `params` object. Top-level keys are equal | ladder (L1 note) | `system-architect` |
