# Idea: `search_mode` at the map target (walk, spiral, hybrid)

- Phase 1 (this file, 2026-11-16): mechanism and analysis plan, written before any S2 run.
- Pre-registration: `prereg/idea_search_mode.json`. That file is the only source of the criteria.
- Protocol: D-022 (exploration, one batch, shared control). Data: the S2 factorial batch (D-029).
- No win is claimed from this exploration. Seeds 1001 to 1010 are tuning seeds (D-022).

## 1. Predictions in one table

Table 1. Predicted sign of each contrast on `collected`, per distribution (reasons in §3 and §4).

| Contrast | Random | Powerlaw | Clustered |
| --- | --- | --- | --- |
| H1: spiral minus walk | + (small) | + | − (small) |
| H2: hybrid minus spiral | + (small) | + (small) | + (may be near 0) |
| hybrid minus walk | report only | report only | report only |

- Most effects may read "unresolved" at 10 seeds. The batch has 10 seeds per cell (DESIGN.md Table 6b).
- Only map-target trips run a spiral (DESIGN.md §3.6 Scope row). Other trips are unchanged, so any effect is diluted.

## 2. Mechanism

```
Figure 1. One map-target trip under the three modes

             nest
              │  T1 travel to the nearest available cell (DESIGN.md 3.1)
              ▼
         map target ────────────────────────────────────────────┐
              │                                                 │
   walk       │ vendor correlated walk, drifts out of the box   │
   spiral     │ square spiral, gap 0.18 m, to half-side r_res   │
              │   ├─ food ──> RETURNING                         │
              │   ├─ give-up test (unchanged) ──> RETURNING     │
              │   └─ spiral end ──> vendor walk                 │
   hybrid     │ same spiral, but 2nd crowd event ──> vendor walk│
              └─────────────────────────────────────────────────┘

   box seen from above (r_res = 1.0 m)      2 r_res = 2.0 m
   ┌──────────────┐   spiral: no overlap, stays in the box
   │ ┌──────────┐ │   about 22 m of path, about 139 s (inference)
   │ │ ┌──────┐ │ │   walk: overlaps itself, but leaves the box
   │ │ │  T   │ │ │   hybrid: spiral until pushed off twice
   │ │ └──────┘ │ │
   │ └──────────┘ │
   └──────────────┘
```

- Caption: Figure 1 compares the three modes on one trip to a map target T. Why: the modes differ only in where the robot searches after arrival.
- Source of the shape and the numbers: DESIGN.md §3.6 Figure 4b and its table, `research/applied_vs_not.md` §5.

Table 3. Parts of the spiral and hybrid modes, and why each may matter.

| Part | What | Why it may matter |
| --- | --- | --- |
| Spiral | Square spiral outward, legs g, g, 2g, 2g, ..., g = 0.18 m [S-LP-3] | Sweeps a strip with no overlap. Strip 0.26 m = 2 × detection radius 0.13 m [S-LP-3] (inference, DESIGN.md §3.6) |
| Extent | Stops at half-side `r_res` | Stays inside the reserved disk in space, not in time (DESIGN.md §3.6) |
| Give-up | Vendor test, unchanged | Same give-up rate in all modes (DESIGN.md §3.6, inference) |
| Crowd event | `collisionFlag` true, no event in the previous 1.0 s | Merges one encounter into one event (DESIGN.md §3.6) |
| Switch | 2nd event since the spiral began → vendor walk | One event can be one robot passing (inference) |

## 3. Why each mode may help or hurt, per distribution

Facts used below:

- 256 resources always stand, with respawn (DESIGN.md §2 F2-a).
- Random: about 0.69 items per metre of fresh 0.26 m strip (`research/applied_vs_not.md` §5).
- Clustered: a vendor cluster is 8 items per side at 0.15 m, so 1.2 m wide (DESIGN.md §3.6).
- Clustered: 256 / 64 gives about 4 clusters, about 6 m² of about 97 m² (inference).
- Map targets are unvisited cells, nearest first from the robot at the nest (DESIGN.md §3.1).

Table 2. Help and hurt per mode and distribution.

| Distribution | Spiral helps when | Spiral hurts when | Prediction H1 |
| --- | --- | --- | --- |
| Random | The first item is found a little sooner, because no ground is swept twice | Rarely. Both modes find food within about 1.5 m of path (`research/applied_vs_not.md` §5) | + (small) |
| Powerlaw | A small cluster or single item lies within `r_res` of the target. The spiral cannot miss it. The find then starts site fidelity | The target lies in an empty gap, as on Clustered | + |
| Clustered | A cluster edge lies inside the box | The box is empty. The spiral holds the robot there for up to about 139 s. The walk would drift out and may reach a cluster | − (small) |

- The Grid-Based Complete Foraging Algorithm (GCFA) spirals at its targets. It lost to the central-place foraging algorithm (CPFA) on clustered layouts [S-LP-1].
- That paper blames visit counts, not the spiral [S-LP-1]. So the spiral link is inference.

