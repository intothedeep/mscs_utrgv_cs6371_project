# Informed search for central-place foraging swarms: Design

- Author: system-architect, 2026-11-12. Status: draft. Fable picks each option and logs it in `DECISIONS.md`.
- Task: `../docs/Autonomous_Mobile_Robot_Programming_Final Project 2.pdf` (cited as [TASK]).
- Code facts: `research/baseline_code_map.md` (cited as `BCM §n`, or file:line with the short names `ctrl.cpp`, `lf.cpp`, `base.cpp`).
- Literature: `research/informed_search_survey.md` (source IDs `S-IS-n`).
- Measured facts: "main session smoke, 2026-11-12" (baseline build in `p2_assigned_informed_search/build_baseline/`, one run, seed 1).
- Pattern reused: `../01_pheromone/` tools (schema, mock runs, check, sweep, analyze, report). Its controller is not reused.
- Words used below:
  - "Baseline" = the professor's central-place foraging algorithm (CPFA) code at commit `9480f2e`, unchanged.
  - "Student grid" = the Grid-Based Complete Foraging Algorithm (GCFA) visitation grid [S-IS-2].
  - "Experiment file" = the ARGoS Extensible Markup Language (XML) configuration file of one run.
  - "Map" = the server's visited-location structure (new).
  - "Map target" = a search location the map gives a robot.
    - As built at v6 (D-070, D-071): the map target sets a heading, not a destination.
    - Why: `SwitchWithin` 1000 runs the vendor switch test on the whole out-leg (D-067, D-068).
    - S3 `map_reached_share` is 0.0026 to 0.0071 per distribution (`results/real/S3/root_cause_numbers.json` `trip_table.S3|qmap|*`).
  - "Available" = a region not visited within `T_stale` seconds and not reserved (§3.1).

## 0. Mission block

Quoted from `PLAN.md` "Mission block" (2026-11-16, `rules/docs.md` §0.1). `PLAN.md` is the truth if the two differ (M1 review N9, `results/reviews/M1_recover_architect.md` §5).

> - Mission: Find ground no robot has searched, so the swarm collects more in 12 minutes. Keep server cost small as swarms and arenas grow. (Fable, owner-delegated, 2026-11-12, D-003)
> - Vision: One page shows 3-distribution box plots with % improvement over original CPFA and its interval. A query-cost vs arena-size chart sits beside the student grid. Each failure has a cause. (Fable, owner-delegated, 2026-11-12, D-004)
> - Constraints:
>   - Local runs: one core, `timeout`, sequential, main session only (D-002). Agents never build, run or commit.
>   - Vendor code `vendor/Collision_Free_CPFA/` at `9480f2e` is never edited (D-001).
>   - Switch off (`InformedSearch="0"`) gives runs identical to the vendor build (DESIGN §4.3).
>   - Criteria are pre-registered before the run. They never change after a run (`rules/measurement.md` §1).
> - G1: By 2026-11-21, benchmark verdict. Measure: at 80 m and 400,000 points, option B median operations per query ≤ 1 % of a flat-list scan, and below the student grid at the same resolution. Memory line per DESIGN §5.2. (Fable, owner-delegated, 2026-11-12, D-005)
> - G2: By 2026-11-27, 300 evaluation runs done. Measure: runs passing checks out of 300, plus a per-distribution improvement table. (Fable, owner-delegated, 2026-11-12, D-005)
> - G3: By 2026-11-27, a committed `verdict.json`, plus a root-cause memo for each distribution with no confirmed improvement. (Fable, owner-delegated, 2026-11-12, D-005)
> - Goals (question-type): [RQ.md](./RQ.md): 3 open (D-005)
> - S1 → G1, G2, G3: option B, region quadtree with availability summaries and reservation. Option A (fine grid) stays as fallback behind the same interface (picked: B of A/B/C, Fable owner-delegated 2026-11-12, D-010). Listed alternatives: A, C.
> - M1 to M5 with exits and counters: see `PLAN.md` (counters change at each gate, so they are not copied here).

Table 0. Traceability of the strategy options (§3) to the goals

| Option | G1 (cost) | G2 (300 runs) | G3 (verdict) |
| --- | --- | --- | --- |
| A: fine uniform grid | weak at large arenas (memory grows with area) | yes | yes |
| B: region quadtree (recommended) | yes | yes | yes |
| C: online disk clusters plus yield scoring | yes, but no completeness bound | yes, highest risk | yes |

## 1. Problem and design in one picture

```
Figure 1. Where the method acts in one robot trip

 nest ──(1) DEPARTING──> target ──(2) SEARCHING──> food? ──(3) RETURNING──> nest
  ^                                    |  log visited points                 |
  |                                    |  (robot buffer, max 100)            |
  |                                    v                                     |
  |                        give up ─────────────────────────────────────────>|
  |                                                                          v
  |   (4) at nest: upload buffer ──> [ server map ] <── insert O(depth)       |
  |                                        |                                  |
  |   decision order:  site fidelity? ── pheromone? ── MAP TARGET (new)       |
  |                                        |   nearest available region,      |
  |                                        |   then reserve it                |
  +────────────────────────────────────────+   (baseline: random wall point)  |
```

- Caption: Figure 1 shows one trip and the two new server calls (insert at upload, query at target choice). Why: the baseline sends uninformed robots toward a random wall point, so they re-search the same space.
- As built at v6 (D-070, D-071): step (1) rarely reaches "target". Most map trips switch to search on the way (§3.1 step 5 note).
- Baseline facts that shape the design:
  1. The random location is a wall point, not a uniform point (BCM §1.3, `ctrl.cpp:578-605`).
  2. The random branch runs only when the pheromone list is empty (BCM §1.3, `ctrl.cpp:526-544`, `ctrl.cpp:778`).
  3. An uninformed departing robot switches to search after about 1 to 2 m (BCM §1.4). So a new target alone is never reached.
  4. Every pickup respawns one resource at a uniform point (BCM §4.6). So "visited" decays over time.
  5. Food is sensed only in `SEARCHING`, every 0.5 s, radius 0.13 m (BCM §3.3).
- Smoke numbers (main session smoke, 2026-11-12): 245 collected in 720 s. Wall time 5.67 s per run. Effective nest radius 0.911 m.
- So 24 robots made about 245 deliveries: about 10 trips per robot, about 70 s per trip (inference).

## 2. Fidelity decisions

Each item lists options and one recommendation. Fable picks and logs a D-row.

- Ranking rule: the professor ranks teams by absolute score against the "original CPFA" [TASK p. 3].
- So the primary setting is the plain reading of the shipped code: what other teams most likely run.
- Stricter readings become pre-registered sensitivity sets, run in full. Runs are cheap: about 6 s each.

### F1. Nest radius 0.25 m

The code scales the experiment-file value by `sqrt(log2(10))` = 1.82 (`lf.cpp:104-111`). The same effective radius drives the nest test (`ctrl.cpp:178-181`) and the food exclusion zone (`lf.cpp:546-549`).

Table 1. Nest radius options

| Option | File `NestRadius` | Effective radius | Drop-off accept radius | Draws per drop (inference) | Change to baseline code |
| --- | --- | --- | --- | --- | --- |
| F1-a | 0.25 | 0.456 m (printed by `lf.cpp:112`) | 0.178 m | about 50 | none |
| F1-b | 0.137 | 0.25 m | 0.075 m | about 5,000 | none |
| F1-c | 0.25, scaling removed | 0.25 m | 0.075 m | about 5,000 | patch `lf.cpp:110` in both arms |

- Draws per drop (inference): the drop point is Gaussian with a +0.5 m mean offset per axis (BCM §4.3).
  - F1-a: standard deviation 0.38 m, offset 0.707 m. Accept probability ≈ 0.02. About 50 draws.
  - F1-b: standard deviation 0.21 m, offset 0.707 m. Accept probability ≈ 2e-4. About 5,000 draws.
  - The loop costs processor time only. Simulated time does not change. 245 drops × 5,000 ≈ 1.2 M draws: small.
- **Recommendation: F1-a primary, F1-b as a full sensitivity set.**
  - Why F1-a: it is the knob the course file exposes. It needs no code change. Other teams most likely edit that value.
  - Why F1-b too: it is the literal 0.25 m geometry. It costs 300 more runs (about 30 min).
  - F1-c is dropped: it patches baseline code. F1-b gives the same geometry without a patch.
  - The report prints both the file value and the effective radius for each set.
- Optional owner action: ask the professor which reading he grades. The answer can swap primary and sensitivity before evaluation, never after.

### F2. Resource respawn on pickup

Table 2. Respawn options

| Option | What | Code change | Effect |
| --- | --- | --- | --- |
| F2-a | Keep respawn in both arms | none | 256 items always. Clustered and Powerlaw drift toward Random (BCM §4.6) |
| F2-b | No respawn in both arms | guard `ctrl.cpp:631-639` with a flag | Fixed 256. Closer to the papers' "collect all" setting [S-IS-2] |

- **Recommendation: F2-a.**
- Why: it is the shipped behaviour, and the build cache names the project `random_drop_CPFA` (BCM §4.6). The grader most likely runs it.
- F2-b touches the baseline arm. It is a stretch after G2 only, never a headline number.
- Design consequence: the map stores recency, not a visited bit (§3.1).

### F3. Baseline parameter set per distribution

The repo has one 10 × 10 m set (Random). It was evolved for 5 × 5 m, 64 items, 2 robots (BCM §4.2). The Clustered set comes from a 16 × 16 m, 64-robot file. No Powerlaw set exists [S-IS-11].

Table 3. Parameter set options

| Option | Random | Powerlaw | Clustered | Note |
| --- | --- | --- | --- | --- |
| F3-a | `xml10` set | `xml10` set | `xml10` set | One shipped file. Only `FoodDistribution` changes |
| F3-b | `xml10` set | `xml10` set | 16 × 16 set (`Clustered_CPFA_r64_tag512_16by16.xml:45-52`) | The Clustered set fits another arena and swarm size |
| F3-c | evolved per distribution at Table 1 settings | same | same | Needs a genetic algorithm budget. Not the "original" |

