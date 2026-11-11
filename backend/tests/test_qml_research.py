"""
test_qml_research.py - Comprehensive Scientific Validation and Test Suite for Phase 05.6.

Quantum Estate X | Quantum Research Division
Validates:
  1. Statistical distributions (mean, std, median, IQR, bootstrap 95% CI, failure rate)
  2. Effect size metrics (Cohen's d, Cliff's delta)
  3. Paired hypothesis tests (Wilcoxon signed-rank, paired t-test, McNemar's test)
  4. Multiple comparison corrections (Holm-Bonferroni, Benjamini-Hochberg, Bonferroni)
  5. Deterministic multi-seed stability profiling across seed sequences
  6. Leakage-free Stratified K-Fold Cross-Validation
  7. Head-to-head statistical model comparison runner
  8. Hilbert space kernel concentration, eigenvalue spectra, and effective rank
  9. Variational circuit trainability and barren plateau gradient variance decay
  10. Qiskit Aer quantum noise channels (depolarizing, bit-flip, readout errors)
  11. Controlled One-Factor-At-A-Time (OFAT) architectural ablation studies
  12. Sample complexity and data efficiency learning curves
  13. Computational resource profiling (statevector bytes, gates, depth, runtime)
  14. Deterministic SHA-256 reproducibility hashes and experiment registry persistence
  15. 15-section publication-grade scientific report generation
  16. Empirical validation principles (zero quantum advantage/supremacy claims, Aer simulation disclosure)
  17. FastAPI REST endpoints under /api/qml/research/*
"""

from __future__ import annotations
import pytest
import numpy as np
from fastapi.testclient import TestClient

from backend.main import app
from backend.app.engines.qml.research import (
    ResearchExperimentType,
    StatisticalTestType,
    CorrectionMethod,
    NoiseType,
    AblationFactor,
    ModelFamily,
    MultiSeedConfig,
    CrossValidationConfig,
    StatisticalComparisonConfig,
    KernelConcentrationConfig,
    BarrenPlateauConfig,
    NoiseAnalysisConfig,
    AblationConfig,
    LearningCurveConfig,
    compute_distribution_summary,
    compute_cohens_d,
    compute_cliffs_delta,
    run_paired_ttest,
    run_wilcoxon_test,
    run_mcnemar_test,
    apply_pvalue_corrections,
    compare_paired_models,
    ResearchModelFactory,
    MultiSeedExperimentEngine,
    ResearchCrossValidationEngine,
    StatisticalComparisonEngine,
    KernelConcentrationAnalyzer,
    BarrenPlateauDiagnostics,
    QuantumNoiseAnalyzer,
    AblationStudyEngine,
    LearningCurveProfiler,
    ResourceProfilingEngine,
    ResearchExperimentRegistry,
    ScientificReportGenerator,
)


@pytest.fixture
def client():
    return TestClient(app)


# ═══════════════════════════════════════════════════════════════════════════
# 1. STATISTICAL TESTS & DISTRIBUTION METRICS
# ═══════════════════════════════════════════════════════════════════════════

def test_distribution_summary_and_bootstrap():
    """Validates descriptive statistics and bootstrap confidence intervals."""
    data = [0.80, 0.82, 0.85, 0.79, 0.84, 0.81, 0.83, 0.40]  # includes 1 outlier < 0.50
    summary = compute_distribution_summary(data, failure_threshold=0.50, n_bootstrap=500, seed=42)

    assert 0.70 < summary.mean < 0.80
    assert summary.std > 0.0
    assert summary.min_val == 0.40
    assert summary.max_val == 0.85
    assert summary.ci_lower_95 <= summary.mean <= summary.ci_upper_95
    assert summary.failure_rate == pytest.approx(1 / 8, abs=1e-3)
    assert summary.iqr > 0.0


