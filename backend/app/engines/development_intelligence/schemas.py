"""
Phase 07.1 — Development & Engineering Intelligence Pydantic Schemas.
Typed data contracts for land regulations, zoning permissibility, development rights,
FSI entitlements, setbacks, construction costs, scheduling, and engineering risk.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


# ═══════════════════════════════════════════════════════════════════════
# 1. CORE ENUMS
# ═══════════════════════════════════════════════════════════════════════

class PlanningAuthority(str, Enum):
    PMRDA = "PMRDA"
    PMC = "PMC"
    PCMC = "PCMC"
    MIDC = "MIDC"
    CANTONMENT = "CANTONMENT"
    UNKNOWN = "UNKNOWN"


class LandUseZone(str, Enum):
    R1_RESIDENTIAL = "R1_RESIDENTIAL"          # Pure residential (< 12m road)
    R2_RESIDENTIAL = "R2_RESIDENTIAL"          # General residential (>= 12m road)
    COMMERCIAL_C1 = "COMMERCIAL_C1"            # Local commercial / retail
    COMMERCIAL_C2 = "COMMERCIAL_C2"            # Regional commercial / business district
    INDUSTRIAL_I1 = "INDUSTRIAL_I1"            # Service / light industrial
    INDUSTRIAL_I2 = "INDUSTRIAL_I2"            # Heavy industrial / logistics
    AGRICULTURAL_NO_DEV = "AGRICULTURAL_NO_DEV" # Green / no development zone
    BDP_HILL_SLOPE = "BDP_HILL_SLOPE"          # Bio-Diversity Park / Hill-top & Hill-slope
    PUBLIC_SEMI_PUBLIC = "PUBLIC_SEMI_PUBLIC"  # Civic / institutional
    DEFENCE_SPECIAL = "DEFENCE_SPECIAL"        # Military & NDA buffer zone


class PermissibilityStatus(str, Enum):
    PERMITTED = "PERMITTED"
    PERMITTED_WITH_CONDITIONS = "PERMITTED_WITH_CONDITIONS"
    PROHIBITED = "PROHIBITED"
    REQUIRES_SPECIAL_SANCTION = "REQUIRES_SPECIAL_SANCTION"
    UNVERIFIED = "UNVERIFIED"


class BuildingTypologyEnum(str, Enum):
    RESIDENTIAL_AFFORDABLE = "RESIDENTIAL_AFFORDABLE"
    RESIDENTIAL_STANDARD = "RESIDENTIAL_STANDARD"
    RESIDENTIAL_PREMIUM = "RESIDENTIAL_PREMIUM"
    COMMERCIAL_OFFICE = "COMMERCIAL_OFFICE"
    RETAIL_COMMERCIAL = "RETAIL_COMMERCIAL"
    INDUSTRIAL_MANUFACTURING = "INDUSTRIAL_MANUFACTURING"
    WAREHOUSE_LOGISTICS = "WAREHOUSE_LOGISTICS"
    MIXED_USE_INTEGRATED = "MIXED_USE_INTEGRATED"
    INSTITUTIONAL = "INSTITUTIONAL"


class RegulatoryConfidence(str, Enum):
    VERIFIED_OFFICIAL = "VERIFIED_OFFICIAL"          # Published gazetted authority plan
    VERIFIED_OPEN_DATA = "VERIFIED_OPEN_DATA"        # Extracted from validated open geodata
    USER_SPECIFIED = "USER_SPECIFIED"                # Explicitly entered by surveyor or user
    ESTIMATED_STATUTORY_RULE = "ESTIMATED_STATUTORY_RULE" # Computed via published UDCPR 2020 formulas
    UNVERIFIED_PENDING_SURVEY = "UNVERIFIED_PENDING_SURVEY" # Default fallback awaiting cadastral title
    UNAVAILABLE = "UNAVAILABLE"                      # No statutory data available


class RiskSeverityTier(str, Enum):
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


# ═══════════════════════════════════════════════════════════════════════
# 2. REGULATORY & STATUTORY PARAMETER SCHEMAS
# ═══════════════════════════════════════════════════════════════════════

class RegulatoryParameterRecord(BaseModel):
    parameter_name: str
    value: Any
    unit: Optional[str] = None
    applicable_authority: PlanningAuthority
    source_document: str
    clause_reference: Optional[str] = None
    confidence_state: RegulatoryConfidence = RegulatoryConfidence.ESTIMATED_STATUTORY_RULE
    notes: Optional[str] = None


class FSIEntitlementBreakdown(BaseModel):
    base_fsi: float = Field(..., ge=0.0, description="Inherent basic Floor Space Index (non-chargeable)")
    premium_fsi_max: float = Field(..., ge=0.0, description="Additional FSI purchasable from municipal authority at ASR rates")
    tdr_max: float = Field(..., ge=0.0, description="Maximum permissible Transferable Development Rights utilization")
    ancillary_fsi_ratio: float = Field(..., ge=0.0, description="Ancillary FSI ratio (e.g. 0.60 for commercial, 0.80 for residential)")
    total_maximum_potential_fsi: float = Field(..., ge=0.0, description="Upper bound total potential FSI = Base + Premium + TDR")
    governing_road_width_m: float = Field(..., ge=0.0, description="Abutting road width governing FSI tier under UDCPR Table 6-A")
    applicable_regulation: str = "Maharashtra UDCPR 2020 Clause 6.1 / Table 6-A"
    is_indicative: bool = True
    disclaimer: str = (
        "FSI potential represents statutory maximum under UDCPR 2020 based on road width. "
        "Actual sanction requires payment of premium FSI charges (35% ASR), acquisition of valid TDR, "
        "and formal municipal plan sanction."
    )


class SetbackRequirements(BaseModel):
    front_setback_m: float = Field(..., ge=0.0, description="Minimum distance from road boundary")
    rear_setback_m: float = Field(..., ge=0.0, description="Minimum distance from rear plot boundary")
    side_setback_1_m: float = Field(..., ge=0.0, description="Side margin 1")
    side_setback_2_m: float = Field(..., ge=0.0, description="Side margin 2")
    governing_height_m: float = Field(default=15.0, ge=0.0, description="Building height used for setback derivation")
    rule_description: str = "UDCPR 2020 Chapter 6 Marginal Distances"


class GroundCoverageNorms(BaseModel):
    max_permissible_coverage_pct: float = Field(..., ge=10.0, le=100.0)
    min_open_space_pct: float = Field(..., ge=0.0, le=90.0)
    mandatory_rg_pct: float = Field(default=10.0, ge=0.0, description="Recreational Open Space required on ground")
    mandatory_amenity_pct: float = Field(default=0.0, ge=0.0, description="Amenity space required for layouts > 1.0 ha")
    rule_description: str = "UDCPR 2020 Clause 3.4 / Clause 6.2"


class HeightRestrictionDetails(BaseModel):
    max_permissible_height_m: float = Field(..., ge=0.0)
    governing_reason: str
    road_width_governed_limit_m: float
    airport_funnel_noc_required: bool = False
    defence_clearance_required: bool = False
    fire_safety_classification: str = "NBC 2016 Part 4 Low-Rise (<15m)"


# ═══════════════════════════════════════════════════════════════════════
# 3. ZONING & PERMISSIBILITY SCHEMAS
# ═══════════════════════════════════════════════════════════════════════

class LandUsePermissibilityRecord(BaseModel):
    typology: BuildingTypologyEnum
    status: PermissibilityStatus
    conditions: List[str] = Field(default_factory=list)
    statutory_clause: str
    requires_environmental_clearance: bool = False


class ZoningAssessmentResponse(BaseModel):
    parcel_id: str
    coordinates: List[float] = Field(..., description="[lat, lng]")
    planning_authority: PlanningAuthority
    identified_zone: LandUseZone
    zone_description: str
    permissibility_matrix: List[LandUsePermissibilityRecord]
    identified_reservations: List[str] = Field(default_factory=list)
    special_overlay_restrictions: List[str] = Field(default_factory=list)
    confidence_state: RegulatoryConfidence
    provenance_hash: str


class RegulatoryProfileResponse(BaseModel):
    parcel_id: str
    parcel_name: str
    planning_authority: PlanningAuthority
    identified_zone: LandUseZone
    fsi_entitlements: FSIEntitlementBreakdown
    setbacks: SetbackRequirements
    coverage_norms: GroundCoverageNorms
    height_restrictions: HeightRestrictionDetails
    special_overlays: List[str] = Field(default_factory=list)
    statutory_disclaimers: List[str] = Field(default_factory=list)
    confidence_state: RegulatoryConfidence
    evaluated_at: str
    provenance_hash: str


# ═══════════════════════════════════════════════════════════════════════
# 4. FORWARD-COMPATIBLE SCHEMAS (PHASES 07.2 - 07.8)
# ═══════════════════════════════════════════════════════════════════════

class BuildableAreaDeductions(BaseModel):
    gross_plot_area_sqft: float
    road_widening_deduction_sqft: float = 0.0
    statutory_rg_deduction_sqft: float = 0.0
    amenity_space_deduction_sqft: float = 0.0
    net_developable_plot_area_sqft: float
    deductions_notes: List[str] = Field(default_factory=list)


class BuildableAreaBreakdown(BaseModel):
    gross_plot_area_sqft: float
    net_plot_area_sqft: float
    base_built_up_area_sqft: float
    premium_built_up_area_sqft: float
    tdr_built_up_area_sqft: float
    ancillary_built_up_area_sqft: float
    total_potential_built_up_area_sqft: float
    permissible_ground_coverage_sqft: float
    estimated_floor_count: int
    calculation_steps_trace: List[str] = Field(default_factory=list)


class DevelopmentScenarioProposal(BaseModel):
    scenario_id: str
    scenario_name: str
    typology: BuildingTypologyEnum
    built_up_area_sqft: float
    gross_floor_area_sqft: float
    footprint_area_sqft: float
    floor_count: int
    building_height_m: float
    parking_bays_required: int
    open_space_sqft: float
    construction_cost_crore: float
    estimated_duration_months: int
    is_indicative: bool = True


class ConstructionCostBreakdown(BaseModel):
    typology: BuildingTypologyEnum
    built_up_area_sqft: float
    civil_structural_cost_crore: float
    mep_and_fire_cost_crore: float
    finishing_facade_cost_crore: float
    external_development_cost_crore: float
    statutory_approvals_cost_crore: float
    contingency_cost_crore: float
    total_construction_cost_crore: float
    blended_cost_per_sqft: float
    low_estimate_crore: float
    high_estimate_crore: float
    rate_basis: str = "Pune Region Construction Benchmarks (Q4 2026)"
    assumption_register: List[str] = Field(default_factory=list)


class MaterialQuantityEstimate(BaseModel):
    built_up_area_sqft: float
    concrete_volume_cum: float
    reinforcement_steel_mt: float
    cement_bags_count: int
    sand_volume_cum: float
    aggregate_volume_cum: float
    masonry_blocks_sqm: float
    flooring_sqm: float
    paint_area_sqm: float
    structural_assumptions: str = "RCC Framed Structure conforming to IS 456:2000"
    is_preliminary_estimate: bool = True


class ProjectScheduleMilestone(BaseModel):
    stage_id: int
    stage_name: str
    duration_months: int
    start_month: int
    end_month: int
    dependencies: List[int] = Field(default_factory=list)
    is_critical_path: bool = False
    statutory_approvals_involved: List[str] = Field(default_factory=list)


class ProjectSchedulePlan(BaseModel):
    typology: BuildingTypologyEnum
    total_duration_months: int
    critical_path_stages: List[str]
    milestones: List[ProjectScheduleMilestone]
    delay_scenario_duration_months: int
    weather_monsoon_buffer_months: int = 3


class EngineeringRiskDimension(BaseModel):
    risk_category: str
    severity: RiskSeverityTier
    evidence: str
    source_authority: str
    confidence_score: float
    mitigation_suggestion: str
    requires_human_due_diligence: bool = True


class SustainabilityMetrics(BaseModel):
    rainwater_harvesting_potential_cum_yr: float
    rooftop_solar_pv_potential_kwp: float
    annual_solar_generation_kwh: float
    green_area_provided_sqft: float
    estimated_domestic_water_demand_kld: float
    estimated_sewage_generation_kld: float
    is_green_building_certified: bool = False
    standard_applied: str = "NBC 2016 Part 8 / IS 1172 Water Demand Norms"


# ═══════════════════════════════════════════════════════════════════════
# 5. PHASE 07.3 — SCENARIO GENERATION & 3D MASSING SCHEMAS
# ═══════════════════════════════════════════════════════════════════════

class MassingBlockType(str, Enum):
    PODIUM = "PODIUM"
    TOWER = "TOWER"
    RESIDENTIAL_BLOCK = "RESIDENTIAL_BLOCK"
    OFFICE_BLOCK = "OFFICE_BLOCK"
    RETAIL_BASE = "RETAIL_BASE"
    LOGISTICS_BAY = "LOGISTICS_BAY"
    MANUFACTURING_SHED = "MANUFACTURING_SHED"
    AMENITY_CLUBHOUSE = "AMENITY_CLUBHOUSE"
    PARKING_STRUCTURE = "PARKING_STRUCTURE"


class ScenarioValidationStatus(str, Enum):
    WITHIN_VERIFIED_LIMITS = "WITHIN_VERIFIED_LIMITS"
    WITHIN_INDICATIVE_LIMITS = "WITHIN_INDICATIVE_LIMITS"
    EXCEEDS_DEVELOPMENT_CAPACITY = "EXCEEDS_DEVELOPMENT_CAPACITY"
    CONSTRAINT_VIOLATION = "CONSTRAINT_VIOLATION"
    REQUIRES_REGULATORY_REVIEW = "REQUIRES_REGULATORY_REVIEW"
    BLOCKED = "BLOCKED"


class TypologyParameters(BaseModel):
    """Detailed physical, architectural and statutory parameters for a building typology."""
    typology: BuildingTypologyEnum
    typology_label: str
    description: str
    floor_to_floor_height_m: float = Field(..., gt=0.0)
    typical_floor_plate_min_sqm: float = Field(..., gt=0.0)
    typical_floor_plate_max_sqm: float = Field(..., gt=0.0)
    core_circulation_pct: float = Field(..., ge=0.0, le=50.0)
    efficiency_ratio: float = Field(..., ge=0.5, le=1.0, description="Saleable / carpet to built-up efficiency")
    parking_norm_ecs_per_100sqm: float = Field(..., ge=0.0)
    parking_norm_description: str
    max_typical_floors: int = Field(..., ge=1)
    target_coverage_pct: float = Field(..., ge=10.0, le=80.0)
    structural_system: str
    mep_complexity: str = Field(..., description="LOW | MEDIUM | HIGH | VERY_HIGH")
    indicative_cost_per_sqft: float = Field(..., ge=500.0)
    construction_speed_months_base: int = Field(..., ge=3)
    color_hex: str = "#3B82F6"
    statutory_standard: str = "NBC 2016 / UDCPR 2020"
    provenance_tag: str
    is_user_configurable: bool = True


class BuildingBlockMassing(BaseModel):
    """Volumetric 3D spatial building block envelope with polygon boundary."""
    block_id: str
    block_name: str
    block_type: MassingBlockType
    floor_count: int = Field(..., ge=1)
    floor_to_floor_height_m: float = Field(..., gt=0.0)
    total_height_m: float = Field(..., ge=0.0)
    base_elevation_m: float = 0.0
    footprint_sqm: float = Field(..., ge=0.0)
    footprint_sqft: float = Field(..., ge=0.0)
    gross_floor_area_sqm: float = Field(..., ge=0.0)
    gross_floor_area_sqft: float = Field(..., ge=0.0)
    efficiency_pct: float = Field(default=80.0, ge=40.0, le=100.0)
    net_usable_area_sqm: float = Field(..., ge=0.0)
    polygon_coordinates_wgs84: List[List[float]] = Field(
        ..., description="RFC 7946 GeoJSON exterior ring [[lng, lat], ...] closed polygon"
    )
    color_hex: str = "#3B82F6"
    orientation_deg: float = 0.0
    notes: Optional[str] = None


class DevelopmentScenario(BaseModel):
    """Complete multi-block development scenario on an analysed parcel."""
    scenario_id: str
    parcel_id: str
    parent_scenario_id: Optional[str] = None
    version: int = 1
    scenario_name: str
    typology: BuildingTypologyEnum
    description: str
    blocks: List[BuildingBlockMassing]
    gross_plot_area_sqm: float
    net_plot_area_sqm: float
    total_bua_sqm: float
    total_bua_sqft: float
    achieved_fsi: float
    total_footprint_sqm: float
    ground_coverage_pct: float
    open_space_sqm: float
    open_space_pct: float
    mandatory_rg_provided_sqm: float
    parking_bays_required: int
    parking_bays_provided: int
    estimated_cost_crore: float
    estimated_duration_months: int
    validation_status: ScenarioValidationStatus = ScenarioValidationStatus.WITHIN_INDICATIVE_LIMITS
    validation_messages: List[str] = Field(default_factory=list)
    is_statutory_compliant: bool = True
    permissible_fsi: float = 2.0
    statutory_max_bua_sqm: float = 0.0
    statutory_max_bua_sqft: float = 0.0
    fsi_headroom: float = 0.0
    fsi_headroom_sqft: float = 0.0
    fsi_consumption_efficiency_pct: float = 0.0
    statutory_comparison_rationale: str = ""
    created_at: str
    updated_at: str
    created_by: str = "QuantumEstateX_Engine"
    site_constraints: List[str] = Field(default_factory=list)
    road_width_meters: float = 12.0
    zone: LandUseZone = LandUseZone.R2_RESIDENTIAL
    planning_authority: PlanningAuthority = PlanningAuthority.PMC

    @property
    def gross_built_up_area_sqm(self) -> float:
        return self.total_bua_sqm

    @property
    def total_built_up_area_sqm(self) -> float:
        return self.total_bua_sqm

    @property
    def building_footprint_sqm(self) -> float:
        return self.total_footprint_sqm

    @property
    def fsi_consumed(self) -> float:
        return self.achieved_fsi

    @property
    def carpet_area_sqm(self) -> float:
        return self.total_bua_sqm * 0.72

    @property
    def num_floors(self) -> int:
        return self.floors_above_ground

    @property
    def max_building_height_meters(self) -> float:
        return max((b.total_height_m for b in self.blocks), default=37.2)

    @property
    def floors_above_ground(self) -> int:
        return max((b.floor_count for b in self.blocks), default=12)

    @property
    def basement_levels(self) -> int:
        return 1


class ScenarioValidationResult(BaseModel):
    """Comprehensive statutory and engineering check report for a development scenario."""
    scenario_id: str
    status: ScenarioValidationStatus
    is_compliant: bool
    fsi_compliance: Dict[str, Any]
    coverage_compliance: Dict[str, Any]
    setback_compliance: Dict[str, Any]
    height_compliance: Dict[str, Any]
    open_space_compliance: Dict[str, Any]
    environmental_compliance: Dict[str, Any]
    violations: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    confidence_state: RegulatoryConfidence = RegulatoryConfidence.ESTIMATED_STATUTORY_RULE
    provenance_hash: str


class ScenarioMassingGeoJSONResponse(BaseModel):
    """Standardized RFC 7946 GeoJSON representation for MapLibre 3D rendering."""
    scenario_id: str
    parcel_id: str
    feature_collection: Dict[str, Any]  # GeoJSON FeatureCollection of 3D polygon extrusions
    setback_boundary_geojson: Optional[Dict[str, Any]] = None  # Inset buildable envelope
    open_space_geojson: Optional[Dict[str, Any]] = None  # Mandatory open space polygon
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ScenarioComparisonReport(BaseModel):
    """Side-by-side comparative evaluation of multiple development scenarios."""
    parcel_id: str
    scenarios: List[DevelopmentScenario]
    comparison_metrics: List[Dict[str, Any]]
    ranked_scenarios: List[Dict[str, Any]]
    trade_off_analysis: str
    recommended_scenario_id: Optional[str] = None
    evaluated_at: str


class ScenarioGenerateRequest(BaseModel):
    """Input payload to trigger multi-scenario generation for a parcel."""
    parcel_id: str
    typologies: Optional[List[BuildingTypologyEnum]] = None
    target_road_width_m: Optional[float] = None
    fsi_override: Optional[float] = None
    custom_name: Optional[str] = None


class ScenarioUpdateRequest(BaseModel):
    """Input payload to modify an existing scenario."""
    scenario_id: str
    scenario_name: Optional[str] = None
    block_updates: Optional[List[Dict[str, Any]]] = None  # list of {block_id: ..., floor_count: ..., ...}
    typology: Optional[BuildingTypologyEnum] = None
    parking_bays_provided: Optional[int] = None


class ScenarioCompareRequest(BaseModel):
    """Input payload to compare multiple scenarios for a parcel."""
    parcel_id: str
    scenario_ids: List[str]
    optimization_objective: str = "BALANCED"  # MAX_YIELD | LOW_RISK | BALANCED | FASTEST


# ═══════════════════════════════════════════════════════════════════════
# 6. PHASE 07.4 — CONSTRUCTION COST & MATERIAL INTELLIGENCE SCHEMAS
# ═══════════════════════════════════════════════════════════════════════

class AreaCalculationBasis(str, Enum):
    GROSS_BUILT_UP_AREA = "GROSS_BUILT_UP_AREA"          # Total enclosed slab area (GBUA)
    CHARGEABLE_BUILT_UP_AREA = "CHARGEABLE_BUILT_UP_AREA" # GBUA + Balcony / Common areas
    PLINTH_AREA = "PLINTH_AREA"                          # Footprint area at ground level
    CARPET_AREA = "CARPET_AREA"                          # Net internal usable area (RERA)


class CostProvenanceTier(str, Enum):
    OFFICIAL_PWD_SSR = "OFFICIAL_PWD_SSR"          # Maharashtra PWD Standard Schedule of Rates (2024-2026)
    CPWD_SCHEDULE = "CPWD_SCHEDULE"                # Central Public Works Dept Schedule of Rates
    MARKET_BENCHMARK = "MARKET_BENCHMARK"          # CREDAI-MCHI / JLL Pune Q4-2026 Market Survey
    CONTRACTOR_QUOTATION = "CONTRACTOR_QUOTATION"  # User-provided formal contractor tender quote
    USER_OVERRIDE = "USER_OVERRIDE"                # Manually entered cost assumption
    SYNTHETIC_DEMO = "SYNTHETIC_DEMO"              # Baseline demonstration estimation rates


class TaxTreatment(str, Enum):
    INCLUSIVE_OF_GST = "INCLUSIVE_OF_GST"
    EXCLUSIVE_OF_GST = "EXCLUSIVE_OF_GST"


class CostComponentCategory(str, Enum):
    SITE_PREPARATION = "SITE_PREPARATION"
    EXCAVATION_EARTHWORK = "EXCAVATION_EARTHWORK"
    FOUNDATION_SUBSTRUCTURE = "FOUNDATION_SUBSTRUCTURE"
    RCC_SUPERSTRUCTURE = "RCC_SUPERSTRUCTURE"
    STRUCTURAL_STEEL_REINFORCEMENT = "STRUCTURAL_STEEL_REINFORCEMENT"
    MASONRY_BLOCKWORK = "MASONRY_BLOCKWORK"
    ROOFING_AND_PARAPET = "ROOFING_AND_PARAPET"
    WATERPROOFING = "WATERPROOFING"
    DOORS_AND_WINDOWS = "DOORS_AND_WINDOWS"
    FLOORING_AND_TILING = "FLOORING_AND_TILING"
    PLASTERING_AND_PAINTING = "PLASTERING_AND_PAINTING"
    ELECTRICAL_SYSTEMS = "ELECTRICAL_SYSTEMS"
    PLUMBING_AND_SANITARY = "PLUMBING_AND_SANITARY"
    HVAC_SYSTEMS = "HVAC_SYSTEMS"
    FIRE_FIGHTING_SAFETY = "FIRE_FIGHTING_SAFETY"
    LIFTS_VERTICAL_TRANSPORT = "LIFTS_VERTICAL_TRANSPORT"
    EXTERNAL_DEVELOPMENT = "EXTERNAL_DEVELOPMENT"
    LANDSCAPING_HORTICULTURE = "LANDSCAPING_HORTICULTURE"
    SITE_UTILITIES_INFRA = "SITE_UTILITIES_INFRA"
    CONTINGENCY_ALLOWANCE = "CONTINGENCY_ALLOWANCE"


class ConstructionRateRecord(BaseModel):
    """Detailed unit rate specification from official or market schedules."""
    rate_id: str
    item_name: str
    category: CostComponentCategory
    unit: str = Field(..., description="e.g. sqft, sqm, cum, MT, number, lumpsum")
    rate_value: float = Field(..., ge=0.0)
    currency: str = "INR"
    geographic_applicability: str = "Pune Metropolitan Region"
    source_organization: str
    source_document: str
    effective_date: str
    expiry_review_date: Optional[str] = None
    provenance_tier: CostProvenanceTier
    confidence: float = Field(default=0.85, ge=0.0, le=1.0)
    tax_treatment: TaxTreatment = TaxTreatment.EXCLUSIVE_OF_GST
    notes: Optional[str] = None
    is_user_editable: bool = True


class ComponentCostItem(BaseModel):
    """Component-level line item for the 20-component construction breakdown."""
    component_id: str
    component_name: str
    category: CostComponentCategory
    quantity: float = Field(..., ge=0.0)
    unit: str
    unit_rate: float = Field(..., ge=0.0)
    estimated_cost_inr: float = Field(..., ge=0.0)
    estimated_cost_crore: float = Field(..., ge=0.0)
    percentage_of_total: float = Field(..., ge=0.0, le=100.0)
    rate_source: str
    rate_date: str
    provenance: CostProvenanceTier
    confidence: float
    assumptions: str


class MaterialQuantityItem(BaseModel):
    """Calculated planning quantity for a specific raw building material."""
    material_id: str
    material_name: str
    unit: str
    coefficient: float = Field(..., ge=0.0, description="Quantity per unit basis area")
    coefficient_unit: str
    base_quantity: float = Field(..., ge=0.0)
    wastage_pct: float = Field(default=5.0, ge=0.0, le=25.0)
    gross_quantity: float = Field(..., ge=0.0)
    unit_rate_inr: float = Field(..., ge=0.0)
    total_material_cost_crore: float = Field(..., ge=0.0)
    specification_standard: str
    source_reference: str
    uncertainty_range_pct: float = 10.0


class MaterialQuantityReport(BaseModel):
    """Aggregated preliminary material consumption estimate for the scenario."""
    scenario_id: str
    area_basis: AreaCalculationBasis
    basis_area_sqft: float
    basis_area_sqm: float
    concrete_volume_cum: float
    reinforcement_steel_mt: float
    cement_bags: int
    sand_cum: float
    aggregate_cum: float
    masonry_blocks_sqm: float
    flooring_sqm: float
    paint_area_sqm: float
    waterproofing_sqm: float
    items: List[MaterialQuantityItem]
    total_materials_cost_crore: float
    disclaimer: str = (
        "Preliminary planning estimate calculated via standard empirical coefficients. "
        "Explicitly NOT a structural design schedule or contractor procurement commitment."
    )


class LabourEquipmentItem(BaseModel):
    """Labour trade or equipment mobilization allocation."""
    trade_or_equipment: str
    category: str = Field(..., description="LABOUR | EQUIPMENT | SUPERVISION")
    unit: str = Field(..., description="mandays | months | shifts")
    quantity: float = Field(..., ge=0.0)
    daily_or_monthly_rate_inr: float = Field(..., ge=0.0)
    total_cost_inr: float = Field(..., ge=0.0)
    total_cost_crore: float = Field(..., ge=0.0)
    productivity_basis: str
    source: str


class LabourEquipmentReport(BaseModel):
    """Manpower and equipment fleet requirements for scenario execution."""
    scenario_id: str
    skilled_labour_mandays: int
    unskilled_labour_mandays: int
    supervisory_manmonths: int
    total_labour_cost_crore: float
    equipment_cost_crore: float
    items: List[LabourEquipmentItem]
    peak_workers_count: int
    assumptions: List[str] = Field(default_factory=list)


class CostScenarioTierItem(BaseModel):
    """Cost breakdown for a specific scenario tier (LOW, BASE, HIGH)."""
    scenario_tier: str = Field(..., description="LOW_COST | BASE_COST | HIGH_COST")
    total_construction_cost_crore: float
    blended_cost_per_sqft: float
    blended_cost_per_sqm: float
    hard_cost_crore: float
    mep_cost_crore: float
    finishes_cost_crore: float
    external_infra_cost_crore: float
    contingency_crore: float
    gst_tax_crore: float
    assumptions: List[str] = Field(default_factory=list)


class SensitivityVariableImpact(BaseModel):
    """Single parametric sensitivity variation point."""
    variable_name: str
    base_value: str
    variation_pct: float
    resulting_total_cost_crore: float
    resulting_cost_per_sqft: float
    cost_delta_crore: float


class SensitivityAnalysisReport(BaseModel):
    """Parametric sensitivity matrix analyzing commodity and wage shocks."""
    scenario_id: str
    baseline_cost_crore: float
    baseline_cost_per_sqft: float
    sensitivity_matrix: List[SensitivityVariableImpact]
    risk_summary: str


class ComprehensiveCostEstimateResponse(BaseModel):
    """Primary unified response contract for Phase 07.4 Construction Cost Engine."""
    execution_id: str
    scenario_id: str
    parcel_id: str
    typology: BuildingTypologyEnum
    area_basis: AreaCalculationBasis
    basis_area_sqft: float
    basis_area_sqm: float
    total_cost_crore: float
    blended_cost_per_sqft: float
    blended_cost_per_sqm: float
    components: List[ComponentCostItem]
    material_summary: MaterialQuantityReport
    labour_equipment_summary: LabourEquipmentReport
    scenarios_range: Dict[str, CostScenarioTierItem]
    sensitivity_analysis: SensitivityAnalysisReport
    financial_bridge: Dict[str, Any]
    provenance_hash: str
    engine_version: str = "Phase 07.4 (Q4-2026)"
    created_at: str


class CostEstimateRequest(BaseModel):
    """Input payload to evaluate construction cost for a scenario."""
    scenario_id: str
    area_basis: AreaCalculationBasis = AreaCalculationBasis.GROSS_BUILT_UP_AREA
    contingency_pct: float = Field(default=5.0, ge=0.0, le=20.0)
    gst_rate_pct: float = Field(default=18.0, ge=0.0, le=28.0)
    custom_rate_overrides: Optional[Dict[str, float]] = None
    quality_tier: str = "STANDARD"  # ECONOMY | STANDARD | LUXURY


class MaterialEstimateRequest(BaseModel):
    """Payload to calculate material quantities independently."""
    scenario_id: Optional[str] = None
    typology: BuildingTypologyEnum = BuildingTypologyEnum.RESIDENTIAL_STANDARD
    built_up_area_sqm: float = Field(..., gt=0.0)
    area_basis: AreaCalculationBasis = AreaCalculationBasis.GROSS_BUILT_UP_AREA


class LabourEstimateRequest(BaseModel):
    """Payload to calculate labour and equipment requirements independently."""
    scenario_id: Optional[str] = None
    typology: BuildingTypologyEnum = BuildingTypologyEnum.RESIDENTIAL_STANDARD
    built_up_area_sqm: float = Field(..., gt=0.0)
    estimated_duration_months: int = Field(default=24, ge=1, le=120)
    area_basis: AreaCalculationBasis = AreaCalculationBasis.GROSS_BUILT_UP_AREA


class CostCompareRequest(BaseModel):
    """Payload to compare costs across multiple scenarios."""
    scenario_ids: List[str] = Field(..., min_length=2)
    quality_tier: str = "STANDARD"
    area_basis: AreaCalculationBasis = AreaCalculationBasis.GROSS_BUILT_UP_AREA


class CostReportRequest(BaseModel):
    """Payload to generate an executive construction cost dossier."""
    execution_id: Optional[str] = None
    scenario_id: Optional[str] = None


# ═══════════════════════════════════════════════════════════════════════
# 7. PHASE 07.5 — PROJECT SCHEDULING & ENGINEERING RISK SCHEMAS
# ═══════════════════════════════════════════════════════════════════════

class TaskStatus(str, Enum):
    NOT_STARTED = "NOT_STARTED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    BLOCKED = "BLOCKED"
    DELAYED = "DELAYED"


class ProjectStage(str, Enum):
    PRELIMINARY_INVESTIGATION = "PRELIMINARY_INVESTIGATION"
    SURVEY_SITE_INVESTIGATION = "SURVEY_SITE_INVESTIGATION"
    CONCEPT_DETAILED_DESIGN = "CONCEPT_DETAILED_DESIGN"
    REGULATORY_APPROVALS = "REGULATORY_APPROVALS"
    PROCUREMENT_PLANNING = "PROCUREMENT_PLANNING"
    MOBILIZATION = "MOBILIZATION"
    SITE_PREPARATION = "SITE_PREPARATION"
    EXCAVATION_EARTHWORK = "EXCAVATION_EARTHWORK"
    FOUNDATION_SUBSTRUCTURE = "FOUNDATION_SUBSTRUCTURE"
    STRUCTURAL_CONSTRUCTION = "STRUCTURAL_CONSTRUCTION"
    MASONRY_ENVELOPE = "MASONRY_ENVELOPE"
    ROOFING_WATERPROOFING = "ROOFING_WATERPROOFING"
    ELECTRICAL_PLUMBING = "ELECTRICAL_PLUMBING"
    HVAC_FIRE_PROTECTION = "HVAC_FIRE_PROTECTION"
    FLOORING_FINISHING = "FLOORING_FINISHING"
    EXTERNAL_INFRASTRUCTURE = "EXTERNAL_INFRASTRUCTURE"
    TESTING_COMMISSIONING = "TESTING_COMMISSIONING"
    HANDOVER = "HANDOVER"


class ScheduleTask(BaseModel):
    """Detailed Work Breakdown Structure (WBS) task with CPM and resource attributes."""
    task_id: str
    task_name: str
    description: str
    stage: ProjectStage
    work_package: str
    duration_days: int = Field(..., ge=1, description="Working days required")
    start_date: str = Field(..., description="YYYY-MM-DD")
    end_date: str = Field(..., description="YYYY-MM-DD")
    dependencies: List[str] = Field(default_factory=list, description="Predecessor task IDs")
    responsible_role: str = "General Contractor"
    required_resources: Dict[str, float] = Field(default_factory=dict)
    cost_allocation_inr: float = 0.0
    cost_allocation_crore: float = 0.0
    progress_status: TaskStatus = TaskStatus.NOT_STARTED
    assumptions: str = ""
    provenance: str = "Empirical WBS Norms (CPWD / PWD 2026)"
    confidence: float = 0.85
    # CPM Fields
    early_start_day: int = 0
    early_finish_day: int = 0
    late_start_day: int = 0
    late_finish_day: int = 0
    total_float_days: int = 0
    free_float_days: int = 0
    is_critical: bool = False


class ProjectCalendarConfig(BaseModel):
    """Configuration for work shifts, working days, and statutory holiday calendar."""
    working_days_per_week: int = Field(default=6, ge=5, le=7)
    work_shifts_per_day: int = Field(default=1, ge=1, le=3)
    hours_per_shift: float = Field(default=8.0, ge=4.0, le=12.0)
    holidays: List[str] = Field(default_factory=list)
    monsoon_months: List[int] = Field(default_factory=lambda: [6, 7, 8, 9])
    monsoon_productivity_factor: float = Field(default=0.70, ge=0.40, le=1.0)
    planned_shutdowns: List[Dict[str, str]] = Field(default_factory=list)


class MilestoneRecord(BaseModel):
    """Major construction and contractual milestone marker."""
    milestone_id: str
    name: str
    target_date: str
    linked_task_id: str
    is_critical: bool = False
    status: str = "PENDING"
    description: str = ""


class ResourceUtilizationSnapshot(BaseModel):
    """Time-phased workforce and equipment allocation snapshot."""
    period_index: int
    period_label: str
    date: str
    skilled_labour_count: int
    unskilled_labour_count: int
    engineers_count: int
    supervisors_count: int
    equipment_deployed: Dict[str, int] = Field(default_factory=dict)
    has_resource_conflict: bool = False
    conflict_details: Optional[str] = None


class MonthlyCashFlowItem(BaseModel):
    """Monthly financial S-curve expenditure and billing milestone."""
    month_index: int
    year_month: str
    stage_breakdown: Dict[str, float] = Field(default_factory=dict)
    planned_expenditure_crore: float
    cumulative_expenditure_crore: float
    budget_utilization_pct: float
    retention_held_crore: float
    net_payment_milestone_crore: float

    @property
    def cumulative_percent(self) -> float:
        return round(self.budget_utilization_pct, 2)


class ConstructionCashFlowPlan(BaseModel):
    """Comprehensive time-phased construction capital outflow schedule."""
    scenario_id: str
    total_budget_crore: float
    mobilization_advance_crore: float = 0.0
    monthly_flows: List[MonthlyCashFlowItem]
    peak_monthly_funding_crore: float
    peak_month_index: int
    retention_total_crore: float
    assumptions: List[str] = Field(default_factory=list)

    @property
    def monthly_items(self) -> List[MonthlyCashFlowItem]:
        return self.monthly_flows


class MonteCarloDelaySimulationResult(BaseModel):
    """Stochastic schedule uncertainty distribution and quantile completion targets."""
    simulation_runs: int = 500
    random_seed: int = 42
    deterministic_duration_days: int
    deterministic_completion_date: str
    mean_duration_days: float
    median_duration_days: float
    p50_completion_date: str
    p80_duration_days: int
    p80_completion_date: str
    p90_duration_days: int
    p90_completion_date: str
    target_date_probability_pct: float
    duration_distribution_samples: List[int] = Field(default_factory=list)
    histogram_bins: List[Dict[str, Any]] = Field(default_factory=list)
    top_uncertainty_contributors: List[Dict[str, Any]] = Field(default_factory=list)
    risk_simulation_notes: str = (
        "Illustrative assumption-based Monte Carlo simulation. "
        "Does not represent certified historical probabilities."
    )


class EngineeringRiskRecord(BaseModel):
    """Itemized technical, environmental, infrastructure, or regulatory risk."""
    risk_id: str
    category: str = Field(..., description="Geotechnical | Environmental | Structural | Infrastructure | Regulatory | Financial")
    title: str
    description: str
    likelihood: int = Field(..., ge=1, le=5)
    impact: int = Field(..., ge=1, le=5)
    severity_score: int = Field(..., ge=1, le=25)
    residual_score: int = Field(default=0)
    severity_tier: RiskSeverityTier
    evidence: str
    source: str
    provenance: str = "Quantum Estate X Engineering Intelligence"
    confidence: float = 0.85
    mitigation_recommendation: str
    residual_severity_tier: RiskSeverityTier
    responsible_review_role: str = "Principal Engineering Consultant"
    review_status: str = "IDENTIFIED"
    is_geotechnical_unknown: bool = False


class EngineeringRiskRegister(BaseModel):
    """Consolidated project risk register with 5x5 scoring matrix summaries."""
    scenario_id: str
    parcel_id: str
    risks: List[EngineeringRiskRecord]
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    overall_risk_index: float = Field(..., ge=0.0, le=100.0)
    soil_data_status: str
    statutory_disclaimers: List[str] = Field(default_factory=list)


class ComprehensiveProjectPlanResponse(BaseModel):
    """Unified master response contract for Phase 07.5 Project Planning & Risk Engine."""
    execution_id: str
    scenario_id: str
    parcel_id: str
    typology: BuildingTypologyEnum
    calendar_config: ProjectCalendarConfig
    total_duration_working_days: int
    total_duration_calendar_days: int
    start_date: str
    deterministic_completion_date: str
    tasks: List[ScheduleTask]
    critical_path_task_ids: List[str]
    milestones: List[MilestoneRecord]
    resource_timeline: List[ResourceUtilizationSnapshot]
    cashflow_plan: ConstructionCashFlowPlan
    delay_simulation: MonteCarloDelaySimulationResult
    risk_register: EngineeringRiskRegister
    provenance_hash: str
    engine_version: str = "Phase 07.5 (Q4-2026)"
    created_at: str


class ProjectScheduleRequest(BaseModel):
    """Request payload to synthesize a comprehensive construction schedule."""
    scenario_id: str
    start_date: Optional[str] = None
    working_days_per_week: int = Field(default=6, ge=5, le=7)
    monsoon_buffer: bool = True
    task_duration_overrides: Optional[Dict[str, int]] = None
    quality_tier: str = "STANDARD"
    soil_borehole_report_available: bool = False
    typology: Optional[BuildingTypologyEnum] = None
    plot_area_sqm: Optional[float] = None
    gross_built_up_area_sqm: Optional[float] = None
    floors_above_ground: Optional[int] = None
    basement_levels: Optional[int] = None


class DelaySimulationRequest(BaseModel):
    """Request to execute Monte Carlo schedule delay analysis."""
    scenario_id: str
    simulation_runs: int = Field(default=500, ge=100, le=2000)
    random_seed: int = Field(default=42)
    target_completion_date: Optional[str] = None


class RiskAssessmentRequest(BaseModel):
    """Request to assess and score engineering risks for a scenario."""
    scenario_id: str
    parcel_id: Optional[str] = None
    soil_borehole_report_available: bool = False
    reviewer_role: Optional[str] = "Principal Engineering Consultant"


class ProjectCompareRequest(BaseModel):
    """Request to compare project schedules and risks across scenarios."""
    scenario_ids: List[str] = Field(..., min_length=2)


class ProjectReportRequest(BaseModel):
    """Request to generate an executive project planning dossier."""
    execution_id: Optional[str] = None
    scenario_id: Optional[str] = None


# ═══════════════════════════════════════════════════════════════════════
# 8. PHASE 07.6 — SUSTAINABILITY & UNIFIED FEASIBILITY SCHEMAS
# ═══════════════════════════════════════════════════════════════════════

class FeasibilityClassificationEnum(str, Enum):
    FEASIBLE_WITH_VERIFIED_INPUTS = "FEASIBLE_WITH_VERIFIED_INPUTS"
    CONDITIONALLY_FEASIBLE = "CONDITIONALLY_FEASIBLE"
    INDICATIVE_FEASIBILITY_ONLY = "INDICATIVE_FEASIBILITY_ONLY"
    REQUIRES_FURTHER_INVESTIGATION = "REQUIRES_FURTHER_INVESTIGATION"
    BLOCKED_BY_VERIFIED_CONSTRAINTS = "BLOCKED_BY_VERIFIED_CONSTRAINTS"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"


class WaterSustainabilityProfile(BaseModel):
    """Water consumption, rainwater harvesting, and wastewater recycling model."""
    estimated_occupancy: int
    daily_water_demand_liters: float
    domestic_water_demand_lpcd: float = 135.0
    flushing_water_demand_lpcd: float = 45.0
    annual_water_demand_kiloliters: float
    annual_rainfall_mm: float = 850.0  # Pune empirical mean ~750-1000mm
    roof_catchment_area_sqm: float
    runoff_coefficient: float = 0.85
    filtration_efficiency: float = 0.80
    annual_rainwater_harvesting_liters: float
    annual_rainwater_harvesting_kl: float
    rwh_offset_percentage: float
    wastewater_generation_liters_day: float
    stp_capacity_kld: float
    treated_water_reuse_liters_day: float
    net_freshwater_demand_liters_day: float
    groundwater_dependency_risk: str
    assumptions: List[str] = Field(default_factory=list)

    @property
    def estimated_occupancy_persons(self) -> int:
        return self.estimated_occupancy

    @property
    def total_daily_water_demand_liters(self) -> float:
        return self.daily_water_demand_liters

    @property
    def annual_water_demand_kl(self) -> float:
        return self.annual_water_demand_kiloliters

    @property
    def rainwater_harvesting_potential_kl(self) -> float:
        return self.annual_rainwater_harvesting_kl

    @property
    def rainwater_harvesting_mandatory(self) -> bool:
        return True

    @property
    def stp_required(self) -> bool:
        return self.stp_capacity_kld > 0


class EnergySustainabilityProfile(BaseModel):
    """Building energy demand, rooftop solar PV yield, and grid dependency."""
    energy_performance_index_kwh_sqm_year: float
    annual_building_energy_demand_kwh: float
    monthly_energy_demand_kwh: float
    usable_rooftop_solar_area_sqm: float
    solar_panel_efficiency_pct: float = 20.0
    annual_solar_insolation_kwh_sqm: float = 1900.0  # Pune solar insolation
    system_performance_ratio: float = 0.75
    installed_solar_pv_capacity_kwp: float
    annual_solar_pv_generation_kwh: float
    renewable_energy_offset_pct: float
    grid_energy_dependency_pct: float
    annual_grid_electricity_kwh: float
    assumptions: List[str] = Field(default_factory=list)


class GreenSpaceEnvironmentalProfile(BaseModel):
    """Open space, recreational ground, and ecological micro-climate factors."""
    gross_plot_area_sqm: float
    open_space_provided_sqm: float
    open_space_pct: float
    mandatory_rg_required_sqm: float
    rg_compliance: bool
    green_cover_pct: float
    permeable_ground_area_sqm: float
    tree_plantation_count: int
    heat_island_mitigation_score: float  # 0 to 100
    floodline_proximity_meters: Optional[float] = None
    is_within_floodline_buffer: bool = False
    is_within_hill_slope_bdp: bool = False
    ecological_constraints: List[str] = Field(default_factory=list)


class ConstructionSustainabilityProfile(BaseModel):
    """Material resource intensity, recycling targets, and construction waste."""
    concrete_volume_cum: float
    rebar_steel_tonnes: float
    aac_blocks_cum: float
    estimated_construction_waste_tonnes: float
    waste_segregation_target_pct: float = 80.0
    recycled_aggregate_target_pct: float = 15.0
    regional_material_sourcing_pct: float = 75.0
    assumptions: List[str] = Field(default_factory=list)


class SustainabilityAssessmentResult(BaseModel):
    """Consolidated multi-dimensional sustainability evaluation."""
    scenario_id: str
    water_profile: WaterSustainabilityProfile
    energy_profile: EnergySustainabilityProfile
    greenspace_profile: GreenSpaceEnvironmentalProfile
    construction_profile: ConstructionSustainabilityProfile
    composite_sustainability_score: float  # 0 to 100
    griha_indicative_rating: str  # Indicative rating tier e.g. 3-Star / 4-Star
    statutory_disclaimers: List[str] = Field(default_factory=list)


class EmissionFactorRecord(BaseModel):
    """Carbon emission coefficient with source and boundary traceability."""
    factor_id: str
    material_or_fuel: str
    emission_factor_value: float
    unit: str
    source_organization: str
    source_document: str
    effective_date: str
    geographic_scope: str = "India (Western Regional Grid)"
    system_boundary: str = "Cradle-to-Gate / Scope 2 Grid"
    provenance_tier: str = "VERIFIED_OFFICIAL"
    confidence: float = 0.90


class EnvironmentalImpactReport(BaseModel):
    """Comprehensive carbon emissions and ecological footprint assessment."""
    scenario_id: str
    embodied_carbon_tonnes_co2e: float
    operational_carbon_annual_tonnes_co2e: float
    water_lifecycle_carbon_annual_tonnes_co2e: float
    construction_transport_carbon_tonnes_co2e: float
    solar_offset_carbon_annual_tonnes_co2e: float
    net_annual_operational_carbon_tonnes_co2e: float
    lifecycle_50yr_carbon_tonnes_co2e: float
    carbon_intensity_kg_co2e_per_sqm_bua: float
    emission_factors_applied: List[EmissionFactorRecord] = Field(default_factory=list)
    statutory_disclaimers: List[str] = Field(default_factory=list)


class SustainabilityScenarioVariant(BaseModel):
    """Comparative strategy variant (e.g. Solar-Integrated, Water-Efficient)."""
    variant_id: str
    name: str
    description: str
    water_demand_reduction_pct: float
    rainwater_harvesting_kl: float
    solar_pv_generation_kwh: float
    grid_energy_offset_pct: float
    carbon_reduction_pct: float
    green_space_sqm: float
    additional_capex_crore: float
    annual_opex_savings_crore: float
    simple_payback_years: float
    composite_sustainability_score: float


class FeasibilityDimensionResult(BaseModel):
    """Individual feasibility domain score and blocker status."""
    dimension_name: str
    raw_metric: str
    normalized_score: float  # 0 to 100
    weight: float
    weighted_score: float
    is_fatal_constraint: bool = False
    is_blocked: bool = False
    blocker_reason: Optional[str] = None
    data_confidence: float = 0.85
    provenance_status: str = "VERIFIED"
    remarks: str = ""


class DataCompletenessReport(BaseModel):
    """Quantification of verified, estimated, and missing information."""
    completeness_index_pct: float  # 0 to 100%
    total_fields_evaluated: int
    verified_official_count: int
    verified_open_data_count: int
    user_provided_count: int
    estimated_count: int
    synthetic_count: int
    missing_unverified_count: int
    critical_missing_fields: List[str] = Field(default_factory=list)
    quality_warnings: List[str] = Field(default_factory=list)
    required_investigations: List[str] = Field(default_factory=list)


class UnifiedFeasibilityAssessment(BaseModel):
    """Master response contract for Phase 07.6 Unified Feasibility Engine."""
    execution_id: str
    parcel_id: str
    scenario_id: str
    typology: BuildingTypologyEnum
    overall_classification: FeasibilityClassificationEnum
    overall_feasibility_score: float  # 0 to 100
    has_fatal_blockers: bool
    fatal_blockers: List[str] = Field(default_factory=list)
    conditional_requirements: List[str] = Field(default_factory=list)
    recommended_investigations: List[str] = Field(default_factory=list)
    dimensions: Dict[str, FeasibilityDimensionResult]
    regulatory_summary: Dict[str, Any]
    development_capacity: Dict[str, Any]
    cost_summary: Dict[str, Any]
    schedule_summary: Dict[str, Any]
    financial_summary: Dict[str, Any]
    sustainability_profile: SustainabilityAssessmentResult
    environmental_impact: EnvironmentalImpactReport
    sustainability_scenarios: List[SustainabilityScenarioVariant] = Field(default_factory=list)
    data_completeness: DataCompletenessReport
    provenance_hash: str
    engine_version: str = "Phase 07.6 (Q4-2026)"
    created_at: str


class ParetoTradeoffItem(BaseModel):
    """Single scenario point in multi-objective trade-off analysis."""
    scenario_id: str
    scenario_name: str
    total_investment_crore: float
    projected_irr_pct: float
    duration_working_days: int
    sustainability_score: float
    carbon_intensity_kg_sqm: float
    is_pareto_efficient: bool
    dominated_by_scenarios: List[str] = Field(default_factory=list)
    tradeoff_summary: str


class ParetoComparisonReport(BaseModel):
    """Multi-scenario Pareto frontier trade-off analysis."""
    scenarios_evaluated: int
    pareto_efficient_count: int
    efficient_scenario_ids: List[str]
    tradeoff_items: List[ParetoTradeoffItem]
    tradeoff_insights: List[str] = Field(default_factory=list)


class FeasibilityScoringConfig(BaseModel):
    """User-configurable multi-criteria weights for non-fatal scoring."""
    weight_regulatory: float = 0.15
    weight_capacity: float = 0.10
    weight_infrastructure: float = 0.10
    weight_engineering: float = 0.10
    weight_construction_cost: float = 0.10
    weight_financial_return: float = 0.15
    weight_schedule_velocity: float = 0.10
    weight_environmental: float = 0.10
    weight_sustainability: float = 0.10


class UnifiedFeasibilityRequest(BaseModel):
    """Input payload to evaluate master feasibility for a development scenario."""
    scenario_id: str
    parcel_id: Optional[str] = None
    scoring_config: Optional[FeasibilityScoringConfig] = None
    has_geotechnical_borehole_report: bool = False
    custom_weights: Optional[Dict[str, float]] = None


class SustainabilityAnalyzeRequest(BaseModel):
    """Payload to analyze sustainability independently."""
    scenario_id: str
    daily_water_consumption_lpcd: Optional[float] = 135.0
    annual_rainfall_mm: Optional[float] = 850.0
    solar_usable_roof_pct: Optional[float] = 65.0


class FeasibilityReportRequest(BaseModel):
    """Payload to compile executive feasibility dossier."""
    execution_id: Optional[str] = None
    scenario_id: Optional[str] = None


class FeasibilityCompareRequest(BaseModel):
    """Payload to compare feasibility across multiple scenarios."""
    scenario_ids: List[str] = Field(..., min_length=2)





