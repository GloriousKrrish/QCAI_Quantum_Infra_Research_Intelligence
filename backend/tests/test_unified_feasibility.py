"""
QUANTUM ESTATE X — PHASE 07.6 COMPREHENSIVE TEST SUITE
Unified Feasibility & Sustainability Intelligence Engine Test Suite
Tests water balance, solar PV yield, embodied & operational carbon,
deterministic fatal blocker gates, multi-criteria scoring, Pareto frontier,
SQLite WAL persistence, and FastAPI REST endpoints.
"""

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.app.engines.development_intelligence import (
    BuildingTypologyEnum,
    DevelopmentScenario,
    EnvironmentalImpactEngine,
    FeasibilityClassificationEnum,
    FeasibilityDecisionEngine,
    FeasibilityEvidenceEngine,
    FeasibilityRepository,
    FeasibilityScenarioComparator,
    FeasibilityScoringConfig,
    FeasibilityScoringEngine,
    LandUseZone,
    PlanningAuthority,
    ScenarioValidationStatus,
    SustainabilityAssessmentResult,
    SustainabilityEngine,
    SustainabilityScenarioEngine,
    UnifiedFeasibilityAssessment,
    UnifiedFeasibilityEngine,
    UnifiedFeasibilityRequest,
    get_environmental_impact_engine,
    get_feasibility_decision_engine,
    get_feasibility_evidence_engine,
    get_feasibility_repository,
    get_feasibility_scenario_comparator,
    get_feasibility_scoring_engine,
    get_sustainability_engine,
    get_sustainability_scenario_engine,
    get_unified_feasibility_engine,
)


@pytest.fixture
def sample_scenario() -> DevelopmentScenario:
    """Fixture providing a standard compliant residential scenario."""
    plot_sqm = 10000.0
    fsi = 2.0
    bua_sqm = plot_sqm * fsi
    footprint_sqm = plot_sqm * 0.30

    return DevelopmentScenario(
        scenario_id="SCEN-TEST-COMPLIANT",
        parcel_id="PMRDA_PUN_BANER_01",
        parent_scenario_id=None,
        version=1,
        scenario_name="Baner Test Compliant Scheme",
        typology=BuildingTypologyEnum.RESIDENTIAL_STANDARD,
        description="Test compliant residential scheme in Baner.",
        blocks=[],
        gross_plot_area_sqm=plot_sqm,
        net_plot_area_sqm=plot_sqm * 0.90,
        total_bua_sqm=bua_sqm,
        total_bua_sqft=bua_sqm * 10.7639,
        achieved_fsi=fsi,
        total_footprint_sqm=footprint_sqm,
        ground_coverage_pct=30.0,
        open_space_sqm=plot_sqm - footprint_sqm,
        open_space_pct=70.0,
        mandatory_rg_provided_sqm=plot_sqm * 0.10,
        parking_bays_required=int(bua_sqm / 100.0),
        parking_bays_provided=int(bua_sqm / 90.0),
        estimated_cost_crore=round((bua_sqm * 35000.0) / 10000000.0, 2),
        estimated_duration_months=20,
        validation_status=ScenarioValidationStatus.WITHIN_VERIFIED_LIMITS,
        validation_messages=[],
        is_statutory_compliant=True,
        zone=LandUseZone.R2_RESIDENTIAL,
        planning_authority=PlanningAuthority.PMC,
        road_width_meters=18.0,
        site_constraints=[],
        created_at="2026-06-01T10:00:00Z",
        updated_at="2026-06-01T10:00:00Z",
    )


@pytest.fixture
def test_client() -> TestClient:
    return TestClient(app)


# ═══════════════════════════════════════════════════════════════════════
# 1. SUSTAINABILITY ENGINE TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_water_sustainability_calculation(sample_scenario):
    engine = get_sustainability_engine()
    water = engine.calculate_water_sustainability(sample_scenario)

    assert water.estimated_occupancy_persons > 0
    assert water.total_daily_water_demand_liters > 0
    assert water.annual_water_demand_kl > 0
    # Footprint 3000 sqm * 0.90 = 2700 sqm * 0.85m * 0.85 * 0.80 = ~1560 kL
    assert water.rainwater_harvesting_potential_kl > 500.0
    assert water.rainwater_harvesting_mandatory is True
    # BUA 20,000 sqm triggers mandatory STP under MPCB/MoEFCC
    assert water.stp_required is True
    assert water.stp_capacity_kld > 0


