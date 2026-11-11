"""
backend.app.engines.qml.kernels - Quantum Kernel Methods & QSVM Engine.

Quantum Estate X Phase 05.4:
A modular, mathematically verified quantum feature-space and kernel-based
learning framework using Qiskit and Qiskit Aer.
"""

from .config import (
    FeatureMapType,
    KernelMode,
    FeatureMapConfig,
    FidelityKernelConfig,
    QSVMConfig,
)
from .feature_map import (
    BaseQuantumFeatureMap,
    ZZFeatureMap,
    IQPFeatureMapWrapper,
    PauliFeatureMap,
    CustomFeatureMap,
    FeatureMapFactory,
)
from .kernel_cache import KernelCache
from .fidelity_kernel import QuantumFidelityKernel
from .kernel_validation import KernelValidator, KernelValidationReport
from .kernel_matrix import KernelMatrixEngine
from .qsvm import QuantumSVMClassifier
from .alignment import (
    compute_kernel_target_alignment,
    analyze_kernel_spectrum_and_concentration,
)
from .datasets import (
    QuantumKernelDataset,
    QuantumKernelDatasetLibrary,
)
from .evaluation import (
    evaluate_classification_metrics,
    QuantumKernelBenchmarkSuite,
)
from .experiment import (
    KernelExperimentRecord,
    KernelExperimentRegistry,
)

__all__ = [
    "FeatureMapType",
    "KernelMode",
    "FeatureMapConfig",
    "FidelityKernelConfig",
    "QSVMConfig",
    "BaseQuantumFeatureMap",
    "ZZFeatureMap",
    "IQPFeatureMapWrapper",
    "PauliFeatureMap",
    "CustomFeatureMap",
    "FeatureMapFactory",
    "KernelCache",
    "QuantumFidelityKernel",
    "KernelValidator",
    "KernelValidationReport",
    "KernelMatrixEngine",
    "QuantumSVMClassifier",
    "compute_kernel_target_alignment",
    "analyze_kernel_spectrum_and_concentration",
    "QuantumKernelDataset",
    "QuantumKernelDatasetLibrary",
    "evaluate_classification_metrics",
    "QuantumKernelBenchmarkSuite",
    "KernelExperimentRecord",
    "KernelExperimentRegistry",
]

