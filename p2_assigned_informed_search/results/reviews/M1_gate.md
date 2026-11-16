# M1 gate review (MVP1 mock end-to-end, schema v2)

**Verdict: ISSUE.** 4 blocking findings (B1 to B4). M1 exits 1 to 7 themselves reproduce and pass.

- Date: 2026-11-16. Reviewer: `reviewer` agent. Counters: cycle 1/2. recovery 0/2.
- Target: `p2_assigned_informed_search/`, milestone M1, after D-026, D-030, D-033, D-035.
- Why this review: the gate decides whether MVP1 is closed and M2 may open.
- Data used: `mock/runs/` (390 generated runs), `results/mock/` (saved outputs), `tools/`, `prereg/S3_eval_MOCK.json`, the living docs.
- This review wrote one repo file: this one. All re-runs used copies under the scratchpad folder `m1review_v2/`.
- `git status` after the review equals the start list plus `results/reviews/` and `PLAN.md`. This review did not edit `PLAN.md`. Another session changed it during the review. `uv.lock` is unchanged (time stamp 12:06).
- This is cycle 1 of 2. Section 6 is the complete list that cycle 2 will check.

## 1. Result table

| Check | Result | Severity |
| --- | --- | --- |
| M1 exit 1 (390 mock runs, `MOCK_` prefix) | PASS | |
| M1 exit 2 (`check_runs.py` exit 0) | PASS | |
| M1 exit 3 (390 rows, DESIGN §6.5 header) | PASS | |
| M1 exit 4 (3 figures, `improvement_MOCK.csv`, `verdict_MOCK.json`) | PASS | |
| M1 exit 5 (`--selfcheck` exit 0) | PASS as written. See B2 | |
| M1 exit 6 (3 breakages) | PASS (re-run here) | |
| M1 exit 7 (5 stage reports, `index.html`, stage 5 skipped) | PASS | |
| Static AC M1-01, M1-03, M1-04, M1-05, M1-07, M1-08, M1-10 | PASS | |
| Static AC M1-02 | PASS in code. AC text is stale (N3). One line fails outside M1 scope (N4) | non-blocking |
| Static AC M1-06 | ISSUE: B1 (verdict provenance), B2 (selfcheck strength) | blocking |
| M1-09 gate log | ISSUE: N1 (cut line, order, command form) | non-blocking |
| L1 schema is the single contract | PASS on what could be compared. Limits in N5 | non-blocking |
| L2 no pipeline before the mock flow | ISSUE: B4 | blocking |
| L3 mock unmistakable and isolated | ISSUE: B3 | blocking |
| L4 previous phase closed | PASS for M1 (no previous phase). Order note in B4 | |
| H1 trace | ISSUE: N9 | non-blocking |
| H2 decisions logged | PASS | |
| Stage reports: fields, saved numbers, no overlap | PASS, small text errors (N7) | non-blocking |

## 2. What was done

1. Copied `tools/` and `prereg/` to the scratchpad and re-ran exits 1, 2, 3, 4, 5 and 7 there.
2. Compared the copy with the repo: `diff -rq mock/runs` and `diff -rq results/mock`.
3. Ran 11 breakages and 2 vendor-arm probes with `check_runs.py` on scratchpad copies.
4. Ran 6 isolation probes (`collect_runs.py`, `make_mock_runs.py`, `analyze.py`).
5. Made 11 one-line mutants of `analyze.py` in the scratchpad and ran `--selfcheck` on each.
6. Compared `schema.RUNS_COLUMNS`, the DESIGN §6.5 table and the `runs.csv` header by program.
7. Recomputed the 3 improvements and the 3 S1 standard deviations from `results/mock/runs.csv` with `awk`.
8. Rendered the 6 pages with the `rules/answering.md` §3 Chrome command. Opened all 6 screenshots and the 3 analysis figures.

## 3. Blocking findings

### B1. The S3 verdict file does not record the helper shas (implementation issue → `developer`)

- Where: `tools/analyze.py:291-292` (`refs` holds the criteria file and `analyze.py` only).
- Evidence: `grep sha256 results/mock/S3/verdict_MOCK.json` gives 3 key names only: `runs_csv_sha256`, `criteria_sha256`, `code_sha256`.
- `analyze_io.provenance()` (`tools/analyze_io.py:64-68`) exists but `write_outputs` does not call it.
- Why it matters: `pick_cells` and `load_rows` (`tools/analyze_io.py:29-54`) choose which runs form the pairs.
  - `pick_cells` drops incomplete runs and lets a later duplicate replace an earlier run.
  - A change there changes the paired differences, so it can change a verdict. The recorded sha would not show it.
- `tools/analyze.py:9` says "Everything that decides a verdict lives in this file, so the recorded sha is the whole rule". After the split this is not true for pair selection.
- Same gap, smaller: `results/real/bench/G1_verdict.json` records `analyze_bench`, `analyze_headroom` and `analyze_figures`, but not `analyze_io` or `analyze_modes` (`tools/analyze_modes.py:23`). `run_headroom` decides completeness in `analyze_modes.py`.
- Rule: `rules/measurement.md` §4.1 (verdict code hash). The dispatch check "the verdict files record the helper shas" fails for the S3 verdict.
- What passes: the verdict rule itself (`decide`, `bootstrap_interval`, `improvement`, `judge_g1`, `table8_actions`) is in `analyze.py`. The 3 recorded shas equal the current files.

### B2. `--selfcheck` checks the sign only, not the decision rule (reasoning issue → `data-analyst` for the case, then `developer`)

- Where: `tools/analyze.py:156-167`.
- The bootstrap cases compare the verdict word and the point improvement. The interval is never compared.
- The comment at `tools/analyze.py:159` says "the interval is [20, 20]", but no line asserts it.
- Evidence: 11 mutants, each a scratchpad copy with one change.

| Mutant of `analyze.py` | `--selfcheck` |
| --- | --- |
| Unpaired resampling (second index matrix for the treatment arm) | passed, exit 0 |
| Interval level ignored (percentiles 25 and 75) | passed, exit 0 |
| Bootstrap denominator = treatment mean | passed, exit 0 |
| Seed and resample count ignored (7 resamples, clock seed) | passed, exit 0 |
| Mean of per-seed ratios in place of ratio of means | passed, exit 0 |
| Verdict operator flipped | FAIL, exit 1 |
| `improvement()` denominator = treatment mean | FAIL, exit 1 |
| Wilcoxon without tie correction | FAIL, exit 1 |
| Wilcoxon without average ranks | FAIL, exit 1 |
| Wilcoxon one-sided p | FAIL, exit 1 |
| Holm without the step-down maximum | FAIL, exit 1 |

- Reading: the Wilcoxon, Holm and operator checks are real. The 5 survivors are all in the bootstrap interval.
- Why it matters: the interval is the only decision rule (D-011, DESIGN §6.2 item 4). Wilcoxon and Holm never enter the verdict.
  - So the selfcheck is strong where the verdict does not depend on it, and weak where it does.
  - "Paired", "0.95", "10,000" and "ratio of means" are the pre-registered rule. None of them is protected.
- The M1-06 AC text ("one bootstrap case with a known sign") is met as written. The AC is too weak for the check it names.
- Risk: the M4-06 AC for `--prereg-selfcheck` names word-only cases too (clear gain, identical arms, clear loss). As written, it may not catch these mutants either. That code does not exist yet.
- No defect was found in the current code. Reading `bootstrap_interval` (`tools/analyze.py:87-100`) shows one index matrix for both arms, the level from the criteria file, and a ratio of means.
- The `awk` recomputation matches the saved file: +7.5300, +0.0808, −6.3389 %. S1 standard deviations 15.2270, 14.2845, 14.4884.