- **Recommendation: F3-a.** The same set in both arms, for every distribution.
- Why: it is the only 10 × 10 m file. Its 24 robots and 256 items match [TASK Table 1]. F3-b mixes in a set tuned for 64 robots.
- F3-b Clustered is an optional sensitivity set (100 runs), only if time remains after G2.
- Edits on top of `xml10` (BCM §4.1): `FoodDistribution` per distribution, `MaxSimTimeInSeconds="720"`, `NestRadius` per F1, `random_seed` per run, `length="0"` as in the smoke run.

### F4. Tuning fairness

Our method adds new parameters (Table 6). The baseline has no such knobs.

| Option | Rule | Fair? |
| --- | --- | --- |
| F4-a | Tune only the new parameters. Freeze all 7 baseline parameters at F3-a in both arms | Yes. The baseline has nothing to tune with these knobs |
| F4-b | Also tune the 7 baseline parameters for our arm | Only with F4-c |
| F4-c | Equal budget: same tuner, same candidate count, same tuning seeds, applied to the baseline's 7 parameters | Required whenever F4-b is used |

- **Recommendation: F4-a.**
- Tuning budget, pre-registered: one factorial batch, 8 configs on the SW base plus a `cpfa` control, tuning seeds random 10, powerlaw 30, clustered 30, 3 distributions. 630 runs, about 50 min (§6.3, D-029, D-046, D-067, D-068, D-070).
- One parameter set for all 3 distributions. The metric is the sum of mean collected over the 3 distributions, under a per-distribution no-harm guard (D-023).
- Why one set: the baseline uses one set for all 3 (F3-a). Per-distribution tuning would give our arm knowledge the baseline lacks.
- If F4-b is ever opened, the headline stays "vs the shipped baseline" [TASK: "original CPFA"]. The equal-budget comparison is reported beside it. This is fixed now, before any run.

## 3. The algorithm: options A, B, C

### 3.1 Shared behaviour (all options)

These parts are the same in A, B and C. Only the map structure differs.

1. Record (robot side, `Searching()`):
   - While `SEARCHING`, log `GetPosition()` every `rec_period` seconds, on a half-second tick (`ctrl.cpp:321`).
   - Skip a point in the same minimum cell as the last logged point. This records fewer points [TASK hint 3].
   - Also log the pickup position, tagged `kind = pickup`. Other points are `kind = visit` (D-026).
   - Food halo T5, when `r_halo` > 0: at a pickup, drop every buffered `visit` point within `r_halo` of the pickup position (D-024).
   - Buffer: first-in first-out, capacity 100 [TASK example].
2. Upload (robot side, `Returning()` nest branch, `ctrl.cpp:489-517`):
   - Send the buffer with the upload time, then clear it. Same place the pheromone is pushed (`ctrl.cpp:513`).
   - The server inserts every `visit` point. It inserts the `pickup` point only when `r_halo` = 0 (D-024).
   - `points.csv` logs every uploaded row with its `kind` (D-026).
3. Store (server side): each minimum cell or leaf keeps two times.
   - `t_last`: last recorded visit. Never visited = −∞.
   - `t_res_until`: end of the current reservation. None = −∞.
   - Availability key: `avail_at = max(t_last + T_stale, t_res_until)`. The region is available when `avail_at ≤ now`.
   - Why a time, not a bit: respawn refills visited space (F2-a).
   - Refill estimate: 245 pickups in 720 s give about 0.34 respawns per second over about 97 m².
   - One 0.3125 m cell (0.098 m²) then refills about once per 2,900 s (inference).
   - So inside 720 s a visited cell rarely refills. `T_stale` = ∞ is the start value. 300 s is a tuning candidate.
   - With `T_stale` = ∞ a visited cell is never available again. A reserved, unvisited cell becomes available after `t_res`.
4. Choose (server side, `Returning()` decision order, `ctrl.cpp:526-544`):
   - Query the nearest available minimum cell from the robot position (rule below).
   - Reserve the minimum cells within `r_res` of the answer: `t_res_until = now + t_res`.
5. Travel (robot side, `Departing()`, `ctrl.cpp:270-292`):
   - A robot with a map target skips the 5 s switch-to-search test. It drives to the target, then searches by `search_mode` (§3.6, D-025).
   - A new flag `isMapTarget` carries this. `isInformed` stays false, so the uninformed walk runs at the target (`ctrl.cpp:362`).
   - Why a new flag: `isInformed` is read in 5 places (`ctrl.cpp:71, 81, 271, 297, 362`) and set in 3 (`ctrl.cpp:530, 535, 542`). Overloading it would also turn on the informed walk.
   - As built at v6 (D-070, D-071): the frozen arm does not skip the switch test.
     - `SwitchWithin` 1000 runs the vendor 5 s test on the whole out-leg (D-064, D-067).
     - A switch clears `isMapTarget` and starts the vendor walk (`CPFA_controller_informed.cpp:128-139`).
     - S3 clustered per run: `n_queries_mean` 171.48, `n_switch_on_travel_mean` 166.24, `n_map_arrivals_mean` 4.84.
     - Source: `results/real/S3/root_cause_numbers.json` `trip_table.S3|qmap|clustered`.
     - So the target acts as a heading. `search_mode` at the target is inert (Table 6, D-068).
6. Decision order (parameter `q_map`):
   - `q_map` = 0: the map replaces only the random branch (pheromone list empty).
   - `q_map` > 0: a robot without site fidelity takes the map target with probability `q_map`, before the pheromone branch.
   - Why: the random branch may rarely fire while pheromones are active (BCM §1.3). The headroom gate (§7, M2) measures how often.
   - The `q_map` draw uses its own random category (`CRandom::CreateCategory`, used in `../01_pheromone` real runs).

Query rule, identical for every option (so A and B can be checked against each other):

- Distance of a cell = Euclidean distance from the robot position to the nearest point of the cell box.
- Answer = the available minimum cell with the smallest distance.
- Tie: the lowest row index, then the lowest column index.
- Target point = the centre of that cell.
- Cells inside the nest exclusion disk or outside the forage range (`base.cpp:31-36`) are never answers.
- In a large never-visited region the answer is its cell nearest to the robot: a frontier cell [S-IS-8].
- No available cell: fall back to `SetRandomSearchLocation()`, and log it.

### 3.2 Option A (stable): fine uniform grid with ring search

```
Figure 2. Option A, 10 m arena, cell 0.3125 m

 +--+--+--+--+--+--+   each cell: t_last, t_res_until (2 floats, 8 bytes)
 |  |▓▓|▓▓|  |  |  |   ▓ = not available
 +--+--+--+--+--+--+   query: square rings outward from the robot cell.
 |  |▓▓|R |▓▓|  |  |   Keep the best Euclidean answer. Stop when the
 +--+--+--+--+--+--+   ring's inner distance exceeds the best answer.
```

- Caption: Figure 2 shows the fixed fine grid and the ring query. Why: it is the simplest map that tells visited from unvisited at sensing size.
- Data: `(L / s_min)²` cells, 8 bytes each. 10 m arena: 32 × 32 = 1,024 cells, 8 KB.
- Insert: O(1) (cell index).
- Query: O(r² / s_min²) cells up to the answer distance r. Worst case: all cells.
- Large arena: memory grows with arena area, not with visited area. 80 m: 65,536 cells, 512 KB. 1 km: 10.2 M cells, 82 MB.
- Versus the student grid: cells stay at sensing size, so they do not grow with the arena. Memory does.

### 3.3 Option B (scalable, recommended): region quadtree with availability summaries

```
Figure 3. Option B, region quadtree (10 m root, minimum leaf 0.3125 m, depth 5)

 root 10 m [a_min = -inf]
  ├─ NW 5 m  leaf, never visited            <- one node for 25 m²
  ├─ NE 5 m  [a_min = -inf]
  │    ├─ 2.5 m leaf, never visited
  │    ├─ 2.5 m leaf, fully visited, merged  <- one node again
  │    └─ ... down to 0.3125 m leaves
  ├─ SW 5 m  leaf, never visited
  └─ SE 5 m  [a_min = 412] ...

 node = { first_child: int32, t_last: float, t_res_until: float, a_min: float }  16 bytes
 a_min = smallest avail_at in the subtree
```

- Caption: Figure 3 shows how never-visited and fully visited space stay as large nodes, while the boundary splits to sensing size. Why: cell size follows the robots' paths, which answers the professor's large-arena critique [TASK p. 2].
- Insert(p, t):
  1. Descend from the root to the minimum leaf that holds p.
  2. Split a larger leaf on the way into 4 children. Children copy the parent's two times.
  3. Set the leaf `t_last = max(t_last, t)`.
  4. Walk back up. Recompute `a_min` from the 4 children.
  5. Merge: when 4 sibling leaves are all unavailable for good (`T_stale` = ∞ and visited), replace them by their parent leaf.
  - Cost: O(depth). Depth = ceil(log2(L / s_min)): 5 at 10 m, 8 at 80 m, 12 at 1 km.
  - With finite `T_stale` the merge needs 4 equal-enough times. Rule: merge when the 4 `t_last` differ by < 10 s. The parent keeps the oldest `t_last` (conservative: it becomes available first).
- Reserve(p, r_res, t_until): split down to the minimum leaves inside the disk. Set `t_res_until`. Update `a_min` up each path.
  - Cost: O((r_res / s_min)² · depth). At `r_res` = 1.0 m: about 32 leaves × 5 levels.
- NearestAvailable(origin, now):
  1. Best-first search. Priority = Euclidean distance from origin to the node box.
  2. Skip a node when `a_min > now`: nothing available inside.
  3. A popped available leaf larger than `s_min` yields its minimum cell nearest to the origin. That cell has the same distance as the leaf box.
  4. Keep popping while the next priority equals the best distance. Apply the tie rule (§3.1).
  - Cost: nodes popped = depth plus the nodes nearer than the answer that still hold an available descendant. Logged per query (§5).
  - Worst case: all nodes. The log shows whether it happens.
- Memory: nodes ≤ min(4 · depth · V + 1, 4/3 · total cells), V = boundary leaves (inference).
  - Without the merge, a densely visited tree reaches 4/3 × cells × 16 bytes ≈ 2.7 × A's memory.
  - So without the merge B beats A only below about 37 % of cells touched (8 / (16 · 4/3), inference).
  - With the merge, fully visited quads collapse. Memory then follows the length of the visited boundary.
  - The benchmark measures the crossover (§5.2). G1 states its memory line against it.
