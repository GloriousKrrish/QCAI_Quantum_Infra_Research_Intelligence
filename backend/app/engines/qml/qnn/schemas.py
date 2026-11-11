"""
schemas.py - Pydantic Request/Response Schemas for Quantum Neural Network (QNN) Engine.

Defines API payloads for architecture definitions, training jobs, predictions,
benchmarks, and experiment tracking in Quantum Estate X Phase 05.3.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# ── Health & Capabilities ─────────────────────────────────────────────

class QNNHealthResponse(BaseModel):
    status: str = "OPERATIONAL"
    qiskit_version: str
    qiskit_aer_version: str
    scipy_version: str
    sklearn_version: str
    supported_tasks: List[str]
    supported_layer_types: List[str]
    supported_optimizers: List[str]
    supported_observables: List[str]
    supported_datasets: List[str]
    simulation_backend: str
    hardware_disclaimer: str


class LayerItemSchema(BaseModel):
    layer_type: str
    description: str
    trainable_parameters_per_layer: str
    entanglement_supported: List[str]
    default_rotations: List[str]
    hardware_efficiency_score: float


class ArchitectureListResponse(BaseModel):
    available_layers: List[LayerItemSchema]
    supported_tasks: List[str]
    supported_activations: List[str]
    max_qubits_interactive: int = 6
    hard_qubit_limit: int = 8


class ObservableItemSchema(BaseModel):
    name: str
    formula: str
    eigenvalues: List[float]
    description: str


class ObservableListResponse(BaseModel):
    single_qubit_observables: List[ObservableItemSchema]
    multi_qubit_strings: List[ObservableItemSchema]
    measurement_modes: List[str]


# ── Circuit Inspection ────────────────────────────────────────────────

class QuantumLayerSpec(BaseModel):
    layer_type: str = "hardware_efficient"
    num_layers: int = 1
    rotation_gates: List[str] = ["ry", "rz"]
    entanglement: str = "linear"


class QNNCircuitBuildRequest(BaseModel):
    num_qubits: int = Field(default=4, ge=1, le=8)
    input_dim: int = Field(default=4, ge=1, le=8)
    encoding_type: str = "angle_ry"
    quantum_layers: List[QuantumLayerSpec] = [QuantumLayerSpec()]
    observables: List[str] = ["Z0", "Z1"]
    sample_input: Optional[List[float]] = None


class QNNCircuitBuildResponse(BaseModel):
    num_qubits: int
    circuit_depth: int
    gate_count: int
    two_qubit_gates: int
    trainable_quantum_parameters: int
    classical_parameters: int
    total_trainable_parameters: int
    observables: List[str]
    circuit_text_diagram: str
    qasm_preview: Optional[str] = None


# ── Training & Telemetry ──────────────────────────────────────────────

class TrainingIterationRecord(BaseModel):
    iteration: int
    train_loss: float
    val_loss: Optional[float] = None
    train_metric: float  # accuracy for classification, R2/MSE for regression
    val_metric: Optional[float] = None
    elapsed_ms: float


class QNNTrainRequest(BaseModel):
    task_type: str = Field(default="binary_classification", description="'binary_classification', 'multiclass_classification', or 'regression'")
    dataset_name: str = Field(default="moons", description="moons, circles, multiclass_blobs, nonlinear_sine, pune_land_suitability, infrastructure_risk_multiclass, commercial_property_valuation")
    num_samples: int = Field(default=120, ge=20, le=500)
    noise: float = Field(default=0.1, ge=0.0, le=1.0)
    num_qubits: int = Field(default=4, ge=1, le=8)
    quantum_layer_type: str = "hardware_efficient"
    num_layers: int = Field(default=1, ge=1, le=4)
    rotation_gates: List[str] = ["ry", "rz"]
    entanglement: str = "linear"
    observables: List[str] = ["Z0", "Z1"]
    shots: Optional[int] = None
    optimizer: str = "Adam"
    max_iter: int = Field(default=35, ge=5, le=100)
    learning_rate: float = Field(default=0.05, ge=0.001, le=1.0)
    batch_size: Optional[int] = None
    early_stopping: bool = True
    patience: int = 8
    gradient_method: str = "parameter_shift"
    test_split: float = Field(default=0.25, ge=0.1, le=0.4)
    seed: int = 42


class QNNTrainResponse(BaseModel):
    experiment_id: str
    success: bool
    status: str
    task_type: str
    dataset_name: str
    dataset_provenance: str
    total_iterations: int
    final_train_loss: float
    final_val_loss: Optional[float]
    final_train_metric: float
    final_val_metric: Optional[float]
    metric_name: str
    quantum_evaluations: int
    total_training_time_ms: float
    best_weights: List[float]
    history: List[TrainingIterationRecord]
    metrics_summary: Dict[str, Any]
    confusion_matrix: Optional[List[List[int]]] = None


# ── Inference ─────────────────────────────────────────────────────────

class QNNPredictRequest(BaseModel):
    task_type: str = "binary_classification"
    features: List[List[float]]
    weights: Optional[List[float]] = None
    num_qubits: int = 4
    quantum_layer_type: str = "hardware_efficient"
    num_layers: int = 1
    observables: List[str] = ["Z0", "Z1"]
    shots: Optional[int] = None


class QNNPredictResponse(BaseModel):
    predictions: List[Any]  # class indices (int) or continuous values (float)
    probabilities: Optional[List[List[float]]] = None
    expectation_values: List[List[float]]
    inference_time_ms: float


# ── Classical Benchmark ───────────────────────────────────────────────

class BenchmarkModelEntrySchema(BaseModel):
    model_name: str
    model_family: str  # 'Quantum' or 'Classical'
    primary_metric: float
    primary_metric_name: str
    loss: float
    additional_metrics: Dict[str, float]
    training_time_ms: float
    inference_time_ms: float


class QNNBenchmarkRequest(BaseModel):
    task_type: str = "binary_classification"
    dataset_name: str = "moons"
    num_samples: int = Field(default=120, ge=30, le=400)
    noise: float = 0.1
    num_qubits: int = 4
    num_layers: int = 1
    quantum_layer_type: str = "hardware_efficient"
    observables: List[str] = ["Z0", "Z1"]
    qnn_max_iter: int = 30
    seed: int = 42


class QNNBenchmarkResponse(BaseModel):
    task_type: str
    dataset_name: str
    dataset_provenance: str
    sample_count: int
    feature_count: int
    test_split: float
    models: List[BenchmarkModelEntrySchema]
    comparison_summary: str
    hardware_disclaimer: str

