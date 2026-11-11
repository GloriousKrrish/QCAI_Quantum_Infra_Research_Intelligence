"""
Advanced Hybrid Quantum Learning Framework (Phase 05.5).

Integrates and extends Quantum Data Encoding (05.1), Variational Quantum Classifiers (05.2),
Quantum Neural Networks (05.3), and Quantum Kernel Methods (05.4).
"""

from .config import (
    HybridTaskType,
    HybridArchitectureType,
    ClassicalLayerType,
    QuantumComponentType,
    OptimizerType,
    LossFunctionType,
    ActivationType,
    ClassicalLayerConfig,
    QuantumLayerConfig,
    PipelineStageConfig,
    HybridArchitectureConfig,
    HybridTrainingConfig,
    TransferLearningConfig,
    ResourceEstimationLimits,
)
from .classical_layers import (
    BaseClassicalLayer,
    ClassicalPreprocessingLayer,
    ClassicalDenseLayer,
    ClassicalDropoutLayer,
)
from .quantum_layers import HybridQuantumLayer
from .pipeline import HybridPipeline
from .hybrid_models import (
    ClassicalToQuantumClassifier,
    QuantumFeatureExtractorModel,
    DeepHybridNetwork,
    QuantumKernelClassicalModel,
    HybridEnsembleModel,
)
from .gradient_engine import HybridGradientEngine
from .hybrid_training import HybridTrainer
from .transfer_learning import QuantumTransferLearningEngine
from .resource_estimator import HybridResourceEstimator
from .evaluation import evaluate_hybrid_predictions
from .benchmark import HybridBenchmarkSuite
from .experiment_manager import HybridExperimentRegistry, HybridExperimentRecord

__all__ = [
    "HybridTaskType",
    "HybridArchitectureType",
    "ClassicalLayerType",
    "QuantumComponentType",
    "OptimizerType",
    "LossFunctionType",
    "ActivationType",
    "ClassicalLayerConfig",
    "QuantumLayerConfig",
    "PipelineStageConfig",
    "HybridArchitectureConfig",
    "HybridTrainingConfig",
    "TransferLearningConfig",
    "ResourceEstimationLimits",
    "BaseClassicalLayer",
    "ClassicalPreprocessingLayer",
    "ClassicalDenseLayer",
    "ClassicalDropoutLayer",
    "HybridQuantumLayer",
    "HybridPipeline",
    "ClassicalToQuantumClassifier",
    "QuantumFeatureExtractorModel",
    "DeepHybridNetwork",
    "QuantumKernelClassicalModel",
    "HybridEnsembleModel",
    "HybridGradientEngine",
    "HybridTrainer",
    "QuantumTransferLearningEngine",
    "HybridResourceEstimator",
    "evaluate_hybrid_predictions",
    "HybridBenchmarkSuite",
    "HybridExperimentRegistry",
    "HybridExperimentRecord",
]

