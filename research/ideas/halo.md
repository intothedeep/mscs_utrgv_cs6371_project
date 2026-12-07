# Idea T5: food halo (`r_halo`)

- Status: phase 1 (pre-registration written). No run has read this idea yet.
- Pre-registration: `prereg/idea_halo.json`. It holds the rule. This file explains it.
- Decisions: D-022 (exploration protocol), D-024 (halo as a candidate), D-029 (one S2 factorial batch), D-030.
- Scope: exploration on tuning seeds 1001 to 1010. No win is claimed from it (D-022).

## 1. Result first

- Hypothesis per distribution:

| Distribution | Sign | One-line reason |
| --- | --- | --- |
| Clustered | + | Cluster cells stay available to map robots |
| Powerlaw | + | Isolated items near dense groups stay reachable |
| Random | − | Reopened ground holds no extra food |

- Decision: 95 % paired bootstrap interval of the halo main effect on `collected`, per distribution.
- Clustered leads the idea reading. The halo exists for the clustered failure (R14).
- Every reading closes the exploration. No extra runs follow.
- The frozen `r_halo` comes from the `DESIGN.md` §6.3 pick alone.

## 2. Mechanism

```
Figure 1. One trip with a pickup, r_halo = 0 vs r_halo = 0.6 m

 r_halo = 0                               r_halo = 0.6 m
 buffer:  v v v v v v P                   buffer:  v v v . . . P
                                                          └─ visits within 0.6 m of P dropped
 server inserts: v v v v v v P            server inserts: v v v      (P logged in points.csv,
                                                                       not inserted)
 map near the cluster:                    map near the cluster:
   ▓▓▓▓▓                                    ▓▓
   ▓▓P▓▓   cluster cells "visited"          ▓  P     cluster cells still available
   ▓▓▓▓▓                                         
 next map robot: sent to far frontier     next map robot: may be sent into the cluster
```

- Caption: Figure 1 compares what the server stores after one trip, without and with the halo. Why: visit points inside a cluster close its cells, so the nearest-available query sends robots away from food.
- v = visit point, P = pickup point, ▓ = cell not available.

Steps (`DESIGN.md` §3.1 steps 1 and 2):

1. The robot logs a visit point every `rec_period` (2 s) while searching.
2. At a pickup, it drops every buffered visit point within `r_halo` of the pickup.
3. It uploads the buffer at the nest. The server inserts visit points only.
4. With `r_halo` = 0, the server also inserts the pickup point.

Why 0.6 m: half the side of a vendor Clustered cluster. 8 items × 0.15 m spacing = 1.2 m (`DESIGN.md` §3.6).

## 3. Why it may help or hurt

| Distribution | Help path | Hurt path |
| --- | --- | --- |
| Clustered | Cells around a find stay open. Map robots go back into the cluster, not to empty corners | A depleted cluster stays open. Respawn is uniform, so it will not refill (inference) |
| Powerlaw | Ground near isolated items next to dense groups stays open | Groups of 1 or 2 items get a 0.6 m halo of mostly empty ground (inference) |
| Random | None expected. Food is not denser near a find | Nearest-first pulls map robots onto reopened, searched ground (inference) |

Limits that shape the size:

- Scope: the halo drops only this trip's buffer. Other robots' points near the cluster stay.
- So a cluster closes when a robot searches near it and finds nothing. That is limit 3, self-correcting.
- Route: the halo changes the score only through map targets.
- At `q_map` = 0 the map fires only when the pheromone list is empty (R3). So the effect may sit at `q_map` = 0.5.
- Pull: a reservation (`r_res` = 1.0 m) blocks other robots near a target for `t_res` only.
- The target cell sits at the halo edge, not on the pickup. One cluster holds many overlapping halos.
- So reservations limit crowding only for `t_res` (60 or 120 s). The `t_res` stratum shows it (inference).
- Site fidelity and pheromone already return robots to clusters. The halo adds only the map route. Expected size is small (inference).

## 4. Link to the papers

- Grid-Based Complete Foraging Algorithm (GCFA) lost on Clustered [S-LP-1].
  - Its last 10 % on Clustered took 680.7 s vs 593.5 s for the central-place foraging algorithm (CPFA), Table III [S-LP-1].
  - Stated cause: "Cells near resource clusters accumulate high visit counts, reducing their likelihood of being selected" (PDF p. 7) [S-LP-1].
  - Robots went "to empty corners of the arena rather than persisting at known cluster sites" (PDF p. 7) [S-LP-1].
- Adaptive Repulsive Pheromone Clustering (ARPC) lost on Powerlaw [S-IS-4].
  - Last 10 % on Powerlaw: 1021.1 s vs 774.8 s, −31.79 % [S-IS-4].
  - Stated cause: "Isolated resources near dense clusters can fall inside repulsive zones" (Section 6.2) [S-LP-2].
- Both papers lose for one reason: visited-space memory pushes robots away from food (`research/lu_papers_p2.md` §2 T-A). The halo answers that reason (inference).
- Timing caveat: Adaptive Repulsive Pheromone Clustering (ARPC) gains after 60 % or 80 % collected (p. 9) [S-LP-2].
- Its conclusion says gains are "not limited to the endgame phase" (p. 12) [S-LP-2] [CONFLICT].
- Our runs keep 256 items standing (respawn, D-007). So the papers' sparse tail may never come in 12 minutes (R5).

## 5. Risks

