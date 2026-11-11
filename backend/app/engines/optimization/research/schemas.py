"""
schemas.py - Pydantic Request & Response Schemas for Quantum Optimization Research.

Phase 05.7 Quantum Optimization Research & Benchmarking:
Type-safe serialization contracts for problem scaling, QAOA depth studies,
sampling analysis, penalty sweeps, solver comparisons, and audit reports.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# ── Health Schema ─────────────────────────────────────────────────────────────

class OptimizationResearchHealthResponse(BaseModel):
    status: str = "OPERATIONAL"
    qiskit_version: str
    qiskit_aer_version: str
    scipy_version: str
    supported_problem_types: List[str]
    supported_solvers: List[str]
    supported_initialization_strategies: List[str]
    supported_noise_models: List[str]
    disclaimer: str


# ── Problem Scaling Schemas ───────────────────────────────────────────────────

class ScalingStudyRequest(BaseModel):
    problem_type: str = "portfolio"
    variable_counts: List[int] = Field(default_factory=lambda: [4, 6, 8, 10])
    solvers: List[str] = Field(default_factory=lambda: [
        "exact_brute_force",
        "highs_milp",
        "qaoa",
        "simulated_annealing",
    ])
    qaoa_depth: int = Field(default=1, ge=1, le=5)
    shots: int = Field(default=1024, ge=128, le=4096)
    seed: int = 42


class ScalingDataPoint(BaseModel):
    n_variables: int
    solver_name: str
    is_quantum: bool
    objective_value: float
    optimality_gap: float
    is_feasible: bool
    solve_time_ms: float
    qubits_allocated: int
    circuit_depth: int
    two_qubit_gates: int
    statevector_memory_bytes: int


class ScalingStudyResponse(BaseModel):
    experiment_id: str
    problem_type: str
    points: List[ScalingDataPoint]
    scaling_analysis: str
    execution_time_ms: float


# ── QAOA Depth Study Schemas ──────────────────────────────────────────────────

class QAOADepthStudyRequest(BaseModel):
    problem_type: str = "portfolio"
    n_variables: int = Field(default=6, ge=4, le=12)
    depth_range: List[int] = Field(default_factory=lambda: [1, 2, 3])
    strategies: List[str] = Field(default_factory=lambda: ["linear_ramp", "random", "fourier"])
    optimizer_name: str = "COBYLA"
    maxiter: int = Field(default=35, ge=10, le=100)
    shots: int = Field(default=2048, ge=256, le=8192)
    seed: int = 42


class DepthTrajectoryPoint(BaseModel):
    depth_p: int
    strategy: str
    best_sampled_energy: float
    expected_energy: float
    reference_energy: float
    approximation_ratio: float
    feasibility_probability: float
    ground_state_probability: float
    iterations: int
    circuit_evaluations: int
    circuit_depth: int
    total_gates: int
    two_qubit_gates: int
    solve_time_ms: float


class QAOADepthStudyResponse(BaseModel):
    experiment_id: str
    problem_type: str
    n_variables: int
    points: List[DepthTrajectoryPoint]
    depth_scaling_analysis: str
    optimal_depth_recommendation: int


# ── Shot Count & Sampling Schemas ─────────────────────────────────────────────

class ShotAnalysisRequest(BaseModel):
    problem_type: str = "portfolio"
    n_variables: int = Field(default=6, ge=4, le=12)
    depth_p: int = Field(default=1, ge=1, le=4)
    shot_counts: List[int] = Field(default_factory=lambda: [128, 256, 512, 1024, 2048, 4096])
    seed: int = 42
    n_trials_per_shot: int = Field(default=3, ge=1, le=5)


class ShotEvaluationPoint(BaseModel):
    shot_count: int
    mean_best_energy: float
    std_best_energy: float
    mean_expected_energy: float
    ground_state_obs_prob: float
    exact_ground_prob: float
    feasible_prob: float
    ci_lower_95: float
    ci_upper_95: float
    runtime_ms: float


class ShotAnalysisResponse(BaseModel):
    experiment_id: str
    problem_type: str
    n_variables: int
    depth_p: int
    evaluations: List[ShotEvaluationPoint]
    sampling_adequacy_threshold: int
    scientific_summary: str


# ── Penalty & Constraint Sensitivity Schemas ──────────────────────────────────

class PenaltyAnalysisRequest(BaseModel):
    problem_type: str = "portfolio"
    n_variables: int = Field(default=6, ge=4, le=12)
    penalty_factors: List[float] = Field(default_factory=lambda: [0.5, 1.0, 2.0, 5.0, 10.0, 20.0])
    solver: str = "qaoa"
    qaoa_depth: int = Field(default=1, ge=1, le=3)
    shots: int = Field(default=1024, ge=256, le=4096)
    seed: int = 42


class PenaltyPoint(BaseModel):
    penalty_factor: float
    penalized_energy: float
    unpenalized_business_objective: float
    is_feasible: bool
    constraint_violation: float
    feasible_probability: float
    condition_number: float
    matrix_dynamic_range: float


class PenaltyAnalysisResponse(BaseModel):
    experiment_id: str
    problem_type: str
    n_variables: int
    solver: str
    points: List[PenaltyPoint]
    recommended_penalty_range: str
    penalty_tradeoff_analysis: str


# ── Multi-Solver Comparison Schemas ───────────────────────────────────────────

class SolverComparisonRequest(BaseModel):
    problem_type: str = "portfolio"
    n_variables: int = Field(default=8, ge=4, le=16)
    solvers: List[str] = Field(default_factory=lambda: [
        "exact_brute_force",
        "highs_milp",
        "greedy",
        "simulated_annealing",
        "qaoa",
    ])
    qaoa_depth: int = Field(default=1, ge=1, le=3)
    shots: int = Field(default=2048, ge=256, le=4096)
    seed: int = 42
    n_seeds: int = Field(default=3, ge=1, le=5)


class SolverResultRecord(BaseModel):
    solver_name: str
    is_quantum: bool
    best_objective: float
    mean_objective: float
    std_objective: float
    best_bitstring: str
    verified_energy: float
    unpenalized_objective: float
    is_feasible: bool
    optimality_gap: float
    approximation_ratio: float
    mean_solve_time_ms: float
    hardware_disclaimer: str


class SolverComparisonResponse(BaseModel):
    experiment_id: str
    problem_type: str
    n_variables: int
    ground_truth_energy: Optional[float]
    ground_truth_solver: Optional[str]
    results: List[SolverResultRecord]
    scientific_interpretation: str


# ── Solution Distribution Schemas ─────────────────────────────────────────────

class SolutionDistributionRequest(BaseModel):
    problem_type: str = "portfolio"
    n_variables: int = Field(default=6, ge=4, le=12)
    qaoa_depth: int = Field(default=1, ge=1, le=3)
    shots: int = Field(default=2048, ge=512, le=8192)
    seed: int = 42
    top_k: int = Field(default=16, ge=4, le=32)


class DistributionStateRecord(BaseModel):
    bitstring: str
    counts: int
    probability: float
    penalized_energy: float
    unpenalized_objective: float
    is_feasible: bool
    is_exact_ground_state: bool


class SolutionDistributionResponse(BaseModel):
    experiment_id: str
    problem_type: str
    n_variables: int
    best_measured_bitstring: str
    best_measured_energy: float
    most_frequent_bitstring: str
    most_frequent_probability: float
    expected_circuit_energy: float
    exact_ground_energy: Optional[float]
    feasible_probability_mass: float
    states: List[DistributionStateRecord]
    distribution_analysis: str


# ── Noise Analysis Schemas ────────────────────────────────────────────────────

class OptimizationNoiseRequest(BaseModel):
    problem_type: str = "portfolio"
    n_variables: int = Field(default=6, ge=4, le=10)
    qaoa_depth: int = Field(default=1, ge=1, le=2)
    noise_types: List[str] = Field(default_factory=lambda: ["depolarizing", "bit_flip", "readout_error"])
    noise_strengths: List[float] = Field(default_factory=lambda: [0.0, 0.01, 0.03, 0.05])
    shots: int = Field(default=1024, ge=256, le=4096)
    seed: int = 42


class NoiseDegradationRecord(BaseModel):
    noise_type: str
    noise_strength: float
    best_sampled_energy: float
    expected_energy: float
    ground_state_probability: float
    ground_state_probability_degradation: float
    energy_degradation: float
    feasible_probability: float


class OptimizationNoiseResponse(BaseModel):
    experiment_id: str
    problem_type: str
    n_variables: int
    ideal_ground_probability: float
    ideal_expected_energy: float
    evaluations: List[NoiseDegradationRecord]
    critical_noise_threshold: float
    robustness_rating: str
    scientific_summary: str


# ── Resource Analysis Schemas ─────────────────────────────────────────────────

class OptimizationResourceRequest(BaseModel):
    variable_counts: List[int] = Field(default_factory=lambda: [4, 6, 8, 10, 12, 14])
    depth_range: List[int] = Field(default_factory=lambda: [1, 2, 3])


class OptimizationResourceRecord(BaseModel):
    n_variables: int
    depth_p: int
    qubits_allocated: int
    qubo_density: float
    circuit_depth: int
    single_qubit_gates: int
    two_qubit_gates: int
    total_gates: int
    parameter_count: int
    statevector_memory_bytes: int
    theoretical_complexity_warning: Optional[str]


class OptimizationResourceResponse(BaseModel):
    experiment_id: str
    records: List[OptimizationResourceRecord]
    scalability_summary: str
    disclaimer: str


# ── Report & Registry Schemas ─────────────────────────────────────────────────

class OptimizationResearchReport(BaseModel):
    report_id: str
    experiment_id: str
    title: str
    research_question: str
    problem_type: str
    problem_dimensions: int
    qubo_offset: float
    dataset_provenance: str
    solver_configurations: Dict[str, Any]
    qaoa_settings: Dict[str, Any]
    classical_baseline_settings: Dict[str, Any]
    best_sampled_solution: str
    best_sampled_energy: float
    expected_energy: float
    reference_energy: float
    reference_solver: str
    feasibility_analysis: Dict[str, Any]
    approximation_quality: Dict[str, Any]
    runtime_and_resources: Dict[str, Any]
    statistical_findings: Dict[str, Any]
    noise_and_sampling_findings: Dict[str, Any]
    limitations: List[str]
    outcome_verdict: str
    reproducibility_hash: str
    conclusion: str
    created_at: str


class OptimizationExperimentSummary(BaseModel):
    experiment_id: str
    timestamp: float = 0.0
    experiment_type: str
    problem_type: str
    n_variables: int
    solvers_evaluated: List[str]
    best_solver: str
    best_objective: float
    is_feasible: bool
    has_report: bool
    reproducibility_hash: str
