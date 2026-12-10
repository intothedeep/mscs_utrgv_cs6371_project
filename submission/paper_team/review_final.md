# Final review: team report (paper_team/main.tex)

- Reviewer: reviewer agent, 2026-12-10.
- Scope: main.tex, main.pdf, sources.md, sources/deck_text.md, ../presentation/presentation_script.md, saved Variant B outputs.
- Mode: findings only. No file other than this one was edited.
- Status: complete.

## Findings

### Check 1a: Variant B numbers against saved files (PASS)

| Report value (main.tex line) | File | Saved value | Result |
| --- | --- | --- | --- |
| 62.50 / 62.80, +0.48 %, z 0.43, p 0.67 (352, 381) | S4/verdict.json L150-161, improvement.csv | 62.5 / 62.8, 0.47999, z 0.42585, p 0.67022 | match |
| 71.80 / 70.98, -1.14 %, z -0.34, p 0.73 (354, 383) | same | 71.8 / 70.98, -1.14206, z -0.33889, p 0.73469 | match |
| 91.00 / 101.38, +11.41 %, z 2.59, p 0.0097 (343, 356, 385, 54, 274, 455) | same | 91.0 / 101.38, 11.40659, z 2.58783, p 0.0096584 | match |
| 50 paired seeds, seeds 2001 to 2050 (191, 306, 418) | S4/verdict.json completeness, seeds | n_pairs 50 each, 2001..2050 | match |
| 133 / 12,321 / 582,088 ops at 80 m (394-395) | bench/bench.csv rec 2 s, arms B / A / grid_eq | 133 / 12321 / 582088 | match (also G1_verdict.json b_ops_median 133, grid_eq 582088) |
| 400,000 points (393) | bench.csv insert_ops_total, flat/grid/A at rec 2 s | 400000 | match (input size, not B's insert count) |
| 0 at 10 and 20 m (396-398) | bench.csv B, arena 10 / 20, rec 2 s | median 0 / 0 | match (p95 is 0 at 10 m, 47 at 20 m. The text and caption speak of the median) |
| 0.3125 m Variant B cell (303, 320) | bench.csv region_side_m, B | 0.3125 | match |
| 96 of 100, 133.38 of 138.58 (430-431) | S3/root_cause_numbers.json trip_table "S4\|qmap\|clustered" | 133.38 / 138.58 = 0.9625 | match (owner decision, slide says 97) |

- No number mismatch found for Variant B.

### Check 1b: team numbers against slides (PASS)

- Slide 6: 1 s, 0.15 m, 8 points, 5 levels, 25 %, 60 s. Report lines 140-160 match.
- Slide 7: arena, 24 robots, nest 0.137 to 0.25 m, 256 items, 0.05 m, 720 s, 32 steps, seeds 1 to 50, layouts. Table 1 and lines 204-213 match.
- Slide 9: p 0.86, 0.071, 0.0028, 14/2/34. Lines 225-228 and Table 2 match.
- Slide 11, 16, 17, 18, 20: wording and numbers match (96 of 100 is the owner decision).
- Slide 4 baseline box plot (means 42.7 / 53.5 / 53.3) is correctly not used. It does not agree with the CPFA means of Figure 3 or Table 4.

### Check 3, 5: rules and references (PASS)

- Semicolons in prose: none. Em dashes: none (style.md §3 grep). En dash only in reference page ranges.
- Sentences over 15 words (math and table cells excluded per style.md §2): none found.
- Captions: all 12 have two sentences, the second starts "Why:", no paths or sources.
- Cross-references: no "??" in the PDF. Every float label is cited. All 7 bibitems are cited.
- Figure files: figures/team_box.png, team_query_cost.png, variant_b_box.png, server_cost_arena.png exist. team_box.png and team_query_cost.png are byte-equal to the deck images of slides 8 and 10.
- Figure 6 interval labels equal improvement.csv ci_low / ci_high (-4.65, +5.75 | -8.55, +7.00 | +3.73, +20.05).
- Figure 7 data equal bench.csv rec 2 s rows for grid_eq, A and B at 10 to 320 m.

## Ranked findings

Blocker: none.

### SF1 (should-fix, hierarchy issue, owner decision). Variant B result comes from the sensitivity set only

- Where: main.tex:54, 274, 343, 352-356, 385, 455.
- What: every Variant B number is set S4 (nest 0.137 in the file). D-073 and D-084 name S3 (nest 0.25 in the file) the pre-registered primary set, with S4 shown beside it.
- S3 reads differently: results/real/S3/improvement.csv clustered +6.43 %, wilcoxon_p 0.2059, verdict "not resolved". Random +2.64 % and power-law +12.58 % are "improves".
- S4 verdict.json itself says: "They never replace the S3 verdicts" (multiplicity_line). paper.md §3.5 says the same.
- The report states "Variant B gains 11.41 % on clustered food" flatly (abstract, Section 5 lead, Conclusion).
- The deck makes the same choice (slides 13, 15, 18), and the owner rule limits content to the deck. So the reviewer cannot route this to a writer.
- No DECISIONS.md row records "team report uses S4 only". H2 issue.
- Fix (owner picks one, product-manager logs the D-row):
  1. Keep S4 only, because it matches the team's nest setting. Log a D-row that overrides D-084 for the team report. Add one clause to line 306: "This is the team's nest setting, not our pre-registered primary setting."
  2. Allow one sentence beyond the deck: "With the other nest setting (0.25 in the file), the clustered gain was not significant."

### SF2 (should-fix, implementation issue). Figure 7 caption runs into the page-number line, and page 4 left column is half empty

- Where: main.tex:400-405 (fig:cost-arena, [H]), main.tex:252-257 (fig:team-cost at \textwidth). main.log: "Overfull \vbox (26.72615pt too high) has occurred while \output is active" while page 4 is output.
- Seen: at 130 dpi the last caption line "store's cost grows with the arena." sits on the same baseline as the page number "4".
- Cause: Figure 4 is drawn at the full \textwidth. With its 4:3 image it is about 5.3 in tall. With Figure 5 it fills the top of page 4. Figure 7 ([H], 2.3 in image plus 3 caption lines) does not fit under the paragraph in the left column. It jumps to the right column, which is still 26.7 pt too short. The left column stays empty below line "there is not a cost." (about 45 % of the column). paper.md §3.2 "no large blank area".
- Fix: set Figure 4 to 0.75\textwidth (main.tex:254). That frees about 1.3 in on page 4, so Figure 7 fits in the left column. Alternative: make_team_figures.py draw_cost_plot figsize height 2.3 to 2.0 in, and float Figure 7 as [t].

### SF3 (should-fix, reasoning issue). "50 % of robots" is a per-decision probability, not a share of robots

- Where: main.tex:302 "Variant B uses the map for 50 % of robots without site fidelity, before pheromones."
- Evidence: src/source/CPFA/CPFA_controller.cpp:584 draws DrawQMap() at each nest decision. CPFA_loop_functions.cpp:711 compares one uniform draw with q_map 0.5 (prereg/params_qmap_frozen.json QMap 0.5).
- Slide 12 says "no site fidelity: 50 %", with no "of robots".
- Line 156 says "25 % of the time" for the team variant. The two rates then read as different kinds.
- Fix: "Without site fidelity, Variant B uses the map 50 % of the time, before pheromones."

### SF4 (should-fix, reasoning issue, owner decision). Section 2 and Figure 1 describe CPFA from reference [2], not from a slide

- Where: main.tex:78-83 and Figure 1 (main.tex:87-103). Also line 85 "The experiments use the ARGoS simulator ... and the lab's Collision_Free_CPFA code".
- Slide 4 "Original CPFA" holds only a baseline box plot (sources/img/slide4_image2.png). No slide states the trip: random search, return, share a pheromone waypoint, three choices at the nest.
- Slides 5, 6 and 12 support only parts: pheromones, site fidelity, random search, bring the food back.
- ARGoS and Collision_Free_CPFA appear only in the slide 21 reference list.
- The owner rule says content comes only from the deck and the script.
- Fix: owner confirms that cited CPFA background from reference [2] is allowed. Otherwise cut lines 78-83 to the slide-supported sentences and drop Figure 1.

### SF5 (should-fix, reasoning issue). New paragraph: "smallest cell is 0.3125 m" is a derived team number not on a slide

- Where: main.tex:149 "It splits down to 5 levels, so the smallest cell is 0.3125 m wide."
- Slide 6 gives "10×10 meter arena" and "down to 5 levels". Slide 12 gives 0.3125 m only for Variant B. Slide 1 gives only the title.
- 10 m / 2^5 = 0.3125 m holds only if "5 levels" means 5 splits below the root. If the root counts as level 1, it is 10 / 2^4 = 0.625 m.
- The team code is not in this repo (grep for depth or level settings in src/ found nothing), so the convention cannot be checked.
- Owner rule: team numbers not on a slide are left out.
- Rest of the paragraph (lines 144-153) traces to slides 1, 5 and 6. PASS for those sentences.
- Fix: end line 149 at "It splits down to 5 levels." Or ask the team which convention their code uses.

### SF6 (should-fix, implementation issue). GCFA is never written out

- Where: main.tex:375 (Table 5 header, first use in the PDF), 408 (Section 6 title), 435.
- style.md §4: no abbreviation alone. The slides give only "Grid paper (GCFA)".
- Fix: line 435 "The grid paper \cite{gcfa} adds a server grid to CPFA. We call its algorithm GCFA." Table 5 header: "Grid paper (GCFA) \cite{gcfa}".

### N1 (nit). "No difference" for a test that did not reject

- Where: main.tex:225, 237, 274, 381 (both cells), 383 (Variant B cell).
- A large p value means no significant difference, not no difference. Slide 13 and 18 legends say "no significant difference".
- Fix: "no significant difference" in each place.

### N2 (nit). Power-law team cell wording differs from slide 18

- Where: main.tex:239, 383 "improvement, not significant, p = 0.071". Slides 13 and 18 say "no difference, p = 0.071". Slide 9 says "an improvement that isn't statistically significant".
- Line 226 follows slide 9, which is fine. Table 5 copies slide 18, so it should use the slide 18 cell.
- Fix: Table 5 cell "no significant difference, $p = 0.071$".

### N3 (nit). H_0 appears in Table 4 but the text only says "null hypothesis"

- Where: main.tex:334, 352-356.
- Fix: line 334 "The null hypothesis ($H_0$) states no difference between Variant B and CPFA."

### N4 (nit). Figure 6 interval is not named

- Where: main.tex:366. The printed interval is the pre-registered bootstrap interval of the change (improvement.csv ci_low, ci_high). The text describes only the Wilcoxon test.
- Fix: caption "... over 50 paired seeds, with the change and its 95 % interval above each pair."

### N5 (nit). Table 1 caption says "the same for both variants", but the seed rows differ

- Where: main.tex:200.
- Fix: "Experiment setup of both variants."

### N6 (nit). Figure 3 shows "Baseline", but the caption names only "Phase 1 to 2"

- Where: main.tex:167.
- Fix: "Items collected by CPFA (labelled Baseline) and the team variant (labelled Phase 1 to 2)."

### N7 (nit). Figure 4 is a deck image with a file name in its title and legends inside the axes

- Where: main.tex:254, figures/team_query_cost.png title "Teammate QuadTree.cpp compiled unmodified, g++ -O2, one pinned core".
- paper.md §3.3: no file names shown to the reader. figures.md §2: legend above the axes. Figure 3 also has its legend inside the axes.
- The title says the team's code was compiled and run. Lines 248 and 255 say "the team's own benchmark". Who ran it is not stated on slide 10.
- Fix: crop the second title line if possible. Write "a benchmark of the team's quadtree code" at lines 248 and 255.

### N8 (nit). Two overfull hboxes, not visible

- main.tex:285-292 (Figure 5 TikZ, 1.33 pt wide). Fix: text width of node d 3.1 cm to 3.0 cm.
- main.tex:312, 328 (Table 3 "Reservation" in p{0.17\columnwidth}, 1.29 pt wide). Fix: 0.17 to 0.18\columnwidth.

### N9 (nit). Abstract claim is a little wider than slide 13

- Where: main.tex:55 "Opposite clustered results suggest that map use matters."
- Slide 13: "How the target is chosen and used decides the outcome, not the map alone." Slide 19: the gain may come from skipping pheromone trails.
- Fix: "Opposite clustered results suggest that how the map is used matters, not the map alone."

### N10 (nit). Spelling mix

- "centre" (main.tex:128, 157), "centred" (181). The slides use "center" and "centered".
- Fix: use one spelling, "center" and "centered".

### N11 (nit). Page 5 right column is about 85 % empty

- Last body page, so this is expected for twocolumn. It may change after SF2. Check again after the SF2 fix.

## Summary

| Severity | Count | IDs |
| --- | --- | --- |
| Blocker | 0 | none |
| Should-fix | 6 | SF1 to SF6 |
| Nit | 11 | N1 to N11 |

- Routing: SF1 owner, then product-manager (D-row). SF4 owner. SF2, SF6, N3 to N8, N10 sonnet-writer. SF3, SF5, N1, N2, N9 sonnet-writer after owner sees the wording.
- Status: complete (2026-12-10). Build: latexmk exit 0, 6 pages, XeTeX.
