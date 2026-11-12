"""
Automated Test Suite for Solver Comparison, Experiment Ledger, and Persistence.

Verifies:
1. POST /api/quantum/optimization/solver-comparison across facility_location and resource_allocation.
2. 4-way solver benchmark metrics (QAOA vs Exact Classical vs SciPy HiGHS MILP vs Simulated Annealing).
3. GET /api/quantum/optimization/experiments lists historical runs.
4. GET /api/quantum/optimization/experiments/{id} retrieves specific experiment details.
5. Export endpoints (.../export/json and .../export/csv) generate compliant files.
"""

import pytest
from fastapi.testclient import TestClient

from backend.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_solver_comparison_facility_location(client):
    """Verifies 4-way solver comparison on facility location scenario."""
    payload = {
        "problem_type": "facility_location",
        "parameters": {
            "max_facilities_to_open": 2,
        },
        "qaoa_depth_p": 1,
        "shots": 2048,
        "seed": 42,
    }
    res = client.post("/api/quantum/optimization/solver-comparison", json=payload)
    assert res.status_code == 200, res.text
    data = res.json()

    assert data["optimization_id"].startswith("fac_opt_")
    assert len(data["solvers_evaluated"]) >= 3
    assert data["best_solver"] is not None
    assert data["best_solution"]["is_feasible"] is True


def test_solver_comparison_resource_allocation(client):
    """Verifies 4-way solver comparison on construction resource allocation scenario."""
    payload = {
        "problem_type": "resource_allocation",
        "parameters": {},
        "qaoa_depth_p": 1,
        "shots": 2048,
        "seed": 42,
    }
    res = client.post("/api/quantum/optimization/solver-comparison", json=payload)
    assert res.status_code == 200, res.text
    data = res.json()

    assert data["optimization_id"].startswith("res_opt_")
    assert len(data["solvers_evaluated"]) >= 3
    assert data["best_solver"] is not None
    assert data["best_solution"]["is_feasible"] is True


def test_experiment_persistence_and_retrieval(client):
    """Verifies that experiments can be listed and retrieved by ID."""
    # Run an optimization
    payload = {
        "problem_type": "facility_location",
        "parameters": {"max_facilities_to_open": 2},
    }
    res_run = client.post("/api/quantum/optimization/solver-comparison", json=payload)
    assert res_run.status_code == 200
    exp_id = res_run.json()["optimization_id"]

    # List experiments
    res_list = client.get("/api/quantum/optimization/experiments")
    assert res_list.status_code == 200
    experiments = res_list.json()
    assert isinstance(experiments, list)
    assert any(e["experiment_id"] == exp_id for e in experiments)

    # Get specific experiment
    res_get = client.get(f"/api/quantum/optimization/experiments/{exp_id}")
    assert res_get.status_code == 200
    exp_detail = res_get.json()
    assert exp_detail["experiment_id"] == exp_id
    assert "solvers_evaluated" in exp_detail


def test_experiment_exports(client):
    """Verifies JSON and CSV export endpoints."""
    # Run an optimization to have an experiment
    payload = {
        "problem_type": "resource_allocation",
        "parameters": {},
    }
    res_run = client.post("/api/quantum/optimization/solver-comparison", json=payload)
    assert res_run.status_code == 200
    exp_id = res_run.json()["optimization_id"]

    # Export JSON
    res_json = client.get(f"/api/quantum/optimization/experiments/{exp_id}/export/json")
    assert res_json.status_code == 200
    assert res_json.headers["content-type"].startswith("application/json")
    json_data = res_json.json()
    assert json_data["experiment_id"] == exp_id

    # Export CSV
    res_csv = client.get(f"/api/quantum/optimization/experiments/{exp_id}/export/csv")
    assert res_csv.status_code == 200
    assert "text/csv" in res_csv.headers["content-type"]
    csv_content = res_csv.text
    assert "experiment_id" in csv_content
    assert exp_id in csv_content