def test_energy_sustainability_calculation(sample_scenario):
    engine = get_sustainability_engine()
    energy = engine.calculate_energy_sustainability(sample_scenario, solar_usable_roof_pct=65.0)

    assert energy.annual_building_energy_demand_kwh > 0
    assert energy.installed_solar_pv_capacity_kwp > 0
    assert energy.annual_solar_pv_generation_kwh > 0
    assert 0.0 < energy.renewable_energy_offset_pct <= 100.0
    assert energy.grid_energy_dependency_pct == pytest.approx(100.0 - energy.renewable_energy_offset_pct, abs=0.1)


def test_greenspace_sustainability_calculation(sample_scenario):
    engine = get_sustainability_engine()
    green = engine.calculate_greenspace_sustainability(sample_scenario)

    assert green.open_space_pct == 70.0  # 100% - 30% footprint
    assert green.rg_compliance is True   # Open space (7000 sqm) > 10% RG (1000 sqm)
    assert green.tree_plantation_count >= 100
    assert green.heat_island_mitigation_score > 50.0


def test_construction_sustainability_calculation(sample_scenario):
    engine = get_sustainability_engine()
    const = engine.calculate_construction_sustainability(sample_scenario)

    assert const.concrete_volume_cum > 0
    assert const.rebar_steel_tonnes > 0
    assert const.estimated_construction_waste_tonnes > 0
    assert const.waste_segregation_target_pct == 80.0


def test_composite_sustainability_score_and_griha_rating(sample_scenario):
    engine = get_sustainability_engine()
    result = engine.evaluate_sustainability(sample_scenario)

    assert 0.0 <= result.composite_sustainability_score <= 100.0
    assert "GRIHA" in result.griha_indicative_rating


# ═══════════════════════════════════════════════════════════════════════
# 2. ENVIRONMENTAL IMPACT & CARBON ACCOUNTING TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_environmental_carbon_accounting(sample_scenario):
    sust_engine = get_sustainability_engine()
    baseline = sust_engine.evaluate_sustainability(sample_scenario)

    env_engine = get_environmental_impact_engine()
    report = env_engine.calculate_environmental_impact(
        scenario=sample_scenario,
        water_profile=baseline.water_profile,
        energy_profile=baseline.energy_profile
    )

    assert report.embodied_carbon_tonnes_co2e > 0
    assert report.operational_carbon_annual_tonnes_co2e > 0
    assert report.solar_offset_carbon_annual_tonnes_co2e > 0
    assert report.lifecycle_50yr_carbon_tonnes_co2e > report.embodied_carbon_tonnes_co2e
    assert report.carbon_intensity_kg_co2e_per_sqm_bua > 0

    # Ensure CEA v19 emission factor is present
    factors = report.emission_factors_applied
    assert any("Central Electricity Authority" in f.source_organization for f in factors)


# ═══════════════════════════════════════════════════════════════════════
# 3. SUSTAINABILITY SCENARIOS TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_sustainability_scenarios_generation(sample_scenario):
    sust_engine = get_sustainability_engine()
    baseline = sust_engine.evaluate_sustainability(sample_scenario)

    scenario_engine = get_sustainability_scenario_engine()
    variants = scenario_engine.generate_sustainability_scenarios(sample_scenario, baseline)

    assert len(variants) == 6
    variant_ids = [v.variant_id for v in variants]
    assert "VAR-CONVENTIONAL" in variant_ids
    assert "VAR-WATER-EFFICIENT" in variant_ids
    assert "VAR-SOLAR-INTEGRATED" in variant_ids
    assert "VAR-COMBINED-SUSTAINABLE" in variant_ids

    # Combined sustainable should have highest sustainability score
    combined = next(v for v in variants if v.variant_id == "VAR-COMBINED-SUSTAINABLE")
    assert combined.composite_sustainability_score > baseline.composite_sustainability_score


# ═══════════════════════════════════════════════════════════════════════
# 4. DETERMINISTIC FATAL BLOCKER DECISION ENGINE TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_fatal_blocker_prohibited_zoning(sample_scenario):
    decision_engine = get_feasibility_decision_engine()
    reg_prohibited = {"is_permitted": False, "zoning_status": "PROHIBITED"}

    classification, has_fatal, blockers, _, _ = decision_engine.evaluate_decision(
        scenario=sample_scenario,
        regulatory_data=reg_prohibited,
        has_geotechnical_borehole_report=True
    )

    assert has_fatal is True
    assert classification == FeasibilityClassificationEnum.BLOCKED_BY_VERIFIED_CONSTRAINTS
    assert any("prohibited" in b.lower() for b in blockers)


