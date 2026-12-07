# Project-end review: data-analyst

- Role: data-analyst. Date: 2026-11-17. HEAD `a1bf703`. Remit: numbers, tables and analysis method.
- Read in full: `results/real/final/index.html`, `results/real/S3/root_cause.md`, `results/real/S4/sensitivity_note.md`, `results/real/S4/root_cause_powerlaw.md`, `RQ.md`, both `improvement.csv`, `bench.csv`, `prereg/G1_bench.json`.
- Read in part: `root_cause_clustered.md` (lines 1-40), `root_cause_random.md` (lines 1-30), both `verdict.json` (Grep), `tools/analyze.py:71-107`, `prereg/S3_eval.json` (Grep). Both `results.html` files: Grep on collapse, post hoc, captions and the step headlines only.
- So checks 1 and 2 cover the places named below. The unread parts of the two memos are not checked.
- Written: this file, `results/real/final/rq2_query_cost.md`, `results/real/final/rq2_numbers.py` (not run).
- Tags: **[E]** evidence from a saved file, **[I]** inference.

## 0. Result

**The verdicts are sound as pre-registered. Some readings around them claim more than the data show. Three places use the post hoc collapse split without the label, two of them in both site languages.**

| Check | Finding | Severity |
| --- | --- | --- |
| 1 Statistics | Method matches the criteria file. S3 random `improves` is borderline. Three subgroup claims and the S4 headline overreach | fix wording |
| 2 Post hoc labels | 3 unlabelled places: site summary (2 languages), site S4 reading (2 languages), `RQ.md` RQ1 | fix wording |
| 3 N4 | No replay case is needed for the G1 judged scope | close N4 |
| 4 RQ2 | B cost follows neither: it barely grows with arena size (benchmark), and at 10 m it tracks target distance, not map size (S3). Stays `partly answered` | none, script ran |
| 5 Presentation | 5 numbers below | none |

Table 1. Findings. Why: it lists what must change before the presentation.

## 1. Statistics

### 1.1 Paired percentile bootstrap: sound

- `tools/analyze.py:94-107`: one index matrix of shape (10,000, 50) serves both arms. So the pairing by seed holds. [E]
- Percentiles come from `level` 0.95: 2.5 and 97.5, as `prereg/S3_eval.json:107` states. [E]
- The statistic is a ratio of means. The rule reads only the interval ends. [E]
- Limit: a percentile interval on 50 pairs with heavy tails may cover less than 95 %. The S3 differences have two tails (`root_cause.md` §2.3). [I]
- This limit matters only near 0. One cell sits there: S3 random. [E]
- Open item C2-N7 (a level-0.90 mutant passes the self-check) is still open. The verdicts are unaffected: `analyze.py:104` derives the percentiles from the criteria `level` 0.95. [E]

### 1.2 S3 random: `improves` is borderline

| Reading, S3 random | Value | Source |
| --- | --- | --- |
| interval low end | +0.19 % | `results/real/S3/improvement.csv` `ci_low` |
| mean difference interval low end | +0.40 items | same row, `diff_ci_low` |
| Wilcoxon signed-rank p (report-only) | 0.100 | same row, `wilcoxon_p` |
| Holm-adjusted p (report-only) | 0.201 | same row, `holm_p` |
| observed vs pre-registered detectable size | 2.64 % vs 5.87 % | same row, `detectable_pct` |
| share of the mean from one seed (s2014) | +2.82 of +5.46 items | `results/real/S3/root_cause.md` §3.1 |
| median shift | +1 item (209 → 210) | same row, medians |

Table 2. S3 random from every saved angle. Why: only the decisive interval clears 0, and barely.

- The word stands. It is the pre-registered rule (D-073), and its interval clears 0. [E]
- The reference test does not reject, and half the mean is one seed. [E]
- The two read different quantities: the interval reads a ratio of means, the Wilcoxon test reads a rank shift. One large seed moves the mean, not the ranks. [I]
- The detectable size is a power line, not a noise line. Being below it does not void the word. [E: `prereg/S3_eval.json` `noise_line.multiplier_basis`]
- Fix: every place that shows S3 random adds "borderline: low end +0.19 %, Wilcoxon p 0.10". [I]

### 1.3 No multiplicity adjustment: stated, consequence not stated

| Deliverable | Stated? |
| --- | --- |
| `results/real/final/index.html` §5 | yes: "There is no adjustment across distributions" |
| site Table 1 caption, both languages | yes |
| `verdict.json` S3 and S4 `multiplicity_line` | yes |
| site Table 2 and final §4 (S4) captions | no |

Table 3. Where the no-adjustment line appears. Why: the reader must see it beside each table of words.

- Consequence, not stated anywhere: with 3 separate 95 % intervals and no true effect, about 14 % of sets would show at least one non-`not resolved` word (1 − 0.95³, if independent). [I, arithmetic]
- The Holm p values are saved but appear in no table or text of the deliverables read. Figures not checked. `design.html` says they are "reported beside". [E]
- Under Holm, S3 powerlaw (0.048) and S4 clustered (0.029) stay below 0.05. S3 random (0.201) does not. [E: `improvement.csv`, `results/real/S4/verdict.json`]
- Fix: add a Holm p column to final §1, §4 and site Tables 1, 2, labelled "report-only". Add the no-adjustment line to the S4 captions. [I]

