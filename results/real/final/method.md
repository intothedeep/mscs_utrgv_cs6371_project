# Method

```
Figure 1. Server and robot query flow, one trip

 robot (at nest)                          server (visit map)
 ───────────────                          ──────────────────
 upload buffer of visited points ───────> insert points (quadtree, O(depth))
                                          |
 ask: "nearest available region?" ──────> best-first search, skip nodes
   (robot position, time now)               where a_min > now
                                          |
                                          reserve cells within 1.0 m,
                                          for t_res = 60 s
 <────────────── map target (centre of one 0.3125 m cell)
 drive toward target; vendor switch test runs on the way
   about 97 % switch to search before arrival
 search, return
   none available ──> fall back to the vendor random wall point
```

Figure 1 shows the two server calls. The robot uploads visited points at the nest. The robot then asks for one target. Why: the baseline sends robots to random wall points, so they search the same ground again.

With `SwitchWithin` 1000, the map target gives a direction only. About 97 % of map trips start searching before they arrive (166.24 of 171.48 queries per run end on the way, S3 clustered, means per run). Source: `results/real/S3/root_cause_numbers.json` `trip_table.S3|qmap|clustered`.

## 1. The problem

- A swarm of robots forages around one central nest.
- Each robot walks, finds food, and returns the food to the nest.
- In the baseline, a robot without information picks a random wall point as its next target.
- A robot does not know which ground other robots already searched.
- So robots search the same space again, and the swarm collects less food in a fixed time.
- The professor also asks that the method stays cheap when the swarm and the arena grow.

Mission: find ground no robot has searched, so the swarm collects more in 12 minutes. Keep server cost small as swarms and arenas grow.

## 2. The baseline and the student grid

Baseline: the Central-Place Foraging Algorithm (CPFA), the professor's code at commit `9480f2e`, unchanged.

- A robot leaves the nest and takes a target.
- The target comes from site fidelity (it returns to its last food site), from a pheromone trail, or from a random wall point.
- The random wall point is used only when the pheromone list is empty.
- An uninformed robot switches to searching after about 1 to 2 m of travel (an estimate, not a measured value: the architect review reads about 0.7 m). So a new target alone is rarely reached.
- Food is sensed only while searching, every 0.5 s, within a radius of 0.13 m.
- Every pickup respawns one resource at a uniform point.

The student grid is the Grid-Based Complete Foraging Algorithm (GCFA) visitation grid.

| Item | Student grid | Our method |
| --- | --- | --- |
| Cells | n = 12 per side, 144 counters | region quadtree, cells down to 0.3125 m |
| Region side at 80 m arena | 6.7 m | 0.3125 m to 80 m, adaptive |
| Reservation | none | yes |
| Grows with | nothing, but regions are coarse | the visited boundary |

At equal resolution (cell side 0.3131 m, 255 per side) the student grid needs 65,025 counters (255²) at an 80 m arena. The professor names this limit. Source: `results/real/bench/bench.csv`, `grid_eq` at 80 m (260,100 bytes).

## 3. Our method

The method has three parts: the visit map, the reservation, and the availability rule.

The measured gain path is a fourth effect: `q_map` makes a robot without site fidelity skip the pheromone branch. In code, `SetTargetPheromone()` returns early when the map target is taken (`CPFA_controller.cpp:584`, `:850`). So the robot does not follow a pheromone trail. The gain sits on seeds where the baseline collapses under pheromone recruitment and `qmap` does not (`results/reviews/project_end_architect.md` §3.1). That link is an inference.

### 3.1 Region quadtree visit map

```
Figure 2. Region quadtree, 10 m root, minimum leaf 0.3125 m, depth 5

 root 10 m [a_min = -inf]
  ├─ NW 5 m  leaf, never visited            <- one node for 25 m²
  ├─ NE 5 m  [a_min = -inf]
  │    ├─ 2.5 m leaf, never visited
  │    ├─ 2.5 m leaf, fully visited, merged  <- one node again
  │    └─ ... down to 0.3125 m leaves
  ├─ SW 5 m  leaf, never visited
  └─ SE 5 m  [a_min = 412] ...

 node = { first_child, t_last, t_res_until, a_min }   16 bytes
 a_min = smallest avail_at in the subtree
```

Figure 2 shows that never visited and fully visited space stay as large nodes. Only the visited boundary splits down to sensing size. Why: cell size follows the robots' paths, so memory does not grow with arena area.

- Each cell keeps two times: `t_last` (last visit) and `t_res_until` (end of reservation).
- Insert descends from the root to the minimum leaf and costs O(depth). Depth is 5 at 10 m and 8 at 80 m.
- The robot logs a point every `rec_period` = 2 s while searching. The buffer holds at most 100 points.
- Four sibling leaves that are all unavailable for good merge into their parent.

### 3.2 Reservation

- The server picks a target cell and reserves every minimum cell within `r_res` = 1.0 m of it.
- The reservation lasts `t_res` seconds.
- Why: a reserved disk changes the answers of the next robots, so it acts at the query. Robots rarely reach the reserved disk. The disk works as a heading spreader, not as a protected search area.

