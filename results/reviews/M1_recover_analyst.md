# M1 recover, step 1: analysis diagnosis (B2, N6, B1 list)

**Result: 4 bootstrap cases (A to D) kill all 5 interval mutants of `M1_gate.md` §3. Every expected value is exact on paper and does not depend on the random stream.**

- Date: 2026-11-16. Author: `data-analyst`. Counters: approach 0, cycle 1/2, recovery 0/2.
- Why: gate review `results/reviews/M1_gate.md` B2, N6 and §6 items 1 and 2.
- Data used: `tools/analyze.py`, `tools/analyze_io.py`, `tools/analyze_modes.py`, `prereg/S3_eval_MOCK.json`, `DECISIONS.md` D-011, `TASKS.md` M1-06 and M4-06.
- Nothing was run. All numbers below are hand-worked. No code, living doc or prereg file was edited.

## 1. B2: bootstrap cases for `--selfcheck`

### 1.1 Why the new cases look like this

- The interval is the only decision rule (D-011). So the selfcheck must pin the interval, not the word.
- Tiny seed sets (2 or 3 seeds) put the 2.5 % and 97.5 % points on "all draws from one seed".
  - There, ratio of means and mean of ratios agree. The mean-of-ratios mutant survives.
- So cases B and C use 10 seeds of two pair types, X and Y, 5 seeds each.
  - A resample is then fully described by K = number of X draws among 10.
  - K ~ Binomial(10, 1/2). The statistic is monotone in K.
  - The percentiles land inside one K block. No interpolation happens. The interval is exact for any seed.

### 1.2 The block argument (applies to B and C)

| K | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P(K) × 1024 | 1 | 10 | 45 | 120 | 210 | 252 | 210 | 120 | 45 | 10 | 1 |
| P(K ≤ k) × 1024 | 1 | 11 | 56 | 176 | 386 | 638 | 848 | 968 | 1013 | 1023 | 1024 |

- `np.percentile` (linear) at 2.5 % with N = 10,000 sits at sorted position 0.025 · 9999 = 249.975.
- It returns the K = 2 value when sorted[249] and sorted[250] both hold K = 2.
- That needs count(K ≤ 1) ≤ 249 and count(K ≤ 2) ≥ 251.
  - count(K ≤ 1): mean 107.4, sd 10.3. 249 is 13.8 sd above.
  - count(K ≤ 2): mean 546.9, sd 22.7. 251 is 13.0 sd below.
- The 97.5 % point (position 9749.025) is the mirror case. It returns the K = 8 value.
- Failure chance for the correct code: far below 1e-30 per bound. In practice exact.

### 1.3 Valid range (guard for `--selfcheck`)

- The cases read level, resample count and seed from the criteria file (as today).
- They hold only while the tail t = (1 − level) / 2 lies inside one block.
  - 11/1024 < t < 56/1024, that is 0.8906 < level < 0.9785.
  - The 25 %/75 % level mutant (t = 0.25) is far outside. That is why it fails.
- Margins above are for N = 10,000. They stay above 5 sd for N ≥ 2,000 at level 0.95.
- Guard options for the developer:

| Option | Behaviour | Trade-off |
| --- | --- | --- |
| G-a (pick) | Outside the range or N < 2,000: `FAIL hand cases B, C not valid for level L, N resamples`, exit 1 | Loud. A future criteria file with level 0.99 forces new hand cases. That is wanted |
| G-b | Outside the range: skip B and C with a NOTE | Silent loss of the check. Rejected |

- The guard bounds are written as the fractions 11/1024 and 56/1024. They describe the test data, not the rule. So M1-06 "none is typed in the script" still holds.

### 1.4 The cases (paste-ready)

Tolerance for every interval assert: 1e-9. A looser one lets the denominator mutant pass on case B (gap 0.0059).

**Case A: exact (existing case, now asserts the interval).**

| Item | Value |
| --- | --- |
| control | `base = 100 + 5 · arange(20)` |
| treatment "improves" | `1.2 · base` |
| treatment "worse" | `0.8 · base` |
| Expected improvement interval | improves: [20, 20]. worse: [−20, −20] |
| Expected point | 20 and −20 |
| Expected word | `improves`, `worse` |
| Hand reason | Every resample has mean_t = 1.2 · mean_c (or 0.8), so the ratio is 20 (or −20) in every resample |

