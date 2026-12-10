# Number ledger for the team report

- Source deck: `../presentation/Robotics-Final Presentation_updated.pptx` (21 slides). Text: `sources/deck_text.md`. Images: `sources/img/`.
- Speaker script: `../presentation/presentation_script.md` (slides 12 to 19). It adds no number that is not on a slide.
- The deck has no speaker notes (all 13 notes files are empty).
- Rule (owner, 2026-12-10): only numbers on a slide enter the report.
- Report sections: 1 problem/goal (slides 2-3), 2 CPFA (4), 3 team method (5-7), 4 team results (8-11), 5 Variant B (12-16), 6 comparison (13, 17-18), 7 conclusion (19-21).
- Check column: "team-provided (slide n)" = no file exists. "ref [k]" = literature number, reference k on slide 21. "match" / "MISMATCH" = compared with the saved file (read 2026-12-10).
- Files: S4 = `results/real/S4/improvement.csv` and `results/real/S4/verdict.json`. Bench = `results/real/bench/bench.csv`. Frozen = `prereg/params_qmap_frozen.json`. S3 = `results/real/S3/root_cause_numbers.json`.

## 1. Ledger

| ID | Number as written | What it is | Sec | Slide | Check |
| --- | --- | --- | --- | --- | --- |
| N1 | about O(log n) | team query cost of the quadtree | 3 | 5 | team-provided (slide 5) |
| N2 | once per second | team robot logging period | 3 | 6, 12 | team-provided (slide 6) |
| N3 | 0.15 m | team skip distance for a logged point | 3 | 6, 12 | team-provided (slide 6) |
| N4 | 10 x 10 m | arena size, both variants | 3 | 6, 7, 12 | team-provided (slide 7) |
| N5 | 8 points | team cell split threshold | 3 | 6, 12 | team-provided (slide 6) |
| N6 | 5 levels | team quadtree depth | 3 | 6, 12 | team-provided (slide 6) |
| N7 | 25 % | team rate of guided search (no pheromone, no site) | 3 | 6, 12 | team-provided (slide 6) |
| N8 | 60 s | team reservation time | 3 | 6, 12 | team-provided (slide 6) |
| N9 | 24 robots, 4 groups of 6 | robot count | 3 | 7, 12 | team-provided (slide 7) |
| N10 | (0, 0); radius 0.137 in the file, scaled to 0.25 m by the code | nest position and radius | 3 | 7, 12, 13, 15, 18 | team-provided (slide 7) |
| N11 | 256 items, 0.05 m radius | resources | 3 | 7, 12 | team-provided (slide 7) |
| N12 | 12 minutes (720 s), 32 steps per second | simulated time | 3 | 7, 12 | team-provided (slide 7) |
| N13 | seeds 1 to 50 | team seeds, same for both algorithms | 3 | 7, 13 | team-provided (slide 7) |
| N14 | 4 clusters of 8 x 8 items | clustered food layout | 3 | 7 | team-provided (slide 7) |
| N15 | p = 0.86 | team vs CPFA, random | 4 | 9, 13, 18 | team-provided (slide 9) |
| N16 | p = 0.071 | team vs CPFA, power-law | 4 | 9, 13, 18 | team-provided (slide 9) |
| N17 | p = 0.0028 | team vs CPFA, clustered | 4 | 9, 13, 18 | team-provided (slide 9) |
| N18 | won 14 seeds, tied 2, lost 34 | team clustered seed record | 4 | 9 | team-provided (slide 9) |
| N19 | all 256 items in 4 tight clusters | clustered food, reason text | 4 | 11 | team-provided (slide 11), repeats N11, N14 |
| N20 | 50 paired seeds | Variant B pair count | 5 | 12, 13, 14 | match: S4 `n_pairs` = 50 |
| N21 | 50 % (no site fidelity, before pheromones) | Variant B map-use rate | 5 | 12 | match: Frozen `QMap` = 0.5 |
| N22 | 5 levels (0.3125 m) | Variant B cell depth and side | 5 | 12 | match for 0.3125 m: Bench `region_side_m` = 0.3125 for arms A and B. The "5 levels" is not in the four files |
| N23 | at most 100 points per trip | Variant B logging cap | 5 | 12 | not in the four files. DESIGN.md line 509 has "100 points per trip" for the synthetic bench input only. Left unchecked |
| N24 | cells within 1.0 m, 60 s | Variant B reservation radius and time | 5 | 12 | 60 s: match, Frozen `TRes` = 60. 1.0 m: not in Frozen. DESIGN.md line 581 has `r_res` = 1.0 m (match, outside the four named files) |
| N25 | seeds 2001 to 2050 | Variant B seeds | 6 | 13 | match: S4 `verdict.json` seeds 2001 to 2050 |
| N26 | +0.48 %, p = 0.67 | Variant B random | 5 | 13, 15, 18 | match: S4 improvement 0.48, wilcoxon_p 0.6702 |
| N27 | -1.14 %, p = 0.73 | Variant B power-law | 5 | 13, 15, 18 | match: S4 improvement -1.142, wilcoxon_p 0.7347 |
| N28 | +11.41 %, p = 0.0097 | Variant B clustered | 5 | 13, 15, 18 | match: S4 improvement 11.4066, wilcoxon_p 0.009658 |
| N29 | 95 % interval above each pair | interval shown in the figure | 5 | 14 | values are in the image only. Not a slide-text number. Not carried unless read from the figure |
| N30 | CPFA 62.50, Variant B 62.80 | mean food, random | 5 | 15 | match: S4 mean_control 62.5, mean_treatment 62.8 |
| N31 | CPFA 71.80, Variant B 70.98 | mean food, power-law | 5 | 15 | match: S4 71.8, 70.98 |
| N32 | CPFA 91.00, Variant B 101.38 | mean food, clustered | 5 | 15 | match: S4 91.0, 101.38 |
| N33 | z = 0.43 | Wilcoxon z, random | 5 | 15 | match: verdict.json wilcoxon_z 0.42585 |
| N34 | z = -0.34 | Wilcoxon z, power-law | 5 | 15 | match: wilcoxon_z -0.33889 |
| N35 | z = 2.59 | Wilcoxon z, clustered | 5 | 15 | match: wilcoxon_z 2.58783 |
| N36 | alpha = 0.05, critical |z| = 1.96 | test setting | 5 | 15 | team-provided (slide 15). Test setting, no file value |
| N37 | 80 m, 133 operations per query | quadtree cost at 80 m | 5 | 16 | match: Bench arm B, arena 80, rec 2 s, `ops_per_query_median` 133 |
| N38 | 12,321 operations per query | fine grid at 80 m | 5 | 16 | match: Bench arm A, arena 80, rec 2 s, 12321 |
| N39 | 582,088 operations per query | same-size grid at 80 m | 5 | 16 | match: Bench arm grid_eq, arena 80, rec 2 s, 582088 |
| N40 | 400,000 points (synthetic) | bench input size | 5 | 16 | match: Bench `insert_ops_total` 400000 for flat, grid, A at rec 2 s. Arm B shows 2062254 at 80 m, so "400,000 points" is the input and not B's insert count |
| N41 | at 10 and 20 m the quadtree answers with 0 | bench at small arenas | 5 | 16 | match: Bench arm B, arenas 10 and 20, rec 2 s, median 0 |
| N42 | 96 of 100 map trips start searching before the target (report value, Variant B setting) | Variant B switch share | 6 | 17 | match: S3 file `trip_table` "S4\|qmap\|clustered": `n_switch_on_travel_mean` 133.38 over `n_queries_mean` 138.58 = 0.9625, rounds to 96 of 100. The slide shows 97 (N43), taken from the other nest setting. The report uses 96 (owner, 2026-12-10) |
| N43 | 133.38 of 138.58 map trips per run | the counts behind N42 | 6 | 17 | match: `results/real/S3/root_cause_numbers.json` `trip_table` "S4\|qmap\|clustered", 133.38 and 138.58. Slide value 166.24 of 171.48 (`trip_table` "S3\|qmap\|clustered", also a match) is not used |
| N44 | checked every 5 s | CPFA rule that lets the robot start searching | 6 | 17 | team-provided (slide 17). CPFA rule, no file value |
| N45 | nest 0.25 in the file (slide 17 counts, S3 setting) | nest setting of the slide's 97 of 100 | 6 | 17 | team-provided (slide 17). Not used: the report takes the Variant B setting's own count (N42) |
| N46 | time to collect all 48 items | GCFA metric | 6 | 18 | ref [3] |
| N47 | 14 x 14 m, 16 robots | GCFA setup | 6 | 18 | ref [3] |
| N48 | 33 % less time (random), 14 % less time (power-law) | GCFA results | 6 | 18 | ref [3] |
| N49 | p < 0.001 (asterisks) | GCFA significance mark | 6 | 18 | ref [3] |
| N50 | 20 to 80 m | larger arenas named as future work | 7 | 19 | team-provided (slide 19). Bench holds arenas 10 to 320 m, so 20 to 80 m is covered by the bench file |
| N51 | 50 seeds per distribution | team and Variant B seed count | 3 | 7 | team-provided (slide 7) |