## 4. Crowding (24 robots, 10 × 10 m)

```
Figure 2. Where spirals meet traffic

   early in the run                     later in the run
   ┌───────────────────────┐            ┌───────────────────────┐
   │                       │            │   S           S       │
   │        S S S          │            │                       │
   │       S (N) S  <- 24  │            │        (N)            │
   │        S S S   robots │            │                    S  │
   │                       │            │     S                 │
   └───────────────────────┘            └───────────────────────┘
   N = nest   S = a spiral at a map target
```

- Caption: Figure 2 shows spirals near the nest early and spread out later. Why: nearest-first answers place the first map targets beside the nest, where all robots pass.
- Source: query rule in DESIGN.md §3.1. The picture is inference, not a measurement.

Effects of crowding:

- A collision pushes a spiral robot off its path. The no-overlap gain is then lost (DESIGN.md §3.6 Figure 4b caption).
- A spiral robot steers back to its next step target. In traffic that may cost more collisions (inference).
- The hybrid leaves the spiral at the 2nd event. It then walks like the vendor robot. So H2 predicts hybrid ≥ spiral.
- H2 is largest early in the run (near the nest) and on Random and Powerlaw (inference).
- On Clustered, map targets lie between clusters, away from pheromone traffic. The switch may fire rarely there (inference).
- The 2023 bidirectional spiral paper found central delivery raised collisions with more robots [S-LP-3]. Our run is that central case: one nest, 24 robots.
- After `t_res` (60 s) a reserved box frees up. Another robot may then get a target inside a running spiral (`research/applied_vs_not.md` §5).

## 5. Link to the papers

Table 4. Papers and pages behind this idea, and what each gives it.

| Paper | What it says | Use here |
| --- | --- | --- |
| "Adaptive Multiple Distributed Bidirectional Spiral Path Planning" (key `mdbsa-spiral-2023`), Lu and Luna, Conference on Robots and Vision (CRV) 2023 [S-LP-3] | Square spiral, gap g = 0.18 m, detection 0.13 m (pp. 227 to 228). Central delivery raises collisions (p. 231) | Spiral shape. Crowd risk |
| Distributed deterministic spiral algorithm (DDSA), IROS 2016 [S-IS-9] | Deterministic spiral search for swarms. Listing only | Origin of the spiral tactic. Not read |
| Central-place foraging algorithm (CPFA) vs distributed deterministic spiral algorithm (DDSA), ICRA 2019 [S-LL-6] | The spiral algorithm wins in simulation. Outdoors the central-place foraging algorithm is as good or better (abstract) | Any spiral gain is simulation-only |
| Grid-Based Complete Foraging Algorithm (GCFA), arXiv 2026 [S-LP-1] | Spiral in each target cell. Loses to the central-place foraging algorithm (CPFA) on Clustered (PDF p. 7) | H1-clustered sign |
| Adaptive Repulsive Pheromone Clustering (ARPC), arXiv 2026 [S-IS-4] | Spirals at the target. Loses on Powerlaw | Spiral alone does not guarantee a gain |
| Site page `x_deprecated/site/projects/spiral-search.html` §6 and §9 (Korean twin of the page D-018 cites) | The research part beyond a replication is a mixed rule: switch from spiral to random walk on a crowding signal. The page marks it as inference. Its chart has no values yet | Origin of the hybrid idea (D-018). No number taken from it |

## 6. Risks

Table 5. Risks to the reading. IDs SM1 to SM8 are local to this idea.

| ID | Risk | Effect on the reading | Guard |
| --- | --- | --- | --- |
| SM1 | `q_map` = 0 cells fire the map rarely (DESIGN.md Table 9 R3) | Marginal contrast diluted | Interaction with `q_map` reported. `not_exercised` rule |
| SM2 | R13 fires before the batch, so `r_res` = 0.5 m | Spiral about 4 times shorter. The H1 reasons weaken | The memo records the `r_res` used |
| SM3 | The switch never fires | Hybrid equals spiral by construction | H2 reads `not_exercised`, not "contradicts" |
| SM4 | The switch fires on almost every trip | Hybrid equals walk. H2 becomes minus H1 | Switches per reached map trip reported |
| SM5 | The spiral's denser visit log pushes later targets away from finds | Harms Clustered through the map, not through the search | `near_pickup_target_share` reported |
| SM6 | The step-back rule after a push is not written in DESIGN.md | Extra collisions in the spiral arm | `collision_s` reported |
| SM7 | Wording mismatch: D-025 says "2 events in a 1.0 s window". DESIGN.md §3.6 says "2nd event since the spiral began, with a 1.0 s debounce" | Two different rules | The pre-registration follows DESIGN.md §3.6. Fable corrects the D-row |
| SM8 | The pick favors a mode by chance at 10 seeds | The conditional contrast is biased | It is descriptive only. Verdicts use the marginal contrast |

## 7. Phase 2 analysis plan