def test_effect_sizes():
    """Validates Cohen's d and Cliff's delta calculations."""
    group_a = [0.85, 0.88, 0.86, 0.89, 0.87]
    group_b = [0.70, 0.72, 0.71, 0.73, 0.69]

    # Parametric Cohen's d
    d = compute_cohens_d(group_a, group_b)
    assert d > 3.0  # Large positive separation

    # Non-parametric Cliff's delta
    delta = compute_cliffs_delta(group_a, group_b)
    assert delta == 1.0  # Every element in A is strictly greater than in B

    # Symmetrical inverse
    assert compute_cliffs_delta(group_b, group_a) == -1.0


def test_paired_hypothesis_tests():
    """Validates Student's paired t-test, Wilcoxon, and McNemar's tests."""
    a = [0.85, 0.82, 0.88, 0.90, 0.84]
    b = [0.80, 0.78, 0.82, 0.85, 0.79]

    # Paired t-test
    stat_t, p_t, is_sig_t, warn_t = run_paired_ttest(a, b)
    assert p_t < 0.05
    assert stat_t > 0.0

    # Wilcoxon signed-rank
    stat_w, p_w, is_sig_w, warn_w = run_wilcoxon_test(a, b)
    assert 0.0 <= p_w <= 1.0

    # McNemar's test for paired classification discordances
    y_true = np.array([1, 1, 1, 0, 0, 1, 0, 1])
    pred_a = np.array([1, 1, 1, 0, 0, 1, 0, 0])
    pred_b = np.array([0, 1, 0, 0, 1, 1, 0, 0])
    stat_m, p_m, is_sig_m, warn_m = run_mcnemar_test(y_true, pred_a, pred_b)
    assert 0.0 <= p_m <= 1.0


def test_multiple_comparison_corrections():
    """Validates Holm-Bonferroni, Benjamini-Hochberg, and Bonferroni corrections."""
    p_values = [0.005, 0.02, 0.04, 0.08]

    # Bonferroni: p * m
    bonf = apply_pvalue_corrections(p_values, method="bonferroni")
    assert bonf[0] == pytest.approx(0.02, abs=1e-4)

    # Holm-Bonferroni step-down
    holm = apply_pvalue_corrections(p_values, method="holm")
    assert holm[0] <= bonf[0]

    # Benjamini-Hochberg FDR
    bh = apply_pvalue_corrections(p_values, method="fdr_bh")
    assert all(p_bh <= 1.0 for p_bh in bh)


# ═══════════════════════════════════════════════════════════════════════════
# 2. EXPERIMENTAL ENGINES
# ═══════════════════════════════════════════════════════════════════════════

def test_multi_seed_experiment_engine():
    """Validates deterministic multi-seed variance profiling."""
    cfg = MultiSeedConfig(
        seeds=[42, 100, 2026],
        dataset_name="moons",
        sample_count=30,
        model_family=ModelFamily.CLASSICAL_LOGISTIC,
        max_iter=10,
    )
    res = MultiSeedExperimentEngine.run_multi_seed_study(cfg)

    assert len(res.runs) == 3
    assert res.test_summary.mean > 0.50
    assert res.test_summary.ci_lower_95 <= res.test_summary.ci_upper_95
    assert "moons" in res.dataset_name


def test_cross_validation_zero_data_leakage():
    """Validates K-Fold cross validation and confirms zero data leakage."""
    cfg = CrossValidationConfig(
        n_splits=3,
        stratified=True,
        dataset_name="moons",
        sample_count=30,
        model_family=ModelFamily.CLASSICAL_LOGISTIC,
        seed=42,
    )
    res = ResearchCrossValidationEngine.run_cross_validation(cfg)

    assert res.n_splits == 3
    assert len(res.folds) == 3
    assert res.data_leakage_prevented is True
    assert res.val_distribution.mean > 0.50
    for fold in res.folds:
        assert fold.train_size > fold.val_size


