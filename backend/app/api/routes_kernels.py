"""
routes_kernels.py - FastAPI Router for Quantum Kernel Methods & QSVM Engine.

Endpoints:
  GET  /api/qml/kernels/health
  GET  /api/qml/kernels/feature-maps
  POST /api/qml/kernels/feature-map/build
  POST /api/qml/kernels/kernel/compute
  POST /api/qml/kernels/kernel/matrix
  POST /api/qml/kernels/kernel/validate
  POST /api/qml/kernels/qsvm/train
  POST /api/qml/kernels/qsvm/predict
  POST /api/qml/kernels/benchmark/run
  GET  /api/qml/kernels/experiments
  GET  /api/qml/kernels/experiments/{experiment_id}
"""

from __future__ import annotations
import time
from typing import Dict, Any, List, Optional
import numpy as np
from fastapi import APIRouter, HTTPException, status
import qiskit
import qiskit_aer
import scipy
import sklearn

from backend.app.engines.qml.kernels import (
    FeatureMapConfig,
    FidelityKernelConfig,
    QSVMConfig,
    BaseQuantumFeatureMap,
    FeatureMapFactory,
    QuantumFidelityKernel,
    KernelValidator,
    KernelValidationReport,
    KernelMatrixEngine,
    QuantumSVMClassifier,
    QuantumKernelDatasetLibrary,
    QuantumKernelBenchmarkSuite,
    KernelExperimentRegistry,
    evaluate_classification_metrics,
    compute_kernel_target_alignment,
)
from backend.app.engines.qml.kernels.schemas import (
    KernelHealthResponse,
    FeatureMapCatalogResponse,
    FeatureMapItemSchema,
    FeatureMapBuildRequest,
    FeatureMapBuildResponse,
    PairwiseFidelityRequest,
    PairwiseFidelityResponse,
    KernelMatrixRequest,
    KernelMatrixResponse,
    KernelValidationResultSchema,
    QSVMTrainRequest,
    QSVMTrainResponse,
    QSVMPredictRequest,
    QSVMPredictResponse,
    KernelBenchmarkRequest,
    KernelBenchmarkResponse,
    KernelBenchmarkModelEntry,
)

router = APIRouter(prefix="/api/qml/kernels", tags=["Quantum Machine Learning - Kernels & QSVM"])

# In-memory storage for active trained models
_ACTIVE_MODELS: Dict[str, QuantumSVMClassifier] = {}
_LATEST_MODEL: Optional[QuantumSVMClassifier] = None


@router.get("/health", response_model=KernelHealthResponse)
async def get_kernel_health():
    """Returns software versions, supported feature maps, execution modes, and simulation disclaimers."""
    return KernelHealthResponse(
        status="OPERATIONAL",
        qiskit_version=qiskit.__version__,
        qiskit_aer_version=qiskit_aer.__version__,
        scipy_version=scipy.__version__,
        sklearn_version=sklearn.__version__,
        supported_feature_maps=["zz", "iqp", "pauli", "custom"],
        supported_modes=["statevector", "shots"],
        supported_datasets=[
            "moons",
            "circles",
            "linear",
            "iris_binary",
            "iris_multiclass",
            "pune_land_suitability",
            "infrastructure_risk",
            "property_investment",
        ],
        max_interactive_samples=60,
        hard_samples_limit=150,
        simulation_backend=f"Qiskit Aer {qiskit_aer.__version__} Classical CPU Simulator",
        hardware_disclaimer=(
            "Quantum feature-state preparation and fidelity kernel evaluations are executed locally "
            "using classical CPU simulation via Qiskit Aer. No physical quantum processing unit (QPU) was accessed, "
            "and no quantum advantage is claimed."
        ),
    )


