"""Single Python copy of the run schema (DESIGN.md sections 5.1, 6.4, 6.5; schema_version 2, D-026, D-030 and D-035).

Why one copy: mock and real runs write the same files, and every tool reads the
names from here. A renamed column then fails in one place. Tools never type a
column or key as a string. They read it as an attribute: `S.C.arm`, `S.Q.branch`.
"""
from __future__ import annotations

import re
from types import SimpleNamespace

__all__ = [
    "SCHEMA_VERSION", "SIM_SECONDS", "MOCK_PREFIX", "MOCK_MARK", "METRICS_TAG",
    "ARMS", "ABLATION_ARM_PREFIX", "S2_ARM_PREFIX", "DISTRIBUTIONS", "DISTRIBUTION_CODES", "BRANCHES",
    "SETS", "SET_CELLS", "LAYOUT_SETS",
    "RUN_FILES", "FILE_ARGOS", "FILE_STDOUT", "FILE_MANIFEST", "FILE_FORAGE", "FILE_QUERIES",
    "FILE_POINTS", "HEADER_ONLY_ARMS", "POINT_KINDS", "NO_VISIT_ARMS",
    "RUNS_COLUMNS", "QUERIES_COLUMNS", "QUERIES_TYPES", "QUERIES_REQUIRED",
    "FORAGE_COLUMNS", "POINTS_COLUMNS", "POINTS_TYPES", "FILE_CONFIGS", "CONFIG_COLUMNS",
    "MANIFEST_KEYS", "LIB_SHA_KEYS", "ENV_KEYS", "PARAM_KEYS", "METRICS_KEYS",
    "SHARE_COLUMN_OF_BRANCH", "QUERY_ANSWER_BRANCHES",
    "C", "Q", "F", "P", "K", "L", "E", "PA", "MT",
    "SCORE_PATTERN", "RUNID_PATTERN", "parse_score", "parse_runid", "KIND_MOCK", "KIND_REAL",
]

SCHEMA_VERSION = 2
SIM_SECONDS = 720                 # MaxSimTimeInSeconds (DESIGN 6.1)
MOCK_PREFIX = "MOCK_"             # runid prefix of every mock run
KIND_MOCK, KIND_REAL = "mock", "real"   # folder names: mock/runs, results/mock, results/real
MOCK_MARK = "MOCK"                # value of every mock string that would be a hash or a name
METRICS_TAG = "IS_METRICS"        # prefix of the one stdout line our build prints with run totals

ARMS = ("vendor", "cpfa", "qmap")
ABLATION_ARM_PREFIX = "qmap-"     # arm = qmap-<ablation> in S5
S2_ARM_PREFIX = "qmap-s2c"        # arm = qmap-s2c<NN>, S2 config NN of DESIGN Table 6b (D-029)
DISTRIBUTIONS = ("random", "powerlaw", "clustered")
DISTRIBUTION_CODES = {"random": 0, "clustered": 1, "powerlaw": 2}  # xml10 FoodDistribution
BRANCHES = ("fidelity", "pheromone", "map", "fallback_random", "random")

# Sets of PLAN "Fixed paths". Each has its own run root under runs/ (or mock/runs/).
# S5GATE and S5SMK are build gates of D-092. They hold no evidence: no criteria file, no verdict.
SETS = ("S0", "S0det", "S0v2", "S1", "S2", "S3", "S4", "S5", "S5GATE", "S5SMK", "SMK", "T7", "SW")
def _same_seeds(seeds: range) -> dict[str, range]:
    """One seed range for all 3 distributions."""
    return {d: seeds for d in DISTRIBUTIONS}


