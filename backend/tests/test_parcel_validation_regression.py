"""
Regression and validation tests for Quantum Land Portfolio Optimization input contracts.
Covers string parcel identifiers, structured objects, empty parcel fallback,
invalid IDs, boundary budget conditions, and FastAPI HTTP responses.
"""

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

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


def test_valid_parcel_strings_normalization():
    """Verify string parcel identifiers are correctly resolved from canonical registry."""
    req = LandPortfolioOptimizationRequest(
        candidate_parcels=["PUNE-001", "PUNE-002", "PUNE-003"],
        budget_crore=35.0,
        qaoa_depth_p=1,
        qaoa_shots=200,
    )
    assert len(req.candidate_parcels) == 3
    assert req.candidate_parcels[0].id == "PUNE-001"
    assert req.candidate_parcels[0].cost_crore > 0
    assert req.candidate_parcels[0].expected_return_crore > 0
    assert req.candidate_parcels[0].area_acres > 0

    # Execute workflow to ensure Aer simulation runs
    res = QuantumLandPortfolioOptimizer.execute_workflow(req)
    assert res.workflow_id.startswith("QPORT-")
    assert res.input_summary["parcels_evaluated"] == 3
    assert isinstance(res.qaoa_solution.is_budget_feasible, bool)


def test_valid_parcel_dictionaries():
    """Verify structured parcel dictionaries are accepted and validated."""
    custom_parcels = [
        {"id": "P1", "name": "Bavdhan Hills", "cost_crore": 12.0, "expected_return_crore": 16.5},
        {"id": "P2", "name": "Balewadi High St", "cost_crore": 14.0, "expected_return_crore": 19.0},
    ]
    req = LandPortfolioOptimizationRequest(
        candidate_parcels=custom_parcels,
        budget_crore=20.0,
        qaoa_depth_p=1,
        qaoa_shots=200,
    )
    assert len(req.candidate_parcels) == 2
    assert req.candidate_parcels[0].id == "P1"
    assert req.candidate_parcels[1].id == "P2"

    res = QuantumLandPortfolioOptimizer.execute_workflow(req)
    assert res.input_summary["parcels_evaluated"] == 2


def test_empty_candidate_parcels_rejected():
    """Verify empty candidate parcels list is rejected with clear error when all_parcels is False."""
    with pytest.raises(ValidationError) as exc_info:
        LandPortfolioOptimizationRequest(
            candidate_parcels=[],
            budget_crore=40.0,
            qaoa_depth_p=1,
            qaoa_shots=100,
        )
    assert "Candidate parcel list is empty" in str(exc_info.value)


def test_missing_candidate_parcels_rejected():
    """Verify omitted candidate parcels is rejected with clear error when all_parcels is False."""
    with pytest.raises(ValidationError) as exc_info:
        LandPortfolioOptimizationRequest(
            candidate_parcels=None,
            budget_crore=40.0,
            qaoa_depth_p=1,
            qaoa_shots=100,
        )
    assert "Missing parcel selection" in str(exc_info.value)


def test_explicit_all_parcels_flag():
    """Verify intentional all_parcels=True explicitly selects all canonical registered parcels."""
    req = LandPortfolioOptimizationRequest(
        all_parcels=True,
        budget_crore=40.0,
        qaoa_depth_p=1,
        qaoa_shots=100,
    )
    assert len(req.candidate_parcels) >= 8
    assert any(p.id == "PUNE-001" for p in req.candidate_parcels)


def test_duplicate_parcel_ids_rejected():
    """Verify duplicate parcel IDs are explicitly rejected with diagnostic message."""
    with pytest.raises(ValidationError) as exc_info:
        LandPortfolioOptimizationRequest(
            candidate_parcels=["PUNE-001", "PUNE-001", "PUNE-002"],
            budget_crore=35.0,
        )
    err_str = str(exc_info.value)
    assert "Duplicate parcel identifier 'PUNE-001' detected" in err_str