### B3. A mock analysis can write under a `results/real/` folder (ladder L3 → `system-architect` for the rule, `developer` for the guard)

- Where: `tools/analyze.py:320` (`out = args.runs_csv.parent / args.set`). No guard on the folder kind.
- Probe: a copy of the mock `runs.csv` in `<scratchpad>/iso2/results/real/` gave `results/real/S3/verdict_MOCK.json` and 5 more files, exit 0.
- The dispatch check is "no mock path can reach `results/real/`". This probe reaches it.
- Reach: it needs a hand copy of `runs.csv`. `collect_runs.py` refuses a mock root with `--out` under `results/real/` (probe: refused, exit 1, also through `results/mock/../real/`).
- The files still carry `_MOCK` and "MOCK DATA". So the "unmistakable" half holds. The "isolated" half is not enforced in `analyze.py`.
- `--headroom` uses the same output rule (`tools/analyze_modes.py:83`).
- Other isolation probes, all refused with exit 1: `make_mock_runs.py --out <other>`, a mixed `mock` column, mock rows with a `"mock": false` criteria copy.
- No real-path tool (`make_runs.py`, `run_argos.py`, `invariance.py`, `analyze_bench.py`, `analyze_headroom.py`) reads `mock/`. `invariance.py:96` refuses a mock run.

### B4. Real pipeline exists for paths MVP1 never ran (ladder L2 → `system-architect`)

- Rule: `.claude/CLAUDE.md` invariant "No pipeline before the flow is demonstrated on mocks". `agents/reviewer.md` L2: each such path is an ISSUE, and the slice returns to MVP1. No rule lets it sit beside a PASS.
- A PASS here would open the M2 gate run. That run sends real runs through the two paths below that have no mock demonstration.

| Path | Real code that exists | MVP1 demonstration |
| --- | --- | --- |
| Headroom | `analyze.py --headroom`, `analyze_headroom.py`, `prereg/S1_headroom.json` | none. The mock has 90 S1 runs, but no gate step and no stage report runs the mode. STATUS says "mock-tested", with no saved output |
| Vendor arm and invariance | `invariance.py`, the `vendor` branch of `run_argos.py`, the header-only rule in `check_runs.py` | none. The mock has no `vendor` run and no S0 set. This review ran the header-only rule by hand |
| Benchmark analysis | `analyze.py --bench`, `analyze_bench.py`, `cost_vs_arena`, a real `G1_verdict.json` | none. Stage 5 is "skipped". No report cycle has drawn the chart |
| `configs.csv` (D-033 a) | `make_runs.py` writes it, `run_io.py` skips it | none. No mock set holds one |

- Benchmark: DESIGN §7 and the PLAN gating fact allow M3-01 to M3-03 (pure code) during M1. M3-07 (analysis and verdict) is not in that list.
  - `.claude/CLAUDE.md` allows a stage on real data when no backend is needed. The MVP1 report could read the real `bench.csv` in place of "skipped".
- Order (L4 note): M2-01 to M2-09 and M3-01 to M3-05, M3-07 were closed, both builds were made and the benchmark ran before this gate. M2-10 and M3-08 correctly wait for the gate.
- Scope: the quality of this code was not reviewed (out of scope). Only its position on the ladder is judged.
- The architect picks the form. The minimum that cycle 2 will accept is in section 6.

## 4. Non-blocking findings

### N1. Gate log quality (`results/mock/mvp1/gate_log.txt`, M1-09) → main session

- The last line is cut mid-sentence: `... column=mock: root mixes 1 mock `. The cause of breakage 3 is not fully in the log.
- One stray line: `runs=     390 rows=390`.
- Exit 7 is logged before exit 6. M1-09 says "in order".
- The logged commands lack the `OMP_NUM_THREADS=1 timeout 300` form of PLAN "How tasks close".
- The 3 breakages were re-run here and each names the cause:
  - renamed column: `file=forage_per_minute.csv column=minute: expected column is missing`, exit 1.
  - changed `collected`: `column=metrics.collected: is 9340 but the score line says 340`, exit 1.
  - mixed root: `root mixes 389 mock runs (...) and 1 real runs (...). The check stops`, exit 1.
- The fixes for B1 to B4 change the outputs, so the whole gate log is rewritten in cycle 2 anyway.

### N3. TASKS.md AC text is stale against schema v2 (hierarchy, `rules/docs.md` §7 → `product-manager`)

- `TASKS.md:33`: "`SCHEMA_VERSION = 1`". Code: 2 (`tools/schema.py:26`, D-026).
- `TASKS.md:34`: "`POINTS_COLUMNS = ["t_s", "robot", "x", "y"]`". Code has `kind` too (`tools/schema.py:97`, D-026).
- M2-03 "`points.csv` is written header-only when the switch is off": replaced by D-030 and D-034 item 4, not updated.
- M1 exit 4 and the M1-06 AC do not name the helper files of the split.

### N4. Column literals outside `schema.py` (implementation, M2 scope → `developer` at the M2 gate)

- M1-02 AC: "no other file in `tools/` holds a column literal".
- The M1 tools pass (grep of every quoted `RUNS_COLUMNS`, queries, points and manifest name).
- `tools/run_argos.py:45-47, 102, 137-138` hold `"n_departures"`, `"layout_sha"`, `"n_crowd_switch"`, `"n_halo_dropped"`, `"n_giveup"`, `"n_spiral_start"`, `"nest_radius_xml"`, `"nest_radius_eff"`, `"wall_s"`.
- These are M2 code and out of scope here. The AC line will fail at the M2 gate as written.

### N5. Schema contract: what was compared, and DESIGN text drift (ladder L1 → `system-architect`)

- Compared by program: DESIGN §6.5 lists 43 columns. `schema.RUNS_COLUMNS` and the mock `runs.csv` header have the same 43 in the same order (`diff` empty).
- Compared by reading: the mock run files and manifest keys against `schema.py` and DESIGN §5.1, §6.4.
- Not compared: mock shape against real shape. No real run folder exists (`runs/` is absent), and the real writers are out of scope. That diff waits for the M2 gate.
- `DESIGN.md:612`: manifest `lib_sha` is "(controller, loop functions, 12 hex)". Code and D-034 item 6 add `map` (`tools/schema.py:109`).
- `DESIGN.md:623`: `set` is "S0 to S5". Code also has `S0det`, `S0v2`, `SMK` (`tools/schema.py:41`).
- `DESIGN.md:680-685`: `report.html`, the SciPy option text and `../01_pheromone/pyproject.toml`. Actual: `index.html` (D-020), numpy only (D-011).
- `DESIGN.md:503`: `results/bench/bench.csv`. Actual: `results/real/bench/`.
- `tools/schema.py:84` ("The main session adds them to DESIGN 6.5") and `tools/schema.py:121` ("Open question to the architect") are stale. DESIGN §6.5 has the columns and D-016 answered the question.
- `prereg/S3_eval_MOCK.json:5` says `"schema_version": 1` while the run schema is 2. It may be the file's own version. The key name does not say which.
- Decisions checked against code, all match: D-013, D-014, D-015 as changed by D-030 (`HEADER_ONLY_ARMS`, `NO_VISIT_ARMS`), D-016 (`SHARE_COLUMN_OF_BRANCH`, `n_queries`), D-020, D-026 (`kind`, 5 columns), D-030 (2 columns, pickup rows for every arm), D-033 (`configs.csv`, `n_halo_dropped`), D-034 (`lib_sha.map`), D-035 (`n_giveup`, `n_spiral_start`).
- Extra probes of the v2 rules, all correct: header-only `points.csv` in a `cpfa` run fails. A `visit` row in a `cpfa` run fails. A bad `kind` fails. A v1 header without `kind` fails. `schema_version` 1 fails. A hand-made vendor run with header-only files passes the file checks. A vendor run with an `n_giveup` count fails. A different `layout_sha` across arms fails. 2 `prereg_sha` values fail. A removed run is listed as a missing cell.