- 10 m arena: at most 1,365 nodes, about 22 KB.
- Honest note: at 10 m, A and B give the same answers by construction (same query rule). The benefit is memory and query cost at large arenas (§5).
- Same interface as A. So A is a drop-in fallback with identical behaviour at 10 m.

### 3.4 Option C (cutting-edge): online disk clusters plus yield scoring

```
Figure 4. Option C, leader clustering into disks

   ( ) ( )        a point joins the nearest disk within r_d,
  (   )   R  ( )  else it starts a new disk (centre, count, t_last).
     ( )          Disks hashed in buckets of side 2·r_d.
                  Query: sample K candidates on rings around the robot.
                  The first candidate outside every disk wins.
                  Score = expected yield / travel time.
```

- Caption: Figure 4 shows variable-size disk clusters with a sampled query. Why: it follows the professor's hint 2 (clusters of different sizes).
- Data: one disk per visited patch, in a hash map of buckets. Memory grows with disk count, not arena area.
- Insert: O(1) expected (check 9 buckets).
- Query: O(K · local disks). No completeness: a gap smaller than the sampling step can be missed.
- Yield scoring: weight a candidate by found-food density near it, from pheromone data.
- Spiral search at the target, as in the distributed deterministic spiral algorithm (DDSA) [S-IS-9].
- Close to Adaptive Repulsive Pheromone Clustering (ARPC) [S-IS-4], without its batch clustering step. Adaptive Repulsive Pheromone Clustering lost on Powerlaw [S-IS-4].
- It draws more random numbers. It has no exact twin to check it against.

### 3.5 Comparison and recommendation

Table 4. Options at the professor's example scale (200 robots, 400,000 points, 80 m arena). Values are bounds (inference). The benchmark (§5.2) measures them.

| Item | Flat list (the problem) | Student grid, n = 12 | Student grid at equal resolution, n = 256 | A: fine grid | B: quadtree | C: disks |
| --- | --- | --- | --- | --- | --- | --- |
| Memory | 400,000 points, 4.8 MB | 144 counters | 65,536 counters | 65,536 cells, 512 KB | grows with the visited boundary | grows with disk count |
| Insert per point | O(1) | O(1) | O(1) | O(1) | O(depth) = 8 | O(1) expected |
| Query per return | 400,000 point tests per candidate | 144 blocks of 9 | 65,536 blocks of 9 | O(r² / s²), worst 65,536 | best-first, logged. Worst: all nodes | O(K · local disks) |
| Region side at 80 m | point | 6.7 m | 0.3125 m | 0.3125 m | 0.3125 m to 80 m, adaptive | r_d, adaptive by merging |
| Grows with | points | nothing | arena area | arena area | visited boundary | visited area |
| Complete (finds every available region) | yes | coarse only | yes | yes | yes | no |
| Code risk | none | low | low | low | medium | high |

- Total insert work: 400,000 points × 8 levels = 3.2 M node steps, spread over the run (inference).
- A flat-list server pays 400,000 point tests per return. 200 robots × 20 trips = 4,000 returns. Total: 1.6 × 10⁹ tests (inference).
- The student grid at n = 12 has the cheapest query. Its price is a 6.7 m region, which the professor names as the limit [TASK p. 2].
- **Recommendation: B, with A as the fallback behind the same interface.**
- Why B: it is complete like a fine grid. Its memory and query follow the visited boundary, not arena size or point count. That is the gap the professor names in the student grid.
- Why not C first: no completeness bound, more random draws, and the published variant lost on Powerlaw. Its yield scoring and spiral stay as later tactics (§3.6).

### 3.6 Behaviour tactics on top of the map

Each tactic is one parameter. Each enters only through the S2 factorial batch on tuning seeds (§6.3, D-029).

| ID | Tactic | Default | Why |
| --- | --- | --- | --- |
| T1 | Map-target travel without the early switch (§3.1 step 5) | on (part of the method). As built at v6 (D-070, D-071): off. `SwitchWithin` 1000 replaced it (D-067) | Without it the target is not reached (BCM §1.4). As built: T1 reached targets but lost, with no sensing on the way (D-054) |
| T2 | `q_map` > 0: map before pheromone for robots without fidelity | 0 | Fires the map when pheromones are active |
| T3 | Reservation radius `r_res` and time `t_res` | 1.0 m, 60 s | Spreads 24 robots. The student grid has no reservation [S-IS-2] |
| T4 | `search_mode` at the map target: `walk`, `spiral`, `hybrid` (form below) | `walk` | Spiral covers the target region without overlap [S-IS-9]. Hybrid leaves the spiral when crowded (D-018, D-025) |
| T5 | Food halo `r_halo` (§3.1 steps 1 and 2) | 0 (off). Candidate 0.6 m | GCFA and ARPC lost on clustered layouts because visited ground covered the food areas (`research/lu_papers_p2.md` §2 T-A). Ground near a find is not searched out (D-024) |
| T6 | Block tour: 2 × 2 minimum cells per trip, fixed order (form below) | off | Not in S2: on the SW base it starts only on arrival, so it is inert (D-068). Was: enters the S2 batch only if its code is ready at the batch cut-off (D-029). No new `visit_map` query: the robot derives the block from the one-cell answer (D-037 draft) |

- `t_res` start value: a 3 m trip at 0.16 m/s takes about 19 s, plus search time. 60 s covers travel and the first search (inference).
  - As built at v6 (D-070, D-071): almost no robot arrives, so no first search happens at the target.
  - The reservation acts at the query. It steers the next robots' targets (Table 6 `t_res` row, D-068).
- `r_halo` = 0.6 m: half the side of a vendor Clustered cluster. 8 items per side × 0.15 m spacing = 1.2 m (`xml10:44-47`, `lf.cpp:370`) (D-024).

#### T4 form: `search_mode` (D-025)

```
Figure 4b. One map-target trip under search_mode = hybrid

 nest ──T1 travel──> map target ──> square spiral, outward, gap 0.18 m ──> spiral end ──> vendor walk
                                       │          └─ 2nd collision event ──> vendor walk
                                       ├─ food found ──> vendor RETURNING (spiral cleared)
                                       └─ vendor give-up test (unchanged) ──> RETURNING
```

- Caption: Figure 4b shows when a hybrid robot leaves the spiral. Why: a collision pushes the robot off the spiral path, so the no-overlap property is already lost.

| Item | Rule (D-025) | Why |
| --- | --- | --- |
| Values | `walk` (vendor walk), `spiral`, `hybrid` | One parameter, one factor in S2 |
| Scope | Only trips with `isMapTarget` at arrival. Fidelity, pheromone and random trips run the vendor walk | Keeps the CPFA strengths |
| Shape | Square spiral, outward from the target point. Leg lengths g, g, 2g, 2g, 3g, ... with g = 0.18 m | MDBSA (`research/lu_papers_p2.md` §1.5, pp. 227 to 228). Detection radius 0.13 m gives a 0.26 m strip |
| Extent | Stop when the half-side reaches `r_res` | Stays inside the reserved disk in space. Not in time: a full spiral takes about 139 s, `t_res` is 60 s (inference) |
| Step targets | Each step target lies `SearchStepSize` (0.08 m) further along the spiral. It replaces the walk step at `ctrl.cpp:358-388`. A step outside the forage range or inside the nest exclusion disk jumps to the next leg | Same step length as the walk |
| Give-up | Vendor test unchanged (`ctrl.cpp:332-334`) | The test needs the robot within the 0.224 m tolerance (BCM §1.5). With 0.08 m steps that holds on every tick, as in the walk. So the give-up rate stays as frozen by D-009 (inference) |
| On pickup | Vendor `RETURNING`. Spiral state cleared | Site fidelity already resumes at the find |
| Spiral end | Vendor walk for the rest of the trip | GCFA order: spiral, then walk |
| Crowd event (`hybrid` only) | A control step with `collisionFlag` true, and no event counted in the previous 1.0 s | `collision_counter` counts ticks, not contacts (`BaseController.cpp:304-315`). 1.0 s = the longest vendor `collisionDelay` (`BaseController.cpp:328-329`) |
| Switch | At the 2nd event since the spiral began → vendor walk. `c_crowd` = 2, fixed, not tuned | One event can be one robot passing (inference) |
| Determinism | No new random draw. Nothing runs when the switch is off | §4.1 |
| Log | `n_crowd_switch` per run in the metrics line (§6.5, D-026) | Cause of a hybrid effect |

#### T6 form: `block_tour` (D-037 draft)

- Status: dropped from S2 (D-068). The form below stays as the record of the built code. Its S2 rows ("Values", "Matched config", "Cut-off") no longer apply.

```
Figure 4c. One map-target trip under block_tour = 1 (cell 0.3125 m, block mirrored away from the nest)

   nest at lower left                 path = SpiralPath, gap = s_min, cut at s = 3 · s_min
                                      steps 0.08 m along it (same stepping as T4)
   +-----+-----+
   |  4  <  3  |      1 = answer cell (query unchanged, reserve unchanged)
   |     |  ^  |      2 = outward in x, 3 = outward in x and y, 4 = outward in y
   |  1  >  2  |
   +-----+-----+
   s = 0   g   2g   3g      then vendor walk
        ├─ food found ──> vendor RETURNING (tour cleared)
        └─ vendor give-up test (unchanged) ──> RETURNING
```

- Caption: Figure 4c shows the four cell centres a tour visits, answer cell first. Why: a nearest-first query has not yet sent anyone further out.