def test_invalid_parcel_id_rejected():
    """Verify invalid parcel identifier raises clear validation error."""
    with pytest.raises(ValidationError) as exc_info:
        LandPortfolioOptimizationRequest(
            candidate_parcels=["PUNE-001", "NON_EXISTENT_PARCEL_999"],
            budget_crore=30.0,
        )
    err_str = str(exc_info.value)
    assert "Unknown parcel identifier 'NON_EXISTENT_PARCEL_999'" in err_str


def test_insufficient_candidate_parcels_rejected():
    """Verify single parcel selection is rejected with at least 2 required."""
    with pytest.raises(ValidationError) as exc_info:
        LandPortfolioOptimizationRequest(
            candidate_parcels=["PUNE-001"],
            budget_crore=30.0,
        )
    assert "requires at least 2 candidate parcels" in str(exc_info.value)


def test_negative_and_zero_budget_rejected():
    """Verify budget must be strictly greater than 0."""
    with pytest.raises(ValidationError):
        LandPortfolioOptimizationRequest(
            candidate_parcels=["PUNE-001", "PUNE-002"],
            budget_crore=-10.0,
        )

    with pytest.raises(ValidationError):
        LandPortfolioOptimizationRequest(
            candidate_parcels=["PUNE-001", "PUNE-002"],
            budget_crore=0.0,
        )


def test_excessive_budget_rejected():
    """Verify excessively large budget above ceiling is rejected."""
    with pytest.raises(ValidationError):
        LandPortfolioOptimizationRequest(
            candidate_parcels=["PUNE-001", "PUNE-002"],
            budget_crore=999999.0,
        )


def test_api_optimize_portfolio_with_strings(client):
    """Test API endpoint accepts string parcel IDs via HTTP POST."""
    payload = {
        "candidate_parcels": ["PUNE-001", "PUNE-002", "PUNE-003"],
        "budget_crore": 30.0,
        "qaoa_depth_p": 1,
        "qaoa_shots": 200,
    }
    response = client.post("/api/quantum/portfolio/optimize", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "workflow_id" in data
    assert data["input_summary"]["parcels_evaluated"] == 3


def test_api_optimize_portfolio_empty_parcels_returns_422(client):
    """Test API endpoint returns 422 for empty candidate parcels without all_parcels flag."""
    payload = {
        "candidate_parcels": [],
        "budget_crore": 50.0,
        "qaoa_depth_p": 1,
        "qaoa_shots": 100,
    }
    response = client.post("/api/quantum/portfolio/optimize", json=payload)
    assert response.status_code == 422
    err_body = response.json()
    assert "Candidate parcel list is empty" in str(err_body)


def test_api_optimize_portfolio_all_parcels_flag(client):
    """Test API endpoint with explicit all_parcels=True evaluates full portfolio."""
    payload = {
        "all_parcels": True,
        "budget_crore": 50.0,
        "qaoa_depth_p": 1,
        "qaoa_shots": 100,
    }
    response = client.post("/api/quantum/portfolio/optimize", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["input_summary"]["parcels_evaluated"] >= 8


def test_api_optimize_portfolio_duplicate_ids_returns_422(client):
    """Test API endpoint returns 422 when duplicate parcel IDs are submitted."""
    payload = {
        "candidate_parcels": ["PUNE-001", "PUNE-001", "PUNE-002"],
        "budget_crore": 30.0,
    }
    response = client.post("/api/quantum/portfolio/optimize", json=payload)
    assert response.status_code == 422
    err_body = response.json()
    assert "Duplicate parcel identifier" in str(err_body)


def test_api_optimize_portfolio_invalid_id_returns_422(client):
    """Test API endpoint returns 422 with clear message for unknown parcel ID."""
    payload = {
        "candidate_parcels": ["PUNE-001", "UNKNOWN-PARCEL-XYZ"],
        "budget_crore": 30.0,
    }
    response = client.post("/api/quantum/portfolio/optimize", json=payload)
    assert response.status_code == 422


def test_api_optimize_portfolio_negative_budget_returns_422(client):
    """Test API endpoint returns 422 for negative budget."""
    payload = {
        "candidate_parcels": ["PUNE-001", "PUNE-002"],
        "budget_crore": -5.0,
    }
    response = client.post("/api/quantum/portfolio/optimize", json=payload)
    assert response.status_code == 422