- The existing "not resolved" case stays. Add one assert only: ci_low < 0 < ci_high.

**Case B: nonzero width.**

| Item | Value |
| --- | --- |
| control | `[100]*5 + [300]*5` |
| treatment | `[110]*5 + [300]*5` |
| Pair types | X = (100, 110) five times. Y = (300, 300) five times |
| Statistic in K | mean_c = 300 − 20K. mean_t = 300 − 19K. difference = K |
| Improvement in K | 100 · K / (300 − 20K) = 5K / (15 − K) |
| Expected improvement interval | [10/13, 40/7] = [0.7692307692, 5.7142857143] |
| Expected difference interval | [2, 8] |
| Expected point improvement | 100 · 5 / 200 = 2.5 |
| Expected word | `improves` (ci_low 0.769 > 0) |

**Case C: pairing (equal differences, large spread between seeds).**

| Item | Value |
| --- | --- |
| control | `[100]*5 + [300]*5` |
| treatment | `[110]*5 + [310]*5` |
| Pair types | X = (100, 110) five times. Y = (300, 310) five times. Every difference is 10 |
| Statistic in K | mean_c = 300 − 20K. difference = 10 in every resample |
| Improvement in K | 1000 / (300 − 20K) = 50 / (15 − K) |
| Expected improvement interval | [50/13, 50/7] = [3.8461538462, 7.1428571429] |
| Expected difference interval | [10, 10] exactly (integer sums divided by 10, no rounding) |
| Expected point improvement | 1000 / 200 = 5 |
| Expected word | `improves` |
| Unpaired reading, for contrast | difference = 10 + 20 · (K_c − K_t), two independent K. K_c − K_t + 10 ~ Binomial(20, 1/2), so the difference interval is about [−70, 90] (blocks at 6 and 14, margin only 3 sd, so not asserted). It crosses 0. Word `not resolved` |

- The difference interval [10, 10] is the stream-free pairing test. Any unpaired index breaks it.

**Case D: stream (no hand numbers, by design).**

- A stream-independent case cannot see the seed. So case D uses a stream-sensitive input.
- control `[101, 113, 97, 130, 88, 142, 105, 119, 93, 126]`.
- treatment `[104, 105, 109, 135, 86, 151, 120, 113, 97, 133]` (differences 3, −8, 12, 5, −2, 9, 15, −6, 4, 7).
- Let N, s, L be the criteria values.

| Check | Call | Assert |
| --- | --- | --- |
| D1 | `bootstrap_interval(c, t, N, s, L)` twice | the two 4-tuples are equal |
| D2 | seed s and seed s + 1 | at least one of the 4 values differs |
| D3 | count N and count N // 2, seed s | at least one of the 4 values differs |

- D2 and D3 could fail on the correct code only by an exact float tie of all 4 values. With 10 distinct pairs that is negligible. The stream is fixed, so the outcome is the same on every run.

### 1.5 Circularity guard

- The developer runs `--selfcheck` once on the unmutated code.
- If any hand value disagrees, the developer hands back to `data-analyst`.
- The developer never pastes the function's output as the expected value.

### 1.6 Mutant-to-case table

Mutants are those of `M1_gate.md` §3, one change each, in a scratchpad copy.

| Mutant | Killed by | Expected failure (what the mutant returns) |
| --- | --- | --- |
| Unpaired resampling | A, B, C | C: difference interval about [−70, 90], not [10, 10]. Word `not resolved`, not `improves`. A: interval wide, not [20, 20] |
| Level ignored (25 and 75) | B, C | B: [20/11, 30/9] = [1.818, 3.333], not [0.769, 5.714]. C: [50/11, 50/9] = [4.545, 5.556] |
| Bootstrap denominator = treatment mean | A, B, C | A: [16.667, 16.667]. B: [0.7634, 5.4054]. C: [3.7037, 6.6667] |
| Seed and count ignored (7 resamples, clock seed) | D1 or D2 or D3, also B and C | D1 fails for an entropy seed. D2 and D3 fail for a seed taken from the clock second. B, C: a 7-sample percentile hits both block values by luck about 0.1 % of the time |
| Mean of per-seed ratios | B, C | B: [2, 8]. C: [14/3, 26/3] = [4.667, 8.667] |

