# S5 run plan (D-092)

For the main session. Run from `submodule_project/`. Nothing here has been run. Criteria: `prereg/S5_ablation.json`.

## Flow

```
0 static checks + diff + commit -> 1 build v7 -> 2 clean tree -> 3 S0v2 (30) -> 4 S3 replay (18) -> 5 nomap smoke (3)
   -> 6 plan S5 (3,500) -> 7 run -> 8 check + collect -> 9 precheck -> 10 verdict
   any gate fails: STOP and report. Do not plan S5.
```

| Step | Runs | Time | Stop condition |
| --- | --- | --- | --- |
| 3 S0v2 | 30 | about 141 s | not 15 of 15 equal (Kill R2) |
| 4 S3 replay | 18 | about 90 s | any `collected` differs from saved S3 (R2) |
| 5 nomap smoke | 3 | about 15 s | `share_map` not 0, or `share_random` not above 0, or `check_runs` fails |
| 7 S5 | 3,500 | about 16,590 s (4.6 h) | see step 7 |

Rules that hold for the whole plan:

- Commit nothing between step 6 and step 8. `code_commit` is `git rev-parse HEAD`. A second commit gives `build_mismatch` and voids the set.
- Keep `src/` clean from step 0 until step 8 (`git_dirty` reads `git status -- src`).
- Plan S5 only after steps 3 to 5 pass. `collect_runs.py` fails on a planned folder that has no manifest.
- Every command is one core. `OMP_NUM_THREADS=1`. Sequential.
- Do not read S5 `collected` values while the batch runs. Read only the `SUMMARY` line.

## 0. Static checks, then regenerate `patches/ours.diff`, then one commit

Nothing has been parsed or imported yet. Do all of 0a before the commit.

### 0a. Parse, self-check, deliberate breakage (saved outputs only, no run)

```bash
OMP_NUM_THREADS=1 timeout 300 uv run python -m py_compile tools/schema.py tools/make_runs.py tools/analyze_s5.py tools/s5_gate.py
for f in prereg/S5_ablation.json prereg/params_qmap_q0.json prereg/params_qmap_q1.json prereg/params_qmap_nomap.json; do
  OMP_NUM_THREADS=1 timeout 300 uv run python -m json.tool "$f" > /dev/null && echo "ok $f"; done
OMP_NUM_THREADS=1 timeout 300 uv run python tools/analyze_s5.py --selfcheck   # expect: selfcheck passed, exit 0
OMP_NUM_THREADS=1 timeout 300 uv run python tools/analyze_s5.py               # expect: refused ... precheck.json is absent ..., exit 1
OMP_NUM_THREADS=1 timeout 300 uv run python tools/s5_gate.py replay           # expect: 18 FAIL lines, GATE ... STOP, exit 1
```

The `make_runs.py` refusals write nothing. Each must print `refused:` and exit 1:

```bash
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S5 --arm cpfa --seeds 2001                  # S5 may not use the evaluation block
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S5 --arm cpfa --dist powerlaw --seeds 4101  # outside 4001-4100
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S5GATE --arm cpfa --seeds 2004              # outside 2001-2003
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S1 --arm cpfa --seeds 2001                  # evaluation seeds stay closed to S1
```

Two positive controls write into a scratch folder, not into `runs/`. Each must print `wrote 1 run.argos` and exit 0:

```bash
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S5 --arm cpfa --dist random --seeds 4001 --runs-root "$(mktemp -d)"
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S5GATE --arm cpfa --dist random --seeds 2001 --runs-root "$(mktemp -d)"
```

- Pass: every line above behaves as written.
- Stop: a traceback, a refusal on the level rule, or any other result. Fix before the commit. Fixing needs a new reading of the criteria only if a prereg line changes. No S5 run exists yet.

### 0b. Regenerate `patches/ours.diff`

Same command as the existing diff headers. The v6 diff is kept as `patches/x_ours_v6.diff`.

```bash
cp patches/ours.diff patches/x_ours_v6.diff
diff --color -ruN -x build -x '._*' -x CMakeCache.txt -x CMakeFiles -x cmake_install.cmake -x ga-mpi \
  vendor/Collision_Free_CPFA/source src/source > patches/ours.diff
```

`diff` exits 1 when files differ. That is expected. Static checks (CHANGELOG v7 row):

```bash
grep -c '^+.*\(RNG->\|CreateCategory\)' patches/ours.diff   # expect 3 (no new RNG line)
grep -c '^-[^-]' patches/ours.diff                          # expect 4 (as before, no vendor line removed)
```

### 0c. One commit, before any run (D-092)

