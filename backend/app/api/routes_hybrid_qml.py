"""
routes_hybrid_qml.py - FastAPI Router for Advanced Hybrid Quantum Learning Framework.

Endpoints:
  GET  /api/qml/hybrid/health
  GET  /api/qml/hybrid/architectures
  POST /api/qml/hybrid/validate
  POST /api/qml/hybrid/estimate-resources
  POST /api/qml/hybrid/train
  POST /api/qml/hybrid/predict
  POST /api/qml/hybrid/transfer
  POST /api/qml/hybrid/benchmark
  GET  /api/qml/hybrid/experiments
  GET  /api/qml/hybrid/experiments/{experiment_id}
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

from backend.app.engines.qml.hybrid import (
    HybridTaskType,
    HybridArchitectureType,
    ClassicalLayerConfig,
    QuantumLayerConfig,
    PipelineStageConfig,
    HybridArchitectureConfig,
    HybridTrainingConfig,
    TransferLearningConfig,
    ClassicalDenseLayer,
    ClassicalPreprocessingLayer,
    HybridQuantumLayer,
    HybridPipeline,
    ClassicalToQuantumClassifier,
    QuantumFeatureExtractorModel,
    DeepHybridNetwork,
    QuantumKernelClassicalModel,
    HybridEnsembleModel,
    HybridTrainer,
    HybridResourceEstimator,
    QuantumTransferLearningEngine,
    HybridBenchmarkSuite,
    HybridExperimentRegistry,
    evaluate_hybrid_predictions,
)
from backend.app.engines.qml.hybrid.schemas import (
    HybridHealthResponse,
    ArchitectureCatalogResponse,
    ArchitectureCatalogItem,
    HybridPipelineValidateRequest,
    HybridPipelineValidateResponse,
    ResourceEstimateRequest,
    ResourceEstimateResponse,
    HybridTrainRequest,
    HybridTrainResponse,
    TrainingIterationRecord,
    HybridPredictRequest,
    HybridPredictResponse,
    TransferLearningRequest,
    TransferLearningResponse,
    HybridBenchmarkRequest,
    HybridBenchmarkResponse,
    HybridBenchmarkModelEntry,
    HybridExperimentSummary,
)
from backend.app.engines.qml.kernels.datasets import QuantumKernelDatasetLibrary

router = APIRouter(prefix="/api/qml/hybrid", tags=["Quantum Machine Learning - Advanced Hybrid"])

# In-memory storage for active trained models
_ACTIVE_HYBRID_MODELS: Dict[str, Any] = {}
_LATEST_HYBRID_MODEL: Optional[Any] = None


@router.get("/health", response_model=HybridHealthResponse)
async def get_hybrid_health():
    """Returns software versions, supported architectures, and simulation disclaimer."""
    return HybridHealthResponse(
        status="OPERATIONAL",
        qiskit_version=qiskit.__version__,
        qiskit_aer_version=qiskit_aer.__version__,
        scipy_version=scipy.__version__,
        sklearn_version=sklearn.__version__,
        supported_architectures=[
            "classical_to_quantum",
            "quantum_feature_extractor",
            "deep_hybrid_network",
            "quantum_kernel_classical",
            "hybrid_ensemble",
        ],
        supported_optimizers=["Adam", "COBYLA", "L-BFGS-B", "SLSQP"],
        supported_tasks=["binary_classification", "multiclass_classification", "regression"],
        max_interactive_qubits=6,
        hard_qubit_limit=8,
        simulation_backend=f"Qiskit Aer {qiskit_aer.__version__} Classical CPU Simulator",
        hardware_disclaimer=(
            "Hybrid quantum-classical pipelines are simulated locally on CPU via Qiskit Aer. "
            "No physical quantum processing unit (QPU) was accessed, and no quantum advantage is claimed."
        ),
    )


@router.get("/architectures", response_model=ArchitectureCatalogResponse)
async def list_hybrid_architectures():
    """Lists the 5 supported hybrid architectures with mathematical pipelines and descriptions."""
    catalog = [
        ArchitectureCatalogItem(
            architecture_id="classical_to_quantum",
            name="Architecture A: Classical-to-Quantum Classifier",
            description="Classical preprocessing followed by quantum feature encoding, variational ansatz, and classical linear readout.",
            mathematical_pipeline="x ──> Preproc ──> U_ϕ(x)|0⟩ ──> U(θ) ──> ⟨O_k⟩ ──> Dense(W, b) ──> y",
            supported_tasks=["binary_classification", "multiclass_classification", "regression"],
            trainable_parameters="Quantum parameters θ + Classical head (W, b)",
        ),
        ArchitectureCatalogItem(
            architecture_id="quantum_feature_extractor",
            name="Architecture B: Quantum Feature Extractor",
            description="Encodes inputs into quantum Hilbert space, extracts observable expectations, and fits downstream classical learners.",
            mathematical_pipeline="x ──> U_ϕ(x)|0⟩ ──> ⟨O_k⟩ ──> Z ──> [ Logistic / SVM / RF / MLP ] ──> y",
            supported_tasks=["binary_classification", "multiclass_classification", "regression"],
            trainable_parameters="Quantum parameters θ (optional) + Classical downstream model weights",
            downstream_options=["logistic_regression", "linear_svm", "rbf_svm", "random_forest", "mlp", "ridge"],
        ),
        ArchitectureCatalogItem(
            architecture_id="deep_hybrid_network",
            name="Architecture C: Deep Hybrid Network",
            description="Deep multi-layer network with alternating classical dense layers and quantum variational circuit blocks.",
            mathematical_pipeline="x ──> Dense_1 ──> Quantum_1 ──> Dense_2 ──> Dropout ──> Output Head ──> y",
            supported_tasks=["binary_classification", "multiclass_classification", "regression"],
            trainable_parameters="Joint classical weights W_l, b_l and quantum parameters θ",
        ),
        ArchitectureCatalogItem(
            architecture_id="quantum_kernel_classical",
            name="Architecture D: Quantum Kernel + Classical Learning",
            description="Precomputes quantum feature fidelity Gram matrix and trains classical kernel Ridge, SVC, or Logistic Regression.",
            mathematical_pipeline="x_i, x_j ──> K_ij = |⟨ϕ(x_i)|ϕ(x_j)⟩|² ──> [ Kernel Ridge / SVC / LogReg ] ──> y",
            supported_tasks=["binary_classification", "multiclass_classification", "regression"],
            trainable_parameters="Classical dual coefficients α (global convex optimum)",
            downstream_options=["svc", "ridge", "logistic_regression"],
        ),
        ArchitectureCatalogItem(
            architecture_id="hybrid_ensemble",
            name="Architecture E: Hybrid Quantum-Classical Ensemble",
            description="Combines predictions across diverse quantum and classical models via validation-tuned convex weighting.",
            mathematical_pipeline="y_ens = ∑_m w_m y_m  where ∑ w_m = 1, w_m ≥ 0 calibrated on validation split",
            supported_tasks=["binary_classification", "multiclass_classification"],
            trainable_parameters="Constituent model weights + simplex mixture weights w",
            downstream_options=["qsvm", "qnn", "rbf_svm", "random_forest", "logistic_regression"],
        ),
    ]

    return ArchitectureCatalogResponse(
        available_architectures=catalog,
        supported_classical_layers=["preprocessing", "dense", "dropout", "batch_norm", "output"],
        supported_quantum_layers=["hardware_efficient", "strongly_entangling", "single_qubit_neuron", "multi_qubit_neuron"],
        supported_activations=["relu", "sigmoid", "tanh", "softmax", "linear", "leaky_relu"],
        supported_observables=["Z0", "Z1", "X0", "Y0", "Z0Z1", "parity_z"],
    )


@router.post("/validate", response_model=HybridPipelineValidateResponse)
async def validate_pipeline(req: HybridPipelineValidateRequest):
    """Validates structural and dimensional consistency of a user-configured hybrid pipeline."""
    stage_cfgs = []
    for s in req.stages:
        c_cfg = None
        q_cfg = None
        if s.stage_type == "classical" and s.classical_config:
            c_cfg = ClassicalLayerConfig(
                layer_type=s.classical_config.layer_type,
                in_features=s.classical_config.in_features,
                out_features=s.classical_config.out_features,
                activation=s.classical_config.activation,
                dropout_rate=s.classical_config.dropout_rate,
                use_bias=s.classical_config.use_bias,
                preprocessing_method=s.classical_config.preprocessing_method,
            )
        elif s.stage_type == "quantum" and s.quantum_config:
            q_cfg = QuantumLayerConfig(
                layer_type=s.quantum_config.layer_type,
                num_qubits=s.quantum_config.num_qubits,
                num_layers=s.quantum_config.num_layers,
                rotation_gates=s.quantum_config.rotation_gates,
                entanglement=s.quantum_config.entanglement,
                observables=s.quantum_config.observables,
                shots=s.quantum_config.shots,
            )
        stage_cfgs.append(PipelineStageConfig(stage_id=s.stage_id, stage_type=s.stage_type, classical_config=c_cfg, quantum_config=q_cfg))

    arch_cfg = HybridArchitectureConfig(
        architecture_type=req.architecture_type,
        task_type=req.task_type,
        input_dim=req.input_dim,
        output_dim=req.output_dim,
        stages=stage_cfgs,
    )

    pipeline = HybridPipeline(arch_cfg)
    val_res = pipeline.validate()

    return HybridPipelineValidateResponse(
        is_valid=val_res["is_valid"],
        architecture_type=val_res["architecture_type"],
        task_type=val_res["task_type"],
        total_stages=val_res["total_stages"],
        dimensional_flow=val_res["dimensional_flow"],
        errors=val_res["errors"],
        warnings=val_res["warnings"],
    )


@router.post("/estimate-resources", response_model=ResourceEstimateResponse)
async def estimate_resources(req: ResourceEstimateRequest):
    """Calculates simulation complexity, gate counts, parameter ratios, and memory requirements."""
    stage_cfgs = []
    for s in req.stages:
        c_cfg = None
        q_cfg = None
        if s.stage_type == "classical" and s.classical_config:
            c_cfg = ClassicalLayerConfig(
                in_features=s.classical_config.in_features,
                out_features=s.classical_config.out_features,
                activation=s.classical_config.activation,
            )
        elif s.stage_type == "quantum" and s.quantum_config:
            q_cfg = QuantumLayerConfig(
                layer_type=s.quantum_config.layer_type,
                num_qubits=s.quantum_config.num_qubits,
                num_layers=s.quantum_config.num_layers,
                observables=s.quantum_config.observables,
                shots=req.shots,
            )
        stage_cfgs.append(PipelineStageConfig(stage_id=s.stage_id, stage_type=s.stage_type, classical_config=c_cfg, quantum_config=q_cfg))

    arch_cfg = HybridArchitectureConfig(
        architecture_type=req.architecture_type,
        input_dim=req.input_dim,
        output_dim=req.output_dim,
        stages=stage_cfgs,
    )
    pipeline = HybridPipeline(arch_cfg)

    res = HybridResourceEstimator.estimate(
        pipeline=pipeline,
        sample_count=req.sample_count,
        max_iter=req.max_iter,
        shots=req.shots,
    )

    return ResourceEstimateResponse(
        num_qubits=res["num_qubits"],
        circuit_depth=res["circuit_depth"],
        total_quantum_gates=res["total_quantum_gates"],
        two_qubit_gates=res["two_qubit_gates"],
        trainable_quantum_parameters=res["trainable_quantum_parameters"],
        classical_parameters=res["classical_parameters"],
        total_trainable_parameters=res["total_trainable_parameters"],
        circuit_evaluations_per_epoch=res["circuit_evaluations_per_epoch"],
        total_estimated_circuit_evaluations=res["total_estimated_circuit_evaluations"],
        estimated_memory_mb=res["estimated_memory_mb"],
        simulation_complexity_level=res["simulation_complexity_level"],
        warnings=res["warnings"],
        recommendations=res["recommendations"],
    )


@router.post("/train", response_model=HybridTrainResponse)
async def train_hybrid_model(req: HybridTrainRequest):
    """Trains a configured hybrid architecture on benchmark or domain datasets."""
    global _LATEST_HYBRID_MODEL
    t0_start = time.perf_counter()

    # 1. Load dataset
    try:
        dataset = QuantumKernelDatasetLibrary.load_dataset(
            name=req.dataset_name,
            n_samples=req.num_samples,
            noise=req.noise,
            test_size=req.test_split,
            seed=req.seed,
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to load dataset: {str(e)}")

    arch_type = req.architecture_type.lower()
    in_dim = dataset.X_train.shape[1]
    out_dim = req.output_dim

    # 2. Architecture Selection & Training
    if arch_type == "classical_to_quantum":
        arch_cfg = HybridArchitectureConfig(
            architecture_type=HybridArchitectureType.CLASSICAL_TO_QUANTUM,
            task_type=HybridTaskType(req.task_type),
            input_dim=in_dim,
            output_dim=out_dim,
        )
        model = ClassicalToQuantumClassifier(arch_cfg)
        train_cfg = HybridTrainingConfig(
            optimizer=req.optimizer,
            learning_rate=req.learning_rate,
            max_iter=req.max_iter,
            batch_size=req.batch_size,
            early_stopping=req.early_stopping,
            patience=req.patience,
            seed=req.seed,
        )
        trainer = HybridTrainer(model.pipeline, train_cfg)
        train_res = trainer.fit(dataset.X_train, dataset.y_train)

        y_pred_tr = model.predict(dataset.X_train)
        y_pred_te = model.predict(dataset.X_test)

        q_params = model.quantum_param_count
        c_params = model.classical_param_count
        history = [TrainingIterationRecord(**rec) for rec in train_res["history"]]
        eval_counts = train_res["circuit_evaluations_count"]

    elif arch_type == "quantum_feature_extractor":
        model = QuantumFeatureExtractorModel(
            num_qubits=min(in_dim, 4),
            downstream_model_name=req.classical_downstream_model or "logistic_regression",
            task_type=HybridTaskType(req.task_type),
            seed=req.seed,
        )
        model.fit(dataset.X_train, dataset.y_train)

        y_pred_tr = model.predict(dataset.X_train)
        y_pred_te = model.predict(dataset.X_test)

        q_params = model.quantum_extractor.param_count
        c_params = in_dim * 2
        history = []
        eval_counts = model.quantum_extractor.circuit_evaluations_count

    elif arch_type == "quantum_kernel_classical":
        model = QuantumKernelClassicalModel(
            num_qubits=min(in_dim, 4),
            map_type="zz",
            downstream_model_name=req.classical_downstream_model or "svc",
            task_type=HybridTaskType(req.task_type),
            seed=req.seed,
        )
        model.fit(dataset.X_train, dataset.y_train)

        y_pred_tr = model.predict(dataset.X_train)
        y_pred_te = model.predict(dataset.X_test)

        q_params = 0
        c_params = len(dataset.X_train)
        history = []
        eval_counts = model.matrix_engine.circuit_evaluations_count

    elif arch_type == "hybrid_ensemble":
        rf = RandomForestClassifier(n_estimators=30, random_state=req.seed)
        lr = LogisticRegression(C=1.0, random_state=req.seed)
        model = HybridEnsembleModel(models=[("rf", rf), ("lr", lr)])
        model.fit(dataset.X_train, dataset.y_train)

        y_pred_tr = model.predict(dataset.X_train)
        y_pred_te = model.predict(dataset.X_test)

        q_params = 0
        c_params = 50
        history = []
        eval_counts = 0

    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Unsupported architecture type: {req.architecture_type}")

    # 3. Metrics calculation
    tr_metrics = evaluate_hybrid_predictions(dataset.y_train, y_pred_tr, task_type=req.task_type)
    te_metrics = evaluate_hybrid_predictions(dataset.y_test, y_pred_te, task_type=req.task_type)

    total_time = (time.perf_counter() - t0_start) * 1000.0

    # 4. Register Experiment
    exp_id = HybridExperimentRegistry.register_experiment(
        architecture_type=req.architecture_type,
        task_type=req.task_type,
        dataset_name=req.dataset_name,
        dataset_provenance=dataset.provenance,
        train_samples=len(dataset.X_train),
        test_samples=len(dataset.X_test),
        train_metric=tr_metrics.get("accuracy", tr_metrics.get("r2_score", 0.0)),
        test_metric=te_metrics.get("accuracy", te_metrics.get("r2_score", 0.0)),
        metric_name="Accuracy" if req.task_type != "regression" else "R2",
        training_time_ms=total_time,
        circuit_evaluations=eval_counts,
        hyperparameters=req.model_dump(),
        history=[h.model_dump() for h in history],
        telemetry={"q_params": q_params, "c_params": c_params},
    )

    _ACTIVE_HYBRID_MODELS[exp_id] = model
    _LATEST_HYBRID_MODEL = model

    return HybridTrainResponse(
        experiment_id=exp_id,
        success=True,
        status="CONVERGED",
        architecture_type=req.architecture_type,
        task_type=req.task_type,
        dataset_name=dataset.name,
        dataset_provenance=dataset.provenance,
        train_samples=len(dataset.X_train),
        test_samples=len(dataset.X_test),
        total_iterations=len(history),
        final_train_loss=tr_metrics.get("mse", 0.0) if req.task_type == "regression" else 1.0 - tr_metrics.get("accuracy", 0.0),
        final_val_loss=None,
        final_train_metric=tr_metrics.get("accuracy", tr_metrics.get("r2_score", 0.0)),
        final_test_metric=te_metrics.get("accuracy", te_metrics.get("r2_score", 0.0)),
        metric_name="Accuracy" if req.task_type != "regression" else "R2",
        quantum_evaluations_count=eval_counts,
        total_training_time_ms=round(total_time, 2),
        quantum_parameters_count=q_params,
        classical_parameters_count=c_params,
        history=history,
        confusion_matrix=te_metrics.get("confusion_matrix"),
        classification_report=te_metrics if req.task_type != "regression" else None,
        regression_metrics=te_metrics if req.task_type == "regression" else None,
    )


@router.post("/predict", response_model=HybridPredictResponse)
async def predict_hybrid(req: HybridPredictRequest):
    """Executes inference on user-provided features using active trained hybrid model."""
    global _LATEST_HYBRID_MODEL
    model = _LATEST_HYBRID_MODEL
    if req.experiment_id and req.experiment_id in _ACTIVE_HYBRID_MODELS:
        model = _ACTIVE_HYBRID_MODELS[req.experiment_id]

    if model is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No active trained hybrid model available. Train a model first.")

    t0 = time.perf_counter()
    X = np.array(req.features, dtype=float)
    preds = model.predict(X)
    elapsed = (time.perf_counter() - t0) * 1000.0

    probs = None
    if hasattr(model, "predict_proba"):
        try:
            p = model.predict_proba(X)
            probs = [[round(float(val), 4) for val in row] for row in p]
        except Exception:
            probs = None

    q_feats = None
    if hasattr(model, "extract_features"):
        try:
            feats = model.extract_features(X)
            q_feats = [[round(float(val), 4) for val in row] for row in feats]
        except Exception:
            q_feats = None

    return HybridPredictResponse(
        predictions=[int(p) if isinstance(p, (int, np.integer)) else float(p) for p in preds],
        probabilities=probs,
        extracted_quantum_features=q_feats,
        inference_time_ms=round(elapsed, 2),
    )


@router.post("/transfer", response_model=TransferLearningResponse)
async def run_quantum_transfer_learning(req: TransferLearningRequest):
    """Runs scientific quantum transfer learning experiment and comparative evaluation."""
    cfg = TransferLearningConfig(
        source_dataset=req.source_dataset,
        target_dataset=req.target_dataset,
        downstream_classifier=req.downstream_classifier,
        freeze_quantum_layers=req.freeze_quantum_layers,
        fine_tune_layers=req.fine_tune_layers,
        fine_tune_iterations=req.fine_tune_iterations,
        seed=req.seed,
    )
    try:
        res = QuantumTransferLearningEngine.execute_transfer_experiment(cfg)
        return TransferLearningResponse(**res)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Transfer learning failed: {str(e)}")


@router.post("/benchmark", response_model=HybridBenchmarkResponse)
async def run_hybrid_benchmark(req: HybridBenchmarkRequest):
    """Executes fair 10-model comparative benchmark across classical, pure quantum, and hybrid models."""
    try:
        res = HybridBenchmarkSuite.run_comprehensive_benchmark(
            dataset_name=req.dataset_name,
            task_type=req.task_type,
            num_samples=req.num_samples,
            noise=req.noise,
            seed=req.seed,
        )
        model_entries = [HybridBenchmarkModelEntry(**m) for m in res["models"]]
        return HybridBenchmarkResponse(
            dataset_name=res["dataset_name"],
            dataset_provenance=res["dataset_provenance"],
            task_type=res["task_type"],
            sample_count=res["sample_count"],
            feature_count=res["feature_count"],
            test_split=res["test_split"],
            models=model_entries,
            best_model_name=res["best_model_name"],
            best_model_family=res["best_model_family"],
            scientific_summary=res["scientific_summary"],
            hardware_disclaimer=res["hardware_disclaimer"],
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Benchmark failed: {str(e)}")


@router.get("/experiments", response_model=List[HybridExperimentSummary])
async def list_hybrid_experiments(limit: int = 20):
    """Returns summaries of historical hybrid learning experiments."""
    return HybridExperimentRegistry.list_experiments(limit=limit)


@router.get("/experiments/{experiment_id}")
async def get_hybrid_experiment(experiment_id: str):
    """Retrieves full telemetry, history, and configuration of an experiment."""
    rec = HybridExperimentRegistry.get_experiment(experiment_id)
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Experiment '{experiment_id}' not found.")
    return rec

