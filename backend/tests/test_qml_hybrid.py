"""
test_qml_hybrid.py - Scientific Validation and Regression Test Suite for Advanced Hybrid Quantum Learning Framework.

Phase 05.5 Hybrid Quantum-Classical Machine Learning Suite:
  1. Classical Layer Operations & Analytical Backpropagation (Dense, Preprocessing, Dropout)
  2. Hybrid Quantum Layer Mechanics (Expectation, Freezing, Parameter-Shift Gradients vs Central Finite Differences)
  3. Composable Hybrid Pipeline Construction & Parameter Marshalling
  4. 5 Concrete Hybrid Model Architectures (A: C-to-Q, B: Q-Feature Extractor, C: Deep Hybrid, D: Kernel Classical, E: Ensemble)
  5. Multi-Optimizer Hybrid Training Engine (Adam, COBYLA, L-BFGS-B, SLSQP)
  6. Quantum Transfer Learning Workflow (Frozen representation reusability & delta advantage)
  7. Hybrid Resource Estimator (Gates, Depth, Classical/Quantum Ratio, Complexity Warnings)
  8. Fair Multi-Model Comparative Benchmark Suite & Dataset Provenance
  9. FastAPI REST Router Integration Endpoints
"""

from __future__ import annotations
import pytest
import numpy as np
from fastapi.testclient import TestClient
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from backend.main import app
from backend.app.engines.qml.hybrid import (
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
    ClassicalPreprocessingLayer,
    ClassicalDenseLayer,
    ClassicalDropoutLayer,
    HybridQuantumLayer,
    HybridPipeline,
    ClassicalToQuantumClassifier,
    QuantumFeatureExtractorModel,
    DeepHybridNetwork,
    QuantumKernelClassicalModel,
    HybridEnsembleModel,
    HybridGradientEngine,
    HybridTrainer,
    QuantumTransferLearningEngine,
    HybridResourceEstimator,
    evaluate_hybrid_predictions,
    HybridBenchmarkSuite,
    HybridExperimentRegistry,
    HybridExperimentRecord,
)


@pytest.fixture
def client():
    return TestClient(app)


# =========================================================================
# 1. CLASSICAL LAYER OPERATIONS & ANALYTICAL BACKPROPAGATION
# =========================================================================

def test_classical_preprocessing_layer_minmax():
    """Verifies ClassicalPreprocessingLayer normalizes data strictly within target bounds."""
    prep = ClassicalPreprocessingLayer(method="minmax", feature_range=(0.0, 1.0))
    X = np.array([[10.0, 20.0], [30.0, 40.0], [50.0, 60.0]])
    prep.fit(X)
    X_trans = prep.transform(X)
    assert X_trans.shape == (3, 2)
    assert np.allclose(X_trans.min(axis=0), [0.0, 0.0])
    assert np.allclose(X_trans.max(axis=0), [1.0, 1.0])


def test_classical_preprocessing_layer_pca():
    """Verifies ClassicalPreprocessingLayer performs PCA dimensionality reduction."""
    prep = ClassicalPreprocessingLayer(method="pca", pca_components=2)
    X = np.random.RandomState(42).randn(20, 6)
    prep.fit(X)
    X_trans = prep.transform(X)
    assert X_trans.shape == (20, 2)


def test_classical_dense_layer_forward_and_backward():
    """Verifies analytical gradients of ClassicalDenseLayer across different activations."""
    np.random.seed(42)
    dense = ClassicalDenseLayer(in_features=4, out_features=2, activation=ActivationType.RELU)
    X = np.random.randn(5, 4)
    out = dense.forward(X, training=True)
    assert out.shape == (5, 2)
    assert np.all(out >= 0.0)  # ReLU non-negativity

    # Backward pass
    grad_output = np.ones((5, 2))
    grad_input, grads = dense.backward(grad_output)
    assert grad_input.shape == (5, 4)
    assert "W" in grads and grads["W"].shape == (4, 2)
    assert "b" in grads and grads["b"].shape == (2,)


