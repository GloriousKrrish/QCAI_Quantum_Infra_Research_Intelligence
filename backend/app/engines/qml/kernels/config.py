"""
config.py - Configuration Contracts for Quantum Kernel Methods and QSVM.

Defines feature map, fidelity calculation, matrix construction, and SVM
hyperparameters for Quantum Estate X Phase 05.4.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any


class FeatureMapType(str, Enum):
    IQP = "iqp"
    ZZ = "zz"
    PAULI = "pauli"
    CUSTOM = "custom"


class KernelMode(str, Enum):
    STATEVECTOR = "statevector"
    SHOTS = "shots"


@dataclass
class FeatureMapConfig:
    """Hyperparameters for quantum feature map circuits."""
    map_type: str = "zz"  # 'zz', 'iqp', 'pauli', 'custom'
    num_qubits: int = 4
    repetitions: int = 1
    entanglement: str = "linear"  # 'linear', 'circular', 'full'
    pauli_strings: List[str] = field(default_factory=lambda: ["Z", "ZZ"])
    alpha: float = 1.0
    use_pca: bool = False
    pca_components: Optional[int] = None
    seed: Optional[int] = 42

    def to_dict(self) -> Dict[str, Any]:
        return {
            "map_type": self.map_type,
            "num_qubits": self.num_qubits,
            "repetitions": self.repetitions,
            "entanglement": self.entanglement,
            "pauli_strings": self.pauli_strings,
            "alpha": self.alpha,
            "use_pca": self.use_pca,
            "pca_components": self.pca_components,
            "seed": self.seed,
        }


@dataclass
class FidelityKernelConfig:
    """Hyperparameters for quantum state fidelity estimation."""
    mode: str = "statevector"  # 'statevector' (exact) or 'shots' (Aer simulation)
    shots: Optional[int] = 1024
    seed: Optional[int] = 42
    use_cache: bool = True
    enforce_psd: bool = False
    psd_epsilon: float = 1e-6

    def to_dict(self) -> Dict[str, Any]:
        return {
            "mode": self.mode,
            "shots": self.shots,
            "seed": self.seed,
            "use_cache": self.use_cache,
            "enforce_psd": self.enforce_psd,
            "psd_epsilon": self.psd_epsilon,
        }


@dataclass
class QSVMConfig:
    """Composite configuration for Quantum Support Vector Machine."""
    feature_map: FeatureMapConfig = field(default_factory=FeatureMapConfig)
    kernel: FidelityKernelConfig = field(default_factory=FidelityKernelConfig)
    C: float = 1.0
    class_weight: Optional[str] = None  # None or 'balanced'
    decision_function_shape: str = "ovr"  # 'ovr' or 'ovo'
    probability: bool = True
    regularize_kernel: bool = False
    reg_epsilon: float = 1e-5

    def to_dict(self) -> Dict[str, Any]:
        return {
            "feature_map": self.feature_map.to_dict(),
            "kernel": self.kernel.to_dict(),
            "C": self.C,
            "class_weight": self.class_weight,
            "decision_function_shape": self.decision_function_shape,
            "probability": self.probability,
            "regularize_kernel": self.regularize_kernel,
            "reg_epsilon": self.reg_epsilon,
        }