| ID | Risk | What shows it |
| --- | --- | --- |
| H1 | Mission reading. The halo keeps searched ground "available". That is not literal "ground no robot has searched" | D-024 logs the reading: ground with food is not searched out, so it serves "collect more in 12 minutes" (D-003). The report must state this reading next to any halo number |
| H2 | No engagement. Code drops no point, or the map rarely fires | `n_halo_dropped` (needs field), `share_map`, `n_queries` |
| H3 | Pheromone duplicate. Halo targets land where pheromone already sends robots | `near_pickup_target_share` up, `collected` flat (inference) |
| H4 | Depleted cluster stays open | late segment (`collected` − `collected_8min`) lower with halo on Clustered |
| H5 | Selection bias at the pick | `halo_at_pick` is report-only. The pick uses the same 10 seeds |
| H6 | Small n | 10 seeds give a coarse interval. The D-023 allowance is printed as a scale |
| H7 | Schema lag | `tools/schema.py` is still version 1 on 2026-11-16. Diagnostic columns may be missing |

## 6. Phase 2 analysis plan

Inputs: `results/real/runs.csv` (set S2), `runs/S2/<runid>/points.csv` (checks only), the config map (`needs_fields` item 1), `results/real/S1/headroom.json` (σ_d).
Script: `tools/ideas/analyze_halo.py`, numpy only, saved outputs only.
The analysis agent writes it. The main session runs it with `OMP_NUM_THREADS=1 timeout 300 uv run python`.
Output folder: `results/real/S2/`.

```
Figure 2. Phase 2 steps

 runs.csv ─> 1 filter ─> 2 checks ─> 3 pairs ─> 4 d_s ─> 5 bootstrap ─> 6 verdict
                              │                                │
 points.csv ─────────────────>┘ (checks only)        7 strata, pick, specificity
                                                     8 diagnostics ─> 9 output
```

- Caption: Figure 2 shows the order of the phase 2 steps. Why: checks run before any number, so a broken batch gives no verdict.

1. Filter `runs.csv` to `set` = S2 and `arm` = `qmap-s2c<NN>`. Join the config map on NN. Drop `cpfa` and the T6 config.
2. Checks.
   - Every run has `schema_version` = 2, `mock` = 0, seed in 1001 to 1010.
   - Each (config, distribution, seed) appears once with `complete` = 1.
   - `layout_sha` is equal across the 24 configs per (distribution, seed). Flag any mismatch (R9).
   - `points.csv` has `kind` = pickup rows in a sample of runs. Report, no number.
3. Form the 12 matched pairs per (distribution, seed). Equal `search_mode`, `q_map`, `t_res`. `r_halo` 0.6 vs 0.
4. Per seed: d_s = mean of the 12 differences in `collected`. Drop a seed with any invalid pair. Fewer than 8 valid seeds: incomplete.
5. Bootstrap with `numpy.random.default_rng(20261112)` (the S1 value). Use 10,000 resamples of the seed index. Take the 95 % percentile interval of mean(d_s).
6. Give the verdict per distribution by the sign rule. Then give the idea reading. Print pct and δ_d beside it.
7. Report-only contrasts.
   - Strata. The same statistic inside each `q_map`, `search_mode` and `t_res` level.
   - Interaction. d_s at `q_map` 0.5 minus d_s at `q_map` 0.
   - At the pick. The pair at the pick's other levels, labelled biased. Fallback levels are `walk`, `q_map` 0, `t_res` 60.
   - Specificity. Clustered minus Random, Powerlaw minus Random. Resample each distribution independently.
8. Diagnostics, same pairing and bootstrap.
   - `near_pickup_target_share` uses pairs with both values only. Print usable pairs per seed and per `q_map` level.
   - `pickup_near_share_1m`, `pickup_near_prev_same_robot_share_1m`.
   - Segments: early = `collected_4min`, mid = `collected_8min` − `collected_4min`, late = `collected` − `collected_8min`.
   - `points_inserted`, `share_map`, `n_queries`, `targets_reached_share`. `points_inserted` is not an engagement check.
   - Engagement: sum of `n_halo_dropped` per distribution. Missing column: label `engagement_unverified`.
9. Output.
   - Write `results/real/S2/idea_halo.json` with the prereg sha256 and the script sha256.
   - Check kill conditions K1 to K4 in the prereg.
   - Append "Phase 2 results" to this file. Order: conclusion, data, steps, table, reading per case.

## Sources

Reused rows, copied from `research/lu_papers_p2.md` Sources.

[S-IS-4] Adaptive Repulsive Pheromone Clustering for Foraging Robot Swarms | https://arxiv.org/abs/2608.16822 | published: 2026-08-17, arXiv v1 | accessed: 2026-11-12 | type: paper | note: PDF pages 4 to 12 read as page images in the survey
[S-LP-1] A Visitation Grid for Complete Coverage Foraging in Robot Swarms | https://arxiv.org/pdf/2605.21947 | published: 2026-05-21, arXiv v1 | accessed: 2026-11-16 | type: paper | note: PDF pages 2 to 8 read as page images. Section text also via a fetch summary of https://arxiv.org/html/2605.21947
[S-LP-2] Adaptive Repulsive Pheromone Clustering for Foraging Robot Swarms | https://arxiv.org/pdf/2608.16822 | published: 2026-08-17, arXiv v1 | accessed: 2026-11-16 | type: paper | note: PDF pages 9 and 12 read as page images. Section 4.1 and 6.2 lines via a fetch summary of https://arxiv.org/html/2608.16822

## open_questions:

- Adaptive Repulsive Pheromone Clustering (ARPC) gain timing: p. 9 vs p. 12 of [S-LP-2] [CONFLICT]. Carried from `research/lu_papers_p2.md`.
- Largest Powerlaw group width: 8 items is inference, not traced in the code (`research/applied_vs_not.md` §4.2 P2).
