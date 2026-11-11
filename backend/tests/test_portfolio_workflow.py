"""
Integration Tests for Quantum Land Portfolio Optimization Workflow.
"""

import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.app.engines.quantum_core.portfolio_workflow import (
    CandidateParcelInput,
    IncompatibilityConstraintInput,
    LandPortfolioOptimizationRequest,
    QuantumLandPortfolioOptimizer,
)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def sample_portfolio_request():
    return {
        "candidate_parcels": [
            {"id": "P1", "name": "Hinjawadi IT Park Block A", "cost_crore": 12.0, "expected_return_crore": 16.5, "zone_type": "Commercial IT"},
            {"id": "P2", "name": "Kharadi Tech Corridor", "cost_crore": 15.0, "expected_return_crore": 21.0, "zone_type": "Commercial IT"},
            {"id": "P3", "name": "Baner High Street Plot", "cost_crore": 10.0, "expected_return_crore": 13.0, "zone_type": "Mixed-Use"},
            {"id": "P4", "name": "Wakad Commercial Gateway", "cost_crore": 8.0, "expected_return_crore": 11.2, "zone_type": "Commercial"},
            {"id": "P5", "name": "Hadapsar Logistic Hub", "cost_crore": 14.0, "expected_return_crore": 18.0, "zone_type": "Industrial Logistics"},
        ],
        "budget_crore": 35.0,
        "incompatibilities": [
            {"parcel_a": "P1", "parcel_b": "P4", "reason": "Geographic proximity competition"}
        ],
        "qaoa_depth_p": 1,
        "qaoa_shots": 1024,
        "optimizer_name": "COBYLA",
        "include_classical": True,
        "seed": 42,
    }


def test_quantum_portfolio_workflow_direct(sample_portfolio_request):
    req = LandPortfolioOptimizationRequest(**sample_portfolio_request)
    res = QuantumLandPortfolioOptimizer.execute_workflow(req)

    assert res.workflow_id.startswith("QPORT-")
    assert len(res.reproducibility_hash) == 64
    assert res.input_summary["parcels_evaluated"] == 5
    assert res.input_summary["budget_crore"] == 35.0

    # QAOA Solution assertions
    sol = res.qaoa_solution
    assert sol.total_cost_crore <= 35.0 + 1e-6
    assert sol.is_budget_feasible is True
    # Ensure incompatibility constraint is respected (P1 and P4 cannot both be selected)
    p1_selected = any(p.id == "P1" for p in sol.selected_parcels)
    p4_selected = any(p.id == "P4" for p in sol.selected_parcels)
    assert not (p1_selected and p4_selected), "P1 and P4 were both selected despite incompatibility"
    assert sol.is_incompatibility_feasible is True

    # Classical baselines
    assert len(res.classical_comparisons) >= 2
    exact_sol = next((c for c in res.classical_comparisons if c.solver_type == "EXACT"), None)
    assert exact_sol is not None
    assert exact_sol.total_cost_crore <= 35.0

    # Validation
    assert res.validation_report["energy_equivalence_valid"] is True


def test_quantum_portfolio_api_endpoints(client, sample_portfolio_request):
    # Test Quantum Core router
    r_core = client.post("/api/quantum-core/portfolio/optimize", json=sample_portfolio_request)
    assert r_core.status_code == 200
    data_core = r_core.json()
    assert "workflow_id" in data_core
    assert len(data_core["classical_comparisons"]) >= 2

    # Test Quantum router
    r_q = client.post("/api/quantum/portfolio/optimize", json=sample_portfolio_request)
    assert r_q.status_code == 200
    data_q = r_q.json()
    assert "workflow_id" in data_q