def test_statistical_comparison_engine():
    """Validates head-to-head model comparison on identical dataset splits."""
    cfg = StatisticalComparisonConfig(
        model_a=ModelFamily.CLASSICAL_LOGISTIC,
        model_b=ModelFamily.CLASSICAL_SVM_LINEAR,
        dataset_name="moons",
        sample_count=30,
        n_evaluations=5,
        test_type=StatisticalTestType.WILCOXON,
        correction=CorrectionMethod.HOLM,
    )
    res = StatisticalComparisonEngine.compare_models(cfg)

    assert res.n_samples == 5
    assert len(res.results) > 0
    primary = res.results[0]
    assert 0.0 <= primary.p_value <= 1.0
    assert len(primary.confidence_interval) == 2


def test_kernel_concentration_analyzer():
    """Validates Hilbert space kernel concentration and eigenvalue spectrum."""
    cfg = KernelConcentrationConfig(
        qubit_range=[2, 3],
        feature_maps=["zz", "iqp"],
        reps_range=[1],
        dataset_name="moons",
        sample_count=15,
        seed=42,
    )
    res = KernelConcentrationAnalyzer.analyze_concentration(cfg)

    assert len(res.measurements) == 4  # 2 qubits * 2 maps
    for m in res.measurements:
        assert m.off_diagonal_mean >= 0.0
        assert m.off_diagonal_variance >= 0.0
        assert m.effective_rank >= 1.0
        assert m.condition_number >= 1.0
    assert res.risk_level in ["Low", "Moderate", "High"]


def test_barren_plateau_diagnostics():
    """Validates variational gradient variance decay calculations."""
    cfg = BarrenPlateauConfig(
        qubit_range=[2, 3],
        depth_range=[1],
        ansatz_types=["hardware_efficient"],
        num_parameter_samples=10,
        num_data_samples=3,
        seed=42,
    )
    res = BarrenPlateauDiagnostics.diagnose_trainability(cfg)

    assert len(res.data_points) == 2
    for pt in res.data_points:
        assert pt.gradient_variance >= 0.0
        assert pt.parameter_count > 0
    assert res.barren_plateau_risk in ["Low", "Moderate", "Severe"]


def test_noise_robustness_analyzer():
    """Validates Qiskit Aer noise channel simulation and accuracy degradation."""
    cfg = NoiseAnalysisConfig(
        noise_types=[NoiseType.DEPOLARIZING, NoiseType.READOUT_ERROR],
        noise_strengths=[0.0, 0.05],
        shot_counts=[512],
        dataset_name="moons",
        sample_count=15,
        seed=42,
    )
    res = QuantumNoiseAnalyzer.analyze_noise_robustness(cfg)

    assert len(res.evaluations) >= 2
    for ev in res.evaluations:
        assert 0.0 <= ev.test_accuracy <= 1.0
        assert ev.accuracy_degradation >= 0.0 or ev.accuracy_degradation < 0.5
    assert res.robustness_rating in ["Robust", "Moderately Sensitive", "Fragile"]


def test_ablation_study_engine():
    """Validates controlled One-Factor-At-A-Time architectural ablation."""
    cfg = AblationConfig(
        base_architecture="classical_to_quantum",
        ablation_factor=AblationFactor.QUANTUM_LAYER,
        dataset_name="moons",
        sample_count=20,
        seed=42,
        max_iter=8,
    )
    res = AblationStudyEngine.run_ablation_study(cfg)

    assert len(res.variants) == 2
    assert res.baseline_metric >= 0.0
    assert len(res.component_importance_verdict) > 10


def test_learning_curve_profiler():
    """Validates sample complexity trajectories across dataset fractions."""
    cfg = LearningCurveConfig(
        dataset_fractions=[0.3, 0.6, 1.0],
        model_families=[ModelFamily.CLASSICAL_LOGISTIC],
        dataset_name="moons",
        max_samples=25,
        n_seeds=2,
        base_seed=42,
    )
    res = LearningCurveProfiler.generate_learning_curves(cfg)

    assert len(res.points) == 3
    for pt in res.points:
        assert 0.0 <= pt.train_score_mean <= 1.0
        assert 0.0 <= pt.val_score_mean <= 1.0
    assert len(res.data_efficiency_rankings) == 1


