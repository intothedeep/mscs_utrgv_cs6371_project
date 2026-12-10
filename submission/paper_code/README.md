# Code package: Variant B (visit map) for CPFA, Final Project 2

Repository: https://github.com/intothedeep/mscs_utrgv_cs6371_project

This package lets you re-make the numbers and figures of slides 12 to 18.
It holds our C++ code, the Python run and analysis tools, the saved results, and one script.

## Authorship

- Variant B, its code, experiments and analysis: Taek Lim.
- Not for publication without the author's consent.

## What "Variant B" is

- CPFA (central-place foraging algorithm) is the baseline. In the code it is arm `cpfa`.
- "Variant B" is arm `qmap`: CPFA plus a shared visit map (a quadtree of visited places).
- The `qmap` settings are frozen in `prereg/params_qmap_frozen.json`.
- The test set is S4: seeds 2001 to 2050, 3 food distributions, 2 arms, 300 runs.
- The nest radius in the XML is 0.137. The code scales it by sqrt(log2(10)), about 1.82, to 0.25 m (`src/source/CPFA/CPFA_loop_functions.cpp`, lines 115 to 122).
- The team-variant numbers on the slides have no code in this package. Only Variant B is here.

## Slide to file

| Slide | What | Where |
| --- | --- | --- |
| 12 | The design | The C++ code: `src/source/InformedSearch/` (map, spiral path, parameters), hooks in `src/source/CPFA/` |
| 13, 15 | S4 verdicts: improvement, interval, Wilcoxon z and p | `results/real/S4/improvement.csv`, `results/real/S4/verdict.json` |
| 14 | Box plot of items collected, 3 distributions | `paper_report/figures/s4_boxplot.png` (also `results/real/S4/fig_boxplot_3dist.png`) |
| 16 | Server cost vs arena size | `results/real/bench/bench.csv`, `paper_report/slides/figures/cost_ops_slide.png`, `results/real/bench/fig_cost_vs_arena.png` |
| 17, 18 | Discussion and conclusion | No new code |

`paper_report/make_figures.py --slides` also draws a slide-size S4 box plot, `paper_report/slides/figures/s4_boxplot_slide.png`.

## Folder layout

The layout mirrors the project, so the tools find their files without edits.

```
src/            ARGoS C++ code, CMake files, experiment XML, BUILD.md
tools/          make_runs, run_argos, check_runs, collect_runs, analyze (+ helpers)
prereg/         criteria and parameter files written before the runs
paper_report/   make_figures.py
results/real/   S4 results, bench results, runs.csv
runs/           per-run check_result.json and manifest.json (S4 only)
reproduce.sh    the one script
```

- `results/real/runs.csv` holds the S4 rows only (300 rows).
- `runs/S4` holds two small files per run. The analysis reads them (check verdict, criteria hash). The big run files (logs, points) are not included. Full mode makes them again.

## Requirements

- ARGoS 3 (tested with 3.0.0-beta59), built with Qt and OpenGL. `src/` links `argos3plugin_simulator_qtopengl`.
- `argos3 --version` must work before `cmake`. Full mode calls `argos3` from `PATH`.
- CMake and a C++ compiler. See `src/BUILD.md`.
- Python 3.12 with `uv` (tested with 3.12.12). The packages (numpy, matplotlib) come from `uv.lock`.
- git. Full mode needs it (see below).

## Build

Run from this folder.

```bash
mkdir -p build_ours && cd build_ours
cmake ../src -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_BUILD_TYPE=Release
make -j1
cd ..
```

- `make` builds the ARGoS libraries and the benchmark `build_ours/source/InformedSearch/bench_visit_map`.
- The flag `-DCMAKE_POLICY_VERSION_MINIMUM=3.5` is needed for CMake 4.
- You need the build for paths (b) and (c) only.

## Reproduce

Three paths. Each prints `OK` when the new numbers match the saved ones.

### (a) From saved results: seconds, no build

```bash
./reproduce.sh --from-saved
```

- Re-runs `tools/analyze.py` for S4 and for the benchmark.
- Re-draws the figures with `paper_report/make_figures.py` and `--slides`.
- Checks that `improvement.csv` is byte-equal to the saved file.
- Checks that `verdict.json` and `G1_verdict.json` hold the same values as the saved files. Hash keys are skipped.
- Four hash keys differ: `code_sha256`, `analyze_figures_sha256`, `schema_sha256`, `runs_csv_sha256`.
- Why: the tools were edited after the S4 run (later sets were added), and `runs.csv` here is reduced. The values do not change.
- If a step fails, the script puts the saved files back before it stops.

### (b) Full S4: 300 runs, about 24 min

```bash
./reproduce.sh
```

- One core, sequential, 4.8 s per run.
- Works in a new folder `rerun/` (a copy of the code with its own git repository). The saved results stay as they are.
- Steps: `make_runs` (plan 300 runs), `run_argos`, `check_runs`, `collect_runs`, `analyze`.
- Ends with a byte comparison of `rerun/results/real/S4/improvement.csv` with the saved file.
- S4 figures are in `rerun/results/real/S4/`.
- ARGoS is deterministic for a given seed and build. Another ARGoS version or compiler may change the numbers.
- To run again, rename `rerun/` first. The script stops if `rerun/runs/S4` exists.
- The code in `src/` is v7. The S4 runs were made with v6. v7 only adds the switch `MapTarget` for a later ablation. Its default 1 takes the v6 path.
- So rerun manifests say `v7`, and the saved ones say `v6`. `VERIFIED.md` shows that the results are equal.

### (c) Benchmark (server cost)

```bash
./reproduce.sh --bench
```

- Runs `bench_visit_map` on synthetic input (about 2 min), then `analyze.py --bench`.
- Compares every column except wall-clock time with the saved `bench.csv`.
- The saved file also has 18 replay rows (3 runs x 6 rows) made from earlier runs. Those runs are not in this package, so the rerun has synthetic rows only.

## Single commands (what the script runs)

The script runs these inside `rerun/`. Do not run them in this folder: `collect_runs.py` would overwrite the saved `runs.csv`.

```bash
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S4 --arm cpfa,qmap --seeds 2001-2050 --arm-params qmap=prereg/params_qmap_frozen.json
OMP_NUM_THREADS=1 timeout 7200 uv run python tools/run_argos.py runs/S4
OMP_NUM_THREADS=1 timeout 300 uv run python tools/check_runs.py runs/S4 --write-results --log results/real/S4/check_S4.log
OMP_NUM_THREADS=1 timeout 300 uv run python tools/collect_runs.py runs/S4 --out results/real/runs.csv
OMP_NUM_THREADS=1 timeout 300 uv run python tools/analyze.py --set S4 --criteria prereg/S4_eval.json results/real/runs.csv
OMP_NUM_THREADS=1 timeout 300 uv run python tools/analyze.py --bench results/real/bench/bench.csv
OMP_NUM_THREADS=1 timeout 300 uv run python paper_report/make_figures.py [--slides]
```

## Known limits

- `tools/analyze.py --selfcheck` is not included (it needs a mock criteria file).
- `check_runs.py` refuses a run made from a dirty git tree. This is why full mode makes its own repository in `rerun/`.
