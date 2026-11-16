# CHANGELOG: code versions of `src/` (`CODE_VERSION` in `src/source/CPFA/CPFA_loop_functions.cpp`)

Rule: `rules/measurement.md` §2.2. Raise the constant by hand together with a row here.

| Version | Date | What changed | Runs affected |
| --- | --- | --- | --- |
| v1 | 2026-11-16 | M2-01 to M2-03. `src/` copied from vendor commit `9480f2e`. Switch `InformedSearch` (default 0) and the Table 6 parameters read with defaults. Run logger writes `queries.csv` and `points.csv`. `IS_METRICS` line at run end. `layout_sha` stamp. | none yet (no run) |
| v2 | 2026-11-16 | M3-05. Hooks of DESIGN §4.2 inside `if(InformedSearch)`: record, upload, choose, travel, reset, `isMapTarget`, `SetMapTarget()`, `q_map` stream, T5 halo, T4 spiral and hybrid. New library `InformedSearchMap` (`visit_map.cpp`). | none yet (no run) |
| v3 | 2026-11-16 | D-037. T6 `block_tour` (1 = tour the 2 x 2 block along `SpiralPath` gap s_min to s = 3 s_min, 0.08 m steps, last clamped, then walk). `BlockTour` throws unless 0 or 1, `walk` and `RRes` >= 0.442 m. `IS_METRICS` gains `n_block_tour`, `n_block_cells_reached` (0 when `block_tour` 0). Bench: synthetic input at `rec_period_s` 2, 8 and 25 (D-028, D-036). | none yet (no run) |

## Invariance evidence

| Check | Result |
| --- | --- |
| Switch off equals vendor (`prereg/S0_invariance.json`) | not measured. Needs the S0 run (M2-06). Static check only: `grep '^+.*\(RNG->\|CreateCategory\)' patches/ours.diff` finds 3 lines, each inside an `if(InformedSearch)` block (`StartUninformedSearch`, `SetUpInformedSearch`, `DrawQMap`). `grep "^-[^-]" patches/ours.diff` lists 4 lines: 3 whitespace-only and the CMake link line `Nest)`. No vendor line of `Returning()` or `SetRandomSearchLocation()` is removed. |
