"""
Phase 06 — Advanced Infrastructure Intelligence Engine Configuration.
Defines road hierarchy parameters, speed profiles, utility classifications,
environmental buffer thresholds, suitability weights, and system constraints
for the Pune Metropolitan Region (PMR).
"""

from __future__ import annotations

from typing import Dict, List, Tuple
from pydantic import BaseModel, Field


# ═══════════════════════════════════════════════════════════════════════
# 1. GEOGRAPHIC ENVELOPE (PUNE METROPOLITAN REGION)
# ═══════════════════════════════════════════════════════════════════════

class RegionalBounds(BaseModel):
    min_lat: float = Field(default=18.05, description="Southern PMRDA boundary")
    max_lat: float = Field(default=19.15, description="Northern PMRDA boundary")
    min_lng: float = Field(default=73.35, description="Western PMRDA boundary")
    max_lng: float = Field(default=74.45, description="Eastern PMRDA boundary")


PMRDA_BOUNDS = RegionalBounds()


# ═══════════════════════════════════════════════════════════════════════
# 2. ROAD HIERARCHY & OPERATING SPEED PROFILES (IRC-106 / IRC SP-73)
# ═══════════════════════════════════════════════════════════════════════

ROAD_SPEED_PROFILES: Dict[str, Dict[str, float]] = {
    "expressway": {
        "free_flow_speed_kmh": 85.0,
        "peak_speed_kmh": 70.0,
        "congestion_factor": 1.21,
        "capacity_pcu_per_lane_hour": 1800.0,
    },
    "national_highway": {
        "free_flow_speed_kmh": 60.0,
        "peak_speed_kmh": 45.0,
        "congestion_factor": 1.33,
        "capacity_pcu_per_lane_hour": 1500.0,
    },
    "state_highway": {
        "free_flow_speed_kmh": 48.0,
        "peak_speed_kmh": 35.0,
        "congestion_factor": 1.37,
        "capacity_pcu_per_lane_hour": 1200.0,
    },
    "major_arterial": {
        "free_flow_speed_kmh": 38.0,
        "peak_speed_kmh": 24.0,
        "congestion_factor": 1.58,
        "capacity_pcu_per_lane_hour": 1000.0,
    },
    "metro_rail": {
        "free_flow_speed_kmh": 33.0,
        "peak_speed_kmh": 33.0,
        "congestion_factor": 1.00,  # Grade-separated dedicated right-of-way
        "capacity_pcu_per_lane_hour": 25000.0,  # Pass/hr/direction
    },
    "suburban_rail": {
        "free_flow_speed_kmh": 42.0,
        "peak_speed_kmh": 38.0,
        "congestion_factor": 1.10,
        "capacity_pcu_per_lane_hour": 30000.0,
    },
    "local_connector": {
        "free_flow_speed_kmh": 28.0,
        "peak_speed_kmh": 18.0,
        "congestion_factor": 1.55,
        "capacity_pcu_per_lane_hour": 600.0,
    },
}


# ═══════════════════════════════════════════════════════════════════════
# 3. ACCESSIBILITY THRESHOLDS & BENCHMARKS (METERS & KM)
# ═══════════════════════════════════════════════════════════════════════

ACCESSIBILITY_THRESHOLDS: Dict[str, Dict[str, float]] = {
    "highway": {
        "excellent_km": 3.0,
        "good_km": 6.0,
        "fair_km": 12.0,
    },
    "expressway": {
        "excellent_km": 5.0,
        "good_km": 12.0,
        "fair_km": 20.0,
    },
    "metro_station": {
        "excellent_km": 1.5,
        "good_km": 3.5,
        "fair_km": 7.0,
    },
    "railway_station": {
        "excellent_km": 3.0,
        "good_km": 8.0,
        "fair_km": 15.0,
    },
    "airport": {
        "excellent_km": 15.0,
        "good_km": 25.0,
        "fair_km": 40.0,
    },
    "electric_substation": {
        "immediate_m": 1000.0,
        "standard_m": 3000.0,
        "extended_m": 6000.0,
    },
    "water_treatment": {
        "optimal_km": 5.0,
        "acceptable_km": 10.0,
        "extended_km": 18.0,
    },
    "river_floodline": {
        "blue_line_prohibited_m": 50.0,     # 25-year flood line (Prohibited zone)
        "red_line_restrictive_m": 100.0,    # 100-year flood line (Restrictive zone)
        "cautionary_m": 250.0,
    },
    "hill_slope": {
        "gentle_max_pct": 5.0,              # Ideal for development
        "moderate_max_pct": 15.0,           # Standard urban development
        "steep_max_pct": 25.0,              # Engineering restrictions
        "prohibited_min_pct": 25.0,         # UDCPR hill slope preservation
    },
}


