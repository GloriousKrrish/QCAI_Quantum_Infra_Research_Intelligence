"""
evaluation.py - Evaluation Metrics & Classical Baseline Benchmarking Suite for QSVM.

Fair Comparative Benchmarking Suite:
Evaluates Quantum Support Vector Machine (precomputed quantum fidelity kernel)
alongside 6 classical Scikit-Learn classifiers on identical train/test splits:
  1. Quantum Support Vector Machine (QSVM - Precomputed Fidelity Kernel)
  2. Support Vector Machine (Linear Kernel)
  3. Support Vector Machine (Radial Basis Function / RBF Kernel)
  4. Support Vector Machine (Polynomial Kernel, degree=3)
  5. Logistic Regression (L2 Regularized)
  6. Random Forest Classifier (Ensemble Decision Trees)
  7. Multi-Layer Perceptron (MLP Neural Network)
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional, Tuple
import time
import numpy as np
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
)

from .datasets import QuantumKernelDataset
from .qsvm import QuantumSVMClassifier
from .alignment import compute_kernel_target_alignment


def evaluate_classification_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_proba: Optional[np.ndarray] = None,
    task_type: str = "binary_classification",
) -> Dict[str, Any]:
    """Computes comprehensive classification metrics."""
    y_t = np.asarray(y_true)
    y_p = np.asarray(y_pred)

    acc = float(accuracy_score(y_t, y_p))
    is_binary = task_type == "binary_classification" or len(np.unique(y_t)) <= 2

    avg_mode = "binary" if is_binary else "macro"
    prec = float(precision_score(y_t, y_p, average=avg_mode, zero_division=0))
    rec = float(recall_score(y_t, y_p, average=avg_mode, zero_division=0))
    f1 = float(f1_score(y_t, y_p, average=avg_mode, zero_division=0))
    cm = confusion_matrix(y_t, y_p).tolist()

    roc_auc = None
    if y_proba is not None and is_binary:
        try:
            # probability for class 1
            p1 = y_proba[:, 1] if y_proba.ndim > 1 and y_proba.shape[1] == 2 else y_proba.ravel()
            roc_auc = float(roc_auc_score(y_t, p1))
        except Exception:
            roc_auc = None

    return {
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "roc_auc": round(roc_auc, 4) if roc_auc is not None else None,
        "confusion_matrix": cm,
    }


class QuantumKernelBenchmarkSuite:
    """
    Executes fair classical vs quantum benchmarks on identical data splits.
    """

    @classmethod
    def run_benchmark(
        cls,
        qsvm: QuantumSVMClassifier,
        dataset: QuantumKernelDataset,
        seed: int = 42,
    ) -> Dict[str, Any]:
        """
        Executes head-to-head comparison across 7 classifiers on identical splits.
        """
        X_tr, y_tr = dataset.X_train, dataset.y_train
        X_te, y_te = dataset.X_test, dataset.y_test
        task = dataset.task_type

        benchmark_models: List[Dict[str, Any]] = []

        # ── 1. Evaluate Quantum SVM ────────────────────────────────────
        t0_q_fit = time.perf_counter()
        qsvm.fit(X_tr, y_tr)
        q_fit_ms = (time.perf_counter() - t0_q_fit) * 1000.0

        t0_q_inf = time.perf_counter()
        q_preds = qsvm.predict(X_te)
        q_inf_ms = (time.perf_counter() - t0_q_inf) * 1000.0

        q_proba = None
        try:
            q_proba = qsvm.predict_proba(X_te)
        except Exception:
            pass

        q_metrics = evaluate_classification_metrics(y_te, q_preds, q_proba, task)
        alignment_score = compute_kernel_target_alignment(qsvm.K_train_, y_tr)

        benchmark_models.append({
            "model_name": f"Quantum SVM ({qsvm.feature_map.name.upper()})",
            "model_family": "Quantum",
            "kernel_type": f"Fidelity Kernel ({qsvm.config.kernel.mode})",
            "accuracy": q_metrics["accuracy"],
            "precision": q_metrics["precision"],
            "recall": q_metrics["recall"],
            "f1_score": q_metrics["f1_score"],
            "roc_auc": q_metrics["roc_auc"],
            "training_time_ms": round(q_fit_ms, 2),
            "inference_time_ms": round(q_inf_ms, 2),
            "circuit_evaluations": qsvm.telemetry_.get("circuit_evaluations", 0),
        })

        # ── 2. Classical Baselines ────────────────────────────────────
        classical_configs = [
            ("Linear SVM", SVC(kernel="linear", C=qsvm.config.C, probability=True, random_state=seed), "Linear Kernel"),
            ("RBF SVM", SVC(kernel="rbf", C=qsvm.config.C, probability=True, random_state=seed), "RBF Kernel (Gaussian)"),
            ("Polynomial SVM", SVC(kernel="poly", degree=3, C=qsvm.config.C, probability=True, random_state=seed), "Polynomial (d=3)"),
            ("Logistic Regression", LogisticRegression(max_iter=300, random_state=seed), "Sigmoid / Logit"),
            ("Random Forest", RandomForestClassifier(n_estimators=40, random_state=seed), "Ensemble Trees"),
            ("Multi-Layer Perceptron (MLP)", MLPClassifier(hidden_layer_sizes=(16,), max_iter=300, random_state=seed), "Neural Network (16 ReLU)"),
        ]

        for name, clf, k_type in classical_configs:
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

            c_metrics = evaluate_classification_metrics(y_te, preds, proba, task)

            benchmark_models.append({
                "model_name": name,
                "model_family": "Classical",
                "kernel_type": k_type,
                "accuracy": c_metrics["accuracy"],
                "precision": c_metrics["precision"],
                "recall": c_metrics["recall"],
                "f1_score": c_metrics["f1_score"],
                "roc_auc": c_metrics["roc_auc"],
                "training_time_ms": round(tr_ms, 2),
                "inference_time_ms": round(inf_ms, 2),
                "circuit_evaluations": 0,
            })

        best_classical = max(benchmark_models[1:], key=lambda m: m["accuracy"])
        q_acc = q_metrics["accuracy"]
        c_acc = best_classical["accuracy"]

        summary = (
            f"Benchmark completed on {dataset.name} ({dataset.provenance}). "
            f"Quantum SVM achieved {q_acc * 100:.1f}% accuracy with kernel alignment A={alignment_score:.3f}. "
            f"Top classical model ({best_classical['model_name']}) achieved {c_acc * 100:.1f}% accuracy. "
            f"Simulated locally on classical CPU via Qiskit Aer. No quantum advantage is claimed."
        )

        return {
            "dataset_name": dataset.name,
            "dataset_provenance": dataset.provenance,
            "sample_count": dataset.num_samples,
            "feature_count": dataset.num_features,
            "test_split": float(len(X_te) / dataset.num_samples),
            "models": benchmark_models,
            "kernel_alignment": round(alignment_score, 4),
            "comparison_summary": summary,
            "hardware_disclaimer": (
                "QSVM training and inference are executed locally using classical CPU simulation via Qiskit Aer. "
                "No physical quantum processing unit (QPU) was accessed, and no quantum advantage is claimed."
            ),
        }

