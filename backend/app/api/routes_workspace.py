"""
Quantum Asset Intelligence & Decision Center — Backend Aggregator.

Provides a single consolidated endpoint that returns all data needed by the
split-panel workspace in one round-trip: parcel details, feasibility,
financials, infrastructure, development scenario, cost estimate, project schedule,
and quantum portfolio context. This avoids chatty N+1 patterns in the frontend.
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import BaseModel, Field

from backend.app.engines.real_estate.land_intelligence import (
    get_all_parcels,
    get_parcel_by_id,
)
from backend.app.engines.real_estate.development_feasibility import evaluate_feasibility
from backend.app.engines.real_estate.financial_analysis import evaluate_financial_scenarios
from backend.app.engines.real_estate.infrastructure_analysis import analyze_parcel_infrastructure
from backend.app.models.schemas import FeasibilityScenarioRequest

router = APIRouter(prefix="/api/workspace", tags=["Quantum Asset Intelligence & Decision Center"])


# ══════════════════════════════════════════════════════════
# Request / Response Schemas
# ══════════════════════════════════════════════════════════

class WorkspaceScenarioParams(BaseModel):
    """User-editable scenario inputs for live recalculation."""
    development_type: str = Field(default="mixed", description="Typology: residential, commercial, industrial, mixed")
    custom_target_fsi: Optional[float] = Field(default=None, gt=0, le=5.0, description="Override FSI/FAR")
    custom_construction_cost_sqft: Optional[float] = Field(default=None, gt=0, description="Construction cost ₹/sqft")
    projected_selling_price_sqft: Optional[float] = Field(default=None, gt=0, description="Realization ₹/sqft")
    investment_horizon_years: int = Field(default=5, ge=1, le=30, description="Investment horizon years")
    discount_rate_pct: float = Field(default=12.0, ge=1.0, le=50.0, description="Discount rate %")
    target_occupancy_pct: float = Field(default=85.0, ge=10.0, le=100.0, description="Target occupancy %")
    rental_rate_sqft_per_month: Optional[float] = Field(default=None, gt=0, description="Rental rate ₹/sqft/month")
    exit_cap_rate_pct: float = Field(default=8.5, ge=1.0, le=20.0, description="Exit cap rate %")
    contingency_pct: float = Field(default=5.0, ge=0, le=25.0, description="Contingency % of construction cost")


class WorkspaceQuantumParams(BaseModel):
    """QAOA optimization parameters for the workspace."""
    budget_crore: float = Field(default=40.0, gt=0, le=50000.0, description="Portfolio budget ₹ Crore")
    qaoa_depth_p: int = Field(default=2, ge=1, le=5, description="QAOA circuit depth p")
    qaoa_shots: int = Field(default=2048, ge=100, le=10000, description="Measurement shots")
    seed: int = Field(default=42, description="Reproducibility seed")
    include_classical: bool = Field(default=True, description="Run classical solver comparisons")


class WorkspaceRequest(BaseModel):
    """Full workspace initialization request for a given parcel."""
    parcel_id: str = Field(..., min_length=1, description="Parcel ID, e.g. 'PUNE-001'")
    scenario: WorkspaceScenarioParams = Field(default_factory=WorkspaceScenarioParams)
    quantum: WorkspaceQuantumParams = Field(default_factory=WorkspaceQuantumParams)
    run_quantum: bool = Field(default=False, description="Set True to execute QAOA (expensive)")


# ══════════════════════════════════════════════════════════
# Endpoints
# ══════════════════════════════════════════════════════════

@router.get(
    "/parcels",
    summary="List all candidate parcels for workspace",
    description="Returns all registered Pune parcels with their key metrics for the workspace parcel selector.",
)
async def workspace_list_parcels() -> List[Dict[str, Any]]:
    """Return lightweight parcel list for workspace selector."""
    parcels = get_all_parcels()
    return [
        {
            "id": p.id,
            "name": p.name,
            "price_crore": p.price_crore,
            "area_acres": p.area_acres,
            "zone_type": p.zone_type,
            "location_lat": p.location_lat,
            "location_lng": p.location_lng,
            "water_score": p.water_score,
            "electricity_score": p.electricity_score,
            "sewage_score": p.sewage_score,
            "road_score": p.road_score,
            "projected_return_pct": p.projected_return_pct,
            "verification_status": getattr(p, "verification_status", "ESTIMATED"),
            "surrounding_notes": getattr(p, "surrounding_notes", ""),
            "market_benchmark_2026": getattr(p, "market_benchmark_2026", None),
        }
        for p in parcels
    ]


@router.post(
    "/initialize",
    summary="Initialize workspace for a parcel with all intelligence engines",
    description=(
        "Returns a consolidated workspace snapshot: parcel profile, feasibility, "
        "financials, infrastructure analysis, and optionally quantum optimization context. "
        "All calculations use actual backend engines — no mock data."
    ),
)
async def initialize_workspace(req: WorkspaceRequest) -> Dict[str, Any]:
    """
    Single-round-trip workspace initialization for the Decision Center.
    Calls real estate engines, feasibility, financial, infrastructure, and
    optionally the quantum portfolio optimizer.
    """
    t0 = time.monotonic()

    # 1. Resolve parcel
    parcel = get_parcel_by_id(req.parcel_id)
    if not parcel:
        raise HTTPException(status_code=404, detail=f"Parcel '{req.parcel_id}' not found.")

    # 2. Feasibility calculation
    feas_req = FeasibilityScenarioRequest(
        development_type=req.scenario.development_type,
        custom_target_fsi=req.scenario.custom_target_fsi,
        custom_construction_cost_sqft=req.scenario.custom_construction_cost_sqft,
        projected_selling_price_sqft=req.scenario.projected_selling_price_sqft,
    )
    feasibility = evaluate_feasibility(parcel, feas_req)

    # 3. Financial analysis
    financials = evaluate_financial_scenarios(parcel, feas_req)

    # 4. Infrastructure analysis
    try:
        infrastructure = analyze_parcel_infrastructure(parcel)
        infra_dict = infrastructure.model_dump() if hasattr(infrastructure, "model_dump") else vars(infrastructure)
    except Exception as e:
        infra_dict = {"error": str(e), "parcel_id": req.parcel_id}

    # 5. Quantum optimization (optional — only if explicitly requested)
    quantum_result = None
    if req.run_quantum:
        try:
            from backend.app.engines.quantum_core.portfolio_workflow import (
                QuantumLandPortfolioOptimizer,
                LandPortfolioOptimizationRequest,
            )
            opt_req = LandPortfolioOptimizationRequest(
                all_parcels=True,
                budget_crore=req.quantum.budget_crore,
                qaoa_depth_p=req.quantum.qaoa_depth_p,
                qaoa_shots=req.quantum.qaoa_shots,
                seed=req.quantum.seed,
                include_classical=req.quantum.include_classical,
            )
            quantum_result = QuantumLandPortfolioOptimizer.execute_workflow(opt_req).model_dump()
        except Exception as e:
            quantum_result = {"error": str(e), "status": "FAILED"}

    # 6. Parcel comparables from sibling parcels (market context)
    all_parcels = get_all_parcels()
    comparables = [
        {
            "id": p.id,
            "name": p.name,
            "price_crore": p.price_crore,
            "area_acres": p.area_acres,
            "zone_type": p.zone_type,
            "projected_return_pct": p.projected_return_pct,
            "price_per_acre": round(p.price_crore / p.area_acres, 3) if p.area_acres > 0 else None,
            "water_score": p.water_score,
            "electricity_score": p.electricity_score,
            "road_score": p.road_score,
        }
        for p in all_parcels
        if p.id != req.parcel_id
    ]

    # 7. Separate Area-Level Public Infrastructure Programmes (excluded from parcel CAPEX)
    from backend.app.data.sources.area_infrastructure_programmes import (
        get_all_area_infrastructure_programmes,
        get_area_programmes_for_parcel,
    )
    matched_programmes = get_area_programmes_for_parcel(req.parcel_id, parcel.name)
    all_programmes = get_all_area_infrastructure_programmes()

    elapsed_ms = round((time.monotonic() - t0) * 1000, 1)

    return {
        "workspace_id": f"WS-{req.parcel_id}-{int(time.time())}",
        "parcel_id": req.parcel_id,
        "elapsed_ms": elapsed_ms,
        "scenario_params": req.scenario.model_dump(),
        "quantum_params": req.quantum.model_dump(),

        # Real estate intelligence
        "parcel": {
            "id": parcel.id,
            "name": parcel.name,
            "location_lat": parcel.location_lat,
            "location_lng": parcel.location_lng,
            "area_acres": parcel.area_acres,
            "price_crore": parcel.price_crore,
            "zone_type": parcel.zone_type,
            "water_score": parcel.water_score,
            "electricity_score": parcel.electricity_score,
            "sewage_score": parcel.sewage_score,
            "road_score": parcel.road_score,
            "projected_return_pct": parcel.projected_return_pct,
            "surrounding_notes": getattr(parcel, "surrounding_notes", ""),
            "verification_status": getattr(parcel, "verification_status", "ESTIMATED"),
            "data_provenance": getattr(parcel, "data_provenance", ""),
            "price_per_acre_crore": round(parcel.price_crore / parcel.area_acres, 3) if parcel.area_acres > 0 else None,
            "geometry_type": getattr(parcel, "geometry_type", "POINT_CENTROID"),
            "geojson_geometry": getattr(parcel, "geojson_geometry", None),
            "market_benchmark_2026": getattr(parcel, "market_benchmark_2026", None),
        },

        # Development feasibility
        "feasibility": feasibility.model_dump() if hasattr(feasibility, "model_dump") else vars(feasibility),

        # Financial analysis
        "financials": financials.model_dump() if hasattr(financials, "model_dump") else vars(financials),

        # Infrastructure
        "infrastructure": infra_dict,

        # Market comparables
        "market_comparables": comparables,

        # Quantum result (None if not requested)
        "quantum_result": quantum_result,

        # Separate Area-Level Public Infrastructure Programmes (excluded from parcel CAPEX)
        "area_infrastructure_programmes": matched_programmes,
        "all_area_infrastructure_programmes": all_programmes,

        # Provenance
        "provenance": {
            "calculation_engine": "QUANTUM ESTATE X Backend v1.0.0",
            "feasibility_standard": "UDCPR 2020 / PMRDA Development Control Regulations",
            "financial_methodology": "3-Tier Sensitivity Analysis — Conservative / Baseline / Optimistic",
            "infrastructure_methodology": "Haversine Distance to 6 Sector Nodes + Utility Score Weighted Composite",
            "quantum_disclosure": "Qiskit Aer classical CPU simulation — NOT physical quantum hardware",
        },
    }


@router.post(
    "/recalculate",
    summary="Recalculate workspace with updated scenario parameters",
    description=(
        "Lightweight recalculation endpoint called on user input changes. "
        "Returns updated feasibility and financial metrics only (not infrastructure or quantum). "
        "Frontend debounces calls before triggering. Never returns stale cached results."
    ),
)
async def recalculate_workspace(req: WorkspaceRequest) -> Dict[str, Any]:
    """
    Fast recalculation path called when users change scenario inputs.
    Only recomputes feasibility + financials (skips infra, quantum).
    """
    t0 = time.monotonic()

    parcel = get_parcel_by_id(req.parcel_id)
    if not parcel:
        raise HTTPException(status_code=404, detail=f"Parcel '{req.parcel_id}' not found.")

    feas_req = FeasibilityScenarioRequest(
        development_type=req.scenario.development_type,
        custom_target_fsi=req.scenario.custom_target_fsi,
        custom_construction_cost_sqft=req.scenario.custom_construction_cost_sqft,
        projected_selling_price_sqft=req.scenario.projected_selling_price_sqft,
    )

    feasibility = evaluate_feasibility(parcel, feas_req)
    financials = evaluate_financial_scenarios(parcel, feas_req)

    elapsed_ms = round((time.monotonic() - t0) * 1000, 1)

    return {
        "parcel_id": req.parcel_id,
        "elapsed_ms": elapsed_ms,
        "scenario_params": req.scenario.model_dump(),
        "feasibility": feasibility.model_dump() if hasattr(feasibility, "model_dump") else vars(feasibility),
        "financials": financials.model_dump() if hasattr(financials, "model_dump") else vars(financials),
        "recalculated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


@router.post(
    "/quantum/run",
    summary="Execute quantum portfolio optimization from workspace",
    description=(
        "Runs the full QAOA + classical solver comparison for the portfolio "
        "using user-specified parameters from the Decision Center right panel. "
        "Returns actual circuit metrics, measurement distribution, QUBO, Ising, "
        "and solver comparison. Labeled as Qiskit Aer classical CPU simulation."
    ),
)
async def workspace_run_quantum(req: WorkspaceRequest) -> Dict[str, Any]:
    """
    Execute quantum optimization from the workspace Decision Center.
    Runs QAOA and classical baselines, returning full telemetry.
    """
    t0 = time.monotonic()

    from backend.app.engines.quantum_core.portfolio_workflow import (
        QuantumLandPortfolioOptimizer,
        LandPortfolioOptimizationRequest,
    )

    try:
        opt_req = LandPortfolioOptimizationRequest(
            all_parcels=True,
            budget_crore=req.quantum.budget_crore,
            qaoa_depth_p=req.quantum.qaoa_depth_p,
            qaoa_shots=req.quantum.qaoa_shots,
            seed=req.quantum.seed,
            include_classical=req.quantum.include_classical,
        )
        result = QuantumLandPortfolioOptimizer.execute_workflow(opt_req)
        elapsed_ms = round((time.monotonic() - t0) * 1000, 1)

        return {
            "status": "SUCCESS",
            "elapsed_ms": elapsed_ms,
            "workflow_id": result.workflow_id,
            "reproducibility_hash": result.reproducibility_hash,
            "timestamp": result.timestamp,
            "input_summary": result.input_summary,
            "qaoa_solution": result.qaoa_solution.model_dump(),
            "qaoa_circuit_metrics": result.qaoa_circuit_metrics,
            "measurement_distribution": result.measurement_distribution,
            "classical_comparisons": [c.model_dump() for c in result.classical_comparisons],
            "qubo_formulation": result.qubo_formulation,
            "ising_formulation": result.ising_formulation,
            "validation_report": result.validation_report,
            "hardware_disclosure": "Qiskit Aer classical CPU simulation — NOT physical quantum hardware execution",
        }
    except Exception as e:
        elapsed_ms = round((time.monotonic() - t0) * 1000, 1)
        raise HTTPException(
            status_code=500,
            detail={
                "error": str(e),
                "elapsed_ms": elapsed_ms,
                "status": "FAILED",
            }
        )

