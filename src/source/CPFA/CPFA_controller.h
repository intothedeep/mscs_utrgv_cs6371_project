#ifndef CPFA_CONTROLLER_H
#define CPFA_CONTROLLER_H

#include <source/Base/BaseController.h>
#include <source/Base/Pheromone.h>
#include <source/CPFA/CPFA_loop_functions.h>
/* Definition of the LEDs actuator */
#include <argos3/plugins/robots/generic/control_interface/ci_leds_actuator.h>
#include <deque>
#include <source/InformedSearch/spiral_path.h>
#include <source/InformedSearch/visit_map.h>

using namespace std;
using namespace argos;

static unsigned int num_targets_collected = 0;

class CPFA_loop_functions;

class CPFA_controller : public BaseController {

	public:

		CPFA_controller();

		// CCI_Controller inheritence functions
		void Init(argos::TConfigurationNode &node);
		void ControlStep();
		void Reset();

		bool IsHoldingFood();
		bool IsUsingSiteFidelity();
		bool IsInTheNest();

		Real FoodDistanceTolerance;

		void SetLoopFunctions(CPFA_loop_functions* lf);
  
  size_t     GetSearchingTime();//qilu 09/26/2016
  size_t      GetTravelingTime();//qilu 09/26/2016
  string      GetStatus();//qilu 09/26/2016
  size_t      startTime;//qilu 09/26/2016
        

	private:
  string 			controllerID;//qilu 07/26/2016

		CPFA_loop_functions* LoopFunctions;
		argos::CRandom::CRNG* RNG;

		/* pheromone trail variables */
		std::vector<argos::CVector2> TrailToShare;
		std::vector<argos::CVector2> TrailToFollow;
		std::vector<argos::CRay3>    MyTrail;

		/* robot position variables */
		argos::CVector2 SiteFidelityPosition;
  bool			 updateFidelity; //qilu 09/07/2016
  
		vector<CRay3> myTrail;
		CColor        TrailColor;

		bool isInformed;
		bool isHoldingFood;
		bool isUsingSiteFidelity;
		bool isGivingUpSearch;
  
		size_t ResourceDensity;
		size_t MaxTrailSize;
		size_t SearchTime;//for informed search
  
  size_t           searchingTime; //qilu 09/26
  size_t           travelingTime;//qilu 09/26
        
  
		/* iAnt CPFA state variable */
		enum CPFA_state {
			DEPARTING = 0,
			SEARCHING = 1,
			RETURNING = 2,
			SURVEYING = 3
		} CPFA_state;

		/* iAnt CPFA state functions */
		void CPFA();
		void Departing();
		void Searching();
		void Returning();
		void Surveying();

		/* CPFA helper functions */
		void SetRandomSearchLocation();
		void SetHoldingFood();
		void SetLocalResourceDensity();
		void SetFidelityList(argos::CVector2 newFidelity);
		void SetFidelityList();
		bool SetTargetPheromone();

		argos::Real GetExponentialDecay(argos::Real value, argos::Real time, argos::Real lambda);
		argos::Real GetBound(argos::Real value, argos::Real min, argos::Real max);
		argos::Real GetPoissonCDF(argos::Real k, argos::Real lambda);

		void UpdateTargetRayList();

		/* informed search (DESIGN 4.2). Every member below is touched only when LoopFunctions->InformedSearch. */
		static const size_t VisitBufferCapacity = 100; // [TASK] example
		bool isMapTarget = false;   // DEPARTING toward a map target: skip the switch-to-search test
		bool hasOpenMapQuery = false; // a map answer was logged and its trip has not ended (queries.csv reached)
		size_t openMapQueryRow = 0;   // row of that answer in the run logger
		size_t mapQueryTick = 0;      // tick of that answer, for map_outleg_ticks_sum (D-064)
		bool isMapFirst = false;    // this nest decision took the map before the pheromone branch
		bool hasLastCell = false;
		size_t lastCellRow = 0;
		size_t lastCellCol = 0;

		struct BufferedPoint {
			InformedSearch::Point point;
			bool isPickup; // a pickup point is inserted when RHalo = 0, and is not written to points.csv again
		};
		std::deque<BufferedPoint> visitBuffer;

		/* search_mode spiral and hybrid (DESIGN 3.6, D-025) */
		bool isSpiral = false;
		InformedSearch::SpiralPath spiral;
		double spiralS = 0.0;           // path length of the last step target
		int crowdEvents = 0;            // collision events since the spiral began
		bool hasCrowdEvent = false;
		size_t lastCrowdEventTick = 0;

		/* block_tour (DESIGN 3.6 T6 form, D-037). Own flag and own path state, apart from the spiral. */
		bool isTour = false;
		InformedSearch::SpiralPath tour; // centre = answer cell centre, gap = s_min
		double tourS = 0.0;             // path length of the last step target
		double tourSignX = 1.0;         // block lies away from the nest: mirror of the path
		double tourSignY = 1.0;
		size_t tourCells = 0;           // block cells counted in this tour

		void RecordVisit(bool isPickup);
		void UploadVisits();
		void SetMapTarget();
		void TravelToMapTarget(argos::Real distanceToTarget, argos::Real randomNumber);
		bool SenseFoodOnTravel();
		void StartUninformedSearch(bool walkOnly = false);
		void StartSpiral();
		bool SetSpiralTarget();
		void CountCrowdEvent();
		void StartBlockTour();
		bool SetTourTarget();
		void CountTourCells();

		CVector2 previous_position;

		string results_path;
		string results_full_path;
		bool isUsingPheromone;

		unsigned int survey_count;
		/* Pointer to the LEDs actuator */
        CCI_LEDsActuator* m_pcLEDs;
};

#endif /* CPFA_CONTROLLER_H */
