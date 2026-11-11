"""
model_factory.py - Unified Model Instantiation and Evaluation Factory for Research Studies.

Provides standardized training, inference, and resource telemetry tracking across
classical, pure quantum, and hybrid quantum architectures.
"""

from __future__ import annotations
import time
from typing import Dict, Any, Tuple, Optional
import numpy as np
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.metrics import accuracy_score, f1_score, r2_score

from .config import ModelFamily
from backend.app.engines.qml.hybrid import (
    ClassicalToQuantumClassifier,
    QuantumFeatureExtractorModel,
    DeepHybridNetwork,
    QuantumKernelClassicalModel,
    HybridEnsembleModel,
    HybridTrainer,
    HybridTrainingConfig,
    HybridArchitectureConfig,
    HybridArchitectureType,
    HybridTaskType,
)
from backend.app.engines.qml.kernels.qsvm import QuantumSVMClassifier
from backend.app.engines.qml.kernels.config import QSVMConfig, FeatureMapConfig


class ResearchModelFactory:
    """
    Standardized factory for creating, training, and evaluating models in research studies.
    """

    @classmethod
    def train_and_evaluate(
        cls,
        model_family: str,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_test: np.ndarray,
        y_test: np.ndarray,
        task_type: str = "binary_classification",
        seed: int = 42,
        max_iter: int = 20,
        learning_rate: float = 0.05,
    ) -> Dict[str, Any]:
        """
        Fits a model on (X_train, y_train) and evaluates on (X_test, y_test).
        Returns metrics, elapsed time, and circuit evaluations.
        """
        t0 = time.perf_counter()
        m_family = model_family.lower()
        circuit_evals = 0
        converged = True

        in_dim = X_train.shape[1]
        n_q = min(in_dim, 4)

        if m_family in ("hybrid_arch_a", "classical_to_quantum"):
            arch_cfg = HybridArchitectureConfig(
                architecture_type=HybridArchitectureType.CLASSICAL_TO_QUANTUM,
                task_type=HybridTaskType(task_type),
                input_dim=in_dim,
                output_dim=2 if task_type == "binary_classification" else 1,
            )
            model = ClassicalToQuantumClassifier(arch_cfg)
            trainer = HybridTrainer(
                model.pipeline,
                HybridTrainingConfig(max_iter=max_iter, learning_rate=learning_rate, seed=seed),
            )
            train_res = trainer.fit(X_train, y_train)
            circuit_evals = train_res["circuit_evaluations_count"]
            y_pred_tr = model.predict(X_train)
            y_pred_te = model.predict(X_test)

        elif m_family in ("hybrid_arch_b", "quantum_feature_extractor"):
            model = QuantumFeatureExtractorModel(
                num_qubits=n_q,
                downstream_model_name="logistic_regression",
                task_type=HybridTaskType(task_type),
                seed=seed,
            )
            model.fit(X_train, y_train)
            circuit_evals = model.quantum_extractor.circuit_evaluations_count
            y_pred_tr = model.predict(X_train)
            y_pred_te = model.predict(X_test)

        elif m_family in ("hybrid_arch_d", "quantum_kernel_classical"):
            model = QuantumKernelClassicalModel(
                num_qubits=n_q,
                map_type="zz",
                downstream_model_name="svc",
                task_type=HybridTaskType(task_type),
                seed=seed,
            )
            model.fit(X_train, y_train)
            circuit_evals = model.matrix_engine.circuit_evaluations_count
            y_pred_tr = model.predict(X_train)
            y_pred_te = model.predict(X_test)

        elif m_family in ("hybrid_arch_e", "hybrid_ensemble"):
            rf = RandomForestClassifier(n_estimators=20, random_state=seed)
            lr = LogisticRegression(C=1.0, random_state=seed)
            model = HybridEnsembleModel(models=[("rf", rf), ("lr", lr)])
            model.fit(X_train, y_train)
            y_pred_tr = model.predict(X_train)
            y_pred_te = model.predict(X_test)

        elif m_family in ("quantum_qsvm", "qsvm"):
            cfg = QSVMConfig(
                feature_map=FeatureMapConfig(map_type="zz", num_qubits=n_q, repetitions=1),
                c_parameter=1.0,
                seed=seed,
            )
            model = QuantumSVMClassifier(cfg)
            fit_res = model.fit(X_train, y_train)
            circuit_evals = fit_res.circuit_evaluations_count
            y_pred_tr = model.predict(X_train)
            y_pred_te = model.predict(X_test)

        elif m_family in ("classical_logistic", "logistic"):
            model = LogisticRegression(C=1.0, max_iter=200, random_state=seed)
            model.fit(X_train, y_train)
            y_pred_tr = model.predict(X_train)
            y_pred_te = model.predict(X_test)

        elif m_family in ("classical_svm_linear", "svm_linear"):
            model = SVC(kernel="linear", C=1.0, random_state=seed)
            model.fit(X_train, y_train)
            y_pred_tr = model.predict(X_train)
            y_pred_te = model.predict(X_test)

        elif m_family in ("classical_svm_rbf", "svm_rbf"):
            model = SVC(kernel="rbf", C=1.0, random_state=seed)
            model.fit(X_train, y_train)
            y_pred_tr = model.predict(X_train)
            y_pred_te = model.predict(X_test)

        elif m_family in ("classical_random_forest", "random_forest", "rf"):
            model = RandomForestClassifier(n_estimators=30, random_state=seed)
            model.fit(X_train, y_train)
            y_pred_tr = model.predict(X_train)
            y_pred_te = model.predict(X_test)

        elif m_family in ("classical_mlp", "mlp"):
            model = MLPClassifier(hidden_layer_sizes=(32,), max_iter=150, random_state=seed)
            model.fit(X_train, y_train)
            y_pred_tr = model.predict(X_train)
            y_pred_te = model.predict(X_test)

        else:
            # Fallback to Logistic Regression
            model = LogisticRegression(C=1.0, max_iter=200, random_state=seed)
            model.fit(X_train, y_train)
            y_pred_tr = model.predict(X_train)
            y_pred_te = model.predict(X_test)

        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        if task_type == "regression":
            tr_metric = float(r2_score(y_train, y_pred_tr))
            te_metric = float(r2_score(y_test, y_pred_te))
        else:
            tr_metric = float(accuracy_score(y_train, y_pred_tr))
            te_metric = float(accuracy_score(y_test, y_pred_te))

        return {
            "train_metric": round(tr_metric, 4),
            "test_metric": round(te_metric, 4),
            "fit_time_ms": round(elapsed_ms, 2),
            "circuit_evaluations": circuit_evals,
            "converged": converged,
            "y_pred_test": y_pred_te,
        }