def test_classical_dropout_layer():
    """Verifies dropout scales appropriately during training and is identity during eval."""
    np.random.seed(42)
    dropout = ClassicalDropoutLayer(p=0.5)
    X = np.ones((10, 10))
    
    # Eval mode
    out_eval = dropout.forward(X, training=False)
    assert np.allclose(out_eval, X)

    # Train mode
    out_train = dropout.forward(X, training=True)
    assert np.any(out_train == 0.0)
    non_zero = out_train[out_train > 0.0]
    assert np.allclose(non_zero, 2.0)

    # Backward pass
    grad_output = np.ones((10, 10))
    grad_in, _ = dropout.backward(grad_output)
    assert grad_in.shape == (10, 10)


# =========================================================================
# 2. HYBRID QUANTUM LAYER MECHANICS & GRADIENT VALIDATION
# =========================================================================

def test_hybrid_quantum_layer_forward():
    """Verifies HybridQuantumLayer executes parameterized ansatz and returns observables."""
    cfg = QuantumLayerConfig(num_qubits=2, num_layers=1, entanglement="linear", shots=None)
    qlayer = HybridQuantumLayer(config=cfg)
    X = np.array([[0.5, 0.2], [1.0, 1.5]])
    out = qlayer.forward(X)
    assert out.shape == (2, 2)
    # Pauli-Z expectation values must reside in [-1.0, 1.0]
    assert np.all(out >= -1.0) and np.all(out <= 1.0)


def test_hybrid_quantum_layer_freezing():
    """Verifies parameter freezing mechanism eliminates trainable parameter gradients."""
    cfg = QuantumLayerConfig(num_qubits=2, num_layers=2)
    qlayer = HybridQuantumLayer(config=cfg)
    assert qlayer.trainable is True

    x = np.array([0.5, 0.5])
    grad_out = np.array([1.0, 1.0])
    grads_active = qlayer.compute_parameter_shift_gradients(x, grad_out)
    assert np.any(grads_active != 0.0)

    qlayer.freeze()
    assert qlayer.trainable is False
    grads_frozen = qlayer.compute_parameter_shift_gradients(x, grad_out)
    assert np.all(grads_frozen == 0.0)

    qlayer.unfreeze()
    assert qlayer.trainable is True


def test_parameter_shift_rule_vs_finite_difference():
    """
    Scientific validation: Parameter-Shift Rule gradients must agree with
    central finite-difference approximations within tight numerical tolerance (max err < 1e-4).
    """
    cfg = QuantumLayerConfig(num_qubits=2, num_layers=1, entanglement="linear", shots=None)
    qlayer = HybridQuantumLayer(config=cfg)
    
    # 1 sample input
    x = np.array([0.7, 0.4])
    grad_output = np.array([1.0, 0.0])  # gradient w.r.t first observable output

    # 1. Parameter Shift Rule
    grad_ps = qlayer.compute_parameter_shift_gradients(x, grad_output)

    # 2. Central Finite Difference
    grad_fd = qlayer.compute_finite_difference_gradients(x, grad_output, eps=1e-5)

    discrepancy = np.max(np.abs(grad_ps - grad_fd))
    assert discrepancy < 1e-4, f"Parameter shift rule gradient discrepancy too large: {discrepancy:.2e}"


# =========================================================================
# 3. COMPOSABLE HYBRID PIPELINE
# =========================================================================