# Cells DESIGN 6.1 fixes: arms and seeds per distribution, per set. S0det repeats a cell on
# purpose. T7 follows D-046 (D-057). S5 follows D-092: a new seed block 4001 and up, one range per distribution.
SET_CELLS: dict[str, tuple[tuple[str, ...], dict[str, range]]] = {
    "S0": (("vendor", "cpfa"), _same_seeds(range(3001, 3006))),
    "S0v2": (("vendor", "cpfa"), _same_seeds(range(3001, 3006))),
    "S1": (("cpfa",), _same_seeds(range(1001, 1031))),
    "S3": (("cpfa", "qmap"), _same_seeds(range(2001, 2051))),
    "S4": (("cpfa", "qmap"), _same_seeds(range(2001, 2051))),
    "SMK": (("qmap",), _same_seeds(range(1001, 1002))),
    "T7": (("cpfa", "qmap-ref", "qmap-t7"),
           {"random": range(1001, 1011), "powerlaw": range(1001, 1031), "clustered": range(1001, 1031)}),
    # Recover step-2 screen (D-064, D-065, prereg/step2_screen.json), D-046 tuning seeds
    "SW": (("cpfa", "qmap-ref", "qmap-sw", "qmap-sw1", "qmap-arr", "qmap-t7b"),
           {"random": range(1001, 1011), "powerlaw": range(1001, 1031), "clustered": range(1001, 1031)}),
    # S5 ablation (D-092, prereg/S5_ablation.json): 5 arms, 700 pairs per arm, 3,500 runs.
    "S5": (("cpfa", "qmap", "qmap-q0", "qmap-q1", "qmap-nomap"),
           {"random": range(4001, 4211), "powerlaw": range(4001, 4101), "clustered": range(4001, 4391)}),
    # S5 gates (D-092). GATE replays S3 seeds 2001 to 2003 on the S5 build: a build check, never evidence.
    # SMK checks that qmap-nomap takes no map target (share_map 0, share_random above 0).
    "S5GATE": (("cpfa", "qmap"), _same_seeds(range(2001, 2004))),
    "S5SMK": (("qmap-nomap",), _same_seeds(range(1001, 1002))),
    # S2 factorial of D-068: the control and 16 configs (DESIGN Table 6b), D-046 seeds
    "S2": (("cpfa", *(f"{S2_ARM_PREFIX}{i:02d}" for i in range(1, 9))),  # 8 configs, D-070
           {"random": range(1001, 1011), "powerlaw": range(1001, 1031), "clustered": range(1001, 1031)}),
}
LAYOUT_SETS = ("S3", "S4")        # DESIGN 6.6 items 5 and 6

# DESIGN 6.4: the 6 files of one run folder.
FILE_ARGOS, FILE_STDOUT, FILE_MANIFEST = "run.argos", "stdout.log", "manifest.json"
FILE_FORAGE, FILE_QUERIES, FILE_POINTS = "forage_per_minute.csv", "queries.csv", "points.csv"
RUN_FILES = (FILE_ARGOS, FILE_STDOUT, FILE_MANIFEST, FILE_FORAGE, FILE_QUERIES, FILE_POINTS)
# D-033 a: make_runs.py writes one configs.csv per set folder. Analysis joins it on `arm`.
# It is not a run file and not a runs.csv column source.
FILE_CONFIGS = "configs.csv"
CONFIG_COLUMNS = ("arm", "search_mode", "r_halo", "q_map", "t_res", "block_tour")
# A file with a header and no row is valid only for these arms. The vendor build has no logger
# (D-014). Every arm that runs our build writes pickup rows, so `cpfa` left the points list (D-030).
HEADER_ONLY_ARMS = {FILE_QUERIES: ("vendor",), FILE_POINTS: ("vendor",)}
POINT_KINDS = ("visit", "pickup")   # points.csv `kind` (D-026)
NO_VISIT_ARMS = ("vendor", "cpfa")  # switch off: nothing is uploaded, so no visit row (D-030)


def _names(names: tuple[str, ...]) -> SimpleNamespace:
    """Attribute access to a name list. A name missing from the list raises AttributeError."""
    return SimpleNamespace(**{n: n for n in names})


# DESIGN 6.5, table order.
RUNS_COLUMNS = (
    "schema_version", "mock", "run_id", "set", "arm", "distribution", "seed",
    "collected", "sim_time_s", "complete", "code_commit", "git_dirty",
    "lib_sha_controller", "lib_sha_loop", "nest_radius_xml", "nest_radius_eff", "layout_sha",
    "n_departures", "share_fidelity", "share_pheromone", "share_map", "share_random",
    "travel_s", "search_s", "n_queries", "points_inserted", "nodes_total_end",
    "leaves_total_end", "ops_per_query_median", "ops_per_query_max", "us_per_query_median",
    "targets_reached_share", "collision_s", "collected_4min", "collected_8min",
    "near_pickup_target_share", "n_crowd_switch", "n_halo_dropped", "n_giveup", "n_spiral_start",
    "n_block_tour", "n_block_cells_reached",   # T6 (D-037, D-039). Empty unless block_tour = 1.
    # D-030 and D-033 columns, listed in DESIGN 6.5.
    "pickup_near_share_1m", "pickup_near_prev_same_robot_share_1m", "wall_s",
)