@router.get("/feature-maps", response_model=FeatureMapCatalogResponse)
async def list_feature_maps():
    """Lists supported quantum feature map families and their mathematical characteristics."""
    catalog = [
        FeatureMapItemSchema(
            map_type="zz",
            name="ZZFeatureMap (Havlíček et al. 2019)",
            description="First- and second-order non-linear feature interactions using H, Rz, and CNOT-Rz-CNOT gates.",
            entanglement_supported=["linear", "circular", "full"],
            formula="U_ϕ(x) = exp( i ∑_j x_j Z_j + i ∑_{j<k} (π - x_j)(π - x_k) Z_j Z_k ) H^⊗n",
            depth_scaling="O(n) for linear, O(n^2) for full entanglement",
            parameter_assignment="Exact coordinate mapping with Havlíček nonlinear phase interaction",
        ),
        FeatureMapItemSchema(
            map_type="iqp",
            name="Instantaneous Quantum Polynomial (IQP)",
            description="Commuting diagonal Hamiltonians sandwiched between Hadamard layers, widely studied for quantum advantage conjecture.",
            entanglement_supported=["linear", "circular", "full"],
            formula="U_ϕ(x) = (∏_{j<k} Rzz(2 x_j x_k)) (∏_j Rz(2 x_j)) H^⊗n",
            depth_scaling="O(n) depth with 2-local commuting interactions",
            parameter_assignment="Direct pairwise product couplings",
        ),
        FeatureMapItemSchema(
            map_type="pauli",
            name="General PauliFeatureMap",
            description="Configurable single- and two-body Pauli rotation strings (Z, ZZ, X, XX).",
            entanglement_supported=["linear", "circular"],
            formula="U_ϕ(x) = ∏_{S ⊆ [n]} exp( i ϕ_S(x) P_S ) H^⊗n",
            depth_scaling="Configurable based on Pauli string list",
            parameter_assignment="Flexible multi-basis Pauli encoding",
        ),
        FeatureMapItemSchema(
            map_type="custom",
            name="Parameterized Custom Feature Map",
            description="Domain-tailored ansatz with adjustable scaling factor α and flexible entanglement.",
            entanglement_supported=["linear", "circular", "none"],
            formula="U_ϕ(x, α) = (∏_j Rz(α x_j)) (∏ CNOT) (∏_j Ry(α x_j)) H^⊗n",
            depth_scaling="O(L * n)",
            parameter_assignment="Custom hyperparameter-scaled phase embedding",
        ),
    ]

    return FeatureMapCatalogResponse(
        available_feature_maps=catalog,
        supported_modes=["statevector", "shots"],
        max_qubits_interactive=6,
        hard_qubit_limit=8,
    )


@router.post("/feature-map/build", response_model=FeatureMapBuildResponse)
async def build_feature_map(req: FeatureMapBuildRequest):
    """Builds and compiles a quantum feature map circuit and returns structural metrics and diagram."""
    if req.num_qubits > 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="num_qubits exceeds hard limit of 8 for CPU simulation.",
        )

    fmap_cfg = FeatureMapConfig(
        map_type=req.map_type,
        num_qubits=req.num_qubits,
        repetitions=req.repetitions,
        entanglement=req.entanglement,
        alpha=req.alpha,
    )

    try:
        fmap = FeatureMapFactory.create(fmap_cfg)
        sample_x = np.array(req.sample_input) if req.sample_input else np.linspace(0.1, 0.9, req.num_qubits)
        qc = fmap.build_circuit(sample_x)

        ops = qc.count_ops()
        two_qubit_ops = sum(count for op, count in ops.items() if op in ("cx", "cz", "swap", "rzz", "crx", "cry", "crz"))

        return FeatureMapBuildResponse(
            map_type=req.map_type,
            num_qubits=req.num_qubits,
            repetitions=req.repetitions,
            circuit_depth=qc.depth(),
            total_gates=sum(ops.values()),
            two_qubit_gates=two_qubit_ops,
            input_dimension=fmap.feature_dimension,
            circuit_text_diagram=str(qc.draw(output="text")),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to build feature map: {str(e)}",
        )


