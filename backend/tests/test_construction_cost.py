"""
Phase 07.4 — Comprehensive Construction Cost & Material Intelligence Test Suite.
Validates:
1. Rate registry lookups, provenance tiers, and user overrides.
2. Empirical material estimations, wastage factors, and uncertainty bounds.
3. Labour mandays, supervisory staffing, peak workforce, and equipment fleet.
4. Detailed 20-component construction cost estimation across multiple typologies and quality tiers.
5. Multi-tier scenarios (LOW, BASE, HIGH) and parametric sensitivity analysis.
6. SQLite WAL persistence and retrieval.
7. Full FastAPI REST API endpoints.
"""

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.app.engines.development_intelligence import (
    AreaCalculationBasis,
    BuildingTypologyEnum,
    ComponentCostItem,
    ComprehensiveCostEstimateResponse,
    ConstructionRateRecord,
    CostComponentCategory,
    CostEstimateRequest,
    CostProvenanceTier,
    DevelopmentScenario,
    LabourEstimateRequest,
    LandUseZone,
    MaterialEstimateRequest,
    PlanningAuthority,
    TaxTreatment,
    get_construction_cost_engine,
    get_cost_rate_registry,
    get_cost_repository,
    get_cost_scenario_engine,
    get_labour_equipment_engine,
    get_material_estimator,
    get_scenario_generator,
    get_scenario_repository,
)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def sample_scenario():
    """Generates a realistic test scenario using the Phase 07.3 scenario generator."""
    generator = get_scenario_generator()
    repo = get_scenario_repository()
    scen, _ = generator.generate_scenario_for_typology(
        parcel_id="test_cost_parcel_01",
        parcel_name="Kharadi IT Park Sector 4",
        center_lat=18.5514,
        center_lng=73.9348,
        area_acres=2.471,
        road_width_m=24.0,
        zone=LandUseZone.COMMERCIAL_C2,
        authority=PlanningAuthority.PMC,
        typology=BuildingTypologyEnum.RESIDENTIAL_STANDARD,
    )
    repo.save_scenario(scen)
    return scen


# ═══════════════════════════════════════════════════════════════════════
# 1. RATE REGISTRY TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_cost_rate_registry_defaults():
    registry = get_cost_rate_registry()
    rates = registry.list_all_rates()
    assert len(rates) >= 20, "Rate registry must have at least 20 default component rates"
    
    # Verify categories
    categories = {r.category for r in rates}
    assert CostComponentCategory.FOUNDATION_SUBSTRUCTURE in categories
    assert CostComponentCategory.RCC_SUPERSTRUCTURE in categories
    assert CostComponentCategory.ELECTRICAL_SYSTEMS in categories
    assert CostComponentCategory.CONTINGENCY_ALLOWANCE in categories


def test_cost_rate_registry_override():
    registry = get_cost_rate_registry()
    custom_record = ConstructionRateRecord(
        rate_id="rate_custom_test_01",
        item_name="Special Basalt Excavation",
        category=CostComponentCategory.EXCAVATION_EARTHWORK,
        unit="cum",
        rate_value=320.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="Contractor Bid - Afcons",
        source_document="Package A tender",
        effective_date="2026-11-01",
        provenance_tier=CostProvenanceTier.USER_OVERRIDE,
        confidence=0.98,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
    )
    registry.register_user_rate(custom_record)
    retrieved = registry.get_rate("rate_custom_test_01")
    assert retrieved is not None
    assert retrieved.rate_value == 320.0
    assert retrieved.provenance_tier == CostProvenanceTier.USER_OVERRIDE


# ═══════════════════════════════════════════════════════════════════════
# 2. MATERIAL ESTIMATION TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_material_quantity_estimator():
    estimator = get_material_estimator()
    report = estimator.estimate_materials(
        scenario_id="scen_mat_test",
        typology=BuildingTypologyEnum.RESIDENTIAL_STANDARD,
        basis_area_sqm=10000.0,
        area_basis=AreaCalculationBasis.GROSS_BUILT_UP_AREA,
    )
    assert report.basis_area_sqm == 10000.0
    assert report.concrete_volume_cum > 0.0
    assert report.reinforcement_steel_mt > 0.0
    assert report.cement_bags > 0
    assert report.total_materials_cost_crore > 0.0
    assert len(report.items) >= 9
    assert "Preliminary planning estimate" in report.disclaimer


