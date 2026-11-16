# M1 recover, approach 0: architect diagnosis and plan (B3, B4, N5, T6 columns)

**Result: every B4 path is shown in the minimum viable product 1 (MVP1) cycle. Two paths are shown without the mock: the benchmark (real data, no backend) and `run_argos.py` (needs the simulator). One developer round, then one gate run.**

- Date: 2026-11-16. Author: `system-architect`. Counters: cycle 1/2, recovery 0/2. The next gate review is cycle 2/2, the last on this approach (K1).
- Hierarchy line: M1 → S1 → G1, G2, G3 (`PLAN.md` mission block).
- Input read: `results/reviews/M1_gate.md`, `DESIGN.md` §3.6 T6, §6.4 to §6.7, §7, `DECISIONS.md` D-001 to D-037, `TASKS.md` M1 exit, `tools/collect_runs.py` `out_guard`, `tools/analyze.py` `run_analysis`, `tools/analyze_modes.py`, `tools/run_argos.py` `read_outcome`, `tools/check_runs.py`, `tools/invariance.py`, `tools/report.py` stage list.
- This file writes no code and runs nothing. `DESIGN.md` is not edited here. Step 1 edits it after the D-rows exist.

## 1. The flow after the fix

```
make_mock_runs.py ─> mock/runs/{S0,S0det,S1,S2,S3}/ (428 runs, configs.csv per set)
      │
      ├─> check_runs.py mock/runs ──────────────────────────────> exit 0
      ├─> collect_runs.py ─> results/mock/runs.csv (45 columns)
      │        ├─> invariance.py mock/runs/S0 ─> results/mock/S0/invariance_MOCK.json   (new stage)
      │        ├─> invariance.py --determinism <S0det a> <S0det b>                         (new stage)
      │        ├─> analyze.py --headroom (S1_headroom_MOCK.json) ─> results/mock/S1/   (new stage)
      │        └─> analyze.py --set S3 ─> results/mock/S3/
      │
results/real/bench/bench.csv (real, saved) ─> analyze.py --bench ─> results/real/bench/   (real stage)
      │
report.py --phase mvp1 ─> results/mock/mvp1/  7 stage pages + index.html
                          stage 7 page: REAL label, links the real chart, no _MOCK suffix

Every writer: output kind = input kind, checked before any mkdir (B3 rule, §2)
```

## 2. B3 diagnosis and rule

**Cause.** The isolation rule exists once, in `collect_runs.out_guard` (`tools/collect_runs.py:145-154`). The other writers build their output folder from the input path: `analyze.py:320`, `analyze_modes.py:38` (bench) and `:88` (headroom). `invariance.py` takes any `--out`. So isolation holds only for the first writer in the chain. A hand copy of `runs.csv` skips it.

**Rule (one sentence set, one function).**

| Item | Rule |
| --- | --- |
| Kind of the input | Run folders: manifest `mock`. `runs.csv`: the `mock` column. `bench.csv` has no flag: the criteria file `mock` key |
| Mixed or disagreeing kinds | Refuse. This includes rows and criteria file of different kinds (already in `load_rows`) |
| Allowed output root | Mock: `<project>/results/mock/`. Real: `<project>/results/real/` |
| `<project>` | The parent of the `tools/` folder of the running script, as `collect_runs.RESULTS` does now. So scratchpad copies of `tools/` and `results/` still run |
| Path test | On the resolved path (`Path.resolve()`), so `results/mock/../real/` is caught |
| When | Before any `mkdir` or write. A refusal exits 1 and leaves no file and no folder |
| Where the code lives | One function in `tools/run_io.py`, for example `out_kind_refusal(out, is_mock) -> str or None`. `collect_runs.out_guard` calls it. No second copy |
| Callers | `collect_runs.py`, `analyze.py` set mode, `--headroom`, `--bench`, `invariance.py` root mode, `report.py` |
| Report pages | `report.py` output folder is `results/<kind>/<phase>/`, with kind = the phase kind (mvp1 = mock). A page may show a stage of the other kind. That page names its kind in the title and in the index table, and its file name carries the kind of its data (`_MOCK` only for mock data, D-020) |
| `invariance.py` | The line `invariance.py:96` ("reads real runs only") is replaced by the rule above. A mock root writes `results/mock/S0/invariance_MOCK.json`. A mock root with `--out` under `results/real/` is refused |

