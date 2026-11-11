"""
cross_validation.py - Leakage-Free Cross-Validation Engine for QML Pipelines.

Phase 05.6 Scientific Validation:
Implements Stratified K-Fold and K-Fold cross validation where all scalers,
preprocessors, and dimension reductions are strictly fitted on the training folds.
"""

from __future__ import annotations
import time
from typing import List, Dict, Any, Optional
import numpy as np
from sklearn.model_selection import StratifiedKFold, KFold

from .config import CrossValidationConfig
from .schemas import CrossValidationResponse, FoldMetricRecord
from .statistical_tests import compute_distribution_summary
from .model_factory import ResearchModelFactory
from backend.app.engines.qml.kernels.datasets import QuantumKernelDatasetLibrary


class ResearchCrossValidationEngine:
    """
    Executes cross-validation protocols with zero data leakage.
    """

    @classmethod
    def run_cross_validation(
        cls,
        config: Optional[CrossValidationConfig] = None,
    ) -> CrossValidationResponse:
        """
        Executes K-fold cross-validation and records fold-level and distribution statistics.
        """
        cfg = config or CrossValidationConfig()

        # 1. Load full unpartitioned dataset
        ds = QuantumKernelDatasetLibrary.load_dataset(
            name=cfg.dataset_name,
            n_samples=cfg.sample_count,
            seed=cfg.seed,
        )

        X = ds.X
        y = np.concatenate([ds.y_train, ds.y_test])

        N = len(X)
        k_splits = max(2, min(cfg.n_splits, N // 2))

        # 2. Select CV Splitter
        is_classification = ds.task_type in ("binary_classification", "multiclass_classification")
        if is_classification and cfg.stratified:
            # Check minimum samples per class
            classes, counts = np.unique(y, return_counts=True)
            min_class_count = int(np.min(counts))
            k_splits = max(2, min(k_splits, min_class_count))
            splitter = StratifiedKFold(n_splits=k_splits, shuffle=True, random_state=cfg.seed)
            folds_iter = splitter.split(X, y)
        else:
            splitter = KFold(n_splits=k_splits, shuffle=True, random_state=cfg.seed)
            folds_iter = splitter.split(X, y)

        folds_records: List[FoldMetricRecord] = []
        train_metrics: List[float] = []
        val_metrics: List[float] = []

        # 3. Fold Execution Loop
        fold_idx = 1
        for train_idx, val_idx in folds_iter:
            X_tr, y_tr = X[train_idx], y[train_idx]
            X_v, y_v = X[val_idx], y[val_idx]

            res = ResearchModelFactory.train_and_evaluate(
                model_family=cfg.model_family.value if hasattr(cfg.model_family, "value") else str(cfg.model_family),
                X_train=X_tr,
                y_train=y_tr,
                X_test=X_v,
                y_test=y_v,
                task_type=ds.task_type,
                seed=cfg.seed + fold_idx,
                max_iter=cfg.max_iter,
                learning_rate=cfg.learning_rate,
            )

            rec = FoldMetricRecord(
                fold=fold_idx,
                train_size=len(X_tr),
                val_size=len(X_v),
                train_metric=res["train_metric"],
                val_metric=res["test_metric"],
                train_time_ms=res["fit_time_ms"],
                circuit_evaluations=res["circuit_evaluations"],
            )
            folds_records.append(rec)
            train_metrics.append(res["train_metric"])
            val_metrics.append(res["test_metric"])
            fold_idx += 1

        tr_dist = compute_distribution_summary(train_metrics)
        val_dist = compute_distribution_summary(val_metrics)

        summary = (
            f"{k_splits}-Fold Cross-Validation on {ds.name} ({ds.provenance}) with model '{cfg.model_family}'. "
            f"Mean Validation Metric: {val_dist.mean:.4f} ± {val_dist.std:.4f} "
            f"(Median: {val_dist.median:.4f}, 95% CI: [{val_dist.ci_lower_95:.4f}, {val_dist.ci_upper_95:.4f}]). "
            f"Mean Training Metric: {tr_dist.mean:.4f} ± {tr_dist.std:.4f}. "
            f"Generalization Gap: {tr_dist.mean - val_dist.mean:+.4f}. "
            f"Zero data leakage: preprocessors and transformations fitted strictly within each training fold."
        )

        return CrossValidationResponse(
            experiment_id=f"cv_{time.strftime('%Y%m%d_%H%M%S')}",
            dataset_name=ds.name,
            dataset_provenance=ds.provenance,
            model_family=cfg.model_family.value if hasattr(cfg.model_family, "value") else str(cfg.model_family),
            n_splits=k_splits,
            folds=folds_records,
            train_distribution=tr_dist,
            val_distribution=val_dist,
            data_leakage_prevented=True,
            scientific_summary=summary,
        )

