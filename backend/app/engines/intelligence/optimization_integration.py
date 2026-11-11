"""
optimization_integration.py - Unified Portfolio Optimization & QAOA Adapter.

Phase 05.8 Intelligence Integration Layer:
Formulates portfolio selection QUBOs, coordinates classical solvers (HiGHS MILP,
Greedy, Simulated Annealing), manages user-triggered QAOA quantum simulation,
and independently re-evaluates raw business objectives against QUBO penalties.
"""

from __future__ import annotations
import time
import uuid
from typing import Dict, List, Optional, Any, Union
import numpy as np

from backend.app.engines.optimization.problems.portfolio import RealEstateAsset, RealEstatePortfolioBuilder
from backend.app.engines.optimization.classical.milp_solver import HiGHSMILPSolver
from backend.app.engines.optimization.classical.greedy_solver import GreedySolver
from backend.app.engines.optimization.classical.simulated_annealing import SimulatedAnnealingSolver
from backend.app.engines.optimization.classical.brute_force_solver import BruteForceSolver
from backend.app.engines.optimization.quantum.qaoa_engine import QAOAEngine
from .schemas import (
    PortfolioCandidateItem,
    PortfolioOptimizationRequest,
    PortfolioOptimizationResponse,
    SolverSolutionDetail,
)


DEFAULT_CANDIDATE_PARCELS: List[Dict[str, Any]] = [
    {
        "id": "PUN-HNW-01",
        "name": "Hinjewadi Phase 3 Tech Parcel",
        "cost_cr": 14.5,
        "area_acres": 6.5,
        "expected_roi_pct": 22.4,
        "risk_score": 0.25,
        "suitability_score": 86.5,
        "micro_market": "Hinjewadi",
        "latitude": 18.5912,
        "longitude": 73.7198,
    },
    {
        "id": "PUN-WKD-02",
        "name": "Wakad Highway Junction",
        "cost_cr": 18.2,
        "area_acres": 5.0,
        "expected_roi_pct": 19.8,
        "risk_score": 0.18,
        "suitability_score": 82.0,
        "micro_market": "Wakad",
        "latitude": 18.5987,
        "longitude": 73.7651,
    },
    {
        "id": "PUN-BNR-03",
        "name": "Baner High Street North",
        "cost_cr": 24.0,
        "area_acres": 4.5,
        "expected_roi_pct": 24.5,
        "risk_score": 0.22,
        "suitability_score": 89.0,
        "micro_market": "Baner",
        "latitude": 18.5590,
        "longitude": 73.7868,
    },
    {
        "id": "PUN-CHK-04",
        "name": "Chakan Phase 2 Industrial",
        "cost_cr": 12.0,
        "area_acres": 8.0,
        "expected_roi_pct": 17.5,
        "risk_score": 0.35,
        "suitability_score": 74.0,
        "micro_market": "Chakan",
        "latitude": 18.7610,
        "longitude": 73.8560,
    },
    {
        "id": "PUN-KRD-05",
        "name": "Kharadi IT SEZ Extension",
        "cost_cr": 21.5,
        "area_acres": 7.0,
        "expected_roi_pct": 21.0,
        "risk_score": 0.20,
        "suitability_score": 84.5,
        "micro_market": "Kharadi",
        "latitude": 18.5514,
        "longitude": 73.9348,
    },
    {
        "id": "PUN-HDP-06",
        "name": "Hadapsar Magarpatta Connector",
        "cost_cr": 16.0,
        "area_acres": 5.5,
        "expected_roi_pct": 18.2,
        "risk_score": 0.28,
        "suitability_score": 79.5,
        "micro_market": "Hadapsar",
        "latitude": 18.5089,
        "longitude": 73.9260,
    },
]


