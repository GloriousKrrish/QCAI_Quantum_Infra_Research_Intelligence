"""
Quantum Optimization Core Engine Package.

Consolidated, scientifically validated quantum optimization infrastructure:
1. Problem Definition Engine (BinaryDecisionVariable, DecisionVariableRegister)
2. Mathematical Formulation Engine (OptimizationProblemDefinition, LinearConstraint)
3. QUBO Compiler (QUBOCompiler)
4. Ising Hamiltonian Compiler (IsingHamiltonianCompiler)
5. Quantum Circuit Builder (QAOACircuitBuilder, VQECircuitBuilder)
6. QAOA Execution Engine (QAOAExecutionEngine)
7. VQE Execution Engine (VQEExecutionEngine)
8. Classical Solver Engine (ClassicalSolverEngine)
9. Independent Solution Validator (IndependentSolutionValidator)
10. Benchmarking Engine (BenchmarkingEngine)
11. Experiment Registry (QuantumExperimentRegistry)
"""

from .schemas import (
    OptimizationSense,
    ConstraintType,
    SolverType,
    VQEAnsatzType,
    ParameterStrategyType,
    VariableDefinition,
    LinearConstraintSchema,
    ProblemDefinitionPayload,
    CompilationResultSchema,
    SolverConfigSchema,
    SolverSolutionSchema,
    ValidationResultSchema,
    BenchmarkRequestSchema,
    BenchmarkResponseSchema,
    ExperimentRecordSchema,
)
from .problem_interface import (
    BinaryDecisionVariable,
    DecisionVariableRegister,
    LinearConstraint,
    OptimizationProblemDefinition,
)
from .qubo_compiler import QUBOCompiler
from .ising_compiler import IsingHamiltonianCompiler
from .circuit_builder import (
    QAOACircuitBuilder,
    VQECircuitBuilder,
    extract_circuit_metrics,
)
from .qaoa_engine import QAOAExecutionEngine
from .vqe_engine import VQEExecutionEngine
from .classical_engine import ClassicalSolverEngine
from .solution_validator import IndependentSolutionValidator
from .benchmarking_engine import BenchmarkingEngine
from .experiment_registry import QuantumExperimentRegistry
from .portfolio_workflow import (
    CandidateParcelInput,
    IncompatibilityConstraintInput,
    LandPortfolioOptimizationRequest,
    LandPortfolioOptimizationResponse,
    QuantumLandPortfolioOptimizer,
)

from .facility_location_workflow import (
    FacilityLocationCandidateInput,
    FacilityLocationDemandInput,
    FacilityLocationOptimizationRequest,
    FacilityLocationOptimizationResponse,
    QuantumFacilityLocationOptimizer,
)
from .resource_allocation_workflow import (
    ResourceAllocationTaskInput,
    ResourceAllocationResourceInput,
    ResourceAllocationOptimizationRequest,
    ResourceAllocationOptimizationResponse,
    QuantumResourceAllocationOptimizer,
)

__all__ = [
    # Schemas
    "OptimizationSense",
    "ConstraintType",
    "SolverType",
    "VQEAnsatzType",
    "ParameterStrategyType",
    "VariableDefinition",
    "LinearConstraintSchema",
    "ProblemDefinitionPayload",
    "CompilationResultSchema",
    "SolverConfigSchema",
    "SolverSolutionSchema",
    "ValidationResultSchema",
    "BenchmarkRequestSchema",
    "BenchmarkResponseSchema",
    "ExperimentRecordSchema",
    # Problem definition
    "BinaryDecisionVariable",
    "DecisionVariableRegister",
    "LinearConstraint",
    "OptimizationProblemDefinition",
    # Compilers
    "QUBOCompiler",
    "IsingHamiltonianCompiler",
    # Circuit builders
    "QAOACircuitBuilder",
    "VQECircuitBuilder",
    "extract_circuit_metrics",
    # Execution engines
    "QAOAExecutionEngine",
    "VQEExecutionEngine",
    "ClassicalSolverEngine",
    # Validation & Benchmarking
    "IndependentSolutionValidator",
    "BenchmarkingEngine",
    "QuantumExperimentRegistry",
    # End-to-End Workflows
    "CandidateParcelInput",
    "IncompatibilityConstraintInput",
    "LandPortfolioOptimizationRequest",
    "LandPortfolioOptimizationResponse",
    "QuantumLandPortfolioOptimizer",
    "FacilityLocationCandidateInput",
    "FacilityLocationDemandInput",
    "FacilityLocationOptimizationRequest",
    "FacilityLocationOptimizationResponse",
    "QuantumFacilityLocationOptimizer",
    "ResourceAllocationTaskInput",
    "ResourceAllocationResourceInput",
    "ResourceAllocationOptimizationRequest",
    "ResourceAllocationOptimizationResponse",
    "QuantumResourceAllocationOptimizer",
]

