// bench_visit_map: micro-benchmark of the visit map at the professor's scale (DESIGN 5.2, M3-03).
// Stand-alone: links only visit_map. No ARGoS include, no simulator, one core.
//
// Usage: bench_visit_map --out results/real/bench/bench.csv [--replay <run>/points.csv]...
//                        [--replay-rec-period <s>]
// --out alone runs the synthetic input over arenas 10 to 320 m (M3 exit 2).
// Exit 0 when A and B (merge on and off) return the same answer on every query, else 1.
// The csv is written in both cases, so a failure leaves its evidence.
//
// Six structures behind one interface (key = prereg/G1_bench.json structure_names):
//   flat       flat list: one candidate point per query, tested against every stored point
//   grid12     student grid n = 12, minimum 3 x 3 block of counters (GCFA Algorithm 1)
//   grid_eq    student grid n = L / s_min, same block rule
//   A          fine uniform grid (visit_map option A)
//   B          region quadtree, merge on (option B)
//   B_nomerge  region quadtree, merge off
// Every structure gets the same events: an upload of one batch, one query from the nest, then
// (A and B only, as the real controller does in SetMapTarget) a reservation around the answer.

#include "visit_map.h"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <memory>
#include <random>
#include <sstream>
#include <string>
#include <vector>

using namespace InformedSearch;

namespace {

// ---- constants (each with its source) -----------------------------------------------------

const double kCellSize = 0.3125;             // s_min, DESIGN Table 6
const double kNestRadius = 0.456;            // effective radius for xml NestRadius 0.25 (D-006, lf.cpp:112)
const double kRobotMargin = 0.085;           // forage range = arena / 2 - 0.085 (base.cpp:33)
const double kReserveRadius = 1.0;           // r_res start value, DESIGN Table 6
const double kReserveSeconds = 60.0;         // t_res start value, DESIGN Table 6
const double kStaleSeconds = std::numeric_limits<double>::infinity(); // T_stale start value
const std::size_t kStudentBlocks = 12;       // structure 2 (DESIGN 5.2)
const double kArenas[] = {10, 20, 40, 80, 160, 320}; // DESIGN 5.2
const double kReplayArena = 10.0;            // replay inputs come from 10 m runs (prereg/G1_bench.json)

// Synthetic input (DESIGN 5.2): 200 robots x 20 trips. One trip is 200 s of path. At RecPeriod 2 s that
// is 100 points per trip and 400,000 points. Longer periods sample the same path less often (D-036).
const int kRobots = 200;
const int kTrips = 20;
const double kTripPathS = 200.0;             // seconds of path per trip: 100 points x 2 s
const double kRobotSpeedMps = 0.16;          // step per point = speed x rec_period
const double kTurnSd = 0.5;                  // rad per 2 s step, correlated random walk. Scales with sqrt(period)
const double kBaseRecPeriodS = 2.0;          // the period kTurnSd is stated for
const double kSyntheticRecPeriodsS[] = {2.0, 8.0, 25.0}; // D-028, D-036
const double kTripPeriodS = 70.0;            // about 70 s per trip (DESIGN 1, smoke numbers)
const double kReturnJitterS = 10.0;
const std::uint64_t kGeneratorSeed = 20261116;
const std::uint64_t kCandidateSeed = 7;      // flat list candidate stream

const char* const kHeader =
    "structure,arena_m,input,rec_period_s,region_side_m,insert_ops_total,ops_per_query_median,"
    "ops_per_query_p95,ops_per_query_max,memory_bytes,us_per_query_median,cells_touched_pct";

// ---- structures 1 to 3: benchmark-only baselines -----------------------------------------

// Structure 1. A real flat-list server may test several candidates per query. One candidate
// is the lower bound, and it is the cost DESIGN Table 4 and G1 line 1 name (one full scan).
class FlatListMap : public VisitMap {
public:
    explicit FlatListMap(const VisitMapConfig& config)
        : config_(config),
          cols_(CellsAlong(config.min_x, config.max_x, config.cell_size)),
          rows_(CellsAlong(config.min_y, config.max_y, config.cell_size)),
          seen_(cols_ * rows_, 0), touched_(0), operations_(0), rng_(kCandidateSeed) {}

