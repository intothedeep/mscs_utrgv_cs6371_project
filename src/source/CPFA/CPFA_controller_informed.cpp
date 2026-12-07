#include "CPFA_controller.h"

#include <algorithm>
#include <chrono>
#include <cmath>

/*****
 * Informed search additions to the controller (DESIGN 3.1, 3.6 and 4.2). Kept in their own file so
 * the vendor controller file differs only by the guarded hook lines.
 * Every function here is called only when LoopFunctions->InformedSearch is true.
 * None of them draws from the "argos" random stream, except StartUninformedSearch, which makes the
 * one vendor turn draw of a walk start (it replaces the switch-to-search block of Departing()).
 *****/

// Record: log the position every RecPeriod seconds while searching, skip a point in the same
// minimum cell as the last logged one. A pickup is always handled. FIFO, capacity 100.
// Food halo T5 (D-024): with RHalo > 0 a pickup drops the buffered visit points near it and is
// not buffered, so the map never learns the ground around a find as searched out.
void CPFA_controller::RecordVisit(bool isPickup) {
	const InformedSearch::VisitMapConfig& c = LoopFunctions->MapConfig;
	const InformedSearch::InformedParams& p = LoopFunctions->IsParams;

	size_t period = (size_t)(p.rec_period * SimulationTicksPerSecond() + 0.5);
	if(period == 0) period = 1;
	if(!isPickup && SimulationTick() % period != 0) return;

	const argos::CVector2 position = GetPosition();
	if(isPickup && p.r_halo > 0.0) {
		const double haloSquared = p.r_halo * p.r_halo;
		std::deque<BufferedPoint> kept;
		for(size_t i = 0; i < visitBuffer.size(); i++) {
			const double dx = visitBuffer[i].point.x - position.GetX();
			const double dy = visitBuffer[i].point.y - position.GetY();
			if(dx * dx + dy * dy > haloSquared) kept.push_back(visitBuffer[i]);
		}
		LoopFunctions->NumHaloDropped += visitBuffer.size() - kept.size();
		visitBuffer.swap(kept);
		return;
	}

	const size_t col = InformedSearch::CellIndex(position.GetX() - c.min_x, c.cell_size,
	                                             InformedSearch::CellsAlong(c.min_x, c.max_x, c.cell_size));
	const size_t row = InformedSearch::CellIndex(position.GetY() - c.min_y, c.cell_size,
	                                             InformedSearch::CellsAlong(c.min_y, c.max_y, c.cell_size));
	if(!isPickup && hasLastCell && row == lastCellRow && col == lastCellCol) return;

	BufferedPoint buffered;
	buffered.point.x = position.GetX();
	buffered.point.y = position.GetY();
	buffered.isPickup = isPickup;
	visitBuffer.push_back(buffered);
	if(visitBuffer.size() > VisitBufferCapacity) visitBuffer.pop_front();
	hasLastCell = true;
	lastCellRow = row;
	lastCellCol = col;
}

// Upload: send the buffer with the upload time, then clear it.
void CPFA_controller::UploadVisits() {
	std::vector<InformedSearch::Point> batch;
	for(size_t i = 0; i < visitBuffer.size(); i++) batch.push_back(visitBuffer[i].point);
	const double now = LoopFunctions->getSimTimeInSeconds();
	LoopFunctions->Map->InsertBatch(batch, now);
	LoopFunctions->PointsInserted += batch.size(); // points received, also those the map drops outside its range
	// points.csv keeps every uploaded visit in upload order, for the benchmark replay. A pickup point
	// is already in points.csv (logged at the pickup), so it is not written again (D-026, D-030).
	for(size_t i = 0; i < visitBuffer.size(); i++) {
		if(!visitBuffer[i].isPickup) {
			LoopFunctions->Logger.LogPoint(now, controllerID, visitBuffer[i].point.x, visitBuffer[i].point.y, "visit");
		}
	}
	visitBuffer.clear();
	hasLastCell = false;
}

