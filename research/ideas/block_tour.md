# Idea T6: block tour (`block_tour`)

- Status: phase 1 (pre-registration written). No run has read this idea yet.
- Pre-registration: `prereg/idea_block_tour.json`. It holds the rule. This file explains it.
- Decisions: D-022 (exploration protocol), D-029 (one S2 factorial batch, T6 only if ready), D-033 (`configs.csv`).
- Scope: exploration on tuning seeds 1001 to 1010. No win is claimed from it (D-022).
- Entry: the code is not built on 2026-11-16. `BlockTour` non-zero throws (`src/source/InformedSearch/informed_params.h` line 59).
- So T6 enters S2 only if it is ready at the cut-off, the `prereg/S2_tuning.json` commit (D-029).
- Record mismatch: `research/applied_vs_not.md` §4.1 says P7 does not enter S2. D-029 is later and admits it if ready. This file follows D-029.

## 1. Result first

| Distribution | Sign | One-line reason |
| --- | --- | --- |
| Random | + | Four adjacent fresh cells per trip, less overlap |
| Powerlaw | + | Small groups next to the target cell are less often missed |
| Clustered | − | The tour holds robots in empty ground and closes 4 cells per trip |

- Contrast: the T6 config against its matched factorial config. One pair per seed.
- Shared levels: `search_mode` = `walk`, `r_halo` = 0, `q_map` = 0, `t_res` = 60 s. Only `block_tour` differs.
- Decision: 95 % paired bootstrap interval of the mean difference in `collected`, per distribution.
- Random and Powerlaw lead the idea reading. Clustered is the expected cost.
- Every reading closes the exploration. No extra runs follow.

## 2. Mechanism

```
Figure 1. One map trip, single-cell target vs block tour (assumed form, cell 0.3125 m)

 block_tour = 0                          block_tour = 1

     +-----+                                  +-----+-----+
     |  T  |   drive to T,                    |  4  <  3  |   drive to 1, then
     +-----+   then vendor walk               |  v  |  ^  |   1 > 2 > 3 > 4 (fixed order),
               (wanders out)                  |  1  >  2  |   then vendor walk
                                              +-----+-----+
 one cell targeted                        one 2 x 2 block, 0.625 m side
 walk points fall where the walk goes     tour points fall on the 4 block cells first
```

- Caption: Figure 1 compares one map trip with a single-cell target and with a block tour. Why: the tour trades the first seconds of a wandering walk for an ordered sweep of 4 adjacent cells.
- T = target cell. 1 to 4 = tour order, counter-clockwise as in the Grid-Based Complete Foraging Algorithm (GCFA) (inference).
- Both arms log a visit point every `rec_period` (2 s). The tour changes where points fall, not how many (inference).

Steps (assumed form, `prereg/idea_block_tour.json` items A1 to A7, all inference):

1. The server answers a 2 × 2 block of minimum cells, not one cell (A1, A2).
2. The robot drives to the first cell, as for any map target (T1).
3. It visits the 4 cell centres in a fixed order (A3).
4. On the legs it is in search state. Pickup is active. No walk runs inside the tour (A4).
5. Why: the vendor walk ends only on a find or a give-up. A walk at cell 1 would never reach cell 2.
6. It logs visit points every `rec_period` during the legs (A5).
7. After the 4th cell, the config's `search_mode` runs (`walk` in T6) until a find or the vendor give-up (A6).
8. A find ends the tour. Vendor `RETURNING` follows (A7).

Sizes:

- Cell side 0.3125 m (`DESIGN.md` Table 6). Block side 2 × 0.3125 = 0.625 m.
- Tour path between centres: 3 legs × 0.3125 m = 0.94 m.
- At 0.16 m/s that is about 6 s (inference).
- `r_res` 1.0 m around the first cell covers the whole block. At `r_res` 0.5 m it may not (inference).

The form is open. `DESIGN.md` §3.6 says only "2 × 2 minimum cells per trip, fixed order, needs a block query". Items A1 to A7 are the architect's to fix. Phase 2 marks each as held or not held.

## 3. Why it may help or hurt

