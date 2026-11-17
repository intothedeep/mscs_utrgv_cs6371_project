# CHANGELOG: code versions of `src/` (`CODE_VERSION` in `src/source/CPFA/CPFA_loop_functions.cpp`)

Rule: `rules/measurement.md` §2.2. Raise the constant by hand together with a row here.

| Version | Date | What changed | Runs affected |
| --- | --- | --- | --- |
| v1 | 2026-11-16 | M2-01 to M2-03. `src/` copied from vendor commit `9480f2e`. Switch `InformedSearch` (default 0) and the Table 6 parameters read with defaults. Run logger writes `queries.csv` and `points.csv`. `IS_METRICS` line at run end. `layout_sha` stamp. | no ARGoS run |
| v2 | 2026-11-16 | M3-05. Hooks of DESIGN §4.2 inside `if(InformedSearch)`: record, upload, choose, travel, reset, `isMapTarget`, `SetMapTarget()`, `q_map` stream, T5 halo, T4 spiral and hybrid. New library `InformedSearchMap` (`visit_map.cpp`). | no ARGoS run. Bench runs before v3 (M3-03, M3-07): see `results/real/bench/` |
| v3 | 2026-11-16 | D-037. T6 `block_tour` (1 = tour the 2 x 2 block along `SpiralPath` gap s_min to s = 3 s_min, 0.08 m steps, last clamped, then walk). `BlockTour` throws unless 0 or 1, `walk` and `RRes` >= 0.442 m. `IS_METRICS` gains `n_block_tour`, `n_block_cells_reached` (0 when `block_tour` 0). Bench axis (not T6): synthetic input at `rec_period_s` 2, 8 and 25 (D-028, D-036). | Bench and G1 re-run on v3 (`results/real/bench/`, STATUS.md v3 line). M2 gate (M2-10): all 105 `cpfa` runs, switch off: S0 `cpfa` 15, S1 90. Manifests carry `code_version` v3, `code_sha` `bed698b08f4c`, `git_commit` `5d42dd1` (`results/reviews/M2_gate.md` §5). The 17 vendor runs (S0det 2, S0 vendor 15) carry `code_version` vendor |
| v4 | 2026-11-16 | M3-06: `qmap` map query rows fill the cost columns (`nodes_visited`, `nodes_total`, `leaves_total`, `points_inserted_total`, `query_us`), target and `reached` (1 on arrival, 0 when the trip or run ends); `visit_map.h` `LeafCount`. Added RNG lines unchanged (3, all inside `if(InformedSearch)`). `patches/ours.diff` regenerated (v3 diff kept as `patches/x_ours_v3.diff`). | S0v2 at the M3 gate tests switch-off invariance on v4 (M3 exit 6). |
| v5 | 2026-11-16 | D-055. T7 `sense_on_travel` (attribute `SenseOnTravel`, 0 or 1, default 0, other values throw). With 1, a robot on a map trip runs the vendor food check (`SetHoldingFood`) every 0.5 s. A find takes the vendor pickup path, drops the map target and ends its `queries.csv` row with `reached` 0. The elapsed trip time is booked as travel, not search. `IS_METRICS` gains `n_travel_pickups` (0 when off). Added RNG lines unchanged (3, all inside `if(InformedSearch)`). `patches/ours.diff` regenerated (v4 diff kept as `patches/x_ours_v4.diff`). | Not run yet. Switch-off invariance on v5 is a re-check at the gate. |

## Tools changes since v2 (`tools/`, not `CODE_VERSION`)

`tools/` has no version constant. Manifests pin the run code (`code_sha`, `lib_sha`). The 122 saved runs do not pin the recorder `tools/run_argos.py` (M2 review N3). From M2-15 on, new manifests carry `params.tool_sha` and `params.tools_dirty` (contract question closed by M2-19, `DESIGN.md` §6.4).

| Date | What changed | Decision | Runs affected |
| --- | --- | --- | --- |
| 2026-11-16 | Schema v2: `points.csv` gets `kind`. `runs.csv` gets `collision_s`, `collected_4min`, `collected_8min`, `near_pickup_target_share`, `n_crowd_switch`. Manifests carry `schema_version` 2 | D-026, D-030 | all 122 real runs and the 428 mock runs |
| 2026-11-16 | `schema.RUNS_COLUMNS` grows to 45 columns: `n_block_tour`, `n_block_cells_reached` after `n_spiral_start` (T6). `METRICS_KEYS` gains the same 2 keys | D-037, M1-13 | same as above |
| 2026-11-16 | `tools/check_runs.py`: score minus the last per-minute row in [0, `FINAL_STEP_GAP_MAX` = 3] is a WARN, else FAIL. `schema.py` unchanged by this rule. Diff `5d42dd1`..`caad2a3` holds this rule only (`results/reviews/M2_gate.md` N5) | D-043, D-044 | 5 of 122 real runs carry a gap (S1 1, S0 2, S0det 2). Checked runs unchanged |

## Invariance evidence

| Check | Result |
| --- | --- |
| Switch off equals vendor (`prereg/S0_invariance.json`) | Measured on v3 (M2 gate, S0): `results/real/S0/invariance.json`. Measured on v4 (M3 gate, S0v2): `results/real/S0v2/invariance.json`, 15 of 15 on 2 builds; re-measured on a clean committed tree at the M3 cycle-2 gate (M3 review N10, N12). Reviewer recheck: `results/reviews/M2_gate.md` §5 "Invariance is real". Output clause met at the M2-17 re-run (N1, `results/reviews/M2_gate.md` C2.4). Static check, before the run: `grep '^+.*\(RNG->\|CreateCategory\)' patches/ours.diff` finds 3 lines, each inside an `if(InformedSearch)` block (`StartUninformedSearch`, `SetUpInformedSearch`, `DrawQMap`). `grep "^-[^-]" patches/ours.diff` lists 4 lines: 3 whitespace-only and the CMake link line `Nest)`. No vendor line of `Returning()` or `SetRandomSearchLocation()` is removed. |