    void Reserve() override {}
    void InsertBatch(const std::vector<Point>& points, double t) override {
        for (std::size_t i = 0; i < points.size(); ++i) {
            const Point& p = points[i];
            ++operations_;
            if (p.x < config_.min_x || p.y < config_.min_y || p.x >= config_.max_x || p.y >= config_.max_y)
                continue;
            const StoredPoint stored = {static_cast<float>(p.x), static_cast<float>(p.y), static_cast<float>(t)};
            stored_.push_back(stored);
            // Bookkeeping for the cells-touched column only. It is not part of MemoryBytes.
            char& seen = seen_[CellIndex(p.y - config_.min_y, config_.cell_size, rows_) * cols_ +
                               CellIndex(p.x - config_.min_x, config_.cell_size, cols_)];
            if (!seen) { seen = 1; ++touched_; }
        }
    }
    void Reserve(const Point&, double, double) override {} // a flat list has no reservation
    bool NearestAvailable(const Point&, double, Point* target) override {
        std::uniform_real_distribution<double> ux(config_.min_x, config_.max_x);
        std::uniform_real_distribution<double> uy(config_.min_y, config_.max_y);
        const Point candidate = {ux(rng_), uy(rng_)};
        const double near2 = 0.25 * config_.cell_size * config_.cell_size;
        bool is_free = true;
        for (std::size_t i = 0; i < stored_.size(); ++i) { // no early exit: one full scan
            ++operations_;
            const double dx = stored_[i].x - candidate.x;
            const double dy = stored_[i].y - candidate.y;
            if (dx * dx + dy * dy <= near2) is_free = false;
        }
        if (is_free) *target = candidate;
        return is_free;
    }
    void Clear() override {
        stored_.clear();
        std::fill(seen_.begin(), seen_.end(), 0);
        touched_ = 0;
        operations_ = 0;
        rng_.seed(kCandidateSeed);
    }

    std::size_t NodeCount() const override { return stored_.size(); }
    std::size_t MemoryBytes() const override { return stored_.size() * sizeof(StoredPoint); }
    std::size_t TouchedCellCount() const override { return touched_; }
    std::uint64_t Operations() const override { return operations_; }

private:
    struct StoredPoint { float x, y, t; }; // 12 bytes: DESIGN Table 4 "400,000 points, 4.8 MB"
    VisitMapConfig config_;
    std::size_t cols_, rows_;
    std::vector<StoredPoint> stored_;
    std::vector<char> seen_;
    std::size_t touched_;
    std::uint64_t operations_;
    std::mt19937_64 rng_;
};

// Structures 2 and 3. One visit counter per block of an n x n grid. The answer is the block whose
// 3 x 3 neighbourhood has the smallest summed count (GCFA Algorithm 1, [S-IS-2]). Ties: the block
// nearest the origin, then the lowest row, then the lowest column. Reads outside the grid are
// not made and not counted. No time, no reservation: the student grid has neither.
class StudentGridMap : public VisitMap {
public:
    StudentGridMap(const VisitMapConfig& config, std::size_t blocks)
        : config_(config), n_(blocks), side_x_((config.max_x - config.min_x) / blocks),
          side_y_((config.max_y - config.min_y) / blocks), counts_(blocks * blocks, 0),
          touched_(0), operations_(0) {}

    double RegionSide() const { return side_x_; }
    std::size_t BlockCount() const { return n_ * n_; }

