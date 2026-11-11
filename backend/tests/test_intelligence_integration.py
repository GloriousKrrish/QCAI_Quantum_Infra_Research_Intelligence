"""
test_intelligence_integration.py - Comprehensive Scientific & Operational Test Suite for Phase 05.8.

Validates all 15 operational integration areas:
  1. Data normalization & WGS-84 to UTM 43N transformation
  2. Strict anti-hallucination & 5-tier data provenance validation
  3. Missing data guard (UNAVAILABLE handling without fabrication)
  4. 12-dimensional feature vector assembly & SHA-256 reproducibility hash
  5. Multi-criteria spatial suitability scoring & letter grades
  6. 5-dimensional risk profiling & environmental hazard detection
  7. Multi-tier financial scenario modeling (5 templates + custom)
  8. Financial sensitivity stress tests (price vs cost variations)
  9. QML inference (VQC, QNN, QSVM, Hybrid QML)
 10. Classical ML baseline comparison & agreement metrics
 11. Real estate portfolio QUBO formulation & HiGHS MILP exact solution
 12. User-triggered QAOA quantum simulation & independent objective re-evaluation
 13. Cross-parcel scenario comparisons & Pareto efficiency frontiers
 14. Decision synthesis, drivers, recommendations, and human review checklists
 15. FastAPI endpoint integration across all 14 routes
"""

from __future__ import annotations
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.app.engines.intelligence import (
    IntelligenceDataNormalizer,
    IntelligenceFeatureBuilder,
    SuitabilityIntelligencePipeline,
    RiskIntelligencePipeline,
    FinancialIntelligencePipeline,
    QMLIntelligenceAdapter,
    OptimizationIntelligenceAdapter,
    ClassicalQuantumComparator,
    ScenarioIntelligenceEngine,
    DecisionIntelligenceEngine,
    IntelligenceProvenanceValidator,
    IntelligenceOrchestrator,
    DecisionReportGenerator,
    DEFAULT_CANDIDATE_PARCELS,
    DataSourceTier,
    DecisionRecommendationType,
    ParcelEvaluationRequest,
    ScenarioComparisonRequest,
    PortfolioOptimizationRequest,
)

client = TestClient(app)


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_parcel_dict():
    return {
        "id": "PUN-TST-01",
        "name": "Hinjewadi Tech Border",
        "latitude": 18.5912,
        "longitude": 73.7198,
        "area_acres": 6.5,
        "price_crore": 18.0,
        "road_score": 85.0,
        "transit_score": 75.0,
        "commercial_proximity_score": 80.0,
        "healthcare_proximity_score": 70.0,
        "education_proximity_score": 65.0,
        "industrial_proximity_score": 70.0,
        "water_score": 80.0,
        "electricity_score": 85.0,
        "sewage_score": 75.0,
        "environmental_hazard_penalty": 5.0,
        "projected_return_pct": 21.5,
        "zone_type": "commercial",
        "data_provenance": "STATUTORY_OPEN_DATA (PMRDA DP 2041)",
    }


@pytest.fixture
def constrained_parcel_dict():
    return {
        "id": "PUN-FLOD-02",
        "name": "Mula-Mutha Riverbank",
        "latitude": 18.5204,
        "longitude": 73.8567,
        "area_acres": 4.0,
        "price_crore": 12.0,
        "road_score": 50.0,
        "transit_score": 45.0,
        "environmental_hazard_penalty": 75.0,
        "is_flood_zone": True,
        "is_defence_buffer": True,
        "slope_deg": 18.5,
        "projected_return_pct": 8.0,
        "zone_type": "residential",
        "data_provenance": "STATUTORY_OPEN_DATA",
    }


# ── 1. Data Normalization & CRS ───────────────────────────────────────────────

