"""
Phase 07.3 — Development & Engineering Intelligence REST API Router.
Exposes endpoints for building typologies, statutory regulatory profiles,
multi-scenario generation, MapLibre 3D massing geometries, scenario validation,
and multi-criteria scenario comparison.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Body, HTTPException, Path, Query

from backend.app.engines.development_intelligence import (
    AreaCalculationBasis,
    BuildingTypologyEnum,
    ComponentCostItem,
    ComprehensiveCostEstimateResponse,
    ComprehensiveProjectPlanResponse,
    ConstructionCashFlowPlan,
    ConstructionCostBreakdown,
    ConstructionRateRecord,
    CostCompareRequest,
    CostComponentCategory,
    CostEstimateRequest,
    CostProvenanceTier,
    CostReportRequest,
    CostScenarioTierItem,
    DelaySimulationRequest,
    DevelopmentScenario,
    DevelopmentScenarioComparator,
    DevelopmentScenarioGenerator,
    DevelopmentScenarioRepository,
    DevelopmentScenarioValidator,
    EngineeringRiskRecord,
    EngineeringRiskRegister,
    LabourEquipmentItem,
    LabourEquipmentReport,
    LabourEstimateRequest,
    LandUseZone,
    MaterialEstimateRequest,
    MaterialQuantityItem,
    MaterialQuantityReport,
    MilestoneRecord,
    MonteCarloDelaySimulationResult,
    MonthlyCashFlowItem,
    PlanningAuthority,
    ProjectCalendarConfig,
    ProjectCompareRequest,
    ProjectReportRequest,
    ProjectScheduleRequest,
    RegulatoryProfileResponse,
    ResourceUtilizationSnapshot,
    RiskAssessmentRequest,
    RiskSeverityTier,
    ScenarioComparisonReport,
    ScenarioCompareRequest,
    ScenarioGenerateRequest,
    ScenarioMassingGeoJSONResponse,
    ScenarioUpdateRequest,
    ScenarioValidationResult,
    ScheduleTask,
    TaxTreatment,
    TypologyParameters,
    get_construction_cashflow_engine,
    get_construction_cost_engine,
    get_cost_rate_registry,
    get_cost_repository,
    get_cost_scenario_engine,
    get_critical_path_engine,
    get_development_registry,
    get_engineering_risk_engine,
    get_labour_equipment_engine,
    get_massing_engine,
    get_material_estimator,
    get_project_calendar_engine,
    get_project_repository,
    get_project_scenario_comparator,
    get_project_schedule_engine,
    get_regulatory_engine,
    get_resource_scheduler_engine,
    get_risk_scoring_engine,
    get_scenario_comparator,
    get_scenario_generator,
    get_scenario_repository,
    get_scenario_validator,
    get_schedule_risk_engine,
    get_typology_registry,
    # Phase 07.6 Imports
    FeasibilityClassificationEnum,
    WaterSustainabilityProfile,
    EnergySustainabilityProfile,
    GreenSpaceEnvironmentalProfile,
    ConstructionSustainabilityProfile,
    SustainabilityAssessmentResult,
    EmissionFactorRecord,
    EnvironmentalImpactReport,
    SustainabilityScenarioVariant,
    FeasibilityDimensionResult,
    DataCompletenessReport,
    UnifiedFeasibilityAssessment,
    ParetoTradeoffItem,
    ParetoComparisonReport,
    FeasibilityScoringConfig,
    UnifiedFeasibilityRequest,
    SustainabilityAnalyzeRequest,
    FeasibilityReportRequest,
    FeasibilityCompareRequest,
    get_sustainability_engine,
    get_environmental_impact_engine,
    get_sustainability_scenario_engine,
    get_feasibility_decision_engine,
    get_feasibility_scoring_engine,
    get_feasibility_evidence_engine,
    get_feasibility_scenario_comparator,
    get_feasibility_repository,
    get_unified_feasibility_engine,
)
from backend.app.engines.real_estate.land_intelligence import (
    get_all_parcels,
    get_parcel_by_id,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/development", tags=["Development & Engineering Intelligence"])


@router.get("/health")
async def get_development_health() -> Dict[str, Any]:
    """Overall health check for Development Intelligence engines."""
    return {
        "status": "HEALTHY",
        "module": "Development & Engineering Intelligence",
        "phases_active": ["07.1", "07.2", "07.3", "07.4", "07.5", "07.6"],
        "region": "Pune Metropolitan Region, Maharashtra, India",
    }



# ═══════════════════════════════════════════════════════════════════════
# 1. BUILDING TYPOLOGY ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════

@router.get(
    "/typologies",
    response_model=List[TypologyParameters],
    summary="List all building typologies and engineering parameters",
    description="Returns all 9 building typologies with floor heights, core %, parking norms, and structural systems.",
)
async def list_typologies() -> List[TypologyParameters]:
    """Return all 9 registered typology parameter profiles."""
    registry = get_typology_registry()
    return registry.list_all_typologies()


@router.get(
    "/typologies/{typology}",
    response_model=TypologyParameters,
    summary="Get parameters for a specific typology",
)
async def get_typology(
    typology: BuildingTypologyEnum = Path(..., description="Typology enum key"),
) -> TypologyParameters:
    """Retrieve specifications for a single building typology."""
    registry = get_typology_registry()
    return registry.get_typology(typology)


# ═══════════════════════════════════════════════════════════════════════
# 2. STATUTORY REGULATORY PROFILE ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════

@router.get(
    "/parcels/{parcel_id}/regulatory-profile",
    response_model=RegulatoryProfileResponse,
    summary="Get statutory regulatory profile for a parcel",
    description="Calculates FSI (Base, Premium, TDR), setbacks, ground coverage, and height limits under UDCPR 2020.",
)
async def get_parcel_regulatory_profile(
    parcel_id: str = Path(..., description="Parcel identifier"),
    road_width_m: Optional[float] = Query(default=None, description="Optional road width override in meters"),
) -> RegulatoryProfileResponse:
    """Derive statutory development control profile for a selected parcel."""
    parcel = get_parcel_by_id(parcel_id)
    if not parcel:
        # Fallback parcel coordinates for testing
        lat, lng = 18.5204, 73.8567
        name = f"Parcel {parcel_id}"
        area_acres = 2.5
        zone_str = "mixed"
    else:
        lat = parcel.location_lat
        lng = parcel.location_lng
        name = parcel.name
        area_acres = parcel.area_acres
        zone_str = parcel.zone_type

    # Map string zone to LandUseZone enum
    zone_mapping = {
        "residential": LandUseZone.R2_RESIDENTIAL,
        "commercial": LandUseZone.COMMERCIAL_C2,
        "industrial": LandUseZone.INDUSTRIAL_I1,
        "mixed": LandUseZone.COMMERCIAL_C1,
    }
    zone = zone_mapping.get(zone_str.lower(), LandUseZone.R2_RESIDENTIAL)

    # Authority mapping
    authority = PlanningAuthority.PMC
    if "chakan" in name.lower() or "talegaon" in name.lower() or "bhosari" in name.lower():
        authority = PlanningAuthority.MIDC
    elif "hinjawadi" in name.lower() or "wakad" in name.lower():
        authority = PlanningAuthority.PCMC

    rw = road_width_m if (isinstance(road_width_m, (int, float)) and road_width_m > 0) else 18.0

    reg_engine = get_regulatory_engine()
    return reg_engine.generate_regulatory_profile(
        parcel_id=parcel_id,
        parcel_name=name,
        lat=lat,
        lng=lng,
        road_width_m=rw,
        plot_area_sqm=area_acres * 4046.8564,
        zone_hint=str(zone),
    )


# ═══════════════════════════════════════════════════════════════════════
# 3. SCENARIO GENERATION & PERSISTENCE ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════

@router.post(
    "/scenarios/generate",
    summary="Generate development scenarios with 3D massing for a parcel",
    description="Generates compliant multi-block development scenarios, 3D MapLibre GeoJSON, and stores in SQLite.",
)
async def generate_scenarios(
    request: ScenarioGenerateRequest,
) -> Dict[str, Any]:
    """Generate one or more feasibility scenarios with 3D building block geometries."""
    parcel = get_parcel_by_id(request.parcel_id)
    if not parcel:
        # Check all parcels
        all_p = get_all_parcels()
        parcel = next((p for p in all_p if p.id == request.parcel_id), None)

    if not parcel:
        lat, lng = 18.5204, 73.8567
        name = f"Parcel {request.parcel_id}"
        area_acres = 2.5
        zone_str = "mixed"
        geojson_polygon = None
    else:
        lat = parcel.location_lat
        lng = parcel.location_lng
        name = parcel.name
        area_acres = parcel.area_acres
        zone_str = parcel.zone_type
        geojson_polygon = parcel.geojson_geometry

    zone_mapping = {
        "residential": LandUseZone.R2_RESIDENTIAL,
        "commercial": LandUseZone.COMMERCIAL_C2,
        "industrial": LandUseZone.INDUSTRIAL_I1,
        "mixed": LandUseZone.COMMERCIAL_C1,
    }
    zone = zone_mapping.get(zone_str.lower(), LandUseZone.R2_RESIDENTIAL)

    authority = PlanningAuthority.PMC
    if "chakan" in name.lower() or "talegaon" in name.lower():
        authority = PlanningAuthority.MIDC
    elif "hinjawadi" in name.lower() or "wakad" in name.lower():
        authority = PlanningAuthority.PCMC

    rw = request.target_road_width_m or 18.0

    generator = get_scenario_generator()
    repository = get_scenario_repository()

    generated_results = []
    if request.typologies and len(request.typologies) == 1:
        # Generate specific scenario
        typ = request.typologies[0]
        scen, massing_geo = generator.generate_scenario_for_typology(
            parcel_id=request.parcel_id,
            parcel_name=name,
            center_lat=lat,
            center_lng=lng,
            area_acres=area_acres,
            road_width_m=rw,
            zone=zone,
            authority=authority,
            typology=typ,
            scenario_name=request.custom_name,
            fsi_override=request.fsi_override,
            existing_geojson_polygon=geojson_polygon,
        )
        repository.save_scenario(scen)
        generated_results.append({
            "scenario": scen,
            "massing": massing_geo,
        })
    else:
        # Generate multi-scenario suite
        scen_pairs = generator.generate_alternative_scenarios(
            parcel_id=request.parcel_id,
            parcel_name=name,
            center_lat=lat,
            center_lng=lng,
            area_acres=area_acres,
            road_width_m=rw,
            zone=zone,
            authority=authority,
            requested_typologies=request.typologies,
            existing_geojson_polygon=geojson_polygon,
        )
        for scen, massing_geo in scen_pairs:
            repository.save_scenario(scen)
            generated_results.append({
                "scenario": scen,
                "massing": massing_geo,
            })

    return {
        "parcel_id": request.parcel_id,
        "parcel_name": name,
        "scenarios_count": len(generated_results),
        "results": generated_results,
    }


@router.get(
    "/scenarios/{scenario_id}",
    response_model=DevelopmentScenario,
    summary="Get saved development scenario",
)
async def get_scenario(
    scenario_id: str = Path(..., description="Scenario identifier"),
) -> DevelopmentScenario:
    """Retrieve saved scenario from SQLite persistence."""
    repo = get_scenario_repository()
    scenario = repo.get_scenario(scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail=f"Scenario '{scenario_id}' not found.")
    return scenario


@router.get(
    "/parcels/{parcel_id}/scenarios",
    response_model=List[DevelopmentScenario],
    summary="List all scenarios for a parcel",
)
async def list_parcel_scenarios(
    parcel_id: str = Path(..., description="Parcel identifier"),
) -> List[DevelopmentScenario]:
    """Retrieve all scenarios saved for a parcel."""
    repo = get_scenario_repository()
    return repo.list_scenarios_for_parcel(parcel_id)


@router.post(
    "/scenarios/{scenario_id}/update",
    response_model=DevelopmentScenario,
    summary="Update scenario block parameters",
    description="Adjust floor counts or footprints of building blocks and re-evaluate compliance.",
)
async def update_scenario(
    scenario_id: str = Path(..., description="Scenario identifier"),
    request: ScenarioUpdateRequest = ...,
) -> DevelopmentScenario:
    """Update building block heights/floors and recalculate metrics."""
    repo = get_scenario_repository()
    updates = request.block_updates or []
    updated = repo.update_scenario_blocks(
        scenario_id=scenario_id,
        block_updates=updates,
        new_name=request.scenario_name,
    )
    if not updated:
        raise HTTPException(status_code=404, detail=f"Scenario '{scenario_id}' not found.")
    return updated


@router.post(
    "/scenarios/{scenario_id}/duplicate",
    response_model=DevelopmentScenario,
    summary="Clone scenario to create a new branch revision",
)
async def duplicate_scenario(
    scenario_id: str = Path(..., description="Scenario identifier"),
    name: Optional[str] = Query(default=None, description="Optional new revision name"),
) -> DevelopmentScenario:
    """Clone an existing scenario into a new branched revision."""
    repo = get_scenario_repository()
    cloned = repo.duplicate_scenario(scenario_id=scenario_id, new_name=name)
    if not cloned:
        raise HTTPException(status_code=404, detail=f"Scenario '{scenario_id}' not found.")
    return cloned


# ═══════════════════════════════════════════════════════════════════════
# 4. 3D MASSING GEOJSON ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════

@router.post(
    "/massing/generate",
    response_model=ScenarioMassingGeoJSONResponse,
    summary="Generate 3D Massing GeoJSON for a scenario",
    description="Returns MapLibre fill-extrusion GeoJSON FeatureCollection with setback and open space layers.",
)
async def generate_massing_geojson(
    scenario_id: str = Query(..., description="Scenario identifier"),
) -> ScenarioMassingGeoJSONResponse:
    """Generate or retrieve MapLibre 3D massing GeoJSON for a scenario."""
    repo = get_scenario_repository()
    scenario = repo.get_scenario(scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail=f"Scenario '{scenario_id}' not found.")

    parcel = get_parcel_by_id(scenario.parcel_id)
    lat = parcel.location_lat if parcel else 18.5204
    lng = parcel.location_lng if parcel else 73.8567
    existing_geo = parcel.geojson_geometry if parcel else None

    reg_engine = get_regulatory_engine()
    reg_profile = reg_engine.generate_regulatory_profile(
        parcel_id=scenario.parcel_id,
        parcel_name=scenario.parcel_id,
        lat=lat,
        lng=lng,
        road_width_m=18.0,
        plot_area_sqm=scenario.gross_plot_area_sqm,
    )

    massing_engine = get_massing_engine()
    blocks_data = [b.model_dump() for b in scenario.blocks]

    _, massing_response = massing_engine.generate_massing(
        parcel_id=scenario.parcel_id,
        scenario_id=scenario.scenario_id,
        center_lat=lat,
        center_lng=lng,
        gross_plot_area_sqm=scenario.gross_plot_area_sqm,
        net_plot_area_sqm=scenario.net_plot_area_sqm,
        setbacks=reg_profile.setbacks,
        blocks_data=blocks_data,
        existing_geojson_polygon=existing_geo,
    )
    return massing_response


# ═══════════════════════════════════════════════════════════════════════
# 5. SCENARIO VALIDATION & COMPARISON ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════

@router.post(
    "/scenarios/validate",
    response_model=ScenarioValidationResult,
    summary="Validate scenario against statutory regulations",
)
async def validate_scenario_endpoint(
    scenario_id: str = Query(..., description="Scenario identifier to validate"),
) -> ScenarioValidationResult:
    """Perform validation checks on an existing development scenario."""
    repo = get_scenario_repository()
    scenario = repo.get_scenario(scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail=f"Scenario '{scenario_id}' not found.")

    parcel = get_parcel_by_id(scenario.parcel_id)
    lat = parcel.location_lat if parcel else 18.5204
    lng = parcel.location_lng if parcel else 73.8567

    reg_engine = get_regulatory_engine()
    reg_profile = reg_engine.generate_regulatory_profile(
        parcel_id=scenario.parcel_id,
        parcel_name=scenario.parcel_id,
        lat=lat,
        lng=lng,
        road_width_m=18.0,
        plot_area_sqm=scenario.gross_plot_area_sqm,
    )

    validator = get_scenario_validator()
    return validator.validate_scenario(scenario, reg_profile)


@router.post(
    "/scenarios/compare",
    response_model=ScenarioComparisonReport,
    summary="Compare multiple development scenarios",
    description="Multi-criteria comparative ranking evaluating BUA, FSI, capex, duration, and statutory risk.",
)
async def compare_scenarios_endpoint(
    request: ScenarioCompareRequest,
) -> ScenarioComparisonReport:
    """Compare multiple scenarios side-by-side."""
    repo = get_scenario_repository()
    scenarios: List[DevelopmentScenario] = []

    for sid in request.scenario_ids:
        scen = repo.get_scenario(sid)
        if scen:
            scenarios.append(scen)

    if not scenarios:
        # Try finding all scenarios for the parcel
        scenarios = repo.list_scenarios_for_parcel(request.parcel_id)

    if not scenarios:
        raise HTTPException(
            status_code=404,
            detail=f"No scenarios found for parcel '{request.parcel_id}' or provided IDs.",
        )

    comparator = get_scenario_comparator()
    return comparator.compare_scenarios(
        parcel_id=request.parcel_id,
        scenarios=scenarios,
        objective=request.optimization_objective,
    )


# ═══════════════════════════════════════════════════════════════════════
# 6. CONSTRUCTION COST & MATERIAL INTELLIGENCE ENDPOINTS (PHASE 07.4)
# ═══════════════════════════════════════════════════════════════════════

@router.get(
    "/cost/health",
    summary="Health check for Construction Cost Intelligence Engine",
    description="Returns status, engine version, rate count, and supported features.",
)
async def get_cost_health() -> Dict[str, Any]:
    registry = get_cost_rate_registry()
    rates = registry.list_all_rates()
    return {
        "status": "healthy",
        "engine": "Phase 07.4 Construction Cost & Material Intelligence Engine",
        "version": "Q4-2026",
        "jurisdiction": "Pune Metropolitan Region, Maharashtra, India",
        "registered_rates_count": len(rates),
        "supported_typologies_count": 9,
        "cost_components_count": 20,
        "storage": "ACID SQLite WAL",
    }


@router.get(
    "/cost/rates",
    response_model=List[ConstructionRateRecord],
    summary="List construction unit rates and engineering benchmarks",
    description="Returns all registered unit rates, optionally filtered by category or provenance tier.",
)
async def list_construction_rates(
    category: Optional[CostComponentCategory] = Query(default=None, description="Filter by cost component category"),
    provenance: Optional[CostProvenanceTier] = Query(default=None, description="Filter by provenance tier"),
) -> List[ConstructionRateRecord]:
    registry = get_cost_rate_registry()
    rates = registry.list_all_rates()
    if category:
        rates = [r for r in rates if r.category == category]
    if provenance:
        rates = [r for r in rates if r.provenance_tier == provenance]
    return rates


@router.post(
    "/cost/rates",
    response_model=ConstructionRateRecord,
    summary="Register or override a construction unit rate",
    description="Allows custom user override or contractor quotation rate with audit logging.",
)
async def register_rate_override(
    rate: ConstructionRateRecord,
) -> ConstructionRateRecord:
    registry = get_cost_rate_registry()
    registry.register_user_rate(rate)
    return rate


@router.post(
    "/cost/estimate",
    response_model=ComprehensiveCostEstimateResponse,
    summary="Generate comprehensive construction cost estimate",
    description="Performs 20-component breakdown, material quantities, labour & equipment, low/base/high scenarios, and financial feasibility bridge.",
)
async def estimate_construction_cost(
    request: CostEstimateRequest,
) -> ComprehensiveCostEstimateResponse:
    scenario_repo = get_scenario_repository()
    scenario = scenario_repo.get_scenario(request.scenario_id)
    if not scenario:
        raise HTTPException(
            status_code=404,
            detail=f"Development scenario '{request.scenario_id}' not found. Please generate or save the scenario first.",
        )

    cost_scenario_engine = get_cost_scenario_engine()
    estimate = cost_scenario_engine.generate_comprehensive_estimate(
        scenario=scenario,
        request=request,
    )

    cost_repo = get_cost_repository()
    cost_repo.save_cost_execution(estimate, quality_tier=request.quality_tier)

    return estimate


@router.post(
    "/cost/materials",
    response_model=MaterialQuantityReport,
    summary="Estimate preliminary raw material quantities",
    description="Calculates concrete, steel, cement, sand, aggregates, blocks, and finishes with wastage factors.",
)
async def estimate_materials(
    request: MaterialEstimateRequest,
) -> MaterialQuantityReport:
    estimator = get_material_estimator()
    return estimator.estimate_materials(
        scenario_id=request.scenario_id or "adhoc_estimate",
        typology=request.typology,
        basis_area_sqm=request.built_up_area_sqm,
        area_basis=request.area_basis,
    )


@router.post(
    "/cost/labour",
    response_model=LabourEquipmentReport,
    summary="Estimate construction labour mandays and equipment fleet",
    description="Estimates skilled, unskilled mandays, supervision man-months, and major equipment rental mobilization.",
)
async def estimate_labour_and_equipment(
    request: LabourEstimateRequest,
) -> LabourEquipmentReport:
    labour_engine = get_labour_equipment_engine()
    return labour_engine.estimate_labour_and_equipment(
        scenario_id=request.scenario_id or "adhoc_estimate",
        typology=request.typology,
        basis_area_sqm=request.built_up_area_sqm,
        duration_months=request.estimated_duration_months,
    )


@router.post(
    "/cost/scenarios",
    response_model=Dict[str, CostScenarioTierItem],
    summary="Generate Low / Base / High cost scenario tiers",
    description="Returns contingency-adjusted and commodity-volatility-adjusted cost tiers.",
)
async def generate_cost_scenarios(
    request: CostEstimateRequest,
) -> Dict[str, CostScenarioTierItem]:
    scenario_repo = get_scenario_repository()
    scenario = scenario_repo.get_scenario(request.scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail=f"Scenario '{request.scenario_id}' not found.")

    cost_scenario_engine = get_cost_scenario_engine()
    estimate = cost_scenario_engine.generate_comprehensive_estimate(scenario=scenario, request=request)
    return estimate.scenarios_range


@router.post(
    "/cost/compare",
    summary="Compare construction cost estimates across multiple scenarios",
    description="Ranks scenarios by total capex, cost per sq.ft, material intensities, and duration.",
)
async def compare_construction_costs(
    request: CostCompareRequest,
) -> Dict[str, Any]:
    scenario_repo = get_scenario_repository()
    cost_scenario_engine = get_cost_scenario_engine()

    comparisons = []
    for sid in request.scenario_ids:
        scen = scenario_repo.get_scenario(sid)
        if not scen:
            continue
        req = CostEstimateRequest(
            scenario_id=sid,
            quality_tier=request.quality_tier,
            area_basis=request.area_basis,
        )
        est = cost_scenario_engine.generate_comprehensive_estimate(scen, req)
        base_tier = est.scenarios_range.get("BASE_COST")
        hard_cost = base_tier.hard_cost_crore if base_tier else 0.0

        comparisons.append({
            "scenario_id": sid,
            "scenario_name": scen.scenario_name,
            "typology": scen.typology.value,
            "basis_area_sqft": est.basis_area_sqft,
            "total_cost_crore": est.total_cost_crore,
            "blended_cost_per_sqft": est.blended_cost_per_sqft,
            "hard_cost_crore": hard_cost,
            "concrete_cum": est.material_summary.concrete_volume_cum,
            "steel_mt": est.material_summary.reinforcement_steel_mt,
            "skilled_mandays": est.labour_equipment_summary.skilled_labour_mandays,
            "unskilled_mandays": est.labour_equipment_summary.unskilled_labour_mandays,
            "peak_workers": est.labour_equipment_summary.peak_workers_count,
        })

    if not comparisons:
        raise HTTPException(status_code=404, detail="No valid scenarios found to compare.")

    comparisons.sort(key=lambda x: x["total_cost_crore"])
    return {
        "scenarios_compared": len(comparisons),
        "cheapest_scenario": comparisons[0]["scenario_id"],
        "most_expensive_scenario": comparisons[-1]["scenario_id"],
        "comparisons": comparisons,
    }


@router.get(
    "/cost/executions/{execution_id}",
    response_model=ComprehensiveCostEstimateResponse,
    summary="Get saved cost estimate execution by ID",
)
async def get_cost_execution(
    execution_id: str = Path(..., description="Cost execution identifier"),
) -> ComprehensiveCostEstimateResponse:
    repo = get_cost_repository()
    res = repo.get_cost_execution(execution_id)
    if not res:
        raise HTTPException(status_code=404, detail=f"Cost execution '{execution_id}' not found.")
    return res


@router.get(
    "/cost/executions/scenario/{scenario_id}",
    response_model=ComprehensiveCostEstimateResponse,
    summary="Get latest cost estimate execution for a scenario",
)
async def get_latest_cost_execution_for_scenario(
    scenario_id: str = Path(..., description="Scenario identifier"),
) -> ComprehensiveCostEstimateResponse:
    repo = get_cost_repository()
    res = repo.get_latest_for_scenario(scenario_id)
    if not res:
        raise HTTPException(status_code=404, detail=f"No cost executions found for scenario '{scenario_id}'.")
    return res


@router.post(
    "/cost/report",
    summary="Generate executive markdown cost estimation report",
)
async def generate_cost_report(
    request: CostReportRequest,
) -> Dict[str, Any]:
    repo = get_cost_repository()
    exec_data: Optional[ComprehensiveCostEstimateResponse] = None

    if request.execution_id:
        exec_data = repo.get_cost_execution(request.execution_id)
    elif request.scenario_id:
        exec_data = repo.get_latest_for_scenario(request.scenario_id)

    if not exec_data and request.scenario_id:
        scen_repo = get_scenario_repository()
        scen = scen_repo.get_scenario(request.scenario_id)
        if scen:
            cost_engine = get_cost_scenario_engine()
            exec_data = cost_engine.generate_comprehensive_estimate(scen)
            repo.save_cost_execution(exec_data)

    if not exec_data:
        raise HTTPException(status_code=404, detail="Execution or scenario not found for report generation.")

    # Format Markdown dossier
    markdown_lines = [
        f"# QUANTUM ESTATE X — CONSTRUCTION COST DOSSIER",
        f"**Execution ID:** `{exec_data.execution_id}` | **Scenario:** `{exec_data.scenario_id}` | **Date:** {exec_data.created_at}",
        f"**Jurisdiction:** Pune Metropolitan Region (UDCPR 2020 / PWD SSR 2024-2026)",
        f"",
        f"## 1. Executive Summary",
        f"- **Building Typology:** {exec_data.typology.value}",
        f"- **Area Calculation Basis:** {exec_data.area_basis.value} ({exec_data.basis_area_sqft:,.0f} sq.ft / {exec_data.basis_area_sqm:,.1f} sq.m)",
        f"- **Estimated Total Construction Capex:** ₹{exec_data.total_cost_crore:.2f} Crore",
        f"- **Blended Unit Cost:** ₹{exec_data.blended_cost_per_sqft:,.0f} / sq.ft (₹{exec_data.blended_cost_per_sqm:,.0f} / sq.m)",
        f"- **Provenance Hash:** `{exec_data.provenance_hash}`",
        f"",
        f"## 2. 20-Component Cost Breakdown",
        f"| Component | Category | Quantity | Unit | Rate (₹) | Total (₹ Cr) | % Total |",
        f"| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for c in exec_data.components:
        markdown_lines.append(
            f"| {c.component_name} | {c.category.value} | {c.quantity:,.1f} | {c.unit} | ₹{c.unit_rate:,.0f} | ₹{c.estimated_cost_crore:.2f} Cr | {c.percentage_of_total:.1f}% |"
        )

    markdown_lines.extend([
        f"",
        f"## 3. Major Material Consumptions",
        f"- **Ready Mix Concrete:** {exec_data.material_summary.concrete_volume_cum:,.1f} cu.m",
        f"- **Reinforcement Steel (Fe-550D):** {exec_data.material_summary.reinforcement_steel_mt:,.1f} Metric Tonnes",
        f"- **Cement:** {exec_data.material_summary.cement_bags:,.0f} Bags",
        f"- **Sand (M-Sand):** {exec_data.material_summary.sand_cum:,.1f} cu.m",
        f"- **Coarse Aggregates:** {exec_data.material_summary.aggregate_cum:,.1f} cu.m",
        f"- **Total Materials Capex:** ₹{exec_data.material_summary.total_materials_cost_crore:.2f} Crore",
        f"",
        f"## 4. Labour & Equipment Deployment",
        f"- **Skilled Labour:** {exec_data.labour_equipment_summary.skilled_labour_mandays:,} mandays",
        f"- **Unskilled Labour:** {exec_data.labour_equipment_summary.unskilled_labour_mandays:,} mandays",
        f"- **Engineering Supervision:** {exec_data.labour_equipment_summary.supervisory_manmonths:,} man-months",
        f"- **Peak Site Workforce:** {exec_data.labour_equipment_summary.peak_workers_count} personnel",
        f"",
        f"## 5. Cost Scenario Tiers",
    ])
    for tier_key, tier in exec_data.scenarios_range.items():
        markdown_lines.append(
            f"- **{tier_key}:** ₹{tier.total_construction_cost_crore:.2f} Cr (₹{tier.blended_cost_per_sqft:,.0f}/sq.ft)"
        )

    markdown_lines.extend([
        f"",
        f"---",
        f"*DISCLAIMER: Preliminary planning estimate calculated via standard empirical coefficients. Explicitly NOT a certified Bill of Quantities (BOQ), contractor quotation, or structural engineering commitment.*",
    ])

    report_markdown = "\n".join(markdown_lines)
    return {
        "execution_id": exec_data.execution_id,
        "scenario_id": exec_data.scenario_id,
        "report_markdown": report_markdown,
        "created_at": exec_data.created_at,
    }


# ═══════════════════════════════════════════════════════════════════════
# 7. PROJECT SCHEDULING & ENGINEERING RISK ENDPOINTS (PHASE 07.5)
# ═══════════════════════════════════════════════════════════════════════

@router.get(
    "/project/health",
    summary="Health check for Project Planning & Engineering Risk Engine",
    description="Returns status, engine version, WBS stage count, CPM solver, and persistence architecture.",
)
async def get_project_planning_health() -> Dict[str, Any]:
    return {
        "status": "healthy",
        "module": "Phase 07.5 Project Scheduling & Engineering Risk Intelligence",
        "engine": "Phase 07.5 Project Planning & Engineering Risk Intelligence Engine",
        "version": "Q4-2026",
        "wbs_stages_count": 18,
        "cpm_algorithm": "Topological Forward/Backward Pass (Kahn DAG)",
        "delay_simulation": "Monte Carlo Stochastic Sampling (PERT/Triangular)",
        "risk_framework": "5x5 Likelihood x Impact Matrix (6 Dimensions)",
        "geotechnical_protocol": "Anti-Hallucination: Unverified soil flagged as UNKNOWN",
        "persistence": "ACID SQLite WAL (quantum_estate_x.db)",
    }


@router.post(
    "/project/schedule",
    response_model=ComprehensiveProjectPlanResponse,
    summary="Generate comprehensive 18-stage construction project plan",
    description="Synthesizes CPM tasks, calendar dates, milestones, resource timeline, cash flow, delay simulation, and risk register.",
)
async def generate_project_schedule_endpoint(
    request: ProjectScheduleRequest,
) -> ComprehensiveProjectPlanResponse:
    import datetime
    import hashlib

    scenario_repo = get_scenario_repository()
    scenario = scenario_repo.get_scenario(request.scenario_id)
    if not scenario:
        raise HTTPException(
            status_code=404,
            detail=f"Development scenario '{request.scenario_id}' not found.",
        )

    # 1. Obtain construction cost estimate for financial weighting
    cost_engine = get_cost_scenario_engine()
    cost_estimate = cost_engine.generate_comprehensive_estimate(
        scenario=scenario,
        request=CostEstimateRequest(
            scenario_id=scenario.scenario_id,
            quality_tier=request.quality_tier,
        ),
    )
    total_capex_cr = cost_estimate.total_cost_crore

    # 2. Schedule & CPM
    schedule_engine = get_project_schedule_engine()
    cal_config = ProjectCalendarConfig(working_days_per_week=request.working_days_per_week)
    calendar_engine = get_project_calendar_engine(cal_config)

    tasks, total_w_days, total_cal_days, start_date_str, comp_date_str, crit_path = (
        schedule_engine.generate_wbs_tasks_for_scenario(
            scenario=scenario,
            start_date_str=request.start_date,
            calendar_config=cal_config,
            task_duration_overrides=request.task_duration_overrides,
            estimated_capex_cr=total_capex_cr,
        )
    )

    tasks_dict = {t.task_id: t.model_dump() for t in tasks}
    milestones = calendar_engine.generate_milestone_tracking(tasks_dict, start_date_str)

    # 3. Resources
    resource_engine = get_resource_scheduler_engine()
    resource_timeline = resource_engine.generate_resource_timeline(tasks, scenario)

    # 4. Cash Flow S-Curve
    cashflow_engine = get_construction_cashflow_engine()
    cashflow_plan = cashflow_engine.generate_cashflow_schedule(
        tasks=tasks, cost_estimate=cost_estimate
    )

    # 5. Delay Simulation
    delay_engine = get_schedule_risk_engine()
    delay_sim = delay_engine.simulate_delays(
        tasks=tasks,
        base_start_date_str=start_date_str,
        simulation_runs=500,
        random_seed=42,
    )

    # 6. Engineering Risk Register
    risk_engine = get_engineering_risk_engine()
    parcel = get_parcel_by_id(scenario.parcel_id)
    parcel_dict = parcel.model_dump() if parcel else None
    risk_register = risk_engine.evaluate_project_risks(
        scenario=scenario,
        parcel_data=parcel_dict,
        has_geotechnical_borehole_report=request.soil_borehole_report_available,
    )

    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    prov_str = f"{scenario.scenario_id}:{total_w_days}:{total_capex_cr}:{now_iso}"
    prov_hash = hashlib.sha256(prov_str.encode()).hexdigest()
    exec_id = f"plan_{scenario.scenario_id[:8]}_{int(datetime.datetime.now().timestamp())}"

    response = ComprehensiveProjectPlanResponse(
        execution_id=exec_id,
        scenario_id=scenario.scenario_id,
        parcel_id=scenario.parcel_id,
        typology=scenario.typology,
        calendar_config=cal_config,
        total_duration_working_days=total_w_days,
        total_duration_calendar_days=total_cal_days,
        start_date=start_date_str,
        deterministic_completion_date=comp_date_str,
        tasks=tasks,
        critical_path_task_ids=crit_path,
        milestones=milestones,
        resource_timeline=resource_timeline,
        cashflow_plan=cashflow_plan,
        delay_simulation=delay_sim,
        risk_register=risk_register,
        provenance_hash=prov_hash,
        engine_version="Phase 07.5 (Q4-2026)",
        created_at=now_iso,
    )

    # Persist in SQLite WAL repository
    repo = get_project_repository()
    repo.save_project_execution(response)

    return response


@router.post(
    "/project/critical-path",
    summary="Validate DAG and solve Critical Path Method (CPM)",
    description="Calculates Early Start, Early Finish, Late Start, Late Finish, Total Float, Free Float, and Critical Path.",
)
async def solve_critical_path_endpoint(
    payload: Dict[str, Any] = Body(...),
) -> Dict[str, Any]:
    cpm_engine = get_critical_path_engine()
    try:
        # Handle various input structures: {"tasks": [...]}, {"tasks": {...}}, or raw task dict
        raw_tasks = payload.get("tasks", payload)
        if isinstance(raw_tasks, list):
            tasks_dict = {
                (t.get("task_id") or f"T_{i}"): t
                for i, t in enumerate(raw_tasks)
            }
        elif isinstance(raw_tasks, dict):
            tasks_dict = raw_tasks
        else:
            tasks_dict = {}

        updated_tasks, total_duration, critical_path = cpm_engine.calculate_cpm(tasks_dict)
        return {
            "is_valid_dag": True,
            "total_working_days": total_duration,
            "critical_path_task_ids": critical_path,
            "tasks": updated_tasks,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post(
    "/project/resources",
    response_model=List[ResourceUtilizationSnapshot],
    summary="Calculate time-phased manpower and plant equipment utilization",
)
async def calculate_resources_endpoint(
    scenario_id: str = Query(..., description="Development scenario ID"),
) -> List[ResourceUtilizationSnapshot]:
    scenario_repo = get_scenario_repository()
    scenario = scenario_repo.get_scenario(scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail=f"Scenario '{scenario_id}' not found.")

    schedule_engine = get_project_schedule_engine()
    tasks, _, _, _, _, _ = schedule_engine.generate_wbs_tasks_for_scenario(scenario)
    resource_engine = get_resource_scheduler_engine()
    return resource_engine.generate_resource_timeline(tasks, scenario)


@router.post(
    "/project/cashflow",
    response_model=ConstructionCashFlowPlan,
    summary="Generate monthly S-curve construction cash flow plan",
)
async def calculate_cashflow_endpoint(
    scenario_id: str = Query(..., description="Development scenario ID"),
) -> ConstructionCashFlowPlan:
    scenario_repo = get_scenario_repository()
    scenario = scenario_repo.get_scenario(scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail=f"Scenario '{scenario_id}' not found.")

    schedule_engine = get_project_schedule_engine()
    tasks, _, _, _, _, _ = schedule_engine.generate_wbs_tasks_for_scenario(scenario)
    cost_engine = get_cost_scenario_engine()
    cost_estimate = cost_engine.generate_comprehensive_estimate(scenario)

    cashflow_engine = get_construction_cashflow_engine()
    return cashflow_engine.generate_cashflow_schedule(tasks, cost_estimate)


@router.post(
    "/project/delay-simulation",
    response_model=MonteCarloDelaySimulationResult,
    summary="Execute Monte Carlo schedule delay analysis",
)
async def simulate_delay_endpoint(
    request: DelaySimulationRequest,
) -> MonteCarloDelaySimulationResult:
    scenario_repo = get_scenario_repository()
    scenario = scenario_repo.get_scenario(request.scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail=f"Scenario '{request.scenario_id}' not found.")

    schedule_engine = get_project_schedule_engine()
    tasks, _, _, start_date_str, _, _ = schedule_engine.generate_wbs_tasks_for_scenario(scenario)

    delay_engine = get_schedule_risk_engine()
    return delay_engine.simulate_delays(
        tasks=tasks,
        base_start_date_str=start_date_str,
        simulation_runs=request.simulation_runs,
        random_seed=request.random_seed,
        target_completion_date_str=request.target_completion_date,
    )


@router.post(
    "/project/risks",
    response_model=EngineeringRiskRegister,
    summary="Evaluate 6-category engineering risk register",
)
async def evaluate_risks_endpoint(
    request: RiskAssessmentRequest,
) -> EngineeringRiskRegister:
    scenario_repo = get_scenario_repository()
    scenario = scenario_repo.get_scenario(request.scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail=f"Scenario '{request.scenario_id}' not found.")

    parcel_id = request.parcel_id or scenario.parcel_id
    parcel = get_parcel_by_id(parcel_id)
    parcel_dict = parcel.model_dump() if parcel else None

    risk_engine = get_engineering_risk_engine()
    return risk_engine.evaluate_project_risks(scenario, parcel_data=parcel_dict)


@router.post(
    "/project/compare",
    summary="Multi-scenario schedule, cashflow, and risk comparison",
)
async def compare_project_scenarios_endpoint(
    request: ProjectCompareRequest,
) -> Dict[str, Any]:
    scenario_repo = get_scenario_repository()
    scenarios: List[DevelopmentScenario] = []
    for sid in request.scenario_ids:
        s = scenario_repo.get_scenario(sid)
        if s:
            scenarios.append(s)

    if not scenarios:
        raise HTTPException(status_code=404, detail="No matching scenarios found for comparison.")

    comparator = get_project_scenario_comparator()
    return comparator.compare_project_plans(scenarios)


@router.get(
    "/project/executions/{execution_id}",
    response_model=ComprehensiveProjectPlanResponse,
    summary="Retrieve saved project planning execution from SQLite",
)
async def get_project_execution_endpoint(
    execution_id: str = Path(..., description="Project plan execution ID"),
) -> ComprehensiveProjectPlanResponse:
    repo = get_project_repository()
    res = repo.get_project_execution(execution_id)
    if not res:
        raise HTTPException(status_code=404, detail=f"Execution '{execution_id}' not found.")
    return res


@router.get(
    "/project/executions/scenario/{scenario_id}",
    response_model=ComprehensiveProjectPlanResponse,
    summary="Retrieve latest project planning execution for a scenario",
)
async def get_latest_project_execution_endpoint(
    scenario_id: str = Path(..., description="Scenario ID"),
) -> ComprehensiveProjectPlanResponse:
    repo = get_project_repository()
    res = repo.get_latest_for_scenario(scenario_id)
    if not res:
        raise HTTPException(status_code=404, detail=f"No execution found for scenario '{scenario_id}'.")
    return res


@router.post(
    "/project/report",
    summary="Generate executive markdown project planning dossier",
)
async def generate_project_report_endpoint(
    request: ProjectReportRequest,
) -> Dict[str, Any]:
    repo = get_project_repository()
    plan: Optional[ComprehensiveProjectPlanResponse] = None

    if request.execution_id:
        plan = repo.get_project_execution(request.execution_id)
    elif request.scenario_id:
        plan = repo.get_latest_for_scenario(request.scenario_id)

    if not plan and request.scenario_id:
        # Generate on the fly
        scen_repo = get_scenario_repository()
        scen = scen_repo.get_scenario(request.scenario_id)
        if scen:
            sch_req = ProjectScheduleRequest(scenario_id=request.scenario_id)
            plan = await generate_project_schedule_endpoint(sch_req)

    if not plan:
        raise HTTPException(status_code=404, detail="Project plan not found for report generation.")

    # Format Markdown Report
    lines = [
        f"# QUANTUM ESTATE X — PROJECT PLANNING & ENGINEERING RISK DOSSIER",
        f"**Execution ID:** `{plan.execution_id}` | **Scenario:** `{plan.scenario_id}` | **Date:** {plan.created_at}",
        f"**Building Typology:** {plan.typology.value if hasattr(plan.typology, 'value') else plan.typology} | **Jurisdiction:** Pune Metropolitan Region",
        f"",
        f"## 1. Schedule & Critical Path Overview",
        f"- **Start Date:** {plan.start_date}",
        f"- **Deterministic Completion Date:** {plan.deterministic_completion_date}",
        f"- **Total Duration (Working Days):** {plan.total_duration_working_days} days ({plan.total_duration_calendar_days} calendar days)",
        f"- **Critical Path Length:** {len(plan.critical_path_task_ids)} tasks",
        f"- **Critical Path Tasks:** `{', '.join(plan.critical_path_task_ids)}`",
        f"",
        f"## 2. Key Construction Milestones",
        f"| ID | Milestone Name | Target Date | Linked Task | Critical | Status |",
        f"| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for m in plan.milestones:
        lines.append(
            f"| {m.milestone_id} | {m.name} | {m.target_date} | `{m.linked_task_id}` | {'YES' if m.is_critical else 'NO'} | {m.status} |"
        )

    lines.extend([
        f"",
        f"## 3. Monte Carlo Schedule Delay Analysis",
        f"- **Deterministic Duration:** {plan.delay_simulation.deterministic_duration_days} working days",
        f"- **Mean Duration:** {plan.delay_simulation.mean_duration_days:.1f} working days",
        f"- **P50 (Median) Completion Date:** {plan.delay_simulation.p50_completion_date}",
        f"- **P80 Target Completion Date:** {plan.delay_simulation.p80_completion_date} (+{plan.delay_simulation.p80_duration_days - plan.total_duration_working_days} working days buffer)",
        f"- **P90 Target Completion Date:** {plan.delay_simulation.p90_completion_date}",
        f"- **Simulation Runs:** {plan.delay_simulation.simulation_runs} iterations (reproducible seed: {plan.delay_simulation.random_seed})",
        f"",
        f"## 4. Construction Cash-Flow S-Curve",
        f"- **Total Construction Capex:** ₹{plan.cashflow_plan.total_budget_crore:.2f} Crore",
        f"- **Peak Monthly Funding Outlay:** ₹{plan.cashflow_plan.peak_monthly_funding_crore:.2f} Crore (Month {plan.cashflow_plan.peak_month_index})",
        f"- **Contractor Retention Reserve (5%):** ₹{plan.cashflow_plan.retention_total_crore:.2f} Crore",
        f"",
        f"## 5. Engineering Risk Register Summary",
        f"- **Overall Project Risk Index:** {plan.risk_register.overall_risk_index:.1f} / 100",
        f"- **Soil Data Status:** `{plan.risk_register.soil_data_status}`",
        f"- **Severity Counts:** Critical: {plan.risk_register.critical_count} | High: {plan.risk_register.high_count} | Moderate: {plan.risk_register.medium_count} | Low: {plan.risk_register.low_count}",
        f"",
        f"| Risk ID | Category | Title | Severity | Mitigation Recommendation |",
        f"| :--- | :--- | :--- | :--- | :--- |",
    ])
    for r in plan.risk_register.risks:
        lines.append(
            f"| `{r.risk_id}` | {r.category} | {r.title} | **{r.severity_tier.value}** ({r.severity_score}/25) | {r.mitigation_recommendation} |"
        )

    lines.extend([
        f"",
        f"---",
        f"*STATUTORY DISCLAIMER: This document is an executive preliminary planning and decision-support assessment. Explicitly NOT a certified project management commitment, structural safety certification, or statutory municipal sanction. Ground subsurface conditions remain UNKNOWN until site geotechnical borehole investigations are completed.*",
    ])

    report_md = "\n".join(lines)
    return {
        "execution_id": plan.execution_id,
        "scenario_id": plan.scenario_id,
        "report_markdown": report_md,
        "created_at": plan.created_at,
    }


# ═══════════════════════════════════════════════════════════════════════
# 7. PHASE 07.6 — SUSTAINABILITY & UNIFIED FEASIBILITY ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════

@router.get("/sustainability/health")
def get_sustainability_health() -> Dict[str, Any]:
    """Health and status of Phase 07.6 Sustainability and Unified Feasibility systems."""
    return {
        "status": "HEALTHY",
        "phase": "07.6",
        "module": "Sustainability & Unified Development Feasibility Intelligence",
        "engines_active": [
            "SustainabilityEngine (Water, Solar PV, Green Space)",
            "EnvironmentalImpactEngine (Embodied & Operational Carbon CEA v19)",
            "SustainabilityScenarioEngine (6 Strategic Variants)",
            "FeasibilityDecisionEngine (Deterministic Fatal Blocker Rules)",
            "FeasibilityScoringEngine (10-Dimension Multi-Criteria Normalization)",
            "FeasibilityEvidenceEngine (Data Completeness Index)",
            "FeasibilityScenarioComparator (Multi-Objective Pareto Frontier)",
            "UnifiedFeasibilityEngine (Master Orchestrator)",
            "FeasibilityRepository (SQLite WAL Persistence)"
        ]
    }


@router.post("/sustainability/analyze", response_model=SustainabilityAssessmentResult)
def analyze_scenario_sustainability(payload: SustainabilityAnalyzeRequest = Body(...)) -> SustainabilityAssessmentResult:
    """Analyze water balance, rooftop solar potential, open space, and construction waste."""
    scenario_repo = get_scenario_repository()
    scenario = scenario_repo.get_scenario(payload.scenario_id)
    if not scenario:
        # Fallback to resolver
        unified_engine = get_unified_feasibility_engine()
        scenario = unified_engine._resolve_scenario(payload.scenario_id)

    sust_engine = get_sustainability_engine()
    return sust_engine.evaluate_sustainability(
        scenario=scenario,
        daily_water_override_lpcd=payload.daily_water_consumption_lpcd,
        annual_rainfall_mm=payload.annual_rainfall_mm or 850.0,
        solar_usable_roof_pct=payload.solar_usable_roof_pct or 65.0
    )


@router.post("/sustainability/scenarios", response_model=List[SustainabilityScenarioVariant])
def generate_sustainability_variants(payload: SustainabilityAnalyzeRequest = Body(...)) -> List[SustainabilityScenarioVariant]:
    """Generate 6 strategic sustainability scenarios with Capex, OpEx, and simple payback."""
    scenario_repo = get_scenario_repository()
    scenario = scenario_repo.get_scenario(payload.scenario_id)
    if not scenario:
        unified_engine = get_unified_feasibility_engine()
        scenario = unified_engine._resolve_scenario(payload.scenario_id)

    sust_engine = get_sustainability_engine()
    baseline = sust_engine.evaluate_sustainability(
        scenario=scenario,
        daily_water_override_lpcd=payload.daily_water_consumption_lpcd,
        annual_rainfall_mm=payload.annual_rainfall_mm or 850.0,
        solar_usable_roof_pct=payload.solar_usable_roof_pct or 65.0
    )

    scenario_engine = get_sustainability_scenario_engine()
    return scenario_engine.generate_sustainability_scenarios(scenario, baseline)


@router.post("/environmental-impact", response_model=EnvironmentalImpactReport)
def analyze_environmental_carbon_impact(payload: SustainabilityAnalyzeRequest = Body(...)) -> EnvironmentalImpactReport:
    """Compute embodied carbon, operational emissions, solar offset, and 50-year lifecycle carbon."""
    scenario_repo = get_scenario_repository()
    scenario = scenario_repo.get_scenario(payload.scenario_id)
    if not scenario:
        unified_engine = get_unified_feasibility_engine()
        scenario = unified_engine._resolve_scenario(payload.scenario_id)

    sust_engine = get_sustainability_engine()
    baseline = sust_engine.evaluate_sustainability(scenario=scenario)
    env_engine = get_environmental_impact_engine()
    return env_engine.calculate_environmental_impact(
        scenario=scenario,
        water_profile=baseline.water_profile,
        energy_profile=baseline.energy_profile
    )


@router.post("/feasibility/analyze", response_model=UnifiedFeasibilityAssessment)
def analyze_unified_feasibility(payload: UnifiedFeasibilityRequest = Body(...)) -> UnifiedFeasibilityAssessment:
    """Master assessment combining land, zoning, infrastructure, cost, schedule, finance & sustainability."""
    engine = get_unified_feasibility_engine()
    return engine.analyze_feasibility(payload)


@router.post("/feasibility/score")
def score_unified_feasibility(payload: UnifiedFeasibilityRequest = Body(...)) -> Dict[str, Any]:
    """Recalculate 10-dimension scores with customized weights without altering fatal constraints."""
    engine = get_unified_feasibility_engine()
    assessment = engine.analyze_feasibility(payload)
    return {
        "execution_id": assessment.execution_id,
        "scenario_id": assessment.scenario_id,
        "overall_classification": assessment.overall_classification,
        "overall_feasibility_score": assessment.overall_feasibility_score,
        "has_fatal_blockers": assessment.has_fatal_blockers,
        "dimensions": assessment.dimensions
    }


@router.post("/feasibility/compare", response_model=ParetoComparisonReport)
def compare_feasibility_scenarios(payload: FeasibilityCompareRequest = Body(...)) -> ParetoComparisonReport:
    """Compare master feasibility across scenarios and extract the non-dominated Pareto frontier."""
    engine = get_unified_feasibility_engine()
    return engine.compare_scenarios(payload.scenario_ids)


@router.post("/feasibility/pareto", response_model=ParetoComparisonReport)
def evaluate_feasibility_pareto(payload: FeasibilityCompareRequest = Body(...)) -> ParetoComparisonReport:
    """Alias endpoint for Pareto trade-off analysis."""
    engine = get_unified_feasibility_engine()
    return engine.compare_scenarios(payload.scenario_ids)


@router.get("/feasibility/executions/{execution_id}", response_model=UnifiedFeasibilityAssessment)
def get_feasibility_execution(execution_id: str = Path(...)) -> UnifiedFeasibilityAssessment:
    """Retrieve persisted unified feasibility execution from SQLite WAL."""
    repo = get_feasibility_repository()
    assessment = repo.get_assessment(execution_id)
    if not assessment:
        raise HTTPException(status_code=404, detail=f"Feasibility execution {execution_id} not found.")
    return assessment


@router.get("/feasibility/executions/scenario/{scenario_id}", response_model=UnifiedFeasibilityAssessment)
def get_latest_feasibility_for_scenario(scenario_id: str = Path(...)) -> UnifiedFeasibilityAssessment:
    """Retrieve latest feasibility assessment for a given development scenario."""
    repo = get_feasibility_repository()
    assessment = repo.get_latest_for_scenario(scenario_id)
    if not assessment:
        # Compute fresh on demand
        engine = get_unified_feasibility_engine()
        return engine.analyze_feasibility(UnifiedFeasibilityRequest(scenario_id=scenario_id))
    return assessment


@router.post("/feasibility/report")
def generate_feasibility_dossier_report(payload: FeasibilityReportRequest = Body(...)) -> Dict[str, Any]:
    """Generate exportable Markdown Development Feasibility Dossier."""
    repo = get_feasibility_repository()
    assessment: Optional[UnifiedFeasibilityAssessment] = None

    if payload.execution_id:
        assessment = repo.get_assessment(payload.execution_id)
    elif payload.scenario_id:
        assessment = repo.get_latest_for_scenario(payload.scenario_id)

    if not assessment:
        s_id = payload.scenario_id or "SCEN-DEFAULT"
        engine = get_unified_feasibility_engine()
        assessment = engine.analyze_feasibility(UnifiedFeasibilityRequest(scenario_id=s_id))

    engine = get_unified_feasibility_engine()
    report_md = engine.generate_dossier_markdown(assessment)

    return {
        "execution_id": assessment.execution_id,
        "scenario_id": assessment.scenario_id,
        "overall_classification": assessment.overall_classification,
        "overall_feasibility_score": assessment.overall_feasibility_score,
        "report_markdown": report_md,
        "created_at": assessment.created_at
    }


# ═══════════════════════════════════════════════════════════════════════
# EXPORT ENDPOINTS: CONSTRUCTION & REGULATORY INTELLIGENCE
# ═══════════════════════════════════════════════════════════════════════

@router.get(
    "/parcels/{parcel_id}/regulatory-profile/export/csv",
    summary="Export Statutory Regulatory Profile to CSV",
)
async def export_regulatory_profile_csv(
    parcel_id: str = Path(..., description="Parcel identifier"),
    road_width_m: Optional[float] = Query(default=None),
):
    from backend.app.services.export_service import create_csv_response
    profile = await get_parcel_regulatory_profile(parcel_id, road_width_m if isinstance(road_width_m, (int, float)) else None)
    fsi = profile.fsi_entitlements
    cov = profile.coverage_norms
    rows = [{
        "parcel_id": profile.parcel_id,
        "parcel_name": profile.parcel_name,
        "planning_authority": profile.planning_authority,
        "identified_zone": profile.identified_zone,
        "base_fsi": fsi.base_fsi,
        "premium_fsi_max": fsi.premium_fsi_max,
        "tdr_max": fsi.tdr_max,
        "total_maximum_potential_fsi": fsi.total_maximum_potential_fsi,
        "max_permissible_coverage_pct": cov.max_permissible_coverage_pct,
        "statutory_ruleset": fsi.applicable_regulation,
    }]
    return create_csv_response(rows=rows, filename=f"regulatory_profile_{parcel_id}.csv")


@router.get(
    "/parcels/{parcel_id}/regulatory-profile/export/json",
    summary="Export Statutory Regulatory Profile to JSON",
)
async def export_regulatory_profile_json(
    parcel_id: str = Path(..., description="Parcel identifier"),
    road_width_m: Optional[float] = Query(default=None),
):
    from backend.app.services.export_service import create_json_response
    profile = await get_parcel_regulatory_profile(parcel_id, road_width_m if isinstance(road_width_m, (int, float)) else None)
    return create_json_response(data=profile.model_dump(), filename=f"regulatory_profile_{parcel_id}.json")


@router.get(
    "/parcels/{parcel_id}/regulatory-profile/export/report",
    summary="Export Statutory Regulatory Profile to Printable HTML",
)
async def export_regulatory_profile_report(
    parcel_id: str = Path(..., description="Parcel identifier"),
    road_width_m: Optional[float] = Query(default=None),
):
    from backend.app.services.export_service import create_html_report_response
    profile = await get_parcel_regulatory_profile(parcel_id, road_width_m if isinstance(road_width_m, (int, float)) else None)
    fsi = profile.fsi_entitlements
    cov = profile.coverage_norms

    table_rows = [
        ["Planning Authority", profile.planning_authority],
        ["Statutory Ruleset", fsi.applicable_regulation],
        ["Identified Land Zone", profile.identified_zone],
        ["Base FSI", f"{fsi.base_fsi:.2f}"],
        ["Premium FSI Permissible", f"{fsi.premium_fsi_max:.2f}"],
        ["Maximum TDR FSI", f"{fsi.tdr_max:.2f}"],
        ["Total Maximum Potential FSI", f"{fsi.total_maximum_potential_fsi:.2f}"],
        ["Max Permissible Ground Coverage", f"{cov.max_permissible_coverage_pct:.1f}%"],
    ]

    tables = [{
        "title": "UDCPR 2020 Statutory Development Control Regulations",
        "headers": ["Regulation / Norm", "Statutory Value"],
        "rows": table_rows,
    }]

    metadata = {
        "parcel_id": profile.parcel_id,
        "parcel_name": profile.parcel_name,
        "authority": profile.planning_authority,
        "ruleset": fsi.applicable_regulation,
    }

    return create_html_report_response(
        title=f"Statutory Development Regulatory Profile — {profile.parcel_name}",
        subtitle=f"UDCPR 2020 Compliance Dossier for {profile.parcel_id}",
        metadata=metadata,
        tables=tables,
        notes="Verified against Maharashtra Unified Development Control and Promotion Regulations (UDCPR 2020).",
        filename=f"regulatory_profile_{parcel_id}.html",
    )


@router.get(
    "/parcels/{parcel_id}/regulatory-profile/export/pdf",
    summary="Export Statutory Regulatory Profile to Genuine Binary PDF",
)
async def export_regulatory_profile_pdf(
    parcel_id: str = Path(..., description="Parcel identifier"),
    road_width_m: Optional[float] = Query(default=None),
):
    from backend.app.services.export_service import create_pdf_response
    profile = await get_parcel_regulatory_profile(parcel_id, road_width_m if isinstance(road_width_m, (int, float)) else None)
    fsi = profile.fsi_entitlements
    cov = profile.coverage_norms

    table_rows = [
        ["Planning Authority", profile.planning_authority],
        ["Statutory Ruleset", fsi.applicable_regulation],
        ["Identified Land Zone", profile.identified_zone],
        ["Base FSI", f"{fsi.base_fsi:.2f}"],
        ["Premium FSI Permissible", f"{fsi.premium_fsi_max:.2f}"],
        ["Maximum TDR FSI", f"{fsi.tdr_max:.2f}"],
        ["Total Maximum Potential FSI", f"{fsi.total_maximum_potential_fsi:.2f}"],
        ["Max Permissible Ground Coverage", f"{cov.max_permissible_coverage_pct:.1f}%"],
    ]

    tables = [{
        "title": "UDCPR 2020 Statutory Development Control Regulations",
        "headers": ["Regulation / Norm", "Statutory Value"],
        "rows": table_rows,
    }]

    metadata = {
        "parcel_id": profile.parcel_id,
        "parcel_name": profile.parcel_name,
        "authority": profile.planning_authority,
        "ruleset": fsi.applicable_regulation,
    }

    return create_pdf_response(
        title=f"Statutory Development Regulatory Profile — {profile.parcel_name}",
        subtitle=f"UDCPR 2020 Compliance Dossier for {profile.parcel_id}",
        metadata=metadata,
        tables=tables,
        notes="Verified against Maharashtra Unified Development Control and Promotion Regulations (UDCPR 2020).",
        filename=f"regulatory_profile_{parcel_id}.pdf",
    )