| Item | Rule (D-037 draft) | Why |
| --- | --- | --- |
| Values | `block_tour` 0 (off) or 1 | One parameter, one extra S2 config (Table 6b) |
| Allowed with | `search_mode` = `walk` only. `r_res` ≥ s_min · √2 (0.442 m). Else `Read()` throws | T6 is one config at `walk` (D-029). The reservation must cover the block (row "Reserve") |
| Query | Unchanged. `NearestAvailable` gives the answer cell (§3.1 step 4). No new `VisitMap` method | A and B equivalence stays untouched. A per-cell availability call would add a virtual to A and B and to the check |
| Block | The answer cell, its x neighbour, its y neighbour and the diagonal cell. Neighbours lie on the side away from the nest: sign_x = +1 if answer x ≥ nest x, else −1. Same for y | The query usually runs at the nest. First departure and wall reach also query (D-034 item 2). Cells nearer the nest are mostly visited. Cells further out are more likely fresh (inference) |
| Availability | Not checked per cell. Every block cell is toured | Cost (row "Query"). Outward neighbours are likely free (row "Block", inference) |
| Reserve | Unchanged: `Reserve(answer centre, r_res)` | The farthest block centre lies 0.3125 · √2 = 0.442 m away. Contract rule 2 then covers all 4 cells at `r_res` 0.5 m and 1.0 m. This corrects the idea memo's `r_res` 0.5 m note |
| Path | `SpiralPath` with centre = answer centre, gap = s_min, signs sign_x and sign_y on the x and y legs. The tour ends when s > 3 · s_min | The first 3 legs pass the 4 centres: x by g, y by g, back by g. One path code for T4 and T6 |
| Order | Fixed by rule: answer, x neighbour, diagonal, y neighbour | Counter-clockwise when both signs are equal. Clockwise when one sign is −1. Order stays fixed relative to the nest |
| Path length | 3 legs × 0.3125 m = 0.94 m, about 6 s at 0.16 m/s (inference) | Short against `t_res` 60 s |
| Step targets | Each step target lies `SearchStepSize` (0.08 m) further along the path, as in T4. The last step target is clamped to s = 3 · s_min. A step outside the forage range or inside the nest disk jumps to the leg end | Same stepping as T4. Without the clamp the last step is s = 0.88 m, short of cell 4 at 0.9375 m. A jump on leg 3 ends the tour. At an arena edge it may drop a valid cell 4 |
| Search state | `SEARCHING` from arrival at the answer cell. Pickup scan every 0.5 s. Visit logging every `rec_period`. No walk inside the tour | A walk ends only on a find or a give-up. A walk at cell 1 would never reach cell 2 |
| Give-up | Vendor test unchanged (`ctrl.cpp:332-334`), at each reached step target | Same rule as T4. The give-up rate per search second stays as frozen by D-009 (inference, D-034 item 3 risk) |
| Tour ends | 1. Pickup: vendor `RETURNING`, tour cleared. 2. Give-up: vendor `RETURNING`, tour cleared. 3. Block done (s > 3 · s_min): vendor walk for the rest of the trip | GCFA order: block, then walk (`research/lu_papers_p2.md` §1.1) |
| Flags | Own flag `isTour` and own path state. `NumSpiralStart` is not counted. The hybrid crowd count is not armed | `n_spiral_start` (D-035) keeps its meaning |
| Hooks | Start in `StartUninformedSearch()`, before the spiral test. Step in the step chain before the spiral line (`src/source/CPFA/CPFA_controller.cpp:394`). Clear where `isSpiral` is cleared (same file, lines 143, 348, 558) | Same places as T4. Switch off runs none of it (§4.1) |
| Determinism | No new random draw. The tour start skips the walk start draw, as the spiral does | §4.1 |
| `queries.csv` | One `map` row per tour, as with the tour off. `target_x`, `target_y` = answer centre. `reached` = the answer cell was reached | Per-query columns mean the same in both arms. `targets_reached_share` and `near_pickup_target_share` stay comparable |
| Log, metrics line | `n_block_tour` = tours started (arrivals at an answer cell with `block_tour` = 1). `n_block_cells_reached` = block cells reached over all tours, answer cell included | Engagement (E1, K1). Cells per tour = ratio. A cell counts when the robot reaches the first step target at or past its centre |
| Log, `runs.csv` | Both columns, int. Empty when `block_tour` = 0, as `n_crowd_switch` (§6.5) | Same path as D-033 (b): schema v2 gains columns, mock regenerated, M1 gate re-runs |
| Matched config (idea contrast) | T6: `walk`, `r_halo` 0, `q_map` 0.5, `t_res` 60. Control: the factorial config at the same 4 levels, `block_tour` 0 | At `q_map` 0 the map fires only on an empty pheromone list (R3). Then few trips tour. At 0.5 half the robots without fidelity take the map first (inference, no S1 shares saved yet). `r_halo` 0 keeps the T5 mechanism out. `t_res` 60 is the start value. This replaces "start config" in Table 6b. The idea prereg then reads `levels_differ` unless re-issued before S2 |
| Cut-off | D-029 rule unchanged: the `prereg/S2_tuning.json` commit. Code-ready bound: 2026-11-21 (M3 date) | Ready = builds, and one 1-seed smoke per distribution at `BlockTour` = 1 runs with `n_block_tour` > 0. Not ready: K0 of the idea |
| Cost | About 90 lines. C++ about 70: params 4, `spiral_path.h` signs 4, controller header 5, tour start and step 40, hooks 6, counters and `printf` 8. Python about 20: `schema.py`, `run_argos.py`, `collect_runs.py`, `make_mock_runs.py`, `make_runs.py` | No `visit_map` change |

Idea-form items of `prereg/idea_block_tour.json` (A1 to A7), read against this form:

| Item | Held? | Note |
| --- | --- | --- |
| A1 | not held | The server answers one cell. The robot derives the block |
| A2 | not held | Block cells are not checked for availability |
| A3 | held in part | Fixed rule. Rotation sense depends on the quadrant |
| A4 | held | Search state on the legs, pickup active, no walk inside |
| A5 | held | Visit points every `rec_period` |
| A6 | held | `walk` after the block |
| A7 | held | A find ends the tour. Vendor `RETURNING` follows |

## 4. Integration into the baseline code

### 4.1 Source layout and the switch

```
Figure 5. Code layout, under the project root submodule_project/ (D-087)

 vendor/Collision_Free_CPFA/   git-ignored clone at 9480f2e, never edited
        │ copy once
        v
 src/                           tracked copy. Diff vs 9480f2e kept in patches/ours.diff
   source/CPFA/CPFA_controller.{h,cpp}        hooks (§4.2), guarded by the switch
   source/CPFA/CPFA_loop_functions.{h,cpp}    owns the map, reads settings, logs
   source/InformedSearch/visit_map.{h,cpp}    PURE: no ARGoS include
   source/InformedSearch/bench_visit_map.cpp  stand-alone benchmark (§5.2)
 build_baseline/   vendor build (exists, main session smoke)
 build_ours/       our build
```

- Caption: Figure 5 shows where each part lives. Why: the vendor clone stays the untouched reference for the invariance check.
- Switch: attribute `InformedSearch` on the `<CPFA>` node, read with `GetNodeAttributeOrDefault`, default `0`.
- New parameters are also read with defaults. So one experiment file runs on both the vendor build and ours.
- Switch off must mean:
  1. No extra draw from the `argos` random stream.
  2. No write to any state a controller reads.
  3. The decision order and `SetRandomSearchLocation()` run exactly as in the vendor code.
- Logging (§5.1) writes files only. It never draws random numbers.
- `visit_map` is pure. So the benchmark and the simulation run the same code.

### 4.2 Hook table

| Hook | Where | Switch on | Switch off |
| --- | --- | --- | --- |
| Record | `Searching()`, `ctrl.cpp:321-323` | log a point every `rec_period` | nothing |
| Upload | `Returning()` nest branch, after `ctrl.cpp:516` | `LoopFunctions->map.InsertBatch(buffer, t)`, then clear | nothing |
| Choose | `Returning()`, `ctrl.cpp:526-544` | order per `q_map` (§3.1 step 6). The random branch calls `SetMapTarget()` | vendor order |
| First departure and wall reach | `Departing()`, `ctrl.cpp:290-291` | `SetMapTarget()` instead of `SetRandomSearchLocation()` | vendor |
| Travel | `Departing()`, `ctrl.cpp:270-289` | skip the switch test while `isMapTarget`. At the target: `SEARCHING`, clear the flag. As built at v6 (D-070, D-071): with `SwitchWithin` 1000 the vendor switch test runs on the whole out-leg. A switch clears the flag (D-064, D-067) | vendor |
| `SetMapTarget()` | new controller method | query and reserve. None found: `SetRandomSearchLocation()` | not called |
| Upkeep | `PreStep()`, `lf.cpp:169-193` | none (times are compared lazily) | nothing |
| Reset | `lf.cpp:137-167`, `ctrl.cpp:112-137` | clear map, buffer, flag | vendor |

### 4.3 Invariance check (switch off equals vendor)

1. Precondition: vendor build, same experiment file, same seed, twice. Collected counts and per-minute rows must be equal. Otherwise determinism fails: stop and write a root-cause memo.
2. Vendor build vs our build with `InformedSearch="0"`: 5 seeds × 3 distributions, F1-a.
3. Pass: collected count and every per-minute count are equal in all 15 pairs.
4. Any mismatch: no evaluation run starts. Root-cause memo first.

- The harness creates `results/` inside each run's working directory. Without it the vendor per-minute file fails silently (BCM §5.1).
- Pairing limit, stated in the report:
  - Layout and robots share the `argos` stream (BCM §5.2).
  - So both arms share the initial layout for a seed. Respawn points diverge once behaviour diverges.
  - `check_runs.py` compares a hash of the initial food list across arms per seed.

## 5. Efficiency evidence

### 5.1 Logged in every real run

`queries.csv`, one row per nest decision:

| Column | Meaning |
| --- | --- |
| `t_s` | simulated time |
| `robot` | robot id |
| `branch` | `fidelity`, `pheromone`, `map`, `fallback_random`, `random` (logged in both arms) |
| `nodes_visited` | nodes popped by the query (operation count, deterministic) |
| `nodes_total`, `leaves_total` | map size at query time |
| `points_inserted_total` | points received so far |
| `query_us` | wall time in microseconds, `std::chrono::steady_clock` |
| `target_x`, `target_y`, `dist_m` | answer and its distance from the robot |
| `reached` | 1 if the robot reached the target, 0 if not, set at trip end |

- Primary cost measure: `nodes_visited` (deterministic). `query_us` is secondary (machine noise). In the baseline arm, the cost columns stay empty. The branch rows give the headroom counts.
- Row shape, one for mock and real (M3 review N14). `map`: cost columns, target, `dist_m` and `reached` filled (`reached` 0 also when a T7 travel pickup ends the trip, D-055). `fallback_random` (no answer): cost columns filled, `target_x`, `target_y`, `dist_m`, `reached` empty. The real logger writes this (`run_logger.h:56-69`). The mock generator follows it (`make_mock_runs.py:103-104`, M3-12), so the real side does not change. No schema change: the columns already allow empty. `targets_reached_share` counts non-empty `reached` only (`collect_runs.py` `column`), so it is a share of answered map trips.

