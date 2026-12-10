# Deck text: Robotics-Final Presentation_updated.pptx


## Slide 1

### Text

- Enhancing Central-Place Foraging Algorithms
- Using Adaptive Quadtree Spatial Memory
- Project #2

### Notes


### Images


## Slide 2

### Text

- Problem Statement
- The project brief, "Informed Search for Foraging Robot Swarms" asks for a more efficient way to store visited locations so a central server can quickly find an unvisited region, because pheromones keep pulling the robots back to known clusters.

### Notes


### Images


## Slide 3

### Text

- Research Objective
- The goal is to find an efficient way to store visited locations so the server can quickly find an unvisited region.

### Notes


### Images

- img/slide3_image1.png

## Slide 4

### Text

- Original CPFA

### Notes


### Images

- img/slide4_image2.png

## Slide 5

### Text

- Proposed Solution
- The proposed solution is informed search: the nest server keeps track of where robots have already been and sends them to unexplored areas, instead of having them search at random. 
- Record fewer points (Phase 1). Robots log their position at a set interval and skip any point within sensing range of one already logged. They upload only new cells to the server.
- Use an adaptive quadtree (Phase 1). The server stores visits in a quadtree where each cell holds a visit count and a last-visited time. A cell splits only when it collects enough points, so explored areas get fine detail while empty areas stay as big cells. This fixes the fixed grid's weakness, where cells grow with the arena.
- Fast query (Phase 1). The server finds the least-visited cell, weighted by distance from the nest, in about O(log n) instead of scanning every point. Visit counts can optionally decay so old areas become worth revisiting.
- Smarter search (Phase 2). The random search target is replaced with "travel to the chosen unvisited region, then do a local random walk there."
- Reservations (Phase 2). A region is marked as claimed when a robot is sent there, so two robots don't get the same target.
- Balance with pheromones (Phase 2). Coverage search should mainly kick in when no good pheromone exists.

### Notes


### Images


## Slide 6

### Text

- What is the Modified Algorithm?
- The modified algorithm is CPFA plus a shared visitation quadtree.
- Log visits: while searching, each robot records its position once per second and skips any point within 0.15 meters of one it already logged.
- Upload at the nest: when it returns, it adds those points to a quadtree on the central server.
- Adaptive quadtree: it covers the 10×10 meter arena. A cell splits into 4 once it holds 8 points, down to 5 levels, so busy areas get fine detail and empty areas stay as big cells.
- Guided search: pheromones and site fidelity work exactly as in CPFA. Only when a robot has neither, 25% of the time, it goes to the center of the least-visited unreserved cell and searches there. The rest of the time it searches at random as usual.
- Reservations: the chosen cell is claimed for 60 seconds, so other robots don't get sent to the same spot.

### Notes


### Images


## Slide 7

### Text

- What Configurations did we use?
-  CPFA parameters weren't re-tuned for the modified algorithm.
- Setup:
- Arena: 10 × 10 m, with walls around the edge.
- Robots: 24, in 4 groups of 6 around the nest.
- Nest: centered at (0, 0). Its radius is set to 0.137 initially, which the code scales up to the required 0.25 m.
- Resources: 256 items, each with a 0.05 m radius.
- Time: 12 minutes of simulated time (720 s), at 32 simulation steps per second.
- Runs: seeds 1–50 for each distribution, with the same seeds for both algorithms so every run has a direct pair.
- Distributions: Random spreads the 256 items uniformly. Clustered uses 4 clusters of 8 × 8 items. Power-law mixes a few big clusters with many small ones and singles.

### Notes


### Images


## Slide 8

### Text

- Results: Collection Performance

### Notes


### Images

- img/slide8_image3.png

## Slide 9

### Text

- Statistical Significance
- Paired Wilcoxon signed-rank test, same seeds for both algorithms
- Random: p = 0.86, no difference
- Power-law: p = 0.071, an improvement that isn't statistically significant
- Clustered: p = 0.0028, a significant drop; the quadtree won 14 seeds, tied 2 and lost 34

### Notes


### Images


## Slide 10

### Text

- Query Cost

### Notes


### Images

- img/slide10_image4.png

## Slide 11

### Text

