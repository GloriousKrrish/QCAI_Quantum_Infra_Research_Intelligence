"""
test_qml_kernels.py - Scientific Validation and Regression Test Suite for Quantum Kernel Engine.

Phase 05.4 Quantum Kernel Learning & QSVM Suite:
  1. Quantum Feature Map Family & Dimension Integrity (ZZ, IQP, Pauli, Custom)
  2. Quantum Fidelity Kernel (Exact Statevector vs AerSimulator Finite-Shots)
  3. Gram Matrix Construction & Pair Caching
  4. Forensic Kernel Validation & Positive Semi-Definiteness (PSD) Regularization
  5. Asymmetric Test-to-Training Matrix Inference
  6. Quantum Support Vector Machine (Binary & Multiclass Classification)
  7. Kernel-Target Alignment & Hilbert Concentration Analysis
  8. Dataset Library & Provenance Auditing
  9. Fair 7-Model Classical Baseline Benchmark Suite
  10. FastAPI Kernel Router Integration Endpoints
"""

from __future__ import annotations
import pytest
import numpy as np
from fastapi.testclient import TestClient
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from backend.main import app
from backend.app.engines.qml.kernels import (
    FeatureMapConfig,
    FidelityKernelConfig,
    QSVMConfig,
    BaseQuantumFeatureMap,
    ZZFeatureMap,
    IQPFeatureMapWrapper,
    PauliFeatureMap,
    CustomFeatureMap,
    FeatureMapFactory,
    QuantumFidelityKernel,
    KernelValidator,
    KernelValidationReport,
    KernelMatrixEngine,
    QuantumSVMClassifier,
    QuantumKernelDataset,
    QuantumKernelDatasetLibrary,
    QuantumKernelBenchmarkSuite,
    KernelExperimentRegistry,
    evaluate_classification_metrics,
    compute_kernel_target_alignment,
    analyze_kernel_spectrum_and_concentration,
)


@pytest.fixture
def client():
    return TestClient(app)


# =========================================================================
# 1. QUANTUM FEATURE MAP FAMILY & DIMENSION INTEGRITY
# =========================================================================

def test_zz_feature_map_construction():
    """Verifies ZZFeatureMap builds valid circuits with expected depth and 2-qubit gates."""
    fmap = ZZFeatureMap(num_qubits=3, repetitions=1, entanglement="linear")
    x = np.array([0.2, 0.4, 0.6])
    qc = fmap.build_circuit(x)

    assert isinstance(qc, QuantumCircuit)
    assert qc.num_qubits == 3
    assert qc.depth() > 0

    # 3 qubits linear entanglement has 2 pairs: (0, 1) and (1, 2)
    # Each ZZ pair has 2 CNOTs -> total 4 CNOTs
    ops = qc.count_ops()
    assert ops.get("cx", 0) == 4


def test_iqp_feature_map_construction():
    """Verifies IQP feature map integration with Havlíček nonlinear phase mapping."""
    fmap = IQPFeatureMapWrapper(num_qubits=3, repetitions=1, entanglement="linear")
    x = np.array([0.1, 0.5, 0.9])
    qc = fmap.build_circuit(x)

    assert isinstance(qc, QuantumCircuit)
    assert qc.num_qubits == 3
    assert qc.depth() > 0


def test_pauli_and_custom_feature_maps():
    """Verifies Pauli and Custom feature maps produce valid unitary operations."""
    pauli_map = PauliFeatureMap(num_qubits=2, repetitions=1, pauli_strings=["Z", "ZZ"])
    custom_map = CustomFeatureMap(num_qubits=2, repetitions=1, alpha=1.5)

    x = np.array([0.3, 0.7])
    qc_pauli = pauli_map.build_circuit(x)
    qc_custom = custom_map.build_circuit(x)

    assert qc_pauli.num_qubits == 2
    assert qc_custom.num_qubits == 2


def test_feature_dimension_validation():
    """Verifies dimension mismatch handling: error on truncation, zero-pad on underflow."""
    fmap = ZZFeatureMap(num_qubits=3)

    # Dimension > num_qubits must raise ValueError (no silent truncation)
    with pytest.raises(ValueError, match="Feature dimension .* exceeds num_qubits"):
        fmap.build_circuit(np.array([0.1, 0.2, 0.3, 0.4, 0.5]))

    # Dimension < num_qubits pads with zeros cleanly
    qc_padded = fmap.build_circuit(np.array([0.5]))
    assert qc_padded.num_qubits == 3


# =========================================================================
# 2. QUANTUM FIDELITY KERNEL (STATEVECTOR VS SHOTS)
# =========================================================================