@router.post("/kernel/compute", response_model=PairwiseFidelityResponse)
async def compute_pairwise_fidelity(req: PairwiseFidelityRequest):
    """Computes quantum fidelity kernel overlap K(x1, x2) = |<ϕ(x1)|ϕ(x2)>|^2."""
    if req.num_qubits > 8:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="num_qubits exceeds hard limit of 8.")

    fmap_cfg = FeatureMapConfig(
        map_type=req.map_type,
        num_qubits=req.num_qubits,
        repetitions=req.repetitions,
        entanglement=req.entanglement,
    )
    mode = "shots" if req.shots is not None and req.shots > 0 else "statevector"
    kernel_cfg = FidelityKernelConfig(
        mode=mode,
        shots=req.shots or 1024,
        seed=req.seed or 42,
    )

    try:
        fmap = FeatureMapFactory.create(fmap_cfg)
        kernel = QuantumFidelityKernel(fmap, kernel_cfg)

        t0 = time.perf_counter()
        fidelity = kernel.evaluate(np.array(req.x1), np.array(req.x2))
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        res = PairwiseFidelityResponse(
            fidelity=round(fidelity, 6),
            mode_used=mode,
            computation_time_ms=round(elapsed_ms, 2),
        )

        # If shots mode was requested, also compute exact statevector for comparison discrepancy
        if mode == "shots":
            cmp_res = kernel.compare_statevector_vs_shots(
                np.array(req.x1), np.array(req.x2), shot_levels=[req.shots or 1024]
            )
            res.statevector_fidelity = round(float(cmp_res["exact_statevector_fidelity"]), 6)
            if cmp_res["shot_comparisons"]:
                first_cmp = cmp_res["shot_comparisons"][0]
                res.shots_fidelity = round(float(first_cmp["shot_fidelity"]), 6)
                res.shots_discrepancy = round(float(first_cmp["discrepancy"]), 6)
                res.zero_state_counts = int(first_cmp["zero_counts"])
                res.total_shots = int(first_cmp["shots"])

        return res
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Pairwise kernel computation failed: {str(e)}")


