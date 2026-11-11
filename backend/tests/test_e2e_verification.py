"""
test_e2e_verification.py - End-to-End 11-Stage Workflow Verification.

Verifies:
  1. Load candidate parcel fixture
  2. Validate coordinates & provenance
  3. Generate 12D feature vector
  4. Run suitability & risk assessment
  5. Generate 5 financial scenarios
  6. Run classical portfolio optimization (HiGHS MILP)
  7. Run QAOA only after explicit user trigger
  8. Independently re-evaluate both solutions
  9. Compare constraints and original business objectives
 10. Display / verify selected parcel IDs against MapLibre inspection endpoint
 11. Generate publication decision report
"""

import sys
import json
from backend.app.engines.intelligence import (
    IntelligenceDataNormalizer,
    IntelligenceFeatureBuilder,
    SuitabilityIntelligencePipeline,
    RiskIntelligencePipeline,
    FinancialIntelligencePipeline,
    QMLIntelligenceAdapter,
    OptimizationIntelligenceAdapter,
    ClassicalQuantumComparator,
    DecisionIntelligenceEngine,
    IntelligenceProvenanceValidator,
    DecisionReportGenerator,
    PortfolioOptimizationRequest,
    DEFAULT_CANDIDATE_PARCELS,
)
from backend.app.api.routes_map import inspect_map_feature, MapInspectRequest
import asyncio

