"""Run the run.argos files of a root one at a time and write each run's files (M2-05, DESIGN 6.4).

Usage: OMP_NUM_THREADS=1 uv run python tools/run_argos.py <root>
<root> is runs, runs/<set> or one run folder. A folder with a manifest.json is skipped, unless the
manifest marks a failed run (then it runs again). Sequential on purpose (D-002, one core).
Each argos3 call has its own timeout (TIMEOUT_S). This script is exempt from the 300 s Python cap.
A failed run does not stop the batch (D-022). It gets a manifest with complete 0, no totals and
params.failed = the reason, plus header-only CSVs. check_runs.py then reports it. The exit code is
nonzero when any run failed. The vendor ForageData file appends, so an old results/ folder is
renamed to x_results_<n> before a re-run (soft delete, never rm).
This script is the only writer of manifest.json. It copies prereg_sha from plan.json (make_runs.py) and writes
params.tool_sha (run_argos, make_runs, schema: 12 hex each) and params.tools_dirty (tools/ uncommitted, 0 or 1). It runs on the standard library only.
Interfaces of our build (M2-03, D-034): the IS_METRICS line (code_version, n_departures, travel_ticks,
search_ticks, layout_sha, n_crowd_switch, n_halo_dropped, n_giveup, n_spiral_start, and n_block_tour, n_block_cells_reached when BlockTour is 1)
and, in the run folder, queries.csv and points.csv. collision_s is read here from the vendor iAntTagData.txt, the same file for every arm.
CODE_VERSION in CPFA_loop_functions.cpp. The manifest lib_sha holds controller, loop and map.
"""
from __future__ import annotations

import csv
import hashlib
import json
import platform
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import run_io
import schema as S
from make_runs import PARAM_SET, PLAN_FILE, PROJECT, TOOL_SHA_KEY, TOOLS_DIRTY_KEY

__all__ = ["run_folder", "parse_forage", "parse_metrics_line", "build_manifest"]

TIMEOUT_S = 120
ARGOS_COMMAND = ["argos3", "-n", "-c", S.FILE_ARGOS]
RESULTS_DIR = "results"
NEST_RADIUS_LINE = re.compile(r"^NestRadius=([0-9.eE+-]+)\s*$", re.MULTILINE)
METRIC_TOKEN = re.compile(r"(\w+)=(\S*)")   # a value may be empty (near_pickup_target_share=)
# Keys of the IS_METRICS line (M2-03, D-026).
# Tag keys that equal a schema name read it from schema.py. The two tick keys exist only in the tag line.
TAG_TRAVEL, TAG_SEARCH, TAG_DEPARTURES, TAG_LAYOUT, TAG_CROWD = (
    "travel_ticks", "search_ticks", S.MT.n_departures, S.C.layout_sha, S.MT.n_crowd_switch)
TAG_HALO, HALO_ATTRIBUTE = S.MT.n_halo_dropped, "RHalo"   # D-033
TAG_GIVEUP, TAG_SPIRAL = S.MT.n_giveup, S.MT.n_spiral_start   # D-035
TAG_BLOCK_TOUR, TAG_BLOCK_CELLS = S.MT.n_block_tour, S.MT.n_block_cells_reached   # D-037
TAG_TRAVEL_PICKUPS = "n_travel_pickups"   # T7 (D-055). Metrics line and manifest params only, not in the schema
# D-064 report-only counters (v6). Same path as n_travel_pickups: metrics line and manifest params only.
REPORT_COUNTERS = (TAG_TRAVEL_PICKUPS, "n_switch_on_travel", "n_map_arrivals", "map_outleg_ticks_sum")
BLOCK_ATTRIBUTE = "BlockTour"
HYBRID = "hybrid"                            # SearchMode value that counts crowd switches (D-025)
SEARCH_MODE_ATTRIBUTE = "SearchMode"
ANSI_CODE = re.compile(r"\x1b\[[0-9;]*m")
CODE_VERSION = re.compile(r'CODE_VERSION\s*=\s*"([^"]+)"')
LOOP_SOURCE = PROJECT / "src" / "source" / "CPFA" / "CPFA_loop_functions.cpp"
VENDOR_LOOP_SOURCE = PROJECT / "vendor" / "Collision_Free_CPFA" / "source" / "CPFA" / "CPFA_loop_functions.cpp"
RESPAWN = 1                                  # D-007
LIB_SUFFIXES = (".dylib", ".so")
MAP_LIB_DIR, MAP_LIB_NAME = "InformedSearch", "libInformedSearchMap"   # src/source/InformedSearch/CMakeLists.txt