### 1.4 Subgroup claims stronger than the evidence

1. **"On the 38 unflagged seeds `qmap` is 6.6 items lower"** (final §2, `root_cause.md` §2.1).
   - Paired sd on those seeds 26.5 (`root_cause.md` Table 5). So the standard error is about 4.3 items. [E, I for the arithmetic]
   - A rough 95 % range is about −15.0 to +1.8 items. It includes 0. [I, normal approximation, post hoc]
   - Fix: "on unflagged seeds `qmap` is not better (−6.6 items, not resolved)". "Not better" is supported. "Lower" is not.
2. **"On the 29 quiet seeds the map changes nothing"** (`root_cause_clustered.md` §0 part 2).
   - +0.9 items, sd 13.8, so a rough 95 % range is about −4.1 to +5.9 items. [I]
   - Fix: "no difference outside about ±5 items" in place of "changes nothing".
3. **"Off the collapse regime the map gives nothing"** (`root_cause_powerlaw.md` §4 heading and §0 part 4).
   - S4 quiet seeds: −2.08 items, sd 20.7, 36 seeds (its Table 5). A rough 95 % range is about −8.8 to +4.7 items. [I]
   - The memo's own bullet is the right form: "within about 3 items of zero ... sign depends on the seed set" (point values). Fix the heading to match.
4. **The split conditions on the outcome.** A seed is flagged when its own `collected` falls below X.
   - The `qmap` flag is an outcome of the treatment. Avoiding a collapse may be the method's effect (`QMap` draw before the pheromone branch, `root_cause.md` §2.2). [I]
   - So unflagged-seed means describe a selected subset. They are not "the map's own effect". [I]
   - Which part is target choice and which is the departure rule is RQ3. RQ3 is open (D-081). [E]

### 1.5 S4 sensitivity framing

- Final §4 and site Table 2 frame S4 right: "sensitivity, not the verdict". The S4 words never replace S3. [E]
- The headline of `results/real/S4/sensitivity_note.md` §0 overreaches, and the site quotes it bare:
  - "Both words change because S4 removes the collapse regime." For random, S3 had one `cpfa` collapse seed. `root_cause_random.md` §0 says "the data do not show a lost gain". The S3 point (+2.64 %) lies inside the S4 interval. [E]
  - So the random change is likely within noise. "Because" fits powerlaw (post hoc split). [I]
  - "The map's own effect stays near zero in both sets." It means unflagged-seed differences for random and powerlaw only. S4 clustered unflagged seeds are +5.13 items with a median shift of +9 (`root_cause.md` Table 7). Point values, no intervals, post hoc split (§1.4 item 4). [E]
- S4 table on the final page and site Table 2: every cell matches `results/real/S4/improvement.csv`. [E]
- Fix for the site headline: "Powerlaw changes word because S4 has no `cpfa` collapses (post hoc split). Random's change is within noise. S4 clustered still improves."
- The S3 and S4 comparison is unpaired. Layouts differ for the same seed (`root_cause.md` §3.1 last bullet). The memos state it. [E]

### 1.6 One stale contrast on the site

- Site step 7 (en line 130): "Robots reach nearly all map targets". This is the 1-seed SMK run on start values. [E]
- Under the frozen config the reached rate is 0.37 % to 0.43 % after first departure (`sensitivity_note.md` §1 item 7). [E]
- Fix: mark step 7 "start values, before the freeze", like steps 8 and 9 carry "Snapshot". [I]

## 2. Post hoc labels

| Place | Uses the collapse split | Label present? |
| --- | --- | --- |
| `results/real/final/index.html` §2 | yes | yes |
| site step 1 result and "Honest reading", both languages (lines 34, 40, 41) | yes | yes |
| site summary list, both languages (line 27) | yes | **no** |
| site "S4 sensitivity reading", both languages (en 44, ko 45-46) | yes | **no** |
| `RQ.md` RQ1 status | yes | **no** |
| `results/real/S3/root_cause.md`, `root_cause_clustered.md` | yes | yes, header and collapse-line table |
| `results/real/S4/root_cause_powerlaw.md` | yes | yes: header line 3 and the X line under Figure 1 |
| `results/real/S4/sensitivity_note.md` | yes | header line 3 only, not in the §0 headline |
| `results/real/S4/root_cause_random.md` | yes | header line 3 (lines 31 on not read) |
| site step 6 S1 headline (en 89, ko 91), pheromone split | yes | headline no. Figure 6 and Table 11 yes |

Table 4. Each use of the post hoc split. Why: the check asks for the label at every use.

- `RQ.md` is a living doc. product-manager adds "(post hoc split)" to RQ1. I did not edit it.
- The S4 memos label only in the header. The site lifts the §0 headline alone. So the headline itself needs the label.

## 3. N4: does the G1 scope need a replay case?

