"""
test_qml_qnn.py - Scientific Validation and Regression Test Suite for QNN Engine.

Phase 05.3 Quantum Neural Network (QNN) Engine Tests:
  1. Quantum Neuron Primitives (SingleQubitNeuron, MultiQubitNeuron)
  2. Quantum Neural Layers (HEA, SEA, SQN, MQN, LayerStack)
  3. Multi-Observable Measurement Engine & Little-Endian Endianness
  4. Statevector vs Finite-Shot AerSimulator Convergence
  5. Hybrid Quantum-Classical Forward Pass (Binary, Multiclass, Regression)
  6. Analytical Parameter-Shift Rule vs Central Finite Differences
  7. Loss Functions & Output Derivatives (BCE, CE, MSE, MAE)
  8. Hybrid Training Engine Convergence (Adam, COBYLA, L-BFGS-B)
  9. Dataset Library & Honest Provenance Verification
  10. Classical Baseline Benchmarking Suite
  11. FastAPI QNN Endpoints Integration
"""

import pytest
import numpy as np
from fastapi.testclient import TestClient
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from backend.main import app
from backend.app.engines.qml.qnn import (
    SingleQubitNeuron,
    MultiQubitNeuron,
    HardwareEfficientLayer,
    StronglyEntanglingLayer,
    SingleQubitNeuronLayer,
    MultiQubitNeuronLayer,
    QuantumLayerStack,
    QuantumLayerConfig,
    MeasurementConfig,
    HybridArchitectureConfig,
    TrainingConfig,
    QNNConfig,
    MultiObservableMeasurementEngine,
    parse_observable_string,
    HybridQNNNetwork,
    BinaryCrossEntropyLoss,
    CategoricalCrossEntropyLoss,
    MeanSquaredErrorLoss,
    MeanAbsoluteErrorLoss,
    get_loss_function,
    QNNGradientEngine,
    QNNTrainer,
    QNNDatasetLibrary,
    evaluate_qnn_predictions,
    QNNBenchmarkSuite,
    QNNExperimentRegistry,
)


@pytest.fixture
def client():
    return TestClient(app)


# =========================================================================
# 1. Quantum Neuron Primitives Tests
# =========================================================================

def test_single_qubit_quantum_neuron():
    neuron = SingleQubitNeuron(name="test_sqn")
    assert neuron.num_qubits == 1
    assert neuron.num_parameters == 3
    assert len(neuron.param_vector) == 3
    assert neuron.circuit.num_qubits == 1
    assert neuron.circuit.depth() > 0


def test_multi_qubit_quantum_neuron():
    n_qubits = 4
    mqn = MultiQubitNeuron(num_qubits=n_qubits, name="test_mqn")
    assert mqn.num_qubits == n_qubits
    assert mqn.num_parameters == n_qubits
    assert len(mqn.param_vector) == n_qubits
    assert mqn.circuit.num_qubits == n_qubits
    ops = mqn.circuit.count_ops()
    assert ops.get("cx", 0) == n_qubits - 1


# =========================================================================
# 2. Quantum Neural Layer Architecture Tests
# =========================================================================

def test_hardware_efficient_layer():
    n = 3
    L = 2
    rot_gates = ["ry", "rz"]
    hea = HardwareEfficientLayer(num_qubits=n, num_layers=L, rotation_gates=rot_gates, entanglement="linear")
    expected_params = (L + 1) * n * len(rot_gates)  # (2 + 1) * 3 * 2 = 18
    assert hea.num_parameters == expected_params
    assert hea.circuit.num_qubits == n
    assert len(hea.parameter_vector) == expected_params


def test_strongly_entangling_layer():
    n = 3
    L = 2
    sea = StronglyEntanglingLayer(num_qubits=n, num_layers=L)
    expected_params = 3 * n * L  # 3 * 3 * 2 = 18
    assert sea.num_parameters == expected_params
    assert sea.circuit.num_qubits == n
    assert len(sea.parameter_vector) == expected_params


def test_quantum_layer_stack():
    cfg1 = QuantumLayerConfig(layer_type="hardware_efficient", num_qubits=3, num_layers=1, rotation_gates=["ry"])
    cfg2 = QuantumLayerConfig(layer_type="strongly_entangling", num_qubits=3, num_layers=1)
    stack = QuantumLayerStack(num_qubits=3, layer_configs=[cfg1, cfg2])

    p1 = (1 + 1) * 3 * 1  # 6
    p2 = 3 * 3 * 1       # 9
    assert stack.total_parameters == p1 + p2

    composite_qc, pvecs = stack.assemble_circuit()
    assert composite_qc.num_qubits == 3
    assert len(pvecs) == 2