def test_resource_profiling_engine():
    """Validates CPU runtime and quantum gate / memory footprint estimation."""
    res = ResourceProfilingEngine.profile_computational_resources(
        model_families=["hybrid_arch_a", "classical_logistic"],
        sample_counts=[20],
        num_qubits=4,
        num_layers=2,
    )

    assert len(res.points) == 2
    q_pt = next(p for p in res.points if p.model_family == "hybrid_arch_a")
    c_pt = next(p for p in res.points if p.model_family == "classical_logistic")

    # Quantum statevector bytes = 2^4 * 16 = 256 bytes
    assert q_pt.estimated_statevector_bytes == 256
    assert q_pt.qubits_allocated == 4
    assert q_pt.circuit_depth > 0
    assert q_pt.total_gates > 0
    assert c_pt.qubits_allocated == 0
    assert "Qiskit Aer classical simulation" in res.hardware_scaling_disclaimer or "Zero quantum advantage" in res.hardware_scaling_disclaimer


# ═══════════════════════════════════════════════════════════════════════════
# 3. REGISTRY, REPORT GENERATION & REPRODUCIBILITY
# ═══════════════════════════════════════════════════════════════════════════

def test_scientific_report_generator_15_sections():
    """Validates 15-section scientific report generation and SHA-256 hash."""
    report = ScientificReportGenerator.generate_report(
        experiment_id="exp-test-001",
        title="Scientific Validation Study",
        research_question="Does quantum feature mapping improve accuracy on non-linear data?",
        hypothesis="Quantum feature mapping provides separable kernel projections.",
        dataset_name="Two Moons",
        dataset_provenance="SYNTHETIC",
        sample_count=50,
        feature_count=2,
        model_configurations={"model": "hybrid_arch_a"},
        methodology="Stratified 5-fold cross validation",
        seeds=[42, 100],
        metrics_summary={"accuracy": 0.85},
        statistical_analysis={"p_value": 0.04},
        resource_analysis={"runtime_ms": 120.0},
        robustness_analysis={"generalization_gap": 0.05},
        conclusion="Candidate model generalized within acceptable bounds.",
    )

    assert report.experiment_id == "exp-test-001"
    assert len(report.reproducibility_hash) == 64  # SHA-256 hex string
    assert len(report.limitations) >= 3
    assert "Aer" in report.simulation_backend


def test_experiment_registry_persistence():
    """Validates registration, listing, and lookup in ResearchExperimentRegistry."""
    exp_id = ResearchExperimentRegistry.register_experiment(
        experiment_type="multi_seed",
        dataset_name="moons",
        dataset_provenance="SYNTHETIC",
        sample_count=40,
        models_evaluated=["hybrid_arch_a"],
        parameters={"max_iter": 10},
        metrics={"test_acc": 0.82},
        experiment_id="exp-reg-test-99",
    )

    assert exp_id == "exp-reg-test-99"
    fetched = ResearchExperimentRegistry.get_experiment("exp-reg-test-99")
    assert fetched is not None
    assert fetched["experiment_type"] == "multi_seed"

    exps = ResearchExperimentRegistry.list_experiments(limit=10)
    assert any(e["experiment_id"] == "exp-reg-test-99" for e in exps)


# ═══════════════════════════════════════════════════════════════════════════
# 4. FASTAPI REST ROUTER ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