# ═══════════════════════════════════════════════════════════════════════
# 4. SUITABILITY MULTI-CRITERIA DECISION WEIGHTS (SUM TO 1.0)
# ═══════════════════════════════════════════════════════════════════════

# Weights for 8 diverse regional development use-cases
SUITABILITY_WEIGHT_PROFILES: Dict[str, Dict[str, float]] = {
    "RESIDENTIAL": {
        "transportation": 0.25,
        "metro_transit": 0.20,
        "utilities": 0.20,
        "environmental": 0.15,
        "civic_amenities": 0.10,
        "network_resilience": 0.10,
    },
    "COMMERCIAL": {
        "transportation": 0.30,
        "metro_transit": 0.25,
        "utilities": 0.15,
        "network_resilience": 0.15,
        "civic_amenities": 0.10,
        "environmental": 0.05,
    },
    "INDUSTRIAL": {
        "highway_freight": 0.30,
        "industrial_cluster": 0.25,
        "power_water_utilities": 0.20,
        "environmental_clearance": 0.15,
        "network_resilience": 0.10,
    },
    "WAREHOUSING_LOGISTICS": {
        "highway_freight": 0.35,
        "expressway_interchange": 0.25,
        "circuity_and_access": 0.15,
        "utilities": 0.15,
        "environmental": 0.10,
    },
    "IT_PARK": {
        "metro_transit": 0.25,
        "highway_access": 0.20,
        "power_telecom_reliability": 0.25,
        "commercial_amenities": 0.15,
        "environmental": 0.15,
    },
    "DATA_CENTER": {
        "substation_dual_feed": 0.35,       # Redundant utility feeds critical
        "flood_free_elevation": 0.25,       # Zero flood tolerance
        "network_resilience": 0.20,
        "transportation": 0.10,
        "fiber_telecom_access": 0.10,
    },
    "MIXED_USE": {
        "metro_transit": 0.25,
        "arterial_road_access": 0.25,
        "utilities": 0.20,
        "civic_amenities": 0.15,
        "environmental": 0.15,
    },
    "INFRASTRUCTURE_FACILITY": {
        "network_centrality": 0.30,
        "arterial_connectivity": 0.25,
        "land_buffer_separation": 0.20,
        "utilities": 0.15,
        "environmental": 0.10,
    },
}


# ═══════════════════════════════════════════════════════════════════════
# 5. INFRASTRUCTURE INTELLIGENCE ENGINE CONFIG
# ═══════════════════════════════════════════════════════════════════════

class InfrastructureConfig(BaseModel):
    app_name: str = "Quantum Estate X — Infrastructure Intelligence Engine"
    version: str = "06.0.0"
    default_crs: str = "EPSG:4326"
    projected_crs: str = "EPSG:32643"
    max_candidate_sites: int = 50
    default_redundancy_radius_km: float = 4.0
    default_facility_cardinality_penalty: float = 120.0
    qaoa_max_shots: int = 4096
    qaoa_default_shots: int = 1024
    qaoa_max_reps: int = 4
    qaoa_default_reps: int = 1
    enable_quantum_qaoa: bool = True
    storage_db_name: str = "quantum_estate_x.db"


CONFIG = InfrastructureConfig()