Mechanism readings added by schema v2 (D-026). Each lands in `runs.csv` (§6.5). No tool reads run folders for a report number (D-013).

| `runs.csv` column | Source | Written by |
| --- | --- | --- |
| `collision_s` | vendor `iAntTagData.txt` column `collisions_in_seconds` (`lf.cpp:286-295`), all arms | `run_argos.py` |
| `collected_4min`, `collected_8min` | `forage_per_minute.csv` rows 4 and 8 | `collect_runs.py` |
| `near_pickup_target_share` | `queries.csv` map targets within 0.6 m of an earlier `pickup` row of `points.csv` | `collect_runs.py` |
| `n_crowd_switch` | metrics line of our build (`METRICS_TAG`), summed over robots | `run_argos.py` |

### 5.2 Micro-benchmark at the professor's scale

`bench_visit_map` links only `visit_map`. No simulator, no model, one core.

- Inputs, two kinds:
  1. Synthetic: 200 robots, correlated random walk traces from a central nest, 100 points per trip, 20 trips = 400,000 points. Generator seed fixed.
  2. Replay: `points.csv` uploads saved from real runs, replayed in time order.
  3. `rec_period` axis on the replay: 2, 8, 25 s. Per robot, keep a `visit` point only if it is at least `rec_period` after the last kept one. No new simulation run (D-028).
- Why the axis: GCFA leaves the logging interval to future work (`research/lu_papers_p2.md` §1.1). The benchmark is reported as the answer to GCFA's cell-count vs cost future work (D-028).
- Arena sides: 10, 20, 40, 80, 160, 320 m. Minimum leaf 0.3125 m.
- Structures, one interface:
  1. Flat list: scan all points per candidate.
  2. Student grid, n = 12: minimum 3 × 3 block (Algorithm 1 of [S-IS-2]).
  3. Student grid at equal resolution: n = L / `s_min`, same block rule.
  4. A: fine grid. 5. B: quadtree, merge on. 6. B without the merge.
- Output columns per structure × arena × input × `rec_period_s` (D-028): region side (m), total insert operations, operations per query (median, 95th percentile, maximum), memory bytes, microseconds per query (median), cells touched (%).
- Queries: one per robot return (4,000), from the nest.
- Equivalence check: A and B return the same cell on the same input (§3.1 query rule). Any difference stops B.
- Expected wall time: under 10 s per arena size (inference). The main session runs it with `timeout 300`, one core.
- Output: `results/real/bench/bench.csv` and `fig_cost_vs_arena.png` (log scale) (D-038).

G1 lines (draft, pre-registered in `prereg/G1_bench.json` before the first benchmark run):

1. Query: at 80 m (D-012), B median operations per query ≤ 1 % of the flat-list tests (≤ 4,000).
2. Query: at 80 m (D-012), B median operations per query < the equal-resolution student grid.
3. Memory: at the largest arena where cells touched < 37 %, B (merge on) memory < A memory.
- A fail of any line gets a root-cause memo. The line does not move.

## 6. Experiment protocol

### 6.1 Arms and sets

| Set | Arms | Distributions | Seeds | Runs | Purpose |
| --- | --- | --- | --- | --- | --- |
| S0 invariance | vendor, `cpfa` (switch off) | 3 | 3001 to 3005 | 30, plus 2 determinism | §4.3 |
| S1 headroom and noise | `cpfa` | 3 | 1001 to 1030 | 90 | branch shares, travel and search split, baseline noise |
| S2 tuning, one factorial batch (D-029) | `cpfa` control, 8 `qmap` configs on the SW base (D-067, D-070) | 3 | random 1001 to 1010, powerlaw and clustered 1001 to 1030 (D-046) | 630: 9 configs × 70 (D-070) | §6.3 |
| S3 evaluation, F1-a (primary) | `cpfa`, `qmap` frozen | 3 | 2001 to 2050 | 300 | G2, G3 |
| S4 sensitivity, F1-b | `cpfa`, `qmap` frozen | 3 | 2001 to 2050 | 300 | nest radius reading |
| S5 ablation (RQ3) | `qmap` minus one tactic | 3 | 2001 to 2050 | ≤ 300 | which part gives the effect |

- `cpfa` = our build with the switch off. After S0 passes, it stands for the vendor baseline.
- Seed 0 (clock seed, BCM §5.2) and seed 1 (smoke) are never used.
- Tuning seeds and evaluation seeds never overlap. The same 50 evaluation seeds serve both arms, paired by seed.
- S2 runs: 630. At 4.7 s each (SW `run_log.txt` line 499): about 50 min, one core, sequential (D-070). Was ≈ 1,800 at an inferred 6 s (D-029).

### 6.2 Pre-registration

- File: `prereg/S3_eval.json`, committed before any S3 run. Its hash goes into every S3 manifest.
- Contents:
  1. Primary metric: `collected` at 720 s.
  2. Primary contrast: `qmap` vs `cpfa`, per distribution, paired by seed.
  3. Improvement: `100 · (mean_qmap − mean_cpfa) / mean_cpfa`, a ratio of means.
  4. Decision rule (the only one, `rules/research.md` §7 item 2): 95 % percentile bootstrap interval of the improvement, 10,000 resamples of the seed index, paired. Bootstrap seed fixed.
  5. Verdict per distribution:
     - `improves`: interval lower bound > 0.
     - `worse`: interval upper bound < 0.
     - `not resolved`: otherwise.
  6. Reported beside the verdict, never part of it: Wilcoxon signed-rank (two-sided) p, Holm-adjusted p over the 3 distributions, medians.
  7. Multiplicity: 3 distributions give 3 separate verdicts. The report says so in one line next to the table.
  8. Noise line: the standard deviation σ of `collected` per distribution, from the S3 `cpfa` arm itself (D-045). S1 values appear only as a labelled preview.
     - Detectable paired difference at 50 seeds ≈ 2.8 · σ_diff / √50 (80 % power, α = 0.05).
     - σ_diff is unknown before S3. √2 · σ is the conservative stand-in.
     - The report prints this detectable size beside each result.
  9. Frozen parameter values (from §6.3), code commit, library hashes.
- Nothing in this file changes after the first S3 run. A needed change makes a new file and a new run set.
- G3 needs a root-cause memo for each distribution that is `worse` or `not resolved`.

### 6.3 Tuning rule (S2, one factorial batch, pre-registered in `prereg/S2_tuning.json`, D-029)

Table 6. Method parameters (start value first, all inference)

| Parameter | Start | S2 levels | Why |
| --- | --- | --- | --- |
| `s_min` (minimum cell) | 0.3125 m | fixed | about 2 × pickup radius 0.13 m |
| `rec_period` | 2 s | fixed in S2. Cost axis 2, 8, 25 s in the benchmark (D-028) | 0.32 m at full speed, about one cell |
| `T_stale` | ∞ | fixed | refill estimate: a cell refills about once per 2,900 s, longer than a run (§3.1) (D-029) |
| `r_res` | 1.0 m | fixed. 0.5 m if R13 fires on SMK (D-029) | spread 24 robots |
| `t_res` | 60 s | 60, 120 s (D-029, kept by D-068) | travel plus first search (§3.6). On the SW base it acts at the query: a reserved disk steers other robots' targets. That it still spreads directions is inference, no saved reading (D-068) |
| `q_map` | 0 | 0, 0.5 (D-029, kept by D-068) | headroom (M2 gate). 1.0 dropped: it removes the pheromone branch for every robot without fidelity. Acts at the nest decision, before any switch (D-068) |
| `search_mode` (T4) | `walk` | fixed `walk` (D-068). Was `walk`, `spiral`, `hybrid` (D-025, D-029) | Spiral and hybrid start only on arrival. On the SW base 1.6 to 4.0 % of map trips arrive (`results/real/SW/SW_verdict.json` `report_only.trip_readings.per_arm.qmap-sw.<d>.counters.n_map_arrivals_over_map_trips`). A switch starts the walk only (`StartUninformedSearch(true)`) (D-068) |
| `r_halo` (T5) | 0 | 0, 0.6 m (D-024, D-029, kept by D-068) | clustered-layout risk. Acts in the map content, so it still shapes the query answer (D-068) |
| `block_tour` (T6) | off | not in S2 (D-068). Was one extra config if ready (D-029) | Starts only on arrival, as T4. Inert on the SW base (D-068) |
| `switch_within` (`SwitchWithin`) | 0 (off) | fixed 1000, "switch anywhere" (D-066, D-067) | SW screen winner. Base of every S2 `qmap` config (D-067) |
| `sense_on_travel` (`SenseOnTravel`, T7b) | 0 | fixed 0 (D-070). Was 0, 2 (D-065, D-068) | The only out-leg lever with a positive saved reading: clustered `qmap-t7b` − `qmap-ref` (`results/real/SW/SW_contrasts.csv`). Value 1 (T7) stays out (D-062). Code reads both attributes: sensing first, then the switch test (`src/source/CPFA/CPFA_controller_informed.cpp:127-139`) (D-068) |
| `dist_cap` | none | fixed. 3 m if R4 or Table 8 fires (D-029) | far targets cost a fixed-time count |

- SW base, read from saved outputs (D-068):
  - Map targets now set a direction. The vendor switch test ends 96 to 98 % of map trips on the out-leg (`...counters.n_switch_on_travel_per_map_trip`) (D-068).
  - So a factor that acts at arrival is inert. A factor that acts at the query or the nest decision still acts (D-068).
  - Code check: a switch calls `StartUninformedSearch(true)`, which skips the tour and the spiral (`CPFA_controller_informed.cpp:188-196`). `SenseOnTravel` 2 with `SwitchWithin` 1000 throws nothing (`informed_params.h:71-74`) (D-068).
- `SwitchWithin` levels between 1.0 m and 1000 are not added, also not crossed with `sense_on_travel` 2 (D-068).
  - Why: `qmap-sw1` (1.0 m) lost to `cpfa` on random and powerlaw (`SW_contrasts.csv` C1, C2 rows). On random and powerlaw `qmap-ref` < `qmap-sw1` < `qmap-sw` (report-only rows vs `qmap-ref`). Clustered does not order (D-068).
  - The `qmap-t7b` − `qmap-ref` gain on random and powerlaw is small, with intervals covering 0 (same file). A longer sensing out-leg is not expected to close the `qmap-sw1` gap (inference) (D-068).

