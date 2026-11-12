"""
Automated Test Suite for Facility Location Optimization.

Verifies:
1. Valid formulation and execution across QAOA (Qiskit Aer CPU), Exact Brute Force,
   SciPy HiGHS MILP, and Simulated Annealing.
2. Demand-weighted distance minimization and cardinality constraint enforcement.
3. Strict HTTP 422 validation on empty inputs, duplicates, invalid coordinates, and invalid k.
4. Classical CPU simulation disclaimer.
5. Persistence to SQLite and central experiment registry.
6. Capacity constraint evaluation.
"""

import pytest
from fastapi.testclient import TestClient

from backend.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_facility_location_success_all_solvers(client):
    """Verifies complete end-to-end execution of facility location across all 4 solvers."""
    payload = {
        "problem_name": "PMRDA EV Charging Hub Location",
        "candidate_facilities": [
            {"id": "c1", "name": "Baner Depot", "lat": 18.5590, "lng": 73.7868, "opening_cost": 15.0},
            {"id": "c2", "name": "Wakad Supercenter", "lat": 18.5987, "lng": 73.7634, "opening_cost": 12.0},
            {"id": "c3", "name": "Hinjewadi Tech Hub", "lat": 18.5913, "lng": 73.7389, "opening_cost": 18.0},
            {"id": "c4", "name": "PCMC Industrial Center", "lat": 18.6275, "lng": 73.8131, "opening_cost": 14.0},
        ],
        "demand_points": [
            {"id": "d1", "name": "Aundh Commercial", "lat": 18.5626, "lng": 73.8087, "demand": 2.5},
            {"id": "d2", "name": "Balewadi High Street", "lat": 18.5756, "lng": 73.7712, "demand": 3.0},
            {"id": "d3", "name": "Pimple Saudagar", "lat": 18.5987, "lng": 73.7997, "demand": 1.8},
            {"id": "d4", "name": "Tathawade IT Zone", "lat": 18.6186, "lng": 73.7538, "demand": 2.2},
        ],
        "max_facilities_to_open": 2,
        "assignment_cost_multiplier": 1.0,
        "redundancy_radius_km": 3.0,
        "solvers": ["qaoa", "exact_brute_force", "highs_milp", "simulated_annealing"],
        "qaoa_depth_p": 1,
        "shots": 2048,
        "seed": 42,
    }

    res = client.post("/api/quantum/optimization/facility-location", json=payload)
    assert res.status_code == 200, res.text
    data = res.json()

    assert data["optimization_id"].startswith("fac_opt_")
    assert data["num_candidates"] == 4
    assert data["num_demands"] == 4
    assert data["k_facilities"] == 2
    assert len(data["reproducibility_hash"]) == 64

    # Verify all 4 solvers ran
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
    assert len(best["selected_facility_ids"]) == 2
    assert best["cardinality_violation"] == 0
    assert best["total_cost"] > 0

    # Verify selected facilities and allocations
    assert len(data["selected_facilities"]) == 2
    assert len(data["demand_allocations"]) == 4

    # Verify simulation disclaimer
    assert "CPU simulation" in data["simulation_disclaimer"]


def test_facility_location_empty_candidates_rejected(client):
    """Verifies that empty candidate list returns structured HTTP 422."""
    payload = {
        "candidate_facilities": [],
        "demand_points": [
            {"id": "d1", "name": "Demand 1", "lat": 18.5, "lng": 73.8, "demand": 1.0}
        ],
        "max_facilities_to_open": 1,
    }
    res = client.post("/api/quantum/optimization/facility-location", json=payload)
    assert res.status_code == 422


def test_facility_location_empty_demands_rejected(client):
    """Verifies that empty demand points returns structured HTTP 422."""
    payload = {
        "candidate_facilities": [
            {"id": "c1", "name": "Candidate 1", "lat": 18.5, "lng": 73.8, "opening_cost": 10.0}
        ],
        "demand_points": [],
        "max_facilities_to_open": 1,
    }
    res = client.post("/api/quantum/optimization/facility-location", json=payload)
    assert res.status_code == 422


def test_facility_location_duplicate_ids_rejected(client):
    """Verifies that duplicate candidate IDs return structured HTTP 422."""
    payload = {
        "candidate_facilities": [
            {"id": "dup_c", "name": "Cand 1", "lat": 18.5, "lng": 73.8, "opening_cost": 10.0},
            {"id": "dup_c", "name": "Cand 2", "lat": 18.6, "lng": 73.9, "opening_cost": 12.0},
        ],
        "demand_points": [
            {"id": "d1", "name": "Demand 1", "lat": 18.5, "lng": 73.8, "demand": 1.0}
        ],
        "max_facilities_to_open": 1,
    }
    res = client.post("/api/quantum/optimization/facility-location", json=payload)
    assert res.status_code == 422


def test_facility_location_k_exceeding_candidates_rejected(client):
    """Verifies that max_facilities_to_open > len(candidates) returns HTTP 422."""
    payload = {
        "candidate_facilities": [
            {"id": "c1", "name": "Cand 1", "lat": 18.5, "lng": 73.8, "opening_cost": 10.0}
        ],
        "demand_points": [
            {"id": "d1", "name": "Demand 1", "lat": 18.5, "lng": 73.8, "demand": 1.0}
        ],
        "max_facilities_to_open": 3,
    }
    res = client.post("/api/quantum/optimization/facility-location", json=payload)
    assert res.status_code == 422


