"""
schemas.py - Pydantic Request & Response Schemas for QML Scientific Research Engine.

Provides type-safe serialization for scientific validation endpoints:
multi-seed experiments, cross-validation, hypothesis tests, kernel concentration,
barren plateau diagnostics, noise sensitivity, ablation, and learning curves.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# ── Health Schema ─────────────────────────────────────────────────────

class ResearchHealthResponse(BaseModel):
    status: str = "OPERATIONAL"
    qiskit_version: str
    qiskit_aer_version: str
    scipy_version: str
    sklearn_version: str
    supported_research_modules: List[str]
    supported_statistical_tests: List[str]
    supported_noise_models: List[str]
    disclaimer: str


# ── Distribution & Statistical Summary ───────────────────────────────

class DistributionSummary(BaseModel):
    mean: float
    std: float
    median: float
    iqr: float
    min_val: float
    max_val: float
    ci_lower_95: float
    ci_upper_95: float
    failure_rate: float = 0.0


# ── Multi-Seed Schemas ────────────────────────────────────────────────

class MultiSeedRequest(BaseModel):
    seeds: List[int] = Field(default_factory=lambda: [42, 100, 2026, 777, 999])
    dataset_name: str = "moons"
    sample_count: int = Field(default=50, ge=10, le=200)
    test_split: float = 0.25
    model_family: str = "hybrid_arch_a"
    max_iter: int = Field(default=15, ge=3, le=100)
    learning_rate: float = 0.05
    noise: float = 0.1


class SeedRunRecord(BaseModel):
    seed: int
    train_metric: float
    test_metric: float
    fit_time_ms: float
    converged: bool
    circuit_evaluations: int


class MultiSeedResponse(BaseModel):
    experiment_id: str
    dataset_name: str
    dataset_provenance: str
    model_family: str
    seeds_evaluated: List[int]
    runs: List[SeedRunRecord]
    train_summary: DistributionSummary
    test_summary: DistributionSummary
    scientific_summary: str
    execution_time_ms: float


# ── Cross-Validation Schemas ──────────────────────────────────────────

class CrossValidationRequest(BaseModel):
    n_splits: int = Field(default=5, ge=2, le=10)
    stratified: bool = True
    dataset_name: str = "moons"
    sample_count: int = Field(default=50, ge=10, le=200)
    model_family: str = "hybrid_arch_a"
    seed: int = 42
    max_iter: int = Field(default=15, ge=3, le=100)
    learning_rate: float = 0.05


class FoldMetricRecord(BaseModel):
    fold: int
    train_size: int
    val_size: int
    train_metric: float
    val_metric: float
    train_time_ms: float
    circuit_evaluations: int


class CrossValidationResponse(BaseModel):
    experiment_id: str
    dataset_name: str
    dataset_provenance: str
    model_family: str
    n_splits: int
    folds: List[FoldMetricRecord]
    train_distribution: DistributionSummary
    val_distribution: DistributionSummary
    data_leakage_prevented: bool = True
    scientific_summary: str


# ── Statistical Comparison Schemas ────────────────────────────────────

class StatisticalComparisonRequest(BaseModel):
    model_a: str = "hybrid_arch_a"
    model_b: str = "classical_logistic"
    dataset_name: str = "moons"
    sample_count: int = Field(default=50, ge=15, le=200)
    n_evaluations: int = Field(default=10, ge=5, le=30)
    test_type: str = "wilcoxon"
    correction: str = "holm"
    confidence_level: float = 0.95
    base_seed: int = 42


class ComparisonTestResult(BaseModel):
    metric_name: str
    model_a_mean: float
    model_b_mean: float
    mean_difference: float
    test_type: str
    test_statistic: float
    p_value: float
    significant_at_alpha: bool
    alpha: float = 0.05
    effect_size_name: str
    effect_size_value: float
    confidence_interval: List[float]
    sample_size_warning: Optional[str] = None


class StatisticalComparisonResponse(BaseModel):
    experiment_id: str
    dataset_name: str
    dataset_provenance: str
    model_a: str
    model_b: str
    n_samples: int
    results: List[ComparisonTestResult]
    scientific_interpretation: str


# ── Kernel Concentration Schemas ──────────────────────────────────────

class KernelConcentrationRequest(BaseModel):
    qubit_range: List[int] = Field(default_factory=lambda: [2, 3, 4, 5])
    feature_maps: List[str] = Field(default_factory=lambda: ["zz", "iqp", "pauli", "custom"])
    reps_range: List[int] = Field(default_factory=lambda: [1, 2])
    dataset_name: str = "moons"
    sample_count: int = Field(default=25, ge=10, le=60)
    seed: int = 42


class KernelScalePoint(BaseModel):
    qubits: int
    depth: int
    feature_map: str
    off_diagonal_mean: float
    off_diagonal_variance: float
    effective_rank: float
    condition_number: float
    frobenius_norm: float
    is_concentrated: bool


class KernelConcentrationResponse(BaseModel):
    experiment_id: str
    dataset_name: str
    provenance: str
    sample_count: int
    measurements: List[KernelScalePoint]
    concentration_scaling_analysis: str
    risk_level: str  # "Low", "Moderate", "High"


# ── Barren Plateau Schemas ────────────────────────────────────────────

class BarrenPlateauRequest(BaseModel):
    qubit_range: List[int] = Field(default_factory=lambda: [2, 3, 4, 5])
    depth_range: List[int] = Field(default_factory=lambda: [1, 2, 3])
    ansatz_types: List[str] = Field(default_factory=lambda: ["hardware_efficient", "strongly_entangling"])
    num_parameter_samples: int = Field(default=20, ge=5, le=50)
    num_data_samples: int = Field(default=5, ge=2, le=20)
    seed: int = 42


class GradientVariancePoint(BaseModel):
    ansatz: str
    qubits: int
    depth: int
    parameter_count: int
    mean_gradient_magnitude: float
    gradient_variance: float
    log_variance: float
    gradient_norm_max: float
    gradient_norm_min: float
    is_vanishing: bool


class BarrenPlateauResponse(BaseModel):
    experiment_id: str
    data_points: List[GradientVariancePoint]
    theoretical_slope: float
    observed_slope: float
    trainability_assessment: str
    barren_plateau_risk: str  # "Low", "Moderate", "Severe"


# ── Noise Analysis Schemas ────────────────────────────────────────────

class NoiseAnalysisRequest(BaseModel):
    noise_types: List[str] = Field(default_factory=lambda: ["depolarizing", "bit_flip", "readout_error"])
    noise_strengths: List[float] = Field(default_factory=lambda: [0.0, 0.02, 0.05, 0.10])
    shot_counts: List[int] = Field(default_factory=lambda: [512, 1024, 2048])
    dataset_name: str = "moons"
    sample_count: int = Field(default=25, ge=10, le=60)
    seed: int = 42


class NoiseDegradationPoint(BaseModel):
    noise_type: str
    noise_strength: float
    shot_count: int
    test_accuracy: float
    accuracy_degradation: float
    kernel_frobenius_deviation: float
    observable_bias: float


class NoiseAnalysisResponse(BaseModel):
    experiment_id: str
    dataset_name: str
    ideal_accuracy: float
    evaluations: List[NoiseDegradationPoint]
    critical_noise_threshold: float
    robustness_rating: str  # "Robust", "Moderately Sensitive", "Fragile"
    scientific_summary: str


# ── Ablation Studies Schemas ──────────────────────────────────────────

class AblationRequest(BaseModel):
    base_architecture: str = "classical_to_quantum"
    ablation_factor: str = "quantum_layer"
    dataset_name: str = "moons"
    sample_count: int = Field(default=30, ge=10, le=80)
    seed: int = 42
    max_iter: int = Field(default=15, ge=3, le=50)


class AblationVariantResult(BaseModel):
    variant_name: str
    factor_value: str
    train_metric: float
    test_metric: float
    delta_from_baseline: float
    training_time_ms: float
    circuit_evaluations: int


class AblationResponse(BaseModel):
    experiment_id: str
    base_architecture: str
    ablation_factor: str
    dataset_name: str
    baseline_metric: float
    variants: List[AblationVariantResult]
    component_importance_verdict: str


# ── Learning Curves Schemas ───────────────────────────────────────────

class LearningCurveRequest(BaseModel):
    dataset_fractions: List[float] = Field(default_factory=lambda: [0.2, 0.4, 0.6, 0.8, 1.0])
    model_families: List[str] = Field(default_factory=lambda: [
        "hybrid_arch_a",
        "classical_random_forest",
        "classical_logistic"
    ])
    dataset_name: str = "moons"
    max_samples: int = Field(default=50, ge=20, le=120)
    n_seeds: int = Field(default=3, ge=1, le=5)
    base_seed: int = 42


class LearningCurveFractionPoint(BaseModel):
    model_family: str
    fraction: float
    train_samples: int
    train_score_mean: float
    train_score_std: float
    val_score_mean: float
    val_score_std: float
    fit_time_ms: float


class LearningCurveResponse(BaseModel):
    experiment_id: str
    dataset_name: str
    dataset_provenance: str
    points: List[LearningCurveFractionPoint]
    data_efficiency_rankings: List[Dict[str, Any]]
    generalization_gap_analysis: str


# ── Resource Analysis Schemas ─────────────────────────────────────────

class ResourceAnalysisRequest(BaseModel):
    model_families: List[str] = Field(default_factory=lambda: [
        "hybrid_arch_a",
        "quantum_qsvm",
        "classical_random_forest",
        "classical_mlp"
    ])
    sample_counts: List[int] = Field(default_factory=lambda: [20, 40, 60])
    num_qubits: int = 4
    num_layers: int = 2


class ResourcePoint(BaseModel):
    model_family: str
    sample_count: int
    measured_fit_time_ms: float
    measured_inference_time_ms: float
    circuit_evaluations: int
    qubits_allocated: int
    circuit_depth: int
    total_gates: int
    two_qubit_gates: int
    parameter_count: int
    estimated_statevector_bytes: int


class ResourceAnalysisResponse(BaseModel):
    experiment_id: str
    points: List[ResourcePoint]
    computational_complexity_summary: str
    hardware_scaling_disclaimer: str


# ── Experiment Management & Reports ───────────────────────────────────

class ResearchReport(BaseModel):
    report_id: str
    experiment_id: str
    title: str
    research_question: str
    hypothesis: str
    dataset_name: str
    dataset_provenance: str
    sample_count: int
    feature_count: int
    model_configurations: Dict[str, Any]
    experimental_methodology: str
    seeds_used: List[int]
    simulation_backend: str
    metrics_summary: Dict[str, Any]
    statistical_tests: Dict[str, Any]
    computational_resources: Dict[str, Any]
    robustness_analysis: Dict[str, Any]
    limitations: List[str]
    reproducibility_hash: str
    conclusion: str
    created_at: str

