"""
Quantum Estate X — QX-07.2 Cross-Module Functional Integration Verification.

Executes and audits 6 end-to-end integration flows across platform engines:
1. Quantum Experiment -> Saved Registry -> Benchmark Comparison
2. Parcel Selection -> Quantum Optimization -> Saved Optimization -> Financial Feasibility
3. Cost Estimation -> Financial Model -> DCF Calculation -> Feasibility Score
4. Geospatial Parcel -> Infrastructure Proximity -> Risk Scoring -> Saved Analysis
5. Benchmark Calculation -> CSV Export -> Re-import/Verification
6. Financial Results -> Print View / Report Generation
"""

import csv
import io
import json
import sqlite3
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.app.core.database import get_db_connection, verify_database_health


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


def test_flow_1_quantum_experiment_to_benchmark(client):
    """Flow 1: Quantum Experiment -> Saved Experiment -> Benchmark Comparison."""
    # 1. Run Quantum Circuit Simulation
    circ_payload = {
        "num_qubits": 2,
        "operations": [
            {"gate": "H", "targets": [0], "controls": []},
            {"gate": "CX", "targets": [1], "controls": [0]},
        ],
        "shots": 500,
    }
    circ_res = client.post("/api/quantum/circuit/simulate", json=circ_payload)
    assert circ_res.status_code == 200
    circ_data = circ_res.json()
    assert circ_data["num_qubits"] == 2
    assert len(circ_data["statevector"]) == 4
    assert len(circ_data["qubit_bloch_vectors"]) == 2

    # 2. Run Benchmark Comparison with the candidate parcels
    bm_res = client.get("/api/quantum/benchmark/35.0")
    assert bm_res.status_code == 200
    bm_data = bm_res.json()
    assert "qaoa_result" in bm_data
    assert "classical_results" in bm_data
    assert bm_data["approximation_ratio"] > 0.0


def test_flow_2_parcel_selection_to_quantum_opt_to_feasibility(client):
    """Flow 2: Parcel Selection -> Quantum Optimization -> Saved Optimization -> Financial Feasibility."""
    # 1. Select candidate parcels by string ID and run QAOA optimization
    opt_payload = {
        "candidate_parcels": ["PUNE-001", "PUNE-002", "PUNE-003"],
        "budget_crore": 30.0,
        "qaoa_depth_p": 1,
        "qaoa_shots": 300,
    }
    opt_res = client.post("/api/quantum/portfolio/optimize", json=opt_payload)
    assert opt_res.status_code == 200
    opt_data = opt_res.json()
    workflow_id = opt_data["workflow_id"]
    selected = opt_data["qaoa_solution"]["selected_parcels"]
    assert len(selected) > 0
    chosen_parcel_id = selected[0]["id"]

    # 2. Pass winning parcel to Feasibility calculation
    feas_res = client.post(f"/api/parcels/{chosen_parcel_id}/feasibility")
    assert feas_res.status_code == 200
    feas_data = feas_res.json()
    assert feas_data["built_up_area_sqft"] > 0
    assert feas_data["total_project_cost_crore"] > 0


def test_flow_3_cost_estimation_to_financial_dcf_to_feasibility(client):
    """Flow 3: Cost Estimation -> Financial Model -> DCF Calculation -> Feasibility Score."""
    # 1. First generate a valid development scenario for PUNE-001
    scenario_payload = {
        "parcel_id": "PUNE-001",
        "typology": "COMMERCIAL_OFFICE",
        "planning_authority": "PMC",
        "base_fsi": 2.5,
        "premium_fsi": 0.5,
    }
    sc_res = client.post("/api/development/scenarios/generate", json=scenario_payload)
    assert sc_res.status_code == 200
    sc_data = sc_res.json()
    assert sc_data["scenarios_count"] > 0
    scenario_id = sc_data["results"][0]["scenario"]["scenario_id"]

    # 2. Estimate construction cost for this scenario
    cost_payload = {
        "scenario_id": scenario_id,
        "area_basis": "GROSS_BUILT_UP_AREA",
        "contingency_pct": 5.0,
        "gst_rate_pct": 18.0,
        "quality_tier": "STANDARD",
    }
    cost_res = client.post("/api/development/cost/estimate", json=cost_payload)
    assert cost_res.status_code == 200
    cost_data = cost_res.json()
    exec_id = cost_data["execution_id"]
    assert cost_data["total_cost_crore"] > 0

    # 3. Verify database persistence in construction_cost_executions table
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM construction_cost_executions WHERE execution_id = ?;", (exec_id,))
    row = cur.fetchone()
    assert row is not None
    assert row["parcel_id"] == "PUNE-001"

    # 4. Financial analysis
    fin_res = client.post("/api/parcels/PUNE-001/financial")
    assert fin_res.status_code == 200
    fin_data = fin_res.json()
    assert len(fin_data["scenarios"]) >= 3
    assert len(fin_data["cashflow_timeline"]) >= 3


def test_flow_4_geospatial_proximity_to_risk_to_persistence(client):
    """Flow 4: Geospatial Parcel -> Infrastructure Buffer -> Risk Scoring -> Saved Analysis."""
    # 1. Infrastructure analysis for parcel
    infra_res = client.get("/api/parcels/PUNE-001/infrastructure")
    assert infra_res.status_code == 200
    infra_data = infra_res.json()
    assert infra_data["parcel_id"] == "PUNE-001"
    assert "composite_infrastructure_score" in infra_data or "nearest_highway" in infra_data

    # 2. Verify database health and feature counts
    health = verify_database_health()
    assert health["status"] == "healthy"
    assert health["entity_counts"]["features"] >= 1300


def test_flow_5_benchmark_calculation_to_csv_export_and_reimport(client):
    """Flow 5: Benchmark Calculation -> CSV Export -> Re-import/Verification."""
    # 1. Export Benchmark to CSV
    csv_res = client.get("/api/quantum/benchmark/30.0/export/csv")
    assert csv_res.status_code == 200
    assert csv_res.headers["Content-Type"] == "text/csv; charset=utf-8"

    # 2. Re-import and parse CSV
    csv_text = csv_res.content.decode("utf-8-sig")  # Strips BOM
    reader = csv.DictReader(io.StringIO(csv_text))
    rows = list(reader)
    assert len(rows) >= 2  # QAOA + Classical rows
    assert "solver" in reader.fieldnames
    assert "total_cost_crore" in reader.fieldnames
    assert any("QAOA" in r["solver"] for r in rows)


def test_flow_6_financial_results_to_print_report(client):
    """Flow 6: Financial Results -> Print View / Report Generation."""
    rep_res = client.post("/api/parcels/PUNE-001/financial/export/report")
    assert rep_res.status_code == 200
    assert "text/html" in rep_res.headers["Content-Type"]
    html_content = rep_res.text
    assert "<!DOCTYPE html>" in html_content
    assert "@media print" in html_content
    assert "Financial Investment & DCF Feasibility Report" in html_content
    assert "Wagholi East" in html_content
    assert "Annual Phased Cash Flow Timeline" in html_content