### N6. A verdict is issued on fewer pairs than the criteria file names (reasoning → `data-analyst`, before M4-05)

- Probe: 2 `qmap` rows removed. Output: `random: improves ... pairs 48`, exit 0.
- `prereg/S3_eval_MOCK.json` says `"n_pairs": 50`. `analyze.py` never reads that key.
- The missing cells go to `analyze_log_MOCK.txt` only. `verdict_MOCK.json` has `n_pairs` but no missing list and no expected count.
- The M1-06 AC ("missing cells are listed and the script continues") is met. The real S3 file should say whether a verdict on fewer than 50 pairs is valid.
- Criteria keys stated but not enforced by code: `paired`, `interval`, `resample_unit`, `rng`, `n_pairs`, `only_rule`.
- Related, M2 scope: M2 exit 7 runs `analyze.py --set S3 results/real/runs.csv` with no `--criteria`. Today that form ends with exit 2 (`tools/analyze.py:365-366`).

### N7. Stage report text (implementation → `developer`)

- Fields: all 7 required fields are on each page. Each ran stage has 1 figure and 1 table. `index.html` links the 5 reports and uses `theme.css`.
- Numbers: read from manifests, `check.log`, `runs.csv`, `improvement_MOCK.csv`, `analyze_log_MOCK.txt`. None is typed in `report.py`.
- Render at 1040 px, all 6 screenshots opened: no horizontal scroll and no overlap.
- The 3 analysis figures have no overlap, the legend is outside and above, and each title holds "MOCK DATA".
- `plot_style.FONT_FAMILY` equals the list of `rules/figures.md` §5. `analyze_figures.py` and `report.py` import `plot_style`.
- `tools/report.py:242`: stage 5 "Why" says "M2: the benchmark answers goal G1". The benchmark is M3 (PLAN mission block).
- Stage 5 says "benchmark not built yet". The benchmark is built and ran (`results/real/bench/bench.csv`). M1 exit 7 asks for this wording, so the exit passes. The text is now out of date.
- `fig_paired_diff_MOCK.png` and `fig_branch_shares_MOCK.png` are linked from no page.
- `tools/report.py:278`: the index title says "MVP1" for every phase. `report.py:123, 150, 182` pass `True` and `_MOCK` as fixed values. Both must change for `--phase mvp2`.
- Dash check (`rules/writing/style.md` §3): one hit per page, in the inlined `theme.css` comment (line 4). It comes from `.claude/skills/html-theme/theme.css`, not from `report.py`.

### N9. Hierarchy trace (H1 → `product-manager`, `system-architect`)

- PLAN mission block: present. M1 → S1 → G1, G2, G3. Every task row tags `→ M<n>`. The M1 line shows `cycle 1/2; recovery 0/2`. No `budget:`.
- `DESIGN.md:17-27`: §0 still says "No `PLAN.md` exists yet" and holds draft goal IDs. It does not quote the PLAN block (`rules/docs.md` §0.1). PLAN "Open items" already lists it.
- M1 date in the block is 2026-11-14. Today is 2026-11-16.
- Mission and vision lines are tagged "Fable, owner-delegated". `rules/core.md` gives these lines to the owner. The delegation rule is cited in the `DECISIONS.md` header. Reported for the owner's view, not judged here.
- H2: D-026, D-030, D-033, D-034, D-035 cover every schema change found in code. Each Why names a block line or an RQ. The `analyze.py` split chose no option, so it needs no row.
- Evidence cells "owner message 2026-11-16" and "developer report 2026-11-16" are not file paths (`rules/docs.md` §8).

## 5. Reproduction evidence

- `diff -rq mock/runs <copy>/mock/runs`: no difference (390 runs, 6 files each).
- `diff -rq results/mock <copy>/results/mock`: only `gate_log.txt` and `x_gate_log_v1.txt` differ (not produced by the tools). Figures and pages are byte-equal.
- So the saved outputs are current with the code in the working tree, and the generator is deterministic.
- `verdict_MOCK.json`: `code_sha256` = sha256 of `tools/analyze.py`. `criteria_sha256` = sha256 of `prereg/S3_eval_MOCK.json`. `runs_csv_sha256` = sha256 of `results/mock/runs.csv`.
- Mock marks: every runid starts `MOCK_`. `run.argos` and `stdout.log` start "MOCK". Hash-like values are `MOCK` or start `MOCK`. `mock/runs/` is git-ignored.
- `runs.csv` empty cells: the cost columns are empty in all 240 `cpfa` rows. `n_crowd_switch` is empty in all 390 rows (no hybrid arm in the mock).
- `analyze.py`, `analyze_io.py`, `analyze_figures.py` hold no typed resample count, level, seed or multiplier (grep).
- Several M1 files are untracked in git (`tools/analyze_io.py`, `analyze_modes.py`, `analyze_bench.py`, `analyze_headroom.py`, `x_gate_log_v1.txt`). The commit is the main session's step.

## 6. What cycle 2 will check (complete list)

1. B1: every verdict file records the sha of each helper that touches rows or pairs. At least `analyze_io.py` for S3, plus `analyze_modes.py` for the 2 modes. The sentence at `analyze.py:9` is true again.
2. B2: `--selfcheck` asserts an interval, not only a word.
   - The existing case asserts `[20, 20]`.
   - One more case has a hand-worked interval of nonzero width, or a pairing case (equal pair differences, large spread between seeds).
   - The unpaired, level, denominator and resample-count mutants of section 3 must fail.
   - The M1-06 AC line is rewritten to say so. The M4-06 AC gets the same line.
3. B3: `analyze.py` (set mode and `--headroom`) refuses mock rows whose output folder is not under `results/mock/`, and real rows not under `results/real/`. The probe of B3 must exit nonzero and write nothing.
4. B4: the architect's decision is logged in a D-row, and the MVP1 cycle shows each path or the row exempts it with a reason. Minimum:
   - headroom: the mode runs on the mock S1 rows with a mock criteria file, and a stage report shows it.
   - vendor arm: the mock holds one set with `vendor` runs (header-only files), and `check_runs.py` and `collect_runs.py` pass on it at the gate.
   - benchmark: stage 5 draws the chart from a saved `bench.csv`, or the D-row says why the path is exempt (DESIGN §7).
   - `configs.csv`: one mock set holds one, or the D-row exempts it.
5. The main session re-runs exits 1 to 7 in order and rewrites the whole `gate_log.txt` (N1), with full lines and the PLAN command form.
6. Non-blocking items (N3 to N9) do not hold the gate. Each one that stays open needs a task row or an open-item line (`rules/docs.md` §7).