Table 6b. S2 batch (D-029, D-046, D-067, D-068)

| Part | Factors and levels | Configs | Runs (× 70 = random 10 + powerlaw 30 + clustered 30 seeds, D-046) |
| --- | --- | --- | --- |
| Base of every `qmap` config | `SwitchWithin` 1000, `sense_on_travel` 0, `search_mode` `walk`, `block_tour` 0, other Table 6 values fixed (D-067, D-068, D-070) | none | none |
| Full factorial | `r_halo` 2 × `q_map` 2 × `t_res` 2 (D-070) | 8 | 560 |
| Shared control (D-022) | `cpfa` (switch off) | 1 | 70 |
| Total | | 9 (D-070) | 630. About 50 min at 4.7 s per run: 420 SW runs in `wall_s` 1,992 (`results/real/SW/run_log.txt` line 499) (D-070) |

- Start config = base with `r_halo` 0, `q_map` 0, `t_res` 60. It equals the SW arm `qmap-sw` (D-068, D-070).
- Removed (D-068): `search_mode` `spiral` and `hybrid`, and the T6 row.
- Removed (D-070): `sense_on_travel` 2. The item 1 smoke failed: clustered s1001 gave 0 out-leg pickups (`results/real/SW/run_log.txt`, smoke lines).
- `SwitchWithin` reaches every `qmap` config through an `--arm-params` file, as in set SW (D-064, D-066) (D-068).
  - `configs.csv` keeps `CONFIG_COLUMNS` (`tools/schema.py:71`). No schema change. `search_mode` reads `walk` and `block_tour` 0 in every row (D-068).
  - The level of each config lives in `prereg/S2_grid.json` (config table) and its committed params files. Main effects read it there, not from run folders (D-013, D-070).
  - Before any reading, the S2 analysis compares manifest `params.cpfa_attributes` with the config table. Any mismatch: no verdict (the SW `attribute_check` form) (D-068).

1. Batch cut-off: the commit of `prereg/S2_tuning.json`. Configs not ready then do not enter (D-029).
   - Ready for `sense_on_travel` 2 on the SW base: one 1-seed smoke per distribution with `n_travel_pickups` > 0 and `n_switch_on_travel` > 0. The main session runs it. Not ready: the factor drops to 0 and the batch has 8 configs (D-068).
   - Outcome: not ready. Clustered gave 0 `n_travel_pickups`. `sense_on_travel` stays 0 (D-070).
2. Fixed values set before the batch, from saved readings only:
   - R4: `targets_reached_share` < 50 % in SMK (start config) → `dist_cap` 3 m in every `qmap` config.
   - Table 8: `search_s / travel_s` < 1 in S1 → `dist_cap` 3 m in every `qmap` config.
   - R13: `fallback_random` share > 20 % in SMK → `r_res` 0.5 m in every `qmap` config.
   - R4 and R13 read SMK only (D-054: neither fired). The low SW arrival share comes from the switch by design. It does not fire R4 (D-068).
3. Seeds, paired across configs. All configs run in one batch on one build (D-022).
   - N_d: random 1001 to 1010 (10), powerlaw 1001 to 1030 (30), clustered 1001 to 1030 (30) (D-046).
   - Why: the full S1 block gives the control the S1 collapse share. A 10-seed σ̂ hinges on one powerlaw seed (D-046).
   - Budget fallback: SMK median `wall_s` > 10,800 s / runs → powerlaw 1001 to 1020 (D-046).
   - Check: the S2 `cpfa` control equals S1 `collected` per (distribution, seed) where S1 has a valid run. Any mismatch stops S2 as R2 (D-046).
   - Check: the S2 start config equals SW `qmap-sw` `collected` per (distribution, seed), on the same v6 build. Any mismatch stops S2 as R2 (D-068).
   - Budget fallback above: not expected to fire. 630 runs × 4.7 s is well under 10,800 s (Table 6b) (D-070).
   - Blocking: report-only, Δ_d split by the control's regime per seed (D-046).
   - Idea analyses (`prereg/idea_halo.json`, `prereg/idea_block_tour.json`, `prereg/idea_search_mode.json`) filter S2 rows to seeds 1001 to 1010, per their `seed_rules` and `seeds` keys. The halo and T6 `rows` keys do not filter by seed, so each analysis applies the filter itself (D-046).
   - On the SW base, `prereg/idea_search_mode.json` and `prereg/idea_block_tour.json` have no S2 rows: their factor is fixed or absent. They are re-issued as not run, with this reason. `prereg/idea_halo.json` is re-issued to name the SW base (D-067, D-068).
4. No-harm guard (D-023, D-045, D-047). For each distribution d:
   - Δ_d = mean `collected`(config) − mean `collected`(`cpfa` control), on the N_d tuning seeds.
   - (a) δ_d = 2 · σ̂_d · √(2/N_d), named `delta_d_S2`. σ̂_d = standard deviation (ddof 1) of the S2 control's `collected` over its N_d seeds (D-045, D-047).
   - A config is eligible only if Δ_d ≥ −δ_d for all 3 distributions.
   - (b) Collapse guard, powerlaw and clustered (D-047):
     - Collapse flag per run: `collected < X_d`. X_d = 0.6 · mean `collected` of the control runs of d with `share_pheromone` = 0. The factor 0.6 is post hoc on S1. The formula is fixed before S2.
     - b = seeds where the control is normal and the config collapses. c = the reverse.
     - Exact one-sided sign test: P(X ≥ b | n = b + c, p = 0.5) < 0.05 → ineligible. numpy or `math.comb` only (D-011).
   - Why (b): the mean guard trips only at about 9 flips of 18 normal clustered seeds, and gains on other seeds can mask it. The sign test trips at 5 (`results/reviews/S2_design_update.md` §3.1, D-047).
5. Pick: among eligible configs, the largest sum over 3 distributions of mean `collected`.
6. Tie: the config with fewer changes from the start values, then Table 6b row order.
   - Start values for this rule: `r_halo` 0, `q_map` 0, `t_res` 60 (D-070). Base attributes are not counted. Row order: factors in Table 6b order, levels low first (D-068).
   - Near-tie set, report-only: configs whose summed paired difference to the best has a 95 % bootstrap interval covering 0. Printed beside the pick. It never changes the pick (D-048).
7. No eligible `qmap` config: freeze the start values, D-row, root-cause memo.
   - On the SW base, "start values" means the Table 6b start config (`SwitchWithin` 1000 included) (D-068).
8. Main effects and two-factor interactions are reported, descriptive only. No improvement is claimed from tuning seeds (D-022).
   - Report-only, pre-registered: collapse count per config and distribution, and the `q_map` 0.5 vs 0 contrast on it, paired by seed, pooled over the other factors (D-049).
   - Also report-only: `collision_s` median, `share_pheromone` pooled, `near_pickup_target_share` (D-049). No schema change.
   - Also report-only: `n_switch_on_travel`, `n_map_arrivals`, `n_travel_pickups` per config, read from manifest `params` (D-056 path) (D-068).
   - One config serves all 3 distributions (F4). No per-distribution pick (D-068).
9. Freeze in a D-row before S3. Never re-tune on evaluation seeds.

### 6.4 Run layout

```
submodule_project/   (project root, D-087)
  runs/<set>/<runid>/            runid = <YYYYMMDD-HHMMSS>_<arm>_<dist>_s<seed>
    run.argos                    generated experiment file (seed, arm, distribution, stamps)
    results/                     created by the harness, vendor files land here
    stdout.log                   argos3 output
    manifest.json                rules/measurement.md §2.1 fields plus metrics
    forage_per_minute.csv        minute, collected
    queries.csv                  §5.1
    points.csv                   uploads (t_s, robot, x, y, kind), kind = visit | pickup, for replay (D-026)
  runs/<set>/configs.csv         one row per planned arm, CONFIG_COLUMNS of schema.py (D-033 a)
  mock/runs/<set>/<runid>/       same layout, runid starts MOCK_
  mock/runs/<set>/configs.csv    same file in every mock set (D-039)
  results/real/  results/mock/   outputs, one folder per kind (isolation rule below, D-038)
```

- Each run has its own working directory. Vendor result files append with no arm label (BCM §5.1). The directory isolates them.
- The harness parses the score line by the pattern `^\s*([0-9.]+), ([0-9.]+), (\d+)\s*$`, not by "last line".
- Library paths in `run.argos` are absolute, to `build_ours/` or `build_baseline/`.
- Isolation rule (D-038). The one place this rule is written:
  - An output's folder kind equals its input's kind.
  - Input kind: manifest `mock`, or the `runs.csv` `mock` column. `bench.csv` has no flag, so the criteria file `mock` key gives it.
  - Mixed kinds, or rows and criteria file of different kinds: refuse.
  - Mock writes only under `<project>/results/mock/`. Real writes only under `<project>/results/real/`.
  - `<project>` = the parent of the `tools/` folder of the running script. Scratchpad copies of `tools/` and `results/` still run.
  - The test uses the resolved path, so `results/mock/../real/` is caught.
  - It runs before any `mkdir` or write. A refusal exits 1 and leaves no file and no folder.
  - Code: one function in `tools/run_io.py`. Callers: `collect_runs.py`, `analyze.py` (set, `--headroom`, `--bench`), `invariance.py`, `report.py`.
  - A report page may show a stage of the other kind. Its title and the index table name that kind. Its file name carries the kind of its data (`_MOCK` only for mock data, D-020).
- `manifest.json` adds: `schema_version`, `mock`, `arm`, `distribution`, `seed`, `set`, `git_commit`, `git_dirty`, `lib_sha` (controller, loop functions, `map` (D-034 item 6, D-039), each 12 hex), `xml_sha`, `prereg_sha`, `nest_radius_xml`, `nest_radius_eff` (parsed from the log), `respawn`, `param_set`, `layout_sha`, `env` (machine, ARGoS 3.0.0-beta59, threads), `wall_s`.
- Recorder pin (M2 review N3, D-044):
  - New manifests pin the recorder inside `params`: `params.tool_sha` (`run_argos`, `make_runs`, `schema`, 12 hex each) and `params.tools_dirty`.
  - This is inside the contract. `params` is an open object (`tools/schema.py` `PARAM_KEYS`, "runs may add more"; `rules/measurement.md` §2.1).
  - No top-level manifest key and no `runs.csv` column is added. So it is not a schema change and nothing goes back to M1.
  - The 122 manifests written before M2-15 carry no recorder pin. They stay unedited. Their recorder is identified by `git_commit` only.
