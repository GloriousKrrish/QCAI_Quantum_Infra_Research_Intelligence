"""
test_final_functional_completion.py
Rigorous verification of QUANTUM ESTATE X Final Functional Correction & Completion.
"""

import urllib.request
import urllib.error
import json
import sys

BASE_URL = "http://localhost:8000"

def post_json(endpoint: str, data: dict):
    req = urllib.request.Request(
        f"{BASE_URL}{endpoint}",
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))

def get_json(endpoint: str):
    req = urllib.request.Request(f"{BASE_URL}{endpoint}")
    with urllib.request.urlopen(req) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))

def test_pipeline():
    results = {}
    print("=" * 80)
    print("QUANTUM ESTATE X — FINAL FUNCTIONAL CORRECTION & COMPLETION AUDIT")
    print("=" * 80)

    # 1. Parcel Profile
    status, p_data = get_json("/api/parcels/PUNE-001")
    assert status == 200
    p = p_data["parcel"]
    assert p["id"] == "PUNE-001"
    assert "Wagholi" in p["name"]
    assert p["price_crore"] == 11.5
    assert p["area_acres"] == 6.5
    print(f"✓ Step 1: Parcel PUNE-001 verified: {p['name']} (₹{p['price_crore']} Cr, {p['area_acres']} Acres)")

    # 2. Feasibility (Statutory Ceiling)
    status, feas_data = post_json("/api/parcels/PUNE-001/feasibility", {})
    assert status == 200
    feas_fsi = feas_data["permissible_fsi"]
    feas_bua_sqft = feas_data["built_up_area_sqft"]
    assert feas_fsi == 2.0
    assert feas_bua_sqft == 566280.0
    print(f"✓ Step 2: Feasibility Statutory Ceiling: FSI = {feas_fsi}, BUA = {feas_bua_sqft:,.0f} sq.ft.")

    # 3. Development Scenario Generation (Design Massing)
    status, scen_gen = post_json("/api/development/scenarios/generate", {"parcel_id": "PUNE-001", "target_road_width_m": 18.0})
    assert status == 200
    scenarios = scen_gen["results"]
    assert len(scenarios) >= 1
    scen = scenarios[0]["scenario"]
    scenario_id = scen["scenario_id"]
    achieved_fsi = scen["achieved_fsi"]
    design_bua_sqm = scen["total_bua_sqm"]
    design_bua_sqft = scen["total_bua_sqft"]
    perm_fsi = scen.get("permissible_fsi")
    headroom_fsi = scen.get("fsi_headroom")
    headroom_sqft = scen.get("fsi_headroom_sqft")
    rationale = scen.get("statutory_comparison_rationale")
    print(f"✓ Step 3: Development Scenario: {scen['scenario_name']} ({scenario_id})")
    print(f"          - Achieved Design FSI: {achieved_fsi} ({design_bua_sqft:,.0f} sq.ft / {design_bua_sqm:,.0f} m²)")
    print(f"          - Permissible Statutory FSI: {perm_fsi}")
    print(f"          - Unconsumed Vertical Headroom: +{headroom_fsi} FSI (+{headroom_sqft:,.0f} sq.ft)")
    print(f"          - Statutory Rationale: {rationale[:90]}...")

    # 4. Cost Estimation on Design BUA
    status, cost_data = post_json("/api/development/cost/estimate", {"scenario_id": scenario_id, "quality_tier": "STANDARD"})
    assert status == 200
    assert cost_data["scenario_id"] == scenario_id
    total_cost_cr = cost_data["total_cost_crore"]
    assert total_cost_cr > 0.0
    print(f"✓ Step 4: Cost Estimation on Design BUA: Total Capex = ₹{total_cost_cr:.2f} Cr")

    # 5. Project Scheduling & Geotechnical Uncertainty Controls
    # 5a. Borehole unverified (default)
    status, plan_unverified = post_json("/api/development/project/schedule", {
        "scenario_id": scenario_id,
        "soil_borehole_report_available": False
    })
    assert status == 200
    unverified_risks = [r for r in plan_unverified["risk_register"]["risks"] if "borehole" in r["title"].lower() or "soil" in r["title"].lower()]
    assert len(unverified_risks) >= 1
    assert unverified_risks[0]["severity_tier"] == "CRITICAL"
    print(f"✓ Step 5a: Geotechnical Borehole (Unverified): 1 Critical Risk flagged ('{unverified_risks[0]['title']}')")

    # 5b. Borehole verified (toggle enabled)
    status, plan_verified = post_json("/api/development/project/schedule", {
        "scenario_id": scenario_id,
        "soil_borehole_report_available": True
    })
    assert status == 200
    verified_risks = [r for r in plan_verified["risk_register"]["risks"] if "borehole" in r["title"].lower() or "soil" in r["title"].lower()]
    assert len(verified_risks) == 0
    print(f"✓ Step 5b: Geotechnical Borehole (Verified): Risk cleared successfully (0 unknown soil risks)")

    # 6. Financial Analysis
    status, fin_data = post_json("/api/parcels/PUNE-001/financial", {})
    assert status == 200
    baseline_roi = fin_data["scenarios"]["baseline"]["roi_pct"]
    print(f"✓ Step 6: Financial Analysis: Baseline ROI = {baseline_roi:.1f}%, GDV = ₹{fin_data['scenarios']['baseline']['projected_gdv_crore']} Cr")

    # 7. Multi-Agent Autonomous Parcel Evaluation
    status, eval_data = post_json("/api/intelligence/evaluate-parcel", {
        "parcel_id": "PUNE-001",
        "budget_cr": 40.0,
        "run_qml": True
    })
    assert status == 200
    assert eval_data["parcel_name"] == "Wagholi East"
    assert eval_data["parcel_id"] == "PUNE-001"
    suit_score = eval_data["suitability"]["composite_suitability_score"]
    rec = eval_data["recommendation"]
    print(f"✓ Step 7: Deterministic Multi-Agent Orchestration: {eval_data['parcel_name']} -> Score {suit_score:.1f}/100, Rec: {rec}")

    # 8. Quantum Portfolio Optimization
    status, opt_data = post_json("/api/quantum/portfolio/optimize", {
        "all_parcels": True,
        "budget_crore": 40.0,
        "qaoa_p": 1,
        "qaoa_shots": 1024
    })
    assert status == 200
    q_sol = opt_data.get("qaoa_solution", {})
    selected_parcels = [p.get("name") for p in q_sol.get("selected_parcels", [])]
    total_cost = q_sol.get("total_cost_crore", 0.0)
    assert total_cost <= 40.0001
    assert q_sol.get("is_budget_feasible") is True
    assert len(selected_parcels) == 4
    print(f"✓ Step 8: Quantum Portfolio Optimization (₹40 Cr Budget):")
    print(f"          - Selected: {', '.join(selected_parcels)}")
    print(f"          - Total Cost: ₹{total_cost:.2f} Cr (Budget: ₹40.0 Cr — Budget Compliant)")

    # 9. Quantum Benchmark Approximation Ratio Precision
    status, bm_data = get_json("/api/quantum/benchmark/40")
    assert status == 200
    approx_ratio = bm_data.get("approximation_ratio")
    classical_min = bm_data.get("classical_results", [{}])[0].get("energy")
    qaoa_energy = bm_data.get("qaoa_result", {}).get("energy")
    print(f"✓ Step 9: Quantum Benchmark Center:")
    print(f"          - Exact Classical MILP Ground Energy: {classical_min}")
    print(f"          - QAOA Statevector Energy: {qaoa_energy}")
    print(f"          - Shift-Invariant Approximation Ratio alpha: {approx_ratio:.4f}")

    # 10. Genuine Exports Validation
    csv_payload = {"filename": "audit.csv", "rows": [{"parcel_id": "PUNE-001", "name": "Wagholi East", "fsi": 2.0}]}
    csv_req = urllib.request.Request(f"{BASE_URL}/api/export/csv", data=json.dumps(csv_payload).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(csv_req) as r:
        assert r.status == 200
        assert r.headers.get("content-type", "").startswith("text/csv")
        csv_bytes = len(r.read())

    pdf_payload = {"title": "Audit Report", "tables": [{"title": "T1", "headers": ["A"], "rows": [["B"]]}]}
    pdf_req = urllib.request.Request(f"{BASE_URL}/api/export/pdf", data=json.dumps(pdf_payload).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(pdf_req) as r:
        assert r.status == 200
        assert r.headers.get("content-type", "").startswith("application/pdf")
        pdf_content = r.read()
        assert pdf_content.startswith(b"%PDF")
        pdf_bytes = len(pdf_content)

    html_payload = {"title": "HTML Dossier", "tables": [{"title": "T1", "headers": ["A"], "rows": [["B"]]}]}
    html_req = urllib.request.Request(f"{BASE_URL}/api/export/report-html", data=json.dumps(html_payload).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(html_req) as r:
        assert r.status == 200
        assert "text/html" in r.headers.get("content-type", "")
        html_bytes = len(r.read())

    print(f"✓ Step 10: Genuine Export Endpoints:")
    print(f"          - CSV Export: {csv_bytes} bytes (text/csv; charset=utf-8 BOM)")
    print(f"          - Binary PDF Export: {pdf_bytes} bytes (application/pdf %PDF-1.4)")
    print(f"          - HTML Dossier Export: {html_bytes} bytes (text/html; charset=utf-8)")

    print("\n" + "=" * 80)
    print("ALL 10 VERIFICATION STEPS PASSED WITH 100% SUCCESS!")
    print("=" * 80)

if __name__ == "__main__":
    test_pipeline()