## 7. Routing

| Finding | Class | Route |
| --- | --- | --- |
| B1 | implementation | `developer` |
| B2 | reasoning (AC too weak) | `data-analyst` writes the hand-worked case, `product-manager` rewrites the AC, `developer` implements |
| B3 | ladder L3 | `system-architect` (rule), `developer` (guard) |
| B4 | ladder L2 | `system-architect`, then `product-manager` for the D-row and task rows |
| N1 | gate log | main session |
| N5 | ladder L1, documentation | `system-architect` |
| N3, N9 | hierarchy | `product-manager` (DESIGN §0: `system-architect`) |
| N4, N7 | implementation | `developer` |
| N6 | reasoning | `data-analyst` |

## Cycle 2 (2026-11-16)

**Verdict: ISSUE.** 2 blocking findings (C1, C2). B1, B2, B3 and the code side of B4 are closed. C1 needs a re-run in the written order, no code change. C2 needs one small figure fix.

- Reviewer: `reviewer` agent. Counters given by the dispatch: cycle 2/2. recovery 0/2. A second ISSUE meets K1 (`skills/recover`).
- Why this review: it decides whether MVP1 is closed and M2 may open.
- Data used: `tools/`, `prereg/`, `mock/runs/` (428 generated runs), `results/mock/`, `results/real/bench/`, `results/mock/mvp1/gate_log.txt`, the living docs. Git head `be02e22`.
- This review wrote one repo file: this one (appended, cycle-1 text unchanged). All runs used copies under the scratchpad folder `m1review_c2/`.
- `git status --short` at the start listed uncommitted work of the main session. Commit `be02e22` landed during the first reads, and the tree was clean after it. At the end the list holds this file only. `uv.lock` sha is unchanged (`968cadd3`).

### C2.1 Result table

| Check | Result | Severity |
| --- | --- | --- |
| §6 item 1, B1 helper shas | PASS | |
| §6 item 2, B2 selfcheck asserts intervals | PASS. Limit in N10 | |
| §6 item 3, B3 isolation guard | PASS | |
| §6 item 4, B4 paths: D-row, mock sets, tools | PASS | |
| §6 item 4, B4 paths: "a stage report shows it" | ISSUE: C1 | blocking |
| §6 item 5, gate log rewritten, in order, full lines, PLAN form | ISSUE: C1 | blocking (cause of C1) |
| §6 item 6, rows for N3 to N9 | ISSUE: N13 (one N7 part has no row) | non-blocking |
| M1 exit 1, 2, 3, 4, 5, 6 | PASS (re-run here) | |
| M1 exit 7 (7 stage reports, stage 7 REAL, render) | ISSUE: C1 (stage 4 and 5 saved as "skipped"), C2 (label overlap in 2 figures) | blocking |
| M1 exit 8, 9, 10, 11 | PASS (re-run here) | |
| M1 exit 12 (gate log: full lines, M1-14 order, PLAN form) | ISSUE: C1. All 3 clauses fail | blocking |
| Schema contract: 45 columns, DESIGN §6.5 order | PASS | |
| L1 schema is the single contract | PASS on mock. Mock against real waits for M2 | |
| L2 no pipeline before the mock flow | PASS in code and outputs. Report part in C1 | |
| L3 mock unmistakable and isolated | PASS. Notes in N11. No real-path tool reads `mock/` or imports `make_mock_runs` (grep) | |
| L4 exit closed on a demonstration that ran | ISSUE: see C1 (the saved report cycle did not run stages 4 and 5) | blocking |
| H1 trace | ISSUE: N12 (stale counters and stub) | non-blocking |
| H2 decisions logged | PASS (D-038 to D-041) | |

### C2.2 What was done

1. Copied `tools/`, `prereg/` and the real `bench.csv` to `m1review_c2/proj/`. Ran the 10 steps of architect §6 step 3 there, in that order.
2. Compared the copy with the repo: `diff -rq` on `mock/runs`, `results/mock`, `results/real/bench`.
3. Ran `make_mock_runs.py` a second time in `proj2/` and compared the two outputs.
4. Made 9 one-line mutants of `analyze.py`, one folder each, and ran `--selfcheck` on each. Ran one range-guard probe (level 0.99).
5. Compared the constants of `tools/analyze_selfcheck.py` with analyst §1.4 by reading.
6. Ran 10 isolation probes in a project copy (`m1review_c2/probe/`) and compared `find` listings before and after.
7. Re-ran the 7 exit-6 breakages and 1 more (one T6 value null).
8. Compared DESIGN §6.5, `schema.RUNS_COLUMNS` and the `runs.csv` header by program.
9. Recomputed the sha256 of every file that a verdict file names.
10. Rendered the 8 saved pages and the 2 fresh stage pages with the `rules/answering.md` §3 command. Opened 8 screenshots (index, stages 1, 2, 3, 6, 7, fresh 4 and 5) and 1 figure file.

### C2.3 Blocking findings

#### C1. The saved MVP1 report shows stages 4 and 5 as "skipped", and the gate log breaks exit 12 (gate-run defect → main session)

- Where: `results/mock/mvp1/stage_4_invariance_MOCK.html`, `stage_5_headroom_MOCK.html`, `index.html`, `gate_log.txt:32-55`.
- Evidence 1: the saved stage 4 page says `Status skipped: results/mock/S0/invariance_MOCK.json is absent`. The saved stage 5 page says the same for `results/mock/S1/headroom_MOCK.json`. The index lists both as `skipped`.
- Evidence 2: both files exist now. So the saved pages contradict the saved outputs.
- Evidence 3: `gate_log.txt:36-37` prints `stage 4 invariance: skipped` and `stage 5 headroom: skipped`. No later `report.py` run is in the log.
- Evidence 4: `results/mock/mvp1/` holds no `fig_stage_invariance_MOCK.png` and no `fig_stage_headroom_MOCK.png`.
- Cause: the gate ran `report.py` (log line 32) before `invariance.py` (line 43), `--headroom` (line 49) and `--bench` (line 57). M1-14 and architect §6 step 3 put the report last (item 11).
- Check that the code is sound: the same `report.py` on the scratchpad copy, run last, prints `stage 4 invariance: ran` and `stage 5 headroom: ran`. Both fresh pages render with 1 figure and 1 table, no horizontal scroll, no overlap.
  - `diff -rq` repo against copy: only `index.html`, the 2 stage pages and the 2 missing figures differ under `mvp1/`.
- Which lines fail:
  - Cycle-1 §6 item 4: "headroom: the mode runs on the mock S1 rows with a mock criteria file, and a stage report shows it". No saved stage report shows it. The same holds for invariance and determinism.
  - M1 exit 7: 7 files exist, but 2 of the 7 report nothing. Architect §8 replaced "skipped" by "must now run" for the old stage 5. The new stages 4 and 5 fall back to "skipped".
  - M1 exit 12, clause "full lines": lines 75, 78, 81, 85 and 89 are cut at 220 characters. Line 75 loses the real-run half of the mixed-root message. Lines 78, 81, 85, 89 lose the end of the refusal.
  - M1 exit 12, clause "run order of M1-14": the report runs 6th, before items 4, 5, 6 and 9. The breakages are logged after the report (item 10 before 11 in M1-14).
  - M1 exit 12, clause "PLAN command form": no logged command has `OMP_NUM_THREADS=1 timeout 300`.