def test_fatal_blocker_narrow_road_width(sample_scenario):
    decision_engine = get_feasibility_decision_engine()
    # Commercial office on a 6m road (minimum 9m or 12m required)
    sample_scenario.typology = BuildingTypologyEnum.COMMERCIAL_OFFICE
    infra_narrow = {"road_width_m": 6.0}

    classification, has_fatal, blockers, _, _ = decision_engine.evaluate_decision(
        scenario=sample_scenario,
        infrastructure_data=infra_narrow,
        has_geotechnical_borehole_report=True
    )

    assert has_fatal is True
    assert classification == FeasibilityClassificationEnum.BLOCKED_BY_VERIFIED_CONSTRAINTS
    assert any("road width" in b.lower() for b in blockers)


def test_fatal_blocker_blue_floodline_encroachment(sample_scenario):
    decision_engine = get_feasibility_decision_engine()
    sample_scenario.site_constraints = ["Parcel intersects statutory river blue floodline"]

    classification, has_fatal, blockers, _, _ = decision_engine.evaluate_decision(
        scenario=sample_scenario,
        has_geotechnical_borehole_report=True
    )

    assert has_fatal is True
    assert classification == FeasibilityClassificationEnum.BLOCKED_BY_VERIFIED_CONSTRAINTS
    assert any("blue floodline" in b.lower() for b in blockers)


def test_mandatory_geotechnical_investigation_required(sample_scenario):
    decision_engine = get_feasibility_decision_engine()
    # No fatal blockers, but unverified soil report
    classification, has_fatal, _, _, investigations = decision_engine.evaluate_decision(
        scenario=sample_scenario,
        has_geotechnical_borehole_report=False
    )

    assert has_fatal is False
    assert classification == FeasibilityClassificationEnum.REQUIRES_FURTHER_INVESTIGATION
    assert any("geotechnical" in inv.lower() for inv in investigations)


# ═══════════════════════════════════════════════════════════════════════
# 5. MULTI-CRITERIA SCORING & ISOLATION TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_10_dimension_scoring(sample_scenario):
    sust_engine = get_sustainability_engine()
    env_engine = get_environmental_impact_engine()
    scoring_engine = get_feasibility_scoring_engine()

    sust = sust_engine.evaluate_sustainability(sample_scenario)
    env = env_engine.calculate_environmental_impact(sample_scenario, sust.water_profile, sust.energy_profile)

    dimensions = scoring_engine.calculate_dimension_scores(
        scenario=sample_scenario,
        sustainability=sust,
        environmental=env,
        has_geotechnical_borehole=True
    )

    assert len(dimensions) == 10
    assert "regulatory_compliance" in dimensions
    assert "water_sustainability" in dimensions
    assert "engineering_risk" in dimensions

    score = scoring_engine.compute_composite_score(dimensions, has_fatal_blockers=False)
    assert 50.0 <= score <= 100.0


def test_fatal_blocker_caps_overall_score(sample_scenario):
    scoring_engine = get_feasibility_scoring_engine()
    sust_engine = get_sustainability_engine()
    env_engine = get_environmental_impact_engine()

    sust = sust_engine.evaluate_sustainability(sample_scenario)
    env = env_engine.calculate_environmental_impact(sample_scenario, sust.water_profile, sust.energy_profile)

    dimensions = scoring_engine.calculate_dimension_scores(
        scenario=sample_scenario,
        sustainability=sust,
        environmental=env,
        regulatory_summary={"is_permitted": False, "zoning_status": "PROHIBITED"}
    )

    # Score MUST be capped at <= 25 when fatal blockers are active
    score = scoring_engine.compute_composite_score(dimensions, has_fatal_blockers=True)
    assert score <= 25.0


# ═══════════════════════════════════════════════════════════════════════
# 6. DATA COMPLETENESS INDEX TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_data_completeness_index():
    evidence_engine = get_feasibility_evidence_engine()
    comp_verified = evidence_engine.calculate_completeness(has_geotechnical_borehole=True)
    comp_unverified = evidence_engine.calculate_completeness(has_geotechnical_borehole=False)

    assert comp_verified.completeness_index_pct > comp_unverified.completeness_index_pct
    assert len(comp_unverified.critical_missing_fields) > 0


