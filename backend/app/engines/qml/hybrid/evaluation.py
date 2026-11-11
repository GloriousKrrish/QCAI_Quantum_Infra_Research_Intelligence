"""
evaluation.py - Comprehensive Scientific Evaluation Metrics for Hybrid Learning.

Evaluates classification and regression metrics with fair reporting, confusion matrices,
and residual error distributions.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
import numpy as np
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


def evaluate_hybrid_predictions(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_proba: Optional[np.ndarray] = None,
    task_type: str = "binary_classification",
) -> Dict[str, Any]:
    """
    Evaluates appropriate metrics depending on whether task is classification or regression.
    """
    y_t = np.asarray(y_true)
    y_p = np.asarray(y_pred)

    if task_type in ("binary_classification", "multiclass_classification"):
        is_binary = task_type == "binary_classification" or len(np.unique(y_t)) <= 2
        avg = "binary" if is_binary else "macro"

        acc = float(accuracy_score(y_t, y_p))
        prec = float(precision_score(y_t, y_p, average=avg, zero_division=0))
        rec = float(recall_score(y_t, y_p, average=avg, zero_division=0))
        f1 = float(f1_score(y_t, y_p, average=avg, zero_division=0))
        cm = confusion_matrix(y_t, y_p).tolist()

        roc_auc = None
        if y_proba is not None and is_binary:
            try:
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
    else:
        # Continuous regression metrics
        y_tf = y_t.astype(float).ravel()
        y_pf = y_p.astype(float).ravel()

        mse = float(mean_squared_error(y_tf, y_pf))
        mae = float(mean_absolute_error(y_tf, y_pf))
        rmse = float(np.sqrt(mse))
        r2 = float(r2_score(y_tf, y_pf))

        return {
            "mse": round(mse, 4),
            "mae": round(mae, 4),
            "rmse": round(rmse, 4),
            "r2_score": round(r2, 4),
        }