- Why one function: `rules/core.md` "a rule sentence lives in one place" applies to code too (DESIGN §6.5 contract, `rules/development/code.md` "no duplicated logic").
- What stays: the `_MOCK` suffix and "MOCK DATA" titles (the "unmistakable" half already holds, `M1_gate.md` §3 B3).

## 3. B4 diagnosis and path decisions

**Cause.** M2 and M3 code was written while M1 was reopened for schema v2 (D-026). The MVP1 cycle was not extended to the new paths. The ladder needs each path shown on mock before a real run uses it (`.claude/CLAUDE.md` invariant "No pipeline before the flow is demonstrated on mocks").

**Decision: no path is exempted by convenience.** Each line cites the ladder rule that places it.

| Path (reviewer B4 table, split) | Decision | How it is shown | Rule line |
| --- | --- | --- | --- |
| Headroom: `analyze.py --headroom`, `analyze_headroom.py`, `analyze_modes.run_headroom` | Show on mock | Mock S1 (90 runs, exists) + `prereg/S1_headroom_MOCK.json` → `results/mock/S1/headroom_MOCK.json` and a stage page | MVP1: every stage on mock |
| `prereg/S1_headroom.json` | Not edited | The mock criteria file is a copy with `"mock": true` and "MOCK" in the title, as M1-10 did for S3 | `rules/measurement.md` §1 |
| Vendor arm: header-only rule in `check_runs.py`, `collect_runs.py` empty cells | Show on mock | New mock set S0: arms `vendor`, `cpfa` × 3 distributions × seeds 3001 to 3005 (30 runs). Vendor runs copy the real vendor shape (§3.1) | MVP1: every stage on mock |
| `invariance.py` root mode | Show on mock | Mock S0 `cpfa` per-minute rows equal the vendor rows (switch off). Expected 15 of 15. One edited row on a scratchpad copy must fail | MVP1 |
| `invariance.py --determinism` | Show on mock | New mock set S0det: `vendor`, `random`, seed 3001, 2 runs of one cell. This also shows how check and collect treat a planned duplicate cell. Code read: `check_runs.keep_latest` keeps one for the cell checks and prints a NOTE, not a problem. `collect_runs.main` writes one row per run folder. So 2 rows, as M2 exit 5 expects. The mode prints only. Its line goes into the gate log and onto the invariance stage page | MVP1 |
| `run_argos.py` vendor branch | Shown through its output shape only | It calls `argos3`. The mock generator stands in for it by design. The mock vendor manifest copies the fields `read_outcome` leaves null for `vendor` (`run_argos.py:137-168`) | MVP1: the mock replaces the backend |
| `make_runs.py` `run.argos` writer | Shown through its output shape only | Same reason. Its pure `configs.csv` row function is reused by the mock (next row) | MVP1 |
| `configs.csv` (D-033 a) | Show on mock | Every mock set folder gets one, built by importing the `make_runs.py` row function. No second copy of the logic | MVP1. Same file set as real |
| Mock S2 set (for `configs.csv` values, T6 and hybrid columns) | Show on mock | Arms `qmap-s2c90` (`walk`, `block_tour` 1, `r_halo` 0, `q_map` 0.5, `t_res` 60, the D-037 matched config) and `qmap-s2c91` (`hybrid`, `r_halo` > 0, `block_tour` 0). 3 distributions × seed 1001 (first S2 tuning seed, DESIGN §6.1) = 6 runs. Numbers 90 and 91 lie outside Table 6b on purpose | MVP1. Without it `n_block_*` and `n_crowd_switch` are empty in every mock row |
| Cell lists for S0det and S2 | Explicit in `make_mock_runs.py` | Both sets are absent from `schema.SET_CELLS`. The generator holds its own cell list for them. `schema.SET_CELLS` is not changed | Schema is the single contract |
| Benchmark: `analyze.py --bench`, `analyze_bench.py`, `cost_vs_arena` | Run on real data | `results/real/bench/bench.csv` exists and needs no backend. Re-run `--bench` real → real (it also takes the B1 shas). Report stage 7 reads `G1_verdict.json` and links the real chart | `.claude/CLAUDE.md`: "When real data exists and no backend is needed, run the stage on real data" |
| `G1_verdict.json` | Re-written by the re-run | Main session first renames the old file to `x_G1_verdict_v1.json`. The `G1` value must equal the old one. Same criteria, same input: a change is a defect and gets a root-cause memo | `rules/core.md` soft-delete, `rules/measurement.md` §1 (criteria unchanged) |
| `invariance.py` criteria | None needed | Code read: `invariance.py` reads no criteria file. Exact equality is its rule | none |