| Distribution | Help path | Hurt path |
| --- | --- | --- |
| Random | Ordered sweep of fresh ground. Less overlap than the walk in the first seconds | Tour time near a nearest-first target close to the nest adds crowding (inference) |
| Powerlaw | Every cell of the block is checked, so a small group beside the target is found. One find pays again through site fidelity and pheromone | Most blocks hold no group. Then the tour only costs travel time (inference) |
| Clustered | A tour that touches a cluster edge checks the 4 cells around it | Targets are unvisited cells, mostly between clusters. The tour holds the robot there. Its visit points close the 4 cells around the target, so later targets move further out (inference) |

Limits that shape the size:

- Route: T6 changes only map trips. At `q_map` = 0 the map fires only when the pheromone list is empty (R3).
- So T6 may barely run. The pre-registration has a `not_exercised` line for this, from S1 noise.
- Size: the tour adds about 6 s of ordered path. The walk covers similar ground in that time. Expected size is small (inference).
- One pair per seed. The interval is wider than the halo interval, which averages 12 pairs per seed.

## 4. Link to the Grid-Based Complete Foraging Algorithm (GCFA)

Table 1. What T6 keeps from Grid-Based Complete Foraging Algorithm (GCFA) Algorithm 1 [S-LP-1]

| Part | GCFA Algorithm 1 | T6 (assumed form) | Kept? |
| --- | --- | --- | --- |
| Block size | 3 × 3 cells of an n × n grid | 2 × 2 minimum cells, 0.3125 m each | changed (smaller) |
| Block choice | minimum summed visit count | nearest available block (A1, A2) | changed |
| Point in cell | a random point in each cell | the cell centre (inference) | changed |
| Order | counter-clockwise | one fixed order (A3) | kept |
| Search per cell | spiral in each cell | none inside the tour, pickup active on the legs (A4) | changed |
| After the block | correlated random walk until find or give-up | config `search_mode`, `walk` in T6 (A6) | kept |
| Branch | uninformed walk only | map branch, `q_map` = 0 in T6 | kept (same trigger) |

- GCFA gains: Random 33 % less time, Powerlaw 14 %, Clustered "no difference" (PDF p. 5) [S-LP-1].
- GCFA last 10 % on Clustered: 680.7 s vs 593.5 s for the central-place foraging algorithm (CPFA), Table III [S-LP-1].
- Stated cause: "Cells near resource clusters accumulate high visit counts, reducing their likelihood of being selected" (PDF p. 7) [S-LP-1].
- GCFA measured time to collect all. Our score is a 12-minute count with respawn on (D-007). The gain regime may not occur here (inference).
- Our earlier ranking put the block tour at rank 4 of 10 (`research/lu_papers_p2.md` §3).
- Adaptive Multiple Distributed Bidirectional Spiral Path Planning (MDBSA), Centralized version, collected about 25 % fewer than the distributed deterministic spiral algorithm (DDSA) at 64 regions (p. 229) [S-LP-3].
- It blames collisions near the centre (p. 231), not target size. So it does not argue against small blocks by itself (inference).

## 5. Risks

| ID | Risk | What shows it |
| --- | --- | --- |
| B1 | Code not ready at the cut-off | K0. The idea is skipped and recorded. It stays future work P7 |
| B2 | Form differs from A1 to A7 | Phase 2 marks each item. Words carry `form_differs` if A4 or A6 does not hold |
| B3 | Not exercised. At `q_map` = 0 the map rarely fires | `not_exercised` line, `share_map`, `n_block_tour` (needs field) |
| B4 | Per-query columns change meaning. One tour may write 4 targets | `needs_fields` item 4. Labels `per_query_unit_differs`, `proxy_unverified` |
| B5 | One pair per seed. Small effects read unresolved | stated beside the table. δ_d printed as a scale |
| B6 | Clustered visited-cell failure, as in GCFA (R14) | `near_pickup_target_share` lower in T6, late segment |
| B7 | Nest crowding from tours near the nest | `collision_s`, early segment |
| B8 | T6 is the S2 pick. Its reading is then on the same 10 seeds | report-only. The pick rule (DESIGN §6.3) is unchanged |

## 6. Phase 2 analysis plan

Inputs: `results/real/runs.csv` (set S2), `runs/S2/configs.csv` (D-033), `runs/S2/<runid>/points.csv` (checks only), `results/real/S1/headroom.json` (σ_d).
Script: `tools/ideas/analyze_block_tour.py`, numpy only, saved outputs only.
The analysis agent writes it. The main session runs it with `OMP_NUM_THREADS=1 timeout 300 uv run python`.
Output folder: `results/real/ideas/block_tour/`.