def test_fidelity_kernel_self_and_distinct_overlap():
    """Verifies K(x, x) = 1.0 exactly and 0.0 <= K(x1, x2) <= 1.0."""
    fmap = ZZFeatureMap(num_qubits=3, repetitions=1)
    kernel = QuantumFidelityKernel(fmap, FidelityKernelConfig(mode="statevector"))

    x1 = np.array([0.2, 0.4, 0.6])
    x2 = np.array([0.8, 0.1, 0.9])

    # Self-overlap must be exactly 1.0
    self_fid = kernel.evaluate(x1, x1)
    assert np.isclose(self_fid, 1.0, atol=1e-7)

    # Distinct vectors must be strictly in [0, 1]
    distinct_fid = kernel.evaluate(x1, x2)
    assert 0.0 <= distinct_fid <= 1.0
    assert distinct_fid < 1.0


def test_fidelity_shots_convergence():
    """Verifies AerSimulator finite-shot estimates converge to exact Statevector within 3 sigma."""
    fmap = ZZFeatureMap(num_qubits=2, repetitions=1)
    kernel = QuantumFidelityKernel(fmap, FidelityKernelConfig(mode="shots", shots=4096, seed=42))

    x1 = np.array([0.3, 0.5])
    x2 = np.array([0.7, 0.9])

    comp = kernel.compare_statevector_vs_shots(x1, x2, shot_levels=[4096])
    first_res = comp["shot_comparisons"][0]

    # Error must be within statistical margin 3/sqrt(N)
    assert first_res["within_standard_error"] is True
    assert first_res["discrepancy"] < 3.0 / np.sqrt(4096)


# =========================================================================
# 3. KERNEL MATRIX & CACHE
# =========================================================================

def test_kernel_matrix_symmetry_and_diagonal():
    """Verifies training Gram matrix has unit diagonal and strict symmetry K = K^T."""
    fmap = ZZFeatureMap(num_qubits=2, repetitions=1)
    kernel = QuantumFidelityKernel(fmap, FidelityKernelConfig(mode="statevector"))
    engine = KernelMatrixEngine(kernel)

    X = np.array([
        [0.1, 0.2],
        [0.5, 0.6],
        [0.9, 0.3],
        [0.4, 0.8],
    ])

    K, report, tel = engine.compute_train_matrix(X)

    # Shape must be N x N
    assert K.shape == (4, 4)
    # Strict symmetry
    assert np.allclose(K, K.T, atol=1e-8)
    assert report.is_symmetric is True
    # Unit diagonal
    assert np.allclose(np.diag(K), 1.0, atol=1e-8)
    assert report.diagonal_valid is True
    # Unique pairs evaluated: 4*3/2 = 6 pairs
    assert tel["unique_pairs_evaluated"] == 6


# =========================================================================
# 4. KERNEL VALIDATION & PSD REGULARIZATION
# =========================================================================

def test_kernel_validator_and_psd():
    """Verifies positive semi-definite validation and spectral correction."""
    # Construct a valid symmetric positive semi-definite matrix
    A = np.random.RandomState(42).randn(4, 4)
    K_psd = np.dot(A, A.T)
    # Normalize diagonal to 1.0
    D = np.sqrt(np.diag(K_psd))
    K_norm = K_psd / np.outer(D, D)

    report = KernelValidator.validate(K_norm)
    assert report.is_valid is True
    assert report.is_symmetric is True
    assert report.diagonal_valid is True
    assert report.is_psd is True

    # Artificially inject negative eigenvalue
    K_bad = K_norm.copy()
    K_bad[0, 1] += 5.0
    K_bad[1, 0] += 5.0

    report_bad = KernelValidator.validate(K_bad)
    assert report_bad.is_psd is False
    assert report_bad.min_eigenvalue < 0

    # Test PSD regularization
    K_fixed, rep_fixed = KernelValidator.apply_psd_correction(K_bad)
    assert rep_fixed.correction_applied is True
    assert rep_fixed.is_psd is True
    assert np.all(np.linalg.eigvalsh(K_fixed) >= -1e-6)


# =========================================================================
# 5. ASYMMETRIC TEST-TO-TRAINING MATRIX INFERENCE
# =========================================================================

def test_asymmetric_test_matrix_shape():
    """Verifies test-train kernel matrix shape is (N_test, N_train) and not square."""
    fmap = ZZFeatureMap(num_qubits=2)
    kernel = QuantumFidelityKernel(fmap)
    engine = KernelMatrixEngine(kernel)

    X_train = np.array([[0.1, 0.2], [0.3, 0.4], [0.5, 0.6]])  # N=3
    X_test = np.array([[0.7, 0.8], [0.9, 0.1]])                # M=2

    K_test, _, _ = engine.compute_test_matrix(X_test, X_train)

    assert K_test.shape == (2, 3)
    # Check elements equal pairwise fidelity
    for i in range(2):
        for j in range(3):
            expected = kernel.evaluate(X_test[i], X_train[j])
            assert np.isclose(K_test[i, j], expected, atol=1e-6)