- Allowed manifest differences between kinds (M2 review N4, D-044):
  - `params.cpfa_attributes`: in mock and real manifests. Real: the attributes our build reads (`run_argos.py`). Mock: the same keys per arm (`make_mock_runs.py` `cpfa_attributes`) (N4 fix).
  - `params.mock_generator_seed`: the one mock-only key. It records the mock generator seed.
  - `params.tool_sha` and `params.tools_dirty`: in mock and real manifests (mock values carry the mock mark). Real: 33 of 33 SMK and S0v2 manifests (`results/reviews/M3_gate.md` "Pinning", C6 closed). All 4 keys sit inside the open `params` object, and all top-level keys stay equal in mock and real. So the one mock-only key is the allowed difference of the single contract.
  - As built at v6 (D-070, D-071): real `params` also carries 4 real-only report counters.
  - They are `n_travel_pickups`, `n_switch_on_travel`, `n_map_arrivals`, `map_outleg_ticks_sum` (D-056, D-064, D-068).
  - Example: `runs/S3/20261117-093445_qmap_random_s2001/manifest.json` lines 50-53.
  - Mock `qmap` manifests carry only `InformedSearch` in `cpfa_attributes`, not the 5 frozen attributes. `params` is open, so the contract holds.

### 6.5 Per-run summary schema (the single contract)

`results/<real|mock>/runs.csv`, one row per run. `schema_version = 2` (D-026). Mock and real write exactly these 45 columns (D-039).

| Column | Type | Meaning |
| --- | --- | --- |
| `schema_version` | int | 2 (D-026) |
| `mock` | int | 1 mock, 0 real |
| `run_id` | str | as §6.4 |
| `set` | str | `schema.SETS`: S0, S0det, S0v2, S1, S2, S3, S4, S5, SMK (D-039) |
| `arm` | str | `vendor`, `cpfa`, `qmap`, `qmap-<ablation>`, `qmap-s2c<NN>` (S2 config NN of Table 6b, values in manifest `params`, D-029). `SwitchWithin` sits in manifest `params` only, not in `configs.csv` (D-068). `SenseOnTravel` stays at its default 0 in S2 (D-070) |
| `distribution` | str | `random`, `powerlaw`, `clustered` |
| `seed` | int | |
| `collected` | int | score at 720 s |
| `sim_time_s` | float | from the score line |
| `complete` | int | 1 if 720 s was reached and the score line parsed |
| `code_commit` | str | git hash |
| `git_dirty` | int | `src/` only |
| `lib_sha_controller`, `lib_sha_loop` | str | 12 hex |
| `nest_radius_xml`, `nest_radius_eff` | float | F1 |
| `layout_sha` | str | hash of the initial food list |
| `n_departures` | int | nest departures, all branches |
| `share_fidelity`, `share_pheromone`, `share_map`, `share_random` | float | branch shares |
| `travel_s`, `search_s` | float | swarm totals of `travelingTime`, `searchingTime` |
| `n_queries` | int | map queries |
| `points_inserted` | int | |
| `nodes_total_end`, `leaves_total_end` | int | map size at 720 s |
| `ops_per_query_median` | float | `nodes_visited` |
| `ops_per_query_max` | int | `nodes_visited` |
| `us_per_query_median` | float | |
| `targets_reached_share` | float | |
| `collision_s` | float | vendor `collisions_in_seconds`, all arms (D-026) |
| `collected_4min`, `collected_8min` | int | collected at minutes 4 and 8 (D-026, D-027) |
| `near_pickup_target_share` | float | share of map targets within 0.6 m of an earlier pickup. Empty with no map query (D-026) |
| `n_crowd_switch` | int | hybrid spiral exits. Empty unless `search_mode` = `hybrid` (D-026) |
| `n_halo_dropped` | int | visit points dropped by the T5 halo. 0 when `r_halo` = 0 (D-033) |
| `n_giveup` | int | search give-ups, swarm total (D-035) |
| `n_spiral_start` | int | spiral starts (D-035) |
| `n_block_tour` | int | T6 block tours started. Empty unless `block_tour` = 1 (D-037, D-039) |
| `n_block_cells_reached` | int | T6 block cells reached over all tours, answer cell included. Empty unless `block_tour` = 1 (D-037, D-039) |
| `pickup_near_share_1m` | float | share of pickups within 1 m of an earlier pickup, from `points.csv` `kind = pickup` (D-030) |
| `pickup_near_prev_same_robot_share_1m` | float | same, but only the same robot's earlier pickups (D-030) |
| `wall_s` | float | |

- Columns that do not apply (cost columns in the baseline arm) are empty, not 0.
- v2 sends the slice back to MVP1: `schema.py`, `collect_runs.py`, `make_mock_runs.py` change, the mock is regenerated, and the M1 gate re-runs (D-026).
- `runs.csv` is the source of every number in the report (`rules/answering.md` §3).

### 6.6 Checks (`tools/check_runs.py`)

1. Every run directory has the 6 files. Columns match `tools/schema.py`.
2. `manifest.metrics.collected` equals the parsed score line. The score minus the last per-minute row is 0, or 1 to 3 as a WARN (a delivery in the final step, vendor `PreStep` logs minute 12 first). Any other gap is a FAIL (D-043, D-044). Check result path (D-051, D-052, D-053, M3 review B1): `check_runs.py --write-results` writes `check_result.json` per run. (a) The one mock gap run sits in mock S2 (`qmap-s2c90`), which no mock-chain analysis reads, so mock S0, S0det and S1 carry no gap and M1 exit 10 reads 3 complete distributions. (b) Every gate runs `check_runs.py --write-results` on each set, mock or real, before any analysis reads that set. (c) The pass filter applies to statistical readings only (headroom, S2, S3, S4). `invariance.py` compares every run of a pair with no filter and lists WARN runs in `warn_runs`, because a final-step WARN appears in both arms of a pair.
3. One root holds only `mock` = 1 or only `mock` = 0. A mix stops the check.
4. Set completeness: each (set, arm, distribution, seed) cell exists once. A missing cell is listed. A duplicate keeps the latest complete run.
5. `layout_sha` is equal across arms for each (distribution, seed) in S3 and S4.
6. All S3 runs share one `prereg_sha`, one `code_commit`, and `git_dirty` = 0.
7. Deliberate breakage at the M1 gate: a renamed column, a changed score and a mixed root each fail the check.
8. `n_block_tour` and `n_block_cells_reached` are both null or both set. When set, `n_block_cells_reached` ≤ 4 · `n_block_tour` (4 cells per tour, Figure 4c). No lower bound: an edge jump can end a tour early (D-039).

### 6.7 Analysis outputs (`tools/analyze.py`, `tools/report.py`)

| Output | Content |
| --- | --- |
| `fig_boxplot_3dist.png` | 3 distributions on one x axis. Gray box `cpfa`, colored box `qmap`. 50 points each, overlaid. % improvement and interval written above each pair |
| `fig_paired_diff.png` | mean paired difference per distribution, 95 % interval, zero line |
| `improvement.csv` | per distribution: means, medians, % improvement, interval, verdict, Wilcoxon p, Holm p, detectable size |
| `verdict.json` | `rules/measurement.md` §4.1: comparison, pairs, criteria file hash, the sha of `analyze.py` and of each helper that touches rows or pairs (M1 review B1, D-039) |
| `fig_cost_vs_arena.png` | from `bench.csv` (§5.2) |
| `fig_branch_shares.png` | departures per branch, both arms (mechanism) |
| `headroom.json` | `analyze.py --headroom`: Table 8 readings, σ per distribution, criteria and code shas. Mock: `results/mock/S1/headroom_MOCK.json` (D-039) |
| `invariance.json` | `invariance.py` root mode: each vendor and `cpfa` pair, pass count, code shas. Mock: `results/mock/S0/invariance_MOCK.json` (D-038, D-039) |
| `index.html` | one page with `skills/html-theme/theme.css`, linking the stage reports (D-020) |

- Wilcoxon: numpy only, normal approximation with tie correction, checked against one hand-worked example. No SciPy (D-011). The verdict does not depend on it (§6.2 item 4).
- Mock outputs carry "MOCK DATA" in every title and `_MOCK` in every file name.

## 7. Minimum viable product (MVP) ladder and milestones

Ladder: `.claude/CLAUDE.md` "System build phasing". Not restated.

```
Figure 6. Milestones (draft dates, presentation window opens 2026-11-30)

 M1 MVP1 shape ──> M2 MVP2 baseline slice ──> M3 map + bench ──> M4 tune + freeze ──> M5 eval + report
 by 11-14          by 11-18                   by 11-21           by 11-23            by 11-27
 mock end-to-end   invariance, headroom,      G1 benchmark,      S2 (1750-1820),    S3, S4 (600 runs),
                   S1 noise (90 runs)         qmap smoke runs    prereg commit       verdict, report
```

- Caption: Figure 6 shows the 5 gates in order. Why: no map code enters the simulation before the baseline harness and the headroom numbers exist.

Table 7. Milestones and exit criteria