# DESIGN 5.1. Cost and target columns stay empty on rows that ran no map query.
QUERIES_TYPES: dict[str, type] = {
    "t_s": float, "robot": str, "branch": str, "nodes_visited": int, "nodes_total": int,
    "leaves_total": int, "points_inserted_total": int, "query_us": float, "target_x": float,
    "target_y": float, "dist_m": float, "reached": int,
}
QUERIES_COLUMNS = tuple(QUERIES_TYPES)
QUERIES_REQUIRED = ("t_s", "robot", "branch")
FORAGE_COLUMNS = ("minute", "collected")   # collected is cumulative at the end of the minute
POINTS_TYPES: dict[str, type] = {"t_s": float, "robot": str, "x": float, "y": float, "kind": str}
POINTS_COLUMNS = tuple(POINTS_TYPES)

# DESIGN 6.4 plus rules/measurement.md 2.1 (code_version, code_sha, params, env, metrics).
# Keys that sit in the single-run summary reuse its name. Run id comes from the folder name.
MANIFEST_KEYS = (
    "schema_version", "mock", "set", "arm", "distribution", "seed",
    "git_commit", "git_dirty", "lib_sha", "xml_sha", "prereg_sha",
    "nest_radius_xml", "nest_radius_eff", "respawn", "param_set", "layout_sha", "wall_s",
    "code_version", "code_sha", "params", "env", "metrics",
)
# `map` = libInformedSearchMap (D-034). The vendor build has none: its value is None there.
LIB_SHA_KEYS = ("controller", "loop", "map")
ENV_KEYS = ("machine", "argos", "threads")
PARAM_KEYS = ("random_seed", "max_sim_time_s", "food_distribution")  # runs may add more
# Totals the harness takes from the score line and the METRICS_TAG line. None = not printed.
# collision_s is read from the vendor iAntTagData.txt (every arm). n_crowd_switch comes from the
# tag line and stays None unless search_mode is hybrid (D-026). n_halo_dropped comes from the tag
# line too: 0 when the halo is off, None for the vendor arm (D-033). n_giveup and n_spiral_start come
# from the tag line for every arm of our build, 0 when the mode never fires, None for vendor (D-035).
# n_block_tour and n_block_cells_reached are set only when block_tour = 1, else None (D-037, D-039).
METRICS_KEYS = ("collected", "sim_time_s", "complete", "n_departures", "travel_s", "search_s",
                "collision_s", "n_crowd_switch", "n_halo_dropped", "n_giveup", "n_spiral_start",
                "n_block_tour", "n_block_cells_reached")

# Branch value -> share column. A failed map query ends in a random target, so it counts
# as random: the four shares then sum to 1 (D-016).
SHARE_COLUMN_OF_BRANCH = {
    "fidelity": "share_fidelity", "pheromone": "share_pheromone", "map": "share_map",
    "fallback_random": "share_random", "random": "share_random",
}
QUERY_ANSWER_BRANCHES = ("map", "fallback_random")  # rows where the map was asked

C, Q, F, P = (_names(RUNS_COLUMNS), _names(QUERIES_COLUMNS), _names(FORAGE_COLUMNS),
              _names(POINTS_COLUMNS))
K, L, E, PA, MT = (_names(MANIFEST_KEYS), _names(LIB_SHA_KEYS), _names(ENV_KEYS),
                   _names(PARAM_KEYS), _names(METRICS_KEYS))

# DESIGN 6.4. Groups: 1 score, 2 simulated seconds, 3 random seed. The METRICS_TAG line starts
# with letters, so it cannot match.
SCORE_PATTERN = re.compile(r"^\s*([0-9.]+), ([0-9.]+), (\d+)\s*$", re.MULTILINE)
RUNID_PATTERN = re.compile(
    rf"^(?P<mock>{MOCK_PREFIX})?(?P<stamp>\d{{8}}-\d{{6}})_(?P<arm>[a-z0-9-]+)"
    rf"_(?P<distribution>{'|'.join(DISTRIBUTIONS)})_s(?P<seed>\d+)$")


def parse_score(text: str) -> tuple[int, float, int] | None:
    """(collected, sim seconds, seed) of the last score line in stdout, or None."""
    found = SCORE_PATTERN.findall(text)
    if not found:
        return None
    score, sim_time, seed = found[-1]
    return round(float(score)), float(sim_time), int(seed)


def parse_runid(name: str) -> tuple[bool, str, str, str, int] | None:
    """(is_mock, stamp, arm, distribution, seed) of a run folder name, or None."""
    m = RUNID_PATTERN.match(name)
    if m is None:
        return None
    return bool(m["mock"]), m["stamp"], m["arm"], m["distribution"], int(m["seed"])
