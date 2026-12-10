#!/usr/bin/env bash
# Reproduce the Variant B results (arm qmap vs cpfa, set S4) and the server-cost benchmark.
#
#   ./reproduce.sh --from-saved   re-make tables and figures from the saved results (seconds)
#   ./reproduce.sh --bench        run the benchmark binary, re-judge it, compare with the saved rows
#   ./reproduce.sh                full S4: 300 ARGoS runs (about 24 min) and the analysis
#
# --bench and the full mode need build_ours (see README.md, "Build").
# They work in rerun/, a fresh copy of the code. The saved results stay untouched.
# Every Python command: one core (OMP_NUM_THREADS=1), a timeout, sequential.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
RERUN="$ROOT/rerun"
export PYTHONDONTWRITEBYTECODE=1
FAILED=0

# step <timeout seconds> <python args...>, run from the current directory
step() {
    local t="$1"; shift
    echo "+ OMP_NUM_THREADS=1 timeout $t uv run python $*"
    OMP_NUM_THREADS=1 timeout "$t" uv run --project "$ROOT" python "$@"
}

# same <new file> <saved file>: byte comparison, never stops the script
same() {
    if cmp -s "$1" "$2"; then echo "SAME  $1"; else echo "DIFF  $1 differs from $2"; FAILED=1; fi
}

# same_json <new> <saved>: JSON comparison without the code and input hash keys.
# The tools changed after the runs and runs.csv here is reduced, so only these
# hashes differ. criteria_sha256 and every value must still match.
same_json() {
    if uv run --project "$ROOT" python -c '
import json, sys
SKIP = {"code_sha256", "analyze_figures_sha256", "schema_sha256", "runs_csv_sha256"}
def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in SKIP}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o
a, b = (strip(json.load(open(f))) for f in sys.argv[1:3])
sys.exit(0 if a == b else 1)' "$1" "$2"; then echo "SAME  $1 (values; code and input hash keys skipped)"
    else echo "DIFF  $1 differs from $2"; FAILED=1; fi
}

# Copy of the code in rerun/ with its own git repository.
# check_runs.py needs a clean git tree for src/ (manifest git_dirty must be 0).
make_workspace() {
    [ -d "$RERUN/.git" ] && return 0
    # A rerun/ without .git is a failed copy. Reusing it would stamp the parent repository's commit.
    [ ! -e "$RERUN" ] || { echo "stop: $RERUN has no .git (a failed copy). Rename it and run again."; exit 2; }
    mkdir -p "$RERUN"
    cp -R "$ROOT/src" "$ROOT/tools" "$ROOT/prereg" "$ROOT/pyproject.toml" "$ROOT/uv.lock" \
          "$ROOT/.python-version" "$RERUN/"
    printf '__pycache__/\n/runs/\n/results/\n/build_ours\n' > "$RERUN/.gitignore"
    (cd "$RERUN" && git init -q && git add -A \
        && git -c user.name=reproduce -c user.email=reproduce@example.invalid commit -qm "rerun snapshot")
    ln -s "$ROOT/build_ours" "$RERUN/build_ours"
}

need_build() {
    ls "$ROOT"/build_ours/source/CPFA/libCPFA_controller.* >/dev/null 2>&1 \
        || { echo "stop: build_ours is missing. Build first (README.md, Build)."; exit 2; }
}

case "${1:-}" in
--from-saved)
    cd "$ROOT"
    BEFORE="$(mktemp -d)"
    cp -R results/real/S4 results/real/bench "$BEFORE/"
    # Put the saved files back on any exit, a failed step included, so the package keeps the original evidence.
    # The new copies are compared first, below.
    trap 'cp -R "$BEFORE"/S4/. results/real/S4/; cp -R "$BEFORE"/bench/. results/real/bench/' EXIT
    step 300 tools/analyze.py --set S4 --criteria prereg/S4_eval.json results/real/runs.csv
    step 300 tools/analyze.py --bench results/real/bench/bench.csv
    step 300 paper_report/make_figures.py
    step 300 paper_report/make_figures.py --slides
    same results/real/S4/improvement.csv "$BEFORE/S4/improvement.csv"
    same_json results/real/bench/G1_verdict.json "$BEFORE/bench/G1_verdict.json"
    same_json results/real/S4/verdict.json "$BEFORE/S4/verdict.json"
    echo "Figures: paper_report/figures/ and paper_report/slides/figures/"
    ;;
--bench)
    need_build
    make_workspace
    cd "$RERUN"
    mkdir -p results/real/bench
    BENCH="$ROOT/build_ours/source/InformedSearch/bench_visit_map"
    [ -x "$BENCH" ] || { echo "stop: $BENCH is missing. Build first (README.md, Build)."; exit 2; }
    # synthetic input only: the saved replay rows came from earlier runs that are not in this package
    echo "+ timeout 1800 $BENCH --out results/real/bench/bench.csv"
    OMP_NUM_THREADS=1 timeout 1800 "$BENCH" --out results/real/bench/bench.csv \
        > results/real/bench/bench_log.txt
    step 300 tools/analyze.py --bench results/real/bench/bench.csv
    step 300 -c '
import csv, sys
def load(p):
    return {(r["structure"], r["arena_m"], r["input"], r["rec_period_s"]): r
            for r in csv.DictReader(open(p))}
new, old = load(sys.argv[1]), load(sys.argv[2])
bad = n = 0
for k, r in new.items():
    o = old.get(k)
    if o is None:
        print("not in saved file:", k); bad += 1; continue
    n += 1
    for c in r:
        if c != "us_per_query_median" and r[c] != o[c]:   # that column is wall-clock time
            print("DIFF", k, c, r[c], o[c]); bad += 1
n_old = sum(k[2] == "synthetic" for k in old)
if n != n_old:   # a rerun with fewer rows must not pass
    print(f"row count: {n} new synthetic rows, {n_old} saved"); bad += 1
print(f"compared {n} synthetic rows, {bad} differences (us_per_query_median skipped: timing)")
sys.exit(1 if bad else 0)
' results/real/bench/bench.csv "$ROOT/results/real/bench/bench.csv" || FAILED=1
    ;;
"")
    need_build
    make_workspace
    cd "$RERUN"
    [ ! -d runs/S4 ] || { echo "stop: $RERUN/runs/S4 exists. Move rerun/ aside first."; exit 2; }
    step 300 tools/make_runs.py --set S4 --arm cpfa,qmap --seeds 2001-2050 \
        --arm-params qmap=prereg/params_qmap_frozen.json
    step 7200 tools/run_argos.py runs/S4          # 300 runs, 4.8 s each, about 24 min
    step 300 tools/check_runs.py runs/S4 --write-results --log results/real/S4/check_S4.log
    step 300 tools/collect_runs.py runs/S4 --out results/real/runs.csv
    step 300 tools/analyze.py --set S4 --criteria prereg/S4_eval.json results/real/runs.csv
    same results/real/S4/improvement.csv "$ROOT/results/real/S4/improvement.csv"
    echo "Figures (S4): $RERUN/results/real/S4/fig_boxplot_3dist.png, fig_paired_diff.png"
    ;;
*)
    echo "usage: $0 [--from-saved | --bench]   (no argument: full S4)"; exit 2
    ;;
esac

[ "$FAILED" -eq 0 ] && echo "OK: matches the saved results" || echo "CHECK: see DIFF lines above"
exit "$FAILED"