Input: `results/real/runs.csv` and `results/real/S1/headroom.json`. Saved outputs only. No run folder is read (D-013).

Steps:

1. Check that the blocking `needs_fields` item exists: the arm-to-levels map. If it is missing, stop and hand back.
2. Run `tools/check_runs.py` on the S2 root. Keep rows with `set` = S2, `arm` starting `qmap-s2c`, `complete` = 1.
3. Record the `r_res` and `dist_cap` values of the batch (from the S2 pre-registration or the D-row).
4. Join each row to its levels: `search_mode`, `r_halo`, `q_map`, `t_res`.
5. Build an array `collected[dist, mode, r_halo, q_map, t_res, seed]`, shape 3 × 3 × 2 × 2 × 2 × 10. List any empty cell.
6. A distribution with an empty cell gets the word `incomplete` for its marginal contrasts. Do not impute.
7. Invalid check: if all three modes give equal `collected` in all 240 triples, stop. No words, no kill. Write a root-cause memo.
8. Read `delta_d` = 2 · σ_d · √(2/10) per distribution from `headroom.json`.
9. Compute `n_map_reached` = `share_map` · `n_departures` · `targets_reached_share` per run. First confirm the denominator assumption in the pre-registration against `tools/collect_runs.py`.
10. Apply the `not_exercised` rule of the pre-registration, per hypothesis and distribution.
11. Per distribution and seed, average `collected` over the 8 other cells for each mode.
12. Compute `improvement_pct` and the mean paired difference for H1, H2 and hybrid minus walk.
13. Bootstrap: one `numpy.random.default_rng(20261116)`, 10,000 resamples of the seed index, contrasts in file order.
14. Write the verdict word per hypothesis with the sign-mirrored rule.
15. Evaluate the kill condition on exercised, complete distributions only. None evaluated: write `not_tested`. Keep it apart from the S2 pick.
16. Conditional contrast: read the pick's levels from `results/real/S2/pick.json`. No eligible pick: use the start values.
17. Compute the conditional contrasts and the 4 interaction rows. Descriptive only.
18. Diagnostics: `collision_s`, `n_crowd_switch` and switches per reached map trip, `near_pickup_target_share`.
19. Diagnostics: the three time segments from `collected_4min` and `collected_8min`, and `search_s / travel_s` per mode.
20. Write `results/real/ideas/search_mode/contrasts.csv`, `verdict.json` and `fig_search_mode_forest.png`.
21. `verdict.json` holds the sha256 of the pre-registration and of the analysis script.
22. Figure: one forest panel per contrast, 3 distributions, zero line, intervals, words written beside each point.
23. Append section 8 "Phase 2 result" to this file. Use the measured-result order of `rules/writing/style.md` §5.1.
24. One line beside the table: 6 hypotheses, no multiplicity correction, 10 seeds.

Execution:

- The phase-2 agent writes the script in `tools/` and hands it back.
- It runs only under "Allowed locally" in `~/.claude/CLAUDE.md`: saved CSV and JSON only, one core, `timeout 300`.
- The repo `CLAUDE.md` says the owner or the main session orders runs. The agent does not decide the run.

## Sources

IDs follow the project's existing source tables. Rows are copied from `research/lu_papers_p2.md` and `research/informed_search_survey.md`.

[S-LP-1] A Visitation Grid for Complete Coverage Foraging in Robot Swarms | https://arxiv.org/pdf/2605.21947 | published: 2026-05-21, arXiv v1 | accessed: 2026-11-16 | type: paper | note: PDF pages 2 to 8 read as page images. Section text also via a fetch summary of https://arxiv.org/html/2605.21947

[S-LP-3] Adaptive Multiple Distributed Bidirectional Spiral Path Planning for Foraging Robot Swarms | https://par.nsf.gov/servlets/purl/10591790 | published: 2023, CRV 2023 pp. 225 to 232 | accessed: 2026-11-16 | type: paper | note: ScholarWorks accepted manuscript, all 9 PDF pages read as page images

[S-IS-4] Adaptive Repulsive Pheromone Clustering for Foraging Robot Swarms | https://arxiv.org/abs/2608.16822 | published: 2026-08-17, arXiv v1 | accessed: 2026-11-12 | type: paper | note: PDF pages 4 to 12 read as page images in the survey

[S-IS-9] A distributed deterministic spiral search algorithm for swarms | https://researchr.org/publication/FrickeHGTM16 | published: 2016, IROS 2016 pp. 4430 to 4436, DOI 10.1109/IROS.2016.7759652 | accessed: 2026-11-12 | type: aggregator | note: search snippet of the listing only

[S-LL-6] Comparing Physical and Simulated Performance of a Deterministic and a Bio-inspired Stochastic Foraging Strategy for Robot Swarms | https://api.openalex.org/works/doi:10.1109/ICRA.2019.8794240 | published: 2019-05, ICRA 2019 pp. 9285 to 9291 | accessed: 2026-11-11 | type: aggregator | note: OpenAlex abstract