    void Reserve() override {}
    void InsertBatch(const std::vector<Point>& points, double) override {
        for (std::size_t i = 0; i < points.size(); ++i) {
            const Point& p = points[i];
            ++operations_;
            if (p.x < config_.min_x || p.y < config_.min_y || p.x >= config_.max_x || p.y >= config_.max_y)
                continue;
            std::int32_t& count = counts_[CellIndex(p.y - config_.min_y, side_y_, n_) * n_ +
                                          CellIndex(p.x - config_.min_x, side_x_, n_)];
            if (count == 0) ++touched_;
            ++count;
        }
    }
    void Reserve(const Point&, double, double) override {}
    bool NearestAvailable(const Point& origin, double, Point* target) override {
        bool is_found = false;
        std::int64_t best_sum = 0;
        double best_d2 = 0.0;
        Point best_centre = {0.0, 0.0};
        for (std::size_t row = 0; row < n_; ++row) {
            for (std::size_t col = 0; col < n_; ++col) {
                const Point centre = {config_.min_x + (col + 0.5) * side_x_, config_.min_y + (row + 0.5) * side_y_};
                const double nx = centre.x - config_.nest.x, ny = centre.y - config_.nest.y;
                if (nx * nx + ny * ny <= config_.nest_radius * config_.nest_radius) continue;
                std::int64_t sum = 0;
                const std::size_t r_lo = row == 0 ? 0 : row - 1, r_hi = row + 1 < n_ ? row + 1 : row;
                const std::size_t c_lo = col == 0 ? 0 : col - 1, c_hi = col + 1 < n_ ? col + 1 : col;
                for (std::size_t r = r_lo; r <= r_hi; ++r) {
                    for (std::size_t c = c_lo; c <= c_hi; ++c) sum += counts_[r * n_ + c];
                }
                operations_ += (r_hi - r_lo + 1) * (c_hi - c_lo + 1);
                const double dx = centre.x - origin.x, dy = centre.y - origin.y;
                const double d2 = dx * dx + dy * dy;
                if (!is_found || sum < best_sum || (sum == best_sum && d2 < best_d2)) {
                    is_found = true;
                    best_sum = sum;
                    best_d2 = d2;
                    best_centre = centre;
                }
            }
        }
        if (is_found) *target = best_centre;
        return is_found;
    }
    void Clear() override {
        std::fill(counts_.begin(), counts_.end(), 0);
        touched_ = 0;
        operations_ = 0;
    }

