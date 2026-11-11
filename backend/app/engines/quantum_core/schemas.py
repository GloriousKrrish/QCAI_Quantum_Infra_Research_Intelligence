"""
Quantum Core Schemas & Data Contracts.

Defines standardized Pydantic models and dataclasses for:
- Problem Definition Interfaces (variables, objectives, constraints)
- QUBO and Ising Compilation Results
- Solver Configurations & Execution Results (Classical, QAOA, VQE)
- Independent Solution Validation
- Cross-Solver Scientific Benchmarking & Experiment Ledger
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


class OptimizationSense(str, Enum):
    MINIMIZE = "minimize"
    MAXIMIZE = "maximize"


class ConstraintType(str, Enum):
    EQUALITY = "=="
    LESS_THAN_OR_EQUAL = "<="
    GREATER_THAN_OR_EQUAL = ">="


class SolverType(str, Enum):
    EXACT_BRUTE_FORCE = "exact_brute_force"
    HIGHS_MILP = "highs_milp"
    SIMULATED_ANNEALING = "simulated_annealing"
    GREEDY_LOCAL_SEARCH = "greedy_local_search"
    QAOA = "qaoa"
    VQE = "vqe"


class VQEAnsatzType(str, Enum):
    REAL_AMPLITUDES = "real_amplitudes"
    TWO_LOCAL = "two_local"
    EFFICIENT_SU2 = "efficient_su2"


class ParameterStrategyType(str, Enum):
    RANDOM = "random"
    LINEAR_RAMP = "linear_ramp"
    FOURIER = "fourier"
    LAYER_TRANSFER = "layer_transfer"


# ── Problem Definition Schemas ─────────────────────────────────────────────

class VariableDefinition(BaseModel):
    name: str = Field(..., description="Unique binary variable identifier")
    description: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class LinearConstraintSchema(BaseModel):
    name: str
    coefficients: Dict[str, float] = Field(
        ..., description="Coefficients for variables in constraint, e.g. {'x_0': 1.0, 'x_1': 2.0}"
    )
    constraint_type: ConstraintType = ConstraintType.EQUALITY
    rhs: float = Field(..., description="Right-hand side scalar value b")
    penalty_multiplier: Optional[float] = Field(
        None, description="Explicit quadratic penalty multiplier lambda; if None, computed automatically"
    )


class QuadraticConstraintSchema(BaseModel):
    name: str
    quadratic_terms: Dict[str, float] = Field(
        default_factory=dict, description="Coupling terms e.g. {'x_0*x_1': 1.0}"
    )
    linear_terms: Dict[str, float] = Field(default_factory=dict)
    constraint_type: ConstraintType = ConstraintType.EQUALITY
    rhs: float = 0.0
    penalty_multiplier: Optional[float] = None


class ProblemDefinitionPayload(BaseModel):
    name: str
    sense: OptimizationSense = OptimizationSense.MINIMIZE
    variables: List[VariableDefinition]
    linear_objective: Dict[str, float] = Field(
        default_factory=dict, description="Linear objective coefficients c_i"
    )
    quadratic_objective: Dict[str, float] = Field(
        default_factory=dict, description="Quadratic objective coefficients Q_ij e.g. {'x_0*x_1': 2.5}"
    )
    constant_offset: float = 0.0
    constraints: List[LinearConstraintSchema] = Field(default_factory=list)
    description: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


# ── Compilation Schemas ───────────────────────────────────────────────────

class CompilationResultSchema(BaseModel):
    problem_name: str
    num_decision_variables: int
    num_slack_variables: int
    total_qubits: int
    variable_order: List[str]
    qubo_matrix: List[List[float]]
    qubo_offset: float
    ising_h: List[float]
    ising_J: List[List[float]]
    ising_offset: float
    pauli_terms_count: int
    penalty_multipliers: Dict[str, float]
    mathematical_equivalence_verified: bool
    provenance: Dict[str, Any]


# ── Solver Schemas ────────────────────────────────────────────────────────

class SolverConfigSchema(BaseModel):
    solver_type: SolverType
    depth_p: int = Field(1, ge=1, le=5, description="QAOA circuit depth p")
    shots: int = Field(2048, ge=100, le=20000, description="Measurement shot count")
    ansatz_type: VQEAnsatzType = VQEAnsatzType.REAL_AMPLITUDES
    ansatz_reps: int = Field(1, ge=1, le=4, description="VQE ansatz repetitions")
    optimizer_name: str = Field("COBYLA", description="Classical optimizer: COBYLA, SLSQP, Nelder-Mead")
    maxiter: int = Field(50, ge=5, le=500, description="Max classical optimization iterations")
    strategy: ParameterStrategyType = ParameterStrategyType.LINEAR_RAMP
    seed: Optional[int] = 42
    use_statevector: bool = Field(False, description="Use statevector exact expectation simulation")
    noise_model_type: Optional[str] = Field(None, description="Optional noise model: depolarizing, thermal, etc.")
    noise_strength: float = 0.02


class SolverSolutionSchema(BaseModel):
    solver_type: str
    solver_name: str
    status: str
    success: bool
    optimal_bitstring: str
    optimal_vector: List[int]
    objective_value: float
    energy: float
    runtime_ms: float
    is_feasible: bool
    constraint_violations: Dict[str, float] = Field(default_factory=dict)
    max_violation: float = 0.0
    iterations: int = 0
    function_evaluations: int = 0
    circuit_depth: Optional[int] = None
    num_parameters: Optional[int] = None
    top_bitstrings: List[Dict[str, Any]] = Field(default_factory=list)
    optimality_gap: Optional[float] = None
    extra_metadata: Dict[str, Any] = Field(default_factory=dict)
    hardware_disclaimer: str = (
        "Simulated locally on classical CPU via Qiskit Aer. "
        "No quantum physical device was accessed."
    )


# ── Independent Validation Schemas ────────────────────────────────────────

class ConstraintValidationItem(BaseModel):
    name: str
    constraint_type: str
    lhs_value: float
    rhs_value: float
    violation: float
    is_satisfied: bool


class ValidationResultSchema(BaseModel):
    problem_name: str
    candidate_bitstring: str
    is_feasible: bool
    total_violation: float
    original_objective: float
    qubo_energy: float
    ising_energy: float
    energy_equivalence_verified: bool
    energy_difference: float
    constraints_evaluated: List[ConstraintValidationItem]
    optimality_gap: Optional[float] = None
    validation_status: str


# ── Benchmarking Schemas ──────────────────────────────────────────────────

class BenchmarkRequestSchema(BaseModel):
    problem: ProblemDefinitionPayload
    solvers: List[SolverType] = Field(
        default_factory=lambda: [
            SolverType.EXACT_BRUTE_FORCE,
            SolverType.HIGHS_MILP,
            SolverType.SIMULATED_ANNEALING,
            SolverType.GREEDY_LOCAL_SEARCH,
            SolverType.QAOA,
            SolverType.VQE,
        ]
    )
    depth_p: int = 1
    shots: int = 2048
    seeds: List[int] = Field(default_factory=lambda: [42])
    maxiter: int = 40


class SolverBenchmarkAggregate(BaseModel):
    solver_type: str
    solver_name: str
    mean_objective: float
    best_objective: float
    worst_objective: float
    std_objective: float
    mean_energy: float
    feasibility_rate: float
    mean_runtime_ms: float
    mean_optimality_gap: Optional[float] = None
    normalized_approximation_ratio: Optional[float] = None
    runs_count: int


class BenchmarkResponseSchema(BaseModel):
    benchmark_id: str
    problem_name: str
    num_variables: int
    reference_ground_truth: Optional[Dict[str, Any]] = None
    results: List[SolverSolutionSchema]
    aggregates: List[SolverBenchmarkAggregate]
    fastest_solver: str
    best_objective_solver: str
    hardware_disclaimer: str = (
        "Simulated locally on classical CPU via Qiskit Aer. "
        "No quantum physical device was accessed."
    )
    timestamp: str


# ── Experiment Registry & Report Schemas ──────────────────────────────────

class ExperimentRecordSchema(BaseModel):
    experiment_id: str
    problem_name: str
    experiment_type: str
    reproducibility_hash: str
    solvers_evaluated: List[str]
    best_solver: str
    best_objective: float
    is_feasible: bool
    runtime_total_ms: float
    parameters: Dict[str, Any]
    created_at: str
    status: str

