# Step 5 review: team report draft

- Target: `submission/paper_team/` (`main.tex`, `main.pdf`, `sources.md`, `figures/`, `make_team_figures.py`).
- Date: 2026-12-10. Reviewer only. No file other than this one was edited.

## Verdict

**ISSUE.** Build, numbers and the forbidden-text checks pass.
One high issue: the baseline CPFA figure (Figure 2) disagrees with every other CPFA number in the report.
Two medium rule violations: semicolons in Table 1, and the float order.
Full list under "Issues".

| Check | Result |
| --- | --- |
| 1 Build | PASS |
| 2 Pages | ISSUE (#1, #3, #4, #6, #7) |
| 3 Numbers | PASS for text numbers. ISSUE for Figure 2 (#1) and Figure 8 (#5) |
| 4 Content | ISSUE, low (#8, #9, #10) |
| 5 Forbidden text | ISSUE (#2 semicolons). Em dash, labels, Phase: PASS |
| 6 Rules | ISSUE (#2, #3, #4, #6, #7, #12) |
| 7 Figure script | PASS |

## 1. Build

- `latexmk -C` then `latexmk -xelatex -interaction=nonstopmode main.tex`: exit 0.
- Pages: 6.
- Undefined references: 0. No `LaTeX Warning` lines in `main.log`.
- Overfull boxes: three. Only one is over 3 pt.

| Log line | Source lines | Width |
| --- | --- | --- |
| 901 | 293 to 294 (Figure 6 TikZ) | 1.33 pt |
| 911 | 317 (Table 2) | 1.29 pt |
| 979 | 410 (Table 4) | **3.28 pt** |

## 2. Pages

- Renders: `/private/tmp/claude-501/-Users-tio-Documents-mscs-utrgv-mscs-utrgv-cs6371-robot/508ceb70-6edd-44b4-88d3-4d39a16beb9b/scratchpad/review/p-1.png` to `p-6.png`.
- No text overlap. No figure-missing box. No overflow outside the margins.
- Figure 2 prints on page 1, before Figure 1 on page 2 (#3).
- Figures 3 and 4 print on page 3. Their sections end on page 2 (#3).
- Table 3 is cited on page 2 and prints on page 5 (#3).
- Figure 5 text is too small to read at print size (#4).
- Table 4: narrow columns, split words ("no differ- ence"), stretched spaces (#6).
- Page 5: about half the page is blank, right column empty (#7).

## 3. Numbers

Every number in the PDF text was checked against `sources.md`.
Variant B and cost values were also checked against the saved files.

| Value in text | File value | Result |
| --- | --- | --- |
| +0.48 %, +11.41 %, −1.14 % | `improvement.csv` 0.480, 11.407, −1.142 | match |
| means 62.50 / 62.80, 71.80 / 70.98, 91.00 / 101.38 | `improvement.csv` | match |
| z 0.43, −0.34, 2.59 | `verdict.json` 0.4258, −0.3389, 2.5878 | match |
| p 0.67, 0.73, 0.0097 | `verdict.json` 0.6702, 0.7347, 0.009658 | match |
| 133, 12,321, 582,088 at 80 m | `bench.csv` B, A, grid_eq, rec 2 s | match |
| 400,000 points | `bench.csv` insert_ops_total, flat/grid/A | match |
| 0 at 10 and 20 m | `bench.csv` B median 0 | match |
| 96 of 100, 133.38 of 138.58 | `S3/root_cause_numbers.json` "S4\|qmap\|clustered" | match (0.9625) |
| Figure 7 intervals [−4.65, +5.75], [−8.55, +7.00], [+3.73, +20.05] | `improvement.csv` ci_low, ci_high | match |
| Team numbers (p, 14/2/34, 0.15 m, 8, 5, 25 %, 60 s, setup) | slides 6, 7, 9 | match (team-provided) |
| GCFA 48 items, 14 × 14 m, 16 robots, 33 %, 14 % | slide 18, ref [3] | match |

- No text number lacks a source. No text number differs from its source.
- Figure 2 prints CPFA means 42.7, 53.5, 53.3. They disagree with the report's CPFA level (#1).
- Figure 8 prints a "4,000 operations limit" line. No text or slide text carries it (#5).

## 4. Content

- Slides 11 and 17 causes are written as likely and untested: PASS (lines 214 to 215, 370, 380).
- 96 of 100 is used, not 97: PASS.
- S5 random-target test appears only as future work: PASS (lines 426 to 427).
- Author line `\todo` is the only TODO: PASS.
- The five approved sentences are present. They are not counted below.
- No team-variant number appears that is not on a slide: PASS.
- Claims not in the deck or script, beyond the approved five: #8, #9, #10.

## 5. Forbidden text

| Item | Result |
| --- | --- |
| Em dash | none |
| Semicolon | **2**, both in Table 1 (#2) |
| S3, S4, S5, D-0xx, "arm", "prereg", file paths in the text | none |
| "Phase 1–2" | in Figure 4 image only. The caption names it as a plot label (#10) |
| In figure images | Figure 5 title shows `QuadTree.cpp`, "g++ -O2", "PDF example" (#4) |

## 6. Rules

- `paper.md` §3.2: blank area on page 5 (#7). References start on a new one-column page: PASS.
- `paper.md` §3.3: internal file name inside Figure 5 (#4). No source line in captions: PASS.
- `figures.md` §3: every caption has at most two sentences. The second starts "Why:": PASS.
- `figures.md` §4: Figure 5 text below 7 pt at print size (#4).
- `figures.md` §2: Figure 5 legend sits inside the axes (#4).
- `latex.md` §8: booktabs, `\midrule` between all rows, no `\hline`, no `|`: PASS for Tables 1 to 4.
- `latex.md` §14: captions below, `\label` after `\caption`: PASS. `figure*`/`table*` with `[t]`, column floats `[H]`: PASS.
- `style.md` §2: several caption first sentences exceed 15 words (#12).
- `style.md` §3: semicolons (#2).

## 7. make_team_figures.py

- Parses: `uv run python -c "import ast; ast.parse(...)"` gives `PARSE_OK`.
- `ast.parse` was used instead of `py_compile`, so no `__pycache__` was written.
- Not run.
- Reads saved files only: `results/real/runs.csv`, `prereg/S4_eval.json`, `results/real/S4/improvement.csv`, `results/real/bench/bench.csv`, `prereg/G1_bench.json`.
- `check_result.usable_rows` also reads saved check results under `runs/`.
- Writes only `paper_team/figures/variant_b_box.png` and `server_cost_arena.png`.
- It checks the drawn change and interval against `improvement.csv` and stops on a mismatch.
- No model load, no raw data pass.

## Issues

Routing classes follow `agents/reviewer.md`: implementation (writer), reasoning (owner or data-analyst).

1. **HIGH, reasoning.** Figure 2 (page 1, `main.tex` lines 78, 100 to 105).
   - The image (slide 4) shows CPFA means 42.7, 53.5, 53.3 (random, power-law, clustered).
   - Figure 4 shows CPFA means of about 64, 70, 91. Table 3 gives 62.50, 71.80, 91.00.
   - The caption says Figure 2 "sets the level that both variants are compared against". That is false for these values.
   - Clustered differs most: 53.3 against 91.00.
   - Fix: ask the owner which setup slide 4 used. Then drop Figure 2, or state its different setup in the owner's words.

2. **MEDIUM, implementation.** Semicolons in Table 1 (page 2, lines 180 and 186).
   - "centred at (0, 0); radius 0.137 ..." and "... the same seeds as CPFA; Variant B: 2001 to 2050".
   - Fix: use a period, or split each into two rows (for example "Seeds, team variant" and "Seeds, Variant B").

3. **MEDIUM, implementation.** Float order and distance (pages 1 to 5).
   - Figure 2 prints before Figure 1. `figure*` Figure 1 defers to the top of page 2.
   - Figures 3, 4 print on page 3. Figure 5 prints on page 4. Their sections are on pages 1 and 2.
   - Table 3 is first cited on page 2 (Section 4) and prints on page 5.
   - Fix: put each `figure*`/`table*` source earlier, before the paragraph whose page it should top.
   - Fix: move the `tab:wilcoxon` source into Section 4. Or make Figure 1 a column figure.

4. **MEDIUM, implementation (figure source is the team's).** Figure 5 (page 4, lines 232 to 237).
   - Printed at `0.55\textwidth`, the four-panel image text is about 3 to 4 pt. `figures.md` §4 needs 7 pt.
   - The image title shows "Teammate QuadTree.cpp compiled unmodified, g++ -O2, one pinned core". That is an internal file name (`paper.md` §3.3).
   - Panel notes "typical run", "clustered run", "PDF example (400k)" overlap the gridlines and the dashed line.
   - The legend sits inside the upper-left axes (`figures.md` §2).
   - Fix: print at `\textwidth`, or crop to one row. Better: ask the owner for a redrawn image without the file name.

5. **LOW-MEDIUM, implementation.** Figure 8 (page 4) draws a "4,000 operations limit" line.
   - The text, caption and slide 16 text never explain it. It is a pre-registered threshold (`prereg/G1_bench.json` `line_1`).
   - It is in the slide 16 image only, as "line 1 limit".
   - Fix: remove the line and its legend entry in `make_team_figures.py` (lines 137, 147 to 148). Or explain it in one owner-approved clause.

6. **LOW, implementation.** Table 4 (page 5, lines 394 to 413).
   - Overfull 3.28 pt. Many underfull lines. Hyphenated "differ- ence", wide word gaps.
   - Fix: make it a `table*` at text width, or shorten the cells ("same", "+0.48 %, p 0.67").

7. **LOW, implementation.** Page 5 is about half blank, right column empty (`paper.md` §3.2).
   - Cause: `\clearpage` before References after a short Section 7.
   - Fix: re-check after #3. Moving floats may fill or remove the gap.

8. **LOW, content.** Line 126: "The server finds the least-visited cell in about O(log n) time."
   - Slide 5 says this. But Figure 5 labels the team code "full traversal", and its examined items grow with N up to about 1,400.
   - The text states the claim flatly next to a figure that shows otherwise.
   - Fix (owner's call): "is designed to find ... in about O(log n)", or keep as is with owner approval.

9. **LOW, content.** Sentences with no deck or script source, outside the approved five.
   - Line 76 and Figure 1 caption: "Both variants in this report change this choice."
   - Line 367: "So we compare only the directions of the results." Slide 13 does not say this. Slide 18 says it for GCFA only.
   - Line 202: "The team variant does not help on clustered food." Slide 9 says "a significant drop". The sentence is weaker than the source.
   - Fix: delete line 367, reword line 202 to "drops significantly". Ask the owner about line 76.

10. **LOW, content.** Wording and labels.
    - Team power-law: Table 3 says "improvement, not significant" (slide 9). Table 4 says "no difference" (slides 13, 18). Pick one.
    - Figure 4 label "Phase 1–2": the caption names it, but the text never says what Phase 1 and Phase 2 are (slide 5 does).
    - "0.137 in the file" (lines 141, 180, 260): the file is not named. Slide 15 says "config file".
    - Figure 7 caption "which changes are resolved": "resolved" is an internal verdict word. Suggest "which changes are clear of zero".

11. **INFO.** `% src:` comments cite slide numbers and file paths, not ledger IDs N1 to N51.
    - Not against the owner's contract. Citing N-IDs would make each number trace to one ledger row.

12. **LOW, implementation.** Caption first sentences over 15 words (`style.md` §2).
    - Figure 4 (about 22), Figure 5 (about 30), Figure 7 (about 21), Table 3 (about 24), Table 4 (about 17).
    - Fix: shorten. For example, move "50 paired seeds per food layout" into the text.
