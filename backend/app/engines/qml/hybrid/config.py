"""
config.py - Configuration Dataclasses for Advanced Hybrid Quantum Learning Framework.

Defines schemas, enumerations, and configuration containers for hybrid quantum-classical
pipelines, layers, optimizers, transfer learning, and ensemble architectures.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Any, Optional, Tuple


class HybridTaskType(str, Enum):
    BINARY_CLASSIFICATION = "binary_classification"
    MULTICLASS_CLASSIFICATION = "multiclass_classification"
    REGRESSION = "regression"


class HybridArchitectureType(str, Enum):
    CLASSICAL_TO_QUANTUM = "classical_to_quantum"       # Architecture A
    QUANTUM_FEATURE_EXTRACTOR = "quantum_feature_extractor" # Architecture B
    DEEP_HYBRID_NETWORK = "deep_hybrid_network"         # Architecture C
    QUANTUM_KERNEL_CLASSICAL = "quantum_kernel_classical"   # Architecture D
    HYBRID_ENSEMBLE = "hybrid_ensemble"                 # Architecture E


class ClassicalLayerType(str, Enum):
    PREPROCESSING = "preprocessing"
    DENSE = "dense"
    DROPOUT = "dropout"
    BATCH_NORM = "batch_norm"
    OUTPUT = "output"


class QuantumComponentType(str, Enum):
    ENCODING = "encoding"
    VARIATIONAL_LAYER = "variational_layer"
    MEASUREMENT = "measurement"
    FIDELITY_KERNEL = "fidelity_kernel"


class OptimizerType(str, Enum):
    ADAM = "Adam"
    COBYLA = "COBYLA"
    L_BFGS_B = "L-BFGS-B"
    SLSQP = "SLSQP"


class LossFunctionType(str, Enum):
    BINARY_CROSS_ENTROPY = "binary_cross_entropy"
    CATEGORICAL_CROSS_ENTROPY = "categorical_cross_entropy"
    MEAN_SQUARED_ERROR = "mean_squared_error"
    MEAN_ABSOLUTE_ERROR = "mean_absolute_error"


class ActivationType(str, Enum):
    LINEAR = "linear"
    SIGMOID = "sigmoid"
    TANH = "tanh"
    RELU = "relu"
    LEAKY_RELU = "leaky_relu"
    SOFTMAX = "softmax"


@dataclass
class ClassicalLayerConfig:
    """Configuration for a classical neural layer or preprocessor."""
    layer_type: ClassicalLayerType = ClassicalLayerType.DENSE
    in_features: int = 4
    out_features: int = 4
    activation: ActivationType = ActivationType.RELU
    dropout_rate: float = 0.0
    use_bias: bool = True
    preprocessing_method: Optional[str] = None  # "standardize", "minmax", "pca"
    pca_components: Optional[int] = None


@dataclass
class QuantumLayerConfig:
    """Configuration for a quantum layer, ansatz, or measurement operator."""
    component_type: QuantumComponentType = QuantumComponentType.VARIATIONAL_LAYER
    layer_type: str = "hardware_efficient"  # "hardware_efficient", "strongly_entangling", "single_qubit_neuron", "multi_qubit_neuron"
    num_qubits: int = 4
    num_layers: int = 1
    rotation_gates: List[str] = field(default_factory=lambda: ["ry", "rz"])
    entanglement: str = "linear"  # "linear", "circular", "full"
    encoding_type: str = "angle"  # "angle", "amplitude", "iqp"
    observables: List[str] = field(default_factory=lambda: ["Z0", "Z1"])
    shots: Optional[int] = None  # None for exact statevector, int for finite Aer shots
    trainable: bool = True  # Can be frozen for transfer learning


@dataclass
class PipelineStageConfig:
    """Single stage in a composite hybrid learning pipeline."""
    stage_id: str
    stage_type: str  # "classical" or "quantum"
    classical_config: Optional[ClassicalLayerConfig] = None
    quantum_config: Optional[QuantumLayerConfig] = None


@dataclass
class HybridArchitectureConfig:
    """Complete specification of a composable hybrid architecture."""
    architecture_type: HybridArchitectureType = HybridArchitectureType.CLASSICAL_TO_QUANTUM
    task_type: HybridTaskType = HybridTaskType.BINARY_CLASSIFICATION
    input_dim: int = 4
    output_dim: int = 2
    stages: List[PipelineStageConfig] = field(default_factory=list)
    classical_downstream_model: Optional[str] = None  # For Arch B & D: "logistic_regression", "linear_svm", "rbf_svm", "random_forest", "mlp", "ridge"
    ensemble_models: List[str] = field(default_factory=list)  # For Arch E
    ensemble_weights: Optional[List[float]] = None
    ensemble_voting: str = "soft"  # "soft" (probability average) or "hard" (majority vote)


@dataclass
class HybridTrainingConfig:
    """Hyperparameters and controls for training hybrid quantum-classical networks."""
    optimizer: OptimizerType = OptimizerType.ADAM
    learning_rate: float = 0.02
    max_iter: int = 100
    batch_size: Optional[int] = None  # None for full batch
    loss_function: LossFunctionType = LossFunctionType.BINARY_CROSS_ENTROPY
    gradient_method: str = "parameter_shift"  # "parameter_shift", "finite_difference"
    gradient_clip_norm: Optional[float] = 5.0
    early_stopping: bool = True
    patience: int = 10
    min_delta: float = 1e-4
    seed: int = 42
    test_split: float = 0.25
    validation_split: float = 0.20
    regularization_l2: float = 0.001


@dataclass
class TransferLearningConfig:
    """Configuration for quantum transfer learning and representation fine-tuning."""
    freeze_quantum_layers: bool = True
    fine_tune_layers: List[int] = field(default_factory=list)  # Layer indices to unfreeze
    fine_tune_learning_rate: float = 0.005
    fine_tune_iterations: int = 30
    downstream_classifier: str = "logistic_regression"  # "logistic_regression", "linear_svm", "rbf_svm", "mlp"
    source_dataset: str = "moons"
    target_dataset: str = "pune_land_suitability"
    seed: int = 42


@dataclass
class ResourceEstimationLimits:
    """Local simulation constraints and warning thresholds."""
    max_interactive_qubits: int = 6
    hard_qubit_limit: int = 8
    max_circuit_depth_warn: int = 40
    max_total_parameters_warn: int = 150
    max_shots_per_eval_warn: int = 4096
    max_samples_interactive: int = 80
    hard_samples_limit: int = 200

