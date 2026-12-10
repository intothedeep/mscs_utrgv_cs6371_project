#ifndef IS_INFORMED_PARAMS_H
#define IS_INFORMED_PARAMS_H

// Method parameters of DESIGN Table 6, read from the <CPFA> node of the experiment file.
// Every attribute has a default, so one experiment file runs on the vendor build (it ignores
// the unknown attributes, DESIGN 4.1 and 10) and on ours.
// Add a flag: add one field with its start value, and one ReadParam line in Read().
// The master switch InformedSearch is read by the loop functions, not here.

#include <argos3/core/utility/configuration/argos_configuration.h>
#include <limits>
#include <string>

namespace InformedSearch {

// THROW_ARGOSEXCEPTION names CARGoSException unqualified.
using argos::CARGoSException;

enum SearchMode { kWalk = 0, kSpiral = 1, kHybrid = 2 };

struct InformedParams {
    double cell_size = 0.3125;  // MapCellSize: minimum cell s_min (m), fixed
    double rec_period = 2.0;    // RecPeriod: seconds between logged points, fixed
    double t_stale = std::numeric_limits<double>::infinity(); // TStale (s). Attribute <= 0 = never stale
    double r_res = 1.0;         // RRes: reservation radius (m)
    double t_res = 60.0;        // TRes: reservation time (s)
    double q_map = 0.0;         // QMap: P(map target before pheromone) for a robot without fidelity
    int map_grid = 0;           // MapGrid: 1 = option A fine grid, 0 = option B quadtree (R6 fallback)
    double r_halo = 0.0;        // RHalo: T5 food halo radius (m), 0 = off (D-024)
    SearchMode search_mode = kWalk; // SearchMode: walk, spiral or hybrid (D-025)
    double spiral_gap = 0.18;   // SpiralGap: leg unit g (m), fixed (D-025)
    double crowd_window = 1.0;  // CrowdWindow: seconds that merge collision flags into one event, fixed
    int crowd_events = 2;       // CrowdEvents: c_crowd, events that end a hybrid spiral, fixed
    int block_tour = 0;         // BlockTour: T6, 0 = off, 1 = tour the 2 x 2 block (D-037)
    int sense_on_travel = 0;    // SenseOnTravel: T7, 0 = off, 1 = sense food every 0.5 s on a map trip (D-055),
                                // 2 = T7b: as 1, and a find also calls Stop() (D-065)
    double switch_within = 0.0; // SwitchWithin (m): vendor switch-to-search test on a map trip while the robot is
                                // within this distance of the target. 0 = off. A large value = anywhere (D-064)
    double arrive_radius = 0.0; // ArriveRadius (m): arrival test at a map target. 0 = the vendor
                                // TargetDistanceTolerance (0.05 m in every experiment file), so v5 stays bit-identical (D-064)
    double dist_cap = 0.0;      // DistCap (m): 0 = none. Not built: a non-zero value throws
    int map_target = 1;         // MapTarget: S5 ablation (D-092). 1 = the map gives the random-branch target (v6 behaviour).
                                // 0 = the vendor random wall point. The q_map draw still skips the pheromone branch

    void Read(argos::TConfigurationNode& node) {
        ReadParam(node, "MapCellSize", cell_size);
        ReadParam(node, "RecPeriod", rec_period);
        double t_stale_attr = 0.0;
        ReadParam(node, "TStale", t_stale_attr);
        // XML cannot hold infinity for an istream read, so 0 stands for "forever".
        t_stale = t_stale_attr > 0.0 ? t_stale_attr : std::numeric_limits<double>::infinity();
        ReadParam(node, "RRes", r_res);
        ReadParam(node, "TRes", t_res);
        ReadParam(node, "QMap", q_map);
        ReadParam(node, "MapGrid", map_grid);
        ReadParam(node, "RHalo", r_halo);
        std::string mode = "walk";
        ReadParam(node, "SearchMode", mode);
        if (mode == "walk") search_mode = kWalk;
        else if (mode == "spiral") search_mode = kSpiral;
        else if (mode == "hybrid") search_mode = kHybrid;
        else THROW_ARGOSEXCEPTION("SearchMode must be walk, spiral or hybrid, got \"" << mode << "\"");
        ReadParam(node, "SpiralGap", spiral_gap);
        ReadParam(node, "CrowdWindow", crowd_window);
        ReadParam(node, "CrowdEvents", crowd_events);
        ReadParam(node, "BlockTour", block_tour);
        if (block_tour != 0 && block_tour != 1) THROW_ARGOSEXCEPTION("BlockTour must be 0 or 1, got " << block_tour);
        // The tour covers the block (DESIGN 3.6 T6 form): the reservation must reach its far corner.
        if (block_tour == 1 && search_mode != kWalk) THROW_ARGOSEXCEPTION("BlockTour 1 needs SearchMode walk");
        if (block_tour == 1 && r_res < cell_size * 1.4142135623730951) {
            THROW_ARGOSEXCEPTION("BlockTour 1 needs RRes >= MapCellSize * sqrt(2), got " << r_res);
        }
        ReadParam(node, "SenseOnTravel", sense_on_travel);
        if (sense_on_travel < 0 || sense_on_travel > 2) THROW_ARGOSEXCEPTION("SenseOnTravel must be 0, 1 or 2, got " << sense_on_travel);
        ReadParam(node, "SwitchWithin", switch_within);
        if (switch_within < 0.0) THROW_ARGOSEXCEPTION("SwitchWithin must be >= 0, got " << switch_within);
        ReadParam(node, "ArriveRadius", arrive_radius);
        if (arrive_radius < 0.0) THROW_ARGOSEXCEPTION("ArriveRadius must be >= 0, got " << arrive_radius);
        ReadParam(node, "DistCap", dist_cap);
        if (dist_cap != 0.0) THROW_ARGOSEXCEPTION("DistCap is not built (behaviour not in DESIGN 4.2), use 0");
        ReadParam(node, "MapTarget", map_target);
        if (map_target != 0 && map_target != 1) THROW_ARGOSEXCEPTION("MapTarget must be 0 or 1, got " << map_target);
    }

private:
    // The field's own start value is the default.
    template <typename T>
    static void ReadParam(argos::TConfigurationNode& node, const char* name, T& field) {
        const T start = field;
        argos::GetNodeAttributeOrDefault(node, name, field, start);
    }
};

} // namespace InformedSearch

#endif