- Case A alone kills only unpaired and denominator. Level, count and mean of ratios still give 20 there.
- The 6 mutants that already fail today (operator, `improvement()` denominator, 3 Wilcoxon, Holm) stay killed. Their checks are unchanged.
- Mean-of-ratios check by hand for B: per-seed ratios are 10 % (X) and 0 % (Y). Their mean over a resample is K %.

### 1.7 AC lines

M1-06, replacing the line "`--selfcheck` runs one hand-worked Wilcoxon example ... one bootstrap case with a known sign":

```
  - Static: `--selfcheck` runs the hand-worked Wilcoxon and Holm examples and bootstrap cases A to D of `results/reviews/M1_recover_analyst.md` §1.4. A to C assert the improvement interval within 1e-9. B and C also assert the difference interval. D asserts: same seed gives the same output, and a changed seed or resample count changes it. Exits nonzero on mismatch.
  - Static: outside the valid range of §1.3 (level, resample count), `--selfcheck` exits 1 and names the range.
  - Static: deliberate breakage. Each of the 5 interval mutants of `results/reviews/M1_gate.md` §3, made alone in a scratchpad copy, makes `--selfcheck` exit 1. The failure line names the case.
```

M4-06, replacing its `--prereg-selfcheck` line:

```
  - Static: `analyze.py --prereg-selfcheck <file>` runs bootstrap cases A to D of `results/reviews/M1_recover_analyst.md` §1.4 with that file's level, resample count and seed, plus the control inputs of `rules/research.md` §7 item 3 (clear gain, identical arms, clear loss). It asserts intervals, not only words. A file outside the §1.3 range fails.
  - Static: deliberate breakage. Each of the 5 interval mutants of `results/reviews/M1_gate.md` §3 makes `--prereg-selfcheck` exit 1 on the real S3 file.
```

## 2. N6: a verdict on fewer pairs than the criteria file names

### 2.1 Diagnosis

- `compare()` (`tools/analyze.py:197-220`) pairs every seed present in both arms. It needs only 2.
- `n_pairs` (`prereg/S3_eval_MOCK.json:24`) is never read. 48 pairs give a verdict with exit 0.
- Second gap, same cause: the seed range `2001` to `2050` is read only by `missing_cells()`.
  - `pick_cells()` keeps any seed of the set. A run with seed 2051 would enter the pairs. The verdict would use 51 pairs.
- `verdict_MOCK.json` holds `n_pairs` but not the expected count or the missing list. A reader cannot see the gap.
- Why it matters:
  - Missing runs are not random. A run that crashes or times out may do so because of its arm.
  - Dropping those pairs can bias the improvement toward the arm that survives.
  - The noise line (`sigma_line`, detectable difference) also uses the smaller count, so it moves too.
- Precedent: `run_headroom` (`tools/analyze_modes.py:74-77`) gives no reading when a distribution has fewer than the full seed count.

### 2.2 Options

| Option | What the code does | Trade-off |
| --- | --- | --- |
| N6-a (pick) | Pairs only seeds in the criteria range. A distribution with fewer than `n_pairs` pairs gets word `incomplete`, never one of the 3 verdict words. Outputs are still written. `verdict.json` records `n_pairs_expected`, `n_pairs`, `missing_cells`. Exit 1 if any distribution is `incomplete` | Strict and simple. Same rule as headroom. One lost run blocks a verdict until re-run. Re-run is cheap: a later duplicate wins (DESIGN 6.6 item 4) |
| N6-b | Verdict down to a pre-registered minimum (a new key such as `n_pairs_min`). Records the same 3 fields | Keeps verdicts after small losses. Needs a new key and a reason for its value. The bias risk above remains |
| N6-c | Status quo, plus the 3 fields in `verdict.json` | Cheapest. A verdict on a subset still stands, visible only to a careful reader |

