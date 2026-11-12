"""
routes_qml_research.py - FastAPI Router for QML Scientific Research & Validation Engine.

Phase 05.6 Endpoints:
  GET  /api/qml/research/health
  POST /api/qml/research/multi-seed
  POST /api/qml/research/cross-validation
  POST /api/qml/research/statistical-comparison
  POST /api/qml/research/kernel-analysis
  POST /api/qml/research/barren-plateau
  POST /api/qml/research/noise-analysis
  POST /api/qml/research/ablation
  POST /api/qml/research/learning-curves
  POST /api/qml/research/resource-analysis
  GET  /api/qml/research/experiments
  GET  /api/qml/research/experiments/{experiment_id}
  GET  /api/qml/research/reports/{experiment_id}
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, status
import qiskit
import qiskit_aer
import scipy
import sklearn

from backend.app.engines.qml.research import (
    ResearchHealthResponse,
    MultiSeedRequest,
    MultiSeedResponse,
    CrossValidationRequest,
    CrossValidationResponse,
    StatisticalComparisonRequest,
    StatisticalComparisonResponse,
    KernelConcentrationRequest,
    KernelConcentrationResponse,
    BarrenPlateauRequest,
    BarrenPlateauResponse,
    NoiseAnalysisRequest,
    NoiseAnalysisResponse,
    AblationRequest,
    AblationResponse,
    LearningCurveRequest,
    LearningCurveResponse,
    ResourceAnalysisRequest,
    ResourceAnalysisResponse,
    ResearchReport,
    MultiSeedConfig,
    CrossValidationConfig,
    StatisticalComparisonConfig,
    KernelConcentrationConfig,
    BarrenPlateauConfig,
    NoiseAnalysisConfig,
    AblationConfig,
    LearningCurveConfig,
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
    ModelFamily,
    StatisticalTestType,
    CorrectionMethod,
    AblationFactor,
)

router = APIRouter(prefix="/api/qml/research", tags=["Quantum Machine Learning - Scientific Research"])


@router.get("/health", response_model=ResearchHealthResponse)
async def get_research_health():
    """Returns software versions, supported research engines, and simulation disclaimers."""
    return ResearchHealthResponse(
        status="OPERATIONAL",
        qiskit_version=qiskit.__version__,
        qiskit_aer_version=qiskit_aer.__version__,
        scipy_version=scipy.__version__,
        sklearn_version=sklearn.__version__,
        supported_research_modules=[
            "multi_seed_variance",
            "leakage_free_cross_validation",
            "statistical_hypothesis_testing",
            "hilbert_kernel_concentration",
            "barren_plateau_trainability",
            "noise_and_finite_shot_robustness",
            "controlled_factor_ablation",
            "sample_complexity_learning_curves",
            "computational_resource_profiling",
            "automated_scientific_report_generation",
        ],
        supported_statistical_tests=[
            "paired_ttest",
            "wilcoxon",
            "mcnemar",
            "bootstrap_confidence_interval",
        ],
        supported_noise_models=[
            "depolarizing",
            "bit_flip",
            "phase_flip",
            "readout_error",
        ],
        disclaimer=(
            "Quantum Estate X Research Engine operates strictly under empirical validation principles. "
            "All quantum circuit evaluations are simulated locally on CPU via Qiskit Aer (C++). "
            "Zero claims of quantum advantage or supremacy are made. Statistical significance does not equal quantum advantage."
        ),
    )


@router.post("/multi-seed", response_model=MultiSeedResponse)
async def run_multi_seed_experiment(req: MultiSeedRequest):
    """Executes multi-seed evaluation across deterministic seeds and aggregates variance statistics."""
    try:
        cfg = MultiSeedConfig(
            seeds=req.seeds,
            dataset_name=req.dataset_name,
            sample_count=req.sample_count,
            test_split=req.test_split,
            model_family=ModelFamily(req.model_family) if req.model_family in [m.value for m in ModelFamily] else req.model_family,
            max_iter=req.max_iter,
            learning_rate=req.learning_rate,
            noise=req.noise,
        )
        res = MultiSeedExperimentEngine.run_multi_seed_study(cfg)

        # Generate accompanying scientific report
        report = ScientificReportGenerator.generate_report(
            experiment_id=res.experiment_id,
            title=f"Multi-Seed Variance Study: {req.model_family} on {res.dataset_name}",
            research_question=f"How stable is the initialization and performance of {req.model_family} across varying random seeds?",
            hypothesis=f"Model {req.model_family} achieves consistent convergence across diverse seed partitions.",
            dataset_name=res.dataset_name,
            dataset_provenance=res.dataset_provenance,
            sample_count=req.sample_count,
            feature_count=2,
            model_configurations={"model_family": req.model_family, "max_iter": req.max_iter},
            methodology="Repeated multi-seed training and test evaluations across deterministic seed sequence.",
            seeds=res.seeds_evaluated,
            metrics_summary=res.test_summary.model_dump(),
            statistical_analysis={"failure_rate": res.test_summary.failure_rate, "iqr": res.test_summary.iqr},
            resource_analysis={"execution_time_ms": res.execution_time_ms},
            robustness_analysis={"variance": res.test_summary.std ** 2},
        )

        ResearchExperimentRegistry.register_experiment(
            experiment_type="multi_seed",
            dataset_name=res.dataset_name,
            dataset_provenance=res.dataset_provenance,
            sample_count=req.sample_count,
            models_evaluated=[req.model_family],
            parameters=req.model_dump(),
            metrics=res.test_summary.model_dump(),
            report=report.model_dump(),
            experiment_id=res.experiment_id,
        )

        return res
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Multi-seed study failed: {str(e)}")


@router.post("/cross-validation", response_model=CrossValidationResponse)
async def run_cross_validation_experiment(req: CrossValidationRequest):
    """Executes K-fold cross validation with strict data leakage prevention."""
    try:
        cfg = CrossValidationConfig(
            n_splits=req.n_splits,
            stratified=req.stratified,
            dataset_name=req.dataset_name,
            sample_count=req.sample_count,
            model_family=ModelFamily(req.model_family) if req.model_family in [m.value for m in ModelFamily] else req.model_family,
            seed=req.seed,
            max_iter=req.max_iter,
            learning_rate=req.learning_rate,
        )
        res = ResearchCrossValidationEngine.run_cross_validation(cfg)

        report = ScientificReportGenerator.generate_report(
            experiment_id=res.experiment_id,
            title=f"{res.n_splits}-Fold Cross-Validation: {req.model_family} on {res.dataset_name}",
            research_question=f"Does {req.model_family} generalize reliably across unobserved validation partitions?",
            hypothesis=f"{req.model_family} maintains low generalization gap between training and validation folds.",
            dataset_name=res.dataset_name,
            dataset_provenance=res.dataset_provenance,
            sample_count=req.sample_count,
            feature_count=2,
            model_configurations={"model_family": req.model_family, "n_splits": res.n_splits},
            methodology="Leakage-free Stratified K-Fold CV. Preprocessors fitted strictly within training partitions.",
            seeds=[req.seed],
            metrics_summary=res.val_distribution.model_dump(),
            statistical_analysis={"train_dist": res.train_distribution.model_dump(), "val_dist": res.val_distribution.model_dump()},
            resource_analysis={"total_folds": res.n_splits},
            robustness_analysis={"generalization_gap": round(res.train_distribution.mean - res.val_distribution.mean, 4)},
        )

        ResearchExperimentRegistry.register_experiment(
            experiment_type="cross_validation",
            dataset_name=res.dataset_name,
            dataset_provenance=res.dataset_provenance,
            sample_count=req.sample_count,
            models_evaluated=[req.model_family],
            parameters=req.model_dump(),
            metrics=res.val_distribution.model_dump(),
            report=report.model_dump(),
            experiment_id=res.experiment_id,
        )

        return res
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Cross-validation failed: {str(e)}")


@router.post("/statistical-comparison", response_model=StatisticalComparisonResponse)
async def run_statistical_comparison(req: StatisticalComparisonRequest):
    """Executes paired head-to-head hypothesis tests (Wilcoxon/T-test/McNemar) with p-value corrections."""
    try:
        cfg = StatisticalComparisonConfig(
            model_a=ModelFamily(req.model_a) if req.model_a in [m.value for m in ModelFamily] else req.model_a,
            model_b=ModelFamily(req.model_b) if req.model_b in [m.value for m in ModelFamily] else req.model_b,
            dataset_name=req.dataset_name,
            sample_count=req.sample_count,
            n_evaluations=req.n_evaluations,
            test_type=StatisticalTestType(req.test_type) if req.test_type in [t.value for t in StatisticalTestType] else req.test_type,
            correction=CorrectionMethod(req.correction) if req.correction in [c.value for c in CorrectionMethod] else req.correction,
            confidence_level=req.confidence_level,
            base_seed=req.base_seed,
        )
        res = StatisticalComparisonEngine.compare_models(cfg)

        primary = res.results[0]
        report = ScientificReportGenerator.generate_report(
            experiment_id=res.experiment_id,
            title=f"Statistical Hypothesis Test: {req.model_a} vs {req.model_b}",
            research_question=f"Is there a statistically significant difference in predictive accuracy between {req.model_a} and {req.model_b}?",
            hypothesis=f"There is a non-zero performance difference between {req.model_a} and {req.model_b}.",
            dataset_name=res.dataset_name,
            dataset_provenance=res.dataset_provenance,
            sample_count=req.sample_count,
            feature_count=2,
            model_configurations={"model_a": req.model_a, "model_b": req.model_b},
            methodology=f"Paired multi-split comparison (N={res.n_samples} pairs). {primary.test_type} with {req.correction} correction.",
            seeds=[req.base_seed + i * 17 for i in range(res.n_samples)],
            metrics_summary={"model_a_mean": primary.model_a_mean, "model_b_mean": primary.model_b_mean, "diff": primary.mean_difference},
            statistical_analysis={
                "p_value": primary.p_value,
                "statistic": primary.test_statistic,
                "significant": primary.significant_at_alpha,
                "effect_size": primary.effect_size_value,
            },
            resource_analysis={"pairs_evaluated": res.n_samples},
            robustness_analysis={"confidence_interval": primary.confidence_interval},
            conclusion=res.scientific_interpretation,
        )

        ResearchExperimentRegistry.register_experiment(
            experiment_type="statistical_comparison",
            dataset_name=res.dataset_name,
            dataset_provenance=res.dataset_provenance,
            sample_count=req.sample_count,
            models_evaluated=[req.model_a, req.model_b],
            parameters=req.model_dump(),
            metrics={"p_value": primary.p_value, "mean_diff": primary.mean_difference},
            report=report.model_dump(),
            experiment_id=res.experiment_id,
        )

        return res
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Statistical comparison failed: {str(e)}")


@router.post("/kernel-analysis", response_model=KernelConcentrationResponse)
async def run_kernel_concentration_analysis(req: KernelConcentrationRequest):
    """Analyzes Hilbert space kernel concentration, eigenvalue spectra, and effective ranks."""
    try:
        cfg = KernelConcentrationConfig(
            qubit_range=req.qubit_range,
            feature_maps=req.feature_maps,
            reps_range=req.reps_range,
            dataset_name=req.dataset_name,
            sample_count=req.sample_count,
            seed=req.seed,
        )
        res = KernelConcentrationAnalyzer.analyze_concentration(cfg)
        return res
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Kernel analysis failed: {str(e)}")


@router.post("/barren-plateau", response_model=BarrenPlateauResponse)
async def run_barren_plateau_diagnostics(req: BarrenPlateauRequest):
    """Diagnoses variational quantum circuit trainability and gradient variance decay."""
    try:
        cfg = BarrenPlateauConfig(
            qubit_range=req.qubit_range,
            depth_range=req.depth_range,
            ansatz_types=req.ansatz_types,
            num_parameter_samples=req.num_parameter_samples,
            num_data_samples=req.num_data_samples,
            seed=req.seed,
        )
        res = BarrenPlateauDiagnostics.diagnose_trainability(cfg)
        return res
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Barren plateau diagnostics failed: {str(e)}")


@router.post("/noise-analysis", response_model=NoiseAnalysisResponse)
async def run_noise_sensitivity_analysis(req: NoiseAnalysisRequest):
    """Simulates quantum noise channels and finite-shot measurement sensitivity in Qiskit Aer."""
    try:
        cfg = NoiseAnalysisConfig(
            noise_types=req.noise_types,
            noise_strengths=req.noise_strengths,
            shot_counts=req.shot_counts,
            dataset_name=req.dataset_name,
            sample_count=req.sample_count,
            seed=req.seed,
        )
        res = QuantumNoiseAnalyzer.analyze_noise_robustness(cfg)
        return res
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Noise analysis failed: {str(e)}")


@router.post("/ablation", response_model=AblationResponse)
async def run_ablation_experiment(req: AblationRequest):
    """Executes controlled one-factor-at-a-time (OFAT) architectural ablation studies."""
    try:
        cfg = AblationConfig(
            base_architecture=req.base_architecture,
            ablation_factor=AblationFactor(req.ablation_factor) if req.ablation_factor in [f.value for f in AblationFactor] else req.ablation_factor,
            dataset_name=req.dataset_name,
            sample_count=req.sample_count,
            seed=req.seed,
            max_iter=req.max_iter,
        )
        res = AblationStudyEngine.run_ablation_study(cfg)
        return res
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Ablation study failed: {str(e)}")


@router.post("/learning-curves", response_model=LearningCurveResponse)
async def run_learning_curve_profiler(req: LearningCurveRequest):
    """Profiles sample complexity trajectories across variable training set fractions."""
    try:
        cfg = LearningCurveConfig(
            dataset_fractions=req.dataset_fractions,
            model_families=req.model_families,
            dataset_name=req.dataset_name,
            max_samples=req.max_samples,
            n_seeds=req.n_seeds,
            base_seed=req.base_seed,
        )
        res = LearningCurveProfiler.generate_learning_curves(cfg)
        return res
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Learning curves failed: {str(e)}")


@router.post("/resource-analysis", response_model=ResourceAnalysisResponse)
async def run_resource_profiling(req: ResourceAnalysisRequest):
    """Measures CPU simulation runtime and estimates quantum circuit gate and memory requirements."""
    try:
        res = ResourceProfilingEngine.profile_computational_resources(
            model_families=req.model_families,
            sample_counts=req.sample_counts,
            num_qubits=req.num_qubits,
            num_layers=req.num_layers,
        )
        return res
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Resource profiling failed: {str(e)}")


@router.get("/experiments", response_model=List[Dict[str, Any]])
async def list_research_experiments(limit: int = 50):
    """Returns summaries of historical research experiments."""
    return ResearchExperimentRegistry.list_experiments(limit=limit)


@router.get("/experiments/{experiment_id}")
async def get_research_experiment(experiment_id: str):
    """Retrieves full configuration, metrics, and parameters of a research experiment."""
    rec = ResearchExperimentRegistry.get_experiment(experiment_id)
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Experiment '{experiment_id}' not found.")
    return rec


@router.get("/reports/{experiment_id}")
async def get_research_report(experiment_id: str):
    """Retrieves full publication-grade scientific report for an experiment."""
    rep = ResearchExperimentRegistry.get_report(experiment_id)
    if not rep:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Scientific report for '{experiment_id}' not found.")
    return rep


# ── QML Scientific Export Endpoints ──────────────────────────────────────────

@router.get("/experiments/export/csv", summary="Export QML Experiments History to CSV")
async def export_qml_experiments_csv(limit: int = 100):
    from backend.app.services.export_service import create_csv_response
    exps = ResearchExperimentRegistry.list_experiments(limit=limit)
    rows = []
    for e in exps:
        rows.append({
            "experiment_id": e.get("experiment_id"),
            "study_type": e.get("study_type"),
            "dataset_name": e.get("dataset_name"),
            "primary_metric": e.get("primary_metric"),
            "created_at": e.get("created_at"),
            "reproducibility_hash": e.get("reproducibility_hash"),
        })
    return create_csv_response(rows=rows or [{"experiment_id": "none", "study_type": "none"}], filename="qml_research_experiments.csv")


@router.get("/experiments/export/json", summary="Export QML Experiments History to JSON")
async def export_qml_experiments_json(limit: int = 100):
    from backend.app.services.export_service import create_json_response
    exps = ResearchExperimentRegistry.list_experiments(limit=limit)
    return create_json_response(data=exps, filename="qml_research_experiments.json")


@router.get("/reports/{experiment_id}/export/report", summary="Export QML Report to Printable HTML")
async def export_qml_report_html(experiment_id: str):
    from backend.app.services.export_service import create_html_report_response
    rep = ResearchExperimentRegistry.get_report(experiment_id)
    if not rep:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Report '{experiment_id}' not found.")

    m = rep.metrics
    table_rows = [
        ["Study Type", rep.study_type],
        ["Dataset", rep.dataset_name],
        ["Model Architecture", rep.model_architecture],
        ["Quantum Accuracy", f"{m.quantum_accuracy:.4f}" if m.quantum_accuracy is not None else "N/A"],
        ["Classical Baseline", f"{m.classical_baseline_accuracy:.4f}" if m.classical_baseline_accuracy is not None else "N/A"],
        ["Quantum Advantage", "YES" if m.quantum_advantage_observed else "NO"],
        ["Execution Time", f"{m.execution_time_seconds:.2f} s"],
    ]

    tables = [{
        "title": "Quantum vs. Classical Scientific Validation Metrics",
        "headers": ["Metric", "Value"],
        "rows": table_rows,
    }]

    metadata = {
        "experiment_id": rep.experiment_id,
        "title": rep.title,
        "created_at": rep.created_at,
        "sha256": rep.reproducibility_hash[:16] + "...",
    }

    return create_html_report_response(
        title=f"QML Scientific Research Report — {rep.title}",
        subtitle=f"Experiment {rep.experiment_id}",
        metadata=metadata,
        tables=tables,
        notes=rep.executive_summary,
        filename=f"qml_report_{experiment_id}.html",
    )


@router.get("/reports/{experiment_id}/export/pdf", summary="Export QML Report to Genuine Binary PDF")
async def export_qml_report_pdf(experiment_id: str):
    from backend.app.services.export_service import create_pdf_response
    rep = ResearchExperimentRegistry.get_report(experiment_id)
    if not rep:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Report '{experiment_id}' not found.")

    m = rep.metrics
    table_rows = [
        ["Study Type", rep.study_type],
        ["Dataset", rep.dataset_name],
        ["Model Architecture", rep.model_architecture],
        ["Quantum Accuracy", f"{m.quantum_accuracy:.4f}" if m.quantum_accuracy is not None else "N/A"],
        ["Classical Baseline", f"{m.classical_baseline_accuracy:.4f}" if m.classical_baseline_accuracy is not None else "N/A"],
        ["Quantum Advantage", "YES" if m.quantum_advantage_observed else "NO"],
        ["Execution Time", f"{m.execution_time_seconds:.2f} s"],
    ]

    tables = [{
        "title": "Quantum vs. Classical Scientific Validation Metrics",
        "headers": ["Metric", "Value"],
        "rows": table_rows,
    }]

    metadata = {
        "experiment_id": rep.experiment_id,
        "title": rep.title,
        "created_at": rep.created_at,
        "sha256": rep.reproducibility_hash[:16] + "...",
    }

    return create_pdf_response(
        title=f"QML Scientific Research Report — {rep.title}",
        subtitle=f"Experiment {rep.experiment_id}",
        metadata=metadata,
        tables=tables,
        notes=rep.executive_summary,
        filename=f"qml_report_{experiment_id}.pdf",
    )