| M | Phase | End-to-end cycle | Exit criterion (runnable) |
| --- | --- | --- | --- |
| M1 | MVP1 | `make_mock_runs.py` writes S0, S0det, S1, S2, S3 mock (428 runs, `configs.csv` per set) → `check_runs.py` → `collect_runs.py` → `invariance.py` (S0, determinism) → `analyze.py --headroom` (S1) → `analyze.py --set S3` → `analyze.py --bench` on the saved real `bench.csv` → `report.py`, 7 stages, `index.html` (D-039) | 428 mock runs pass. All MOCK outputs exist. The bench stage runs on real data, labelled REAL. The 3 deliberate breakages (§6.6 item 7) and the isolation probes (§6.4, D-038) fail. Exact list: `TASKS.md` "M1 exit" |
| M2 | MVP2 | `src/` copy builds → `make_runs.py` writes S0 and S1 → `run_argos.py` (one core, timeout) → check → analyze on real `cpfa` only | Determinism holds. S0: 15 of 15 pairs equal. S1: 90 runs pass the check unchanged. Headroom stage report: branch shares, travel and search split, σ per distribution. `analyze.py` lists the missing `qmap` arm and does not crash |
| M3 | MVP3 (core) | `visit_map` and hooks → benchmark (§5.2) → one `qmap` smoke run per distribution → check | `bench.csv` and `fig_cost_vs_arena.png` exist. A and B equivalence holds. G1 lines judged. 3 `qmap` smoke runs pass the same check. Switch off still passes S0 on the new build (S0v2). S0 already ran on v3, which holds the M3-05 hooks and T6 (`CHANGELOG.md`). So S0v2 tests every `src/` change after v3. Rule (M3 review N9): S0v2 tests the build in force at the `prereg/S2_tuning.json` commit (the S2 cut-off). Any `src/` change before that commit re-opens S0v2, and S0v2 re-runs on the new build. Cycle 1 tested `code_version` v4, `lib_sha` as in the S0v2 `cpfa` manifests (`runs/S0v2/*/manifest.json`, `results/real/S0v2/invariance.json`). v5 (T7, D-055) changed `src/` after that, so the v4 result no longer covers the build in force. S0v2 re-runs on v5 at the M3 cycle-2 gate (M3-13). As built at v6 (D-070, D-071): v6 changed `src/` again. S0v2 re-ran on v6 from clean commit `c2ff72c`, 15 of 15 (`results/real/S0v2/invariance.json`, `STATUS.md` 2026-11-17). No `src/` change after v3 → S0v2 repeats S0 on the same code and is reported as such (M2 review N12, D-044) |
| M4 | MVP3 | `prereg/S2_tuning.json` committed → one S2 factorial batch → pick → freeze D-row → `prereg/S3_eval.json` committed (D-029) | Tuning table with every config, Δ_d, eligibility and the pick (D-023). Frozen values in `DECISIONS.md`. Pre-registration committed before any S3 run |
| M5 | MVP3 | S3, then S4, then S5 if time → check → analyze → report | 300 S3 runs complete (G2). `verdict.json` committed. Root-cause memo per non-improving distribution (G3). S4 reported as sensitivity |

- MVP2 makes 2 tasks real: (1) the baseline run harness on real runs, (2) the invariance check. The `qmap` arm stays mock in MVP2.
- `visit_map` and the benchmark (U8, U9) are pure code with no simulator. They may start during M1 and M2.
- A schema change needed by real code sends that slice back to MVP1: bump `schema_version`, regenerate the mock.
- Schema v2 (D-026) is such a return. M1 reopens: the M1 tools take the v2 columns, the mock is regenerated, and the M1 gate re-runs before M2 opens.
- M2: `prereg/S1_headroom.json` carries the D-027 late-phase reading and the σ values the D-023 guard needs.
- M3: the benchmark carries the `rec_period` axis (D-028). SMK feeds the R4 and R13 fixed values of §6.3 item 2. T6 code, if built, must be ready at the S2 cut-off (D-029).
- M4: S2 is one batch, not rounds (D-029). R10 still applies: M3 not done by 2026-11-22 → S2 skipped, start values frozen.
- M4: the batch is 630 runs on 70 seed cells per config (D-046, D-070). `prereg/S2_tuning.json` carries the §6.3 item 4 guard (a, b) (D-047), the report-only near-tie set (D-048), and the report-only collapse count and `q_map` contrast (D-049). Read the SMK `wall_s` median before the commit (D-046 fallback).

Table 8. Headroom readings, pre-registered now (S1, baseline arm)

| Reading | Meaning | Action |
| --- | --- | --- |
| `share_random` ≥ 20 % of departures | the map replaces a frequent choice | keep the S2 `q_map` levels (§6.3, D-029) |
| `share_random` < 20 % | the map rarely fires with `q_map` = 0 | S2 keeps the `q_map` factor (D-029). Report the share |
| `search_s / travel_s` ≥ 2 | time goes to searching. Better search places pay | keep T1 |
| `search_s / travel_s` < 1 | time goes to travel. Far targets may cost score | `dist_cap` 3 m in every S2 `qmap` config (§6.3 item 2, D-029) |
| Late phase, report-only (D-027): per seed, late = `collected` − `collected_8min`, mid = `collected_8min` − `collected_4min`. Contrast = mean(mid − late) on Clustered minus the same on Random, 95 % bootstrap interval over 30 seeds | interval above 0: Clustered slows late more than Random, so a depletion phase exists inside 12 min. Covers 0: no Clustered-specific late phase | none. Cited by the root-cause memos (R5). Minutes 0 to 4 skipped: ramp-up from the nest |

## 8. Risks and kill conditions

Table 9. Risks

| ID | Risk | Response | Kill or switch condition (written now) |
| --- | --- | --- | --- |
| R1 | Simulation not deterministic for a fixed seed | M2 precondition check | Fails → stop, root-cause memo, no paired design until fixed |
| R2 | Switch off differs from vendor | §4.3 | Any mismatch → no S3 run until fixed |
| R3 | The map branch rarely fires (pheromone list rarely empty) | headroom gate, `q_map` | none |
| R4 | Far map targets lower a fixed-time count | nearest-first answers, `dist_m` logged | `targets_reached_share` < 50 % in SMK → `dist_cap` 3 m in every S2 `qmap` config (D-029) |
| R5 | No score gain. 12 min may stay in the early regime where the papers show no gain [S-IS-2, S-IS-4] | outcome does not matter (repo `CLAUDE.md`). G1 stands alone | `not resolved` or `worse` → root-cause memo, never a widened criterion |
| R6 | Quadtree bug | A fallback, same interface | A and B equivalence fails on 2026-11-21 → ship A, D-row |
| R7 | F1-b drop-off loop slows runs | wall time logged | S4 median run > 60 s → S4 reduced to 20 seeds, D-row |
| R8 | Clustered and Powerlaw drift to Random through respawn | stated in the report (F2-a) | none |
| R9 | Pairing is partial (shared random stream) | `layout_sha` check, stated limit | `layout_sha` differs across arms → stop S3, root-cause memo |
| R10 | Deadline: the window opens 2026-11-30 | M5 by 11-27 | M3 not done by 11-22 → S2 skipped, start values frozen, D-row |
| R11 | Vendor appends result files without an arm label | one working directory per run | none |
| R12 | SciPy not approved | numpy Wilcoxon | none |
| R13 | Reservations lock too much space | `t_res` expiry, `fallback_random` share logged | fallback share > 20 % in SMK → `r_res` 0.5 m in every S2 `qmap` config (D-029) |
| R14 | Map targets avoid food areas on Clustered, as in GCFA and ARPC | T5 halo factor, D-023 guard with δ_d from the S2 control at N_d (D-045, D-047), collapse guard (D-047), `near_pickup_target_share` read first in S2 (no S1 value) (D-050) | Clustered `worse` in S3 → root-cause memo cites `near_pickup_target_share`, the D-027 reading and the collapse count per arm (D-024, D-026, D-050) |
| R15 | One laid pheromone captures every robot without fidelity. Robots crowd and `collected` collapses on Powerlaw and Clustered. It carries most of σ (`results/real/S1/headroom_memo.md` §3.4) (D-050) | `q_map` factor. Collapse flag on `collected`. Paired collapse guard in S2 (§6.3 item 4b). Collapse count per arm in S3 (D-047, D-049, D-050) | S2: a config ineligible only by the collapse guard is reported as such. No eligible config → §6.3 item 7. S3: a distribution `worse` or `not resolved` → the root-cause memo cites the collapse count per arm (D-050) |

## 9. Design units for `product-manager`

Table 10. Units, size, order. pm phases and allocates them

| # | Unit | M | Size (days) | Depends on |
| --- | --- | --- | --- | --- |
| U1 | `pyproject.toml`, `tools/schema.py`, `check_runs.py` (§6.5, §6.6) | M1 | 1 | none |
| U2 | `make_mock_runs.py` (S1, S3 mock, marked MOCK) | M1 | 0.5 | U1 |
| U3 | `analyze.py` (bootstrap verdict, Wilcoxon, Holm) and figures | M1 | 1.5 | U1, U2 |
| U4 | `report.py` HTML page, stage-report links | M1 | 0.5 | U3 |
| U5 | `src/` copy, `patches/ours.diff`, CMake flag, switch plumbing, branch counters, logger | M2 | 1.5 | none |
| U6 | `make_runs.py` and `run_argos.py` (per-run directory with `results/`, absolute library paths, pattern parse, stamps) | M2 | 1 | U1 |
| U7 | Invariance and determinism script (§4.3) | M2 | 0.5 | U5, U6 |
| U8 | `visit_map` pure module: A and B behind one interface, shared query rule | M3 | 2 | none |
| U9 | `bench_visit_map`, synthetic generator, replay | M3 | 1 | U8 |
| U10 | Controller hooks (§4.2), `queries.csv`, `points.csv` | M3 | 1.5 | U5, U8 |
| U11 | Tuning driver and pick script (§6.3) | M4 | 0.5 | U6 |
| U12 | Pre-registration files and their self-check | M4 | 0.5 | U3 |
| U13 | Final figures, report, root-cause memos | M5 | 1.5 | U3, U4, runs |

- Sum: 14 person-days.

## 10. Open items

- Mission block lines: drafts in the hand-back report. pm writes them into `PLAN.md` after Fable logs them.
- Professor questions (optional owner action, before S3 only): which nest radius reading is graded (F1). Which parameter set is "original CPFA" for Powerlaw and Clustered (F3).
- ~~SciPy approval (§6.7).~~ Resolved: numpy only (D-011).
- ~~Whether ARGoS beta59 accepts unknown attributes on the vendor build. The S0 run answers it. If not, the vendor arm uses a copy of the experiment file without our attributes.~~ Closed: not tested. The vendor arm runs without our attributes (M2-04 static AC). Evidence: vendor `run.argos` files carry no added attribute (`results/reviews/M2_gate.md` §5). Record: M2-18 (M2 review N11, D-044).
- The memory crossover (§3.3) is inference. The benchmark measures it before G1 line 3 is judged.
