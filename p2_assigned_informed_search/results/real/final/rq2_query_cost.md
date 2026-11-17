# RQ2: does query cost follow visited area or arena size?

- Author role: data-analyst. Date: 2026-11-17. Post hoc reading of saved outputs. No verdict changes.
- Serves RQ2 (`RQ.md`). G1 stays as judged in `results/real/bench/G1_verdict.json` (80 m only).
- Tags: **[E]** evidence read from a saved file, **[I]** inference.
- Numbers below come from `results/real/bench/bench.csv` rows. Ratios are hand arithmetic on those rows.
- Script: `results/real/final/rq2_numbers.py` writes `rq2_numbers.json`. On any difference, the JSON wins.

## 0. Result

**Quadtree (structure B) query cost follows neither arena size nor visited area. On the benchmark it barely grows with arena size. In real runs it tracks the distance to the target.**

- Arena side 80 m → 320 m: arena area ×16, visited area constant. B median operations per query: 133 → 137 → 141 (+6 %). [E]
- The student grid at equal resolution (`grid_eq`) grows ×16.2 over the same range. [E]
- B memory stays flat (157,456 → 157,968 bytes). Fine grid (structure A) memory grows ×16. [E]
- The +4 operations per side doubling fits one extra tree level (depth 8 at 80 m). [I]
- At a fixed arena, B cost falls when the visited area falls. That axis is confounded with point density. [E for numbers, I for the cause]
- Scope: synthetic input, every query from the nest, arenas 80 to 320 m. Only 80 m is judged (G1). The other arenas are reported, not judged. [E]
- Real runs exist at 10 m only. They speak to visited area, never to arena size. [E]
- In 150 S3 runs the cost does not rise as the map grows (Spearman rank correlation −0.14 to −0.06). It tracks the target distance (0.60 to 0.83). Median 15 to 16 nodes, max 45. [E: `rq2_numbers.json` `s3_in_run`]

```
B median operations per query (rec_period 2 s, synthetic, visited area constant)

 arena side   arena area    B ops   grid_eq ops
   80 m         6,400 m²    133 ▌      582,088 █
  160 m        25,600 m²    137 ▌    2,343,880 ████
  320 m       102,400 m²    141 ▌    9,406,408 ████████████████
                                     (1 block ≈ 582,000)
```

- Caption: Figure 1 sets B cost against arena size. Why: B stays near 133 while the arena grows ×16.
- Source: `results/real/bench/bench.csv`, rows `B` and `grid_eq`, synthetic, rec 2.

## 1. Why, and the data

- Why: G1 judges cost at one arena (80 m). RQ2 asks what the cost grows with. No memo read the benchmark rows against RQ2 before this one.
- Why it matters: the professor asks that the server stays cheap as arenas and swarms grow (`results/real/final/index.html` §5).

| File | What it gives | Kind |
| --- | --- | --- |
| `results/real/bench/bench.csv` | 126 rows: 6 structures × 6 arenas × 3 `rec_period` values (synthetic), plus 3 replay cases at 10 m | benchmark, deterministic counts |
| `results/real/bench/G1_verdict.json` | judged scope, line values, G1 `pass` | verdict file |
| `results/real/mvp3/stage_5_smoke.html` | 3 SMK runs: mean nodes visited per query | report page |
| `runs/S3/*_qmap_*/queries.csv` | `nodes_visited`, `nodes_total`, `points_inserted_total` per map query, 150 runs at 10 m | real runs |

Table 1. Inputs. Why: every number below comes from one of these files.

- Synthetic input: 200 robots, 20 trips, 100 points per trip, fixed generator seed (`prereg/G1_bench.json` `judged_scope`). [E]
- So the visited area does not depend on the arena. The arena contrast holds visited area fixed by design. [E: Table 2 visited cells]

## 2. What was done

1. Read the synthetic rows of `bench.csv` for `flat`, `grid_eq`, A and B.
2. Visited cells = A `cells_touched_pct` / 100 · (side / 0.3125)². This is the G1 file's source column.
3. Compare cost and memory across 80, 160 and 320 m, where visited cells are equal.
4. Compare B cost across the 3 `rec_period` values at one arena.
5. Mark the saturated rows (B median 0) and leave them out.
6. Read the 10 m replay rows, the SMK stage 5 means and the S3 in-run log (script).

## 3. Results and how to read them

### 3.1 Arena size at constant visited area (evidence)

