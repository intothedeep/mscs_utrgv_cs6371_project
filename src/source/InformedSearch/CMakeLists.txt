###############################################
# visit_map: pure code, no ARGoS include.
# Our addition. The vendor tree has no such folder.
###############################################

add_library(InformedSearchMap SHARED visit_map.h
                                     visit_map.cpp)

###############################################
# bench_visit_map (M3-03): stand-alone benchmark. Links only the map.
# The top-level link_libraries(${ARGOS_LDFLAGS}) reaches every target, so the benchmark's
# link list is set to the map alone, to keep it free of the simulator.
###############################################

add_executable(bench_visit_map bench_visit_map.cpp)
set_target_properties(bench_visit_map PROPERTIES LINK_LIBRARIES InformedSearchMap)