- Why Clustered Got Worse
- We don’t have a definitive answer, but the most likely reason is that the quadtree steers robots away from the clusters, which is where the food is.
- With clustered food, all 256 items sit in 4 tight clusters and the rest of the arena is empty. The cluster areas are where robots spend the most time, so they build up the highest visit counts. The guided search then picks the least-visited cell, which is almost always empty floor. When a robot with no pheromone or remembered site gets a guided trip, it ends up walking to a far, empty part of the arena, and with no timeout it can spend a long time there finding nothing.

### Notes


### Images


## Slide 12

### Text

- Variant B (Nearest Available Cell)
- Variant B: one robot trip
- server step
- Robot returns and sends the places it visited
- Server picks the closest place no robot has visited
- Server books that area for 60 s
- Robot heads there, may start searching on the way
- Robot brings the food back to the nest
- Team variant (slides 5 to 7)
- Variant B
- Target
- least-visited cell
- nearest never-visited, unreserved cell
- Map use
- no pheromone and no site: 25 %
- no site fidelity: 50 %, before pheromones
- Cell split
- at 8 points, 5 levels
- where visited, 5 levels (0.3125 m)
- Logging
- every 1 s, skip within 0.15 m
- at most 100 points per trip
- Reservation
- chosen cell, 60 s
- cells within 1.0 m, 60 s
- Travel
- go to the cell, random walk there
- head toward it, may switch to search
- main differences: where the robot is sent, when the map is used, how it travels
- Same in both: 10 × 10 m arena, 24 robots, 256 items, nest 0.137 in the file (0.25 m in the code), 12 min, 50 paired seeds.
- NEW

### Notes


### Images


## Slide 13

### Text

- Team Variant vs Variant B: Results
- Same task and nest setting (0.137 in the file), 50 paired seeds each. Each cell: change against CPFA.
- Food
- Team variant (least-visited cell)
- Variant B (nearest available cell)
- Random
- no difference, p = 0.86
- no difference, +0.48 %, p = 0.67
- Power-law
- no difference, p = 0.071
- no difference, −1.14 %, p = 0.73
- Clustered
- worse, p = 0.0028
- better, +11.41 %, p = 0.0097
- better than CPFA
- no significant difference
- worse than CPFA
- Same quadtree idea, opposite clustered result. How the target is chosen and used decides the outcome, not the map alone.
- The two variants differ in several settings and in seeds (1 to 50 vs 2001 to 2050), so this does not show which single difference causes it.
- NEW

### Notes


### Images


## Slide 14

### Text

- Same nest setting as slide 7. 50 paired seeds. Above each pair: improvement and 95 % interval.
- Variant B: Collection Performance
- NEW

### Notes


### Images

- img/slide14_image5.png

## Slide 15

### Text

- Variant B: Significance Test
- H0: no difference between Variant B and CPFA (d = B − CPFA per seed, centred on 0).  H1: there is a difference (two-sided).
- Test: paired Wilcoxon signed-rank, normal approximation, seeds with d = 0 dropped.  α = 0.05, critical value |z| = 1.96.
- Food
- CPFA
- Variant B
- Change
- z
- p
- Decision
- Random
- 62.50
- 62.80
- +0.48 %
- 0.43
- 0.67
- keep H0
- Power-law
- 71.80
- 70.98
- −1.14 %
- −0.34
- 0.73
- keep H0
- Clustered
- 91.00
- 101.38
- +11.41 %
- 2.59
- 0.0097
- reject H0: gain
- reject H0
- reject H0
- keep H0
- −1.96
- +1.96
- −3
- −1
- 0
- 1
- 3
- z
- Power-law
- z = −0.34
- p = 0.73 > 0.05
- Random
- z = 0.43
- p = 0.67 > 0.05
- Clustered
- z = 2.59
- p = 0.0097 < 0.05
- Nest: 0.137 in the config file, which the code scales to 0.25 m (the handout value).
- Takeaway: Variant B gives a real gain only on clustered food (+11.41 %, p = 0.0097). On random and power-law food, the change is too small to tell from chance.
- NEW

### Notes


### Images


## Slide 16

### Text

- Lower is better. At 80 m: quadtree 133, fine grid 12,321, same-size grid 582,088 operations per query.
- Synthetic input (400,000 points). At 10 and 20 m the whole arena is visited, so the quadtree answers at once: 0 is not a cost.
- Variant B: Server Cost at Larger Arenas
- NEW