### 3.1 Mock vendor run shape (copy of the real writer)

| Field | Vendor value |
| --- | --- |
| `queries.csv`, `points.csv` | header only (`schema.HEADER_ONLY_ARMS`) |
| `metrics.n_departures`, `travel_s`, `search_s`, `n_crowd_switch`, `n_halo_dropped`, `n_giveup`, `n_spiral_start`, `n_block_tour`, `n_block_cells_reached` | null (no `IS_METRICS` line) |
| `layout_sha` | null in the manifest (`run_argos.py:138`), empty cell in `runs.csv` |
| `lib_sha.map` | null |
| `collision_s` | a number (every arm) |
| `stdout.log` | starts `MOCK`, has the score line and a `NestRadius=` line, no `IS_METRICS` line |

## 4. T6 columns (D-037) in the same round

| Item | Contract |
| --- | --- |
| Names | `n_block_tour`, `n_block_cells_reached`, int |
| Position in DESIGN §6.5 and `schema.RUNS_COLUMNS` | After `n_spiral_start`, before `pickup_near_share_1m`. 43 → 45 columns |
| `schema.METRICS_KEYS` | Add both, after `n_spiral_start` |
| Build | The `IS_METRICS` line prints both, 0 when off (`CHANGELOG.md` v3) |
| `run_argos.py` | Value only when `run.argos` has `BlockTour` = 1. Null otherwise, as `n_crowd_switch` (`run_argos.py:180-185`). `BlockTour` = 1 and a missing key: the run fails |
| `make_runs.py` | Accept `BlockTour` now. The comment at `make_runs.py:53` ("not built yet") goes |
| `collect_runs.py` | Copies the metrics value. Null → empty cell |
| `check_runs.py` | Both null or both set. Set: `n_block_cells_reached` ≤ 4 · `n_block_tour` (4 cells per tour, DESIGN §3.6 Figure 4c). No lower bound (an edge jump can end a tour early) |
| Mock | Set only in `qmap-s2c90` runs. Values > 0 |

## 5. N5: exact DESIGN line fixes (step 1, architect)