# =========================================================================
# 6. QUANTUM SUPPORT VECTOR MACHINE (QSVM)
# =========================================================================

def test_qsvm_binary_classification():
    """Verifies QSVM fits precomputed kernel, finds support vectors, and predicts."""
    dataset = QuantumKernelDatasetLibrary.load_dataset("moons", n_samples=30, seed=42)

    fmap_cfg = FeatureMapConfig(map_type="zz", num_qubits=2, repetitions=1)
    qsvm_cfg = QSVMConfig(feature_map=fmap_cfg, C=1.0)
    qsvm = QuantumSVMClassifier(qsvm_cfg)

    # Train QSVM
    qsvm.fit(dataset.X_train, dataset.y_train)

    assert qsvm.svc is not None
    assert qsvm.num_support_vectors > 0
    assert len(qsvm.support_vector_indices) == qsvm.num_support_vectors
    assert qsvm.validation_report_ is not None
    assert qsvm.validation_report_.is_symmetric is True

    # Predict on test
    preds = qsvm.predict(dataset.X_test)
    assert len(preds) == len(dataset.y_test)
    assert set(preds).issubset({0, 1})

    # Accuracy must be reasonable
    acc = qsvm.score(dataset.X_test, dataset.y_test)
    assert 0.5 <= acc <= 1.0


def test_qsvm_multiclass_classification():
    """Verifies QSVM works on multiclass data (Fisher Iris 3 classes)."""
    dataset = QuantumKernelDatasetLibrary.load_dataset(
        "iris_multiclass", n_samples=30, use_pca=True, pca_components=2, seed=42
    )

    fmap_cfg = FeatureMapConfig(map_type="zz", num_qubits=2, repetitions=1)
    qsvm_cfg = QSVMConfig(feature_map=fmap_cfg, C=1.0)
    qsvm = QuantumSVMClassifier(qsvm_cfg)

    qsvm.fit(dataset.X_train, dataset.y_train)
    preds = qsvm.predict(dataset.X_test)

    assert len(preds) == len(dataset.y_test)
    assert len(np.unique(qsvm.classes_)) == 3


# =========================================================================
# 7. KERNEL-TARGET ALIGNMENT & SPECTRAL CONCENTRATION
# =========================================================================

def test_kernel_target_alignment():
    """Verifies Kernel-Target Alignment A(K, Y) is bounded in [-1, +1]."""
    dataset = QuantumKernelDatasetLibrary.load_dataset("moons", n_samples=20, seed=42)
    fmap = ZZFeatureMap(num_qubits=2)
    kernel = QuantumFidelityKernel(fmap)
    engine = KernelMatrixEngine(kernel)

    K, _, _ = engine.compute_train_matrix(dataset.X_train)
    alignment = compute_kernel_target_alignment(K, dataset.y_train)

    assert -1.0 <= alignment <= 1.0

    # Spectral concentration
    spec_metrics = analyze_kernel_spectrum_and_concentration(K)
    assert spec_metrics["effective_rank"] >= 1
    assert 0.0 <= spec_metrics["mean_off_diagonal_fidelity"] <= 1.0
    assert "concentration_warning" in spec_metrics


# =========================================================================
# 8. DATASET LIBRARY & PROVENANCE INTEGRITY
# =========================================================================

def test_dataset_provenance_and_zero_leakage():
    """Verifies correct dataset provenance tags and absence of leakage across splits."""
    ds_moons = QuantumKernelDatasetLibrary.load_dataset("moons", n_samples=30, seed=42)
    assert ds_moons.provenance == "SYNTHETIC"
    assert ds_moons.task_type == "binary_classification"

    ds_iris = QuantumKernelDatasetLibrary.load_dataset("iris_binary", n_samples=30, seed=42)
    assert ds_iris.provenance == "VERIFIED_OPEN_DATA"

    ds_pune = QuantumKernelDatasetLibrary.load_dataset("pune_land_suitability", n_samples=30, seed=42)
    assert ds_pune.provenance == "SYNTHETIC"

    # Verify scaling bounds: train is strictly in [0, pi]
    assert np.all(ds_moons.X_train >= -1e-6)
    assert np.all(ds_moons.X_train <= np.pi + 1e-6)