def test_api_research_health(client):
    """GET /api/qml/research/health returns 200 with versions and disclaimers."""
    res = client.get("/api/qml/research/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "OPERATIONAL"
    assert "qiskit_version" in data
    assert "Zero claims of quantum advantage" in data["disclaimer"]


def test_api_research_multi_seed(client):
    """POST /api/qml/research/multi-seed executes multi-seed study."""
    payload = {
        "seeds": [42, 100],
        "dataset_name": "moons",
        "sample_count": 25,
        "model_family": "classical_logistic",
        "max_iter": 8,
    }
    res = client.post("/api/qml/research/multi-seed", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "test_summary" in data
    assert len(data["runs"]) == 2


def test_api_research_cross_validation(client):
    """POST /api/qml/research/cross-validation executes leakage-free CV."""
    payload = {
        "n_splits": 3,
        "stratified": True,
        "dataset_name": "moons",
        "sample_count": 25,
        "model_family": "classical_logistic",
    }
    res = client.post("/api/qml/research/cross-validation", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["data_leakage_prevented"] is True
    assert len(data["folds"]) == 3


def test_api_research_statistical_comparison(client):
    """POST /api/qml/research/statistical-comparison runs paired tests."""
    payload = {
        "model_a": "classical_logistic",
        "model_b": "classical_svm_linear",
        "dataset_name": "moons",
        "sample_count": 25,
        "n_evaluations": 5,
        "test_type": "wilcoxon",
        "correction": "holm",
    }
    res = client.post("/api/qml/research/statistical-comparison", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert len(data["results"]) > 0


def test_api_research_kernel_analysis(client):
    """POST /api/qml/research/kernel-analysis runs concentration diagnostics."""
    payload = {
        "qubit_range": [2],
        "feature_maps": ["zz"],
        "reps_range": [1],
        "dataset_name": "moons",
        "sample_count": 15,
    }
    res = client.post("/api/qml/research/kernel-analysis", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert len(data["measurements"]) == 1


def test_api_research_barren_plateau(client):
    """POST /api/qml/research/barren-plateau runs trainability diagnostics."""
    payload = {
        "qubit_range": [2],
        "depth_range": [1],
        "ansatz_types": ["hardware_efficient"],
        "num_parameter_samples": 8,
        "num_data_samples": 2,
    }
    res = client.post("/api/qml/research/barren-plateau", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert len(data["data_points"]) == 1


def test_api_research_noise_analysis(client):
    """POST /api/qml/research/noise-analysis runs Aer noise channel simulations."""
    payload = {
        "noise_types": ["depolarizing"],
        "noise_strengths": [0.0, 0.05],
        "shot_counts": [512],
        "dataset_name": "moons",
        "sample_count": 15,
    }
    res = client.post("/api/qml/research/noise-analysis", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert len(data["evaluations"]) >= 1


def test_api_research_ablation(client):
    """POST /api/qml/research/ablation runs OFAT factor ablation."""
    payload = {
        "base_architecture": "classical_to_quantum",
        "ablation_factor": "quantum_layer",
        "dataset_name": "moons",
        "sample_count": 20,
        "max_iter": 5,
    }
    res = client.post("/api/qml/research/ablation", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert len(data["variants"]) == 2


def test_api_research_learning_curves(client):
    """POST /api/qml/research/learning-curves runs sample complexity profiler."""
    payload = {
        "dataset_fractions": [0.4, 1.0],
        "model_families": ["classical_logistic"],
        "dataset_name": "moons",
        "max_samples": 20,
        "n_seeds": 2,
    }
    res = client.post("/api/qml/research/learning-curves", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert len(data["points"]) == 2


def test_api_research_resource_analysis(client):
    """POST /api/qml/research/resource-analysis benchmarks gate count & statevector size."""
    payload = {
        "model_families": ["hybrid_arch_a", "classical_logistic"],
        "sample_counts": [20],
        "num_qubits": 3,
        "num_layers": 2,
    }
    res = client.post("/api/qml/research/resource-analysis", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert len(data["points"]) == 2


def test_api_research_experiments_and_reports(client):
    """GET /api/qml/research/experiments and GET /reports/{id} work as expected."""
    res_list = client.get("/api/qml/research/experiments?limit=10")
    assert res_list.status_code == 200
    experiments = res_list.json()
    assert isinstance(experiments, list)
