"""
evaluation.py - Evaluation Metrics & Classical Baseline Benchmarking Suite.

Provides standardized, fair comparisons between Quantum Neural Networks (QNN)
and classical machine learning baselines across:
  - Binary Classification
  - Multiclass Classification
  - Continuous Regression
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional, Tuple
import time
import numpy as np
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.svm import SVC, SVR
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    mean_squared_error,
    mean_absolute_error,
    r2_score,
)

from .datasets import QNNDataset
from .hybrid_network import HybridQNNNetwork
from .trainer import QNNTrainer


def evaluate_qnn_predictions(
    task_type: str,
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_proba: Optional[np.ndarray] = None,
) -> Dict[str, Any]:
    """Computes comprehensive metrics according to task type."""
    y_t = np.asarray(y_true)
    y_p = np.asarray(y_pred)

    if task_type == "binary_classification":
        acc = float(accuracy_score(y_t, y_p))
        prec = float(precision_score(y_t, y_p, zero_division=0))
        rec = float(recall_score(y_t, y_p, zero_division=0))
        f1 = float(f1_score(y_t, y_p, zero_division=0))

        roc_auc = None
        if y_proba is not None:
            try:
                # proba for class 1
                p1 = y_proba[:, 1] if y_proba.ndim > 1 and y_proba.shape[1] == 2 else y_proba.ravel()
                roc_auc = float(roc_auc_score(y_t, p1))
            except Exception:
                roc_auc = None

        cm = confusion_matrix(y_t, y_p).tolist()

        return {
            "task_type": "binary_classification",
            "primary_metric_name": "accuracy",
            "primary_metric": acc,
            "accuracy": acc,
            "precision": prec,
            "recall": rec,
            "f1": f1,
            "roc_auc": roc_auc,
            "confusion_matrix": cm,
        }

    elif task_type == "multiclass_classification":
        acc = float(accuracy_score(y_t, y_p))
        prec = float(precision_score(y_t, y_p, average="macro", zero_division=0))
        rec = float(recall_score(y_t, y_p, average="macro", zero_division=0))
        f1 = float(f1_score(y_t, y_p, average="macro", zero_division=0))
        cm = confusion_matrix(y_t, y_p).tolist()

        return {
            "task_type": "multiclass_classification",
            "primary_metric_name": "accuracy",
            "primary_metric": acc,
            "accuracy": acc,
            "precision_macro": prec,
            "recall_macro": rec,
            "f1_macro": f1,
            "confusion_matrix": cm,
        }

    elif task_type == "regression":
        mse = float(mean_squared_error(y_t, y_p))
        rmse = float(np.sqrt(mse))
        mae = float(mean_absolute_error(y_t, y_p))
        r2 = float(r2_score(y_t, y_p))

        return {
            "task_type": "regression",
            "primary_metric_name": "r2",
            "primary_metric": r2,
            "mse": mse,
            "rmse": rmse,
            "mae": mae,
            "r2": r2,
        }

    return {"primary_metric": 0.0}


class QNNBenchmarkSuite:
    """
    Executes fair classical vs quantum benchmarks on identical data splits.
    """

    @classmethod
    def run_benchmark(
        cls,
        qnn_network: HybridQNNNetwork,
        dataset: QNNDataset,
        qnn_trainer: Optional[QNNTrainer] = None,
        seed: int = 42,
    ) -> Dict[str, Any]:
        """
        Trains and evaluates QNN alongside classical baselines:
          Classification: LogisticRegression, Linear SVM, RBF SVM, RandomForest, MLP
          Regression: Ridge, Linear SVR, RBF SVR, RandomForest, MLP
        """
        task = dataset.task_type
        X_tr, y_tr = dataset.X_train, dataset.y_train
        X_te, y_te = dataset.X_test, dataset.y_test

        benchmark_models: List[Dict[str, Any]] = []

        # ── 1. Evaluate Quantum Neural Network ────────────────────────
        t0_q_train = time.perf_counter()
        if qnn_trainer is not None:
            train_res = qnn_trainer.fit(X_tr, y_tr, X_val=X_te, y_val=y_te)
            qnn_train_time_ms = train_res.total_training_time_ms
            qnn_loss = train_res.final_train_loss
        else:
            qnn_train_time_ms = 0.0
            qnn_loss = 0.0

        t0_q_inf = time.perf_counter()
        qnn_preds = qnn_network.predict(X_te)
        qnn_proba = qnn_network.predict_proba(X_te) if task != "regression" else None
        qnn_inf_time_ms = (time.perf_counter() - t0_q_inf) * 1000.0

        qnn_eval = evaluate_qnn_predictions(task, y_te, qnn_preds, qnn_proba)
        benchmark_models.append({
            "model_name": f"Hybrid QNN ({qnn_network.config.quantum_layers[0].layer_type})",
            "model_family": "Quantum",
            "primary_metric": qnn_eval["primary_metric"],
            "primary_metric_name": qnn_eval["primary_metric_name"],
            "loss": qnn_loss,
            "additional_metrics": {k: v for k, v in qnn_eval.items() if isinstance(v, (int, float))},
            "training_time_ms": round(qnn_train_time_ms, 2),
            "inference_time_ms": round(qnn_inf_time_ms, 2),
        })

        # ── 2. Classical Baselines ────────────────────────────────────
        classical_configs = []
        if task in ("binary_classification", "multiclass_classification"):
            classical_configs = [
                ("Logistic Regression", LogisticRegression(random_state=seed, max_iter=200)),
                ("Support Vector Machine (Linear)", SVC(kernel="linear", probability=True, random_state=seed)),
                ("Support Vector Machine (RBF)", SVC(kernel="rbf", probability=True, random_state=seed)),
                ("Random Forest Classifier", RandomForestClassifier(n_estimators=30, random_state=seed)),
                ("Multi-Layer Perceptron (MLP)", MLPClassifier(hidden_layer_sizes=(16,), max_iter=200, random_state=seed)),
            ]
        else:
            classical_configs = [
                ("Ridge Regression", Ridge(random_state=seed)),
                ("Support Vector Regressor (Linear)", SVR(kernel="linear")),
                ("Support Vector Regressor (RBF)", SVR(kernel="rbf")),
                ("Random Forest Regressor", RandomForestRegressor(n_estimators=30, random_state=seed)),
                ("Multi-Layer Perceptron Regressor", MLPRegressor(hidden_layer_sizes=(16,), max_iter=200, random_state=seed)),
            ]

        for name, clf in classical_configs:
            t0 = time.perf_counter()
            clf.fit(X_tr, y_tr)
            tr_ms = (time.perf_counter() - t0) * 1000.0

            t1 = time.perf_counter()
            preds = clf.predict(X_te)
            inf_ms = (time.perf_counter() - t1) * 1000.0

            proba = None
            if hasattr(clf, "predict_proba"):
                try:
                    proba = clf.predict_proba(X_te)
                except Exception:
                    proba = None

            eval_res = evaluate_qnn_predictions(task, y_te, preds, proba)
            loss_val = float(mean_squared_error(y_te, preds)) if task == "regression" else (1.0 - eval_res["primary_metric"])

            benchmark_models.append({
                "model_name": name,
                "model_family": "Classical",
                "primary_metric": eval_res["primary_metric"],
                "primary_metric_name": eval_res["primary_metric_name"],
                "loss": round(loss_val, 4),
                "additional_metrics": {k: v for k, v in eval_res.items() if isinstance(v, (int, float))},
                "training_time_ms": round(tr_ms, 2),
                "inference_time_ms": round(inf_ms, 2),
            })

        # Generate honest comparison summary
        best_classical = max(benchmark_models[1:], key=lambda m: m["primary_metric"])
        qnn_res = benchmark_models[0]
        q_score = qnn_res["primary_metric"]
        c_score = best_classical["primary_metric"]
        metric_lbl = qnn_res["primary_metric_name"]

        summary = (
            f"Benchmark completed on {dataset.name} ({dataset.provenance}). "
            f"Hybrid QNN achieved {metric_lbl}={q_score:.3f}. "
            f"Top classical model ({best_classical['model_name']}) achieved {metric_lbl}={c_score:.3f}. "
            f"All experiments executed via local CPU simulation; no quantum advantage is claimed."
        )

        return {
            "task_type": task,
            "dataset_name": dataset.name,
            "dataset_provenance": dataset.provenance,
            "sample_count": dataset.num_samples,
            "feature_count": dataset.num_features,
            "test_split": float(len(X_te) / dataset.num_samples),
            "models": benchmark_models,
            "comparison_summary": summary,
            "hardware_disclaimer": (
                "VQC and QNN simulation run on local classical CPU via Qiskit Aer. "
                "Results reflect classical simulation of parameterized quantum circuits."
            ),
        }

