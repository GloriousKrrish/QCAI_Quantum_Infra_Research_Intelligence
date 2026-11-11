"""
routes_quantum_benchmark.py - FastAPI Router for QX-04 Quantum Benchmark Center.

Exposes REST contracts for:
- GET    /api/quantum-benchmark/health
- GET    /api/quantum-benchmark/problem-types
- GET    /api/quantum-benchmark/hamiltonians
- GET    /api/quantum-benchmark/qml-datasets
- POST   /api/quantum-benchmark/run-comparison
- POST   /api/quantum-benchmark/qaoa-depth-study
- POST   /api/quantum-benchmark/vqe-exact
- POST   /api/quantum-benchmark/qml-comparison
- POST   /api/quantum-benchmark/circuit-scaling
- POST   /api/quantum-benchmark/noise-benchmark
- POST   /api/quantum-benchmark/statistical-analysis
- GET    /api/quantum-benchmark/experiments
- GET    /api/quantum-benchmark/experiments/{experiment_id}
- DELETE /api/quantum-benchmark/experiments/{experiment_id}
- GET    /api/quantum-benchmark/experiments/{experiment_id}/report
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

import qiskit
import qiskit_aer
import scipy
import numpy as np

from backend.app.engines.quantum_core.benchmark_center_engine import (
    BenchmarkProblemGenerator,
    BenchmarkComparisonEngine,
    QAOADepthStudyEngine,
    VQEBenchmarkEngine,
    QMLBenchmarkEngine,
    CircuitScalingEngine,
    NoiseBenchmarkEngine,
    StatisticalAnalysisEngine,
    BenchmarkExperimentRegistry,
)

router = APIRouter(prefix="/api/quantum-benchmark", tags=["Quantum Benchmark Center"])


# ============================================================================
# Pydantic Request Schemas
# ============================================================================

class AlgorithmComparisonPayload(BaseModel):
    problem_type: str = Field("max_cut", description="Problem category: max_cut, portfolio, facility_location, knapsack, logistics, energy")
    n_variables: int = Field(6, ge=3, le=14, description="Number of binary decision variables")
    qaoa_depth: int = Field(1, ge=1, le=4, description="QAOA depth p")
    shots: int = Field(2048, ge=256, le=8192, description="Measurement shot count")
    seed: int = Field(42, description="Random seed for reproducibility")
    optimizer_name: str = Field("COBYLA", description="Classical optimizer: COBYLA, SLSQP, Nelder-Mead")
    maxiter: int = Field(40, ge=10, le=100, description="Optimizer maximum iteration budget")


class QAOADepthStudyPayload(BaseModel):
    problem_type: str = Field("max_cut", description="Problem category")
    n_variables: int = Field(6, ge=3, le=12, description="Number of binary decision variables")
    depths: List[int] = Field([1, 2, 3], description="List of QAOA circuit depths p to evaluate")
    shots: int = Field(2048, ge=256, le=8192, description="Measurement shot count")
    optimizer_name: str = Field("COBYLA", description="Classical optimizer")
    maxiter: int = Field(40, ge=10, le=80, description="Optimizer maximum iteration budget")
    seeds: List[int] = Field([42, 123], description="Seeds for multi-run evaluations")


class VQEBenchmarkPayload(BaseModel):
    hamiltonian_id: str = Field("two_qubit_ising", description="Hamiltonian ID: single_qubit, two_qubit_ising, tfim_3qubit, h2_molecular_2q")
    ansatz_type: str = Field("RealAmplitudes", description="Variational ansatz: RealAmplitudes, EfficientSU2")
    reps: int = Field(1, ge=1, le=3, description="Ansatz layer repetitions")
    shots: int = Field(2048, ge=256, le=8192, description="Measurement shots")
    optimizer_name: str = Field("COBYLA", description="Classical optimizer")
    maxiter: int = Field(50, ge=10, le=100, description="Maximum iterations")
    seed: int = Field(42, description="Random seed")


class QMLBenchmarkPayload(BaseModel):
    dataset_id: str = Field("iris_binary", description="Dataset: iris_binary, two_moons, breast_cancer, pune_land")
    test_size: float = Field(0.25, ge=0.1, le=0.5, description="Test split fraction")
    seed: int = Field(42, description="Random seed")


class CircuitScalingPayload(BaseModel):
    qubits: Optional[List[int]] = Field(None, description="Qubit range to test, e.g. [2, 4, 6, 8, 10, 12]")
    depths: Optional[List[int]] = Field(None, description="Depth range, e.g. [1, 2, 3, 4]")
    shots: Optional[List[int]] = Field(None, description="Shots range, e.g. [256, 1024, 4096]")


class NoiseBenchmarkPayload(BaseModel):
    problem_type: str = Field("max_cut", description="Problem category")
    n_variables: int = Field(4, ge=3, le=8, description="Qubits/variables")
    qaoa_depth: int = Field(1, ge=1, le=2, description="QAOA depth")
    depolarizing_rates: List[float] = Field([0.001, 0.01, 0.05, 0.10], description="Depolarizing error probabilities")
    readout_error_rate: float = Field(0.03, ge=0.0, le=0.15, description="Readout assignment error")
    shots: int = Field(4096, ge=512, le=8192, description="Shots per run")
    seed: int = Field(42, description="Random seed")


class StatisticalAnalysisPayload(BaseModel):
    problem_type: str = Field("max_cut", description="Problem category")
    n_variables: int = Field(6, ge=3, le=10, description="Variables count")
    seeds: List[int] = Field([42, 123, 456, 789, 999], description="Seeds to evaluate")
    shots: int = Field(2048, ge=256, le=4096, description="Shots per evaluation")
    optimizer_name: str = Field("COBYLA", description="Optimizer")


# ============================================================================
# Endpoints
# ============================================================================

@router.get("/health", summary="Health check and engine disclosure")
async def get_health() -> Dict[str, Any]:
    return {
        "status": "healthy",
        "module": "QX-04 Quantum Benchmark Center",
        "runtime": {
            "qiskit": qiskit.__version__,
            "qiskit_aer": qiskit_aer.__version__,
            "scipy": scipy.__version__,
            "numpy": np.__version__,
        },
        "scientific_disclosure": "Genuine local Qiskit Aer AVX2 C++ emulation. Explicitly zero false claims of quantum advantage.",
        "timestamp": time.time(),
    }


@router.get("/problem-types", summary="Get supported optimization problem categories")
async def get_problem_types() -> List[Dict[str, Any]]:
    return BenchmarkProblemGenerator.get_supported_problems()


@router.get("/hamiltonians", summary="Get supported VQE Hamiltonians")
async def get_hamiltonians() -> List[Dict[str, Any]]:
    return VQEBenchmarkEngine.get_supported_hamiltonians()


@router.get("/qml-datasets", summary="Get supported Quantum ML benchmark datasets")
async def get_qml_datasets() -> List[Dict[str, Any]]:
    return QMLBenchmarkEngine.get_supported_datasets()


@router.post("/run-comparison", summary="Run multi-solver comparative benchmark")
async def run_algorithm_comparison(payload: AlgorithmComparisonPayload) -> Dict[str, Any]:
    try:
        res = BenchmarkComparisonEngine.run_comparison(
            problem_type=payload.problem_type,
            n_variables=payload.n_variables,
            qaoa_depth=payload.qaoa_depth,
            shots=payload.shots,
            seed=payload.seed,
            optimizer_name=payload.optimizer_name,
            maxiter=payload.maxiter,
        )
        # Automatically persist to experiment registry
        record = BenchmarkExperimentRegistry.save_experiment({
            "experiment_id": res["benchmark_id"],
            "benchmark_type": "algorithm_comparison",
            "problem_type": payload.problem_type,
            "num_variables": payload.n_variables,
            "best_solver": res["best_solver"],
            "ground_truth_reference": res["ground_truth_reference"],
            "results": res["results"],
            "parameters": payload.model_dump(),
        })
        res["reproducibility_hash"] = record["reproducibility_hash"]
        return res
    except Exception as err:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Comparison failed: {err}")


@router.post("/qaoa-depth-study", summary="Run QAOA depth and parameter study")
async def run_qaoa_depth_study(payload: QAOADepthStudyPayload) -> Dict[str, Any]:
    try:
        res = QAOADepthStudyEngine.run_depth_study(
            problem_type=payload.problem_type,
            n_variables=payload.n_variables,
            depths=payload.depths,
            shots=payload.shots,
            optimizer_name=payload.optimizer_name,
            maxiter=payload.maxiter,
            seeds=payload.seeds,
        )
        # Persist
        record = BenchmarkExperimentRegistry.save_experiment({
            "experiment_id": res["study_id"],
            "benchmark_type": "qaoa_depth_study",
            "problem_type": payload.problem_type,
            "num_variables": payload.n_variables,
            "best_solver": f"QAOA (best depth p={payload.depths[-1]})",
            "results": res["depth_comparisons"],
            "parameters": payload.model_dump(),
        })
        res["reproducibility_hash"] = record["reproducibility_hash"]
        return res
    except Exception as err:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"QAOA depth study failed: {err}")


@router.post("/vqe-exact", summary="Run VQE vs exact numerical diagonalization")
async def run_vqe_exact(payload: VQEBenchmarkPayload) -> Dict[str, Any]:
    try:
        res = VQEBenchmarkEngine.run_vqe_benchmark(
            hamiltonian_id=payload.hamiltonian_id,
            ansatz_type=payload.ansatz_type,
            reps=payload.reps,
            shots=payload.shots,
            optimizer_name=payload.optimizer_name,
            maxiter=payload.maxiter,
            seed=payload.seed,
        )
        record = BenchmarkExperimentRegistry.save_experiment({
            "experiment_id": res["benchmark_id"],
            "benchmark_type": "vqe_vs_exact",
            "problem_type": payload.hamiltonian_id,
            "num_variables": res["hamiltonian"]["num_qubits"],
            "best_solver": "scipy.linalg.eigh",
            "results": [res["vqe_results"]],
            "parameters": payload.model_dump(),
        })
        res["reproducibility_hash"] = record["reproducibility_hash"]
        return res
    except Exception as err:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"VQE benchmark failed: {err}")


@router.post("/qml-comparison", summary="Run Quantum ML vs Classical ML comparative benchmark")
async def run_qml_comparison(payload: QMLBenchmarkPayload) -> Dict[str, Any]:
    try:
        res = QMLBenchmarkEngine.run_qml_comparison(
            dataset_id=payload.dataset_id,
            test_size=payload.test_size,
            seed=payload.seed,
        )
        record = BenchmarkExperimentRegistry.save_experiment({
            "experiment_id": res["benchmark_id"],
            "benchmark_type": "qml_comparison",
            "problem_type": payload.dataset_id,
            "num_variables": res["split_info"]["num_features"],
            "best_solver": res["best_accuracy_model"],
            "results": res["models"],
            "parameters": payload.model_dump(),
        })
        res["reproducibility_hash"] = record["reproducibility_hash"]
        return res
    except Exception as err:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"QML comparison failed: {err}")


@router.post("/circuit-scaling", summary="Run quantum circuit scaling laboratory benchmark")
async def run_circuit_scaling(payload: CircuitScalingPayload) -> Dict[str, Any]:
    try:
        res = CircuitScalingEngine.run_scaling_benchmark(
            qubit_range=payload.qubits,
            depth_range=payload.depths,
            shot_range=payload.shots,
        )
        return res
    except Exception as err:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Circuit scaling failed: {err}")


@router.post("/noise-benchmark", summary="Run Aer noise model benchmark")
async def run_noise_benchmark(payload: NoiseBenchmarkPayload) -> Dict[str, Any]:
    try:
        res = NoiseBenchmarkEngine.run_noise_benchmark(
            problem_type=payload.problem_type,
            n_variables=payload.n_variables,
            qaoa_depth=payload.qaoa_depth,
            depolarizing_rates=payload.depolarizing_rates,
            readout_error_rate=payload.readout_error_rate,
            shots=payload.shots,
            seed=payload.seed,
        )
        return res
    except Exception as err:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Noise benchmark failed: {err}")


@router.post("/statistical-analysis", summary="Run multi-seed statistical significance analysis")
async def run_statistical_analysis(payload: StatisticalAnalysisPayload) -> Dict[str, Any]:
    try:
        res = StatisticalAnalysisEngine.evaluate_statistics(
            problem_type=payload.problem_type,
            n_variables=payload.n_variables,
            seeds=payload.seeds,
            shots=payload.shots,
            optimizer_name=payload.optimizer_name,
        )
        return res
    except Exception as err:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Statistical analysis failed: {err}")


@router.get("/experiments", summary="List persistent benchmark experiments")
async def list_experiments(
    limit: int = Query(50, ge=1, le=100),
    problem_type: Optional[str] = Query(None),
) -> List[Dict[str, Any]]:
    return BenchmarkExperimentRegistry.list_experiments(limit=limit, problem_type=problem_type)


@router.get("/experiments/{experiment_id}", summary="Get persistent benchmark experiment by ID")
async def get_experiment(experiment_id: str) -> Dict[str, Any]:
    record = BenchmarkExperimentRegistry.get_experiment(experiment_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Experiment '{experiment_id}' not found")
    return record


@router.delete("/experiments/{experiment_id}", summary="Delete persistent benchmark experiment")
async def delete_experiment(experiment_id: str) -> Dict[str, Any]:
    success = BenchmarkExperimentRegistry.delete_experiment(experiment_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Experiment '{experiment_id}' not found")
    return {"deleted": True, "experiment_id": experiment_id}


@router.get("/experiments/{experiment_id}/report", summary="Generate scientific markdown report")
async def get_experiment_report(experiment_id: str) -> Dict[str, Any]:
    report_md = BenchmarkExperimentRegistry.generate_markdown_report(experiment_id)
    return {
        "experiment_id": experiment_id,
        "markdown": report_md,
    }
