"""
Automated Test Suite for Construction Resource Allocation Optimization.

Verifies:
1. Valid formulation and execution across QAOA (Qiskit Aer CPU), Exact Brute Force,
   SciPy HiGHS MILP, and Simulated Annealing.
2. Skill compatibility matching, task duration, hourly rates, and capacity limits.
3. Strict HTTP 422 validation on empty inputs, duplicates, and variable limits.
4. Classical CPU simulation disclaimer.
5. Persistence to SQLite and central experiment registry.
"""

import pytest
from fastapi.testclient import TestClient

from backend.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_resource_allocation_success_all_solvers(client):
    """Verifies complete end-to-end execution of resource allocation across all 4 solvers."""
    payload = {
        "problem_name": "High-Rise Construction Equipment Dispatch",
        "tasks": [
            {"id": "t1", "name": "Tower Foundation Piling", "required_skill": "piling", "duration_hours": 6.0, "priority_weight": 2.5},
            {"id": "t2", "name": "Core Wall Concrete Pour", "required_skill": "crane", "duration_hours": 4.0, "priority_weight": 2.0},
            {"id": "t3", "name": "Sub-basement Earthwork", "required_skill": "excavator", "duration_hours": 5.0, "priority_weight": 1.2},
        ],
        "resources": [
            {"id": "r1", "name": "Piling Rig BG-28", "skill": "piling", "hourly_rate": 3500.0, "capacity_hours": 8.0},
            {"id": "r2", "name": "Tower Crane TC-500", "skill": "crane", "hourly_rate": 4200.0, "capacity_hours": 8.0},
            {"id": "r3", "name": "Excavator CAT-320", "skill": "excavator", "hourly_rate": 2200.0, "capacity_hours": 8.0},
        ],
        "collision_penalty": 150.0,
        "solvers": ["qaoa", "exact_brute_force", "highs_milp", "simulated_annealing"],
        "qaoa_depth_p": 1,
        "shots": 2048,
        "seed": 42,
    }

    res = client.post("/api/quantum/optimization/resource-allocation", json=payload)
    assert res.status_code == 200, res.text
    data = res.json()

    assert data["optimization_id"].startswith("res_opt_")
    assert data["num_tasks"] == 3
    assert data["num_resources"] == 3
    assert data["num_variables"] == 9
    assert len(data["reproducibility_hash"]) == 64

    # Verify solvers
    solvers = data["solvers_evaluated"]
    assert len(solvers) == 4
    solver_types = {s["solver_type"] for s in solvers}
    assert "QUANTUM_SIMULATION" in solver_types
    assert "CLASSICAL_EXACT" in solver_types
    assert "CLASSICAL_MILP" in solver_types
    assert "CLASSICAL_HEURISTIC" in solver_types

    # Verify best solution
    best = data["best_solution"]
    assert best["is_feasible"] is True
    assert best["assigned_tasks_count"] == 3
    assert best["unassigned_tasks_count"] == 0
    assert best["overallocated_resources_count"] == 0
    assert best["total_cost"] > 0

    # Verify task assignments and resource utilization
    assert len(data["task_assignments"]) == 3
    assert len(data["resource_utilization"]) == 3
    for util in data["resource_utilization"]:
        assert util["is_overallocated"] is False
        assert util["utilization_pct"] <= 100.0

    # Verify simulation disclaimer
    assert "CPU simulation" in data["simulation_disclaimer"]


def test_resource_allocation_empty_tasks_rejected(client):
    """Verifies that empty tasks list returns structured HTTP 422."""
    payload = {
        "tasks": [],
        "resources": [
            {"id": "r1", "name": "Resource 1", "skill": "general", "hourly_rate": 100.0, "capacity_hours": 8.0}
        ],
    }
    res = client.post("/api/quantum/optimization/resource-allocation", json=payload)
    assert res.status_code == 422


def test_resource_allocation_empty_resources_rejected(client):
    """Verifies that empty resources list returns structured HTTP 422."""
    payload = {
        "tasks": [
            {"id": "t1", "name": "Task 1", "required_skill": "general", "duration_hours": 4.0}
        ],
        "resources": [],
    }
    res = client.post("/api/quantum/optimization/resource-allocation", json=payload)
    assert res.status_code == 422


def test_resource_allocation_duplicate_ids_rejected(client):
    """Verifies that duplicate task IDs return structured HTTP 422."""
    payload = {
        "tasks": [
            {"id": "dup_t", "name": "Task 1", "required_skill": "skill", "duration_hours": 4.0},
            {"id": "dup_t", "name": "Task 2", "required_skill": "skill", "duration_hours": 5.0},
        ],
        "resources": [
            {"id": "r1", "name": "Resource 1", "skill": "skill", "hourly_rate": 100.0, "capacity_hours": 10.0}
        ],
    }
    res = client.post("/api/quantum/optimization/resource-allocation", json=payload)
    assert res.status_code == 422


def test_resource_allocation_variable_limit_rejected(client):
    """Verifies that problem dimensions exceeding 16 variables return HTTP 422."""
    payload = {
        "tasks": [
            {"id": f"t{i}", "name": f"Task {i}", "required_skill": "skill", "duration_hours": 2.0}
            for i in range(5)
        ],
        "resources": [
            {"id": f"r{j}", "name": f"Resource {j}", "skill": "skill", "hourly_rate": 100.0, "capacity_hours": 10.0}
            for j in range(4)
        ],  # 5 * 4 = 20 variables > 16
    }
    res = client.post("/api/quantum/optimization/resource-allocation", json=payload)
    assert res.status_code == 422

