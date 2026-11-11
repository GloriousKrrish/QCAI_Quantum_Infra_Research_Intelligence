"""
Automated Test Suite for Phase 06 — Advanced Infrastructure Intelligence Engine.
Tests registry, spatial indexing, multi-modal routing, logistics clusters,
utility proximity, environmental floodlines, network resilience, multi-criteria
suitability, HiGHS MILP & QAOA facility location, and FastAPI endpoints.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.app.engines.infrastructure_intelligence import (
    AccessibilityIntelligenceEngine,
    AssetType,
    CapacityAnalysisEngine,
    CapacityStatus,
    DevelopmentUseCase,
    EnvironmentalIntelligenceEngine,
    FacilityLocationOptimizationRequest,
    IndustrialConnectivityEngine,
    InfrastructureCategory,
    InfrastructureFacilityOptimizer,
    InfrastructureNormalizer,
    InfrastructureOrchestrator,
    InfrastructureProvenanceManager,
    InfrastructureReportGenerator,
    InfrastructureReportRequest,
    InfrastructureRiskEngine,
    InfrastructureScenarioEngine,
    InfrastructureSuitabilityEngine,
    LogisticsIntelligenceEngine,
    MultiModalInfrastructureGraph,
    NetworkResilienceEngine,
    RegionalDevelopmentEngine,
    RiskTier,
    SiteComparisonRequest,
    SiteEvaluationRequest,
    SuitabilityTier,
    TransportationIntelligenceEngine,
    UtilitiesIntelligenceEngine,
    get_infrastructure_graph,
    get_infrastructure_orchestrator,
    get_infrastructure_registry,
)


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


# ═══════════════════════════════════════════════════════════════════════
# 1. REGISTRY & NORMALIZER TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_infrastructure_registry_assets_and_indexing() -> None:
    reg = get_infrastructure_registry()
    assert reg.total_count >= 40

    # Query by category
    transport_assets = reg.list_assets(category=InfrastructureCategory.TRANSPORTATION)
    assert len(transport_assets) > 10

    utility_assets = reg.list_assets(category=InfrastructureCategory.UTILITIES)
    assert len(utility_assets) >= 8

    # Nearest asset query in Chakan
    chakan_hwy = reg.query_nearest_asset(18.765, 73.855, asset_type=AssetType.HIGHWAY, k=1)
    assert len(chakan_hwy) == 1
    assert chakan_hwy[0][1] < 2.0  # Under 2 km to NH-60


def test_infrastructure_normalizer_and_bounds() -> None:
    norm = InfrastructureNormalizer()

    # Valid PMRDA coordinate
    valid, msg = norm.validate_coordinates(18.5284, 73.8569)
    assert valid is True

    # Out of bounds coordinate (Delhi)
    valid_delhi, msg_delhi = norm.validate_coordinates(28.6139, 77.2090)
    assert valid_delhi is False
    assert "outside the Pune Metropolitan Region" in msg_delhi

    # NaN / Inf guards
    valid_nan, _ = norm.validate_coordinates(float("nan"), 73.85)
    assert valid_nan is False

    # UTM 43N projection roundtrip
    e, n = norm.project_to_utm43n(18.5284, 73.8569)
    assert e > 300000.0 and n > 2000000.0
    lat_rt, lng_rt = norm.unproject_from_utm43n(e, n)
    assert abs(lat_rt - 18.5284) < 1e-4
    assert abs(lng_rt - 73.8569) < 1e-4


# ═══════════════════════════════════════════════════════════════════════
# 2. GRAPH ROUTING & ACCESSIBILITY TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_infrastructure_graph_routing_and_circuity() -> None:
    graph = get_infrastructure_graph()
    assert graph.node_count >= 25
    assert graph.edge_count >= 30

    # Dijkstra routing between Hinjawadi Ph 1 and Shivajinagar
    route = graph.shortest_path_dijkstra("HINJAWADI_PH1", "SHIVAJINAGAR", weight_key="time_peak_min")
    assert route["total_distance_km"] > 10.0
    assert route["total_time_peak_min"] > route["total_time_free_min"]
    assert "HINJAWADI_PH1" in route["path_nodes"]
    assert "SHIVAJINAGAR" in route["path_nodes"]

    # Circuity calculation (must be >= 1.0)
    circuity = graph.compute_circuity(18.5912, 73.7380, 18.5314, 73.8446)
    assert circuity >= 1.0

    # Bottleneck detection
    bottlenecks = graph.identify_critical_bottlenecks()
    assert len(bottlenecks) > 0
    assert "betweenness_centrality" in bottlenecks[0]


def test_transportation_engine() -> None:
    engine = TransportationIntelligenceEngine()
    # Test Hinjawadi Phase 1
    res = engine.analyze_transportation(18.5912, 73.7380)
    assert res.nearest_highway_distance_km < 5.0
    assert res.circuity_factor >= 1.0
    assert res.road_density_km_per_sqkm > 0.0
    assert res.alternative_routes_count >= 1


def test_accessibility_isochrone_engine() -> None:
    engine = AccessibilityIntelligenceEngine()
    profile = engine.evaluate_accessibility_profile(18.5314, 73.8446)
    assert profile["composite_accessibility_score"] > 60.0
    assert len(profile["destination_breakdown"]) == 5
    assert "isochrone_reachability" in profile


# ═══════════════════════════════════════════════════════════════════════
# 3. INDUSTRIAL, LOGISTICS & UTILITY TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_logistics_and_industrial_engine() -> None:
    engine = LogisticsIntelligenceEngine()
    # Test Chakan MIDC site
    res = engine.analyze_logistics(18.7650, 73.8550)
    assert res.industrial_accessibility_score > 50.0
    assert res.nearest_midc_distance_km < 2.0
    assert len(res.nearby_industrial_clusters) > 0
    assert res.warehouse_suitability_score > 40.0


def test_industrial_cluster_connectivity() -> None:
    engine = IndustrialConnectivityEngine()
    res = engine.evaluate_cluster_connectivity(18.7650, 73.8550)
    assert "Chakan" in res["dominant_adjacent_cluster"]
    assert res["distance_to_dominant_cluster_km"] < 8.0
    assert res["supply_chain_synergy_score"] > 60.0


def test_utilities_engine_and_capacity_disclaimers() -> None:
    engine = UtilitiesIntelligenceEngine()
    # Test near Parvati
    res = engine.analyze_utilities(18.4980, 73.8450)
    assert res.nearest_substation_distance_m < 5000.0
    assert res.nearest_water_treatment_distance_m < 2000.0
    # Capacity must NOT be claimed as verified unless statutory proof exists
    assert res.capacity_status == CapacityStatus.PROXIMITY_ONLY
    assert "does NOT prove available capacity" in res.capacity_disclaimer


# ═══════════════════════════════════════════════════════════════════════
# 4. ENVIRONMENTAL & RISK TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_environmental_floodline_and_bdp_detection() -> None:
    engine = EnvironmentalIntelligenceEngine()

    # Point directly in Mula-Mutha river (18.5280, 73.8560)
    river_pt = engine.analyze_environmental(18.5280, 73.8560)
    assert river_pt.nearest_river_distance_m < 100.0
    assert river_pt.in_blue_flood_zone is True
    assert "CRITICAL" in river_pt.flood_hazard_level
    assert river_pt.environmental_constraint_score < 40.0

    # Point on high ground in Hinjawadi Ph 3 (safe from river)
    safe_pt = engine.analyze_environmental(18.5790, 73.6890)
    assert safe_pt.in_blue_flood_zone is False
    assert safe_pt.in_red_flood_zone is False
    assert safe_pt.environmental_constraint_score >= 80.0


def test_infrastructure_risk_dimensions() -> None:
    risk_engine = InfrastructureRiskEngine()
    t_engine = TransportationIntelligenceEngine()
    u_engine = UtilitiesIntelligenceEngine()
    e_engine = EnvironmentalIntelligenceEngine()
    r_engine = NetworkResilienceEngine()

    # Safe site
    lat, lng = 18.5790, 73.6890
    t = t_engine.analyze_transportation(lat, lng)
    u = u_engine.analyze_utilities(lat, lng)
    e = e_engine.analyze_environmental(lat, lng)
    r = r_engine.evaluate_resilience(lat, lng)

    risk_profile = risk_engine.evaluate_risk(t, u, e, r)
    assert 0.0 <= risk_profile["composite_risk_score"] <= 100.0
    assert risk_profile["risk_tier"] in [RiskTier.LOW, RiskTier.MODERATE, RiskTier.HIGH, RiskTier.CRITICAL]


def test_capacity_analysis_engineering_norms() -> None:
    cap_engine = CapacityAnalysisEngine()
    demand = cap_engine.estimate_development_demand(
        use_case=DevelopmentUseCase.COMMERCIAL, built_up_area_sqm=10000.0
    )
    assert demand["projected_demands"]["daily_water_demand_kld"] > 0.0
    assert demand["projected_demands"]["connected_power_mva"] > 0.0
    assert demand["capacity_verification_status"] == CapacityStatus.ESTIMATED.value
    assert demand["utility_supply_headroom_status"] == CapacityStatus.UNAVAILABLE.value


def test_network_resilience_and_spof() -> None:
    engine = NetworkResilienceEngine()
    res = engine.evaluate_resilience(18.5314, 73.8446)
    assert res.resilience_score > 60.0
    assert res.egress_corridors_count >= 2


def test_regional_development_corridors() -> None:
    engine = RegionalDevelopmentEngine()
    res = engine.analyze_regional_context(18.7650, 73.8550)
    assert "North-West" in res["primary_corridor"] or "Auto" in res["primary_corridor"]
    assert len(res["intersected_growth_corridors"]) > 0


# ═══════════════════════════════════════════════════════════════════════
# 5. SUITABILITY, SCENARIOS & FACILITY LOCATION OPTIMIZATION
# ═══════════════════════════════════════════════════════════════════════

def test_multi_criteria_suitability_and_sensitivity() -> None:
    orch = get_infrastructure_orchestrator()
    req = SiteEvaluationRequest(
        site_name="Chakan Logistics Hub",
        lat=18.7650,
        lng=73.8550,
        target_use_case=DevelopmentUseCase.INDUSTRIAL,
    )
    eval_res = orch.evaluate_site(req)
    assert eval_res.suitability.composite_suitability_score > 50.0
    assert eval_res.suitability.suitability_tier in [SuitabilityTier.SUITABLE, SuitabilityTier.HIGHLY_SUITABLE]

    # Sensitivity analysis
    suit_engine = InfrastructureSuitabilityEngine()
    sens = suit_engine.run_sensitivity_analysis(
        use_case=DevelopmentUseCase.INDUSTRIAL,
        transport=eval_res.transportation,
        logistics=eval_res.logistics,
        utilities=eval_res.utilities,
        environmental=eval_res.environmental,
        resilience=eval_res.resilience,
        perturbation_pct=20.0,
    )
    assert "factor_sensitivities" in sens
    assert sens["perturbation_percent"] == 20.0


def test_site_comparison_and_pareto_frontier() -> None:
    orch = get_infrastructure_orchestrator()
    scenario_engine = InfrastructureScenarioEngine()

    site1 = orch.evaluate_site(SiteEvaluationRequest(site_name="Site Chakan", lat=18.765, lng=73.855))
    site2 = orch.evaluate_site(SiteEvaluationRequest(site_name="Site Hinjawadi", lat=18.579, lng=73.689))

    comp_res = scenario_engine.compare_candidate_sites([site1, site2], DevelopmentUseCase.WAREHOUSING_LOGISTICS)
    assert len(comp_res.ranking) == 2
    assert len(comp_res.pareto_frontier_sites) >= 1
    assert "Pareto-optimal" in comp_res.trade_off_analysis


def test_facility_location_highs_and_qaoa() -> None:
    opt = InfrastructureFacilityOptimizer()
    req = FacilityLocationOptimizationRequest(
        problem_name="PMR 2-Depot Facility Location",
        num_facilities_to_open=2,
        use_quantum_qaoa=True,
        qaoa_reps=1,
        qaoa_shots=256,
    )
    res = opt.optimize_facility_locations(req)

    # HiGHS Classical solution check
    assert res.num_facilities_to_open == 2
    assert len(res.selected_facility_locations) == 2
    assert res.total_demand_weighted_distance_km > 0.0
    assert res.classical_solution["is_feasible"] is True

    # QAOA Quantum solution check
    assert res.qaoa_solution is not None
    assert "Qiskit Aer" in res.qaoa_solution["solver"]
    assert res.solution_agreement_pct is not None
    assert "simulated on classical cpu" in res.qaoa_solution["hardware_disclaimer"].lower()


def test_report_generator_markdown() -> None:
    orch = get_infrastructure_orchestrator()
    eval_res = orch.evaluate_site(SiteEvaluationRequest(site_name="Talegaon Parcel", lat=18.7335, lng=73.6757))

    rep_gen = InfrastructureReportGenerator()
    rep = rep_gen.generate_report(eval_res)
    assert rep.site_name == "Talegaon Parcel"
    assert "EXECUTIVE SUMMARY" in rep.markdown_content
    assert "DUE DILIGENCE CHECKLIST" in rep.markdown_content
    assert len(rep.integrity_hash) == 64  # SHA-256


# ═══════════════════════════════════════════════════════════════════════
# 6. FASTAPI REST API INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_infrastructure_api_routes(client: TestClient) -> None:
    # 1. Health
    h = client.get("/api/infrastructure/health")
    assert h.status_code == 200
    assert h.json()["status"] == "HEALTHY"

    # 2. Assets
    assets = client.get("/api/infrastructure/assets")
    assert assets.status_code == 200
    assert len(assets.json()) >= 40

    # 3. Analyze Site
    site_payload = {
        "site_name": "API Test Parcel",
        "lat": 18.5912,
        "lng": 73.7380,
        "target_use_case": "IT_PARK",
    }
    r_site = client.post("/api/infrastructure/analyze/site", json=site_payload)
    assert r_site.status_code == 200
    data = r_site.json()
    assert "suitability" in data
    eval_id = data["evaluation_id"]

    # 4. Get Execution Trace
    r_trace = client.get(f"/api/infrastructure/executions/{eval_id}")
    assert r_trace.status_code == 200
    assert r_trace.json()["site_name"] == "API Test Parcel"

    # 5. Optimize Facility Location API
    opt_payload = {
        "problem_name": "API Logistics Optimization",
        "num_facilities_to_open": 2,
        "use_quantum_qaoa": False,
    }
    r_opt = client.post("/api/infrastructure/optimize/facility-location", json=opt_payload)
    assert r_opt.status_code == 200
    assert len(r_opt.json()["selected_facility_locations"]) == 2