def test_data_normalization_and_crs(sample_parcel_dict):
    norm = IntelligenceDataNormalizer.normalize_parcel(sample_parcel_dict)
    assert norm.parcel_id == "PUN-TST-01"
    assert norm.latitude == 18.5912
    assert norm.longitude == 73.7198
    # UTM 43N coordinates must be valid positive meters (Pune easting ~360,000m, northing ~2,050,000m)
    assert norm.utm_easting > 300000.0
    assert norm.utm_northing > 2000000.0
    assert norm.area_acres == 6.5
    assert norm.price_crore == 18.0
    assert norm.price_per_acre_crore > 0.0
    assert norm.data_completeness_pct >= 80.0
    assert norm.source_tier == DataSourceTier.STATUTORY_OPEN_DATA.value
    assert not norm.is_synthetic_fixture


# ── 2. Anti-Hallucination & Provenance Validation ─────────────────────────────

def test_anti_hallucination_and_provenance(sample_parcel_dict):
    norm = IntelligenceDataNormalizer.normalize_parcel(sample_parcel_dict)
    audit = IntelligenceProvenanceValidator.audit_parcel_provenance(norm)
    assert audit["is_valid"] is True
    assert audit["source_tier"] == DataSourceTier.STATUTORY_OPEN_DATA.value
    assert len(audit["provenance_signature"]) == 64  # SHA-256 length

    # Test synthetic fixture identification
    synth_dict = sample_parcel_dict.copy()
    synth_dict["id"] = "SYNTH_001"
    synth_dict["data_provenance"] = "SYNTHETIC_BENCHMARK"
    synth_norm = IntelligenceDataNormalizer.normalize_parcel(synth_dict)
    assert synth_norm.is_synthetic_fixture is True
    assert synth_norm.source_tier == DataSourceTier.SYNTHETIC_BENCHMARK.value
    synth_audit = IntelligenceProvenanceValidator.audit_parcel_provenance(synth_norm)
    assert synth_audit["is_valid"] is True
    assert "Synthetic benchmark" in synth_audit["authenticity_statement"]


# ── 3. Missing Data Guard ─────────────────────────────────────────────────────

def test_missing_data_guard():
    # Only minimal coordinates and area, missing civic utilities
    sparse_dict = {
        "id": "PUN-SPARSE-03",
        "name": "Sparse Undeveloped Land",
        "latitude": 18.60,
        "longitude": 73.75,
        "area_acres": 10.0,
        "price_crore": 30.0,
    }
    norm = IntelligenceDataNormalizer.normalize_parcel(sparse_dict)
    assert norm.data_completeness_pct < 60.0

    features = IntelligenceFeatureBuilder.build_feature_vector(norm)
    unavailable_count = sum(1 for f in features.features if not f.is_available)
    assert unavailable_count > 0, "Missing features must be marked unavailable, not hallucinated"


# ── 4. Feature Vector Assembly & Deterministic Hash ────────────────────────────

def test_feature_builder_and_hashing(sample_parcel_dict):
    norm = IntelligenceDataNormalizer.normalize_parcel(sample_parcel_dict)
    fv1 = IntelligenceFeatureBuilder.build_feature_vector(norm)
    fv2 = IntelligenceFeatureBuilder.build_feature_vector(norm)

    assert len(fv1.numerical_vector) == 12
    assert len(fv1.features) == 12
    assert len(fv1.provenance_hash) == 64
    # Deterministic reproducibility
    assert fv1.provenance_hash == fv2.provenance_hash
    assert fv1.data_completeness_pct == norm.data_completeness_pct


# ── 5. Spatial Suitability Pipeline ───────────────────────────────────────────

def test_suitability_pipeline(sample_parcel_dict):
    norm = IntelligenceDataNormalizer.normalize_parcel(sample_parcel_dict)
    res = SuitabilityIntelligencePipeline.evaluate(norm)

    assert 0.0 <= res.composite_suitability_score <= 100.0
    assert res.grade in ["A+", "A", "B", "C"]
    assert len(res.factors) >= 6
    assert res.confidence_score > 0.0
    assert "Suitability" in res.scientific_summary