    std::size_t NodeCount() const override { return counts_.size(); }
    std::size_t MemoryBytes() const override { return counts_.size() * sizeof(std::int32_t); }
    std::size_t TouchedCellCount() const override { return touched_; }
    std::uint64_t Operations() const override { return operations_; }

private:
    VisitMapConfig config_;
    std::size_t n_;
    double side_x_, side_y_;
    std::vector<std::int32_t> counts_;
    std::size_t touched_;
    std::uint64_t operations_;
};

// ---- inputs ---------------------------------------------------------------------------------

// One robot return: its uploaded points and the time of the upload (the query follows at once).
struct Event {
    double t;
    std::vector<Point> points;
};

VisitMapConfig MakeConfig(double arena_m) {
    const double half = arena_m / 2.0 - kRobotMargin;
    const VisitMapConfig config = {-half, -half, half, half, kCellSize, {0.0, 0.0}, kNestRadius, kStaleSeconds};
    return config;
}

// Correlated random walk from the nest, reflected at the forage range.
std::vector<Event> MakeSyntheticEvents(const VisitMapConfig& config, double rec_period_s) {
    std::mt19937_64 rng(kGeneratorSeed);
    std::uniform_real_distribution<double> heading0(0.0, 2.0 * M_PI);
    std::uniform_real_distribution<double> jitter(0.0, kReturnJitterS);
    const double step_m = kRobotSpeedMps * rec_period_s;
    const int points_per_trip = static_cast<int>(std::llround(kTripPathS / rec_period_s));
    std::normal_distribution<double> turn(0.0, kTurnSd * std::sqrt(rec_period_s / kBaseRecPeriodS));
    std::vector<Event> events;
    for (int robot = 0; robot < kRobots; ++robot) {
        for (int trip = 0; trip < kTrips; ++trip) {
            Event event;
            event.t = (trip + 1) * kTripPeriodS + jitter(rng);
            double x = config.nest.x, y = config.nest.y, heading = heading0(rng);
            for (int step = 0; step < points_per_trip; ++step) {
                heading += turn(rng);
                x += step_m * std::cos(heading);
                y += step_m * std::sin(heading);
                if (x > config.max_x) { x = 2 * config.max_x - x; heading = M_PI - heading; }
                if (x < config.min_x) { x = 2 * config.min_x - x; heading = M_PI - heading; }
                if (y > config.max_y) { y = 2 * config.max_y - y; heading = -heading; }
                if (y < config.min_y) { y = 2 * config.min_y - y; heading = -heading; }
                const Point p = {x, y};
                event.points.push_back(p);
            }
            events.push_back(event);
        }
    }
    std::stable_sort(events.begin(), events.end(), [](const Event& a, const Event& b) { return a.t < b.t; });
    return events;
}

// points.csv: t_s,robot,x,y,kind. Visit rows with one (t_s, robot) are one upload. Pickup rows are
// skipped: their upload time is not in the file (the upload writes only the visit rows).
bool ReadReplayEvents(const std::string& path, std::vector<Event>* events) {
    std::ifstream in(path);
    if (!in) return false;
    std::string line;
    std::getline(in, line); // header
    std::string last_robot;
    double last_t = -1.0;
    while (std::getline(in, line)) {
        std::stringstream fields(line);
        std::string t_s, robot, x, y, kind;
        std::getline(fields, t_s, ',');
        std::getline(fields, robot, ',');
        std::getline(fields, x, ',');
        std::getline(fields, y, ',');
        std::getline(fields, kind, ',');
        if (kind != "visit") continue;
        const double t = std::atof(t_s.c_str());
        if (events->empty() || t != last_t || robot != last_robot) {
            Event event;
            event.t = t;
            events->push_back(event);
            last_t = t;
            last_robot = robot;
        }
        const Point p = {std::atof(x.c_str()), std::atof(y.c_str())};
        events->back().points.push_back(p);
    }
    return true;
}

// ---- one benchmark case -------------------------------------------------------------------------

struct Structure {
    std::string key;
    std::unique_ptr<VisitMap> map;
    double region_side_m;
    std::size_t total_cells;
    // collected per case
    std::uint64_t insert_ops;
    std::vector<std::uint64_t> query_ops;
    std::vector<double> query_us;
    std::vector<Point> answers;       // x = NaN when no answer, for the A / B comparison
};

std::uint64_t Percentile(std::vector<std::uint64_t> values, double fraction) {
    if (values.empty()) return 0;
    std::sort(values.begin(), values.end());
    std::size_t rank = static_cast<std::size_t>(std::ceil(fraction * values.size()));
    return values[(rank == 0 ? 1 : rank) - 1];
}

double MedianUs(std::vector<double> values) {
    if (values.empty()) return 0.0;
    std::sort(values.begin(), values.end());
    return values[values.size() / 2];
}

std::vector<Structure> MakeStructures(const VisitMapConfig& config) {
    const std::size_t cells = CellsAlong(config.min_x, config.max_x, config.cell_size) *
                              CellsAlong(config.min_y, config.max_y, config.cell_size);
    const double arena_side = config.max_x - config.min_x;
    const std::size_t equal_blocks = static_cast<std::size_t>(std::llround(arena_side / config.cell_size));
    std::vector<Structure> list;
    list.reserve(6);
    auto add = [&](const std::string& key, VisitMap* map, double side, std::size_t total) {
        Structure s;
        s.key = key;
        s.map.reset(map);
        s.region_side_m = side;
        s.total_cells = total;
        s.insert_ops = 0;
        list.push_back(std::move(s));
    };
    add("flat", new FlatListMap(config), 0.0, cells);
    StudentGridMap* coarse = new StudentGridMap(config, kStudentBlocks);
    add("grid12", coarse, coarse->RegionSide(), coarse->BlockCount());
    StudentGridMap* fine = new StudentGridMap(config, equal_blocks);
    add("grid_eq", fine, fine->RegionSide(), fine->BlockCount());
    add("A", new GridVisitMap(config), config.cell_size, cells);
    add("B", new QuadtreeVisitMap(config, true), config.cell_size, cells);
    add("B_nomerge", new QuadtreeVisitMap(config, false), config.cell_size, cells);
    return list;
}

// Replays the events on every structure. Returns false if A and B disagree on any query.
bool RunCase(const std::string& input, double arena_m, double rec_period_s,
             const VisitMapConfig& config, const std::vector<Event>& events, std::ofstream& csv) {
    std::vector<Structure> structures = MakeStructures(config);
    const Point nest = config.nest;
    for (std::size_t e = 0; e < events.size(); ++e) {
        for (Structure& s : structures) {
            const std::uint64_t before_insert = s.map->Operations();
            s.map->InsertBatch(events[e].points, events[e].t);
            s.insert_ops += s.map->Operations() - before_insert;

            Point target = {0.0, 0.0};
            const std::uint64_t before_query = s.map->Operations();
            const auto start = std::chrono::steady_clock::now();
            const bool is_found = s.map->NearestAvailable(nest, events[e].t, &target);
            const auto stop = std::chrono::steady_clock::now();
            s.query_ops.push_back(s.map->Operations() - before_query);
            s.query_us.push_back(std::chrono::duration<double, std::micro>(stop - start).count());
            const Point none = {std::nan(""), std::nan("")};
            s.answers.push_back(is_found ? target : none);
            if (is_found) s.map->Reserve(target, kReserveRadius, events[e].t + kReserveSeconds);
        }
    }

    bool is_equal = true;
    const Structure& a = structures[3];
    for (std::size_t other = 4; other < structures.size(); ++other) {
        std::size_t shown = 0;
        for (std::size_t q = 0; q < a.answers.size(); ++q) {
            const Point pa = a.answers[q], pb = structures[other].answers[q];
            const bool is_same = (std::isnan(pa.x) && std::isnan(pb.x)) || (pa.x == pb.x && pa.y == pb.y);
            if (is_same) continue;
            is_equal = false;
            if (shown++ < 5) {
                std::fprintf(stderr, "EQUIVALENCE FAIL input=%s arena=%g query=%zu A=(%g,%g) %s=(%g,%g)\n",
                             input.c_str(), arena_m, q, pa.x, pa.y, structures[other].key.c_str(), pb.x, pb.y);
            }
        }
    }

    for (const Structure& s : structures) {
        csv << s.key << ',' << arena_m << ',' << input << ',' << rec_period_s << ',' << s.region_side_m << ','
            << s.insert_ops << ',' << Percentile(s.query_ops, 0.5) << ',' << Percentile(s.query_ops, 0.95) << ','
            << Percentile(s.query_ops, 1.0) << ',' << s.map->MemoryBytes() << ',' << MedianUs(s.query_us) << ','
            << 100.0 * s.map->TouchedCellCount() / s.total_cells << '\n';
    }
    csv.flush();
    std::fprintf(stderr, "%s arena=%g rec_period=%g queries=%zu %s\n", input.c_str(), arena_m, rec_period_s, events.size(),
                 is_equal ? "A and B equal" : "A and B DIFFER");
    return is_equal;
}

} // namespace