def test_material_quantity_typology_variation():
    estimator = get_material_estimator()
    # Industrial warehouse should have lower concrete/steel consumption per sqm than high-rise commercial
    warehouse = estimator.estimate_materials(
        scenario_id="scen_wh",
        typology=BuildingTypologyEnum.WAREHOUSE_LOGISTICS,
        basis_area_sqm=10000.0,
    )
    commercial = estimator.estimate_materials(
        scenario_id="scen_comm",
        typology=BuildingTypologyEnum.COMMERCIAL_OFFICE,
        basis_area_sqm=10000.0,
    )
    assert commercial.concrete_volume_cum > warehouse.concrete_volume_cum
    assert commercial.reinforcement_steel_mt > warehouse.reinforcement_steel_mt


# ═══════════════════════════════════════════════════════════════════════
# 3. LABOUR & EQUIPMENT ESTIMATION TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_labour_and_equipment_engine():
    labour_engine = get_labour_equipment_engine()
    report = labour_engine.estimate_labour_and_equipment(
        scenario_id="scen_labour_test",
        typology=BuildingTypologyEnum.RESIDENTIAL_STANDARD,
        basis_area_sqm=10000.0,
        duration_months=24,
    )
    assert report.skilled_labour_mandays > 0
    assert report.unskilled_labour_mandays > 0
    assert report.supervisory_manmonths > 0
    assert report.peak_workers_count > 0
    assert report.total_labour_cost_crore > 0.0
    assert report.equipment_cost_crore > 0.0
    assert len(report.items) >= 5


# ═══════════════════════════════════════════════════════════════════════
# 4. CONSTRUCTION COST ENGINE TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_construction_cost_engine_components(sample_scenario):
    cost_engine = get_construction_cost_engine()
    components, total_cr, cost_sqft, mat_rep, lab_rep = cost_engine.estimate_scenario_cost(
        scenario=sample_scenario,
        area_basis=AreaCalculationBasis.GROSS_BUILT_UP_AREA,
        contingency_pct=5.0,
        gst_rate_pct=18.0,
        quality_tier="STANDARD",
    )
    assert len(components) == 20, "Should generate exactly 20 distinct cost component items"
    assert total_cr > 0.0
    assert cost_sqft > 1500.0  # Realistic Pune construction cost floor in 2026
    
    # Check percentage sum
    pct_sum = sum(c.percentage_of_total for c in components)
    assert 99.5 <= pct_sum <= 100.5, f"Component percentages must sum to ~100%, got {pct_sum}"


def test_quality_tier_scaling(sample_scenario):
    cost_engine = get_construction_cost_engine()
    _, econ_total, econ_sqft, _, _ = cost_engine.estimate_scenario_cost(
        scenario=sample_scenario, quality_tier="ECONOMY"
    )
    _, std_total, std_sqft, _, _ = cost_engine.estimate_scenario_cost(
        scenario=sample_scenario, quality_tier="STANDARD"
    )
    _, lux_total, lux_sqft, _, _ = cost_engine.estimate_scenario_cost(
        scenario=sample_scenario, quality_tier="LUXURY"
    )
    assert econ_total < std_total < lux_total, "Quality tiers must strictly scale: Economy < Standard < Luxury"
    assert econ_sqft < std_sqft < lux_sqft


# ═══════════════════════════════════════════════════════════════════════
# 5. SCENARIO & SENSITIVITY ENGINE TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_cost_scenario_engine_comprehensive(sample_scenario):
    scenario_engine = get_cost_scenario_engine()
    req = CostEstimateRequest(
        scenario_id=sample_scenario.scenario_id,
        area_basis=AreaCalculationBasis.GROSS_BUILT_UP_AREA,
        quality_tier="STANDARD",
    )
    result = scenario_engine.generate_comprehensive_estimate(sample_scenario, req)
    
    assert result.execution_id.startswith("cst_")
    assert result.scenario_id == sample_scenario.scenario_id
    assert "LOW_COST" in result.scenarios_range
    assert "BASE_COST" in result.scenarios_range
    assert "HIGH_COST" in result.scenarios_range
    
    low_cr = result.scenarios_range["LOW_COST"].total_construction_cost_crore
    base_cr = result.scenarios_range["BASE_COST"].total_construction_cost_crore
    high_cr = result.scenarios_range["HIGH_COST"].total_construction_cost_crore
    assert low_cr < base_cr < high_cr, "Cost tiers must scale: Low < Base < High"
    
    # Sensitivity analysis
    assert len(result.sensitivity_analysis.sensitivity_matrix) >= 4
    # Financial bridge
    assert "construction_capex_crore" in result.financial_bridge
    assert "blended_cost_per_sqft" in result.financial_bridge