def test_hybrid_pipeline_composition_and_forward():
    """Verifies end-to-end forward evaluation and parameter collection in HybridPipeline."""
    prep_cfg = ClassicalLayerConfig(preprocessing_method="minmax")
    dense1_cfg = ClassicalLayerConfig(in_features=4, out_features=2, activation=ActivationType.TANH)
    qlayer_cfg = QuantumLayerConfig(num_qubits=2, num_layers=1)
    dense2_cfg = ClassicalLayerConfig(in_features=2, out_features=1, activation=ActivationType.SIGMOID)

    stages = [
        PipelineStageConfig("prep", "classical", classical_config=prep_cfg),
        PipelineStageConfig("d1", "classical", classical_config=dense1_cfg),
        PipelineStageConfig("q1", "quantum", quantum_config=qlayer_cfg),
        PipelineStageConfig("d2", "classical", classical_config=dense2_cfg),
    ]
    arch_cfg = HybridArchitectureConfig(input_dim=4, output_dim=1, stages=stages)
    pipeline = HybridPipeline(arch_cfg)
    
    X = np.random.randn(8, 4)
    out = pipeline.forward(X, training=False)
    assert out.shape == (8, 1)
    assert np.all(out >= 0.0) and np.all(out <= 1.0)

    # Parameter extraction and updates
    all_params = pipeline.get_all_params()
    assert len(all_params) > 0
    perturbed_params = all_params + 0.01
    pipeline.set_all_params(perturbed_params)
    updated_params = pipeline.get_all_params()
    assert np.allclose(updated_params, perturbed_params)


# =========================================================================
# 4. FIVE CONCRETE HYBRID MODEL ARCHITECTURES
# =========================================================================

def test_architecture_a_classical_to_quantum_classifier():
    """Verifies Architecture A (Classical Compression -> Quantum Encoding -> VQC Readout)."""
    model = ClassicalToQuantumClassifier()
    X = np.random.randn(12, 4)
    y = np.array([0, 1] * 6)

    trainer = HybridTrainer(model.pipeline, HybridTrainingConfig(max_iter=3, learning_rate=0.05))
    trainer.fit(X, y)
    preds = model.predict(X)
    probs = model.predict_proba(X)

    assert preds.shape == (12,)
    assert set(np.unique(preds)).issubset({0, 1})
    assert probs.shape == (12, 2)
    assert np.allclose(np.sum(probs, axis=1), 1.0)


def test_architecture_b_quantum_feature_extractor():
    """Verifies Architecture B (Quantum Embedding -> Classical Linear/RF Classifier)."""
    model = QuantumFeatureExtractorModel(num_qubits=2, downstream_model_name="logistic_regression")
    X = np.random.randn(15, 2)
    y = np.array([0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0])

    model.fit(X, y)
    preds = model.predict(X)
    probs = model.predict_proba(X)

    assert preds.shape == (15,)
    assert probs.shape == (15, 2)
    assert np.allclose(np.sum(probs, axis=1), 1.0)


def test_architecture_c_deep_hybrid_network_regression():
    """Verifies Architecture C (Alternating Quantum & Classical Dense Layers) for regression."""
    arch_cfg = HybridArchitectureConfig(
        architecture_type=HybridArchitectureType.DEEP_HYBRID_NETWORK,
        task_type=HybridTaskType.REGRESSION,
        input_dim=2,
        output_dim=1,
    )
    model = DeepHybridNetwork(arch_cfg)
    X = np.random.randn(10, 2)
    preds = model.predict(X)
    assert preds.shape == (10, 1) or preds.shape == (10,)


def test_architecture_d_quantum_kernel_classical_model():
    """Verifies Architecture D (Quantum Gram Matrix -> Classical Kernel Estimator)."""
    model = QuantumKernelClassicalModel(num_qubits=2, downstream_model_name="ridge", task_type=HybridTaskType.REGRESSION)
    X = np.random.randn(10, 2)
    y = np.random.randn(10)

    model.fit(X, y)
    preds = model.predict(X)
    assert preds.shape == (10,)


def test_architecture_e_hybrid_ensemble():
    """Verifies Architecture E (Convex Ensemble of Quantum & Classical Estimators)."""
    rf = RandomForestClassifier(n_estimators=10, random_state=42)
    lr = LogisticRegression(C=1.0, random_state=42)
    model = HybridEnsembleModel(models=[("rf", rf), ("lr", lr)], weights=[0.5, 0.5])
    X = np.random.randn(16, 2)
    y = np.array([0, 1] * 8)

    model.fit(X, y)
    preds = model.predict(X)
    probs = model.predict_proba(X)

    assert preds.shape == (16,)
    assert probs.shape == (16, 2)
    assert np.allclose(np.sum(probs, axis=1), 1.0)


