"""
Regression test suite for Release Corrections:
1. Geospatial bounds & [lng, lat] coordinate ordering for all 8 Pune parcels
2. Scenario uniqueness, deterministic IDs, and comparator deduplication/ranking
3. Chakan INR 1,400 Cr & Hinjawadi INR 426.54 Cr area-level public infrastructure separation
4. Structured CAPEX Breakdown (A-H) sum exactness & zero double-counting
5. Quantum portfolio gross-return ROI math, QAOA circuit metrics, measurement counts & validation
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.app.engines.real_estate.land_intelligence import get_all_parcels, get_parcel_by_id
from backend.app.data.sources.area_infrastructure_programmes import (
    get_all_area_infrastructure_programmes,
    get_area_programmes_for_parcel,
)
from backend.app.engines.development_intelligence.scenario_generator import (
    get_scenario_generator,
)
from backend.app.engines.development_intelligence.scenario_comparator import (
    get_scenario_comparator,
)
from backend.app.engines.development_intelligence.schemas import (
    BuildingTypologyEnum,
    LandUseZone,
    PlanningAuthority,
)
from backend.app.engines.real_estate.development_feasibility import evaluate_feasibility
from backend.app.models.schemas import FeasibilityScenarioRequest
from backend.app.engines.quantum_core.portfolio_workflow import (
    QuantumLandPortfolioOptimizer,
    LandPortfolioOptimizationRequest,
)


client = TestClient(app)


def test_geospatial_bounds_all_parcels_lng_lat_order():
    """All 8 Pune parcels must have valid [lng, lat] GeoJSON polygons around Pune (~73.6-74.1 E, ~18.4-18.8 N)."""
    parcels = get_all_parcels()
    assert len(parcels) == 8

    for p in parcels:
        assert 18.0 <= p.location_lat <= 19.2, f"{p.id} lat out of Pune bounds: {p.location_lat}"
        assert 73.4 <= p.location_lng <= 74.3, f"{p.id} lng out of Pune bounds: {p.location_lng}"
        assert p.geojson_geometry is not None, f"{p.id} missing geojson_geometry"
        assert p.geojson_geometry.get("type") == "Polygon"
        ring = p.geojson_geometry["coordinates"][0]
        assert len(ring) >= 4
        for pt in ring:
            lng, lat = pt[0], pt[1]
            # Verify GeoJSON [lng, lat] order (73.x before 18.x)
            assert 73.0 < lng < 75.0, f"{p.id} GeoJSON first coordinate is not Pune longitude: {pt}"
            assert 18.0 < lat < 19.5, f"{p.id} GeoJSON second coordinate is not Pune latitude: {pt}"


def test_scenario_deterministic_id_and_comparator_deduplication():
    """Repeated generation produces deterministic scenario_id; comparator filters structural duplicates."""
    p1 = get_parcel_by_id("PUNE-001")
    assert p1 is not None

    generator = get_scenario_generator()
    comparator = get_scenario_comparator()

    s1, _ = generator.generate_scenario_for_typology(
        parcel_id=p1.id,
        parcel_name=p1.name,
        center_lat=p1.location_lat,
        center_lng=p1.location_lng,
        area_acres=p1.area_acres,
        road_width_m=24.0,
        zone=LandUseZone.COMMERCIAL_C2,
        authority=PlanningAuthority.PMRDA,
        typology=BuildingTypologyEnum.COMMERCIAL_OFFICE,
    )
    s1_repeat, _ = generator.generate_scenario_for_typology(
        parcel_id=p1.id,
        parcel_name=p1.name,
        center_lat=p1.location_lat,
        center_lng=p1.location_lng,
        area_acres=p1.area_acres,
        road_width_m=24.0,
        zone=LandUseZone.COMMERCIAL_C2,
        authority=PlanningAuthority.PMRDA,
        typology=BuildingTypologyEnum.COMMERCIAL_OFFICE,
    )
    assert s1.scenario_id == s1_repeat.scenario_id

    s2, _ = generator.generate_scenario_for_typology(
        parcel_id=p1.id,
        parcel_name=p1.name,
        center_lat=p1.location_lat,
        center_lng=p1.location_lng,
        area_acres=p1.area_acres,
        road_width_m=24.0,
        zone=LandUseZone.COMMERCIAL_C2,
        authority=PlanningAuthority.PMRDA,
        typology=BuildingTypologyEnum.RETAIL_COMMERCIAL,
    )
    assert s1.scenario_id != s2.scenario_id

    # Pass duplicate s1 copy alongside s2 — comparator should deduplicate to 2 ranked options
    report = comparator.compare_scenarios(p1.id, [s1, s1_repeat, s2], objective="BALANCED")
    assert len(report.ranked_scenarios) == 2
    assert all((r.get("rank_rationale") if isinstance(r, dict) else getattr(r, "rank_rationale", None)) for r in report.ranked_scenarios)


def test_area_infrastructure_programmes_excluded_from_parcel_capex():
    """Chakan INR 1,400 Cr and Hinjawadi INR 426.54 Cr are area-level records and never added to parcel CAPEX."""
    all_progs = get_all_area_infrastructure_programmes()
    ids = {p["programme_id"] for p in all_progs}
    assert "PROG-CHAKAN-1400" in ids
    assert "PROG-HINJAWADI-426" in ids

    for prog in all_progs:
        assert prog["is_individual_parcel_capex"] is False
        assert prog["budget_spent_crore"] is None

    chakan_matches = get_area_programmes_for_parcel("PUNE-002", "Chakan Industrial Corridor Plot")
    assert any(p["programme_id"] == "PROG-CHAKAN-1400" and p["reported_budget_crore"] == 1400.0 for p in chakan_matches)

    hinjawadi_matches = get_area_programmes_for_parcel("PUNE-003", "Hinjawadi IT Corridor Plot")
    assert any(p["programme_id"] == "PROG-HINJAWADI-426" and p["reported_budget_crore"] == 426.54 for p in hinjawadi_matches)

    # Verify Chakan parcel CAPEX does NOT absorb 1,400 Cr
    chakan_parcel = get_parcel_by_id("PUNE-002")
    assert chakan_parcel is not None
    feas = evaluate_feasibility(chakan_parcel, FeasibilityScenarioRequest(development_type="industrial"))
    assert feas.total_project_cost_crore < 500.0


def test_capex_breakdown_structured_a_to_h_sums_cleanly():
    """Structured A-H CAPEX categories sum cleanly to total_project_cost_crore with zero double-counting."""
    p1 = get_parcel_by_id("PUNE-001")
    assert p1 is not None

    feas = evaluate_feasibility(p1, FeasibilityScenarioRequest(development_type="mixed"))
    items = feas.capex_breakdown_structured
    assert items is not None and len(items) == 8
    codes = [item["code"] for item in items]
    assert codes == ["A", "B", "C", "D", "E", "F", "G", "H"]

    total_sum = sum(item["amount_crore"] for item in items)
    assert abs(total_sum - feas.total_project_cost_crore) < 0.05

    meta = feas.capex_accounting_metadata or {}
    assert meta.get("double_counting_prevented") is True


def test_quantum_portfolio_positive_roi_and_full_telemetry():
    """Canonical parcels must use gross return (positive ROI), expose actual depth/gates, counts, and validation."""
    req = LandPortfolioOptimizationRequest(
        all_parcels=True,
        budget_crore=40.0,
        qaoa_depth_p=1,
        qaoa_shots=512,
        seed=42,
        include_classical=True,
    )
    res = QuantumLandPortfolioOptimizer.execute_workflow(req)

    # Positive ROI (was -82% before gross-return fix)
    assert res.qaoa_solution.roi_percent > 0.0
    for sp in res.qaoa_solution.selected_parcels:
        assert sp.roi_percent > 0.0

    # Actual Qiskit circuit metrics
    metrics = res.qaoa_circuit_metrics
    assert metrics["num_qubits"] >= 8
    assert metrics["actual_circuit_depth"] >= 1
    assert metrics["total_gates"] > 0
    assert len(metrics["optimal_gammas"]) == 1
    assert len(metrics["optimal_betas"]) == 1

    # Measurement distribution includes counts & percentage
    assert len(res.measurement_distribution) > 0
    first_m = res.measurement_distribution[0]
    assert "counts" in first_m and first_m["counts"] > 0
    assert "percentage" in first_m and first_m["percentage"] > 0

    # QUBO variable mapping & Ising terms
    assert len(res.qubo_formulation.get("variable_mapping", [])) == metrics["num_qubits"]
    assert res.ising_formulation.get("non_zero_h_fields_count", 0) > 0

    # Workspace endpoint integration
    ws_resp = client.post(
        "/api/workspace/initialize",
        json={"parcel_id": "PUNE-001", "scenario": {"development_type": "mixed"}, "quantum": {"budget_crore": 40.0}, "run_quantum": False},
    )
    assert ws_resp.status_code == 200
    ws_data = ws_resp.json()
    assert "area_infrastructure_programmes" in ws_data
    assert ws_data["feasibility"]["capex_breakdown_structured"] is not None

    # Exact QUBO classical ground truth must match independent brute-force 0-1 knapsack
    # (PUNE-001 + PUNE-003 + PUNE-007 => Cost 39.8 Cr <= 40.0 Cr, Gross Return 48.386 Cr)
    exact_entries = [c for c in res.classical_comparisons if c.solver_type == "EXACT"]
    assert len(exact_entries) == 1
    exact = exact_entries[0]
    assert abs(exact.total_cost_crore - 39.8) < 1e-6
    assert abs(exact.total_return_crore - 48.39) <= 0.01
    assert set(exact.selected_parcel_names) == {"Wagholi East", "Hinjawadi Phase 3", "Kharadi IT Hub"}


def test_scenario_comparator_revenue_irr_and_objective_sensitivity():
    """Comparator computes revenue/IRR/risk and changes rankings between MAX_YIELD and LOW_RISK."""
    from backend.app.engines.development_intelligence.scenario_repository import get_scenario_repository

    repo = get_scenario_repository()
    scens = repo.list_scenarios_for_parcel("PUNE-001")
    if len(scens) >= 2:
        comparator = get_scenario_comparator()
        rep_yield = comparator.compare_scenarios("PUNE-001", scens, objective="MAX_YIELD")
        rep_risk = comparator.compare_scenarios("PUNE-001", scens, objective="LOW_RISK")
        for r in rep_yield.ranked_scenarios:
            assert r.get("estimated_revenue_crore", 0) > 0
            assert "estimated_irr_pct" in r
            assert r.get("risk_assumption")
        # Rankings must respond to objective change when compliant vs non-compliant options differ
        if len({s.validation_status for s in scens}) > 1:
            assert rep_yield.recommended_scenario_id != rep_risk.recommended_scenario_id or [
                r["scenario_id"] for r in rep_yield.ranked_scenarios
            ] != [r["scenario_id"] for r in rep_risk.ranked_scenarios]