- `src/source/InformedSearch/informed_params.h`, `src/source/CPFA/CPFA_controller.cpp`, `src/source/CPFA/CPFA_loop_functions.cpp`
- `patches/ours.diff`, `patches/x_ours_v6.diff`, `CHANGELOG.md`
- `tools/schema.py`, `tools/make_runs.py`, `tools/analyze_s5.py`, `tools/s5_gate.py`
- `prereg/S5_ablation.json`, `prereg/params_qmap_q0.json`, `prereg/params_qmap_q1.json`, `prereg/params_qmap_nomap.json`
- `DECISIONS.md` (D-092), `results/real/S5/RUN_PLAN.md`
- Not `paper_report/` (another agent edits it).

## 1. Build ours (src/BUILD.md)

```bash
mkdir -p build_ours && cd build_ours
cmake ../src -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_BUILD_TYPE=Release
make -j1
cd ..
```

Pass: `make` exits 0. Stop: any error, report it. The vendor build `build_baseline/` is unchanged.

## 2. Clean tree

```bash
git status --porcelain -- src tools    # expect empty. The step 0 commit is in.
git rev-parse HEAD                     # note it: every S5 manifest must carry this commit
```

Stop: a dirty `src/`. The static checks of step 0 already ran.

## 3. S0v2 gate on v7 (30 runs)

Copies the archive-then-rerun sequence of `results/real/SW/run_log.txt` lines 1 to 17.

```bash
mkdir -p x_runs_archive
mv runs/S0v2 x_runs_archive/S0v2_v6
mv results/real/S0v2/invariance.json results/real/S0v2/x_invariance_v6.json
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S0v2 --arm vendor,cpfa --seeds 3001-3005
OMP_NUM_THREADS=1 timeout 1800 uv run python tools/run_argos.py runs/S0v2
OMP_NUM_THREADS=1 timeout 300 uv run python tools/check_runs.py runs/S0v2 --write-results --log results/real/S5/check_S0v2.log
OMP_NUM_THREADS=1 timeout 300 uv run python tools/invariance.py runs/S0v2 --out results/real/S0v2/invariance.json
```

- Pass: `invariance.py` prints `PASS 15 of 15 pairs equal on 2 builds` and exits 0. `run_argos.py` prints `failed=0`.
- Stop: anything else. Kill R2. Report. Do not go on.
- A WARN from the D-043 final-step rule is listed, not a stop.

## 4. S3 replay gate (18 runs, set S5GATE)

Gate only. These runs enter no reading.

```bash
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S5GATE --arm cpfa,qmap --seeds 2001-2003 --arm-params qmap=prereg/params_qmap_frozen.json
OMP_NUM_THREADS=1 timeout 1800 uv run python tools/run_argos.py runs/S5GATE
OMP_NUM_THREADS=1 timeout 300 uv run python tools/check_runs.py runs/S5GATE --write-results --log results/real/S5/check_S5GATE.log
OMP_NUM_THREADS=1 timeout 300 uv run python tools/collect_runs.py runs --out results/real/runs.csv
OMP_NUM_THREADS=1 timeout 300 uv run python tools/s5_gate.py replay
```

- Pass: `check_runs.py` exits 0, and `s5_gate.py replay` prints `GATE replay cells=18 failed=0 -> PASS`.
- Stop: any `FAIL` line. The default path of v7 differs from v6. Report as R2. Do not plan S5.
- Read the rate: `wall_s` of these 18 runs in `results/real/runs.csv`. The plan expects 4.74 s per run.

## 5. qmap-nomap smoke (3 runs, set S5SMK)

Smoke only. No claim (D-022).

```bash
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S5SMK --arm qmap-nomap --seeds 1001 --arm-params qmap-nomap=prereg/params_qmap_nomap.json
grep -c 'MapTarget="0"' runs/S5SMK/*/run.argos                       # expect 1 per file
OMP_NUM_THREADS=1 timeout 1800 uv run python tools/run_argos.py runs/S5SMK
OMP_NUM_THREADS=1 timeout 300 uv run python tools/check_runs.py runs/S5SMK --write-results --log results/real/S5/check_S5SMK.log
OMP_NUM_THREADS=1 timeout 300 uv run python tools/collect_runs.py runs --out results/real/runs.csv
OMP_NUM_THREADS=1 timeout 300 uv run python tools/s5_gate.py smoke
```

- Pass: `check_runs.py` exits 0, and `s5_gate.py smoke` prints `GATE smoke cells=3 failed=0 -> PASS`.
- Stop: a `FAIL` line, or a `check_runs.py` problem. Report it. A `share_map` above 0 means a `SetMapTarget()` call site was missed.

## 6. Plan S5 (3,500 run.argos)

Three calls, one distribution each, all five arms in each call (D-022).

