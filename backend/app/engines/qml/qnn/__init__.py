"""
backend.app.engines.qml.qnn - Quantum Neural Network (QNN) Engine.

Quantum Estate X Phase 05.3:
A modular, trainable, scientifically validated hybrid quantum-classical neural network engine.
"""

from .config import (
    QNNTaskType,
    QuantumLayerType,
    PostActivation,
    QuantumLayerConfig,
    MeasurementConfig,
    HybridArchitectureConfig,
    TrainingConfig,
    QNNConfig,
)
from .quantum_neuron import SingleQubitNeuron, MultiQubitNeuron
from .quantum_layers import (
    BaseQuantumLayer,
    SingleQubitNeuronLayer,
    MultiQubitNeuronLayer,
    HardwareEfficientLayer,
    StronglyEntanglingLayer,
    QuantumLayerStack,
)
from .measurement import (
    parse_observable_string,
    MultiObservableMeasurementEngine,
)
from .hybrid_network import HybridQNNNetwork
from .loss_functions import (
    BaseLossFunction,
    BinaryCrossEntropyLoss,
    CategoricalCrossEntropyLoss,
    MeanSquaredErrorLoss,
    MeanAbsoluteErrorLoss,
    get_loss_function,
)
from .gradients import QNNGradientEngine
from .trainer import QNNTrainer, QNNTrainingResult
from .datasets import QNNDataset, QNNDatasetLibrary
from .evaluation import evaluate_qnn_predictions, QNNBenchmarkSuite
from .model import QuantumNeuralNetwork
from .experiment import QNNExperimentRecord, QNNExperimentRegistry

__all__ = [
    "QNNTaskType",
    "QuantumLayerType",
    "PostActivation",
    "QuantumLayerConfig",
    "MeasurementConfig",
    "HybridArchitectureConfig",
    "TrainingConfig",
    "QNNConfig",
    "SingleQubitNeuron",
    "MultiQubitNeuron",
    "BaseQuantumLayer",
    "SingleQubitNeuronLayer",
    "MultiQubitNeuronLayer",
    "HardwareEfficientLayer",
    "StronglyEntanglingLayer",
    "QuantumLayerStack",
    "parse_observable_string",
    "MultiObservableMeasurementEngine",
    "HybridQNNNetwork",
    "BaseLossFunction",
    "BinaryCrossEntropyLoss",
    "CategoricalCrossEntropyLoss",
    "MeanSquaredErrorLoss",
    "MeanAbsoluteErrorLoss",
    "get_loss_function",
    "QNNGradientEngine",
    "QNNTrainer",
    "QNNTrainingResult",
    "QNNDataset",
    "QNNDatasetLibrary",
    "evaluate_qnn_predictions",
    "QNNBenchmarkSuite",
    "QuantumNeuralNetwork",
    "QNNExperimentRecord",
    "QNNExperimentRegistry",
]