// Choose: nearest available cell from here, then reserve around it. No answer: random wall
// point as in the vendor, and a fallback_random row.
void CPFA_controller::SetMapTarget() {
	const argos::CVector2 position = GetPosition();
	const InformedSearch::Point origin = {position.GetX(), position.GetY()};
	const double now = LoopFunctions->getSimTimeInSeconds();
	InformedSearch::Point target;

	// Cost of this query: operations (deterministic) and wall time. The query does not change the
	// map, so reading the counters around it changes no answer.
	const std::uint64_t opsBefore = LoopFunctions->Map->Operations();
	const std::chrono::steady_clock::time_point started = std::chrono::steady_clock::now();
	const bool isAnswered = LoopFunctions->Map->NearestAvailable(origin, now, &target);
	const std::chrono::steady_clock::time_point ended = std::chrono::steady_clock::now();

	InformedSearch::MapQueryRow row;
	row.t_s = now;
	row.robot = controllerID;
	row.branch = isAnswered ? "map" : "fallback_random";
	row.nodes_visited = LoopFunctions->Map->Operations() - opsBefore;
	row.nodes_total = LoopFunctions->Map->NodeCount();
	row.leaves_total = LoopFunctions->Map->LeafCount();
	row.points_inserted_total = LoopFunctions->PointsInserted;
	row.query_us = std::chrono::duration<double, std::micro>(ended - started).count();
	row.has_target = isAnswered;
	row.target_x = isAnswered ? target.x : 0.0;
	row.target_y = isAnswered ? target.y : 0.0;
	row.dist_m = isAnswered ? std::sqrt((target.x - origin.x) * (target.x - origin.x) +
	                                    (target.y - origin.y) * (target.y - origin.y)) : 0.0;

	if(isAnswered) {
		LoopFunctions->Map->Reserve(target, LoopFunctions->IsParams.r_res, now + LoopFunctions->IsParams.t_res);
		SetIsHeadingToNest(true); // same as a wall point: turn off error for this
		SetTarget(argos::CVector2(target.x, target.y));
		isMapTarget = true;
		openMapQueryRow = LoopFunctions->LogMapQuery(row); // stays open until the trip ends (reached)
		hasOpenMapQuery = true;
		mapQueryTick = SimulationTick();
	}
	else {
		isMapTarget = false;
		LoopFunctions->LogMapQuery(row);
		SetRandomSearchLocation();
	}
}

// Travel: no switch-to-search test while heading for a map target, unless SwitchWithin > 0 (D-064).
// Then the vendor test of Departing() runs within that distance of the target, on the randomNumber that
// Departing() already drew this tick. So the test adds no RNG draw. At the target, search.
void CPFA_controller::TravelToMapTarget(argos::Real distanceToTarget, argos::Real randomNumber) {
	const InformedSearch::InformedParams& p = LoopFunctions->IsParams;
	if(p.sense_on_travel != 0 && SenseFoodOnTravel()) return; // T7 and T7b (D-055, D-065)
	if(p.switch_within > 0.0 && distanceToTarget <= p.switch_within &&
	   SimulationTick() % (5 * SimulationTicksPerSecond()) == 0 &&
	   randomNumber < LoopFunctions->ProbabilityOfSwitchingToSearching) {
		isMapTarget = false;
		if(hasOpenMapQuery) {
			LoopFunctions->ResolveMapQuery(openMapQueryRow, false); // left before arrival: reached = 0
			hasOpenMapQuery = false;
		}
		LoopFunctions->NumSwitchOnTravel++;
		StartUninformedSearch(true); // vendor walk start, as in Departing()
		return;
	}
	if(distanceToTarget < (p.arrive_radius > 0.0 ? (argos::Real)p.arrive_radius : TargetDistanceTolerance)) {
		LoopFunctions->NumMapArrivals++;
		LoopFunctions->MapOutlegTicksSum += SimulationTick() - mapQueryTick;
		isMapTarget = false;
		if(hasOpenMapQuery) {
			LoopFunctions->ResolveMapQuery(openMapQueryRow, true);
			hasOpenMapQuery = false;
		}
		StartUninformedSearch();
	}
}