# =========================================================================
# 3. Multi-Observable Measurement Engine Tests
# =========================================================================

def test_pauli_endianness_parsing():
    n = 4
    op_z0, pstr_z0 = parse_observable_string("Z0", num_qubits=n)
    assert pstr_z0 == "IIIZ"

    op_z1, pstr_z1 = parse_observable_string("Z1", num_qubits=n)
    assert pstr_z1 == "IIZI"

    op_x0, pstr_x0 = parse_observable_string("X0", num_qubits=n)
    assert pstr_x0 == "IIIX"

    op_z0z1, pstr_z0z1 = parse_observable_string("Z0Z1", num_qubits=n)
    assert pstr_z0z1 == "IIZZ"

    op_parity, pstr_parity = parse_observable_string("parity_z", num_qubits=n)
    assert pstr_parity == "ZZZZ"


def test_multi_observable_exact_statevector():
    meas_engine = MultiObservableMeasurementEngine(
        num_qubits=2,
        observables=["Z0", "Z1", "Z0Z1"],
    )

    # State |01>: Qubit 0 is 1, Qubit 1 is 0
    qc = QuantumCircuit(2)
    qc.x(0)  # Qubit 0 in |1>

    exp_vals = meas_engine.evaluate_circuit(qc)
    assert len(exp_vals) == 3
    # <Z0> should be -1.0
    assert pytest.approx(exp_vals[0], abs=1e-5) == -1.0
    # <Z1> should be +1.0
    assert pytest.approx(exp_vals[1], abs=1e-5) == 1.0
    # <Z0Z1> should be -1.0
    assert pytest.approx(exp_vals[2], abs=1e-5) == -1.0


def test_statevector_vs_shots_convergence():
    meas_engine = MultiObservableMeasurementEngine(
        num_qubits=2,
        observables=["Z0", "Z1"],
    )
    # Superposition state (|00> + |11>) / sqrt(2)
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)

    res = meas_engine.compare_statevector_vs_shots(qc, shot_levels=[500, 2000, 8000])
    conv = res["convergence_results"]
    assert len(conv) == 3
    # Exact expectations should be ~0.0 for Z0 and Z1
    assert abs(conv[0]["exact_expectations"][0]) < 1e-5
    # High shots (8000) discrepancy should be small (< 0.05)
    assert conv[2]["mean_discrepancy"] < 0.05


# =========================================================================
# 4. Hybrid Network Forward Pass Tests
# =========================================================================

def test_hybrid_network_binary_classification():
    cfg = HybridArchitectureConfig(
        task_type="binary_classification",
        input_dim=2,
        num_qubits=2,
        quantum_layers=[QuantumLayerConfig(layer_type="hardware_efficient", num_qubits=2, num_layers=1)],
        observables=["Z0", "Z1"],
        num_classes=1,
    )
    net = HybridQNNNetwork(cfg)
    x = np.array([0.5, -0.5])
    y_hat, inter = net.forward_single(x, return_intermediates=True)

    # Binary classification returns [P(0), P(1)]
    assert len(y_hat) == 2
    assert 0.0 <= y_hat[0] <= 1.0
    assert 0.0 <= y_hat[1] <= 1.0
    assert pytest.approx(np.sum(y_hat), abs=1e-5) == 1.0
    assert "z" in inter
    assert len(inter["z"]) == 2


def test_hybrid_network_multiclass_classification():
    cfg = HybridArchitectureConfig(
        task_type="multiclass_classification",
        input_dim=3,
        num_qubits=3,
        quantum_layers=[QuantumLayerConfig(layer_type="hardware_efficient", num_qubits=3, num_layers=1)],
        observables=["Z0", "Z1", "Z0Z1"],
        num_classes=3,
    )
    net = HybridQNNNetwork(cfg)
    X = np.array([[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]])
    probs = net.forward_batch(X)

    assert probs.shape == (2, 3)
    for p in probs:
        assert pytest.approx(np.sum(p), abs=1e-5) == 1.0
    preds = net.predict(X)
    assert len(preds) == 2
    assert all(c in [0, 1, 2] for c in preds)


