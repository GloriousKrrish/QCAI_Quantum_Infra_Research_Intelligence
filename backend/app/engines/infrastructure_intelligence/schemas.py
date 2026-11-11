"""
Phase 06 — Infrastructure Intelligence Engine Pydantic Schemas.
Typed data contracts for infrastructure assets, network topology, multi-criteria
accessibility, utility proximity, environmental overlays, resilience,
and facility location optimization.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
from pydantic import BaseModel, Field


# ═══════════════════════════════════════════════════════════════════════
# 1. CORE ENUMS
# ═══════════════════════════════════════════════════════════════════════

class InfrastructureCategory(str, Enum):
    TRANSPORTATION = "TRANSPORTATION"
    INDUSTRIAL_LOGISTICS = "INDUSTRIAL_LOGISTICS"
    UTILITIES = "UTILITIES"
    ENVIRONMENTAL = "ENVIRONMENTAL"
    CIVIC = "CIVIC"


class AssetType(str, Enum):
    # Transportation
    EXPRESSWAY = "EXPRESSWAY"
    HIGHWAY = "HIGHWAY"
    ARTERIAL = "ARTERIAL"
    METRO_STATION = "METRO_STATION"
    METRO_LINE = "METRO_LINE"
    RAILWAY_STATION = "RAILWAY_STATION"
    BUS_TERMINAL = "BUS_TERMINAL"
    AIRPORT = "AIRPORT"

    # Industrial & Logistics
    MIDC_ESTATE = "MIDC_ESTATE"
    IT_PARK = "IT_PARK"
    LOGISTICS_PARK = "LOGISTICS_PARK"
    WAREHOUSE_ZONE = "WAREHOUSE_ZONE"
    FREIGHT_TERMINAL = "FREIGHT_TERMINAL"

    # Utilities
    ELECTRIC_SUBSTATION = "ELECTRIC_SUBSTATION"
    TRANSMISSION_LINE = "TRANSMISSION_LINE"
    WATER_TREATMENT_PLANT = "WATER_TREATMENT_PLANT"
    SEWAGE_TREATMENT_PLANT = "SEWAGE_TREATMENT_PLANT"
    WATER_PIPELINE = "WATER_PIPELINE"
    SOLID_WASTE_FACILITY = "SOLID_WASTE_FACILITY"

    # Environmental
    RIVER = "RIVER"
    LAKE = "LAKE"
    FLOODLINE = "FLOODLINE"
    BDP_HILL = "BDP_HILL"
    FOREST_RESERVE = "FOREST_RESERVE"


class CapacityStatus(str, Enum):
    VERIFIED_CAPACITY = "VERIFIED_CAPACITY"      # Authoritative statutory capacity data present
    PROXIMITY_ONLY = "PROXIMITY_ONLY"            # Spatial proximity verified; capacity unstated
    ESTIMATED = "ESTIMATED"                      # Theoretically modeled demand/capacity
    UNVERIFIED = "UNVERIFIED"                    # Data incomplete or preliminary
    UNAVAILABLE = "UNAVAILABLE"                  # No official capacity figures published


class DevelopmentUseCase(str, Enum):
    RESIDENTIAL = "RESIDENTIAL"
    COMMERCIAL = "COMMERCIAL"
    INDUSTRIAL = "INDUSTRIAL"
    WAREHOUSING_LOGISTICS = "WAREHOUSING_LOGISTICS"
    IT_PARK = "IT_PARK"
    DATA_CENTER = "DATA_CENTER"
    MIXED_USE = "MIXED_USE"
    INFRASTRUCTURE_FACILITY = "INFRASTRUCTURE_FACILITY"


class SuitabilityTier(str, Enum):
    HIGHLY_SUITABLE = "HIGHLY_SUITABLE"          # Score >= 80.0
    SUITABLE = "SUITABLE"                        # Score 65.0 - 79.9
    CONDITIONALLY_SUITABLE = "CONDITIONALLY_SUITABLE"  # Score 50.0 - 64.9
    UNSUITABLE = "UNSUITABLE"                    # Score < 50.0


class ProvenanceTier(str, Enum):
    VERIFIED_OFFICIAL = "VERIFIED_OFFICIAL"
    VERIFIED_OPEN_DATA = "VERIFIED_OPEN_DATA"
    COMMERCIAL_LICENSED = "COMMERCIAL_LICENSED"
    ESTIMATED = "ESTIMATED"
    UNVERIFIED_CROWDSOURCED = "UNVERIFIED_CROWDSOURCED"


class RiskTier(str, Enum):
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


# ═══════════════════════════════════════════════════════════════════════
# 2. INFRASTRUCTURE ASSET SCHEMAS
# ═══════════════════════════════════════════════════════════════════════

class InfrastructureAssetRecord(BaseModel):
    asset_id: str
    name: str
    category: InfrastructureCategory
    asset_type: AssetType
    lat: float = Field(ge=-90.0, le=90.0)
    lng: float = Field(ge=-180.0, le=180.0)
    jurisdiction: str = "Pune Metropolitan Region (PMRDA)"
    operating_characteristics: Dict[str, Any] = Field(default_factory=dict)
    capacity_status: CapacityStatus = CapacityStatus.PROXIMITY_ONLY
    capacity_details: Optional[Dict[str, Any]] = None
    provenance_tier: ProvenanceTier = ProvenanceTier.VERIFIED_OFFICIAL
    source_id: str
    attribution: str
    geometry_geojson: Optional[Dict[str, Any]] = None


# ═══════════════════════════════════════════════════════════════════════
# 3. ANALYTICAL SUBSYSTEM SCHEMAS
# ═══════════════════════════════════════════════════════════════════════

class RoadConnectivityAnalysis(BaseModel):
    nearest_highway_name: str
    nearest_highway_distance_km: float
    nearest_expressway_name: str
    nearest_expressway_distance_km: float
    nearest_metro_station_name: str
    nearest_metro_distance_km: float
    nearest_railway_station_name: str
    nearest_railway_distance_km: float
    nearest_airport_name: str
    nearest_airport_distance_km: float
    road_density_km_per_sqkm: float
    circuity_factor: float = Field(ge=1.0, description="Network distance / Straight-line distance")
    network_distance_km: float
    straight_line_distance_km: float
    estimated_transit_time_free_min: float
    estimated_transit_time_peak_min: float
    alternative_routes_count: int
    connectivity_gaps: List[str] = Field(default_factory=list)


class IndustrialLogisticsAnalysis(BaseModel):
    industrial_accessibility_score: float = Field(ge=0.0, le=100.0)
    logistics_connectivity_score: float = Field(ge=0.0, le=100.0)
    nearest_midc_estate_name: str
    nearest_midc_distance_km: float
    nearest_it_park_name: str
    nearest_it_park_distance_km: float
    nearest_freight_terminal_name: str
    nearest_freight_terminal_distance_km: float
    nearby_industrial_clusters: List[Dict[str, Any]] = Field(default_factory=list)
    transport_dependency_note: str
    potential_bottlenecks: List[str] = Field(default_factory=list)
    warehouse_suitability_score: float = Field(ge=0.0, le=100.0)
    manufacturing_suitability_score: float = Field(ge=0.0, le=100.0)
    data_center_suitability_score: float = Field(ge=0.0, le=100.0)


class UtilitiesProximityAnalysis(BaseModel):
    nearest_substation_name: str
    nearest_substation_distance_m: float
    nearest_substation_voltage: str
    nearest_water_treatment_name: str
    nearest_water_treatment_distance_m: float
    nearest_sewage_treatment_name: str
    nearest_sewage_treatment_distance_m: float
    nearest_waste_facility_name: str
    nearest_waste_facility_distance_m: float
    capacity_status: CapacityStatus = CapacityStatus.PROXIMITY_ONLY
    capacity_disclaimer: str = (
        "CRITICAL NOTICE: Geographic proximity to a utility asset (substation/pipeline) "
        "indicates network adjacency but does NOT prove available capacity or sanctioned headroom. "
        "Formal utility feeder sanctions from MSETCL/MSEDCL and PMC Water Dept are required."
    )
    utility_accessibility_score: float = Field(ge=0.0, le=100.0)
    identified_utility_gaps: List[str] = Field(default_factory=list)


class EnvironmentalAnalysis(BaseModel):
    nearest_river_name: str
    nearest_river_distance_m: float
    in_blue_flood_zone: bool = False
    in_red_flood_zone: bool = False
    flood_hazard_level: str
    terrain_elevation_m: float
    terrain_slope_pct: float
    slope_category: str
    is_bdp_or_hill_zone: bool = False
    in_forest_reserve_buffer: bool = False
    environmental_constraint_score: float = Field(ge=0.0, le=100.0, description="100 = No constraints, 0 = Heavy constraints")
    restriction_flags: List[str] = Field(default_factory=list)
    statutory_disclaimer: str = (
        "Environmental proximity metrics reflect regional GIS datasets and flood contours. "
        "They do not replace formal Environment Clearance (EC) under EIA Notification 2006."
    )


class NetworkResilienceAnalysis(BaseModel):
    resilience_score: float = Field(ge=0.0, le=100.0)
    redundancy_level: str
    single_points_of_failure_detected: List[str] = Field(default_factory=list)
    egress_corridors_count: int
    network_bottleneck_index: float = Field(ge=0.0, le=1.0)
    isolated_node_risk: bool = False


class InfrastructureGapAnalysis(BaseModel):
    observed_gaps: List[str] = Field(default_factory=list)
    data_deficiencies: List[str] = Field(default_factory=list)
    infrastructure_density_percentile: float = Field(ge=0.0, le=100.0)
    gap_severity_index: float = Field(ge=0.0, le=100.0)
    distinction_note: str = (
        "Empty/low-density areas reflect both observed rural infrastructure deficits and "
        "unmapped open-data areas. Field reconnaissance is required before concluding total absence."
    )


class SuitabilityScoreBreakdown(BaseModel):
    development_use_case: DevelopmentUseCase
    composite_suitability_score: float = Field(ge=0.0, le=100.0)
    suitability_tier: SuitabilityTier
    factor_scores: Dict[str, float]
    positive_drivers: List[str] = Field(default_factory=list)
    negative_drivers: List[str] = Field(default_factory=list)
    missing_data_alarms: List[str] = Field(default_factory=list)
    confidence_score: float = Field(ge=0.0, le=1.0)


# ═══════════════════════════════════════════════════════════════════════
# 4. MASTER SITE EVALUATION & WORKFLOW SCHEMAS
# ═══════════════════════════════════════════════════════════════════════

class SiteEvaluationRequest(BaseModel):
    site_id: Optional[str] = None
    site_name: str = "Candidate Parcel"
    lat: float = Field(ge=-90.0, le=90.0)
    lng: float = Field(ge=-180.0, le=180.0)
    target_use_case: DevelopmentUseCase = DevelopmentUseCase.WAREHOUSING_LOGISTICS
    custom_weights: Optional[Dict[str, float]] = None


class InfrastructureSiteEvaluation(BaseModel):
    evaluation_id: str
    site_id: str
    site_name: str
    lat: float
    lng: float
    target_use_case: DevelopmentUseCase
    transportation: RoadConnectivityAnalysis
    logistics: IndustrialLogisticsAnalysis
    utilities: UtilitiesProximityAnalysis
    environmental: EnvironmentalAnalysis
    resilience: NetworkResilienceAnalysis
    gaps: InfrastructureGapAnalysis
    suitability: SuitabilityScoreBreakdown
    provenance_hash: str
    evaluated_at: str


class SiteComparisonRequest(BaseModel):
    sites: List[SiteEvaluationRequest] = Field(min_length=2, max_length=10)
    target_use_case: DevelopmentUseCase = DevelopmentUseCase.WAREHOUSING_LOGISTICS


class SiteComparisonResponse(BaseModel):
    comparison_id: str
    target_use_case: DevelopmentUseCase
    evaluated_sites: List[InfrastructureSiteEvaluation]
    ranking: List[Dict[str, Any]]
    pareto_frontier_sites: List[str]
    trade_off_analysis: str


# ═══════════════════════════════════════════════════════════════════════
# 5. QUANTUM-CLASSICAL FACILITY LOCATION SCHEMAS
# ═══════════════════════════════════════════════════════════════════════

class FacilityLocationOptimizationRequest(BaseModel):
    problem_name: str = "Regional Logistics Hub Placement"
    candidate_site_ids: Optional[List[str]] = None
    custom_candidate_sites: Optional[List[Dict[str, Any]]] = None
    num_facilities_to_open: int = Field(default=3, ge=1, le=10)
    redundancy_penalty_radius_km: float = Field(default=4.0, ge=0.5, le=20.0)
    use_quantum_qaoa: bool = False
    qaoa_reps: int = Field(default=1, ge=1, le=4)
    qaoa_shots: int = Field(default=1024, ge=128, le=4096)


class FacilityLocationOptimizationResponse(BaseModel):
    optimization_id: str
    problem_name: str
    num_facilities_to_open: int
    candidate_sites_count: int
    demand_points_count: int
    classical_solution: Dict[str, Any]
    qaoa_solution: Optional[Dict[str, Any]] = None
    solution_agreement_pct: Optional[float] = None
    selected_facility_locations: List[Dict[str, Any]]
    total_demand_weighted_distance_km: float
    total_setup_cost_crore: float
    execution_duration_sec: float
    scientific_narrative: str
    provenance_hash: str


# ═══════════════════════════════════════════════════════════════════════
# 6. REPORTING & HEALTH SCHEMAS
# ═══════════════════════════════════════════════════════════════════════

class InfrastructureReportRequest(BaseModel):
    evaluation_id: Optional[str] = None
    site_evaluation: Optional[InfrastructureSiteEvaluation] = None
    include_methodology: bool = True
    include_due_diligence_checklist: bool = True


class InfrastructureReportResponse(BaseModel):
    report_id: str
    evaluation_id: str
    site_name: str
    markdown_content: str
    executive_summary: str
    integrity_hash: str
    generated_at: str


class InfrastructureHealthResponse(BaseModel):
    status: str = "HEALTHY"
    version: str = "06.0.0"
    registered_assets_count: int
    graph_nodes_count: int
    graph_edges_count: int
    spatial_index_status: str
    database_status: str
    supported_use_cases: List[str]