| Reading, rec 2 s | 80 m | 160 m | 320 m | 320 / 80 |
| --- | --- | --- | --- | --- |
| visited cells (A) | 14,523 | 14,523 | 14,523 | 1.00 |
| B ops, median | 133 | 137 | 141 | 1.06 |
| B ops, max | 226 | 230 | 234 | 1.04 |
| `grid_eq` ops, median | 582,088 | 2,343,880 | 9,406,408 | 16.2 |
| A ops, median | 12,321 | 12,321 | 12,321 | 1.00 |
| `flat` ops, median | 200,000 | 200,000 | 200,000 | 1.00 |
| B memory, bytes | 157,456 | 157,712 | 157,968 | 1.003 |
| A memory, bytes | 524,288 | 2,097,152 | 8,388,608 | 16.0 |

Table 2. Cost and memory against arena side. Why: only the arena changes between columns.

Source: `results/real/bench/bench.csv`, synthetic, `rec_period_s` 2. Script keys: `bench.table.rec2`, `bench.arena_contrast_const_visited.rec2`.

- B cost and B memory do not grow with the arena at constant visited area. The arena adds about 4 operations per side doubling. [E]
- `grid_eq` scans every cell, so its cost follows arena area (×16 for side ×4). [E]
- A query cost is also flat. A memory is not: A stores every cell of the arena. [E]
- `flat` cost follows the point count (half of 400,000), not the arena. [E]
- So "flat in arena size" is not unique to B. B is the only structure flat in both cost and memory. [E]
- Same shape at `rec_period` 8 s (108 → 116) and 25 s (84 → 91). [E]
- Margin to G1 line 1: B max 234 against 4,000 at every arena from 80 to 320 m. [E]

### 3.2 Visited area at a fixed arena (evidence, confounded)

| Arena 80 m | rec 2 s | rec 8 s | rec 25 s |
| --- | --- | --- | --- |
| visited cells (A) | 14,523 | 11,287 | 9,420 |
| B ops, median | 133 | 108 | 84 |

Table 3. B cost against visited area at one arena. Why: it is the only benchmark axis that moves visited area.

Source: `bench.csv`, synthetic, arena 80 m. Script key: `bench.visited_contrast_fixed_arena.80`.

- B cost falls as the visited area falls. 160 m and 320 m show the same order. [E]
- The `rec_period` value also changes the point count (400,000, 100,000, 32,000). So area and density move together. [E]
- So Table 3 supports "cost follows visited area" but cannot isolate it. [I]
- `prereg/G1_bench.json` names this axis as replay input. `bench.csv` holds it on synthetic rows. Reported, not judged either way. [E]

### 3.3 Rows left out

- B median 0 at 10 m (all 3 rec values) and 20 m (rec 2 s): every cell is visited and the tree merges to one node. [E]
- A query there finds no available cell at once. So 0 is not a cost measurement (D-036 degenerate rows, site Table 7). [E]

### 3.4 Real runs at 10 m (evidence)

| Reading | random | powerlaw | clustered | Script key |
| --- | --- | --- | --- | --- |
| 10 m replay, B median ops (SMK s1001) | 16 | 15 | 15 | `bench.replay_10m` [E] |
| SMK, mean nodes visited per query | 15.4 | 15.7 | 14.3 | `smk_stage5` [E] |
| S3, rows (`t_s` ≥ 1.0, 50 runs) | 11,594 | 10,140 | 7,374 | `s3_in_run.<d>.primary.n_rows` [E] |
| S3, median `nodes_visited` | 16 | 16 | 15 | `s3_in_run.<d>.primary.nodes_visited_median` [E] |
| S3, max `nodes_visited` | 44 | 45 | 42 | `s3_in_run.<d>.primary.nodes_visited_max` [E] |
| S3, median `nodes_visited` by `nodes_total` tercile (low, mid, high) | 18, 16, 16 | 17, 16, 15 | 15, 15, 15 | `s3_in_run.<d>.primary.terciles_by_nodes_total` [E] |
| S3, Spearman rank correlation with `nodes_total` | −0.14 | −0.14 | −0.06 | `s3_in_run.<d>.primary.spearman_visited_vs_nodes_total` [E] |
| S3, Spearman rank correlation with `dist_m` | 0.83 | 0.81 | 0.60 | `s3_in_run.<d>.primary.spearman_visited_vs_dist_m` [E] |
| S3, reading word | weak link | weak link | cost does not track map size at 10 m | `s3_in_run.<d>.primary.reading` [E] |
| S3 all rows (sensitivity), reading word | does not track | does not track | does not track | `s3_in_run.<d>.all_rows.reading` [E] |

Table 4. In-run cost at 10 m. Why: it checks the benchmark against real query origins and real map growth.

Source: `bench.csv` replay rows, `results/real/mvp3/stage_5_smoke.html`, `runs/S3/*_qmap_*/queries.csv`.

Reading rule, written before the script runs (also in its docstring):

