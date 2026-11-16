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
