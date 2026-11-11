"""
Phase 06 — Infrastructure Capacity & Utilization Analysis Engine.
Implements demand-versus-capacity assessments under standard engineering norms
(IS 1172 for municipal water demand, CEA guidelines for industrial electrical loading).
CRITICAL PRINCIPLE: Never invent utility network capacities. If official utility capacity
headroom is unpublished, status is explicitly flagged as UNAVAILABLE or PROXIMITY_ONLY.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.infrastructure_intelligence.schemas import (
    CapacityStatus,
    DevelopmentUseCase,
)


# Engineering Norms for Demand Estimation
# Indian Standard IS 1172 (Basic Requirements for Water Supply, Drainage and Sanitation)
# CEA (Central Electricity Authority) Load Norms
DEMAND_ESTIMATION_NORMS: Dict[str, Dict[str, float]] = {
    "RESIDENTIAL": {
        "water_lpcd": 135.0,             # Liters per capita per day (IS 1172)
        "sewage_discharge_pct": 80.0,    # 80% of water intake becomes sewage
        "power_kva_per_sqm": 0.05,       # ~50 VA/sq.m for residential
        "solid_waste_kg_per_capita": 0.5,
    },
    "COMMERCIAL": {
        "water_lpcd": 45.0,              # Office occupants
        "sewage_discharge_pct": 85.0,
        "power_kva_per_sqm": 0.12,       # Higher HVAC and lighting load
        "solid_waste_kg_per_capita": 0.3,
    },
    "INDUSTRIAL": {
        "water_lpcd": 70.0,
        "sewage_discharge_pct": 85.0,
        "power_kva_per_sqm": 0.15,       # Connected machinery load
        "solid_waste_kg_per_capita": 0.8,
    },
    "WAREHOUSING_LOGISTICS": {
        "water_lpcd": 30.0,              # Low occupant density
        "sewage_discharge_pct": 90.0,
        "power_kva_per_sqm": 0.03,       # High cube, low occupant power
        "solid_waste_kg_per_capita": 0.2,
    },
    "IT_PARK": {
        "water_lpcd": 45.0,
        "sewage_discharge_pct": 85.0,
        "power_kva_per_sqm": 0.14,       # High density computing & HVAC
        "solid_waste_kg_per_capita": 0.3,
    },
    "DATA_CENTER": {
        "water_lpcd": 25.0,              # Primarily evaporative cooling makeup water
        "sewage_discharge_pct": 70.0,
        "power_kva_per_sqm": 0.80,       # Extreme power density (25-100 MW campus)
        "solid_waste_kg_per_capita": 0.1,
    },
}


class CapacityAnalysisEngine:
    """
    Evaluates infrastructure demand versus available supply headroom
    with transparent distinction between verified figures and unverified estimates.
    """

    def estimate_development_demand(
        self,
        use_case: DevelopmentUseCase,
        built_up_area_sqm: float,
        occupancy_estimate: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Calculates theoretical infrastructure demand using Indian Standards (IS 1172 / CEA).
        """
        norms = DEMAND_ESTIMATION_NORMS.get(
            use_case.value, DEMAND_ESTIMATION_NORMS["COMMERCIAL"]
        )

        # Estimate occupants if not provided (e.g. 10 sqm per person in commercial/IT)
        if occupancy_estimate is None:
            if use_case in [DevelopmentUseCase.COMMERCIAL, DevelopmentUseCase.IT_PARK]:
                occupancy = max(10, int(built_up_area_sqm / 10.0))
            elif use_case == DevelopmentUseCase.RESIDENTIAL:
                occupancy = max(5, int(built_up_area_sqm / 25.0))
            elif use_case in [DevelopmentUseCase.WAREHOUSING_LOGISTICS, DevelopmentUseCase.DATA_CENTER]:
                occupancy = max(10, int(built_up_area_sqm / 100.0))
            else:
                occupancy = max(10, int(built_up_area_sqm / 30.0))
        else:
            occupancy = occupancy_estimate

        # Daily Water Demand (Kilo Liters per Day - KLD)
        daily_water_liters = occupancy * norms["water_lpcd"]
        daily_water_kld = round(daily_water_liters / 1000.0, 2)

        # Daily Sewage Discharge (KLD)
        daily_sewage_kld = round(daily_water_kld * (norms["sewage_discharge_pct"] / 100.0), 2)

        # Connected Electrical Load (kVA / MVA)
        connected_power_kva = round(built_up_area_sqm * norms["power_kva_per_sqm"], 1)
        connected_power_mva = round(connected_power_kva / 1000.0, 3)

        return {
            "use_case": use_case.value,
            "built_up_area_sqm": built_up_area_sqm,
            "estimated_occupants": occupancy,
            "projected_demands": {
                "daily_water_demand_kld": daily_water_kld,
                "daily_sewage_generation_kld": daily_sewage_kld,
                "connected_power_kva": connected_power_kva,
                "connected_power_mva": connected_power_mva,
            },
            "capacity_verification_status": CapacityStatus.ESTIMATED.value,
            "utility_supply_headroom_status": CapacityStatus.UNAVAILABLE.value,
            "disclaimer": (
                "Demands are modeled using National Building Code (NBC 2016) and IS 1172 standards. "
                "Official municipal water connection sanctions and MSEDCL power feeder allocations "
                "must be independently procured via formal statutory application."
            ),
        }