- The arena is fixed at 10 m. So S3 speaks to visited area only.
- Primary subset: rows with `t_s` ≥ 1.0 (key `s3_in_run.<d>.primary`). First-departure rows sit on a near-empty map. All rows: sensitivity only (`all_rows`).
- rho = Spearman rank correlation of `nodes_visited` with `nodes_total`. Also reported: rho with `dist_m`, a second confounder.
- rho ≥ 0.3 and tercile medians rising: "cost tracks map size inside one arena".
- |rho| < 0.1: "cost does not track map size at 10 m".
- Otherwise: "weak link". Simulated time confounds it: the map grows with time.
- No interval and no verdict. Descriptive only.

How to read Table 4:

- In real runs the map grows over 720 s, but cost does not grow with it. rho is −0.14 to −0.06. Tercile medians are flat or fall by 1 to 2. [E]
- "Weak link" for random and powerlaw comes from a small negative rho. It is not a rising cost. [E]
- With first departures kept, all three distributions read "does not track". [E]
- Cost tracks the target distance instead: rho 0.60 to 0.83 with `dist_m`. [E]
- A likely cause: best-first search pops nodes until it reaches the nearest free cell. Fully visited subtrees merge and drop out. So cost follows the distance to free ground, not the visited total. [I]
- So at 10 m the in-run data do not support "cost follows visited area". They show "cost follows the distance to the nearest free cell". [I from the rho values]
- Max 45 nodes in 29,108 primary rows. No row comes near 4,000. [E: `share_rows_over_4000` 0]
- Replay, SMK and S3 agree: 15 to 16 operations per query at 10 m. [E]
- The code also queries away from the nest: on reaching a travel target (`CPFA_controller.cpp:309-312`, comment "First departure and wall reach"). `DESIGN.md:375`: "The query usually runs at the nest". [E]
- `queries.csv` has no robot position. So S3 rows cannot be split by origin. [E]
- The map target is reached on 0.37 % to 0.52 % of rows after first departure (`results/real/S4/root_cause_powerlaw.md` Table 1). So non-nest queries are likely rare. [I]

## 4. Answer to RQ2 and its limits

| Part of RQ2 | Answer | Strength |
| --- | --- | --- |
| Does B cost grow with arena size? | Only by a depth term: +6 % for arena area ×16 | evidence, synthetic, nest origin, reported arenas |
| Does B cost follow visited area? | Not shown. Benchmark: falls with visited area, confounded with point density (Table 3). Real runs at 10 m: no rise as the map grows (Table 4) | evidence, mixed |
| What does B cost follow in real runs? | The target distance (rho 0.60 to 0.83) | evidence at 10 m. Cause: inference |
| Does B memory grow with arena size? | No: +0.3 % for arena area ×16 | evidence |
| Does it hold in real runs? | Cost 15 to 16 per query, max 45, at 10 m. Arena size untested in real runs | evidence at 10 m |

Table 5. RQ2 by part. Why: each part has its own scope.

Limits:

1. Synthetic input only above 10 m. No point data exists for 80 m runs. A replay there needs new runs and a new criteria file (`prereg/G1_bench.json` `change_rule`).
2. Every benchmark query starts at the nest. The nest is the usual origin in the method. Non-nest origins are rare and cannot be separated in the S3 log.
3. Visited area is never varied alone at a fixed point count.
4. Swarm size is not an axis. The synthetic input fixes 200 robots.
5. B has 9,841 nodes at 80 m (157,456 / 16 bytes). A worst-case query could pop more than 4,000. The observed max is 226. So the line 1 margin is empirical, not a bound. [I]

Proposal for `RQ.md` (product-manager writes it, owner decides):

- RQ2 status stays `partly answered` (`rules/docs.md` §9 words). New text: "B cost does not grow with arena size at constant visited area (benchmark, synthetic, nest origin, 80 to 320 m, reported arenas). In real runs at 10 m it does not grow with the map either. It tracks the distance to the target. Real runs above 10 m: none."
- Evidence: this file, `results/real/bench/bench.csv`, `results/real/final/rq2_numbers.json`.
- `answered` would need visited area varied alone, or real runs at a larger arena. Both are new runs with their own criteria file.

## 5. Run

From `submodule_project/p2_assigned_informed_search/`:

```
unset VIRTUAL_ENV; OMP_NUM_THREADS=1 timeout 300 uv run python results/real/final/rq2_numbers.py
```

- Inputs: saved files only. No model, no simulator, no raw-data pass.
- Self-checks: 50 S3 `queries.csv` per distribution, B 80 m equals G1 line 1 (133), visited cells equal across 80 to 320 m, 3 stage 5 rows.
- Ran 2026-11-17 by the main session: exit 0, "selfcheck clear" (`results/real/final/rq2_run_log.txt`). Table 4 is filled from `rq2_numbers.json`.
