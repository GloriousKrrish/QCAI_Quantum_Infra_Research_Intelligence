r"""
qsvm.py - Quantum Support Vector Machine (QSVM) Classifier.

Architecture:
  Quantum Fidelity Kernel + Classical Support Vector Optimization.
  
1. Quantum Circuit Execution:
   Constructs the full symmetric Gram matrix K_train[i, j] = |<ϕ(x_i)|ϕ(x_j)>|^2
   using quantum feature maps (ZZ, IQP, Pauli, or Custom).
   
2. Classical Optimization:
   Consumes K_train via scikit-learn's `SVC(kernel="precomputed")` to solve:
     min_{α} 1/2 ∑_{i, j} α_i α_j y_i y_j K(x_i, x_j) - ∑_i α_i
     subject to: 0 ≤ α_i ≤ C and ∑_i α_i y_i = 0
     
3. Inference:
   For new sample x*, computes asymmetric test matrix K_test[*, j] = K(x*, x_j)
   and evaluates decision boundary:
     f(x*) = sign( ∑_{i \in SV} α_i y_i K(x*, x_i) + b )
"""

from __future__ import annotations
from typing import Dict, Any, Optional, Tuple, List
import time
import numpy as np
from sklearn.svm import SVC

from .config import QSVMConfig, FeatureMapConfig, FidelityKernelConfig
from .feature_map import FeatureMapFactory, BaseQuantumFeatureMap
from .fidelity_kernel import QuantumFidelityKernel
from .kernel_matrix import KernelMatrixEngine
from .kernel_validation import KernelValidationReport, KernelValidator


class QuantumSVMClassifier:
    """
    Quantum Support Vector Classifier using a precomputed quantum fidelity kernel.
    """

    def __init__(self, config: Optional[QSVMConfig] = None):
        self.config = config or QSVMConfig()
        self.feature_map: BaseQuantumFeatureMap = FeatureMapFactory.create(self.config.feature_map)
        self.fidelity_kernel = QuantumFidelityKernel(self.feature_map, self.config.kernel)
        self.matrix_engine = KernelMatrixEngine(self.fidelity_kernel)

        # Scikit-learn SVC solver
        # Platt scaling (probability=True) requires at least 5 samples per class
        self._use_probability = self.config.probability
        self.svc: Optional[SVC] = None

        # Trained model artifacts
        self.X_train_: Optional[np.ndarray] = None
        self.y_train_: Optional[np.ndarray] = None
        self.classes_: Optional[np.ndarray] = None
        self.K_train_: Optional[np.ndarray] = None
        self.validation_report_: Optional[KernelValidationReport] = None
        self.telemetry_: Dict[str, Any] = {}

    @property
    def num_support_vectors(self) -> int:
        if self.svc is None or not hasattr(self.svc, "support_"):
            return 0
        return len(self.svc.support_)

    @property
    def support_vector_indices(self) -> np.ndarray:
        if self.svc is None or not hasattr(self.svc, "support_"):
            return np.array([], dtype=int)
        return self.svc.support_

    def fit(self, X: np.ndarray, y: np.ndarray) -> QuantumSVMClassifier:
        """
        Trains QSVM by computing the quantum Gram matrix and fitting the classical SVC.
        """
        t_start = time.perf_counter()
        X_arr = np.asarray(X, dtype=float)
        y_arr = np.asarray(y)

        self.X_train_ = X_arr
        self.y_train_ = y_arr
        self.classes_ = np.unique(y_arr)
        N = len(X_arr)

        # 1. Compute Quantum Gram Matrix
        K_train, report, matrix_tel = self.matrix_engine.compute_train_matrix(
            X_arr, regularize_if_needed=self.config.regularize_kernel
        )
        self.K_train_ = K_train
        self.validation_report_ = report

        # 2. Instantiate and fit classical SVC with precomputed kernel
        # Disable probability scaling if sample count is too low for 5-fold CV
        prob_flag = self._use_probability and (N >= 6) and (len(self.classes_) >= 2)
        self.svc = SVC(
            C=self.config.C,
            kernel="precomputed",
            class_weight=self.config.class_weight,
            decision_function_shape=self.config.decision_function_shape,
            probability=prob_flag,
            random_state=self.config.kernel.seed,
        )

        t_opt_start = time.perf_counter()
        self.svc.fit(K_train, y_arr)
        opt_time_ms = (time.perf_counter() - t_opt_start) * 1000.0

        total_time_ms = (time.perf_counter() - t_start) * 1000.0
        self.telemetry_ = {
            "kernel_build_time_ms": matrix_tel["elapsed_ms"],
            "svm_opt_time_ms": round(opt_time_ms, 2),
            "total_fit_time_ms": round(total_time_ms, 2),
            "num_support_vectors": len(self.svc.support_),
            "support_vector_ratio": round(float(len(self.svc.support_) / N), 4),
            "circuit_evaluations": matrix_tel["circuit_evaluations"],
            "unique_pairs_computed": matrix_tel["unique_pairs_evaluated"],
            "cache_stats": matrix_tel["cache_stats"],
        }

        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predicts classes for input samples X using test-to-training kernel matrix.
        """
        if self.svc is None or self.X_train_ is None:
            raise RuntimeError("Model must be fitted before predict() can be called.")

        X_arr = np.asarray(X, dtype=float)
        # Compute rectangular test-train kernel matrix: K_test[i, j] = K(x_test_i, x_train_j)
        K_test, _, _ = self.matrix_engine.compute_test_matrix(X_arr, self.X_train_)
        return self.svc.predict(K_test)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Predicts class probability distributions for input samples X.
        """
        if self.svc is None or self.X_train_ is None:
            raise RuntimeError("Model must be fitted before predict_proba() can be called.")

        X_arr = np.asarray(X, dtype=float)
        K_test, _, _ = self.matrix_engine.compute_test_matrix(X_arr, self.X_train_)

        if self.svc.probability:
            return self.svc.predict_proba(K_test)
        else:
            # Fallback to sigmoid of decision function if probability was disabled
            df = self.svc.decision_function(K_test)
            if df.ndim == 1:
                prob_1 = 1.0 / (1.0 + np.exp(-np.clip(df, -50, 50)))
                return np.column_stack([1.0 - prob_1, prob_1])
            else:
                # Softmax over decision scores
                exp_df = np.exp(df - np.max(df, axis=1, keepdims=True))
                return exp_df / np.sum(exp_df, axis=1, keepdims=True)

    def decision_function(self, X: np.ndarray) -> np.ndarray:
        """
        Evaluates distance of samples to the separating hyperplane.
        """
        if self.svc is None or self.X_train_ is None:
            raise RuntimeError("Model must be fitted before decision_function() can be called.")

        X_arr = np.asarray(X, dtype=float)
        K_test, _, _ = self.matrix_engine.compute_test_matrix(X_arr, self.X_train_)
        return self.svc.decision_function(K_test)

    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """Computes mean classification accuracy."""
        preds = self.predict(X)
        return float(np.mean(preds == np.asarray(y)))