```bash
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S5 --arm cpfa,qmap,qmap-q0,qmap-q1,qmap-nomap --dist random --seeds 4001-4210 --arm-params qmap=prereg/params_qmap_frozen.json --arm-params qmap-q0=prereg/params_qmap_q0.json --arm-params qmap-q1=prereg/params_qmap_q1.json --arm-params qmap-nomap=prereg/params_qmap_nomap.json
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S5 --arm cpfa,qmap,qmap-q0,qmap-q1,qmap-nomap --dist powerlaw --seeds 4001-4100 --arm-params qmap=prereg/params_qmap_frozen.json --arm-params qmap-q0=prereg/params_qmap_q0.json --arm-params qmap-q1=prereg/params_qmap_q1.json --arm-params qmap-nomap=prereg/params_qmap_nomap.json
OMP_NUM_THREADS=1 timeout 300 uv run python tools/make_runs.py --set S5 --arm cpfa,qmap,qmap-q0,qmap-q1,qmap-nomap --dist clustered --seeds 4001-4390 --arm-params qmap=prereg/params_qmap_frozen.json --arm-params qmap-q0=prereg/params_qmap_q0.json --arm-params qmap-q1=prereg/params_qmap_q1.json --arm-params qmap-nomap=prereg/params_qmap_nomap.json
```

Counts (stop on any other number):

```bash
find runs/S5 -name run.argos | wc -l                                   # 3500
grep -l 'NestRadius="0.25"' runs/S5/*/run.argos | wc -l                # 3500
grep -l 'MapTarget' runs/S5/*/run.argos | wc -l                        # 700 (the nomap arm only)
grep -L 'MapTarget="0"' runs/S5/*qmap-nomap*/run.argos | wc -l         # 0
grep -l '"prereg_sha": null' runs/S5/*/plan.json | wc -l              # 0
shasum -a 256 prereg/S5_ablation.json                                  # must equal the prereg_sha in one plan.json
```

`plan.json` of every run must hold the sha256 of `prereg/S5_ablation.json` (not null). A null sha means the criteria file was absent at planning. Delete nothing. Move `runs/S5` to `x_runs_archive/S5_nosha` and plan again.

## 7. Run the batch

```bash
OMP_NUM_THREADS=1 timeout 28800 uv run python tools/run_argos.py runs/S5 > results/real/S5/run_stdout.txt 2>&1
```

- Expected: 16,590 s. The timeout is 28,800 s.
- Run it in the background. Poll only the last line of `results/real/S5/run_stdout.txt`.
- After a kill or a timeout, run the same command again. `run_argos.py` skips folders that have a manifest.
- Pass: `SUMMARY ran=<n> failed=0`.
- Failed cells: re-run once under the same file and build (prereg `completeness_rule.rerun`). Rename the old folder with `x_` first. A cell that fails again stays missing.
- Stop: a second commit happened, or `src/` became dirty. The set is void. Report it.

## 8. Check and collect

```bash
OMP_NUM_THREADS=1 timeout 300 uv run python tools/check_runs.py runs/S5 --write-results --log results/real/S5/check_S5.log
OMP_NUM_THREADS=1 timeout 300 uv run python tools/collect_runs.py runs --out results/real/runs.csv
```

- Pass: `check_runs.py` exits 0. WARN lines (D-043) are allowed.
- If `check_runs.py` or `collect_runs.py` takes more than 300 s on 3,500 runs: stop, and ask the owner for a longer timeout for this one run. `collect_runs.py` reads every run under `runs/`.
- Stop: any FAIL. Name the runs. Report. No reading.
- Write the run log `results/real/S5/run_log.txt` (commit, sha of `prereg/S5_ablation.json`, commands, exit codes), as `results/real/S3/run_log.txt`.

## 9. Precheck (not written yet)

`results/real/S5/s5_precheck.py` does not exist. Dispatch `data-analyst` to write it from the saved outputs, before any reading. It checks `no_verdict_states` of the prereg in listed order and writes `results/real/S5/precheck.json`. The model is `results/real/S3/eval_precheck.py`.

- Pass: `SET_STATE checked`, exit 0.
- Stop: any state fired. `set_state` is `no_verdict`. `tools/analyze_s5.py` refuses to run.

## 10. Verdict

```bash
OMP_NUM_THREADS=1 timeout 300 uv run python tools/analyze_s5.py
```

- Memory: the clustered contrast builds a 100,000 by 390 index matrix, about 0.3 GB, and a copy. Expect about 1 GB peak.
- Pass: `SUMMARY set=S5 set_state=complete`, exit 0. Files: `results/real/S5/verdict.json`, `improvement.csv`, `contrasts.csv`, `analyze_log.txt`.
- Exit 1 with `set_state=incomplete`: the files are written. Only `complete` is cited.
- Exit 1 with `refused`: read the reason. A sha refusal means a run was planned under another criteria file. No verdict.
- Then: one root-cause memo per `loss`, `not resolved` or `incomplete` word (G3). The case table A to E of the prereg gives the reading.