## 2. Counts

| Kind | IDs | Count |
| --- | --- | --- |
| team-provided (no file) | N1 to N19, N36, N44, N45, N50, N51 | 24 |
| file-checked, match | N20, N21, N25 to N28, N30 to N35, N37 to N43 | 19 |
| file-checked, partly or not found in the four files | N22 (0.3125 m match, "5 levels" not found), N23 (not found), N24 (60 s match, 1.0 m only in DESIGN.md) | 3 |
| literature | N46 to N49 | 4 |
| figure-only, not carried | N29 | 1 |
| Total | N1 to N51 | 51 |

- MISMATCH: none. Every checked value agrees with its file.
- Not found in the four named files: "5 levels" (N22), "100 points per trip" (N23), "1.0 m" (N24).
- Frozen holds `RHalo` 0.6 and `SwitchWithin` 1000. No slide shows them. They are not carried.
- N42 note: the 133.38 and 138.58 come from the S3 file `trip_table` key "S4|qmap|clustered". The slide's 166.24 and 171.48 are not used.

## 3. Slide content to carry, per section

### 1 Problem and goal (slides 2-3)

- Slide 2: the brief "Informed Search for Foraging Robot Swarms". The server needs a cheap store of visited places. Pheromones pull robots back to known clusters.
- Slide 3: goal in one sentence: store visited locations so the server finds an unvisited region fast.
- Slide 3 has an image (`sources/img/slide3_image1.png`). Check whether it is a figure to reuse.

