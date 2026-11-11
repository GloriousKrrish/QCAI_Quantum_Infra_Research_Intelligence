"""
schemas.py - Pydantic Request/Response Schemas for Quantum Kernel & QSVM Engine.

Defines API payloads for feature map introspection, pairwise fidelity,
Gram matrix construction, kernel validation, QSVM training, and benchmarks.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# ── Health & Capabilities ─────────────────────────────────────────────

class KernelHealthResponse(BaseModel):
    status: str = "OPERATIONAL"
    qiskit_version: str
    qiskit_aer_version: str
    scipy_version: str
    sklearn_version: str
    supported_feature_maps: List[str]
    supported_modes: List[str]
    supported_datasets: List[str]
    max_interactive_samples: int = 60
    hard_samples_limit: int = 150
    simulation_backend: str
    hardware_disclaimer: str


class FeatureMapItemSchema(BaseModel):
    map_type: str
    name: str
    description: str
    entanglement_supported: List[str]
    formula: str
    depth_scaling: str
    parameter_assignment: str


class FeatureMapCatalogResponse(BaseModel):
    available_feature_maps: List[FeatureMapItemSchema]
    supported_modes: List[str]
    max_qubits_interactive: int = 6
    hard_qubit_limit: int = 8


# ── Circuit Inspection ────────────────────────────────────────────────

class FeatureMapBuildRequest(BaseModel):
    map_type: str = Field(default="zz", description="'zz', 'iqp', 'pauli', or 'custom'")
    num_qubits: int = Field(default=4, ge=1, le=8)
    repetitions: int = Field(default=1, ge=1, le=4)
    entanglement: str = "linear"
    alpha: float = 1.0
    sample_input: Optional[List[float]] = None


class FeatureMapBuildResponse(BaseModel):
    map_type: str
    num_qubits: int
    repetitions: int
    circuit_depth: int
    total_gates: int
    two_qubit_gates: int
    input_dimension: int
    circuit_text_diagram: str


# ── Pairwise Fidelity ─────────────────────────────────────────────────

class PairwiseFidelityRequest(BaseModel):
    x1: List[float]
    x2: List[float]
    map_type: str = "zz"
    num_qubits: int = Field(default=4, ge=1, le=8)
    repetitions: int = 1
    entanglement: str = "linear"
    shots: Optional[int] = None  # None for statevector, int for Aer shots
    seed: Optional[int] = 42


class PairwiseFidelityResponse(BaseModel):
    fidelity: float
    mode_used: str  # 'statevector' or 'shots'
    statevector_fidelity: Optional[float] = None
    shots_fidelity: Optional[float] = None
    shots_discrepancy: Optional[float] = None
    zero_state_counts: Optional[int] = None
    total_shots: Optional[int] = None
    computation_time_ms: float


# ── Kernel Matrix ─────────────────────────────────────────────────────

class KernelMatrixRequest(BaseModel):
    features: List[List[float]]
    map_type: str = "zz"
    num_qubits: int = Field(default=4, ge=1, le=8)
    repetitions: int = 1
    entanglement: str = "linear"
    mode: str = "statevector"  # 'statevector' or 'shots'
    shots: Optional[int] = 1024
    seed: Optional[int] = 42


class KernelValidationResultSchema(BaseModel):
    is_valid: bool
    is_symmetric: bool
    symmetry_error: float
    diagonal_min: float
    diagonal_max: float
    diagonal_valid: bool
    is_psd: bool
    min_eigenvalue: float
    max_eigenvalue: float
    condition_number: Optional[float] = None
    correction_applied: bool = False
    min_eigenvalue_after_correction: Optional[float] = None
    warnings: List[str]


class KernelMatrixResponse(BaseModel):
    matrix_shape: List[int]
    mode: str
    matrix_preview: List[List[float]]
    full_matrix: Optional[List[List[float]]] = None
    validation: KernelValidationResultSchema
    unique_pairs_computed: int
    circuit_evaluations: int
    computation_time_ms: float


# ── QSVM Training & Inference ─────────────────────────────────────────

class QSVMTrainRequest(BaseModel):
    dataset_name: str = "moons"
    num_samples: int = Field(default=60, ge=10, le=150)
    noise: float = 0.1
    map_type: str = "zz"
    num_qubits: int = Field(default=4, ge=2, le=8)
    repetitions: int = 1
    entanglement: str = "linear"
    mode: str = "statevector"
    shots: Optional[int] = 1024
    C: float = Field(default=1.0, gt=0.0)
    test_split: float = Field(default=0.25, ge=0.1, le=0.4)
    regularize_kernel: bool = False
    seed: int = 42


class QSVMTrainResponse(BaseModel):
    experiment_id: str
    success: bool
    dataset_name: str
    dataset_provenance: str
    task_type: str
    num_classes: int
    train_samples: int
    test_samples: int
    num_support_vectors: int
    support_vector_ratio: float
    train_accuracy: float
    test_accuracy: float
    kernel_build_time_ms: float
    training_time_ms: float
    total_time_ms: float
    kernel_validation: KernelValidationResultSchema
    confusion_matrix: Optional[List[List[int]]] = None
    classification_report: Dict[str, Any]


class QSVMPredictRequest(BaseModel):
    features: List[List[float]]
    map_type: str = "zz"
    num_qubits: int = 4
    repetitions: int = 1
    entanglement: str = "linear"
    mode: str = "statevector"
    shots: Optional[int] = 1024


class QSVMPredictResponse(BaseModel):
    predictions: List[int]
    decision_scores: Optional[List[List[float]]] = None
    inference_time_ms: float


# ── Classical Benchmark ───────────────────────────────────────────────

class KernelBenchmarkModelEntry(BaseModel):
    model_name: str
    model_family: str  # 'Quantum' or 'Classical'
    kernel_type: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: Optional[float] = None
    training_time_ms: float
    inference_time_ms: float


class KernelBenchmarkRequest(BaseModel):
    dataset_name: str = "moons"
    num_samples: int = Field(default=60, ge=20, le=120)
    noise: float = 0.1
    map_type: str = "zz"
    num_qubits: int = Field(default=4, ge=2, le=8)
    repetitions: int = 1
    entanglement: str = "linear"
    mode: str = "statevector"
    shots: Optional[int] = 1024
    C: float = 1.0
    seed: int = 42


class KernelBenchmarkResponse(BaseModel):
    dataset_name: str
    dataset_provenance: str
    sample_count: int
    feature_count: int
    test_split: float
    models: List[KernelBenchmarkModelEntry]
    kernel_alignment: Optional[float] = None
    comparison_summary: str
    hardware_disclaimer: str