@router.post("/kernel/matrix", response_model=KernelMatrixResponse)
async def compute_kernel_matrix(req: KernelMatrixRequest):
    """Computes full symmetric Gram training matrix K[i, j] and runs comprehensive validation."""
    N = len(req.features)
    if N > 150:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Sample size {N} exceeds maximum allowed limit of 150 for CPU simulation.",
        )
    if req.num_qubits > 8:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="num_qubits exceeds hard limit of 8.")

    fmap_cfg = FeatureMapConfig(
        map_type=req.map_type,
        num_qubits=req.num_qubits,
        repetitions=req.repetitions,
        entanglement=req.entanglement,
    )
    kernel_cfg = FidelityKernelConfig(
        mode=req.mode,
        shots=req.shots or 1024,
        seed=req.seed or 42,
    )

    try:
        fmap = FeatureMapFactory.create(fmap_cfg)
        kernel = QuantumFidelityKernel(fmap, kernel_cfg)
        engine = KernelMatrixEngine(kernel)

        X = np.array(req.features, dtype=float)
        K, report, tel = engine.compute_train_matrix(X, regularize_if_needed=False)

        val_schema = KernelValidationResultSchema(
            is_valid=report.is_valid,
            is_symmetric=report.is_symmetric,
            symmetry_error=round(report.symmetry_error, 8),
            diagonal_min=round(report.diagonal_min, 6),
            diagonal_max=round(report.diagonal_max, 6),
            diagonal_valid=report.diagonal_valid,
            is_psd=report.is_psd,
            min_eigenvalue=round(report.min_eigenvalue, 6),
            max_eigenvalue=round(report.max_eigenvalue, 6),
            condition_number=round(report.condition_number, 4) if report.condition_number is not None else None,
            correction_applied=report.correction_applied,
            warnings=report.warnings,
        )

        preview_size = min(10, N)
        preview = [[round(float(K[i, j]), 4) for j in range(preview_size)] for i in range(preview_size)]
        full_mat = [[round(float(K[i, j]), 4) for j in range(N)] for i in range(N)] if N <= 60 else None

        return KernelMatrixResponse(
            matrix_shape=list(K.shape),
            mode=req.mode,
            matrix_preview=preview,
            full_matrix=full_mat,
            validation=val_schema,
            unique_pairs_computed=tel["unique_pairs_evaluated"],
            circuit_evaluations=tel["circuit_evaluations"],
            computation_time_ms=tel["elapsed_ms"],
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Kernel matrix computation failed: {str(e)}")


@router.post("/kernel/validate", response_model=KernelValidationResultSchema)
async def validate_existing_matrix(payload: Dict[str, Any]):
    """Validates properties of an arbitrary provided kernel matrix (symmetry, diagonal, eigenvalues, PSD)."""
    if "matrix" not in payload:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Request must contain 'matrix' field.")

    try:
        K = np.array(payload["matrix"], dtype=float)
        tol = float(payload.get("tolerance", 1e-5))
        report = KernelValidator.validate(K, tolerance=tol)

        return KernelValidationResultSchema(
            is_valid=report.is_valid,
            is_symmetric=report.is_symmetric,
            symmetry_error=round(report.symmetry_error, 8),
            diagonal_min=round(report.diagonal_min, 6),
            diagonal_max=round(report.diagonal_max, 6),
            diagonal_valid=report.diagonal_valid,
            is_psd=report.is_psd,
            min_eigenvalue=round(report.min_eigenvalue, 6),
            max_eigenvalue=round(report.max_eigenvalue, 6),
            condition_number=round(report.condition_number, 4) if report.condition_number is not None else None,
            correction_applied=report.correction_applied,
            warnings=report.warnings,
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Matrix validation failed: {str(e)}")


@router.post("/qsvm/train", response_model=QSVMTrainResponse)
async def train_qsvm(req: QSVMTrainRequest):
    """Trains a Quantum Support Vector Machine on a selected benchmark or domain dataset."""
    global _LATEST_MODEL
    if req.num_samples > 150:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Sample count {req.num_samples} exceeds maximum limit of 150 for local simulation.",
        )
    if req.num_qubits > 8:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="num_qubits exceeds hard limit of 8.")

    # 1. Load dataset with zero data leakage
    try:
        dataset = QuantumKernelDatasetLibrary.load(
            name=req.dataset_name,
            n_samples=req.num_samples,
            noise=req.noise,
            test_size=req.test_split,
            target_qubits=req.num_qubits,
            random_state=req.seed,
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to load dataset: {str(e)}")

    # 2. Configure QSVM
    fmap_cfg = FeatureMapConfig(
        map_type=req.map_type,
        num_qubits=req.num_qubits,
        repetitions=req.repetitions,
        entanglement=req.entanglement,
    )
    kernel_cfg = FidelityKernelConfig(
        mode=req.mode,
        shots=req.shots or 1024,
        seed=req.seed,
    )
    qsvm_cfg = QSVMConfig(
        feature_map=fmap_cfg,
        kernel=kernel_cfg,
        C=req.C,
        regularize_kernel=req.regularize_kernel,
        probability=True,
    )

    t0_start = time.perf_counter()
    qsvm = QuantumSVMClassifier(qsvm_cfg)

    # 3. Fit QSVM
    try:
        qsvm.fit(dataset.X_train, dataset.y_train)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"QSVM fit failed: {str(e)}")

    # 4. Predict on train and test
    y_pred_tr = qsvm.predict(dataset.X_train)
    y_pred_te = qsvm.predict(dataset.X_test)

    train_acc = float(np.mean(y_pred_tr == dataset.y_train))
    test_acc = float(np.mean(y_pred_te == dataset.y_test))

    # Evaluate detailed test metrics
    try:
        y_prob_te = qsvm.predict_proba(dataset.X_test)
    except Exception:
        y_prob_te = None

    class_metrics = evaluate_classification_metrics(
        y_true=dataset.y_test,
        y_pred=y_pred_te,
        y_proba=y_prob_te,
        task_type=dataset.task_type,
    )

    total_time_ms = (time.perf_counter() - t0_start) * 1000.0

    # Validation schema
    rep = qsvm.validation_report_
    val_schema = KernelValidationResultSchema(
        is_valid=rep.is_valid,
        is_symmetric=rep.is_symmetric,
        symmetry_error=round(rep.symmetry_error, 8),
        diagonal_min=round(rep.diagonal_min, 6),
        diagonal_max=round(rep.diagonal_max, 6),
        diagonal_valid=rep.diagonal_valid,
        is_psd=rep.is_psd,
        min_eigenvalue=round(rep.min_eigenvalue, 6),
        max_eigenvalue=round(rep.max_eigenvalue, 6),
        condition_number=round(rep.condition_number, 4) if rep.condition_number is not None else None,
        correction_applied=rep.correction_applied,
        warnings=rep.warnings,
    )

    # Register experiment
    exp_id = KernelExperimentRegistry.register_experiment(
        dataset_name=req.dataset_name,
        dataset_provenance=dataset.provenance,
        feature_map_type=req.map_type,
        num_qubits=req.num_qubits,
        kernel_mode=req.mode,
        train_samples=len(dataset.X_train),
        test_samples=len(dataset.X_test),
        train_accuracy=round(train_acc, 4),
        test_accuracy=round(test_acc, 4),
        num_support_vectors=qsvm.num_support_vectors,
        metrics=class_metrics,
        telemetry=qsvm.telemetry_,
    )

    _ACTIVE_MODELS[exp_id] = qsvm
    _LATEST_MODEL = qsvm

    return QSVMTrainResponse(
        experiment_id=exp_id,
        success=True,
        dataset_name=dataset.name,
        dataset_provenance=dataset.provenance,
        task_type=dataset.task_type,
        num_classes=len(np.unique(dataset.y)),
        train_samples=len(dataset.X_train),
        test_samples=len(dataset.X_test),
        num_support_vectors=qsvm.num_support_vectors,
        support_vector_ratio=qsvm.telemetry_.get("support_vector_ratio", 0.0),
        train_accuracy=round(train_acc, 4),
        test_accuracy=round(test_acc, 4),
        kernel_build_time_ms=qsvm.telemetry_.get("kernel_build_time_ms", 0.0),
        training_time_ms=qsvm.telemetry_.get("svm_opt_time_ms", 0.0),
        total_time_ms=round(total_time_ms, 2),
        kernel_validation=val_schema,
        confusion_matrix=class_metrics.get("confusion_matrix"),
        classification_report=class_metrics,
    )