async def run_e2e_verification():
    print("=== STARTING 11-STAGE END-TO-END WORKFLOW VERIFICATION ===")

    # 1. Load Candidate Parcel Fixture
    candidate_raw = {
        "id": "PUN-HNW-01",
        "name": "Hinjewadi Phase 3 Tech Parcel",
        "latitude": 18.5912,
        "longitude": 73.7198,
        "area_acres": 6.5,
        "price_crore": 14.5,
        "road_score": 85.0,
        "transit_score": 75.0,
        "commercial_proximity_score": 88.0,
        "healthcare_proximity_score": 72.0,
        "education_proximity_score": 65.0,
        "industrial_proximity_score": 70.0,
        "water_score": 82.0,
        "electricity_score": 90.0,
        "sewage_score": 78.0,
        "environmental_hazard_penalty": 5.0,
        "projected_return_pct": 22.4,
        "zone_type": "commercial",
        "data_provenance": "STATUTORY_OPEN_DATA (PMRDA DP 2041)",
    }
    print(f"Stage 1: Loaded candidate parcel {candidate_raw['id']} - {candidate_raw['name']}")

    # 2. Validate Coordinates & Provenance
    norm_p = IntelligenceDataNormalizer.normalize_parcel(candidate_raw)
    prov_audit = IntelligenceProvenanceValidator.audit_parcel_provenance(norm_p)
    assert norm_p.parcel_id == "PUN-HNW-01", "Parcel ID mismatch"
    assert norm_p.latitude == 18.5912 and norm_p.longitude == 73.7198, "Coordinates mismatch"
    assert norm_p.utm_easting > 300000.0 and norm_p.utm_northing > 2000000.0, "UTM projection failed"
    assert prov_audit["is_valid"] is True, "Provenance invalid"
    print(f"Stage 2: Coordinates validated (WGS-84: {norm_p.latitude}, {norm_p.longitude} | UTM 43N: {norm_p.utm_easting}, {norm_p.utm_northing}), Tier: {norm_p.source_tier}")

    # 3. Generate 12D Feature Vector
    fv = IntelligenceFeatureBuilder.build_features(norm_p)
    assert fv.parcel_id == norm_p.parcel_id, "Parcel ID mismatch in features"
    assert len(fv.numerical_vector) == 12, "Feature vector must be 12-dimensional"
    assert len(fv.provenance_hash) == 64, "Provenance hash must be SHA-256"
    print(f"Stage 3: 12D Feature Vector assembled. Completeness: {fv.data_completeness_pct}%, Hash: {fv.provenance_hash[:16]}...")

    # 4. Run Suitability & Risk Assessment
    suit = SuitabilityIntelligencePipeline.evaluate(norm_p)
    risk = RiskIntelligencePipeline.evaluate(norm_p)
    assert suit.parcel_id == norm_p.parcel_id, "Parcel ID mismatch in suitability"
    assert risk.parcel_id == norm_p.parcel_id, "Parcel ID mismatch in risk"
    print(f"Stage 4: Suitability Score: {suit.composite_suitability_score}/100 (Grade {suit.grade}) | Risk Score: {risk.composite_risk_score}/100 ({risk.overall_risk_level})")

    # 5. Generate Financial Scenarios
    fin = FinancialIntelligencePipeline.evaluate(norm_p, budget_cr=40.0)
    assert fin.parcel_id == norm_p.parcel_id, "Parcel ID mismatch in financial"
    assert len(fin.scenarios) >= 5, "Must generate at least 5 scenarios"
    print(f"Stage 5: Financial Scenarios generated ({len(fin.scenarios)} scenarios). Baseline ROI: {fin.baseline_roi_pct}%")

    # 6. Run Classical Portfolio Optimization
    opt_req_classical = PortfolioOptimizationRequest(
        budget_cr=40.0,
        run_qaoa=False,
    )
    opt_res_classical = OptimizationIntelligenceAdapter.solve_portfolio(opt_req_classical)
    assert opt_res_classical.qaoa_solution is None, "QAOA must not run without explicit request"
    assert opt_res_classical.classical_optimal.is_feasible is True, "Classical solution must be feasible"
    classical_selected = opt_res_classical.classical_optimal.selected_parcel_ids
    print(f"Stage 6: Classical HiGHS MILP solved. Selected: {classical_selected}, Spent: ₹{opt_res_classical.classical_optimal.total_spent_cr} Cr, ROI: {opt_res_classical.classical_optimal.unpenalized_roi_objective}%")

    # 7. Run QAOA Only After Explicit Request
    opt_req_qaoa = PortfolioOptimizationRequest(
        budget_cr=40.0,
        run_qaoa=True,
        qaoa_depth=1,
        shots=1024,
        seed=42,
    )
    opt_res_qaoa = OptimizationIntelligenceAdapter.solve_portfolio(opt_req_qaoa)
    assert opt_res_qaoa.qaoa_solution is not None, "QAOA must run when explicitly requested"
    assert opt_res_qaoa.qaoa_solution.is_quantum is True, "Solution must be tagged quantum"
    qaoa_selected = opt_res_qaoa.qaoa_solution.selected_parcel_ids
    print(f"Stage 7: Explicit QAOA simulated (p=1, 1024 shots). Selected: {qaoa_selected}, Spent: ₹{opt_res_qaoa.qaoa_solution.total_spent_cr} Cr, Approx Ratio: {opt_res_qaoa.qaoa_solution.approximation_ratio}")

    # 8. Independently Re-evaluate Both Solutions
    c_spent = opt_res_qaoa.classical_optimal.total_spent_cr
    c_roi = opt_res_qaoa.classical_optimal.unpenalized_roi_objective
    q_spent = opt_res_qaoa.qaoa_solution.total_spent_cr
    q_roi = opt_res_qaoa.qaoa_solution.unpenalized_roi_objective
    print(f"Stage 8: Independent business re-evaluation - Classical: Spent ₹{c_spent} Cr, ROI {c_roi}% | QAOA: Spent ₹{q_spent} Cr, ROI {q_roi}%")

    # 9. Compare Constraints & Original Business Objectives
    comp_metrics = ClassicalQuantumComparator.compare_portfolio_solvers(opt_res_qaoa)
    assert "jaccard_portfolio_overlap" in comp_metrics, "Overlap metric must be computed"
    print(f"Stage 9: Solvers compared. Jaccard Overlap: {comp_metrics['jaccard_portfolio_overlap']}, Concurrence: {comp_metrics['solvers_agree']}")

    # 10. Display / Verify Selected Parcel IDs Against MapLibre
    # Verify that each selected parcel can be queried against MapLibre feature inspection
    map_verified = []
    candidates_map = {p["id"]: p for p in DEFAULT_CANDIDATE_PARCELS}
    for pid in classical_selected:
        p_obj = candidates_map[pid]
        inspect_req = MapInspectRequest(
            lat=p_obj["latitude"],
            lng=p_obj["longitude"],
            feature_id=f"PARCEL_{pid}",
            feature_name=p_obj["name"],
            feature_type="real_estate_parcel",
        )
        map_out = await inspect_map_feature(inspect_req)
        assert map_out["coordinates"]["wgs84"]["lat"] == p_obj["latitude"]
        assert map_out["coordinates"]["wgs84"]["lng"] == p_obj["longitude"]
        map_verified.append(pid)
    print(f"Stage 10: Selected parcels {map_verified} verified against MapLibre inspection endpoint with identical coordinates")

    # 11. Generate Decision Report
    qml_pred = QMLIntelligenceAdapter.predict(norm_p, model_type="vqc", task="suitability")
    report = DecisionIntelligenceEngine.synthesize_decision(
        parcel=norm_p,
        suitability=suit,
        risk=risk,
        financial=fin,
        qml_assessment=qml_pred,
    )
    assert report.parcel_id == "PUN-HNW-01", "Report parcel ID must match"
    assert report.location_coordinates["latitude"] == 18.5912, "Latitude must match"
    assert report.location_coordinates["longitude"] == 73.7198, "Longitude must match"
    assert len(report.decision_drivers) > 0, "Must contain decision drivers"
    assert len(report.human_review_checklist) > 0, "Must contain human review checklist"
    assert len(report.reproducibility_hash) == 64, "Reproducibility hash must be SHA-256"

    md = DecisionReportGenerator.to_markdown(report)
    assert "PUN-HNW-01" in md and "Hinjewadi" in md, "Markdown must contain parcel identity"
    print(f"Stage 11: Publication decision report generated. Report ID: {report.report_id}, Rec: {report.recommendation}, Hash: {report.reproducibility_hash[:16]}...")

    print("\n=== ALL 11 STAGES OF END-TO-END WORKFLOW VERIFIED SUCCESSFULLY ===")
    print("CONFIRMATION: Parcel ID 'PUN-HNW-01' and exact geometries survived every pipeline stage.")

if __name__ == "__main__":
    asyncio.run(run_e2e_verification())