| Where | Now | Fix |
| --- | --- | --- |
| `DESIGN.md:19` (§0) | "No `PLAN.md` exists yet", draft goal IDs | Quote the `PLAN.md` mission block (`rules/docs.md` §0.1, N9) |
| `DESIGN.md:503` | `results/bench/bench.csv` | `results/real/bench/bench.csv` |
| §6.4 layout | no `configs.csv` | add `runs/<set>/configs.csv` and `mock/runs/<set>/configs.csv` (D-033 a) |
| §6.4 bullets | no isolation rule | add the §2 rule as one bullet. This is its one place in the docs |
| `DESIGN.md:612` | `lib_sha` "(controller, loop functions, 12 hex)" | add `map` (D-034 item 6) |
| `DESIGN.md:623` | `set` "S0 to S5" | "S0 to S5, S0det, S0v2, SMK (`schema.SETS`)" |
| §6.5 | 43 rows | add the 2 T6 rows at the §4 position. Header line says 45 columns |
| §6.6 | 7 items | add item 8: the `n_block_*` pair rule of §4 |
| `DESIGN.md:677` | `verdict.json` holds the analysis code hash | "the sha of `analyze.py` and of each helper that touches rows or pairs" (B1) |
| `DESIGN.md:680` | `report.html` | `index.html` (D-020) |
| `DESIGN.md:682-685` | SciPy option text, `../01_pheromone/pyproject.toml` | one line: numpy only (D-011) |
| §6.7 table | no headroom or invariance output | add `headroom.json` and `invariance.json` rows |
| `DESIGN.md:707` (§7 Table 7, M1 row) | 300 S3 runs, `report.html` | the §1 flow: 428 mock runs, 7 stages, bench on real data, `index.html` |

- Hits of the step 1 grep found now (2026-11-16): lines 19, 503, 680, 707. Lines 683, 748, 778 name SciPy as a resolved item and stay.

Not DESIGN, handed on:

- `tools/schema.py:84` and `:121`: stale comments (developer, step 2).
- `prereg/S3_eval_MOCK.json:5` `"schema_version": 1`: the file's own version, per its key name. Left as is. data-analyst names the key in the next criteria file (open item, non-blocking).

## 6. Candidate steps (simplest first, each check written before it runs)

Map of cycle-2 checks (`M1_gate.md` §6) to steps:

| §6 item | Step |
| --- | --- |
| 1 B1 shas | 2, checked in 3 |
| 2 B2 interval | 1 (case, AC), 2 (code), checked in 2 |
| 3 B3 guard | 1 (D-row, DESIGN), 2 (code), checked in 3 |
| 4 B4 paths | 1 (D-row), 2 (mock sets, stages), checked in 3 |
| 5 gate log | 3 |
| 6 N3 to N9 rows | 1 |

### Step 1. Contract docs and prerequisites (no code)

| Part | Agent |
| --- | --- |
| Log the 2 D-rows of §7 | `product-manager` (Fable decides, owner rule) |
| DESIGN fixes of §5 | `system-architect` |
| `prereg/S1_headroom_MOCK.json`, and the B2 hand-worked interval case | `data-analyst` |
| Rewrite M1 exit (§8), new M1 task rows, M1-06 and M4-06 AC lines (B2), rows or open-item lines for N3, N4, N6, N7, N9 | `product-manager` |

Pass check (all must hold):

1. `DECISIONS.md` has both rows before any step 2 code starts.
2. DESIGN §6.5 lists 45 columns. The 2 T6 rows sit after `n_spiral_start`.
3. `grep -nE 'report\.html|results/bench/bench\.csv|No .PLAN\.md. exists|\| S0 to S5 \||loop functions, 12 hex\)' DESIGN.md` returns nothing (exit 1).
4. `prereg/S1_headroom_MOCK.json` keys equal `prereg/S1_headroom.json` keys. Only `mock`, `title` differ in value. `git diff prereg/S1_headroom.json` is empty.
5. TASKS M1 exit names 428 runs, 45 columns, 7 stage reports, and the B3 probe. No old exit is removed or weakened.

Fail: a check above fails → fix in step 1. Step 2 does not start.

### Step 2. One developer round (code, static AC)

Scope, all in one dispatch:

