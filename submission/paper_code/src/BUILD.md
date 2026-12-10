# Build `src/` into `build_ours/`

Same configure command as the vendor build in `README.md`, with our source folder. Run by hand from the project root `submodule_project/` (D-087).

```bash
mkdir -p build_ours && cd build_ours
cmake ../src -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_BUILD_TYPE=Release
make -j1
```

- `-DCMAKE_POLICY_VERSION_MINIMUM=3.5`: `src/CMakeLists.txt` keeps the vendor line `cmake_minimum_required(VERSION 2.8.12)`, which CMake 4 rejects.
- No other build edit yet. Edit only after M2 exit 1 fails, each edit with a WHY comment (BCM §6).
- `BUILD_EVOLVER` is off by default. So `source/ga-mpi/`, `source/evolver.cpp`, `source/makefile` and `source/makevars` are not in any target. They are kept as copied, never deleted.
- New target `InformedSearchMap` (`source/InformedSearch/visit_map.cpp`). `CPFA_controller` links it. The other new files are headers.
- Libraries land in `build_ours/source/CPFA/`: `libCPFA_controller`, `libCPFA_loop_functions`.