int main(int argc, char** argv) {
    std::string out_path;
    std::vector<std::string> replay_paths;
    double replay_rec_period_s = 2.0; // the RecPeriod of the replayed runs (DESIGN Table 6 start value)
    for (int i = 1; i < argc; ++i) {
        const std::string arg = argv[i];
        if (arg == "--out" && i + 1 < argc) out_path = argv[++i];
        else if (arg == "--replay" && i + 1 < argc) replay_paths.push_back(argv[++i]);
        else if (arg == "--replay-rec-period" && i + 1 < argc) replay_rec_period_s = std::atof(argv[++i]);
        else {
            std::fprintf(stderr, "usage: %s --out <bench.csv> [--replay <points.csv>]... [--replay-rec-period <s>]\n", argv[0]);
            return 2;
        }
    }
    if (out_path.empty()) {
        std::fprintf(stderr, "stop: --out is required\n");
        return 2;
    }
    const std::filesystem::path out(out_path);
    if (out.has_parent_path()) std::filesystem::create_directories(out.parent_path());
    std::ofstream csv(out_path, std::ios::trunc);
    if (!csv) {
        std::fprintf(stderr, "stop: cannot write %s\n", out_path.c_str());
        return 2;
    }
    csv << kHeader << '\n';

    bool is_equal = true;
    for (std::size_t i = 0; i < sizeof(kArenas) / sizeof(kArenas[0]); ++i) {
        const VisitMapConfig config = MakeConfig(kArenas[i]);
        for (std::size_t j = 0; j < sizeof(kSyntheticRecPeriodsS) / sizeof(kSyntheticRecPeriodsS[0]); ++j) {
            is_equal = RunCase("synthetic", kArenas[i], kSyntheticRecPeriodsS[j], config,
                               MakeSyntheticEvents(config, kSyntheticRecPeriodsS[j]), csv) && is_equal;
        }
    }
    for (std::size_t i = 0; i < replay_paths.size(); ++i) {
        std::vector<Event> events;
        if (!ReadReplayEvents(replay_paths[i], &events)) {
            std::fprintf(stderr, "stop: cannot read %s\n", replay_paths[i].c_str());
            return 2;
        }
        const std::string name = "replay:" + std::filesystem::path(replay_paths[i]).parent_path().filename().string();
        is_equal = RunCase(name, kReplayArena, replay_rec_period_s, MakeConfig(kReplayArena), events, csv) && is_equal;
    }
    return is_equal ? 0 : 1;
}