# ---- pure: parse and build -------------------------------------------------------

def parse_forage(text: str) -> list[int]:
    """Cumulative per-minute counts from a vendor ForageData line 'Forage: a, b, c'.

    The vendor writes the increase of each minute. The schema column is cumulative."""
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if len(lines) != 1:
        raise ValueError(f"ForageData has {len(lines)} lines, expected 1")
    body = lines[0].split(":", 1)[-1]
    total, out = 0, []
    for token in body.split(","):
        total += int(token)
        out.append(total)
    return out


def parse_metrics_line(stdout: str) -> dict[str, str] | None:
    for line in stdout.splitlines():
        if line.startswith(S.METRICS_TAG):
            return dict(METRIC_TOKEN.findall(line))
    return None


def parse_collision_s(text: str) -> float:
    """collisions_in_seconds of a vendor iAntTagData file: 2nd field of its one data row.

    The vendor writes a header row, then 'tags_collected, collisions_in_seconds, time, seed'."""
    rows = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("tags_collected")]
    if len(rows) != 1:
        raise ValueError(f"iAntTagData has {len(rows)} data rows, expected 1")
    fields = rows[0].split(",")
    if len(fields) != 4:
        raise ValueError(f"iAntTagData row has {len(fields)} fields, expected 4")
    return float(fields[1])


def read_argos(text: str) -> dict[str, Any]:
    """What the manifest needs from run.argos."""
    root = ET.fromstring(text)
    cpfa = root.find("loop_functions/CPFA")
    return {
        "ticks_per_second": int(root.find("framework/experiment").get("ticks_per_second")),
        "threads": int(root.find("framework/system").get("threads")),
        S.K.nest_radius_xml: float(root.find("loop_functions/settings").get("NestRadius")),
        "controller_lib": root.find("controllers/CPFA_controller").get("library"),
        "loop_lib": root.find("loop_functions").get("library"),
        "cpfa_attributes": dict(cpfa.attrib) if cpfa is not None else {},
    }


def build_manifest(identity: dict[str, Any], argos: dict[str, Any], stamp: dict[str, Any],
                   outcome: dict[str, Any]) -> dict[str, Any]:
    """manifest.json from four parts. `outcome` holds metrics and the failure reason (or None)."""
    params = {S.PA.random_seed: identity[S.C.seed], S.PA.max_sim_time_s: S.SIM_SECONDS,
              S.PA.food_distribution: S.DISTRIBUTION_CODES[identity[S.C.distribution]],
              "cpfa_attributes": argos["cpfa_attributes"],
              TOOL_SHA_KEY: stamp[TOOL_SHA_KEY], TOOLS_DIRTY_KEY: stamp[TOOLS_DIRTY_KEY]}
    if outcome["failed"]:
        params["failed"] = outcome["failed"]
    for key in REPORT_COUNTERS:
        if outcome.get(key) is not None:
            params[key] = outcome[key]
    return {
        S.K.schema_version: S.SCHEMA_VERSION, S.K.mock: 0, S.K.set: identity[S.C.set],
        S.K.arm: identity[S.C.arm], S.K.distribution: identity[S.C.distribution],
        S.K.seed: identity[S.C.seed], S.K.git_commit: stamp["git_commit"],
        S.K.git_dirty: stamp[S.K.git_dirty], S.K.lib_sha: stamp["lib_sha"],
        S.K.xml_sha: stamp["xml_sha"], S.K.prereg_sha: stamp["prereg_sha"],
        S.K.nest_radius_xml: argos[S.K.nest_radius_xml], S.K.nest_radius_eff: outcome[S.K.nest_radius_eff],
        S.K.respawn: RESPAWN, S.K.param_set: PARAM_SET, S.K.layout_sha: outcome[S.K.layout_sha],
        S.K.wall_s: outcome[S.K.wall_s], S.K.code_version: stamp["code_version"],
        S.K.code_sha: stamp["code_sha"], S.K.params: params,
        S.K.env: {S.E.machine: stamp["machine"], S.E.argos: stamp["argos_version"],
                  S.E.threads: argos["threads"]},
        S.K.metrics: outcome["metrics"],
    }