// T7 sense_on_travel (D-055): the vendor food check of Searching(), run on the half-second tick of a
// map trip. A find takes the vendor pickup path (SetHoldingFood -> SURVEYING -> RETURNING, site fidelity
// and pheromone as for a search find). The map target is dropped and its queries.csv row ends with
// reached = 0 (the robot did not arrive). No RNG draw here: SetHoldingFood draws only on a find, as in Searching().
bool CPFA_controller::SenseFoodOnTravel() {
	const size_t tripStart = startTime;
	const size_t now = SimulationTick();
	SetHoldingFood();
	if(!IsHoldingFood()) return false;
	// SetHoldingFood books the elapsed time as searching. This trip was travel: move it back.
	searchingTime -= now - tripStart;
	travelingTime += now - tripStart;
	LoopFunctions->LogPickup(controllerID, GetPosition().GetX(), GetPosition().GetY());
	RecordVisit(true);
	isMapTarget = false;
	if(hasOpenMapQuery) {
		LoopFunctions->ResolveMapQuery(openMapQueryRow, false);
		hasOpenMapQuery = false;
	}
	LoopFunctions->NumTravelPickups++;
	// T7b (D-065): after the find the robot must leave the FORWARD toward the old map target (the D-055
	// defect, root_cause.md). Stop() frees it for the next target, as in the vendor switch block.
	if(LoopFunctions->IsParams.sense_on_travel == 2) Stop();
	return true;
}

// Same state change as the vendor switch-to-search block in Departing(). walkOnly (a switch on the out-leg,
// D-064) skips the tour and spiral: there is no arrival cell. isInformed stays false,
// so the uninformed walk runs after the spiral (ctrl.cpp:362). search_mode picks the first step.
void CPFA_controller::StartUninformedSearch(bool walkOnly) {
	Stop();
	SearchTime = 0;
	CPFA_state = SEARCHING;
	travelingTime += SimulationTick() - startTime;
	startTime = SimulationTick();

	if(!walkOnly && LoopFunctions->IsParams.block_tour != 0) { // walk only (Read() checks). The tour skips the walk start draw.
		StartBlockTour();
		return;
	}

	if(!walkOnly && LoopFunctions->IsParams.search_mode != InformedSearch::kWalk) {
		StartSpiral();
		return;
	}

	// Vendor walk start: one random turn.
	if(LoopFunctions->InformedSearch) { // always true here. Keeps every RNG line inside the guard (M2-02).
	argos::Real USV = LoopFunctions->UninformedSearchVariation.GetValue();
	argos::Real rand = RNG->Gaussian(USV);
	argos::CRadians rotation(rand);
	argos::CRadians angle1(rotation.UnsignedNormalize());
	argos::CRadians angle2(GetHeading().UnsignedNormalize());
	argos::CRadians turn_angle(angle1 + angle2);
	argos::CVector2 turn_vector(SearchStepSize, turn_angle);
	SetIsHeadingToNest(false);
	SetTarget(turn_vector + GetPosition());
	}
}

// Spiral and hybrid (D-025): a square spiral outward from the map target.
void CPFA_controller::StartSpiral() {
	const argos::CVector2 centre = GetTarget();
	spiral.centre.x = centre.GetX();
	spiral.centre.y = centre.GetY();
	spiral.gap = LoopFunctions->IsParams.spiral_gap;
	spiralS = 0.0;
	crowdEvents = 0;
	hasCrowdEvent = false;
	isSpiral = true;
	LoopFunctions->NumSpiralStart++;
	SetSpiralTarget(); // never ends on the first step: r_res is larger than one step
}