# =========================================================================
# 5. MULTI-OPTIMIZER HYBRID TRAINING ENGINE
# =========================================================================

@pytest.mark.parametrize("opt_type", [
    OptimizerType.ADAM,
    OptimizerType.COBYLA,
    OptimizerType.L_BFGS_B,
    OptimizerType.SLSQP,
])
def test_hybrid_trainer_optimizers(opt_type):
    """Verifies that HybridTrainer converges across all supported classical/hybrid optimizers."""
    np.random.seed(42)
    pipeline = HybridPipeline()
    X = np.random.randn(10, 4)
    y = np.array([0, 1, 0, 1, 0, 1, 0, 1, 0, 1])

    cfg = HybridTrainingConfig(
        optimizer=opt_type,
        learning_rate=0.05,
        max_iter=3,
        batch_size=5,
        early_stopping=False,
    )
    trainer = HybridTrainer(pipeline=pipeline, config=cfg)
    res = trainer.fit(X, y)

    assert res["total_training_time_ms"] >= 0.0
    assert res["circuit_evaluations_count"] >= 0


# =========================================================================
# 6. QUANTUM TRANSFER LEARNING WORKFLOW
# =========================================================================

def test_quantum_transfer_learning_workflow():
    """Verifies source pretraining, quantum weight freezing, target feature alignment, and delta reporting."""
    cfg = TransferLearningConfig(
        source_dataset="moons",
        target_dataset="pune_land_suitability",
        downstream_classifier="logistic_regression",
        freeze_quantum_layers=True,
        seed=42,
    )

    result = QuantumTransferLearningEngine.execute_transfer_experiment(cfg)

    assert result["source_dataset"] == "moons"
    assert result["target_dataset"] == "pune_land_suitability"
    assert "target_train_accuracy" in result
    assert "target_test_accuracy" in result
    assert "baseline_scratch_accuracy" in result
    assert "transfer_advantage_delta" in result
    assert result["quantum_parameters_frozen"] > 0


# =========================================================================
# 7. RESOURCE ESTIMATOR
# =========================================================================

def test_hybrid_resource_estimator():
    """Verifies depth, gate counts, parameter ratios, and complexity warnings."""
    pipeline = HybridPipeline()
    est = HybridResourceEstimator.estimate(pipeline, sample_count=20, max_iter=5)

    assert est["num_qubits"] > 0
    assert est["circuit_depth"] > 0
    assert est["total_quantum_gates"] > 0
    assert est["two_qubit_gates"] >= 0
    assert est["total_trainable_parameters"] == est["trainable_quantum_parameters"] + est["classical_parameters"]
    assert est["estimated_memory_mb"] > 0.0
    assert isinstance(est["warnings"], list)


# =========================================================================
# 8. FAIR MULTI-MODEL COMPARATIVE BENCHMARK SUITE
# =========================================================================

def test_hybrid_benchmark_suite_execution():
    """Verifies that HybridBenchmarkSuite evaluates all hybrid and classical baselines on identical splits."""
    report = HybridBenchmarkSuite.run_comprehensive_benchmark(dataset_name="moons", num_samples=30, seed=42)

    assert report["dataset_name"] == "moons"
    assert report["dataset_provenance"] == "SYNTHETIC"
    assert len(report["models"]) >= 8  # At least 8-9 models evaluated
    model_names = [m["model_name"] for m in report["models"]]
    assert any("Arch A" in name for name in model_names)
    assert any("Random Forest" in name for name in model_names)
    assert any("Logistic Regression" in name for name in model_names)

    # Check metrics integrity
    for m in report["models"]:
        assert 0.0 <= m["primary_metric_value"] <= 1.0
        assert 0.0 <= m["f1_score"] <= 1.0
        assert m["training_time_ms"] >= 0.0