def read_outcome(identity: dict[str, Any], argos: dict[str, Any], stdout: str,
                 forage_text: str | None, collision_text: str | None, wall_s: float,
                 run_files: dict[str, bool]) -> dict[str, Any]:
    """Metrics and failure reason from the saved outputs. Never raises: a problem is the reason."""
    out: dict[str, Any] = {"failed": None, S.K.wall_s: round(wall_s, 2), S.K.nest_radius_eff: None,
                           S.K.layout_sha: None, "forage": [],
                           "metrics": {S.MT.collected: None, S.MT.sim_time_s: None, S.MT.complete: 0,
                                       S.MT.n_departures: None, S.MT.travel_s: None,
                                       S.MT.search_s: None, S.MT.collision_s: None,
                                       S.MT.n_crowd_switch: None, S.MT.n_halo_dropped: None,
                                       S.MT.n_giveup: None, S.MT.n_spiral_start: None,
                                       S.MT.n_block_tour: None, S.MT.n_block_cells_reached: None}}
    score = S.parse_score(stdout)
    nest = NEST_RADIUS_LINE.search(stdout)
    if score is None:
        out["failed"] = "no line matches the score pattern in stdout.log"
        return out
    if nest is None:
        out["failed"] = "no NestRadius= line in stdout.log"
        return out
    collected, sim_time, _ = score
    out[S.K.nest_radius_eff] = float(nest.group(1))
    met = out["metrics"]
    met[S.MT.collected], met[S.MT.sim_time_s] = collected, sim_time
    met[S.MT.complete] = int(sim_time >= S.SIM_SECONDS)
    try:
        out["forage"] = parse_forage(forage_text or "")
    except ValueError as err:
        out["failed"] = f"ForageData: {err}"
        return out
    try:
        met[S.MT.collision_s] = parse_collision_s(collision_text or "")
    except ValueError as err:
        out["failed"] = f"iAntTagData: {err}"
        return out
    if identity[S.C.arm] == S.ARMS[0]:
        return out
    tag = parse_metrics_line(stdout)
    absent = [f for f, ok in run_files.items() if not ok]
    required = {TAG_TRAVEL, TAG_SEARCH, TAG_DEPARTURES, TAG_LAYOUT, TAG_GIVEUP, TAG_SPIRAL}
    if tag is None or absent or not required <= tag.keys():
        out["failed"] = f"our build wrote no {S.METRICS_TAG} line with its {len(required)} keys, or lacks {absent}"
        return out
    out[S.K.layout_sha] = tag[TAG_LAYOUT]
    for key in REPORT_COUNTERS:
        if tag.get(key) is not None:   # n_travel_pickups is absent on a v4 build, the others before v6
            out[key] = int(tag[key])
    met[S.MT.n_departures] = int(tag[TAG_DEPARTURES])
    met[S.MT.n_giveup], met[S.MT.n_spiral_start] = int(tag[TAG_GIVEUP]), int(tag[TAG_SPIRAL])
    met[S.MT.travel_s] = round(int(tag[TAG_TRAVEL]) / argos["ticks_per_second"], 2)
    met[S.MT.search_s] = round(int(tag[TAG_SEARCH]) / argos["ticks_per_second"], 2)
    # The build prints 0 for every mode. Only hybrid has a crowd switch to count (D-026).
    if argos["cpfa_attributes"].get(SEARCH_MODE_ATTRIBUTE) == HYBRID:
        if not tag.get(TAG_CROWD):
            out["failed"] = f"hybrid run: the {S.METRICS_TAG} line has no {TAG_CROWD}"
            return out
        met[S.MT.n_crowd_switch] = int(tag[TAG_CROWD])
    # The build prints 0 for both when the tour is off. They are set only for BlockTour 1 (D-037, D-039).
    if float(argos["cpfa_attributes"].get(BLOCK_ATTRIBUTE, 0)) == 1:
        if not (tag.get(TAG_BLOCK_TOUR) and tag.get(TAG_BLOCK_CELLS)):
            out["failed"] = f"block tour run: the {S.METRICS_TAG} line lacks {TAG_BLOCK_TOUR} or {TAG_BLOCK_CELLS}"
            return out
        met[S.MT.n_block_tour], met[S.MT.n_block_cells_reached] = int(tag[TAG_BLOCK_TOUR]), int(tag[TAG_BLOCK_CELLS])
    # Halo off drops nothing, so 0 is the reading (D-033). Halo on needs the count from the build.
    is_halo_on = float(argos["cpfa_attributes"].get(HALO_ATTRIBUTE, 0)) > 0
    if tag.get(TAG_HALO):
        met[S.MT.n_halo_dropped] = int(tag[TAG_HALO])
    elif is_halo_on:
        out["failed"] = f"halo run: the {S.METRICS_TAG} line has no {TAG_HALO}"
        return out
    else:
        met[S.MT.n_halo_dropped] = 0
    return out