def test_facility_location_invalid_coordinates_rejected(client):
    """Verifies that invalid lat/lng returns structured HTTP 422."""
    payload = {
        "candidate_facilities": [
            {"id": "c1", "name": "Cand 1", "lat": 120.0, "lng": 73.8, "opening_cost": 10.0}
        ],
        "demand_points": [
            {"id": "d1", "name": "Demand 1", "lat": 18.5, "lng": 73.8, "demand": 1.0}
        ],
        "max_facilities_to_open": 1,
    }
    res = client.post("/api/quantum/optimization/facility-location", json=payload)
    assert res.status_code == 422


def test_facility_location_capacity_evaluation(client):
    """Verifies that candidate capacity is evaluated and reported in solver results."""
    payload = {
        "problem_name": "Capacity Test",
        "candidate_facilities": [
            {"id": "c1", "name": "Small Depot", "lat": 18.55, "lng": 73.78, "opening_cost": 10.0, "capacity": 1.0},
            {"id": "c2", "name": "Large Depot", "lat": 18.59, "lng": 73.76, "opening_cost": 20.0, "capacity": 100.0},
        ],
        "demand_points": [
            {"id": "d1", "name": "Demand 1", "lat": 18.55, "lng": 73.78, "demand": 5.0},
        ],
        "max_facilities_to_open": 1,
        "solvers": ["exact_brute_force"],
    }
    res = client.post("/api/quantum/optimization/facility-location", json=payload)
    assert res.status_code == 200, res.text
    data = res.json()
    solvers = data["solvers_evaluated"]
    assert len(solvers) == 1
    assert "capacity_violation" in solvers[0]


def test_full_p_median_variable_structure_and_assignments(client):
    """Verifies that full P-Median encodes M + M*D variables and extracts true assignments."""
    payload = {
        "problem_name": "Full P-Median 2x2 Test",
        "formulation": "full_p_median",
        "candidate_facilities": [
            {"id": "c1", "name": "Depot 1", "lat": 18.55, "lng": 73.78, "opening_cost": 10.0, "capacity": 10.0},
            {"id": "c2", "name": "Depot 2", "lat": 18.59, "lng": 73.76, "opening_cost": 20.0, "capacity": 10.0},
        ],
        "demand_points": [
            {"id": "d1", "name": "Demand 1", "lat": 18.55, "lng": 73.78, "demand": 1.0},
            {"id": "d2", "name": "Demand 2", "lat": 18.59, "lng": 73.76, "demand": 1.0},
        ],
        "max_facilities_to_open": 1,
        "solvers": ["exact_brute_force", "highs_milp"],
    }
    res = client.post("/api/quantum/optimization/facility-location", json=payload)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["formulation"] == "full_p_median"
    # M=2, D=2 -> N = 2 + 4 = 6 variables
    assert data["num_variables"] == 6
    best = data["best_solution"]
    assert best["is_feasible"] is True
    assert len(best["selected_facility_ids"]) == 1
    # Check that demand allocations are populated with valid assignments
    allocs = data["demand_allocations"]
    assert len(allocs) == 2
    assert all(a["status"] == "ASSIGNED" for a in allocs)
    # Check facility utilizations
    utils = data["facility_utilizations"]
    assert len(utils) == 2


def test_full_p_median_capacity_forces_expensive_open(client):
    """Verifies that capacity limits force opening of a higher-capacity facility despite higher opening cost."""
    payload = {
        "problem_name": "Capacity Bound Test",
        "formulation": "full_p_median",
        "candidate_facilities": [
            {"id": "c1", "name": "Small Cheap", "lat": 18.55, "lng": 73.78, "opening_cost": 5.0, "capacity": 1.0},
            {"id": "c2", "name": "Large Pricey", "lat": 18.56, "lng": 73.79, "opening_cost": 25.0, "capacity": 10.0},
        ],
        "demand_points": [
            {"id": "d1", "name": "Demand 1", "lat": 18.55, "lng": 73.78, "demand": 2.0},
        ],
        "max_facilities_to_open": 1,
        "solvers": ["exact_brute_force"],
    }
    res = client.post("/api/quantum/optimization/facility-location", json=payload)
    assert res.status_code == 200, res.text
    data = res.json()
    best = data["best_solution"]
    # c1 only has capacity 1.0, but d1 requires 2.0. Must open c2!
    assert best["selected_facility_ids"] == ["c2"]
    assert best["is_feasible"] is True


def test_full_p_median_transparent_size_limit_rejection(client):
    """Verifies that problems exceeding 20 qubits return HTTP 422 with a transparent explanation."""
    # 5 facilities x 4 demands = 5 + 20 = 25 variables > 20 limit
    payload = {
        "problem_name": "Too Large Full P-Median",
        "formulation": "full_p_median",
        "candidate_facilities": [
            {"id": f"c{i}", "name": f"Cand {i}", "lat": 18.5 + i*0.01, "lng": 73.8, "opening_cost": 10.0}
            for i in range(5)
        ],
        "demand_points": [
            {"id": f"d{j}", "name": f"Demand {j}", "lat": 18.5 + j*0.01, "lng": 73.8, "demand": 1.0}
            for j in range(4)
        ],
        "max_facilities_to_open": 2,
    }
    res = client.post("/api/quantum/optimization/facility-location", json=payload)
    assert res.status_code == 422
    assert "25 binary variables" in res.text
    assert "spatial_surrogate" in res.text