# ── 6. Multi-Dimensional Risk Pipeline ────────────────────────────────────────

def test_risk_pipeline_and_hazards(constrained_parcel_dict):
    norm = IntelligenceDataNormalizer.normalize_parcel(constrained_parcel_dict)
    res = RiskIntelligencePipeline.evaluate(norm)

    assert res.composite_risk_score > 50.0
    assert res.overall_risk_level in ["ELEVATED", "HIGH"]
    assert res.flood_hazard_detected is True
    assert res.defence_buffer_violation is True
    assert res.hill_slope_hazard_detected is True
    assert len(res.dimensions) == 5


# ── 7. Financial Feasibility Scenarios ────────────────────────────────────────

def test_financial_pipeline_scenarios(sample_parcel_dict):
    norm = IntelligenceDataNormalizer.normalize_parcel(sample_parcel_dict)
    res = FinancialIntelligencePipeline.evaluate(norm, budget_cr=40.0)

    assert len(res.scenarios) >= 5
    scenario_names = [s.scenario_name for s in res.scenarios]
    assert "Conservative" in scenario_names
    assert "Balanced Baseline" in scenario_names
    assert "Aggressive / Upside" in scenario_names
    assert "Infrastructure-Led" in scenario_names

    bal = next(s for s in res.scenarios if s.scenario_name == "Balanced Baseline")
    assert bal.roi_pct > 0.0
    assert bal.total_project_cost_cr > bal.acquisition_cost_cr
    assert bal.projected_revenue_cr > 0.0
    assert bal.break_even_years > 0.0


# ── 8. Financial Sensitivity Stress Test ──────────────────────────────────────

def test_financial_sensitivity_stress_test(sample_parcel_dict):
    norm = IntelligenceDataNormalizer.normalize_parcel(sample_parcel_dict)
    res = FinancialIntelligencePipeline.evaluate(norm, budget_cr=40.0)

    sens = res.sensitivity_analysis
    assert "parameter_variations" in sens
    assert "downside_stress_test_roi_pct" in sens
    assert "upside_stress_test_roi_pct" in sens
    # Downside stress test must be strictly lower than upside stress test
    assert sens["downside_stress_test_roi_pct"] < sens["upside_stress_test_roi_pct"]


# ── 9. QML Inference & Classical Comparison ───────────────────────────────────

def test_qml_inference_and_classical_baseline(sample_parcel_dict):
    norm = IntelligenceDataNormalizer.normalize_parcel(sample_parcel_dict)
    res = QMLIntelligenceAdapter.predict(norm, model_type="vqc", task="suitability")

    assert res.model_type == "vqc"
    assert res.predicted_class in [0, 1]
    assert 0.0 <= res.prediction_probability <= 1.0
    assert 0.0 <= res.classical_baseline_probability <= 1.0
    assert isinstance(res.model_agreement, bool)
    assert "AerSimulator" in res.simulation_backend
    assert "NISQ" in res.uncertainty_limitation

    # Test comparison synthesizer
    comp = ClassicalQuantumComparator.compare_ml_predictions(res)
    assert "quantum_confidence_pct" in comp
    assert "comparative_narrative" in comp


# ── 10. Portfolio Optimization (Classical HiGHS Exact) ────────────────────────

def test_portfolio_optimization_classical():
    req = PortfolioOptimizationRequest(
        budget_cr=40.0,
        run_qaoa=False,
    )
    res = OptimizationIntelligenceAdapter.solve_portfolio(req)

    assert res.problem_type == "Real Estate Parcel Acquisition"
    assert res.budget_cr == 40.0
    assert res.candidate_count == len(DEFAULT_CANDIDATE_PARCELS)
    assert res.classical_optimal.is_feasible is True
    assert res.classical_optimal.total_spent_cr <= 40.0
    assert len(res.classical_optimal.selected_parcel_ids) > 0
    assert res.qaoa_solution is None
    assert res.classical_optimal.optimality_gap == 0.0