- Why it blocks: the ladder closes a phase on the cycle that ran end to end with its reports (`.claude/CLAUDE.md` "System build phasing", reviewer L4). The saved cycle stops reporting at stage 3 for the two paths that cycle 1 sent back (B4). Exit 12 was written to stop exactly this (cycle-1 N1, same signature: order and cut lines).
- `STATUS.md:64` says "exits 1 to 12 pass". Exits 7 and 12 do not pass as saved.
- What is not wrong: every tool exit code in the log is correct, and each one reproduces here. No number in a saved verdict file is affected.
- Stage 7 has the same order fault with no effect: its page was written (log line 32) before the `--bench` re-run (line 57). The fresh page is byte-equal to the saved one.
- Note, not a criterion: the M1-14 "Gate, first" checks (5 mutants, twice-run `diff -rq`) are not in the gate log. `STATUS.md:63` records the mutant runs. Logging them is recommended.
- Fix (no code change): the main session re-runs M1-14 in the written order with the PLAN command form and full lines. `report.py` runs last.
- Class: gate-run defect. Its producer is the main session. The L4 row of the table points here. Nothing goes to `system-architect`, because the order of architect §6 step 3 was already right and no design line changes.

#### C2. Tick labels overlap in the stage 1 and stage 3 figures (implementation → `developer`)

- Where: `results/mock/mvp1/fig_stage_mock_runs_MOCK.png`, `fig_stage_collect_MOCK.png`, drawn by `tools/report_common.py` (the bar chart helper, `savefig` at line 94).
- Evidence: the x labels `S2 qmap-s2c90` and `S2 qmap-s2c91` run into each other. The `0` of the first label sits under the `S` of the second. Seen in the PNG file and in the rendered stage 1 and stage 3 pages.
- Cause: the mock now has 8 set and arm bars (D-039 added S0, S0det, S2). Cycle 1 had 3 bars and no overlap.
- Which lines fail: M1 exit 7 "no horizontal scroll, no overlap". `rules/figures.md` (no overlap).
- The gate log line 97 says only `index.html` and `stage_7_cost_vs_arena.html` were rendered. Exit 7 covers all pages.
- Fix: one small change in the chart helper (for example rotated or two-line labels, or a wider figure). Then `report.py` and the render of all 8 pages run again in the C1 re-run.
- Weight: small. It blocks only because exit 7 names it. It is listed apart from C1 so that the re-run is not done twice.

### C2.4 Closed items, with evidence

#### B1 closed

- All 3 verdict files (`results/mock/S3/verdict_MOCK.json`, `results/mock/S1/headroom_MOCK.json`, `results/real/bench/G1_verdict.json`) hold `code_sha256` and the 7 module shas of `analyze_io.HASHED_MODULES` (D-040, B1-a).
- Each recorded sha equals `shasum -a 256` of the current file. Criteria and input shas match too.
- `results/mock/S0/invariance_MOCK.json` holds `invariance_sha256` and `run_io_sha256`. Both match.
- `tools/analyze.py:9, 14-15`, `analyze_io.py:16-17`, `analyze_modes.py:4-5` are rewritten and true.
- `G1` is `pass` in both `G1_verdict.json` and `x_G1_verdict_v1.json`. The scratchpad re-run gives a byte-equal `G1_verdict.json` and chart.

#### B2 closed

- `tools/analyze_selfcheck.py:103-122` asserts intervals with tolerance 1e-9 (`TOL`, line 15).
- Expected values against analyst §1.4, by reading:

| Case | Code | Analyst file | Same |
| --- | --- | --- | --- |
| A | `base = 100 + 5·arange(20)`, `1.2·base`, `0.8·base`, `(20, 20)`, `(−20, −20)` | same | yes |
| B | `[100]*5 + [300]*5` against `[110]*5 + [300]*5`, `(10/13, 40/7)`, `(2, 8)`, point 2.5 | same | yes |
| C | same control against `[110]*5 + [310]*5`, `(50/13, 50/7)`, `(10, 10)`, point 5 | same | yes |
| D | the 2 arrays of 10 values, checks D1 to D3 | same | yes |
| Guard | `11/1024 < tail < 56/1024`, resamples ≥ 2000 | §1.3, G-a | yes |

- The expected values are typed as fractions (`10 / 13`, `40 / 7`, `50 / 13`, `50 / 7`). They are not pasted outputs.
- Mutants, each a fresh scratchpad copy with one change in `bootstrap_interval`:

| Mutant | `--selfcheck` | First failure line |
| --- | --- | --- |
| Unpaired resampling | exit 1 | `case A improves: improvement interval [6.24, 35.03], hand value [20, 20]` |
| Level ignored (25 and 75) | exit 1 | `case B: improvement interval [1.818182, 3.333333], hand value [0.769231, 5.714286]` |
| Bootstrap denominator = treatment mean | exit 1 | `case A improves: improvement interval [16.666667, 16.666667]` |
| Seed and count ignored (7 resamples, clock seed) | exit 1 | `case B`, `case C`, `case D2`, `case D3` |
| Mean of per-seed ratios | exit 1 | `case B: improvement interval [2.000000, 8.000000]` |
| Seed only ignored (fixed 0) | exit 1 | `case D2` |
| Count only ignored (fixed 10,000) | exit 1 | `case D3` |

- The returned values equal the predictions of analyst §1.6 (level: [1.818, 3.333]. Denominator: [0.7634, 5.4054]. Mean of ratios: [2, 8]).
- Range guard: a criteria copy with level 0.99 gives `FAIL hand cases B, C not valid for level 0.99, 10000 resamples (need 11/1024 < tail < 56/1024 and >= 2000)`, exit 1.
- The M1-06 and M4-06 AC lines are rewritten (`TASKS.md:86-88`, `TASKS.md:351-352`).

#### B3 closed

- `grep -n 'def out_kind_refusal' tools/*.py`: 1 line, `tools/run_io.py:47`. `grep -n 'is_relative_to' tools/*.py`: 1 line, `tools/run_io.py:54`.
- 6 call sites, each before the first `mkdir` or write of its path:

| Caller | Guard | First write after it |
| --- | --- | --- |
| `collect_runs.py` (`out_guard`) | `:150`, called at `:163` | `:171` |
| `analyze.py` set mode | `:290` | `:301` |
| `analyze_modes.py` `--bench` | `:39` | `:46` |
| `analyze_modes.py` `--headroom` | `:77` | `:103` |
| `invariance.py` root mode | `:114` | `:135` |
| `report.py` | `:210` | `:215` |

- Probes in a project copy, mock `runs.csv` copied under `results/real/`. All exit 1 with `must be inside results/mock for mock input`:
  - `analyze.py --set S3` and `--headroom` on `results/real/probe/runs.csv`.
  - `analyze.py --set S3` on `results/real/runs.csv` and through `results/mock/../real/runs.csv`.
  - `invariance.py` mock S0 with `--out results/real/S0/x.json`, through `results/mock/../real/`, and through a symbolic link inside `results/mock/`.
  - `collect_runs.py` mock root with `--out results/real/runs2.csv`.
  - `analyze.py --bench` with a `"mock": true` criteria copy on `results/real/bench/bench.csv`.
  - Mock rows with a `"mock": false` criteria copy: `runs.csv mock=1 but the criteria file mock=False`.
- `find` before and after the probes: no new file or folder, apart from the inputs this review placed.

#### B4 closed in code and saved outputs (report part: C1)