// Next step target, SearchStepSize further along the spiral. A step outside the forage range or inside
// the nest exclusion disk jumps to the next leg. False when the half-side reaches r_res: the spiral
// ends and the caller runs the vendor walk step.
bool CPFA_controller::SetSpiralTarget() {
	for(;;) {
		spiralS += SearchStepSize;
		size_t leg = 0;
		const InformedSearch::Point point = spiral.At(spiralS, &leg);
		if(spiral.HalfSide(point) >= LoopFunctions->IsParams.r_res) {
			isSpiral = false;
			return false;
		}
		const argos::CVector2 step(point.x, point.y);
		const bool isInRange = ForageRangeX.WithinMinBoundIncludedMaxBoundIncluded(point.x) &&
		                       ForageRangeY.WithinMinBoundIncludedMaxBoundIncluded(point.y);
		const bool isInNest = (step - LoopFunctions->NestPosition).Length() < LoopFunctions->NestRadius;
		if(isInRange && !isInNest) {
			SetIsHeadingToNest(false);
			SetTarget(step);
			return true;
		}
		spiralS = spiral.LegEnd(leg);
	}
}

// Block tour T6 (D-037): the 2 x 2 block of cells, answer cell first, on the side away from the nest.
// The path is the first 3 legs of the square spiral with gap = s_min, mirrored by the nest side.
void CPFA_controller::StartBlockTour() {
	const argos::CVector2 centre = GetTarget();
	tour.centre.x = centre.GetX();
	tour.centre.y = centre.GetY();
	tour.gap = LoopFunctions->IsParams.cell_size;
	tourSignX = centre.GetX() >= LoopFunctions->NestPosition.GetX() ? 1.0 : -1.0;
	tourSignY = centre.GetY() >= LoopFunctions->NestPosition.GetY() ? 1.0 : -1.0;
	tourS = 0.0;
	tourCells = 0;
	isTour = true;
	LoopFunctions->NumBlockTour++;
	CountTourCells(); // the answer cell: the robot stands on its centre
	SetTourTarget();  // never ends on the first step: 3 * s_min is longer than one step
}

// Next step target, SearchStepSize further along the tour, the last one clamped to s = 3 * s_min.
// A step outside the forage range or inside the nest exclusion disk jumps to the leg end, as in
// SetSpiralTarget. False when the tour is done or the jump passes its end: the caller runs the walk step.
bool CPFA_controller::SetTourTarget() {
	const double tourEnd = 3.0 * tour.gap;
	for(;;) {
		if(tourS >= tourEnd) {
			isTour = false;
			return false;
		}
		tourS = std::min(tourS + SearchStepSize, tourEnd);
		size_t leg = 0;
		const InformedSearch::Point path = tour.At(tourS, &leg);
		const double x = tour.centre.x + tourSignX * (path.x - tour.centre.x);
		const double y = tour.centre.y + tourSignY * (path.y - tour.centre.y);
		const argos::CVector2 step(x, y);
		const bool isInRange = ForageRangeX.WithinMinBoundIncludedMaxBoundIncluded(x) &&
		                       ForageRangeY.WithinMinBoundIncludedMaxBoundIncluded(y);
		const bool isInNest = (step - LoopFunctions->NestPosition).Length() < LoopFunctions->NestRadius;
		if(isInRange && !isInNest) {
			SetIsHeadingToNest(false);
			SetTarget(step);
			return true;
		}
		tourS = tour.LegEnd(leg);
	}
}

// A block cell counts when the robot reaches the first step target at or past its centre (cell k at s = k * s_min).
void CPFA_controller::CountTourCells() {
	while(tourCells < 4 && tourS + 1e-9 >= tourCells * tour.gap) {
		tourCells++;
		LoopFunctions->NumBlockCellsReached++;
	}
}

// Hybrid: a control step with collisionFlag true counts as one crowd event unless one was counted in the
// previous CrowdWindow seconds. The CrowdEvents-th event ends the spiral (the vendor walk takes over).
void CPFA_controller::CountCrowdEvent() {
	if(!collisionFlag) return;
	const InformedSearch::InformedParams& p = LoopFunctions->IsParams;
	const size_t window = (size_t)(p.crowd_window * SimulationTicksPerSecond() + 0.5);
	const size_t now = SimulationTick();
	if(hasCrowdEvent && now - lastCrowdEventTick < window) return;

	hasCrowdEvent = true;
	lastCrowdEventTick = now;
	crowdEvents++;
	if(crowdEvents >= p.crowd_events) {
		isSpiral = false;
		LoopFunctions->NumCrowdSwitch++;
	}
}
