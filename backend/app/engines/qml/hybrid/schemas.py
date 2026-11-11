"""
schemas.py - Pydantic Request/Response Schemas for Advanced Hybrid QML Framework.

Defines serialized payloads for pipeline composition, resource estimation,
hybrid training, transfer learning, and comprehensive multi-model benchmarking.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# ── Health & Catalog ──────────────────────────────────────────────────

class HybridHealthResponse(BaseModel):
    status: str = "OPERATIONAL"
    qiskit_version: str
    qiskit_aer_version: str
    scipy_version: str
    sklearn_version: str
    supported_architectures: List[str]
    supported_optimizers: List[str]
    supported_tasks: List[str]
    max_interactive_qubits: int = 6
    hard_qubit_limit: int = 8
    simulation_backend: str
    hardware_disclaimer: str


class ArchitectureCatalogItem(BaseModel):
    architecture_id: str
    name: str
    description: str
    mathematical_pipeline: str
    supported_tasks: List[str]
    trainable_parameters: str
    downstream_options: Optional[List[str]] = None


class ArchitectureCatalogResponse(BaseModel):
    available_architectures: List[ArchitectureCatalogItem]
    supported_classical_layers: List[str]
    supported_quantum_layers: List[str]
    supported_activations: List[str]
    supported_observables: List[str]


# ── Architecture Validation & Resource Estimation ────────────────────

class ClassicalLayerSpec(BaseModel):
    layer_type: str = "dense"  # "preprocessing", "dense", "dropout", "batch_norm", "output"
    in_features: int = 4
    out_features: int = 4
    activation: str = "relu"
    dropout_rate: float = 0.0
    use_bias: bool = True
    preprocessing_method: Optional[str] = None


class QuantumLayerSpec(BaseModel):
    component_type: str = "variational_layer"
    layer_type: str = "hardware_efficient"
    num_qubits: int = 4
    num_layers: int = 1
    rotation_gates: List[str] = Field(default_factory=lambda: ["ry", "rz"])
    entanglement: str = "linear"
    encoding_type: str = "angle"
    observables: List[str] = Field(default_factory=lambda: ["Z0", "Z1"])
    shots: Optional[int] = None
    trainable: bool = True


class PipelineStageSpec(BaseModel):
    stage_id: str
    stage_type: str  # "classical" or "quantum"
    classical_config: Optional[ClassicalLayerSpec] = None
    quantum_config: Optional[QuantumLayerSpec] = None


class HybridPipelineValidateRequest(BaseModel):
    architecture_type: str = "classical_to_quantum"
    task_type: str = "binary_classification"
    input_dim: int = 4
    output_dim: int = 2
    stages: List[PipelineStageSpec] = Field(default_factory=list)


class HybridPipelineValidateResponse(BaseModel):
    is_valid: bool
    architecture_type: str
    task_type: str
    total_stages: int
    dimensional_flow: List[str]
    errors: List[str]
    warnings: List[str]


class ResourceEstimateRequest(BaseModel):
    architecture_type: str = "classical_to_quantum"
    input_dim: int = 4
    output_dim: int = 2
    stages: List[PipelineStageSpec] = Field(default_factory=list)
    sample_count: int = 60
    max_iter: int = 50
    shots: Optional[int] = None


class ResourceEstimateResponse(BaseModel):
    num_qubits: int
    circuit_depth: int
    total_quantum_gates: int
    two_qubit_gates: int
    trainable_quantum_parameters: int
    classical_parameters: int
    total_trainable_parameters: int
    circuit_evaluations_per_epoch: int
    total_estimated_circuit_evaluations: int
    estimated_memory_mb: float
    simulation_complexity_level: str  # "Light", "Moderate", "Heavy", "Critical"
    warnings: List[str]
    recommendations: List[str]


# ── Training & Inference ──────────────────────────────────────────────

class HybridTrainRequest(BaseModel):
    architecture_type: str = "classical_to_quantum"
    task_type: str = "binary_classification"
    dataset_name: str = "moons"
    num_samples: int = Field(default=60, ge=10, le=200)
    noise: float = 0.1
    input_dim: int = 2
    output_dim: int = 2
    stages: Optional[List[PipelineStageSpec]] = None
    classical_downstream_model: Optional[str] = None
    optimizer: str = "Adam"
    learning_rate: float = 0.02
    max_iter: int = Field(default=60, ge=5, le=300)
    batch_size: Optional[int] = None
    shots: Optional[int] = None
    early_stopping: bool = True
    patience: int = 8
    test_split: float = 0.25
    seed: int = 42


class TrainingIterationRecord(BaseModel):
    iteration: int
    train_loss: float
    val_loss: Optional[float] = None
    train_metric: float
    val_metric: Optional[float] = None
    elapsed_ms: float


class HybridTrainResponse(BaseModel):
    experiment_id: str
    success: bool
    status: str
    architecture_type: str
    task_type: str
    dataset_name: str
    dataset_provenance: str
    train_samples: int
    test_samples: int
    total_iterations: int = 0
    final_train_loss: float
    final_val_loss: Optional[float] = None
    final_train_metric: float
    final_test_metric: float
    metric_name: str
    quantum_evaluations_count: int
    total_training_time_ms: float
    quantum_parameters_count: int
    classical_parameters_count: int
    history: List[TrainingIterationRecord]
    confusion_matrix: Optional[List[List[int]]] = None
    classification_report: Optional[Dict[str, Any]] = None
    regression_metrics: Optional[Dict[str, float]] = None


class HybridPredictRequest(BaseModel):
    features: List[List[float]]
    experiment_id: Optional[str] = None
    architecture_type: Optional[str] = None


class HybridPredictResponse(BaseModel):
    predictions: List[Any]
    probabilities: Optional[List[List[float]]] = None
    extracted_quantum_features: Optional[List[List[float]]] = None
    inference_time_ms: float


# ── Transfer Learning ─────────────────────────────────────────────────

class TransferLearningRequest(BaseModel):
    source_dataset: str = "moons"
    target_dataset: str = "pune_land_suitability"
    num_samples: int = Field(default=60, ge=20, le=150)
    freeze_quantum_layers: bool = True
    fine_tune_layers: List[int] = Field(default_factory=list)
    downstream_classifier: str = "logistic_regression"  # "logistic_regression", "linear_svm", "rbf_svm", "mlp"
    fine_tune_iterations: int = 25
    seed: int = 42


class TransferLearningResponse(BaseModel):
    experiment_id: str
    source_dataset: str
    source_provenance: str
    target_dataset: str
    target_provenance: str
    downstream_classifier: str
    quantum_parameters_frozen: int
    quantum_parameters_fine_tuned: int
    target_train_accuracy: float
    target_test_accuracy: float
    baseline_scratch_accuracy: float
    pure_classical_accuracy: float
    transfer_advantage_delta: float
    scientific_summary: str
    execution_time_ms: float


# ── Multi-Model Comparative Benchmarking ──────────────────────────────

class HybridBenchmarkModelEntry(BaseModel):
    model_name: str
    model_family: str  # "Classical", "Pure Quantum (VQC/QNN/QSVM)", "Hybrid (Phase 05.5)"
    primary_metric_name: str
    primary_metric_value: float
    loss: Optional[float] = None
    f1_score: Optional[float] = None
    roc_auc: Optional[float] = None
    r2_score: Optional[float] = None
    qubits_used: int
    circuit_depth: int
    parameter_count: int
    training_time_ms: float
    inference_time_ms: float
    circuit_evaluations: int


class HybridBenchmarkRequest(BaseModel):
    dataset_name: str = "moons"
    task_type: str = "binary_classification"
    num_samples: int = Field(default=50, ge=20, le=120)
    noise: float = 0.1
    include_classical: bool = True
    include_prior_quantum: bool = True
    include_hybrid: bool = True
    num_qubits: int = 4
    seed: int = 42


class HybridBenchmarkResponse(BaseModel):
    dataset_name: str
    dataset_provenance: str
    task_type: str
    sample_count: int
    feature_count: int
    test_split: float
    models: List[HybridBenchmarkModelEntry]
    best_model_name: str
    best_model_family: str
    scientific_summary: str
    hardware_disclaimer: str


# ── Historical Experiment Ledger ──────────────────────────────────────

class HybridExperimentSummary(BaseModel):
    experiment_id: str
    timestamp: float
    architecture_type: str
    task_type: str
    dataset_name: str
    dataset_provenance: str
    test_metric: float
    metric_name: str
    total_time_ms: float