- D-039 logs the decision and the rejected options.
- Headroom: `prereg/S1_headroom_MOCK.json` has the same keys as `prereg/S1_headroom.json`. Only `title` and `mock` differ. `results/mock/S1/headroom_MOCK.json` exists, 3 of 3 distributions complete.
- Vendor arm: mock S0 holds 15 `vendor` and 15 `cpfa` runs. S0det holds 2 `vendor` runs. Vendor `queries.csv` and `points.csv` are header-only. `check_runs.py` gives `runs=428 failed=0 problems=0`. `collect_runs.py` writes 428 rows.
- Invariance: 15 of 15 pairs equal. Determinism: PASS. One edited row gives `FAIL pair distribution=random seed=3001: per-minute rows differ at minute 5`, exit 1.
- Benchmark: stage 7 reads the saved real outputs. Title "Stage 7: Cost against arena size (REAL data)". File name `stage_7_cost_vs_arena.html`, no `_MOCK`. The index marks it `REAL`.
- `configs.csv`: 5 of 5 set folders hold one.

#### Exits re-run here

| Exit | Result here |
| --- | --- |
| 1 | 428 manifests. 428 folder names start `MOCK_`. S0 30, S0det 2, S1 90, S2 6, S3 300. 5 `configs.csv`. Two generator runs give identical trees |
| 2 | exit 0, `SUMMARY runs=428 failed=0 problems=0` |
| 3 | 428 rows, 45 columns. `n_block_tour` and `n_block_cells_reached` non-empty only in `qmap-s2c90`. `n_crowd_switch` only in `qmap-s2c91` |
| 4 | 3 figures, `improvement_MOCK.csv`, `verdict_MOCK.json`. Byte-equal to the repo files |
| 5 | `selfcheck passed`, exit 0 |
| 6 | 7 breakages exit 1 and name the cause (column `minute`, `metrics.collected: is 341 but the score line says 340`, mixed root, 2 B3 refusals, `--out results/real/S0/x.json` refused, minute 5 named, `is 9999 but 30 tours reach at most 120 cells`). Extra: one T6 value null is refused |
| 8 to 11 | as the gate log. `G1_verdict.json` and the chart are byte-equal to the repo files |

- Schema: DESIGN §6.5 lists 45 columns. Its order equals `schema.RUNS_COLUMNS` and the `runs.csv` header (program compare, no difference). `n_block_tour`, `n_block_cells_reached` sit after `n_spiral_start`.
- The M1-11 grep on `DESIGN.md` returns nothing (exit 1).

#### §6 item 6: rows for the non-blocking items

| Item | Where it lives now |
| --- | --- |
| N3 | fixed in `TASKS.md:49-50` (v2 text) |
| N4 | `TASKS.md:242` M2-12 |
| N5 | fixed by M1-11. `prereg` `schema_version` key: open-item line `TASKS.md:161` |
| N6 | M4-05 and M4-06 AC lines (`TASKS.md:346-354`), D-041 for M2 exit 7 |
| N7 | M1-13 AC. One part is not met, see N13 |
| N9 | open-item lines `TASKS.md:158-160` |

### C2.5 Non-blocking findings

#### N10. `--selfcheck` cannot tell levels inside 0.8906 to 0.9785 apart (reasoning → `data-analyst`, before M4-06)

- A mutant with `pct = [5, 95]` (level 0.90) passes `--selfcheck`, exit 0.
- Cause: cases B and C give the same interval for every tail inside one binomial block (analyst §1.3). Case A has zero width. Case D compares runs with each other.
- A mutant that changes only the difference-interval percentiles to `[5, 95]` also passes.
- The 5 named mutants all fail, so §6 item 2 is met. The M4-06 selfcheck may need one case that pins 0.95 itself.

#### N11. Isolation notes (ladder L3 → `system-architect`, low)

- `invariance.py` accepts any file name under `results/mock/`. A mock root with `--out results/mock/S0/invariance.json` writes a file without `_MOCK`. The payload title still starts "MOCK DATA" and `mock` is 1.
- `check_runs.py --log` has no guard (`tools/check_runs.py:359`). It is a log, not a verdict, and D-038 does not list it.
- The first b6 run in the gate log was refused for the output path. The rerun is logged at the end, out of place.

#### N12. Living-doc counters and state are stale (hierarchy H1 → `product-manager`)

- `PLAN.md` M1 line: "cycle 1/2 ISSUE; recover approach 0, step 1 ... cycle 1/2; recovery 0/2". The dispatch says cycle 2/2.
- `DECISIONS.md:50` (D-041): the Evidence cell names "product-manager report 2026-11-16", not a file path. Same pattern as N9.
- `PLAN.md` stub: "Next: M1-11 and M1-12", "28 open". `TASKS.md` has M1-11 to M1-14 ticked. The stub is the truth by `rules/docs.md` §1, so it must move with the ticks.
- `STATUS.md:64`: "exits 1 to 12 pass" (see C1).
- M1-09 and M1-06 still carry "AC PARTIALLY MET" notes that point to M1-13 and M1-14. M1-14 is ticked while exit 12 fails. A new sibling row is needed (`rules/docs.md` §7).

#### N13. Two analysis figures are still linked from no page (implementation → `developer`, row → `product-manager`)

- M1-13 AC: "`fig_paired_diff_MOCK.png` and `fig_branch_shares_MOCK.png` are linked from a stage page (N7)".
- `grep` of the saved pages and of the fresh scratchpad pages: stage 6 links `fig_boxplot_3dist_MOCK.png` only.
- M1-13 is ticked with this AC line unmet. It needs a sibling row (`rules/docs.md` §7).
- The other N5 code item is done: the 2 stale comments are gone from `tools/schema.py` (grep, no match).

### C2.6 Routing

| Finding | Class | Route |
| --- | --- | --- |
| C1 | gate-run defect (exit 7, exit 12) | main session: re-run M1-14 in order, report last, full log |
| C2 | implementation (exit 7, figure overlap) | `developer`, then the C1 re-run renders all 8 pages |
| N10 | reasoning | `data-analyst` (M4-06 case) |
| N11 | ladder L3, low | `system-architect` |
| N12 | hierarchy H1 | `product-manager` |
| N13 | implementation | `developer`, and `product-manager` for the sibling row |

### C2.7 Note on K1

- This is the second gate cycle without PASS on approach 0. K1 reads on that fact (`skills/recover`). The main session and the owner rules decide what follows. This review does not.
- For that decision: no schema, criteria file, statistic or verdict number needs a change. The open blocking work is one label fix in the report chart helper, then one ordered re-run with its log.

## Approach 1, cycle 1 (2026-11-16)

**Verdict: PASS.** No blocking finding. M1 exits 1 to 12 hold. C2 is closed. C1 is closed for exit 7 and exit 12, with one clause of D-042 (b) not met as written (N14, non-blocking). N11 and N13 are fixed. B1 to B4 stay closed. 5 non-blocking items (N10 carried, N14 to N17 new).

- Reviewer: `reviewer` agent. Counters given by the dispatch: cycle 1/2. recovery 1/2 (D-042).
- Why this review: it decides whether MVP1 is closed and M2 may open.
- Data used: `tools/`, `prereg/`, `mock/runs/` (428 generated runs), `results/mock/`, `results/real/bench/`, `results/mock/mvp1/gate_log.txt`, the living docs. Git head `5d42dd1`.
- This review wrote one repo file: this one (appended, earlier text unchanged). All tool runs used copies under the scratchpad folder `m1review_a1/`. One inline `uv run python -` call (a one-line print) ran inside the repo by mistake. It was outside the `tools/...` form and wrote nothing.
- Commit `5d42dd1` landed during the first reads. `git status --short` was empty after it and before this append. `uv.lock` sha1 is unchanged (`968cadd3`).
- The runs used `UV_PROJECT=<repo>` from the scratchpad copy, so no second `.venv` was made.