def test_hybrid_network_regression():
    cfg = HybridArchitectureConfig(
        task_type="regression",
        input_dim=2,
        num_qubits=2,
        quantum_layers=[QuantumLayerConfig(layer_type="hardware_efficient", num_qubits=2, num_layers=1)],
        observables=["Z0", "Z1"],
        num_classes=1,
    )
    net = HybridQNNNetwork(cfg)
    X = np.array([[0.5, 1.2], [-0.4, 0.3]])
    preds = net.predict(X)

    assert len(preds) == 2
    assert isinstance(preds[0], (float, np.floating))


# =========================================================================
# 5. Parameter Serialization & Deserialization Tests
# =========================================================================

def test_parameter_packing():
    cfg = HybridArchitectureConfig(
        task_type="binary_classification",
        input_dim=2,
        num_qubits=2,
        quantum_layers=[QuantumLayerConfig(layer_type="hardware_efficient", num_qubits=2, num_layers=1)],
        observables=["Z0", "Z1"],
        use_classical_post=True,
    )
    net = HybridQNNNetwork(cfg)
    params = net.get_flat_parameters()
    assert len(params) == net.total_param_count

    new_params = params + 0.1
    net.set_flat_parameters(new_params)
    retrieved = net.get_flat_parameters()
    np.testing.assert_allclose(new_params, retrieved, atol=1e-6)


# =========================================================================
# 6. Analytical Parameter-Shift vs Finite Differences
# =========================================================================

def test_parameter_shift_gradient_exactness():
    cfg = HybridArchitectureConfig(
        task_type="binary_classification",
        input_dim=2,
        num_qubits=2,
        quantum_layers=[QuantumLayerConfig(layer_type="hardware_efficient", num_qubits=2, num_layers=1, rotation_gates=["ry"])],
        observables=["Z0", "Z1"],
        use_classical_post=True,
    )
    net = HybridQNNNetwork(cfg)
    X = np.array([[0.3, -0.4], [0.8, 0.2]])
    y = np.array([1, 0])
    loss_fn = BinaryCrossEntropyLoss()

    val_res = QNNGradientEngine.validate_gradients(net, X, y, loss_fn, epsilon=1e-5)
    assert val_res["is_valid"] is True
    # Max discrepancy must be scientifically negligible (< 1e-4)
    assert val_res["max_discrepancy"] < 1e-4


# =========================================================================
# 7. Loss Functions & Derivatives Tests
# =========================================================================

def test_loss_functions():
    # BCE
    bce = BinaryCrossEntropyLoss()
    y_t = np.array([1, 0])
    y_p = np.array([[0.1, 0.9], [0.8, 0.2]])
    loss, grad_h = bce.compute_loss_and_grad_wrt_logits(y_t, y_p)
    assert loss > 0.0
    assert grad_h.shape == (2, 1)

    # CE
    ce = CategoricalCrossEntropyLoss()
    y_t_c = np.array([0, 2])
    y_p_c = np.array([[0.7, 0.2, 0.1], [0.1, 0.1, 0.8]])
    loss_c, grad_h_c = ce.compute_loss_and_grad_wrt_logits(y_t_c, y_p_c)
    assert loss_c > 0.0
    assert grad_h_c.shape == (2, 3)

    # MSE
    mse = MeanSquaredErrorLoss()
    y_t_r = np.array([1.5, 3.0])
    y_p_r = np.array([1.2, 2.8])
    loss_r, grad_h_r = mse.compute_loss_and_grad_wrt_logits(y_t_r, y_p_r)
    assert loss_r > 0.0
    assert grad_h_r.shape == (2, 1)


# =========================================================================
# 8. Training Engine Convergence Tests
# =========================================================================

def test_qnn_trainer_adam_convergence():
    cfg = HybridArchitectureConfig(
        task_type="binary_classification",
        input_dim=2,
        num_qubits=2,
        quantum_layers=[QuantumLayerConfig(layer_type="hardware_efficient", num_qubits=2, num_layers=1, rotation_gates=["ry"])],
        observables=["Z0", "Z1"],
    )
    train_cfg = TrainingConfig(
        optimizer="Adam",
        max_iter=8,
        learning_rate=0.1,
    )
    net = HybridQNNNetwork(cfg)
    trainer = QNNTrainer(net, train_cfg)

    X = np.array([[0.5, 0.2], [-0.5, -0.2], [0.8, 0.7], [-0.8, -0.6]])
    y = np.array([1, 0, 1, 0])

    res = trainer.fit(X, y)
    assert res.success is True
    assert res.iterations > 0
    assert res.quantum_evaluations > 0
    # Final loss should be less than or equal to initial loss
    assert res.final_train_loss <= res.history[0]["train_loss"]