- B1: `analyze.py` set mode records `analyze_io.py` and `analyze_figures.py` shas through `analyze_io.provenance()`. `analyze_modes.HELPERS` adds `analyze_io.py` and `analyze_modes.py`. `invariance.json` records `invariance.py` and `run_io.py` shas. `analyze.py:9` is rewritten to be true.
- B2: `--selfcheck` asserts the `[20, 20]` interval and the data-analyst's nonzero-width or pairing case.
- B3: the §2 function and its 6 callers. `invariance.py:96` replaced.
- B4: `make_mock_runs.py` adds S0, S0det, S2 and `configs.csv` per set (§3). `report.py` adds 2 stages (invariance, headroom). The bench stage reads saved real outputs, labelled REAL. Stage order as §1. Per-stage kind replaces the fixed `True` and `_MOCK` (N7). Stage 7 Why says M3.
- T6: §4 in `schema.py`, `run_argos.py`, `make_runs.py`, `collect_runs.py`, `check_runs.py`, `make_mock_runs.py`.

Pass check (developer static, then main session on a scratchpad copy, `OMP_NUM_THREADS=1 timeout 300 uv run python ...`):

1. `grep -n 'def out_kind_refusal' tools/*.py` prints exactly 1 line, in `tools/run_io.py`.
2. `grep -n 'is_relative_to' tools/*.py` prints exactly 1 line, inside that function. `collect_runs.out_guard` holds no `is_relative_to` (it calls the function).
3. `analyze.py --selfcheck` exits 0 on the new code.
4. Each of the 5 surviving mutants of `M1_gate.md` §3 B2 makes `--selfcheck` exit 1: unpaired resampling, level ignored, bootstrap denominator, seed and count ignored, mean of per-seed ratios.
5. `schema.RUNS_COLUMNS` has 45 names. Its order equals DESIGN §6.5 (program diff, empty).
6. No `mock/runs` file is edited by hand. `make_mock_runs.py` twice gives identical files (`diff -rq`).

Fail: a mutant survives or a diff is non-empty → the developer fixes in the same round. A needed schema change beyond §4 → back to step 1 (new D-row). The schema is never forked.

### Step 3. M1 gate re-run (main session), then reviewer cycle 2/2

All commands in the PLAN form, in this order. Expected exit codes in brackets. The whole `results/mock/mvp1/gate_log.txt` is rewritten.

0. Clean start, soft delete only (no `rm`, precedent `mock/x_runs_v1/`): rename `mock/runs/` to `mock/x_runs_v2/`, and `results/mock/` to `results/x_mock_v2/`. The reviewer then diffs a fresh copy against a tree with no stale pages or runs.
1. `make_mock_runs.py`: 428 runs (S0 30, S0det 2, S1 90, S2 6, S3 300). Every runid starts `MOCK_`. Each set folder has `configs.csv`. [0]
2. `check_runs.py mock/runs` [0]
3. `collect_runs.py mock/runs --out results/mock/runs.csv`: one row per run, 45 columns, DESIGN §6.5 header. `n_block_*` non-empty only in `qmap-s2c90` rows. `n_crowd_switch` non-empty only in `qmap-s2c91` rows. [0]
4. `invariance.py mock/runs/S0 --out results/mock/S0/invariance_MOCK.json`: 15 of 15. [0]
5. `invariance.py --determinism <S0det run a> <S0det run b>` [0]
6. `analyze.py --headroom --criteria prereg/S1_headroom_MOCK.json results/mock/runs.csv`: `results/mock/S1/headroom_MOCK.json` with all 3 distributions complete. [0]
7. `analyze.py --set S3 --criteria prereg/S3_eval_MOCK.json results/mock/runs.csv`: outputs as old exit 4. `verdict_MOCK.json` holds the helper shas. [0]
8. `analyze.py --selfcheck` [0]
9. Rename `results/real/bench/G1_verdict.json` to `x_G1_verdict_v1.json`. `analyze.py --bench results/real/bench/bench.csv`: new `G1_verdict.json` holds helper shas. Its `G1` value equals the `x_` file. [0]
10. Breakages, each on a scratchpad copy, each must exit nonzero and name the cause:
    - the 3 old ones (renamed column, changed `collected`, mixed root) [1]
    - B3 probe: mock `runs.csv` copied into `results/real/`, `analyze.py --set S3` and `--headroom` [1], and no new file or folder appears
    - `invariance.py` on mock S0 with `--out results/real/S0/x.json` [1]
    - one edited `cpfa` per-minute row in mock S0 → `invariance.py` names the pair and minute [1]
    - `n_block_cells_reached` > 4 · `n_block_tour` in one mock S2 manifest → `check_runs.py` [1]
