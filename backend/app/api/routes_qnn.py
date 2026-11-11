"""
routes_qnn.py - FastAPI Router for Quantum Neural Network (QNN) Engine.

Endpoints:
  GET  /api/qml/qnn/health
  GET  /api/qml/qnn/architectures
  GET  /api/qml/qnn/observables
  POST /api/qml/qnn/circuit/build
  POST /api/qml/qnn/model/train
  POST /api/qml/qnn/model/predict
  POST /api/qml/qnn/benchmark/run
  GET  /api/qml/qnn/experiments
  GET  /api/qml/qnn/experiments/{experiment_id}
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

from backend.app.engines.qml.qnn import (
    QNNTaskType,
    QuantumLayerType,
    QuantumLayerConfig,
    MeasurementConfig,
    HybridArchitectureConfig,
    TrainingConfig,
    QNNConfig,
    HybridQNNNetwork,
    QNNTrainer,
    QNNDatasetLibrary,
    QNNBenchmarkSuite,
    QNNExperimentRegistry,
    evaluate_qnn_predictions,
)
from backend.app.engines.qml.qnn.schemas import (
    QNNHealthResponse,
    ArchitectureListResponse,
    LayerItemSchema,
    ObservableListResponse,
    ObservableItemSchema,
    QNNCircuitBuildRequest,
    QNNCircuitBuildResponse,
    QNNTrainRequest,
    QNNTrainResponse,
    QNNPredictRequest,
    QNNPredictResponse,
    QNNBenchmarkRequest,
    QNNBenchmarkResponse,
    TrainingIterationRecord,
    BenchmarkModelEntrySchema,
)

router = APIRouter(prefix="/api/qml/qnn", tags=["Quantum Machine Learning - QNN"])


@router.get("/health", response_model=QNNHealthResponse)
async def get_qnn_health():
    """Returns software versions, supported architectures, and hardware disclaimers."""
    return QNNHealthResponse(
        status="OPERATIONAL",
        qiskit_version=qiskit.__version__,
        qiskit_aer_version=qiskit_aer.__version__,
        scipy_version=scipy.__version__,
        sklearn_version=sklearn.__version__,
        supported_tasks=[
            "binary_classification",
            "multiclass_classification",
            "regression",
        ],
        supported_layer_types=[
            "hardware_efficient",
            "strongly_entangling",
            "single_qubit_neuron",
            "multi_qubit_neuron",
        ],
        supported_optimizers=["Adam", "COBYLA", "L-BFGS-B"],
        supported_observables=["Z0", "Z1", "X0", "X1", "Y0", "Z0Z1", "Z0X1", "parity_z"],
        supported_datasets=[
            "moons",
            "circles",
            "multiclass_blobs",
            "nonlinear_sine",
            "pune_land_suitability",
            "infrastructure_risk_multiclass",
            "commercial_property_valuation",
        ],
        simulation_backend=f"Qiskit Aer {qiskit_aer.__version__} Classical CPU Simulator",
        hardware_disclaimer=(
            "QNN training and inference are executed locally using classical CPU simulation via Qiskit Aer. "
            "No physical quantum processing unit (QPU) was accessed, and no quantum advantage is claimed."
        ),
    )


@router.get("/architectures", response_model=ArchitectureListResponse)
async def list_qnn_architectures():
    """Lists supported quantum neural layers and hybrid network configurations."""
    layers = [
        LayerItemSchema(
            layer_type="hardware_efficient",
            description="Alternating single-qubit rotations (Ry, Rz) and non-local CNOT entanglers.",
            trainable_parameters_per_layer="(L + 1) * N * len(rotations)",
            entanglement_supported=["linear", "circular", "full"],
            default_rotations=["ry", "rz"],
            hardware_efficiency_score=0.95,
        ),
        LayerItemSchema(
            layer_type="strongly_entangling",
            description="Universal 3-Euler rotations (Rz-Ry-Rz) on each qubit with range-shifted circular CNOTs.",
            trainable_parameters_per_layer="3 * N * L",
            entanglement_supported=["shifted"],
            default_rotations=["rz", "ry", "rz"],
            hardware_efficiency_score=0.88,
        ),
        LayerItemSchema(
            layer_type="single_qubit_neuron",
            description="Parallel stack of autonomous single-qubit quantum neurons with SU(2) Euler rotations.",
            trainable_parameters_per_layer="3 * N",
            entanglement_supported=["none"],
            default_rotations=["rz", "ry", "rz"],
            hardware_efficiency_score=0.98,
        ),
        LayerItemSchema(
            layer_type="multi_qubit_neuron",
            description="Multi-qubit quantum neuron bank with direct readout coupling into target channels.",
            trainable_parameters_per_layer="N",
            entanglement_supported=["circular", "linear"],
            default_rotations=["ry"],
            hardware_efficiency_score=0.90,
        ),
    ]
    return ArchitectureListResponse(
        available_layers=layers,
        supported_tasks=["binary_classification", "multiclass_classification", "regression"],
        supported_activations=["sigmoid", "softmax", "linear", "relu", "tanh"],
        max_qubits_interactive=6,
        hard_qubit_limit=8,
    )


@router.get("/observables", response_model=ObservableListResponse)
async def list_qnn_observables():
    """Returns available Pauli observables and measurement configurations."""
    single_q = [
        ObservableItemSchema(
            name="Z0",
            formula="I^(n-1) ⊗ Z",
            eigenvalues=[1.0, -1.0],
            description="Pauli-Z measurement on Qubit 0 (computational basis diagonal).",
        ),
        ObservableItemSchema(
            name="Z1",
            formula="I^(n-2) ⊗ Z ⊗ I",
            eigenvalues=[1.0, -1.0],
            description="Pauli-Z measurement on Qubit 1.",
        ),
        ObservableItemSchema(
            name="X0",
            formula="I^(n-1) ⊗ X",
            eigenvalues=[1.0, -1.0],
            description="Pauli-X measurement on Qubit 0 (Hadamard rotated eigenbasis).",
        ),
        ObservableItemSchema(
            name="Y0",
            formula="I^(n-1) ⊗ Y",
            eigenvalues=[1.0, -1.0],
            description="Pauli-Y measurement on Qubit 0 (Sdg + Hadamard rotated eigenbasis).",
        ),
    ]
    multi_q = [
        ObservableItemSchema(
            name="Z0Z1",
            formula="I^(n-2) ⊗ Z ⊗ Z",
            eigenvalues=[1.0, -1.0],
            description="Two-qubit joint Pauli-Z parity observable.",
        ),
        ObservableItemSchema(
            name="Z0X1",
            formula="I^(n-2) ⊗ X ⊗ Z",
            eigenvalues=[1.0, -1.0],
            description="Two-qubit mixed Pauli ZX observable.",
        ),
        ObservableItemSchema(
            name="parity_z",
            formula="Z^⊗n",
            eigenvalues=[1.0, -1.0],
            description="Full-register parity observable across all active qubits.",
        ),
    ]
    return ObservableListResponse(
        single_qubit_observables=single_q,
        multi_qubit_strings=multi_q,
        measurement_modes=["exact_statevector", "finite_shots_aer"],
    )


@router.post("/circuit/build", response_model=QNNCircuitBuildResponse)
async def build_qnn_circuit(req: QNNCircuitBuildRequest):
    """Builds and compiles parameterized QNN circuit with structural metrics."""
    if req.num_qubits > 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="num_qubits exceeds hard limit of 8 for CPU simulation.",
        )

    layer_configs = [
        QuantumLayerConfig(
            layer_type=spec.layer_type,
            num_qubits=req.num_qubits,
            num_layers=spec.num_layers,
            rotation_gates=spec.rotation_gates,
            entanglement=spec.entanglement,
        )
        for spec in req.quantum_layers
    ]

    arch_cfg = HybridArchitectureConfig(
        num_qubits=req.num_qubits,
        input_dim=req.input_dim,
        encoding_type=req.encoding_type,
        quantum_layers=layer_configs,
        observables=req.observables,
    )
    net = HybridQNNNetwork(arch_cfg)

    sample_x = np.array(req.sample_input) if req.sample_input else np.zeros(req.num_qubits)
    bound_qc = net.build_sample_circuit(sample_x)

    # Count gates
    ops = bound_qc.count_ops()
    two_qubit_ops = sum(count for op, count in ops.items() if op in ("cx", "cz", "swap", "crx", "cry", "crz"))

    classical_param_count = net.W_post.size + net.b_post.size

    return QNNCircuitBuildResponse(
        num_qubits=req.num_qubits,
        circuit_depth=bound_qc.depth(),
        gate_count=sum(ops.values()),
        two_qubit_gates=two_qubit_ops,
        trainable_quantum_parameters=net.quantum_param_count,
        classical_parameters=classical_param_count,
        total_trainable_parameters=net.total_param_count,
        observables=req.observables,
        circuit_text_diagram=str(bound_qc.draw(output="text")),
        qasm_preview=bound_qc.qasm()[:1500] if hasattr(bound_qc, "qasm") else None,
    )


@router.post("/model/train", response_model=QNNTrainResponse)
async def train_qnn_model(req: QNNTrainRequest):
    """Trains a Hybrid QNN model on specified synthetic or domain dataset."""
    if req.num_qubits > 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="num_qubits exceeds CPU simulation hard limit of 8.",
        )

    # 1. Load dataset
    try:
        ds = QNNDatasetLibrary.load_dataset(
            name=req.dataset_name,
            n_samples=req.num_samples,
            noise=req.noise,
            test_size=req.test_split,
            seed=req.seed,
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    # Match task type
    task_type = ds.task_type
    num_classes = ds.num_classes

    # 2. Build model architecture
    layer_cfg = QuantumLayerConfig(
        layer_type=req.quantum_layer_type,
        num_qubits=req.num_qubits,
        num_layers=req.num_layers,
        rotation_gates=req.rotation_gates,
        entanglement=req.entanglement,
        seed=req.seed,
    )

    arch_cfg = HybridArchitectureConfig(
        task_type=task_type,
        input_dim=ds.num_features,
        num_qubits=req.num_qubits,
        quantum_layers=[layer_cfg],
        observables=req.observables,
        shots=req.shots,
        num_classes=num_classes,
        seed=req.seed,
    )

    train_cfg = TrainingConfig(
        optimizer=req.optimizer,
        max_iter=req.max_iter,
        learning_rate=req.learning_rate,
        batch_size=req.batch_size,
        early_stopping=req.early_stopping,
        patience=req.patience,
        gradient_method=req.gradient_method,
        seed=req.seed,
    )

    net = HybridQNNNetwork(arch_cfg)
    trainer = QNNTrainer(net, train_cfg)

    # 3. Fit
    res = trainer.fit(ds.X_train, ds.y_train, X_val=ds.X_test, y_val=ds.y_test)

    # 4. Evaluate test metrics
    y_pred_te = net.predict(ds.X_test)
    y_proba_te = net.predict_proba(ds.X_test) if task_type != "regression" else None
    eval_metrics = evaluate_qnn_predictions(task_type, ds.y_test, y_pred_te, y_proba_te)

    # 5. Register experiment
    exp_id = QNNExperimentRegistry.register_experiment(
        task_type=task_type,
        dataset_name=ds.name,
        dataset_provenance=ds.provenance,
        architecture=arch_cfg.to_dict(),
        training_config=train_cfg.to_dict(),
        training_result={
            "iterations": res.iterations,
            "final_train_loss": res.final_train_loss,
            "final_val_loss": res.final_val_loss,
            "training_time_ms": res.total_training_time_ms,
            "quantum_evaluations": res.quantum_evaluations,
        },
        metrics=eval_metrics,
    )

    history_records = [
        TrainingIterationRecord(
            iteration=h["iteration"],
            train_loss=h["train_loss"],
            val_loss=h["val_loss"],
            train_metric=h["train_metric"],
            val_metric=h["val_metric"],
            elapsed_ms=h["elapsed_ms"],
        )
        for h in res.history
    ]

    return QNNTrainResponse(
        experiment_id=exp_id,
        success=res.success,
        status=res.status,
        task_type=task_type,
        dataset_name=ds.name,
        dataset_provenance=ds.provenance,
        total_iterations=res.iterations,
        final_train_loss=res.final_train_loss,
        final_val_loss=res.final_val_loss,
        final_train_metric=res.final_train_metric,
        final_val_metric=res.final_val_metric,
        metric_name=res.metric_name,
        quantum_evaluations=res.quantum_evaluations,
        total_training_time_ms=res.total_training_time_ms,
        best_weights=[float(w) for w in res.best_weights],
        history=history_records,
        metrics_summary=eval_metrics,
        confusion_matrix=eval_metrics.get("confusion_matrix"),
    )


@router.post("/model/predict", response_model=QNNPredictResponse)
async def predict_qnn(req: QNNPredictRequest):
    """Executes forward inference on feature vectors."""
    t0 = time.perf_counter()
    X = np.array(req.features, dtype=float)
    if len(X) == 0:
        raise HTTPException(status_code=400, detail="Empty feature batch.")

    input_dim = X.shape[1]
    layer_cfg = QuantumLayerConfig(
        layer_type=req.quantum_layer_type,
        num_qubits=req.num_qubits,
        num_layers=req.num_layers,
    )
    arch_cfg = HybridArchitectureConfig(
        task_type=req.task_type,
        input_dim=input_dim,
        num_qubits=req.num_qubits,
        quantum_layers=[layer_cfg],
        observables=req.observables,
        shots=req.shots,
    )
    net = HybridQNNNetwork(arch_cfg)
    if req.weights and len(req.weights) == net.total_param_count:
        net.set_flat_parameters(np.array(req.weights))

    preds = net.predict(X).tolist()
    proba = None
    if req.task_type != "regression":
        proba = net.predict_proba(X).tolist()

    # Collect expectation values
    exp_vals = []
    for i in range(len(X)):
        bound_qc = net.build_sample_circuit(X[i])
        z = net.measurement_engine.evaluate_circuit(bound_qc, shots_override=req.shots)
        exp_vals.append([float(val) for val in z])

    inf_ms = (time.perf_counter() - t0) * 1000.0

    return QNNPredictResponse(
        predictions=preds,
        probabilities=proba,
        expectation_values=exp_vals,
        inference_time_ms=round(inf_ms, 2),
    )


@router.post("/benchmark/run", response_model=QNNBenchmarkResponse)
async def run_qnn_benchmark(req: QNNBenchmarkRequest):
    """Executes fair comparative benchmark comparing QNN with classical ML baselines."""
    try:
        ds = QNNDatasetLibrary.load_dataset(
            name=req.dataset_name,
            n_samples=req.num_samples,
            noise=req.noise,
            seed=req.seed,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    layer_cfg = QuantumLayerConfig(
        layer_type=req.quantum_layer_type,
        num_qubits=req.num_qubits,
        num_layers=req.num_layers,
        seed=req.seed,
    )
    arch_cfg = HybridArchitectureConfig(
        task_type=ds.task_type,
        input_dim=ds.num_features,
        num_qubits=req.num_qubits,
        quantum_layers=[layer_cfg],
        observables=req.observables,
        num_classes=ds.num_classes,
        seed=req.seed,
    )
    train_cfg = TrainingConfig(
        optimizer="Adam",
        max_iter=req.qnn_max_iter,
        seed=req.seed,
    )

    net = HybridQNNNetwork(arch_cfg)
    trainer = QNNTrainer(net, train_cfg)

    benchmark_res = QNNBenchmarkSuite.run_benchmark(
        qnn_network=net,
        dataset=ds,
        qnn_trainer=trainer,
        seed=req.seed,
    )

    model_entries = [
        BenchmarkModelEntrySchema(
            model_name=m["model_name"],
            model_family=m["model_family"],
            primary_metric=m["primary_metric"],
            primary_metric_name=m["primary_metric_name"],
            loss=m["loss"],
            additional_metrics=m["additional_metrics"],
            training_time_ms=m["training_time_ms"],
            inference_time_ms=m["inference_time_ms"],
        )
        for m in benchmark_res["models"]
    ]

    return QNNBenchmarkResponse(
        task_type=benchmark_res["task_type"],
        dataset_name=benchmark_res["dataset_name"],
        dataset_provenance=benchmark_res["dataset_provenance"],
        sample_count=benchmark_res["sample_count"],
        feature_count=benchmark_res["feature_count"],
        test_split=benchmark_res["test_split"],
        models=model_entries,
        comparison_summary=benchmark_res["comparison_summary"],
        hardware_disclaimer=benchmark_res["hardware_disclaimer"],
    )


@router.get("/experiments")
async def list_qnn_experiments(limit: int = 20):
    """Lists past QNN training and benchmark experiment runs."""
    return {"experiments": QNNExperimentRegistry.list_experiments(limit=limit)}


@router.get("/experiments/{experiment_id}")
async def get_qnn_experiment(experiment_id: str):
    """Retrieves full record of a single experiment by ID."""
    rec = QNNExperimentRegistry.get_experiment(experiment_id)
    if rec is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Experiment '{experiment_id}' not found.",
        )
    return rec