### A1.1 Result table

| Check | Result | Severity |
| --- | --- | --- |
| C1: gate order equals architect §6 step 3, items 0 to 11 | PASS | |
| C1: full command lines, `OMP_NUM_THREADS=1 timeout 300` form | PASS (18 of 18 command lines) | |
| C1: no truncated output (D-042 b, M1-16 AC) | ISSUE: N14. No line is cut and every planted cause is whole, but the breakage output is still filtered | non-blocking |
| C1: saved stage pages 4 and 5 say "ran" | PASS | |
| C1: `STATUS.md:67` matches the saved outputs | PASS | |
| C2: no overlapping labels, 8 pages and 9 figures | PASS | |
| N11 fixed | PASS (4 probes refused) | |
| N13 fixed | PASS (stage 6 links 3 figures, all resolve and render) | |
| N10, N12 are open items or rows | N10: PASS (`TASKS.md:164`). N12: no row (N15) | non-blocking |
| M1 exit 1, 2, 3, 4, 5, 6 | PASS (re-run here) | |
| M1 exit 7 (7 stage reports, all "ran", stage 7 REAL, render) | PASS | |
| M1 exit 8, 9, 10, 11 | PASS (re-run here). Note N16 | |
| M1 exit 12 (gate log) | PASS. Notes N14 | non-blocking |
| Regression B1: shas | PASS | |
| Regression B2: 2 mutants | PASS (both exit 1) | |
| Regression B3: probe | PASS (exit 1, no new file) | |
| Regression: 45 columns | PASS | |
| L1 schema is the single contract | PASS on mock. Mock against real waits for M2 | |
| L2 no pipeline before the mock flow | PASS: the saved cycle now reports all 7 stages | |
| L3 mock unmistakable and isolated | PASS | |
| L4 exit closed on a demonstration that ran | PASS: the saved cycle reproduces byte for byte | |
| H1 trace | PASS on counters and tags. Stale text in N15 | non-blocking |
| H2 decisions logged | PASS (D-042) | |

### A1.2 What was done

1. Copied `tools/`, `prereg/` and the real `bench.csv` to `m1review_a1/w/sub/proj/`. Ran items 1 to 9 and 11 of architect §6 step 3 there, in that order.
2. Compared the copy with the repo: `diff -rq` on `mock/runs`, `results/mock`, `results/real/bench`.
3. Read the code change of approach 1: `git diff be02e22 5d42dd1 -- tools/` (3 files).
4. Recomputed the sha256 of every file that the 4 verdict files name.
5. Made 2 one-line mutants of `analyze.py`, one folder each, and ran `--selfcheck` on each.
6. Ran 3 isolation probes and 4 name-guard probes in a project copy (`w/sub/probe/`). Compared `find` listings before and after.
7. Re-ran 5 breakages of item 10 with the full output (b1, b2, b3, b6, b7) and compared them with the gate log.
8. Compared DESIGN §6.5, `schema.RUNS_COLUMNS` and the `runs.csv` header by program.
9. Rendered the 8 saved repo pages with the `rules/answering.md` §3 command. Stage 6 used a 1040 × 4200 window. Opened all 8 screenshots and the 3 `S3/` figure files.

### A1.3 C1 closed

- Order: the log has item 0, then items 1 to 11 in the architect order. `report.py` runs last (`gate_log.txt:105-115`). The breakages run before it (lines 74 to 103).
- Command form: `grep -c '^\$ '` gives 18. All 18 hold `OMP_NUM_THREADS=1 timeout 300 uv run python tools/`.
- Line length: the longest line has 380 characters. No line ends mid-sentence. The mixed-root line names both halves (`1 mock runs (...) and 1 real runs (...). The check stops`). The 3 refusal lines end with `for mock input`.
- Saved pages: the Status field is `ran` in all 7 stage pages. The index lists 7 times `ran`, 6 `MOCK` and 1 `REAL`. No page holds "skipped" outside the theme comment.
- `fig_stage_invariance_MOCK.png` and `fig_stage_headroom_MOCK.png` exist.
- Reproduction: the scratchpad re-run prints the same lines as the log for items 1 to 9 and 11.
  - `diff -rq mock/runs`: no difference (428 runs).
  - `diff -rq results/mock`: only `gate_log.txt` differs (not written by a tool). All 8 pages and all figures are byte-equal.
  - `diff -rq results/real/bench`: `G1_verdict.json` and the chart are byte-equal.
- `STATUS.md:67` claims: items 1 to 11 exit as expected, 7 breakages named, 8 pages rendered, 7 of 7 stages ran. Each claim matches the log and the saved pages.
- Root cause memo `M1_cycle2_root_cause.md`: its 3 fix steps are visible in the log and in the code diff.

### A1.4 C2 closed

- Fix: `tools/report_common.py` `bar_figure` now draws horizontal bars. The figure height grows with the label count.
- Stage 1 and stage 3: 8 labels (`S0 cpfa` to `S3 qmap`) sit one per row. `S2 qmap-s2c90` and `S2 qmap-s2c91` are whole and apart.
- Stage 2, 4, 5: 2 or 3 rows, labels apart. Each value label sits right of its bar.
- Stage 6: 3 figures render in the page. Opened at full size: the texts above the pairs, the legend, the tick labels and the 3 panel titles do not touch.
- Stage 7 and the index: no overlap.
- All 8 pages: no horizontal scroll at 1040 px.

### A1.5 N11 and N13

- N11 probes in the project copy, mock S0 root, all exit 1 with `mock output file <name> must end in _MOCK before the extension`:
  - `--out results/mock/S0/invariance.json`
  - `--out results/mock/S0_MOCK/invariance.json` (`_MOCK` in the folder name only)
  - `--out results/mock/S0/inv_MOCK_x.json`
  - `--out results/mock/S0/inv_MOCK.json.bak`
- `find` before and after the 7 probes of step 6: no new file or folder.
- N11, second part (`check_runs.py --log` has no guard): unchanged. See N15.
- N13: `stage_6_analyze_MOCK.html` holds 3 `<img>` tags: `../S3/fig_boxplot_3dist_MOCK.png`, `../S3/fig_paired_diff_MOCK.png`, `../S3/fig_branch_shares_MOCK.png`. The 3 files exist and show in the render.
- `report.py` lists the 2 added figures as needed inputs. A missing one makes stage 6 "skipped" with the file named.

### A1.6 Exits and regressions