### 2 CPFA (slide 4)

- Slide 4 is the image `sources/img/slide4_image2.png` titled "Original CPFA". Reuse as the CPFA figure.
- Reference [2] (Hecker and Moses) for CPFA. Reference [5] for ARGoS.

### 3 Team method (slides 5-7)

- Slide 5: informed search idea. Phase 1 (record fewer points, adaptive quadtree, fast query). Phase 2 (smarter search, reservations, balance with pheromones). Reference [4] for the quadtree.
- Slide 6: the modified algorithm, with N2 to N8.
- Slide 7: setup (N4, N9 to N14, N51). CPFA parameters not re-tuned.

### 4 Team results (slides 8-11)

- Slide 8: figure `sources/img/slide8_image3.png`, collection performance. No numbers on it. Reuse.
- Slide 9: Wilcoxon results N15 to N18. Reference [6].
- Slide 10: figure `sources/img/slide10_image4.png`, query cost. No numbers on it. Reuse.
- Slide 11: why clustered got worse. The deck says "no definitive answer". Keep it a hypothesis.

### 5 Variant B (slides 12-16)

- Slide 12: flow of one trip (5 steps) and the design table (Variant B column, N21 to N24). Table rows: target, map use, cell split, logging, reservation, travel.
- Slide 13 Variant B column: N26 to N28 (carried in section 6 as the comparison table, as slide 13 is placed there).
- Slide 14: figure of Variant B collection performance. Our script `paper_report/make_figures.py` makes it. Also `sources/img/slide14_image5.png` is the deck copy.
- Slide 15: hypothesis, test, table (N30 to N36), takeaway. Gain only on clustered.
- Slide 16: server cost at larger arenas. Our script `paper_report/make_figures.py` makes it. Deck copy `sources/img/slide16_image6.png`. Carry N37 to N41 and the "synthetic, not robot runs" caveat.

### 6 Comparison (slides 13, 17-18)

- Slide 13: table team vs Variant B (N15 to N17, N26 to N28). Two cautions: several settings differ, and seeds differ (1 to 50 vs 2001 to 2050).
- Slide 17: why the clustered results differ. Team variant walks to far empty ground. Variant B mostly points a direction (N42 to N44). The report uses 96 of 100 (N42), not the slide's 97. Next step: random-target control. Mark the explanation as inference.
- Slide 18: GCFA comparison, direction only (N46 to N49, reference [3]).

### 7 Conclusion (slides 19-21)

- Slide 19: limits (no re-tune, only 10 x 10 m, Variant B gain not shown to come from the map, several settings change at once). Future work (genetic algorithm re-tune, larger arenas N50, random-target test). One or two lines only.
- Slide 20: three conclusion lines. Keep the team wording: cheap and practical, matched or slightly beat on random and power-law, significantly hurt clustered, balance with pheromones.
- Slide 21: references [1] to [7].

## 4. Images

| File | Slide | Use |
| --- | --- | --- |
| `sources/img/slide3_image1.png` | 3 | check content, may be a figure for section 1 |
| `sources/img/slide4_image2.png` | 4 | figure, original CPFA |
| `sources/img/slide8_image3.png` | 8 | figure, team collection performance (no numbers) |
| `sources/img/slide10_image4.png` | 10 | figure, team query cost (no numbers) |
| `sources/img/slide14_image5.png` | 14 | deck copy. Redraw with `paper_report/make_figures.py` |
| `sources/img/slide16_image6.png` | 16 | deck copy. Redraw with `paper_report/make_figures.py` |

## 5. Open points

- Settled (owner, 2026-12-10): slide 12 in section 5, slide 13 in section 6, slide 3 photo not used, slide 17 uses 96 of 100.
- Still open: N20 to N24 and N40 have gaps, see the Check column.

## Owner decisions after Step 1 (2026-12-10)

- Figures: only figures tied to the report's results. Slide 3 photo is not used.
- Placement: slide 12 in section 5, slide 13 in section 6, slides 11 and 17 causes marked as inference.
- Slide 17 "97 of 100": the report uses the Variant B setting's own value, 96 of 100 (133.38 of 138.58 map trips switch to search before the target, clustered). Source: `results/real/S3/root_cause_numbers.json` `trip_table` "S4|qmap|clustered". The slide's 97 comes from the other nest setting (`trip_table` "S3|qmap|clustered", 166.24 of 171.48).
- Deck and script live in `submission/presentation/` (owner moved them).