# ═══════════════════════════════════════════════════════════════════════
# 7. MULTI-OBJECTIVE PARETO COMPARATOR TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_pareto_frontier_extraction(sample_scenario):
    engine = get_unified_feasibility_engine()

    # Create 2 scenarios: one standard residential, one commercial
    req1 = UnifiedFeasibilityRequest(scenario_id="SCEN-RES-1", has_geotechnical_borehole_report=True)
    req2 = UnifiedFeasibilityRequest(scenario_id="SCEN-COMM-1", has_geotechnical_borehole_report=True)

    a1 = engine.analyze_feasibility(req1)
    a2 = engine.analyze_feasibility(req2)

    comparator = get_feasibility_scenario_comparator()
    pareto_report = comparator.compute_pareto_frontier([a1, a2])

    assert pareto_report.scenarios_evaluated == 2
    assert pareto_report.pareto_efficient_count >= 1
    assert len(pareto_report.tradeoff_items) == 2


# ═══════════════════════════════════════════════════════════════════════
# 8. SQLITE WAL PERSISTENCE TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_feasibility_sqlite_persistence(sample_scenario):
    engine = get_unified_feasibility_engine()
    repo = get_feasibility_repository()

    req = UnifiedFeasibilityRequest(scenario_id="SCEN-PERSIST-TEST", has_geotechnical_borehole_report=True)
    assessment = engine.analyze_feasibility(req)

    retrieved = repo.get_assessment(assessment.execution_id)
    assert retrieved is not None
    assert retrieved.execution_id == assessment.execution_id
    assert retrieved.scenario_id == assessment.scenario_id
    assert retrieved.overall_feasibility_score == pytest.approx(assessment.overall_feasibility_score, abs=0.01)

    latest = repo.get_latest_for_scenario("SCEN-PERSIST-TEST")
    assert latest is not None
    assert latest.execution_id == assessment.execution_id


# ═══════════════════════════════════════════════════════════════════════
# 9. FASTAPI REST API ENDPOINTS TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_api_sustainability_health(test_client):
    res = test_client.get("/api/development/sustainability/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "HEALTHY"
    assert data["phase"] == "07.6"


def test_api_sustainability_analyze(test_client):
    res = test_client.post(
        "/api/development/sustainability/analyze",
        json={"scenario_id": "SCEN-API-TEST", "daily_water_consumption_lpcd": 135.0}
    )
    assert res.status_code == 200
    data = res.json()
    assert "water_profile" in data
    assert "energy_profile" in data
    assert "composite_sustainability_score" in data


def test_api_sustainability_scenarios(test_client):
    res = test_client.post(
        "/api/development/sustainability/scenarios",
        json={"scenario_id": "SCEN-API-TEST"}
    )
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 6


def test_api_environmental_impact(test_client):
    res = test_client.post(
        "/api/development/environmental-impact",
        json={"scenario_id": "SCEN-API-TEST"}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["embodied_carbon_tonnes_co2e"] > 0
    assert data["operational_carbon_annual_tonnes_co2e"] > 0


def test_api_unified_feasibility_analyze(test_client):
    res = test_client.post(
        "/api/development/feasibility/analyze",
        json={"scenario_id": "SCEN-API-FEASIBILITY", "has_geotechnical_borehole_report": True}
    )
    assert res.status_code == 200
    data = res.json()
    assert "overall_classification" in data
    assert "dimensions" in data
    assert len(data["dimensions"]) == 10
    assert "provenance_hash" in data


def test_api_unified_feasibility_score(test_client):
    res = test_client.post(
        "/api/development/feasibility/score",
        json={
            "scenario_id": "SCEN-API-SCORE",
            "has_geotechnical_borehole_report": True,
            "custom_weights": {"regulatory_compliance": 0.25, "financial_viability": 0.25}
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert "overall_feasibility_score" in data


def test_api_unified_feasibility_compare(test_client):
    res = test_client.post(
        "/api/development/feasibility/compare",
        json={"scenario_ids": ["SCEN-COMP-1", "SCEN-COMP-2"]}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["scenarios_evaluated"] == 2
    assert "tradeoff_items" in data


def test_api_unified_feasibility_report(test_client):
    res = test_client.post(
        "/api/development/feasibility/report",
        json={"scenario_id": "SCEN-REPORT-TEST"}
    )
    assert res.status_code == 200
    data = res.json()
    assert "report_markdown" in data
    assert "QUANTUM ESTATE X" in data["report_markdown"]
