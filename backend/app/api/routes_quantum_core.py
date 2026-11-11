"""
FastAPI Router for Quantum Core Optimization & Scientific Research Lab.

Exposes REST contracts for:
- GET  /api/quantum-core/health
- POST /api/quantum-core/problems/define
- POST /api/quantum-core/qubo/compile
- POST /api/quantum-core/ising/compile
- POST /api/quantum-core/solve/qaoa
- POST /api/quantum-core/solve/vqe
- POST /api/quantum-core/solve/classical
- POST /api/quantum-core/benchmark
- POST /api/quantum-core/solutions/validate
- GET  /api/quantum-core/experiments
- GET  /api/quantum-core/experiments/{experiment_id}
- GET  /api/quantum-core/reports/{experiment_id}/markdown
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

import qiskit
import qiskit_aer
import scipy
import numpy as np

from backend.app.engines.quantum_core import (
    OptimizationSense,
    ConstraintType,
    SolverType,
    VQEAnsatzType,
    ParameterStrategyType,
    ProblemDefinitionPayload,
    CompilationResultSchema,
    SolverConfigSchema,
    SolverSolutionSchema,
    ValidationResultSchema,
    BenchmarkRequestSchema,
    BenchmarkResponseSchema,
    ExperimentRecordSchema,
    BinaryDecisionVariable,
    OptimizationProblemDefinition,
    QUBOCompiler,
    IsingHamiltonianCompiler,
    QAOAExecutionEngine,
    VQEExecutionEngine,
    ClassicalSolverEngine,
    IndependentSolutionValidator,
    BenchmarkingEngine,
    QuantumExperimentRegistry,
    LandPortfolioOptimizationRequest,
    LandPortfolioOptimizationResponse,
    QuantumLandPortfolioOptimizer,
)

router = APIRouter(prefix="/api/quantum-core", tags=["Quantum Optimization Core"])


def _payload_to_problem_definition(payload: ProblemDefinitionPayload) -> OptimizationProblemDefinition:
    prob = OptimizationProblemDefinition(
        name=payload.name,
        sense=payload.sense,
        description=payload.description,
        metadata=payload.metadata,
    )
    for var in payload.variables:
        prob.add_variable(var.name, description=var.description, **var.metadata)

    prob.set_linear_objective(payload.linear_objective)
    # Convert quadratic string keys "x_0*x_1" to tuples
    quad_dict = {}
    for k, v in payload.quadratic_objective.items():
        parts = [p.strip() for p in k.split("*")]
        if len(parts) == 2:
            quad_dict[(parts[0], parts[1])] = v
    prob.set_quadratic_objective(quad_dict)
    prob.constant_offset = payload.constant_offset

    for c in payload.constraints:
        prob.add_linear_constraint(
            name=c.name,
            coefficients=c.coefficients,
            constraint_type=c.constraint_type,
            rhs=c.rhs,
            penalty_multiplier=c.penalty_multiplier,
        )

    return prob


# ── Health & Diagnostics ──────────────────────────────────────────────────

@router.get("/health")
async def get_quantum_core_health() -> Dict[str, Any]:
    """Health check for Quantum Core engines and simulation libraries."""
    return {
        "status": "HEALTHY",
        "quantum_core_version": "1.0.0",
        "strategic_mode": "QUANTUM-FIRST",
        "libraries": {
            "qiskit": qiskit.__version__,
            "qiskit_aer": qiskit_aer.__version__,
            "scipy": scipy.__version__,
            "numpy": np.__version__,
        },
        "simulation_backend": "Qiskit Aer CPU Simulator (Local)",
        "hardware_disclaimer": "All quantum computations run locally via classical CPU simulation. Zero paid API dependencies.",
        "supported_solvers": [s.value for s in SolverType],
        "supported_ansatzes": [a.value for a in VQEAnsatzType],
    }


# ── Problem Definition & Compilation ──────────────────────────────────────

@router.post("/problems/define")
async def define_problem(payload: ProblemDefinitionPayload) -> Dict[str, Any]:
    """Validates and registers an optimization problem definition."""
    try:
        prob = _payload_to_problem_definition(payload)
        safe_penalty = prob.estimate_safe_penalty_multiplier()
        return {
            "status": "SUCCESS",
            "problem": prob.to_dict(),
            "estimated_safe_penalty": round(safe_penalty, 4),
            "num_constraints": len(prob.constraints),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/qubo/compile", response_model=CompilationResultSchema)
async def compile_qubo(
    payload: ProblemDefinitionPayload,
    penalty_multiplier: Optional[float] = Query(None, description="Optional override penalty multiplier"),
) -> CompilationResultSchema:
    """Compiles a problem definition into a QUBO and Ising Hamiltonian."""
    try:
        prob = _payload_to_problem_definition(payload)
        qubo, comp_meta = QUBOCompiler.compile(prob, default_penalty_multiplier=penalty_multiplier)
        ising, pauli_op, ising_meta = IsingHamiltonianCompiler.compile(qubo)

        return CompilationResultSchema(
            problem_name=prob.name,
            num_decision_variables=comp_meta["num_decision_variables"],
            num_slack_variables=comp_meta["num_slack_variables"],
            total_qubits=comp_meta["total_qubits"],
            variable_order=comp_meta["variable_order"],
            qubo_matrix=qubo.matrix.tolist(),
            qubo_offset=round(float(qubo.offset), 6),
            ising_h=ising.h.tolist(),
            ising_J=ising.J.tolist(),
            ising_offset=round(float(ising.offset), 6),
            pauli_terms_count=ising_meta["pauli_terms_count"],
            penalty_multipliers=comp_meta["penalties_applied"],
            mathematical_equivalence_verified=ising_meta["mathematical_equivalence_verified"],
            provenance={
                "source": "QuantumCore_QUBOCompiler",
                "equivalence_tolerance": 1e-10,
                "matrix_form": "symmetric",
            },
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Compilation error: {e}")


# ── Execution Endpoints ───────────────────────────────────────────────────

class SolveRequest(BaseModel):
    problem: ProblemDefinitionPayload
    config: SolverConfigSchema


@router.post("/solve/qaoa", response_model=SolverSolutionSchema)
async def solve_qaoa(req: SolveRequest) -> SolverSolutionSchema:
    """Executes QAOA on the compiled problem instance."""
    try:
        prob = _payload_to_problem_definition(req.problem)
        qubo, _ = QUBOCompiler.compile(prob)

        engine = QAOAExecutionEngine(
            depth_p=req.config.depth_p,
            shots=req.config.shots,
            optimizer_name=req.config.optimizer_name,
            maxiter=req.config.maxiter,
            strategy=req.config.strategy,
            seed=req.config.seed,
            use_statevector=req.config.use_statevector or (qubo.num_variables <= 14),
        )
        sol = engine.solve(qubo)

        # Validate independently against original problem constraints
        val_res = IndependentSolutionValidator.validate(prob, sol.optimal_bitstring, qubo=qubo)
        sol.is_feasible = val_res.is_feasible
        sol.objective_value = val_res.original_objective
        return sol
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"QAOA execution failed: {e}")


@router.post("/solve/vqe", response_model=SolverSolutionSchema)
async def solve_vqe(req: SolveRequest) -> SolverSolutionSchema:
    """Executes VQE (Variational Quantum Eigensolver) on the compiled Ising Hamiltonian."""
    try:
        prob = _payload_to_problem_definition(req.problem)
        qubo, _ = QUBOCompiler.compile(prob)

        engine = VQEExecutionEngine(
            ansatz_type=req.config.ansatz_type,
            reps=req.config.ansatz_reps,
            shots=req.config.shots,
            optimizer_name=req.config.optimizer_name,
            maxiter=req.config.maxiter,
            seed=req.config.seed,
            use_statevector=req.config.use_statevector or (qubo.num_variables <= 14),
        )
        sol = engine.solve(qubo)

        # Validate independently
        val_res = IndependentSolutionValidator.validate(prob, sol.optimal_bitstring, qubo=qubo)
        sol.is_feasible = val_res.is_feasible
        sol.objective_value = val_res.original_objective
        return sol
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"VQE execution failed: {e}")


@router.post("/solve/classical", response_model=SolverSolutionSchema)
async def solve_classical(
    req: SolveRequest,
) -> SolverSolutionSchema:
    """Executes a classical baseline solver (Brute Force, HiGHS MILP, SA, Greedy)."""
    try:
        prob = _payload_to_problem_definition(req.problem)
        qubo, _ = QUBOCompiler.compile(prob)

        sol = ClassicalSolverEngine.solve(
            solver_type=req.config.solver_type,
            qubo=qubo,
            seed=req.config.seed,
        )

        val_res = IndependentSolutionValidator.validate(prob, sol.optimal_bitstring, qubo=qubo)
        sol.is_feasible = val_res.is_feasible
        sol.objective_value = val_res.original_objective
        return sol
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Classical solver failed: {e}")


# ── Cross-Solver Benchmarking ─────────────────────────────────────────────

@router.post("/benchmark", response_model=BenchmarkResponseSchema)
async def run_benchmark(req: BenchmarkRequestSchema) -> BenchmarkResponseSchema:
    """Executes cross-solver benchmarking and registers the experiment."""
    try:
        prob = _payload_to_problem_definition(req.problem)
        benchmark_res = BenchmarkingEngine.run_benchmark(
            problem=prob,
            solvers=req.solvers,
            depth_p=req.depth_p,
            shots=req.shots,
            seeds=req.seeds,
            maxiter=req.maxiter,
        )
        # Register in ledger
        QuantumExperimentRegistry.record_benchmark(benchmark_res)
        return benchmark_res
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Benchmarking failed: {e}")


# ── Independent Validation ────────────────────────────────────────────────

class ValidateSolutionPayload(BaseModel):
    problem: ProblemDefinitionPayload
    candidate_bitstring: str


@router.post("/solutions/validate", response_model=ValidationResultSchema)
async def validate_solution(payload: ValidateSolutionPayload) -> ValidationResultSchema:
    """Independently verifies candidate solution feasibility, objective value, and energy equivalence."""
    try:
        prob = _payload_to_problem_definition(payload.problem)
        qubo, _ = QUBOCompiler.compile(prob)
        ising, _, _ = IsingHamiltonianCompiler.compile(qubo)

        return IndependentSolutionValidator.validate(
            problem=prob,
            candidate_bitstring=payload.candidate_bitstring,
            qubo=qubo,
            ising=ising,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Validation failed: {e}")


# ── Experiment Registry & Reports ─────────────────────────────────────────

@router.get("/experiments", response_model=List[ExperimentRecordSchema])
async def list_experiments(limit: int = Query(50, ge=1, le=200)) -> List[ExperimentRecordSchema]:
    """Lists recent experiments registered in the reproducibility ledger."""
    return QuantumExperimentRegistry.list_experiments(limit=limit)


@router.get("/experiments/{experiment_id}")
async def get_experiment(experiment_id: str) -> Dict[str, Any]:
    """Retrieves full details for a registered experiment."""
    rec = QuantumExperimentRegistry.get_experiment(experiment_id)
    if not rec:
        raise HTTPException(status_code=404, detail=f"Experiment '{experiment_id}' not found.")
    return rec


@router.get("/reports/{experiment_id}/markdown")
async def get_markdown_report(experiment_id: str) -> Dict[str, Any]:
    """Exports a publication-ready Markdown audit report for an experiment."""
    try:
        report_md = QuantumExperimentRegistry.export_markdown_report(experiment_id)
        return {
            "experiment_id": experiment_id,
            "markdown_report": report_md,
        }
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Experiment '{experiment_id}' not found.")


# ── Interactive Quantum Land Portfolio Optimization ───────────────────────

@router.post("/portfolio/optimize", response_model=LandPortfolioOptimizationResponse)
async def optimize_land_portfolio(
    request: LandPortfolioOptimizationRequest,
) -> LandPortfolioOptimizationResponse:
    """
    Executes full Quantum Land Portfolio Optimization workflow:
    - Standardizes candidate parcels, budget, and mutual exclusions
    - Compiles constrained model to QUBO matrix and Ising spin Hamiltonian
    - Solves via QAOA on Qiskit Aer simulator
    - Executes classical Exact Brute Force & Simulated Annealing baselines
    - Validates feasibility, energy equivalence, and optimality gap
    - Registers experiment with deterministic SHA-256 fingerprint
    """
    try:
        return QuantumLandPortfolioOptimizer.execute_workflow(request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Quantum Portfolio Optimization failed: {e}")