| Exit | Result here |
| --- | --- |
| 1 | 428 manifests. S0 30, S0det 2, S1 90, S2 6, S3 300. Every run folder starts `MOCK_`. 5 of 5 `configs.csv`. The second generation equals the repo tree |
| 2 | exit 0, `SUMMARY runs=428 failed=0 problems=0` |
| 3 | 428 rows, 45 columns. `n_block_tour` and `n_block_cells_reached`: 3 rows, all `qmap-s2c90`. `n_crowd_switch`: 3 rows, all `qmap-s2c91`. 0 rows with `mock` not 1 |
| 4 | 3 figures, `improvement_MOCK.csv`, `verdict_MOCK.json`, byte-equal to the re-run |
| 5 | `selfcheck passed`, exit 0 |
| 6 | 7 breakages exit 1 in the log. 5 re-run here with the same cause form (the b6 edit here names minute 6, the gate edit names minute 5). b1, b2, b3 and b7 also re-run on the copies the gate left in `m1gate_a1/brk/`. The 2 B3 probes and the b5 probe re-run here in a second copy |
| 7 | 7 stage pages and `index.html`. Stage 7 title "Stage 7: Cost against arena size (REAL data)", file name without `_MOCK` |
| 8 | `PASS 15 of 15 pairs equal` |
| 9 | `PASS determinism`, exit 0 |
| 10 | `headroom_MOCK.json`: `is_complete` true for 3 of 3 distributions |
| 11 | `G1` is `pass` in `G1_verdict.json`, `x_G1_verdict_v1.json` and `x_G1_verdict_v2.json` |
| 12 | see A1.3 |

- B1: `verdict_MOCK.json`, `headroom_MOCK.json` and `G1_verdict.json` each hold `code_sha256` and the 7 module shas. Each equals `shasum -a 256` of the current file. The criteria and input shas match. `invariance_MOCK.json` holds `invariance_sha256` (the edited file, `482a3727`) and `run_io_sha256`. Both match.
- B2 mutants:

| Mutant | `--selfcheck` | First failure line |
| --- | --- | --- |
| Unpaired resampling | exit 1 | `case A improves: improvement interval [6.241884, 35.028259], hand value [20.000000, 20.000000]` |
| Level ignored (25 and 75) | exit 1 | `case B: improvement interval [1.818182, 3.333333], hand value [0.769231, 5.714286]` |

- B3: `analyze.py --set S3` and `--headroom` on a mock `runs.csv` under `results/real/probe/` exit 1 with `must be inside .../results/mock for mock input`. `invariance.py --out results/real/S0/x.json` exits 1. No new file.
- `grep -n 'def out_kind_refusal' tools/*.py`: 1 line (`run_io.py:47`). `grep -n 'is_relative_to' tools/*.py`: 1 line (`run_io.py:54`). The 6 call sites are unchanged, apart from `report.py` (now line 218).
- Schema: DESIGN §6.5 lists 45 columns. Its order equals `schema.RUNS_COLUMNS` and the `runs.csv` header (2 program compares, no difference).
- The M1-11 grep on `DESIGN.md` returns nothing (exit 1).
- The approach 1 diff touches `invariance.py`, `report.py` and `report_common.py` only. No `analyze*` module changed. `invariance.py` gained the name guard only, and its saved result is 15 of 15 as before.

### A1.7 Non-blocking findings

#### N14. Gate log: lines left out and a stale sha (gate log → main session)

- `check_runs.py` prints a `SUMMARY` line on every run. The log shows it for item 2, but not for b1, b2, b3 and b7.
- The re-run of b1 here printed 2 cause lines, 6 missing-cell lines and `SUMMARY runs=1 failed=2 problems=8`. The log shows the 2 cause lines only.
- Cause, read in `m1gate_a1/breakage.sh` line 11: the output passes `grep -E "FAIL|refus|differ|mismatch|error|Error"`, then `grep -v "cells missing"`, then `head -3`.
- Checked on the gate copies `brk/b1`, `b2`, `b3`, `b7`: the lines left out are the `SUMMARY` line and the missing-cell lines that follow from a one-run root. No planted cause is left out. b1 has 2 cause lines and the cap is 3.
- Ruling: M1 exit 12 ("Full lines, run order, PLAN command form") holds, so this does not block (precedent: cycle-2 C2 blocked on an exit line, N13 did not).
- D-042 (b) "never truncates" and the M1-16 AC "no truncated output" are not met as written. A `head -3` cap would hide a 4th cause line.
- Fix at the next gate: log the whole output file of each breakage.
- For each breakage the log prints `exit=1` before the output. Items 1 to 11 print it after.
- The header says `git be02e22`. The 3 tool files of M1-15 were uncommitted edits at the time of the run (file times 17:23, run 17:24). The code that ran equals commit `5d42dd1` (byte-equal reproduction). The header should say "be02e22 plus uncommitted M1-15 edits".
- The b4a, b4b, b5 and b6 command lines use paths relative to the `brk/proj` copy. The working folder is named in the refusal text only.

#### N15. Living docs are stale after D-042 (hierarchy H1 → `product-manager`)

- `PLAN.md:21` shows `cycle 0/2; recovery 1/2`. The dispatch gives cycle 1/2. Neither count exceeds its denominator.
- `PLAN.md:74` stub: "Recover approach 0, step 1", "Next: M1-11 and M1-12", "28 open". `TASKS.md` has M1-11 to M1-16 ticked. The stub is the truth (`rules/docs.md` §1).
- `TASKS.md:38` (exit 12) names "run order of M1-14". `TASKS.md:39` (exit 13) names `cycle 2/2; recovery 0/2`. The live run is M1-16 with `cycle 1/2; recovery 1/2`.
- `TASKS.md:157` (M1-15 AC) says "7 mock sets". The mock has 5 sets and 8 set and arm bars.
- Cycle-2 N12 has no row and no open-item line. Its parts on `DECISIONS.md:50` (Evidence cell without a path) and the stub are still open.
- Cycle-2 N11, second part (`check_runs.py --log` has no guard): no row and no open-item line. It is a log, not a verdict.
- M1-16 is ticked with the "no truncated output" clause partly unmet (N14). It needs "AC PARTIALLY MET" and a sibling row (`rules/docs.md` §7).
- `TASKS.md:89` and `:111` still carry "AC PARTIALLY MET ... open in M1-13" and "Open in M1-14". Both are now met.

#### N16. Exit 11 names `x_G1_verdict_v1.json`, the log compares with the previous file (gate log → main session)

- `gate_log.txt:72`: "G1 now pass, previous pass". The previous file is `x_G1_verdict_v2.json`.
- Checked here: `G1` is `pass` in v1, v2 and the current file. The exit holds.

#### N17. Small code and caption notes (implementation, low → `developer`)

- The captions of the 2 added figures have no "Source:" part. The first figure has one.
- `tools/invariance.py:14` says "Standard library only". The file now imports `analyze_io` for `MOCK_SUFFIX`. `analyze_io` imports the standard library and `schema` only, so the sentence stays true in effect. `invariance_MOCK.json` records 2 shas (`invariance`, `run_io`), as the M1-13 AC names. `analyze_io` is not among them.
- In the stage 3 figure, the value labels `296.5` to `305` sit on the 300 grid line. They are readable and touch no other label.

#### N10 (carried)

- Open item at `TASKS.md:164`, accepted limit by D-040. Unchanged.

### A1.8 Routing

| Finding | Class | Route |
| --- | --- | --- |
| N14, N16 | gate log | main session, at the next gate log |
| N15 | hierarchy H1 | `product-manager` |
| N17 | implementation, low | `developer` |
| N10 | reasoning | `data-analyst` (M4-05, M4-06) |

### A1.9 What PASS means here

- M1 exits 1 to 12 hold on the saved outputs, and the saved cycle reproduces byte for byte.
- The first comparison of mock shape against real shape (L1) is the M2 gate.
- The non-blocking items do not hold the gate. Each one that stays open needs a task row or an open-item line (`rules/docs.md` §7).