### Notes


### Images

- img/slide16_image6.png

## Slide 17

### Text

- Why the Clustered Results Differ
- Team variant sends robots to far, empty ground. Variant B mostly just points a direction.
- Team variant: go to the least-visited cell
- no food
- 1. The robot walks all the way to the least-visited cell.
- 2. With clustered food, that cell is empty floor far from the food (slide 11).
- Result: long trips that find nothing.
- Variant B: head toward the nearest unvisited cell
- search
- 1. The robot starts toward the target.
- 2. On the way, CPFA's own rule lets the robot stop and start searching (checked every 5 s). In 97 of 100 map trips, it starts searching before it reaches the target.
- Result: the target is only a direction.
- food cluster
- nest
- target cell
- Next step: check whether the map causes the gain. Run the same setup, but give a random target instead of the map.
- 97 of 100: 166.24 of 171.48 map trips per run, clustered food, nest 0.25 in the file.
- NEW

### Notes


### Images


## Slide 18

### Text

- Comparison with the Grid Paper (GCFA)
- Direction only: the metric and the setup differ, so the numbers are not comparable.
- Grid paper (GCFA)
- Team variant
- Variant B
- Metric
- time to collect all 48 items
- items collected in 12 min
- items collected in 12 min
- Setup
- 14 × 14 m, 16 robots
- 10 × 10 m, 24 robots
- 10 × 10 m, 24 robots
- Random
- better: 33 % less time
- no difference, p = 0.86
- no difference, +0.48 %, p = 0.67
- Power-law
- better: 14 % less time
- no difference, p = 0.071
- no difference, −1.14 %, p = 0.73
- Clustered
- no difference
- worse, p = 0.0028
- better, +11.41 %, p = 0.0097
- better than CPFA
- no significant difference
- worse than CPFA
- GCFA marks significance only with asterisks (p < 0.001). Variant B numbers use the same nest setting as the team runs (0.137 in the file).
- NEW

### Notes


### Images


## Slide 19

### Text

- Limitations & Future Work
- Limitations
- The CPFA parameters weren't re-tuned for the quadtree version.
- We only tested the 10×10 m arena.
- Variant B's clustered gain is not yet shown to come from the map. It may come from skipping pheromone trails.
- Same test conditions, but the two variants change several design choices at once (target rule, map-use rate, travel), so we cannot say which one flips the clustered result.
- Future work
- Re-tune the CPFA parameters with the genetic algorithm.
- Run on larger arenas (20 to 80 m) to see if the server-cost advantage turns into more food.
- Test if the map is the cause: keep the 50 % rule, but give a random target instead of the map.
- UPDATED

### Notes


### Images


## Slide 20

### Text

- Conclusion
- Quadtree spatial memory is cheap and practical to run on the server
- It roughly matched or slightly beat CPFA on random and power-law, but significantly hurt clustered
- Guided search helps when food is spread out, and the clustered result shows it needs to be balanced against pheromones

### Notes


### Images


## Slide 21

### Text

- References
- [1] Final Project 2: Informed Search for Foraging Robot Swarms. Course handout, CSCI 6371.
- [2] J. P. Hecker and M. E. Moses. Beyond pheromones: evolving error-tolerant, flexible, and scalable ant-inspired robot swarms. Swarm Intelligence 9:43–70, 2015.
- [3] Gonzalez, Gao, Zhang, and Lu. A Visitation Grid for Complete Coverage Foraging in Robot Swarms. UR 2026, pp. 321–328.
- [4] R. A. Finkel and J. L. Bentley. Quad trees: a data structure for retrieval on composite keys. Acta Informatica 4(1):1–9, 1974.
- [5] C. Pinciroli et al. ARGoS: a modular, parallel, multi-engine simulator for multi-robot systems. Swarm Intelligence 6(4):271–295, 2012.
- [6] F. Wilcoxon. Individual comparisons by ranking methods. Biometrics Bulletin 1(6):80–83, 1945.
- [7] MARSLab-UTRGV. Collision_Free_CPFA source code. github.com/MARSLab-UTRGV/Collision_Free_CPFA.

### Notes


### Images

