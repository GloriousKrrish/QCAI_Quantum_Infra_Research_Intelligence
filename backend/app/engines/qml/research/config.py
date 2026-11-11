"""
config.py - Configuration Dataclasses and Enums for QML Scientific Research Engine.

Phase 05.6 Scientific Validation Infrastructure:
Defines configurations for multi-seed experimentation, leakage-free cross-validation,
statistical significance tests, Hilbert kernel concentration, barren plateau diagnostics,
noise simulation, ablation studies, learning curves, and computational resource profiling.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Any, Optional, Tuple


class ResearchExperimentType(str, Enum):
    MULTI_SEED = "multi_seed"
    CROSS_VALIDATION = "cross_validation"
    STATISTICAL_COMPARISON = "statistical_comparison"
    KERNEL_CONCENTRATION = "kernel_concentration"
    BARREN_PLATEAU = "barren_plateau"
    NOISE_ROBUSTNESS = "noise_robustness"
    ABLATION_STUDY = "ablation_study"
    LEARNING_CURVES = "learning_curves"
    RESOURCE_BENCHMARK = "resource_benchmark"


class StatisticalTestType(str, Enum):
    PAIRED_TTEST = "paired_ttest"
    WILCOXON = "wilcoxon"
    MCNEMAR = "mcnemar"
    BOOTSTRAP_CI = "bootstrap_ci"


class CorrectionMethod(str, Enum):
    HOLM = "holm"
    BENJAMINI_HOCHBERG = "benjamini_hochberg"
    BONFERRONI = "bonferroni"
    NONE = "none"


class NoiseType(str, Enum):
    DEPOLARIZING = "depolarizing"
    BIT_FLIP = "bit_flip"
    PHASE_FLIP = "phase_flip"
    READOUT_ERROR = "readout_error"
    AMPLITUDE_DAMPING = "amplitude_damping"
    PHASE_DAMPING = "phase_damping"


class AblationFactor(str, Enum):
    QUANTUM_LAYER = "quantum_layer"             # Quantum vs Classical-only
    CIRCUIT_DEPTH = "circuit_depth"             # 1 layer vs 2 vs 3
    FEATURE_MAP = "feature_map"                 # Angle vs ZZ vs IQP
    OBSERVABLES = "observables"                 # Z0 vs Z0Z1 vs Parity
    PARAMETER_FREEZING = "parameter_freezing"   # Frozen vs Fine-tuned
    MEASUREMENT_MODE = "measurement_mode"       # Exact Statevector vs Shots
    OPTIMIZER = "optimizer"                     # Adam vs COBYLA vs L-BFGS-B


class ModelFamily(str, Enum):
    CLASSICAL_LOGISTIC = "classical_logistic"
    CLASSICAL_SVM_LINEAR = "classical_svm_linear"
    CLASSICAL_SVM_RBF = "classical_svm_rbf"
    CLASSICAL_RANDOM_FOREST = "classical_random_forest"
    CLASSICAL_MLP = "classical_mlp"
    CLASSICAL_RIDGE = "classical_ridge"
    QUANTUM_VQC = "quantum_vqc"
    QUANTUM_QNN = "quantum_qnn"
    QUANTUM_QSVM = "quantum_qsvm"
    HYBRID_ARCH_A = "hybrid_arch_a"             # Classical-to-Quantum
    HYBRID_ARCH_B = "hybrid_arch_b"             # Quantum Feature Extractor
    HYBRID_ARCH_C = "hybrid_arch_c"             # Deep Hybrid Network
    HYBRID_ARCH_D = "hybrid_arch_d"             # Quantum Kernel Classical
    HYBRID_ARCH_E = "hybrid_ensemble"           # Hybrid Ensemble


@dataclass
class MultiSeedConfig:
    """Configuration for repeated multi-seed experiments."""
    seeds: List[int] = field(default_factory=lambda: [42, 100, 2026, 777, 999])
    dataset_name: str = "moons"
    sample_count: int = 50
    test_split: float = 0.25
    model_family: ModelFamily = ModelFamily.HYBRID_ARCH_A
    max_iter: int = 20
    learning_rate: float = 0.05
    noise: float = 0.1


@dataclass
class CrossValidationConfig:
    """Configuration for leakage-free cross validation."""
    n_splits: int = 5
    n_repeats: int = 1
    stratified: bool = True
    dataset_name: str = "moons"
    sample_count: int = 50
    model_family: ModelFamily = ModelFamily.HYBRID_ARCH_A
    seed: int = 42
    max_iter: int = 20
    learning_rate: float = 0.05


@dataclass
class StatisticalComparisonConfig:
    """Configuration for head-to-head statistical hypothesis tests."""
    model_a: ModelFamily = ModelFamily.HYBRID_ARCH_A
    model_b: ModelFamily = ModelFamily.CLASSICAL_LOGISTIC
    dataset_name: str = "moons"
    sample_count: int = 60
    n_evaluations: int = 15
    test_type: StatisticalTestType = StatisticalTestType.WILCOXON
    correction: CorrectionMethod = CorrectionMethod.HOLM
    confidence_level: float = 0.95
    base_seed: int = 42


@dataclass
class KernelConcentrationConfig:
    """Configuration for Hilbert space kernel concentration analysis."""
    qubit_range: List[int] = field(default_factory=lambda: [2, 3, 4, 5])
    feature_maps: List[str] = field(default_factory=lambda: ["zz", "iqp", "pauli", "custom"])
    reps_range: List[int] = field(default_factory=lambda: [1, 2, 3])
    dataset_name: str = "moons"
    sample_count: int = 30
    seed: int = 42


@dataclass
class BarrenPlateauConfig:
    """Configuration for circuit trainability & gradient variance diagnostics."""
    qubit_range: List[int] = field(default_factory=lambda: [2, 3, 4, 5, 6])
    depth_range: List[int] = field(default_factory=lambda: [1, 2, 3, 4])
    ansatz_types: List[str] = field(default_factory=lambda: ["hardware_efficient", "strongly_entangling"])
    num_parameter_samples: int = 40
    num_data_samples: int = 10
    seed: int = 42


@dataclass
class NoiseAnalysisConfig:
    """Configuration for noise channel and finite-shot robustness analysis."""
    noise_types: List[NoiseType] = field(default_factory=lambda: [
        NoiseType.DEPOLARIZING,
        NoiseType.BIT_FLIP,
        NoiseType.PHASE_FLIP,
        NoiseType.READOUT_ERROR,
    ])
    noise_strengths: List[float] = field(default_factory=lambda: [0.0, 0.01, 0.02, 0.05, 0.10])
    shot_counts: List[int] = field(default_factory=lambda: [512, 1024, 2048, 4096])
    model_family: ModelFamily = ModelFamily.QUANTUM_QSVM
    dataset_name: str = "moons"
    sample_count: int = 30
    seed: int = 42


@dataclass
class AblationConfig:
    """Configuration for one-factor-at-a-time ablation studies."""
    base_architecture: str = "classical_to_quantum"
    ablation_factor: AblationFactor = AblationFactor.QUANTUM_LAYER
    dataset_name: str = "moons"
    sample_count: int = 40
    seed: int = 42
    max_iter: int = 20


@dataclass
class LearningCurveConfig:
    """Configuration for sample efficiency and learning curve profiling."""
    dataset_fractions: List[float] = field(default_factory=lambda: [0.15, 0.30, 0.50, 0.75, 1.0])
    model_families: List[ModelFamily] = field(default_factory=lambda: [
        ModelFamily.HYBRID_ARCH_A,
        ModelFamily.CLASSICAL_RANDOM_FOREST,
        ModelFamily.CLASSICAL_LOGISTIC,
    ])
    dataset_name: str = "moons"
    max_samples: int = 60
    n_seeds: int = 3
    base_seed: int = 42