- The pick for the real file is a pre-registered criterion. It belongs in `prereg/S3_eval.json` (M4-05) and needs a `DECISIONS.md` row.
- N6-a works on the mock now without editing the mock prereg. `n_pairs` and `seeds` already exist there.
- Add one load check: `n_pairs == seeds.last − seeds.first + 1`. Refuse otherwise.

### 2.3 Keys stated but not enforced

- Pattern to copy: `improvement.kind` is already checked (`tools/analyze.py:311-313`). Unknown values refuse with exit 1.
- The code implements one value of each key below. Refuse any other value.

| Key | The one value the code implements |
| --- | --- |
| `decision_rule.paired` | `true` |
| `decision_rule.interval` | `percentile_bootstrap` |
| `decision_rule.resample_unit` | `seed_index` |
| `decision_rule.rng` | `numpy.random.default_rng` |
| `decision_rule.only_rule` | `true` |
| `decision_rule.statistic` | `improvement` |
| `primary_contrast.pairing` | `seed` |
| `primary_contrast.n_pairs` | enforced by N6-a, or by N6-b with its minimum |

### 2.4 Related, route to `product-manager`

- M2 exit 7 runs `analyze.py --set S3 results/real/runs.csv` without `--criteria`. Today that ends with exit 2 (`tools/analyze.py:365-366`). The exit text must name the criteria file.

## 3. B1: helper shas each verdict file must record

Derived from the first-party import closure (`grep` of the `import` lines of `tools/analyze*.py`, `schema.py`, `plot_style.py`).

| Verdict file | Writer | Required: touches rows, pairs or the decision | Not on the decision path |
| --- | --- | --- | --- |
| `results/<mock or real>/S3/verdict[_MOCK].json` | `analyze.py` `write_outputs` | `analyze.py` (code), `analyze_io.py` (`load_rows`, `pick_cells`), `schema.py` (the `S.C` names that `pick_cells`, `compare` and `sigma_line` filter on) | `analyze_figures.py`, `plot_style.py` (figures only) |
| `results/real/bench/G1_verdict.json` | `analyze_modes.run_bench` | `analyze.py` (code, `judge_g1`), `analyze_modes.py` (verdict assembly, judged inputs), `analyze_bench.py` (`check_rule_texts`, `read_bench`, `judged_values`), `analyze_io.py` (`provenance`, `sha256_of`) | `analyze_figures.py`, `plot_style.py`. `analyze_headroom.py` is recorded today but is not on this path |
| `results/<mock or real>/S1/headroom[_MOCK].json` | `analyze_modes.run_headroom` | `analyze.py` (code, `table8_actions`), `analyze_modes.py` (completeness rule, `tools/analyze_modes.py:74`), `analyze_io.py` (`load_rows`, `pick_cells`), `analyze_headroom.py` (readings), `schema.py` | none |

- Today `G1_verdict.json` records `analyze_bench`, `analyze_headroom`, `analyze_figures`. It lacks `analyze_modes`, `analyze_io`.
- Today the S3 verdict records none of its helpers.
- Key name per helper: `<stem>_sha256`, as `analyze_io.provenance()` already writes.

Options:

| Option | Content | Trade-off |
| --- | --- | --- |
| B1-a (pick) | One list of all 7 first-party modules (`analyze_io`, `analyze_modes`, `analyze_bench`, `analyze_headroom`, `analyze_figures`, `plot_style`, `schema`), recorded by all 3 files through `provenance()` | One list, no per-mode bookkeeping. A change in an unrelated helper shows as a changed sha. That is a false alarm, never a miss |
| B1-b | The "Required" column only, per file | Minimal. Three lists to keep in step with the code. A missed import is a silent gap, the same failure as B1 |

Sentences that become false and must change with the fix:

- `tools/analyze.py:9`: "Everything that decides a verdict lives in this file".
- `tools/analyze.py:14`: "Both verdict files record the sha of all three files".
- `tools/analyze_io.py:65`: "Helper files hold readings only". `pick_cells` selects pairs.
- `tools/analyze_modes.py:4`: "its sha is the recorded rule".

B1 check text for the cycle 2 gate:

```
Each of the 3 verdict files holds code_sha256 (analyze.py) and <stem>_sha256 for every module of its "Required" column above (B1-b), or all 7 modules (B1-a). Each recorded sha equals sha256 of the current file.
```