# =========================================================================
# 9. Datasets & Provenance Tests
# =========================================================================

def test_dataset_provenance():
    ds_names = [
        "moons",
        "circles",
        "multiclass_blobs",
        "nonlinear_sine",
        "pune_land_suitability",
        "infrastructure_risk_multiclass",
        "commercial_property_valuation",
    ]
    for name in ds_names:
        ds = QNNDatasetLibrary.load_dataset(name, n_samples=40)
        assert ds.provenance == "SYNTHETIC"
        assert ds.X_train.shape[0] > 0
        assert ds.X_test.shape[0] > 0
        assert ds.y_train.shape[0] == ds.X_train.shape[0]


# =========================================================================
# 10. Classical Baseline Benchmarking Tests
# =========================================================================

def test_classical_benchmark_suite():
    ds = QNNDatasetLibrary.load_dataset("moons", n_samples=40)
    cfg = HybridArchitectureConfig(
        task_type="binary_classification",
        input_dim=2,
        num_qubits=2,
        quantum_layers=[QuantumLayerConfig(layer_type="hardware_efficient", num_qubits=2, num_layers=1)],
        observables=["Z0", "Z1"],
    )
    net = HybridQNNNetwork(cfg)
    bench_res = QNNBenchmarkSuite.run_benchmark(net, ds, qnn_trainer=None)

    assert bench_res["dataset_provenance"] == "SYNTHETIC"
    assert len(bench_res["models"]) == 6  # QNN + 5 classical baselines
    model_names = [m["model_name"] for m in bench_res["models"]]
    assert any("QNN" in n for n in model_names)
    assert any("Logistic Regression" in n for n in model_names)
    assert any("Random Forest" in n for n in model_names)


# =========================================================================
# 11. FastAPI QNN Endpoints Tests
# =========================================================================

def test_api_qnn_health(client):
    res = client.get("/api/qml/qnn/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "OPERATIONAL"
    assert "binary_classification" in data["supported_tasks"]
    assert "hardware_efficient" in data["supported_layer_types"]
    assert "Adam" in data["supported_optimizers"]


def test_api_qnn_architectures(client):
    res = client.get("/api/qml/qnn/architectures")
    assert res.status_code == 200
    data = res.json()
    assert len(data["available_layers"]) >= 4
    assert data["hard_qubit_limit"] == 8


def test_api_qnn_observables(client):
    res = client.get("/api/qml/qnn/observables")
    assert res.status_code == 200
    data = res.json()
    assert len(data["single_qubit_observables"]) >= 4
    assert len(data["multi_qubit_strings"]) >= 3


def test_api_qnn_circuit_build(client):
    payload = {
        "num_qubits": 2,
        "input_dim": 2,
        "quantum_layers": [
            {
                "layer_type": "hardware_efficient",
                "num_layers": 1,
                "rotation_gates": ["ry", "rz"],
                "entanglement": "linear",
            }
        ],
        "observables": ["Z0", "Z1"],
    }
    res = client.post("/api/qml/qnn/circuit/build", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["num_qubits"] == 2
    assert data["circuit_depth"] > 0
    assert data["trainable_quantum_parameters"] > 0
    assert "circuit_text_diagram" in data


def test_api_qnn_train_and_predict(client):
    payload = {
        "task_type": "binary_classification",
        "dataset_name": "moons",
        "num_samples": 40,
        "num_qubits": 2,
        "quantum_layer_type": "hardware_efficient",
        "num_layers": 1,
        "observables": ["Z0", "Z1"],
        "max_iter": 5,
        "learning_rate": 0.1,
        "optimizer": "Adam",
    }
    res = client.post("/api/qml/qnn/model/train", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert "experiment_id" in data
    assert data["total_iterations"] == 5

    # Test predict
    pred_payload = {
        "task_type": "binary_classification",
        "features": [[0.5, 0.2], [-0.5, -0.2]],
        "weights": data["best_weights"],
        "num_qubits": 2,
        "quantum_layer_type": "hardware_efficient",
        "num_layers": 1,
        "observables": ["Z0", "Z1"],
    }
    p_res = client.post("/api/qml/qnn/model/predict", json=pred_payload)
    assert p_res.status_code == 200
    p_data = p_res.json()
    assert len(p_data["predictions"]) == 2
    assert len(p_data["probabilities"]) == 2


def test_api_qnn_experiments(client):
    res = client.get("/api/qml/qnn/experiments")
    assert res.status_code == 200
    data = res.json()
    assert "experiments" in data