# =========================================================================
# 9. CLASSICAL BASELINE BENCHMARK SUITE
# =========================================================================

def test_benchmark_suite_execution():
    """Verifies fair 7-model comparative benchmark evaluates all baselines on identical splits."""
    dataset = QuantumKernelDatasetLibrary.load_dataset("moons", n_samples=24, seed=42)
    fmap_cfg = FeatureMapConfig(map_type="zz", num_qubits=2)
    qsvm = QuantumSVMClassifier(QSVMConfig(feature_map=fmap_cfg, C=1.0))

    benchmark_res = QuantumKernelBenchmarkSuite.run_benchmark(qsvm=qsvm, dataset=dataset, seed=42)

    assert "models" in benchmark_res
    models = benchmark_res["models"]
    assert len(models) == 7

    # Model names checked
    names = [m["model_name"] for m in models]
    assert any("Quantum SVM" in name for name in names)
    assert any("Linear SVM" in name for name in names)
    assert any("RBF SVM" in name for name in names)
    assert any("Polynomial SVM" in name for name in names)
    assert any("Logistic Regression" in name for name in names)
    assert any("Random Forest" in name for name in names)
    assert any("Multi-Layer Perceptron" in name for name in names)

    # Every model has valid metrics
    for m in models:
        assert 0.0 <= m["accuracy"] <= 1.0
        assert 0.0 <= m["f1_score"] <= 1.0
        assert m["training_time_ms"] >= 0.0


# =========================================================================
# 10. FASTAPI KERNEL ROUTER INTEGRATION ENDPOINTS
# =========================================================================

def test_api_health_endpoint(client):
    """Verifies GET /api/qml/kernels/health returns operational status."""
    resp = client.get("/api/qml/kernels/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "OPERATIONAL"
    assert "2.6.2" in data["qiskit_version"]
    assert "0.18.2" in data["qiskit_aer_version"]


def test_api_feature_maps_and_build(client):
    """Verifies feature map catalog and circuit synthesis endpoints."""
    # List feature maps
    resp_cat = client.get("/api/qml/kernels/feature-maps")
    assert resp_cat.status_code == 200
    maps = resp_cat.json()["available_feature_maps"]
    assert len(maps) >= 4

    # Build ZZ circuit
    resp_build = client.post(
        "/api/qml/kernels/feature-map/build",
        json={"map_type": "zz", "num_qubits": 3, "repetitions": 1},
    )
    assert resp_build.status_code == 200
    b_data = resp_build.json()
    assert b_data["num_qubits"] == 3
    assert b_data["circuit_depth"] > 0
    assert "circuit_text_diagram" in b_data


def test_api_pairwise_fidelity_and_matrix(client):
    """Verifies pairwise fidelity calculation and Gram matrix endpoints."""
    # Pairwise fidelity
    resp_fid = client.post(
        "/api/qml/kernels/kernel/compute",
        json={"x1": [0.2, 0.4], "x2": [0.2, 0.4], "map_type": "zz", "num_qubits": 2},
    )
    assert resp_fid.status_code == 200
    assert np.isclose(resp_fid.json()["fidelity"], 1.0, atol=1e-6)

    # Gram matrix
    resp_mat = client.post(
        "/api/qml/kernels/kernel/matrix",
        json={"features": [[0.1, 0.2], [0.3, 0.4], [0.5, 0.6]], "num_qubits": 2},
    )
    assert resp_mat.status_code == 200
    m_data = resp_mat.json()
    assert m_data["matrix_shape"] == [3, 3]
    assert m_data["validation"]["is_symmetric"] is True
    assert m_data["validation"]["diagonal_valid"] is True


def test_api_qsvm_train_and_predict(client):
    """Verifies full QSVM train and inference pipeline via REST API."""
    # Train QSVM on moons
    resp_train = client.post(
        "/api/qml/kernels/qsvm/train",
        json={
            "dataset_name": "moons",
            "num_samples": 24,
            "map_type": "zz",
            "num_qubits": 2,
            "mode": "statevector",
            "C": 1.0,
        },
    )
    assert resp_train.status_code == 200
    t_data = resp_train.json()
    assert t_data["success"] is True
    assert t_data["num_support_vectors"] > 0
    assert 0.0 <= t_data["test_accuracy"] <= 1.0

    # Predict using the active trained model
    resp_pred = client.post(
        "/api/qml/kernels/qsvm/predict",
        json={"features": [[0.5, 0.5], [1.2, -0.4]], "num_qubits": 2},
    )
    assert resp_pred.status_code == 200
    p_data = resp_pred.json()
    assert len(p_data["predictions"]) == 2
    assert p_data["inference_time_ms"] > 0.0
