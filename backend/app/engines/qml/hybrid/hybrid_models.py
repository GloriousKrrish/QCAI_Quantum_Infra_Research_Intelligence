"""
hybrid_models.py - Concrete Hybrid Quantum-Classical Architectures (A, B, C, D, E).

Implements:
  - Architecture A: Classical-to-Quantum Classifier
  - Architecture B: Quantum Feature Extractor with Classical Downstream Heads
  - Architecture C: Quantum-Classical Deep Hybrid Network (Alternating Layers)
  - Architecture D: Quantum Kernel + Classical Learning (Ridge/SVC/Logistic)
  - Architecture E: Hybrid Quantum-Classical Ensemble with Validation Weighting
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional, Tuple, Union
import time
import numpy as np
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.metrics import accuracy_score, r2_score

from .config import (
    HybridArchitectureConfig,
    HybridArchitectureType,
    HybridTaskType,
    QuantumLayerConfig,
    ClassicalLayerConfig,
    ActivationType,
)
from .pipeline import HybridPipeline
from .classical_layers import ClassicalPreprocessingLayer, ClassicalDenseLayer
from .quantum_layers import HybridQuantumLayer
from backend.app.engines.qml.kernels.feature_map import FeatureMapFactory
from backend.app.engines.qml.kernels.config import FeatureMapConfig, FidelityKernelConfig
from backend.app.engines.qml.kernels.fidelity_kernel import QuantumFidelityKernel
from backend.app.engines.qml.kernels.kernel_matrix import KernelMatrixEngine


# ═══════════════════════════════════════════════════════════════════════
# ARCHITECTURE A: CLASSICAL-TO-QUANTUM CLASSIFIER
# ═══════════════════════════════════════════════════════════════════════

class ClassicalToQuantumClassifier:
    """
    Architecture A: Classical Preprocessing ──> Quantum Encoding ──>
                    Trainable Variational Circuit ──> Measurement ──> Output Head
    """

    def __init__(self, config: Optional[HybridArchitectureConfig] = None):
        self.config = config or HybridArchitectureConfig(
            architecture_type=HybridArchitectureType.CLASSICAL_TO_QUANTUM
        )
        self.pipeline = HybridPipeline(self.config)

    @property
    def total_param_count(self) -> int:
        return self.pipeline.total_param_count

    @property
    def quantum_param_count(self) -> int:
        return self.pipeline.quantum_param_count

    @property
    def classical_param_count(self) -> int:
        return self.pipeline.classical_param_count

    def get_params(self) -> np.ndarray:
        return self.pipeline.get_all_params()

    def set_params(self, params: np.ndarray) -> None:
        self.pipeline.set_all_params(params)

    def forward(self, X: np.ndarray, training: bool = True) -> np.ndarray:
        return self.pipeline.forward(X, training=training)

    def predict(self, X: np.ndarray) -> np.ndarray:
        out = self.forward(X, training=False)
        if self.config.task_type == HybridTaskType.BINARY_CLASSIFICATION:
            # Threshold at 0.5
            p = out[:, 0] if out.ndim > 1 and out.shape[1] == 1 else (out[:, 1] if out.shape[1] == 2 else out.ravel())
            return (p >= 0.5).astype(int)
        elif self.config.task_type == HybridTaskType.MULTICLASS_CLASSIFICATION:
            return np.argmax(out, axis=1)
        else:
            return out.ravel()

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        out = self.forward(X, training=False)
        if self.config.task_type == HybridTaskType.BINARY_CLASSIFICATION:
            if out.ndim == 1 or out.shape[1] == 1:
                p1 = np.clip(out.ravel(), 0.0, 1.0)
                return np.column_stack([1.0 - p1, p1])
            exp_out = np.exp(out - np.max(out, axis=1, keepdims=True))
            return exp_out / np.sum(exp_out, axis=1, keepdims=True)
        exp_out = np.exp(out - np.max(out, axis=-1, keepdims=True))
        return exp_out / np.sum(exp_out, axis=-1, keepdims=True)


# ═══════════════════════════════════════════════════════════════════════
# ARCHITECTURE B: QUANTUM FEATURE EXTRACTOR
# ═══════════════════════════════════════════════════════════════════════

class QuantumFeatureExtractorModel:
    """
    Architecture B: Input X ──> [ Quantum State Encoding & Readout ] ──>
                    Extracted Quantum Features Z ──> [ Classical Model ]
    """

    def __init__(
        self,
        num_qubits: int = 4,
        observables: Optional[List[str]] = None,
        downstream_model_name: str = "logistic_regression",
        task_type: HybridTaskType = HybridTaskType.BINARY_CLASSIFICATION,
        seed: int = 42,
    ):
        self.num_qubits = num_qubits
        self.task_type = task_type
        self.downstream_model_name = downstream_model_name.lower()
        self.seed = seed

        # 1. Classical Preprocessor
        self.preprocessor = ClassicalPreprocessingLayer(method="minmax", feature_range=(0.0, np.pi))

        # 2. Quantum Feature Extractor
        obs = observables or ([f"Z{i}" for i in range(min(num_qubits, 4))] + ["Z0Z1"])
        q_cfg = QuantumLayerConfig(
            num_qubits=num_qubits,
            layer_type="hardware_efficient",
            num_layers=1,
            rotation_gates=["ry", "rz"],
            entanglement="linear",
            observables=obs,
        )
        self.quantum_extractor = HybridQuantumLayer(q_cfg)

        # 3. Downstream Classical Model
        self.downstream_model = self._create_downstream_model()

    def _create_downstream_model(self) -> Any:
        m = self.downstream_model_name
        s = self.seed
        if self.task_type == HybridTaskType.REGRESSION:
            if m in ("ridge", "linear"):
                return Ridge(alpha=1.0, random_state=s)
            elif m in ("random_forest", "rf"):
                return RandomForestRegressor(n_estimators=50, random_state=s)
            else:
                return MLPRegressor(hidden_layer_sizes=(32,), max_iter=200, random_state=s)
        else:
            if m in ("logistic_regression", "lr"):
                return LogisticRegression(C=1.0, max_iter=200, random_state=s)
            elif m in ("linear_svm", "svm_linear"):
                return SVC(kernel="linear", C=1.0, probability=True, random_state=s)
            elif m in ("rbf_svm", "svm_rbf"):
                return SVC(kernel="rbf", C=1.0, probability=True, random_state=s)
            elif m in ("random_forest", "rf"):
                return RandomForestClassifier(n_estimators=50, random_state=s)
            else:
                return MLPClassifier(hidden_layer_sizes=(32,), max_iter=200, random_state=s)

    def extract_features(self, X: np.ndarray, training: bool = False) -> np.ndarray:
        """Transforms classical input into quantum expectation feature space."""
        X_proc = self.preprocessor.forward(X, training=training)
        return self.quantum_extractor.forward(X_proc, training=training)

    def fit(self, X: np.ndarray, y: np.ndarray) -> QuantumFeatureExtractorModel:
        """Fits preprocessor, extracts quantum features, and trains downstream model."""
        Z_train = self.extract_features(X, training=True)
        self.downstream_model.fit(Z_train, np.asarray(y))
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        Z_test = self.extract_features(X, training=False)
        return self.downstream_model.predict(Z_test)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        Z_test = self.extract_features(X, training=False)
        if hasattr(self.downstream_model, "predict_proba"):
            return self.downstream_model.predict_proba(Z_test)
        # Fallback
        preds = self.downstream_model.predict(Z_test)
        return np.column_stack([1.0 - preds, preds])


# ═══════════════════════════════════════════════════════════════════════
# ARCHITECTURE C: DEEP HYBRID NETWORK (ALTERNATING LAYERS)
# ═══════════════════════════════════════════════════════════════════════

class DeepHybridNetwork:
    """
    Architecture C: Multiple alternating classical hidden layers and quantum layers.
      X ──> [ Dense_1 ] ──> [ Quantum_1 ] ──> [ Dense_2 ] ──> [ Output ]
    """

    def __init__(self, config: Optional[HybridArchitectureConfig] = None):
        self.config = config or HybridArchitectureConfig(
            architecture_type=HybridArchitectureType.DEEP_HYBRID_NETWORK
        )
        self.pipeline = HybridPipeline(self.config)

    @property
    def total_param_count(self) -> int:
        return self.pipeline.total_param_count

    @property
    def quantum_param_count(self) -> int:
        return self.pipeline.quantum_param_count

    @property
    def classical_param_count(self) -> int:
        return self.pipeline.classical_param_count

    def get_params(self) -> np.ndarray:
        return self.pipeline.get_all_params()

    def set_params(self, params: np.ndarray) -> None:
        self.pipeline.set_all_params(params)

    def forward(self, X: np.ndarray, training: bool = True) -> np.ndarray:
        return self.pipeline.forward(X, training=training)

    def predict(self, X: np.ndarray) -> np.ndarray:
        out = self.forward(X, training=False)
        if self.config.task_type == HybridTaskType.BINARY_CLASSIFICATION:
            p = out[:, 0] if out.ndim > 1 and out.shape[1] == 1 else (out[:, 1] if out.shape[1] == 2 else out.ravel())
            return (p >= 0.5).astype(int)
        elif self.config.task_type == HybridTaskType.MULTICLASS_CLASSIFICATION:
            return np.argmax(out, axis=1)
        else:
            return out.ravel()

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        out = self.forward(X, training=False)
        if self.config.task_type == HybridTaskType.BINARY_CLASSIFICATION:
            if out.ndim == 1 or out.shape[1] == 1:
                p1 = np.clip(out.ravel(), 0.0, 1.0)
                return np.column_stack([1.0 - p1, p1])
            exp_out = np.exp(out - np.max(out, axis=1, keepdims=True))
            return exp_out / np.sum(exp_out, axis=1, keepdims=True)
        exp_out = np.exp(out - np.max(out, axis=-1, keepdims=True))
        return exp_out / np.sum(exp_out, axis=-1, keepdims=True)


# ═══════════════════════════════════════════════════════════════════════
# ARCHITECTURE D: QUANTUM KERNEL + CLASSICAL LEARNING
# ═══════════════════════════════════════════════════════════════════════

class QuantumKernelClassicalModel:
    """
    Architecture D: Reuses Phase 05.4 Quantum Fidelity Kernel to compute Gram matrices
                    and connects them to classical models (SVC, Ridge Regression, Logistic).
    """

    def __init__(
        self,
        num_qubits: int = 4,
        map_type: str = "zz",
        downstream_model_name: str = "svc",
        task_type: HybridTaskType = HybridTaskType.BINARY_CLASSIFICATION,
        seed: int = 42,
    ):
        self.num_qubits = num_qubits
        self.map_type = map_type
        self.task_type = task_type
        self.downstream_model_name = downstream_model_name.lower()
        self.seed = seed

        # Reuse Phase 05.4 Kernel Infrastructure
        fmap_cfg = FeatureMapConfig(map_type=map_type, num_qubits=num_qubits, repetitions=1)
        self.feature_map = FeatureMapFactory.create(fmap_cfg)
        self.kernel = QuantumFidelityKernel(self.feature_map, FidelityKernelConfig(mode="statevector", seed=seed))
        self.matrix_engine = KernelMatrixEngine(self.kernel)

        self.X_train_: Optional[np.ndarray] = None
        self.downstream_model = self._create_model()

    def _create_model(self) -> Any:
        m = self.downstream_model_name
        s = self.seed
        if self.task_type == HybridTaskType.REGRESSION:
            # Kernel Ridge Regression
            return Ridge(alpha=1.0, random_state=s)
        else:
            if m in ("svc", "qsvm"):
                return SVC(kernel="precomputed", C=1.0, probability=True, random_state=s)
            else:
                return LogisticRegression(C=1.0, max_iter=200, random_state=s)

    def fit(self, X: np.ndarray, y: np.ndarray) -> QuantumKernelClassicalModel:
        self.X_train_ = np.asarray(X, dtype=float)
        # Compute symmetric training Gram matrix
        K_train, _, _ = self.matrix_engine.compute_train_matrix(self.X_train_)
        self.downstream_model.fit(K_train, np.asarray(y))
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.X_train_ is None:
            raise RuntimeError("Model must be fitted before predict.")
        X_test = np.asarray(X, dtype=float)
        K_test, _, _ = self.matrix_engine.compute_test_matrix(X_test, self.X_train_)
        return self.downstream_model.predict(K_test)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.X_train_ is None:
            raise RuntimeError("Model must be fitted before predict_proba.")
        X_test = np.asarray(X, dtype=float)
        K_test, _, _ = self.matrix_engine.compute_test_matrix(X_test, self.X_train_)
        if hasattr(self.downstream_model, "predict_proba"):
            return self.downstream_model.predict_proba(K_test)
        preds = self.downstream_model.predict(K_test)
        return np.column_stack([1.0 - preds, preds])


# ═══════════════════════════════════════════════════════════════════════
# ARCHITECTURE E: HYBRID QUANTUM-CLASSICAL ENSEMBLE
# ═══════════════════════════════════════════════════════════════════════

class HybridEnsembleModel:
    """
    Architecture E: Multi-model ensemble combining predictions and probability distributions
                    across diverse quantum and classical learners with validation-tuned weights.
    """

    def __init__(
        self,
        models: Optional[List[Tuple[str, Any]]] = None,
        weights: Optional[List[float]] = None,
        voting: str = "soft",  # "soft" (probability averaging) or "hard" (majority voting)
    ):
        self.models = models or []
        self.weights = np.asarray(weights, dtype=float) if weights else None
        self.voting = voting.lower()

        if self.weights is not None:
            self.weights = self.weights / np.sum(self.weights)

    def add_model(self, name: str, model: Any) -> None:
        self.models.append((name, model))

    def fit(self, X: np.ndarray, y: np.ndarray) -> HybridEnsembleModel:
        """Trains all constituent models on training partition."""
        X_arr = np.asarray(X, dtype=float)
        y_arr = np.asarray(y)

        for name, model in self.models:
            model.fit(X_arr, y_arr)

        if self.weights is None or len(self.weights) != len(self.models):
            # Default uniform weighting
            M = len(self.models)
            self.weights = np.ones(M, dtype=float) / M

        return self

    def calibrate_weights_on_validation(
        self,
        X_val: np.ndarray,
        y_val: np.ndarray,
        task_type: HybridTaskType = HybridTaskType.BINARY_CLASSIFICATION,
    ) -> np.ndarray:
        """
        Calibrates optimal ensemble weights strictly on the validation partition (no test leakage).
        Evaluates grid search over convex simplex sum(w_i) = 1, w_i >= 0.
        """
        X_v = np.asarray(X_val, dtype=float)
        y_v = np.asarray(y_val)
        M = len(self.models)

        if M <= 1:
            self.weights = np.ones(M)
            return self.weights

        # Collect validation predictions or probabilities
        all_preds = []
        for _, model in self.models:
            if hasattr(model, "predict_proba") and self.voting == "soft":
                all_preds.append(model.predict_proba(X_v))
            else:
                p = model.predict(X_v)
                all_preds.append(np.column_stack([1.0 - p, p]) if task_type == HybridTaskType.BINARY_CLASSIFICATION else p)

        # Grid search over candidate weight combinations
        best_score = -1.0
        best_w = np.ones(M) / M

        # Generate simplex grid
        grid_steps = 11
        for w1 in np.linspace(0.1, 0.9, grid_steps):
            w = np.zeros(M)
            w[0] = w1
            w[1:] = (1.0 - w1) / (M - 1)

            # Evaluate ensemble prediction
            ens_prob = sum(w[m] * all_preds[m] for m in range(M))
            if task_type == HybridTaskType.BINARY_CLASSIFICATION:
                y_pred = (ens_prob[:, 1] >= 0.5).astype(int)
                score = accuracy_score(y_v, y_pred)
            else:
                score = accuracy_score(y_v, np.argmax(ens_prob, axis=1))

            if score > best_score:
                best_score = score
                best_w = w.copy()

        self.weights = best_w
        return self.weights

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Weighted probability average across ensemble models."""
        X_arr = np.asarray(X, dtype=float)
        M = len(self.models)
        if M == 0:
            raise RuntimeError("Ensemble contains no models.")

        total_prob = None
        for idx, (_, model) in enumerate(self.models):
            w = self.weights[idx] if self.weights is not None else (1.0 / M)
            if hasattr(model, "predict_proba"):
                prob = model.predict_proba(X_arr)
            else:
                preds = model.predict(X_arr)
                prob = np.column_stack([1.0 - preds, preds])

            if total_prob is None:
                total_prob = w * prob
            else:
                total_prob += w * prob

        return total_prob

    def predict(self, X: np.ndarray) -> np.ndarray:
        prob = self.predict_proba(X)
        if prob.ndim == 2 and prob.shape[1] == 2:
            return (prob[:, 1] >= 0.5).astype(int)
        return np.argmax(prob, axis=1)