@router.post("/qsvm/predict", response_model=QSVMPredictResponse)
async def predict_qsvm(req: QSVMPredictRequest):
    """Generates predictions and decision function scores using the trained QSVM."""
    global _LATEST_MODEL
    model = _LATEST_MODEL
    if model is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No trained QSVM model available. Please call /api/qml/kernels/qsvm/train first.",
        )

    t0 = time.perf_counter()
    try:
        X_eval = np.array(req.features, dtype=float)
        preds = model.predict(X_eval)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        scores = None
        try:
            df = model.decision_function(X_eval)
            if df.ndim == 1:
                scores = [[round(float(s), 4)] for s in df]
            else:
                scores = [[round(float(s), 4) for s in row] for row in df]
        except Exception:
            scores = None

        return QSVMPredictResponse(
            predictions=[int(p) for p in preds],
            decision_scores=scores,
            inference_time_ms=round(elapsed_ms, 2),
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Prediction failed: {str(e)}")


@router.post("/benchmark/run", response_model=KernelBenchmarkResponse)
async def run_kernel_benchmark(req: KernelBenchmarkRequest):
    """Executes fair 7-model comparative benchmark across identical train/test splits."""
    if req.num_samples > 120:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Sample size {req.num_samples} exceeds benchmark limit of 120 for local simulation.",
        )
    if req.num_qubits > 8:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="num_qubits exceeds hard limit of 8.")

    try:
        dataset = QuantumKernelDatasetLibrary.load(
            name=req.dataset_name,
            n_samples=req.num_samples,
            noise=req.noise,
            test_size=0.25,
            target_qubits=req.num_qubits,
            random_state=req.seed,
        )

        fmap_cfg = FeatureMapConfig(
            map_type=req.map_type,
            num_qubits=req.num_qubits,
            repetitions=req.repetitions,
            entanglement=req.entanglement,
        )
        kernel_cfg = FidelityKernelConfig(
            mode=req.mode,
            shots=req.shots or 1024,
            seed=req.seed,
        )
        qsvm_cfg = QSVMConfig(
            feature_map=fmap_cfg,
            kernel=kernel_cfg,
            C=req.C,
            probability=True,
        )
        qsvm = QuantumSVMClassifier(qsvm_cfg)

        benchmark_result = QuantumKernelBenchmarkSuite.run_benchmark(
            qsvm=qsvm,
            dataset=dataset,
            seed=req.seed,
        )

        model_entries = [
            KernelBenchmarkModelEntry(
                model_name=m["model_name"],
                model_family=m["model_family"],
                kernel_type=m["kernel_type"],
                accuracy=m["accuracy"],
                precision=m["precision"],
                recall=m["recall"],
                f1_score=m["f1_score"],
                roc_auc=m.get("roc_auc"),
                training_time_ms=m["training_time_ms"],
                inference_time_ms=m["inference_time_ms"],
            )
            for m in benchmark_result["models"]
        ]

        # Extract QSVM and best classical accuracy for summary
        qsvm_entry = next((m for m in model_entries if m.model_family == "Quantum"), None)
        classical_entries = [m for m in model_entries if m.model_family == "Classical"]
        best_classical = max(classical_entries, key=lambda m: m.accuracy) if classical_entries else None

        summary = (
            f"Dataset: {dataset.name} ({dataset.provenance}). "
            f"QSVM Test Accuracy: {qsvm_entry.accuracy if qsvm_entry else 'N/A'}. "
            f"Best Classical Baseline: {best_classical.model_name if best_classical else 'N/A'} "
            f"({best_classical.accuracy if best_classical else 'N/A'}). "
            f"Evaluated on identical splits with strictly zero data leakage."
        )

        return KernelBenchmarkResponse(
            dataset_name=dataset.name,
            dataset_provenance=dataset.provenance,
            sample_count=len(dataset.y),
            feature_count=dataset.X.shape[1],
            test_split=0.25,
            models=model_entries,
            kernel_alignment=benchmark_result.get("kernel_target_alignment"),
            comparison_summary=summary,
            hardware_disclaimer=(
                "All models evaluated on identical CPU architecture. QSVM kernel matrix simulated with "
                f"Qiskit Aer {qiskit_aer.__version__}. No physical quantum processor was used."
            ),
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Benchmark execution failed: {str(e)}")


@router.get("/experiments", response_model=List[Dict[str, Any]])
async def list_kernel_experiments(limit: int = 20):
    """Returns historical QSVM training experiment summaries."""
    return KernelExperimentRegistry.list_experiments(limit=limit)


@router.get("/experiments/{experiment_id}")
async def get_kernel_experiment(experiment_id: str):
    """Retrieves full telemetry, validation metrics, and configuration for an experiment."""
    rec = KernelExperimentRegistry.get_experiment(experiment_id)
    if not rec:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Experiment '{experiment_id}' not found.",
        )
    return rec
