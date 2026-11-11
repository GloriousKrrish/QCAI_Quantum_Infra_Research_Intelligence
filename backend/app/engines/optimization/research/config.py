"""
config.py - Scientific Configuration Contracts for Quantum Optimization Research.

Phase 05.7 Quantum Optimization Research & Benchmarking:
Defines configurations for problem scaling, QAOA depth studies, finite-shot sampling,
penalty and constraint sensitivity, multi-solver comparison, and noise robustness.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any


class OptimizationProblemType(str, Enum):
    PORTFOLIO = "portfolio"
    KNAPSACK = "knapsack"
    FACILITY_LOCATION = "facility_location"
    RESOURCE_ALLOCATION = "resource_allocation"


class OptimizationSolverType(str, Enum):
    QAOA = "qaoa"
    BRUTE_FORCE = "exact_brute_force"
    HIGHS_MILP = "highs_milp"
    GREEDY = "greedy"
    SIMULATED_ANNEALING = "simulated_annealing"


class QAOAStrategyType(str, Enum):
    LINEAR_RAMP = "linear_ramp"
    RANDOM = "random"
    FOURIER = "fourier"


class OptimizationNoiseType(str, Enum):
    DEPOLARIZING = "depolarizing"
    BIT_FLIP = "bit_flip"
    PHASE_FLIP = "phase_flip"
    READOUT_ERROR = "readout_error"


@dataclass
class InstanceConfig:
    """Configuration for controlled combinatorial problem instances."""
    problem_type: OptimizationProblemType = OptimizationProblemType.PORTFOLIO
    n_variables: int = 6
    capacity_or_budget: float = 30.0
    seed: int = 42
    provenance: str = "SYNTHETIC_CONTROLLED"
    penalty_multiplier: Optional[float] = None
    extra_params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ScalingStudyConfig:
    """Configuration for problem-size scalability benchmarks."""
    problem_type: OptimizationProblemType = OptimizationProblemType.PORTFOLIO
    variable_counts: List[int] = field(default_factory=lambda: [4, 6, 8, 10, 12])
    solvers: List[OptimizationSolverType] = field(default_factory=lambda: [
        OptimizationSolverType.BRUTE_FORCE,
        OptimizationSolverType.HIGHS_MILP,
        OptimizationSolverType.QAOA,
        OptimizationSolverType.SIMULATED_ANNEALING,
    ])
    qaoa_depth: int = 1
    shots: int = 1024
    seed: int = 42


@dataclass
class QAOADepthConfig:
    """Configuration for QAOA depth p and parameter initialization studies."""
    problem_type: OptimizationProblemType = OptimizationProblemType.PORTFOLIO
    n_variables: int = 6
    depth_range: List[int] = field(default_factory=lambda: [1, 2, 3])
    strategies: List[QAOAStrategyType] = field(default_factory=lambda: [
        QAOAStrategyType.LINEAR_RAMP,
        QAOAStrategyType.RANDOM,
        QAOAStrategyType.FOURIER,
    ])
    optimizer_name: str = "COBYLA"
    maxiter: int = 35
    shots: int = 2048
    seed: int = 42


@dataclass
class ShotAnalysisConfig:
    """Configuration for finite-shot measurement sensitivity experiments."""
    problem_type: OptimizationProblemType = OptimizationProblemType.PORTFOLIO
    n_variables: int = 6
    depth_p: int = 1
    shot_counts: List[int] = field(default_factory=lambda: [128, 256, 512, 1024, 2048, 4096])
    seed: int = 42
    n_trials_per_shot: int = 3


@dataclass
class PenaltyAnalysisConfig:
    """Configuration for QUBO penalty coefficient sweeps."""
    problem_type: OptimizationProblemType = OptimizationProblemType.PORTFOLIO
    n_variables: int = 6
    penalty_factors: List[float] = field(default_factory=lambda: [0.5, 1.0, 2.0, 5.0, 10.0, 25.0])
    solver: OptimizationSolverType = OptimizationSolverType.QAOA
    qaoa_depth: int = 1
    shots: int = 1024
    seed: int = 42


@dataclass
class SolverComparisonConfig:
    """Configuration for head-to-head multi-solver benchmarks."""
    problem_type: OptimizationProblemType = OptimizationProblemType.PORTFOLIO
    n_variables: int = 8
    solvers: List[OptimizationSolverType] = field(default_factory=lambda: [
        OptimizationSolverType.BRUTE_FORCE,
        OptimizationSolverType.HIGHS_MILP,
        OptimizationSolverType.GREEDY,
        OptimizationSolverType.SIMULATED_ANNEALING,
        OptimizationSolverType.QAOA,
    ])
    qaoa_depth: int = 1
    shots: int = 2048
    seed: int = 42
    n_seeds: int = 3


@dataclass
class SolutionDistributionConfig:
    """Configuration for empirical measurement distribution and energy profiling."""
    problem_type: OptimizationProblemType = OptimizationProblemType.PORTFOLIO
    n_variables: int = 6
    qaoa_depth: int = 1
    shots: int = 2048
    seed: int = 42
    top_k: int = 16


@dataclass
class OptimizationNoiseConfig:
    """Configuration for simulated Aer noise channel degradation studies."""
    problem_type: OptimizationProblemType = OptimizationProblemType.PORTFOLIO
    n_variables: int = 6
    qaoa_depth: int = 1
    noise_types: List[OptimizationNoiseType] = field(default_factory=lambda: [
        OptimizationNoiseType.DEPOLARIZING,
        OptimizationNoiseType.BIT_FLIP,
        OptimizationNoiseType.READOUT_ERROR,
    ])
    noise_strengths: List[float] = field(default_factory=lambda: [0.0, 0.01, 0.03, 0.05])
    shots: int = 1024
    seed: int = 42


@dataclass
class OptimizationResourceConfig:
    """Configuration for algorithmic resource profiling and complexity estimation."""
    variable_counts: List[int] = field(default_factory=lambda: [4, 6, 8, 10, 12, 14])
    depth_range: List[int] = field(default_factory=lambda: [1, 2, 3])

