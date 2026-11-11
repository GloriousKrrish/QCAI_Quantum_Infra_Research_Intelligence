"""
statistical_comparator.py - Head-to-Head Model Statistical Comparison Engine.

Phase 05.6 Scientific Validation:
Executes paired multi-seed evaluations of Model A vs Model B on identical splits,
performing paired hypothesis testing, effect size estimation, and multiple-comparison correction.
"""

from __future__ import annotations
import time
from typing import List, Dict, Any, Optional
import numpy as np

from .config import StatisticalComparisonConfig, StatisticalTestType, CorrectionMethod
from .schemas import StatisticalComparisonResponse, ComparisonTestResult
from .statistical_tests import (
    compare_paired_models,
    run_mcnemar_test,
    apply_pvalue_corrections,
)
from .model_factory import ResearchModelFactory
from backend.app.engines.qml.kernels.datasets import QuantumKernelDatasetLibrary


class StatisticalComparisonEngine:
    """
    Executes paired head-to-head hypothesis tests between two machine learning models.
    """

    @classmethod
    def compare_models(
        cls,
        config: Optional[StatisticalComparisonConfig] = None,
    ) -> StatisticalComparisonResponse:
        """
        Runs repeated paired evaluations on identical splits and computes hypothesis test metrics.
        """
        cfg = config or StatisticalComparisonConfig()
        n_evals = max(5, cfg.n_evaluations)

        scores_a: List[float] = []
        scores_b: List[float] = []
        all_y_true: List[np.ndarray] = []
        all_y_pred_a: List[np.ndarray] = []
        all_y_pred_b: List[np.ndarray] = []

        ref_ds = QuantumKernelDatasetLibrary.load_dataset(
            name=cfg.dataset_name,
            n_samples=cfg.sample_count,
            seed=cfg.base_seed,
        )

        model_a_str = cfg.model_a.value if hasattr(cfg.model_a, "value") else str(cfg.model_a)
        model_b_str = cfg.model_b.value if hasattr(cfg.model_b, "value") else str(cfg.model_b)

        for i in range(n_evals):
            current_seed = cfg.base_seed + i * 17
            ds = QuantumKernelDatasetLibrary.load_dataset(
                name=cfg.dataset_name,
                n_samples=cfg.sample_count,
                test_size=0.3,
                seed=current_seed,
            )

            # Evaluate Model A
            res_a = ResearchModelFactory.train_and_evaluate(
                model_family=model_a_str,
                X_train=ds.X_train,
                y_train=ds.y_train,
                X_test=ds.X_test,
                y_test=ds.y_test,
                task_type=ds.task_type,
                seed=current_seed,
            )
            scores_a.append(res_a["test_metric"])
            all_y_pred_a.append(res_a["y_pred_test"])

            # Evaluate Model B on strictly identical data split
            res_b = ResearchModelFactory.train_and_evaluate(
                model_family=model_b_str,
                X_train=ds.X_train,
                y_train=ds.y_train,
                X_test=ds.X_test,
                y_test=ds.y_test,
                task_type=ds.task_type,
                seed=current_seed,
            )
            scores_b.append(res_b["test_metric"])
            all_y_pred_b.append(res_b["y_pred_test"])
            all_y_true.append(ds.y_test)

        # 1. Primary paired comparison test (Wilcoxon or Paired t-test)
        primary_res = compare_paired_models(
            scores_a=scores_a,
            scores_b=scores_b,
            metric_name="Accuracy" if ref_ds.task_type != "regression" else "R2",
            test_type=cfg.test_type,
            alpha=1.0 - cfg.confidence_level,
        )

        test_results: List[ComparisonTestResult] = [primary_res]

        # 2. McNemar's test on concatenated predictions if binary classification
        if ref_ds.task_type == "binary_classification":
            concat_yt = np.concatenate(all_y_true)
            concat_ya = np.concatenate(all_y_pred_a)
            concat_yb = np.concatenate(all_y_pred_b)

            stat_mcn, pval_mcn, is_sig_mcn, warn_mcn = run_mcnemar_test(
                y_true=concat_yt,
                y_pred_a=concat_ya,
                y_pred_b=concat_yb,
                alpha=1.0 - cfg.confidence_level,
            )

            mcn_res = ComparisonTestResult(
                metric_name="Contingency Discordance",
                model_a_mean=primary_res.model_a_mean,
                model_b_mean=primary_res.model_b_mean,
                mean_difference=primary_res.mean_difference,
                test_type="McNemar Contingency Test",
                test_statistic=round(stat_mcn, 4),
                p_value=round(pval_mcn, 6),
                significant_at_alpha=is_sig_mcn,
                alpha=1.0 - cfg.confidence_level,
                effect_size_name="Odds Ratio",
                effect_size_value=1.0,
                confidence_interval=primary_res.confidence_interval,
                sample_size_warning=warn_mcn,
            )
            test_results.append(mcn_res)

        # 3. Apply Multiple-Comparison Correction if multiple tests performed
        raw_pvals = [tr.p_value for tr in test_results]
        adj_pvals = apply_pvalue_corrections(raw_pvals, method=cfg.correction)
        for idx, adj_p in enumerate(adj_pvals):
            test_results[idx].p_value = round(adj_p, 6)
            test_results[idx].significant_at_alpha = adj_p < (1.0 - cfg.confidence_level)

        # Scientific interpretation
        mean_diff = primary_res.mean_difference
        sig = primary_res.significant_at_alpha
        p_val = primary_res.p_value

        if sig and mean_diff > 0:
            interp = (
                f"Statistically significant performance difference detected (p={p_val:.4f} < {1.0-cfg.confidence_level}) "
                f"favoring {model_a_str} by +{mean_diff:.4f}. Effect size ({primary_res.effect_size_name}): {primary_res.effect_size_value:.3f}. "
                f"Note: Statistical significance does not constitute quantum advantage."
            )
        elif sig and mean_diff < 0:
            interp = (
                f"Statistically significant performance difference detected (p={p_val:.4f} < {1.0-cfg.confidence_level}) "
                f"favoring {model_b_str} by +{abs(mean_diff):.4f}. Effect size ({primary_res.effect_size_name}): {primary_res.effect_size_value:.3f}."
            )
        else:
            interp = (
                f"Inconclusive / No statistically significant difference detected (p={p_val:.4f} ≥ {1.0-cfg.confidence_level}). "
                f"Observed mean difference of {mean_diff:+.4f} cannot be distinguished from random experimental variation. "
                f"Neither model demonstrates statistically superior predictive performance on this benchmark."
            )

        return StatisticalComparisonResponse(
            experiment_id=f"stat_comp_{time.strftime('%Y%m%d_%H%M%S')}",
            dataset_name=ref_ds.name,
            dataset_provenance=ref_ds.provenance,
            model_a=model_a_str,
            model_b=model_b_str,
            n_samples=len(scores_a),
            results=test_results,
            scientific_interpretation=interp,
        )