# ═══════════════════════════════════════════════════════════════════════
# 6. SQLITE PERSISTENCE REPOSITORY TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_construction_cost_repository(sample_scenario):
    repo = get_cost_repository()
    scenario_engine = get_cost_scenario_engine()
    
    estimate = scenario_engine.generate_comprehensive_estimate(sample_scenario)
    repo.save_cost_execution(estimate, quality_tier="STANDARD")
    
    retrieved = repo.get_cost_execution(estimate.execution_id)
    assert retrieved is not None
    assert retrieved.execution_id == estimate.execution_id
    assert retrieved.total_cost_crore == estimate.total_cost_crore
    
    latest = repo.get_latest_for_scenario(sample_scenario.scenario_id)
    assert latest is not None
    assert latest.execution_id == estimate.execution_id


# ═══════════════════════════════════════════════════════════════════════
# 7. FASTAPI API ROUTE TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_api_cost_health(client):
    res = client.get("/api/development/cost/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["registered_rates_count"] >= 20
    assert data["cost_components_count"] == 20


def test_api_cost_rates(client):
    res = client.get("/api/development/cost/rates")
    assert res.status_code == 200
    rates = res.json()
    assert len(rates) >= 20
    
    # Filter by category
    res_sub = client.get("/api/development/cost/rates?category=FOUNDATION_SUBSTRUCTURE")
    assert res_sub.status_code == 200
    sub_rates = res_sub.json()
    assert len(sub_rates) >= 1
    assert sub_rates[0]["category"] == "FOUNDATION_SUBSTRUCTURE"


def test_api_cost_estimate(client, sample_scenario):
    payload = {
        "scenario_id": sample_scenario.scenario_id,
        "area_basis": "GROSS_BUILT_UP_AREA",
        "contingency_pct": 5.0,
        "gst_rate_pct": 18.0,
        "quality_tier": "STANDARD",
    }
    res = client.post("/api/development/cost/estimate", json=payload)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["scenario_id"] == sample_scenario.scenario_id
    assert len(data["components"]) == 20
    assert data["total_cost_crore"] > 0
    assert "LOW_COST" in data["scenarios_range"]
    assert "BASE_COST" in data["scenarios_range"]
    assert "HIGH_COST" in data["scenarios_range"]


def test_api_cost_materials(client):
    payload = {
        "scenario_id": "test_mat_api",
        "typology": "RESIDENTIAL_STANDARD",
        "built_up_area_sqm": 8500.0,
        "area_basis": "GROSS_BUILT_UP_AREA",
    }
    res = client.post("/api/development/cost/materials", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["basis_area_sqm"] == 8500.0
    assert data["concrete_volume_cum"] > 0
    assert data["reinforcement_steel_mt"] > 0


def test_api_cost_labour(client):
    payload = {
        "scenario_id": "test_labour_api",
        "typology": "RESIDENTIAL_STANDARD",
        "built_up_area_sqm": 8500.0,
        "estimated_duration_months": 24,
        "area_basis": "GROSS_BUILT_UP_AREA",
    }
    res = client.post("/api/development/cost/labour", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["skilled_labour_mandays"] > 0
    assert data["unskilled_labour_mandays"] > 0
    assert data["peak_workers_count"] > 0


def test_api_cost_report(client, sample_scenario):
    payload = {
        "scenario_id": sample_scenario.scenario_id,
    }
    res = client.post("/api/development/cost/report", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "report_markdown" in data
    assert "QUANTUM ESTATE X — CONSTRUCTION COST DOSSIER" in data["report_markdown"]
    assert "20-Component Cost Breakdown" in data["report_markdown"]
