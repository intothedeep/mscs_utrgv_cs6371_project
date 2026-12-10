#ifndef IS_RUN_LOGGER_H
#define IS_RUN_LOGGER_H

// Run logs of DESIGN 5.1: queries.csv and points.csv in the working directory of the run.
// Writes files only. It never draws a random number and never writes state a controller
// reads (DESIGN 4.1). The column lists and the tag below must equal tools/schema.py
// (QUERIES_COLUMNS, POINTS_COLUMNS, METRICS_TAG).

#include <fstream>
#include <iomanip>
#include <sstream>
#include <cstdint>
#include <string>
#include <vector>

namespace InformedSearch {

// Prefix of the one stdout line printed at run end (schema.METRICS_TAG).
constexpr const char* kMetricsTag = "IS_METRICS";

// Fields of one map query row (DESIGN 5.1). nodes_visited is the operation count of the query.
struct MapQueryRow {
    double t_s;
    std::string robot;
    const char* branch;
    std::uint64_t nodes_visited;
    size_t nodes_total;
    size_t leaves_total;
    size_t points_inserted_total;
    double query_us;
    bool has_target;
    double target_x, target_y, dist_m;
};

class RunLogger {
public:
    // Truncate both files and write their headers. Call once, at Init.
    void Open() {
        queries_.open("queries.csv", std::ios::trunc);
        queries_ << "t_s,robot,branch,nodes_visited,nodes_total,leaves_total,points_inserted_total,"
                    "query_us,target_x,target_y,dist_m,reached\n";
        points_.open("points.csv", std::ios::trunc);
        points_ << "t_s,robot,x,y,kind\n";
        Flush();
    }

    // One row per decision. Cost and target columns stay empty here: fidelity, pheromone and random rows
    // run no map query. Rows reach the file in call order (see Drain).
    void LogQuery(double t_s, const std::string& robot, const std::string& branch) {
        std::ostringstream row;
        row << std::fixed << std::setprecision(3) << t_s << ',' << robot << ',' << branch
            << ",,,,,,,,,"; // 9 empty columns after branch
        Append(row.str(), false);
    }

    // One row for a map query (branch map or fallback_random): cost columns filled (M3-06). A row with
    // an answer stays open until SetReached gives its last column, because `reached` is known only at
    // trip end. A row with no answer is complete, its target and reached columns empty.
    // Returns the row number for SetReached.
    size_t LogMapQuery(const MapQueryRow& q) {
        std::ostringstream row;
        row << std::fixed << std::setprecision(3) << q.t_s << ',' << q.robot << ',' << q.branch << ','
            << static_cast<unsigned long long>(q.nodes_visited) << ','
            << static_cast<unsigned long long>(q.nodes_total) << ','
            << static_cast<unsigned long long>(q.leaves_total) << ','
            << static_cast<unsigned long long>(q.points_inserted_total) << ',' << q.query_us;
        if (q.has_target) row << ',' << q.target_x << ',' << q.target_y << ',' << q.dist_m << ',';
        else row << ",,,,";
        return Append(row.str(), q.has_target);
    }

    // Trip end of an open row: 1 if the robot reached the answer, else 0.
    void SetReached(size_t row, bool is_reached) {
        rows_[row].text += is_reached ? '1' : '0';
        rows_[row].is_open = false;
        Drain();
    }

    // Run end: a trip still open never reached its answer.
    void CloseOpenRows() {
        for (size_t i = written_; i < rows_.size(); ++i) {
            if (rows_[i].is_open) {
                rows_[i].text += '0';
                rows_[i].is_open = false;
            }
        }
        Drain();
    }

    // One row per point. kind is "pickup" (logged at the pickup, every arm that runs our build)
    // or "visit" (logged at upload time, switch on only; the replay reads these, D-026).
    void LogPoint(double t_s, const std::string& robot, double x, double y, const char* kind) {
        points_ << std::fixed << std::setprecision(3) << t_s << ',' << robot << ',' << x << ',' << y << ','
                << kind << '\n';
    }

    void Flush() {
        Drain();
        queries_.flush();
        points_.flush();
    }

private:
    struct Row {
        std::string text;
        bool is_open; // true until the reached column is added
    };

    // Rows keep call order: an open row holds back the rows after it, so the file stays in decision
    // order and collect_runs.py can read the last value of a column.
    size_t Append(const std::string& text, bool is_open) {
        const Row row = {text, is_open};
        rows_.push_back(row);
        Drain();
        return rows_.size() - 1;
    }

    void Drain() {
        while (written_ < rows_.size() && !rows_[written_].is_open) {
            queries_ << rows_[written_].text << '\n';
            ++written_;
        }
        queries_.flush();
    }

    std::vector<Row> rows_;
    size_t written_ = 0;
    std::ofstream queries_;
    std::ofstream points_;
};

} // namespace InformedSearch

#endif