11. `report.py --phase mvp1`: 7 stage pages and `index.html`. Stage 7 title says REAL, its file name has no `_MOCK`. Rendered with the `rules/answering.md` §3 command: no horizontal scroll, no overlap. [0]

Pass: items 1 to 11 as written. Then `reviewer`, cycle 2/2.
Fail: one item fails → root-cause memo next to the gate log. The gate review still runs and decides. A second ISSUE fires K1 (S1 stop, new approach through `recover`).

## 7. D-row drafts (IDs: next free, another session edits the docs)

| ID | Date | Decision | Why (line served) | Rejected | Decided by | Evidence | Supersedes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D-0xx | 2026-11-16 | Isolation rule (B3): an output's folder kind equals its input's kind. Kind = manifest or `runs.csv` `mock`, or the criteria `mock` key for `bench.csv`. Mock writes only under `<project>/results/mock/`, real only under `<project>/results/real/`, `<project>` = parent of the running `tools/`. Tested on the resolved path, before any mkdir. One function in `tools/run_io.py`, called by `collect_runs.py`, `analyze.py` (set, `--headroom`, `--bench`), `invariance.py`, `report.py`. `invariance.py` accepts a mock root under this rule. Report pages may show both kinds, each labelled, file name by data kind | M1 → S1 → G2, G3 (a verdict file must never mix kinds) | guard in `collect_runs.py` only (a hand copy reaches `results/real/`, `M1_gate.md` B3 probe), one guard per tool (one rule in 6 places), name suffix only (unmistakable but not isolated) | system-architect, Fable logs (owner-delegated) | `results/reviews/M1_gate.md`, `results/reviews/M1_recover_architect.md` | none (clarifies D-020: names carry their data kind) |
| D-0xx+1 | 2026-11-16 | MVP1 paths (B4): the MVP1 cycle shows every M2 and M3 path before M2 opens. Mock adds S0 (30), S0det (2), S2 (6: `qmap-s2c90` T6 matched config, `qmap-s2c91` hybrid with halo) and `configs.csv` per set: 428 runs. New stages: invariance and determinism on mock S0, headroom on mock S1 with `prereg/S1_headroom_MOCK.json`. Benchmark stage runs on the saved real `bench.csv` (real data, no backend). `run_argos.py` and the `make_runs.py` argos writer are shown by output shape only (they need the simulator). T6 columns `n_block_tour`, `n_block_cells_reached` enter schema v2 after `n_spiral_start` (45 columns), empty unless `block_tour` = 1 | M1 → S1 (ladder: no pipeline before the flow is shown on mocks) | exempt headroom and vendor arm (the M2 gate would run them unshown), mock benchmark (real data exists, `.claude/CLAUDE.md` first-cycle rule), T6 columns in a later round (a second M1 reopen, D-037 asked for one round), a schema v3 bump (columns are additive inside the v2 reopen, D-026, D-033 b precedent) | system-architect, Fable logs (owner-delegated) | `results/reviews/M1_gate.md`, `results/reviews/M1_recover_architect.md`, `results/real/bench/bench.csv` | none (implements D-037 columns) |

## 8. M1 exit text for `product-manager` (extended, not loosened)

- Old exits 1 to 7 stay, with new counts: 390 → 428 runs, 43 → 45 columns, 5 → 7 stage reports.
- Old exit 7 wording "cost chart stage is skipped, not built yet" is replaced by "stage 7 reads the real benchmark outputs, labelled REAL". This tightens it: a stage that was skipped must now run.
- New exits: §6 step 3 items 4, 5, 6, 9, and the new breakages of item 10.
- Gate log: full lines, in exit order, PLAN command form (N1).