# ── 11. Portfolio Optimization (User-Triggered QAOA Simulation) ───────────────

def test_portfolio_optimization_qaoa_simulation():
    req = PortfolioOptimizationRequest(
        budget_cr=40.0,
        run_qaoa=True,
        qaoa_depth=1,
        shots=1024,
        seed=42,
    )
    res = OptimizationIntelligenceAdapter.solve_portfolio(req)

    assert res.qaoa_solution is not None
    q = res.qaoa_solution
    assert q.is_quantum is True
    assert q.total_spent_cr > 0.0
    assert 0.0 <= q.approximation_ratio <= 1.0
    assert q.optimality_gap >= 0.0
    assert "Aer" in q.hardware_disclaimer

    comp = ClassicalQuantumComparator.compare_portfolio_solvers(res)
    assert "jaccard_portfolio_overlap" in comp
    assert comp["classical_is_feasible"] is True


# ── 12. Cross-Parcel Scenario Comparison & Pareto Frontier ────────────────────

def test_cross_parcel_scenario_comparison():
    req = ScenarioComparisonRequest(
        parcel_ids=["PUN-HNW-01", "PUN-WKD-02", "PUN-BNR-03", "PUN-CHK-04"],
        budget_cr=40.0,
    )
    res = ScenarioIntelligenceEngine.compare_scenarios(req)

    assert len(res.comparison_table) == 4
    assert len(res.pareto_efficient_parcels) >= 1
    assert "Pareto-efficient" in res.tradeoff_summary


# ── 13. Decision Synthesis & Human Review ─────────────────────────────────────

def test_decision_synthesis_and_human_review(sample_parcel_dict, constrained_parcel_dict):
    norm_good = IntelligenceDataNormalizer.normalize_parcel(sample_parcel_dict)
    suit_good = SuitabilityIntelligencePipeline.evaluate(norm_good)
    risk_good = RiskIntelligencePipeline.evaluate(norm_good)
    fin_good = FinancialIntelligencePipeline.evaluate(norm_good)

    rep_good = DecisionIntelligenceEngine.synthesize_decision(
        parcel=norm_good,
        suitability=suit_good,
        risk=risk_good,
        financial=fin_good,
    )
    assert rep_good.recommendation in [
        DecisionRecommendationType.STRONG_ACQUISITION.value,
        DecisionRecommendationType.QUALIFIED_ACQUISITION.value,
    ]
    assert rep_good.human_review_required is True
    assert len(rep_good.human_review_checklist) >= 4
    assert len(rep_good.reproducibility_hash) == 64

    # Test constrained parcel rejection
    norm_bad = IntelligenceDataNormalizer.normalize_parcel(constrained_parcel_dict)
    suit_bad = SuitabilityIntelligencePipeline.evaluate(norm_bad)
    risk_bad = RiskIntelligencePipeline.evaluate(norm_bad)
    fin_bad = FinancialIntelligencePipeline.evaluate(norm_bad)

    rep_bad = DecisionIntelligenceEngine.synthesize_decision(
        parcel=norm_bad,
        suitability=suit_bad,
        risk=risk_bad,
        financial=fin_bad,
    )
    assert rep_bad.recommendation == DecisionRecommendationType.DEFER_REJECT.value


# ── 14. Master Orchestration & Publication Markdown ───────────────────────────

def test_orchestration_and_markdown_generator(sample_parcel_dict):
    req = ParcelEvaluationRequest(
        custom_parcel=sample_parcel_dict,
        budget_cr=40.0,
        run_qml=True,
        qml_model="vqc",
    )
    report = IntelligenceOrchestrator.evaluate_parcel(req)
    assert report.parcel_id == "PUN-TST-01"
    assert report.qml_assessment is not None

    trace = IntelligenceOrchestrator.get_execution_trace(report.execution_id)
    assert trace is not None
    assert trace.status == "SUCCESS"
    assert trace.duration_ms > 0.0

    # Test publication markdown generation
    md = DecisionReportGenerator.to_markdown(report)
    assert "# QUANTUM ESTATE X | INVESTMENT DECISION REPORT" in md
    assert "EXECUTIVE SUMMARY" in md
    assert "FINANCIAL FEASIBILITY SCENARIOS" in md
    assert "HYBRID QUANTUM INTELLIGENCE" in md
    assert "MANDATORY HUMAN-IN-THE-LOOP" in md