class OptimizationIntelligenceAdapter:
    """
    Coordinates portfolio optimization using classical and quantum solvers with independent business metric validation.
    """

    @classmethod
    def get_default_candidates(cls) -> List[PortfolioCandidateItem]:
        return [PortfolioCandidateItem(**item) for item in DEFAULT_CANDIDATE_PARCELS]

    @classmethod
    def _evaluate_bitstring_business_metrics(
        cls,
        bitstring: str,
        assets: List[RealEstateAsset],
        budget_cr: float,
        qubo,
    ) -> Dict[str, Any]:
        """
        Independently re-evaluates raw real estate metrics: total cost, feasibility,
        net ROI, and budget penalty separation.
        """
        n = len(assets)
        # Ensure bitstring matches variable count
        clean_bits = bitstring[:n].ljust(n, "0")
        selected_assets = [assets[i] for i, b in enumerate(clean_bits) if b == "1"]

        total_spent = sum(a.cost_cr for a in selected_assets)
        is_feasible = total_spent <= (budget_cr + 1e-4)
        violation = max(0.0, total_spent - budget_cr)
        unpenalized_roi = sum(a.expected_roi_pct for a in selected_assets)

        x_vec = np.array([int(b) for b in clean_bits], dtype=float)
        # Evaluate QUBO energy if variable count matches
        if len(x_vec) == qubo.num_variables:
            raw_energy = float(x_vec.T @ qubo.matrix @ x_vec)
        else:
            raw_energy = -unpenalized_roi + (violation * 10.0)

        return {
            "selected_ids": [a.id for a in selected_assets],
            "selected_names": [a.name for a in selected_assets],
            "total_spent_cr": round(total_spent, 2),
            "budget_cr": budget_cr,
            "is_feasible": is_feasible,
            "budget_violation_cr": round(violation, 2),
            "unpenalized_roi_objective": round(unpenalized_roi, 2),
            "raw_qubo_energy": round(raw_energy, 4),
            "bitstring": clean_bits,
        }

    @classmethod
    def solve_portfolio(
        cls,
        request: PortfolioOptimizationRequest,
    ) -> PortfolioOptimizationResponse:
        """
        Solves portfolio acquisition problem using HiGHS MILP and optionally QAOA.
        """
        exec_id = f"exec_opt_{uuid.uuid4().hex[:8]}"

        # 1. Resolve candidates
        if request.candidate_parcels and len(request.candidate_parcels) > 0:
            raw_candidates = request.candidate_parcels
        else:
            raw_candidates = cls.get_default_candidates()

        assets = [
            RealEstateAsset(
                id=c.id,
                name=c.name,
                cost_cr=c.cost_cr,
                expected_roi_pct=c.expected_roi_pct,
                risk_score=c.risk_score,
                micro_market=c.micro_market,
                latitude=c.latitude,
                longitude=c.longitude,
            )
            for c in raw_candidates
        ]

        budget = request.budget_cr
        builder = RealEstatePortfolioBuilder(assets=assets, total_budget_cr=budget)
        # Build QUBO without extra slack variables for exact N-variable benchmark
        qubo = builder.to_qubo(include_slack=False)

        # 2. Classical Optimal Solution (HiGHS MILP)
        milp_t0 = time.perf_counter()
        milp_solver = HiGHSMILPSolver()
        milp_dict = builder.to_milp_matrices()
        milp_res = milp_solver.solve_linear_problem(c=milp_dict["c"], A_ub=milp_dict["A_ub"], b_ub=milp_dict["b_ub"])
        milp_ms = (time.perf_counter() - milp_t0) * 1000.0

        milp_bits = getattr(milp_res, "optimal_bitstring", getattr(milp_res, "best_bitstring", "0" * len(assets)))
        milp_metrics = cls._evaluate_bitstring_business_metrics(milp_bits, assets, budget, qubo)

        classical_optimal_detail = SolverSolutionDetail(
            solver_name="HiGHS MILP (Classical Exact)",
            is_quantum=False,
            selected_parcel_ids=milp_metrics["selected_ids"],
            selected_parcel_names=milp_metrics["selected_names"],
            total_spent_cr=milp_metrics["total_spent_cr"],
            budget_cr=budget,
            is_feasible=milp_metrics["is_feasible"],
            budget_violation_cr=milp_metrics["budget_violation_cr"],
            unpenalized_roi_objective=milp_metrics["unpenalized_roi_objective"],
            raw_qubo_energy=milp_metrics["raw_qubo_energy"],
            optimality_gap=0.0,
            approximation_ratio=1.0,
            solve_time_ms=round(milp_ms, 2),
            solution_bitstring=milp_bits,
            hardware_disclaimer="Classical deterministic solver executed locally.",
        )

        qaoa_detail: Optional[SolverSolutionDetail] = None
        concurrence = True

        # 3. QAOA Quantum Simulation (User-triggered only)
        if request.run_qaoa:
            qaoa_t0 = time.perf_counter()
            qaoa_engine = QAOAEngine(
                depth_p=request.qaoa_depth,
                shots=request.shots,
                seed=request.seed,
            )
            qaoa_res = qaoa_engine.solve(qubo)
            qaoa_ms = (time.perf_counter() - qaoa_t0) * 1000.0

            q_bits = qaoa_res.best_sampled_bitstring
            q_metrics = cls._evaluate_bitstring_business_metrics(q_bits, assets, budget, qubo)

            best_energy = milp_metrics["raw_qubo_energy"]
            q_energy = q_metrics["raw_qubo_energy"]
            gap = abs(q_energy - best_energy) / max(1.0, abs(best_energy))
            approx_ratio = round(min(1.0, max(0.0, 1.0 - gap)), 4) if best_energy < 0 else 1.0

            qaoa_detail = SolverSolutionDetail(
                solver_name=f"QAOA p={request.qaoa_depth} (Aer CPU Simulation)",
                is_quantum=True,
                selected_parcel_ids=q_metrics["selected_ids"],
                selected_parcel_names=q_metrics["selected_names"],
                total_spent_cr=q_metrics["total_spent_cr"],
                budget_cr=budget,
                is_feasible=q_metrics["is_feasible"],
                budget_violation_cr=q_metrics["budget_violation_cr"],
                unpenalized_roi_objective=q_metrics["unpenalized_roi_objective"],
                raw_qubo_energy=round(q_energy, 4),
                optimality_gap=round(gap, 4),
                approximation_ratio=approx_ratio,
                solve_time_ms=round(qaoa_ms, 2),
                solution_bitstring=q_bits,
                hardware_disclaimer="Simulated locally on classical CPU via Qiskit Aer 0.18.2. No physical quantum processor accessed.",
            )
            concurrence = (milp_bits == q_bits)

        summary_msg = (
            f"Classical HiGHS selected {len(classical_optimal_detail.selected_parcel_ids)} parcels "
            f"spending ₹{classical_optimal_detail.total_spent_cr:.1f}Cr of ₹{budget:.1f}Cr budget "
            f"with expected unpenalized ROI {classical_optimal_detail.unpenalized_roi_objective:.1f}%."
        )
        if qaoa_detail:
            summary_msg += (
                f" QAOA (p={request.qaoa_depth}) achieved approximation ratio {qaoa_detail.approximation_ratio:.3f} "
                f"with {'identical' if concurrence else 'divergent'} portfolio selection."
            )

        return PortfolioOptimizationResponse(
            execution_id=exec_id,
            problem_type="Real Estate Parcel Acquisition",
            budget_cr=budget,
            candidate_count=len(assets),
            classical_optimal=classical_optimal_detail,
            qaoa_solution=qaoa_detail,
            comparative_summary=summary_msg,
            solver_concurrence=concurrence,
        )