**No.**

1. G1 is judged at 80 m on synthetic input only (`prereg/G1_bench.json` `judged_scope`). Replay input exists at 10 m only. A replay case cannot enter the judged scope. [E]
2. A judged 80 m replay needs 80 m ARGoS runs and a new criteria file (`change_rule`). No 80 m point data was ever collected. That is new work, not a missing check. [E]
3. Nest-origin queries are the method's usual case, not a simplification. `DESIGN.md:375`: "The query usually runs at the nest". [E]
4. The code also queries on reaching a travel target (`src/source/CPFA/CPFA_controller.cpp:309-312`). That happens rarely: the map target is reached on 0.37 % to 0.52 % of rows after first departure (`results/real/S4/root_cause_powerlaw.md` Table 1). [E for the code and rates, I for "rarely" applying to all reach queries]
5. A replay case would not test origins anyway. `queries.csv` has no robot position, and the benchmark replays points, not query origins. [E]
6. The 3 replay cases already agree with SMK: B medians 15 to 16, SMK means 14.3 to 15.7. A and B equal on all 21 equivalence lines (`results/reviews/M3_gate.md`). [E]

- Remaining limit, to state, not to fix: G1 holds for nest-origin queries on synthetic input. B has 9,841 nodes at 80 m. So line 1 rests on the observed max (226), not on a bound. [I]
- Action: close N4 with this section as evidence. product-manager edits `TASKS.md`.

## 4. RQ2

- Memo: `results/real/final/rq2_query_cost.md`. Script: `results/real/final/rq2_numbers.py` (numpy only, saved files only).
- Answer: B query cost does not grow with arena size at constant visited area. Arena area ×16 moves the B median 133 → 141. `grid_eq` moves ×16.2. B memory stays flat. [E]
- "Cost follows visited area" is not shown. The benchmark axis is confounded with point density. In 150 S3 runs cost does not rise as the map grows (Spearman rank correlation −0.14 to −0.06). It tracks the target distance (0.60 to 0.83). [E: `results/real/final/rq2_numbers.json` `s3_in_run`]
- Limits: synthetic, nest origin, reported arenas. Real runs exist at 10 m only.
- Proposed status: stays `partly answered`, with the memo as new evidence. The owner decides.
- S3 in-run reading: primary subset `t_s` ≥ 1.0, rule fixed in the script docstring before its first run.
- The main session ran the script: exit 0, "selfcheck clear" (`results/real/final/rq2_run_log.txt`). Table 4 of the memo is filled.

## 5. Numbers to lead the presentation

| # | Number | Source path |
| --- | --- | --- |
| 1 | S3 powerlaw +12.6 % [+2.9, +24.4], `improves`. Holm p 0.048 | `results/real/S3/improvement.csv` row `powerlaw` |
| 2 | S3: 2 of 3 `improves`, 0 `worse`, clustered `not resolved` +6.4 % [−3.2, +18.0]. Random is borderline (§1.2) | `results/real/S3/verdict.json`, `improvement.csv` |
| 3 | S3 clustered: 10 `cpfa`-only collapse seeds give +14.84 of the +7.98 items (post hoc split) | `results/real/S3/root_cause_numbers.json` `collapse["S3\|clustered"].by_collapse_flag.cpfa_flag_yes__treat_flag_no.contribution` |
| 4 | G1: 133 operations per query at 80 m, against the 4,000 line and 582,088 for `grid_eq` | `results/real/bench/G1_verdict.json` `lines` |
| 5 | Arena area ×16 at constant visited area: B cost +6 % (133 → 141), B memory flat | `results/real/bench/bench.csv`; after the run, `results/real/final/rq2_numbers.json` `bench.arena_contrast_const_visited.rec2.B` |

Table 5. Lead numbers. Why: they carry the verdict, its honest limit, and the cost claim.

- Number 5 rests on reported arenas, not judged ones. Say so on the slide.
- Do not lead with S3 random alone. Its word is borderline (§1.2).

## 6. Fix list by owner role

| # | Fix | Who |
| --- | --- | --- |
| 1 | Done 2026-11-17: script ran, `rq2_query_cost.md` Table 4 filled | main session, data-analyst |
| 2 | Site summary and S4 reading (both languages): add "post hoc". Replace the S4 headline (§1.5) | developer or sonnet-writer |
| 3 | Done 2026-11-17 in `root_cause.md` §0, §2.1 and `root_cause_clustered.md` §0, §3. Still open: final §2 (`report.py` input) and the `root_cause_powerlaw.md` §4 heading | data-analyst, developer |
| 4 | Final §1, §4 and site Tables 1, 2: Holm p column (report-only). Random borderline note. S4 no-adjustment line | developer (`report.py`) |
| 5 | `RQ.md`: RQ1 "(post hoc split)". RQ2 status and evidence per §4 | product-manager |
| 6 | `TASKS.md`: close N4 with §3 | product-manager |
| 7 | Site step 7: "start values, before the freeze" | sonnet-writer |

Table 6. Fixes. Why: each sits in a file this agent may not edit.