```
Figure 2. Phase 2 steps

 configs.csv ─> 0 entry gate ─> 1 filter ─> 2 checks ─> 3 exercise ─> 4 d_s ─> 5 bootstrap ─> 6 verdict
                    │ fails                                                         │
                    v                                             7 report-only, specificity
               K0: skipped, recorded                              8 diagnostics ─> 9 output
```

- Caption: Figure 2 shows the order of the phase 2 steps. Why: the entry gate and checks run before any number, so a skipped or broken T6 arm gives no verdict.

0. Entry gate. Read `configs.csv`. One row with `block_tour` = 1 at `walk`, 0, 0, 60. None: K0, write the skip line, stop.
   - Row at other levels: match the factorial config with the same four levels. Label every word `levels_differ`.
1. Filter `runs.csv` to `set` = S2. Join `configs.csv` on `arm`. Keep the T6 arm, the matched control and `cpfa`. Find both arms by levels, never by NN.
2. Checks.
   - Every run has `schema_version` = 2, `mock` = 0, seed in 1001 to 1010.
   - Each (arm, distribution, seed) appears once with `complete` = 1.
   - `layout_sha` is equal between T6 and control per (distribution, seed). Flag any mismatch (R9).
   - After step 3: T6 and control identical on every pair where the T6 run made a map query. Invalid switch, root-cause memo.
   - Mark items A1 to A7 as held or not held, from `DESIGN.md` or the T6 D-row.
3. Exercise. Per distribution, mean `n_map_reached` over the 10 T6 runs against δ_d. Below: `not_exercised`.
4. Per seed: d_s = `collected`(T6) − `collected`(control). Fewer than 8 valid pairs: `incomplete`.
5. Bootstrap with `numpy.random.default_rng(20261112)` (the S1 value). Use 10,000 resamples of the seed index, in the pre-registered order.
6. Give the verdict per distribution by the sign rule. Then give the idea reading. Print pct and δ_d beside it.
7. Report-only contrasts.
   - T6 minus `cpfa`, beside δ_d. No verdict.
   - Specificity: Random minus Clustered, Powerlaw minus Clustered. Resample each distribution independently.
8. Diagnostics, same pairing and bootstrap.
   - `share_map`, `n_queries`, `targets_reached_share`. Label `per_query_unit_differs` until `needs_fields` item 4 is answered.
   - `search_s` / `travel_s` per arm, ratio of sums.
   - `points_inserted`, `near_pickup_target_share` (usable pairs printed), `collision_s`.
   - Segments: early = `collected_4min`, mid = `collected_8min` − `collected_4min`, late = `collected` − `collected_8min`.
   - `nodes_total_end`, `leaves_total_end`.
   - Engagement: sum of `n_block_tour` per distribution. Missing column: label `engagement_unverified`.
9. Output.
   - Write `contrasts.csv`, `verdict.json` and `fig_block_tour_forest.png`, with the prereg and script sha256.
   - Check kill conditions K0 to K4.
   - Append "Phase 2 results" to this file. Order: conclusion, data, steps, table, reading per case.

## Sources

Reused rows, copied from `research/lu_papers_p2.md` Sources.

[S-LP-1] A Visitation Grid for Complete Coverage Foraging in Robot Swarms | https://arxiv.org/pdf/2605.21947 | published: 2026-05-21, arXiv v1 | accessed: 2026-11-16 | type: paper | note: PDF pages 2 to 8 read as page images. Section text also via a fetch summary of https://arxiv.org/html/2605.21947
[S-LP-3] Adaptive Multiple Distributed Bidirectional Spiral Path Planning for Foraging Robot Swarms | https://par.nsf.gov/servlets/purl/10591790 | published: 2023, CRV 2023 pp. 225 to 232 | accessed: 2026-11-16 | type: paper | note: ScholarWorks accepted manuscript, all 9 PDF pages read as page images

## open_questions:

- T6 form items A1 to A7 are not fixed in `DESIGN.md` §3.6. The architect fixes them with the code.
- How a tour writes `queries.csv` rows (`prereg/idea_block_tour.json` `needs_fields` item 4).