# ---- I/O edge --------------------------------------------------------------------

def sha12(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def find_library(base: str) -> Path | None:
    for suffix in LIB_SUFFIXES:
        if Path(base + suffix).is_file():
            return Path(base + suffix)
    return None


def map_library(argos: dict[str, Any]) -> str:
    """Base path of libInformedSearchMap in the build that holds the controller library (D-034)."""
    return str(Path(argos["controller_lib"]).parent.parent / MAP_LIB_DIR / MAP_LIB_NAME)


def write_csv(path: Path, header: tuple[str, ...], rows: list[list[Any]]) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def git_stamp() -> tuple[str, int, int]:
    """Commit, src/ dirty flag, tools/ dirty flag. Runs and results do not change a run.

    The tools flag pins the recorder: it says whether params.tool_sha matches a commit (N3)."""
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=PROJECT, capture_output=True,
                            text=True, check=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "src"], cwd=PROJECT,
                           capture_output=True, text=True, check=True).stdout.strip()
    tools = subprocess.run(["git", "status", "--porcelain", "--", "tools"], cwd=PROJECT,
                           capture_output=True, text=True, check=True).stdout.strip()
    return commit, int(bool(dirty)), int(bool(tools))


def code_stamp(arm: str) -> tuple[str, str]:
    """(code_version, code_sha). Our build reads the CODE_VERSION constant. The vendor has none."""
    if arm == S.ARMS[0]:
        return S.ARMS[0], sha12(VENDOR_LOOP_SOURCE)
    found = CODE_VERSION.search(LOOP_SOURCE.read_text())
    if found is None:
        raise SystemExit(f"stop: no CODE_VERSION constant in {LOOP_SOURCE}")
    return found.group(1), sha12(LOOP_SOURCE)


def argos_version() -> str:
    """First line of `argos3 --version`, without the terminal colour codes it prints (N4)."""
    done = subprocess.run([ARGOS_COMMAND[0], "--version"], capture_output=True, text=True)
    return ANSI_CODE.sub("", (done.stdout or done.stderr).strip().splitlines()[0])


def read_plan(run_dir: Path) -> dict[str, Any]:
    """plan.json of make_runs.py. A folder without it (an older run) gives nulls."""
    path = run_dir / PLAN_FILE
    return json.loads(path.read_text()) if path.is_file() else {}


def retire_results(run_dir: Path) -> None:
    """Soft delete: a vendor result file appends, so a re-run needs a clean results/."""
    old = run_dir / RESULTS_DIR
    if old.exists():
        n = 1
        while (run_dir / f"x_{RESULTS_DIR}_{n}").exists():
            n += 1
        old.rename(run_dir / f"x_{RESULTS_DIR}_{n}")