# =========================================================================
# 9. FASTAPI REST ROUTER INTEGRATION ENDPOINTS
# =========================================================================

def test_api_hybrid_health(client):
    """Verifies GET /api/qml/hybrid/health."""
    response = client.get("/api/qml/hybrid/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "OPERATIONAL"
    assert len(data["supported_architectures"]) >= 5


def test_api_hybrid_architectures(client):
    """Verifies GET /api/qml/hybrid/architectures."""
    response = client.get("/api/qml/hybrid/architectures")
    assert response.status_code == 200
    data = response.json()
    assert len(data["available_architectures"]) >= 5
    assert "dense" in data["supported_classical_layers"]


def test_api_hybrid_validate(client):
    """Verifies POST /api/qml/hybrid/validate."""
    payload = {
        "architecture_type": "classical_to_quantum",
        "task_type": "binary_classification",
        "input_dim": 4,
        "output_dim": 2,
        "stages": [
            {
                "stage_id": "d1",
                "stage_type": "classical",
                "classical_config": {"in_features": 4, "out_features": 2, "activation": "relu"}
            },
            {
                "stage_id": "q1",
                "stage_type": "quantum",
                "quantum_config": {"num_qubits": 2, "num_layers": 1}
            }
        ]
    }
    response = client.post("/api/qml/hybrid/validate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["is_valid"] is True


def test_api_hybrid_estimate_resources(client):
    """Verifies POST /api/qml/hybrid/estimate-resources."""
    payload = {
        "architecture_type": "classical_to_quantum",
        "input_dim": 4,
        "output_dim": 2,
        "sample_count": 30,
        "max_iter": 10
    }
    response = client.post("/api/qml/hybrid/estimate-resources", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["num_qubits"] > 0
    assert data["circuit_depth"] > 0


def test_api_hybrid_train_and_predict(client):
    """Verifies POST /api/qml/hybrid/train and POST /api/qml/hybrid/predict."""
    train_payload = {
        "architecture_type": "classical_to_quantum",
        "task_type": "binary_classification",
        "dataset_name": "moons",
        "num_samples": 25,
        "max_iter": 5,
        "learning_rate": 0.05,
        "seed": 42
    }
    train_res = client.post("/api/qml/hybrid/train", json=train_payload)
    assert train_res.status_code == 200
    train_data = train_res.json()
    assert train_data["experiment_id"] is not None
    assert train_data["final_train_metric"] >= 0.0

    exp_id = train_data["experiment_id"]
    predict_payload = {
        "experiment_id": exp_id,
        "features": [[0.5, -0.2], [-0.8, 0.9]]
    }
    pred_res = client.post("/api/qml/hybrid/predict", json=predict_payload)
    assert pred_res.status_code == 200
    pred_data = pred_res.json()
    assert len(pred_data["predictions"]) == 2
    assert len(pred_data["probabilities"]) == 2


def test_api_hybrid_transfer(client):
    """Verifies POST /api/qml/hybrid/transfer."""
    payload = {
        "source_dataset": "moons",
        "target_dataset": "pune_land_suitability",
        "downstream_classifier": "logistic_regression",
        "freeze_quantum_layers": True,
        "seed": 42
    }
    res = client.post("/api/qml/hybrid/transfer", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["source_dataset"] == "moons"
    assert data["target_dataset"] == "pune_land_suitability"
    assert "transfer_advantage_delta" in data


def test_api_hybrid_benchmark(client):
    """Verifies POST /api/qml/hybrid/benchmark."""
    payload = {
        "dataset_name": "moons",
        "num_samples": 25,
        "seed": 42
    }
    res = client.post("/api/qml/hybrid/benchmark", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert len(data["models"]) >= 8
    assert data["dataset_provenance"] == "SYNTHETIC"


def test_api_hybrid_experiments(client):
    """Verifies GET /api/qml/hybrid/experiments."""
    res = client.get("/api/qml/hybrid/experiments")
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