# ── 15. FastAPI Endpoints Integration ─────────────────────────────────────────

def test_fastapi_endpoints_comprehensive(sample_parcel_dict):
    # GET /health
    r_health = client.get("/api/intelligence/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "OPERATIONAL"

    # POST /evaluate-parcel
    r_eval = client.post("/api/intelligence/evaluate-parcel", json={"custom_parcel": sample_parcel_dict, "budget_cr": 40.0})
    assert r_eval.status_code == 200
    report_data = r_eval.json()
    rep_id = report_data["report_id"]
    exec_id = report_data["execution_id"]

    # GET /executions/{execution_id}
    r_trace = client.get(f"/api/intelligence/executions/{exec_id}")
    assert r_trace.status_code == 200
    assert r_trace.json()["status"] == "SUCCESS"

    # GET /reports/{report_id}
    r_rep = client.get(f"/api/intelligence/reports/{rep_id}")
    assert r_rep.status_code == 200

    # GET /reports/{report_id}/markdown
    r_md = client.get(f"/api/intelligence/reports/{rep_id}/markdown")
    assert r_md.status_code == 200
    assert "QUANTUM ESTATE X" in r_md.json()["markdown"]

    # POST /suitability
    r_suit = client.post("/api/intelligence/suitability", json=sample_parcel_dict)
    assert r_suit.status_code == 200
    assert "composite_suitability_score" in r_suit.json()

    # POST /risk
    r_risk = client.post("/api/intelligence/risk", json=sample_parcel_dict)
    assert r_risk.status_code == 200
    assert "composite_risk_score" in r_risk.json()

    # POST /financial-scenario
    r_fin = client.post("/api/intelligence/financial-scenario?budget_cr=35.0", json=sample_parcel_dict)
    assert r_fin.status_code == 200
    assert len(r_fin.json()["scenarios"]) >= 5

    # POST /scenario/compare
    r_comp = client.post("/api/intelligence/scenario/compare", json={"parcel_ids": ["PUN-HNW-01", "PUN-WKD-02"]})
    assert r_comp.status_code == 200
    assert len(r_comp.json()["comparison_table"]) == 2

    # POST /portfolio/prepare
    r_prep = client.post("/api/intelligence/portfolio/prepare")
    assert r_prep.status_code == 200
    assert len(r_prep.json()) == 6

    # POST /portfolio/solve-classical
    r_sol_c = client.post("/api/intelligence/portfolio/solve-classical", json={"budget_cr": 40.0})
    assert r_sol_c.status_code == 200
    assert r_sol_c.json()["classical_optimal"]["is_feasible"] is True

    # POST /portfolio/solve-qaoa
    r_sol_q = client.post("/api/intelligence/portfolio/solve-qaoa", json={"budget_cr": 40.0, "qaoa_depth": 1, "shots": 512})
    assert r_sol_q.status_code == 200
    assert r_sol_q.json()["qaoa_solution"]["is_quantum"] is True

    # POST /portfolio/compare
    r_sol_comp = client.post("/api/intelligence/portfolio/compare", json={"budget_cr": 40.0, "qaoa_depth": 1, "shots": 512})
    assert r_sol_comp.status_code == 200
    assert "jaccard_portfolio_overlap" in r_sol_comp.json()

    # GET /provenance/{parcel_id}
    r_prov = client.get("/api/intelligence/provenance/PUN-HNW-01")
    assert r_prov.status_code == 200
    assert "provenance_signature" in r_prov.json()