def run_folder(run_dir: Path, command: list[str], env_stamp: dict[str, Any]) -> str | None:
    """Run one folder, write its files. Returns the failure reason or None."""
    argos = read_argos((run_dir / S.FILE_ARGOS).read_text())
    parsed = S.parse_runid(run_dir.name)
    identity = {S.C.set: run_dir.parent.name, S.C.arm: parsed[2], S.C.distribution: parsed[3], S.C.seed: parsed[4]}
    retire_results(run_dir)
    (run_dir / RESULTS_DIR).mkdir()
    for name in (S.FILE_QUERIES, S.FILE_POINTS):   # a stale file must not pass for this run
        if (run_dir / name).exists():
            (run_dir / name).rename(run_dir / f"x_{name}")
    started = time.perf_counter()
    try:
        done = subprocess.run(command, cwd=run_dir, capture_output=True, text=True, timeout=TIMEOUT_S)
        stdout, problem = done.stdout, (f"argos3 exited {done.returncode}" if done.returncode else None)
        (run_dir / S.FILE_STDOUT).write_text(done.stdout + done.stderr)
    except subprocess.TimeoutExpired as err:
        stdout, problem = (err.stdout or b"").decode(errors="replace"), f"timeout after {TIMEOUT_S} s"
        (run_dir / S.FILE_STDOUT).write_text(stdout)
    wall_s = time.perf_counter() - started
    forage = sorted((run_dir / RESULTS_DIR).glob("*ForageData.txt"))
    forage_text = forage[0].read_text() if len(forage) == 1 else None
    collision = sorted((run_dir / RESULTS_DIR).glob("*iAntTagData.txt"))
    collision_text = collision[0].read_text() if len(collision) == 1 else None
    run_files = {n: (run_dir / n).is_file() for n in (S.FILE_QUERIES, S.FILE_POINTS)}
    outcome = read_outcome(identity, argos, stdout, forage_text, collision_text, wall_s, run_files)
    if len(forage) != 1 and not outcome["failed"]:
        outcome["failed"] = f"{len(forage)} ForageData files in results/, expected 1"
    outcome["failed"] = problem or outcome["failed"]
    libs = [find_library(argos["controller_lib"]), find_library(argos["loop_lib"])]
    map_lib = None if identity[S.C.arm] == S.ARMS[0] else find_library(map_library(argos))
    if any(lib is None for lib in libs) or (identity[S.C.arm] != S.ARMS[0] and map_lib is None):
        raise SystemExit(f"stop: a library of {run_dir.name} is missing")
    code_version, code_sha = code_stamp(identity[S.C.arm])
    plan = read_plan(run_dir)
    tool_sha = {**env_stamp[TOOL_SHA_KEY], "make_runs": plan.get("make_runs_sha")}
    stamp = {**env_stamp, TOOL_SHA_KEY: tool_sha, "prereg_sha": plan.get("prereg_sha"), "xml_sha": sha12(run_dir / S.FILE_ARGOS), "code_version": code_version,
             "code_sha": code_sha,
             "lib_sha": {S.L.controller: sha12(libs[0]), S.L.loop: sha12(libs[1]),
                         S.L.map: map_lib and sha12(map_lib)}}
    manifest = build_manifest(identity, argos, stamp, outcome)
    if outcome["failed"]:
        forage_rows = []
    else:
        forage_rows = [[i + 1, v] for i, v in enumerate(outcome["forage"])]
    write_csv(run_dir / S.FILE_FORAGE, S.FORAGE_COLUMNS, forage_rows)
    for name, header in ((S.FILE_QUERIES, S.QUERIES_COLUMNS), (S.FILE_POINTS, S.POINTS_COLUMNS)):
        if identity[S.C.arm] == S.ARMS[0] or outcome["failed"] or not (run_dir / name).is_file():
            write_csv(run_dir / name, header, [])   # vendor (D-014) and failed runs: header only
    (run_dir / S.FILE_MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n")
    return outcome["failed"]


def pending_runs(root: Path) -> list[Path]:
    runs = [root] if (root / S.FILE_ARGOS).is_file() else run_io.find_run_dirs(root)
    out = []
    for run_dir in runs:
        if not (run_dir / S.FILE_ARGOS).is_file():
            continue
        if (run_dir / S.FILE_MANIFEST).is_file():
            if "failed" not in run_io.read_manifest(run_dir)[S.K.params]:
                continue
        out.append(run_dir)
    return out


def preflight(runs: list[Path]) -> str | None:
    """Reason to stop before any run: argos3 or a library is missing."""
    if shutil.which(ARGOS_COMMAND[0]) is None:
        return f"{ARGOS_COMMAND[0]} is not on PATH"
    for run_dir in runs:
        argos = read_argos((run_dir / S.FILE_ARGOS).read_text())
        needed = [argos["controller_lib"], argos["loop_lib"]]
        if S.parse_runid(run_dir.name)[2] != S.ARMS[0]:
            needed.append(map_library(argos))
        for lib in needed:
            if find_library(lib) is None:
                return f"library {lib} ({LIB_SUFFIXES}) is missing, needed by {run_dir.name}. Build first"
    return None


def main(argv: list[str]) -> int:
    if len(argv) != 1 or not Path(argv[0]).is_dir():
        print(__doc__)
        return 2
    runs = pending_runs(Path(argv[0]))
    reason = preflight(runs)
    if reason:
        print(f"stop: {reason}")
        return 2
    commit, dirty, tools_dirty = git_stamp()
    here = Path(__file__).resolve()
    env_stamp = {"git_commit": commit, S.K.git_dirty: dirty, TOOLS_DIRTY_KEY: tools_dirty,
                 TOOL_SHA_KEY: {"run_argos": sha12(here), "schema": sha12(here.with_name("schema.py"))},
                 "argos_version": argos_version(), "machine": f"{platform.system()} {platform.machine()}"}
    failed: list[tuple[str, str]] = []
    for i, run_dir in enumerate(runs, 1):
        print(f"[{i}/{len(runs)}] {run_dir.name}", flush=True)
        reason = run_folder(run_dir, ARGOS_COMMAND, env_stamp)
        if reason:
            print(f"  FAILED: {reason}", flush=True)
            failed.append((run_dir.name, reason))
    print(f"SUMMARY ran={len(runs)} failed={len(failed)}")
    for name, why in failed:
        print(f"  failed {name}: {why}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
