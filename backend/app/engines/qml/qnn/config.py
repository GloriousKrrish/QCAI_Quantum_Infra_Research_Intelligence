"""
config.py - Configuration Contracts for Quantum Neural Network (QNN) Engine.

Defines architectural, layer, measurement, and optimization hyperparameters
for the Quantum Estate X Phase 05.3 Quantum Neural Network Framework.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any


class QNNTaskType(str, Enum):
    BINARY_CLASSIFICATION = "binary_classification"
    MULTICLASS_CLASSIFICATION = "multiclass_classification"
    REGRESSION = "regression"


class QuantumLayerType(str, Enum):
    SINGLE_QUBIT_NEURON = "single_qubit_neuron"
    MULTI_QUBIT_NEURON = "multi_qubit_neuron"
    HARDWARE_EFFICIENT = "hardware_efficient"
    STRONGLY_ENTANGLING = "strongly_entangling"


class PostActivation(str, Enum):
    IDENTITY = "identity"
    LINEAR = "linear"
    RELU = "relu"
    TANH = "tanh"
    SIGMOID = "sigmoid"
    SOFTMAX = "softmax"


@dataclass
class QuantumLayerConfig:
    """Configuration for an individual quantum neural layer."""
    layer_type: str = "hardware_efficient"  # 'single_qubit_neuron', 'multi_qubit_neuron', 'hardware_efficient', 'strongly_entangling'
    num_qubits: int = 4
    num_layers: int = 1
    rotation_gates: List[str] = field(default_factory=lambda: ["ry", "rz"])
    entanglement: str = "linear"  # 'linear', 'circular', 'full'
    seed: Optional[int] = 42

    def to_dict(self) -> Dict[str, Any]:
        return {
            "layer_type": self.layer_type,
            "num_qubits": self.num_qubits,
            "num_layers": self.num_layers,
            "rotation_gates": self.rotation_gates,
            "entanglement": self.entanglement,
            "seed": self.seed,
        }


@dataclass
class MeasurementConfig:
    """Configuration for multi-observable quantum expectation value extraction."""
    observables: List[str] = field(default_factory=lambda: ["Z0", "Z1"])
    shots: Optional[int] = None  # None for exact statevector; int for shot sampling
    seed: Optional[int] = 42

    def to_dict(self) -> Dict[str, Any]:
        return {
            "observables": self.observables,
            "shots": self.shots,
            "seed": self.seed,
        }


@dataclass
class HybridArchitectureConfig:
    """Configuration for hybrid quantum-classical neural network architecture."""
    task_type: str = "binary_classification"  # 'binary_classification', 'multiclass_classification', 'regression'
    input_dim: int = 4
    num_qubits: int = 4
    encoding_type: str = "angle_ry"  # from EncodingRegistry: 'angle_ry', 'angle_rx', 'angle_rz', 'iqp'
    quantum_layers: List[QuantumLayerConfig] = field(default_factory=lambda: [QuantumLayerConfig()])
    observables: List[str] = field(default_factory=lambda: ["Z0", "Z1"])
    shots: Optional[int] = None
    use_classical_pre: bool = False
    pre_hidden_dim: Optional[int] = None
    use_classical_post: bool = True
    post_hidden_dim: Optional[int] = None
    num_classes: int = 2  # 2 for binary, C for multiclass, 1 for regression
    post_activation: str = "sigmoid"  # 'sigmoid', 'softmax', 'linear', 'relu', 'tanh'
    seed: Optional[int] = 42

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_type": self.task_type,
            "input_dim": self.input_dim,
            "num_qubits": self.num_qubits,
            "encoding_type": self.encoding_type,
            "quantum_layers": [layer.to_dict() for layer in self.quantum_layers],
            "observables": self.observables,
            "shots": self.shots,
            "use_classical_pre": self.use_classical_pre,
            "pre_hidden_dim": self.pre_hidden_dim,
            "use_classical_post": self.use_classical_post,
            "post_hidden_dim": self.post_hidden_dim,
            "num_classes": self.num_classes,
            "post_activation": self.post_activation,
            "seed": self.seed,
        }


@dataclass
class TrainingConfig:
    """Hyperparameters for classical parameter optimization loop."""
    optimizer: str = "Adam"  # 'Adam', 'COBYLA', 'L-BFGS-B'
    max_iter: int = 40
    learning_rate: float = 0.05
    batch_size: Optional[int] = None  # None = full batch
    loss_function: str = "auto"  # 'auto', 'bce', 'ce', 'mse', 'mae'
    gradient_method: str = "parameter_shift"  # 'parameter_shift', 'finite_difference'
    fd_epsilon: float = 1e-5
    early_stopping: bool = True
    patience: int = 8
    min_delta: float = 1e-4
    validation_split: float = 0.2
    seed: Optional[int] = 42

    def to_dict(self) -> Dict[str, Any]:
        return {
            "optimizer": self.optimizer,
            "max_iter": self.max_iter,
            "learning_rate": self.learning_rate,
            "batch_size": self.batch_size,
            "loss_function": self.loss_function,
            "gradient_method": self.gradient_method,
            "fd_epsilon": self.fd_epsilon,
            "early_stopping": self.early_stopping,
            "patience": self.patience,
            "min_delta": self.min_delta,
            "validation_split": self.validation_split,
            "seed": self.seed,
        }


@dataclass
class QNNConfig:
    """Composite configuration for complete QNN model."""
    architecture: HybridArchitectureConfig = field(default_factory=HybridArchitectureConfig)
    training: TrainingConfig = field(default_factory=TrainingConfig)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "architecture": self.architecture.to_dict(),
            "training": self.training.to_dict(),
        }