### 3.3 Availability rule

- Availability key: `avail_at = max(t_last + T_stale, t_res_until)`.
- A region is available when `avail_at <= now`.
- `T_stale` is infinity. A visited cell never becomes available again inside one run.
- Why: a visited cell refills about once per 2,900 s (an inference, DESIGN.md §3.1), which is longer than a 720 s run.
- The query returns the available minimum cell with the smallest Euclidean distance to the robot.
- Ties go to the lowest row index, then the lowest column index.
- Cells inside the nest exclusion disk, or outside the forage range, are never answers.
- No available cell: the robot uses the vendor random wall point, and the server logs it.

### 3.4 What the four tuned settings do

| Setting | What it does | Why |
| --- | --- | --- |
| `q_map` | A robot without site fidelity takes the map target with probability `q_map`, before the pheromone branch. At 0 the map replaces only the random branch | The random branch may rarely fire while pheromones are active |
| `SwitchWithin` | Distance limit for the vendor switch to searching on the out leg. A value of 1000 means "switch anywhere": the vendor switch test runs on the whole out leg | The screen winner. A map target gives only a direction, and most map trips switch before arrival |
| `RHalo` | Food halo radius. At a pickup, the buffered visit points within `RHalo` of the pickup are dropped, and the pickup point is not inserted | Ground near a find is not searched out. The halo clears only the robot's own buffer since its last upload. Points that other robots uploaded near the find stay in the map |
| `TRes` | Reservation time in seconds | Planned to cover travel plus the first search. Almost no robot arrives, so the time acts on the next robots' answers |

The code adds a flag `isMapTarget`, so the informed walk does not turn on at the target. With `InformedSearch` = 0 the code runs exactly as the vendor code. An invariance check compares the two builds.

## 4. Frozen values

The S2 tuning batch picked configuration `qmap-s2c07` (decision D-071). Its attributes are frozen for S3 and S4.

| Attribute | Frozen value |
| --- | --- |
| `InformedSearch` | 1 |
| `SwitchWithin` | 1000 |
| `RHalo` | 0.6 (m) |
| `QMap` | 0.5 |
| `TRes` | 60 (s) |
| Code version | v6 |

- Defaults not written: `SenseOnTravel` 0, `SearchMode` walk, `BlockTour` 0, `ArriveRadius` 0.
- Fixed in the code: minimum cell `s_min` = 0.3125 m, `rec_period` = 2 s, `T_stale` = infinity, `r_res` = 1.0 m.
- Source files: `prereg/frozen_qmap.json`, `prereg/params_qmap_frozen.json`.
- Tuning seeds carry no claim (D-022). The claim comes from S3 on seeds 2001 to 2050.

## 5. Evaluation protocol

| Item | Value |
| --- | --- |
| Arena | 10 × 10 m |
| Robots | 24 |
| Run length | 12 min (720 s) |
| Resources | 256, with respawn on pickup |
| Distributions | random, powerlaw, clustered |
| Arms | `cpfa` (control, `InformedSearch` 0) and `qmap` (frozen) |
| Seeds | 2001 to 2050, the same seeds in both arms |
| Pairs | 50 paired seeds per distribution |
| Runs | 3 × 50 × 2 = 300 per set |
| Metric | `collected` at 720 s |

- Both arms run our build v6. The `cpfa` arm stands for the vendor baseline after the invariance checks passed.
- Improvement: `100 * (mean_qmap - mean_cpfa) / mean_cpfa`, in percent, per distribution over the paired seeds.
- Interval: 95 % percentile bootstrap, resampling the seed index, 10,000 resamples. One index matrix serves both arms.
- Bootstrap seed: 20261120 for S3 and 20261121 for S4.
- Decision rule, one rule only:
  - `improves`: the interval low end is above 0.
  - `worse`: the interval high end is below 0.
  - `not resolved`: otherwise.
- A distribution with fewer than 50 passing pairs gets the word `incomplete`.
- Each distribution has its own interval. There is no adjustment across distributions.
- The decision rule is fixed before any S3 run (decision D-072, `prereg/S3_eval.json`, `prereg/S4_eval.json`).

### 5.1 S4 sensitivity nest

The code multiplies the nest radius in the experiment file by 1.82 (`sqrt(log2(10))`). So two readings of "nest radius 0.25 m" exist.

| Set | Role | `NestRadius` in the file | Effective radius |
| --- | --- | --- | --- |
| S3 | primary | 0.25 | 0.456 m |
| S4 | sensitivity | 0.137 | about 0.25 m |

- S4 uses the literal 0.25 m geometry. It runs the same 300 runs on the same seeds.
- The nest radius also sets the food exclusion zone. So S4 layouts differ from S3 layouts for the same seed.
- S4 numbers are compared within S4 only.
- S4 is reported beside S3. It never replaces an S3 verdict.
