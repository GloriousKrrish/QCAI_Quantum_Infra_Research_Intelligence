"""
learning_curves.py - Sample Complexity & Data Efficiency Profiler.

Phase 05.6 Scientific Validation:
Evaluates models across variable training fractions (e.g. 20%, 40%, 60%, 80%, 100%)
to quantify empirical sample complexity, asymptotic performance, and generalization gaps.
"""

from __future__ import annotations
import time
from typing import List, Dict, Any, Optional
import numpy as np

from .config import LearningCurveConfig
from .schemas import LearningCurveResponse, LearningCurveFractionPoint
from .model_factory import ResearchModelFactory
from backend.app.engines.qml.kernels.datasets import QuantumKernelDatasetLibrary


class LearningCurveProfiler:
    """
    Constructs sample-efficiency learning curves across models and sample fractions.
    """

    @classmethod
    def generate_learning_curves(
        cls,
        config: Optional[LearningCurveConfig] = None,
    ) -> LearningCurveResponse:
        """
        Samples sub-partitions and tracks metric trajectories across training set fractions.
        """
        cfg = config or LearningCurveConfig()

        # Load reference dataset
        ds = QuantumKernelDatasetLibrary.load_dataset(
            name=cfg.dataset_name,
            n_samples=cfg.max_samples,
            test_size=0.3,
            seed=cfg.base_seed,
        )

        X_tr_full = ds.X_train
        y_tr_full = ds.y_train
        X_val = ds.X_test
        y_val = ds.y_test
        N_tr = len(X_tr_full)

        points: List[LearningCurveFractionPoint] = []
        model_scores: Dict[str, List[float]] = {m: [] for m in cfg.model_families}

        fractions = sorted(cfg.dataset_fractions)

        for m_fam in cfg.model_families:
            m_str = m_fam.value if hasattr(m_fam, "value") else str(m_fam)

            for frac in fractions:
                sub_n = max(4, int(N_tr * frac))
                tr_scores: List[float] = []
                val_scores: List[float] = []
                times: List[float] = []

                for s_idx in range(cfg.n_seeds):
                    s = cfg.base_seed + s_idx * 23
                    rng = np.random.RandomState(s)

                    # Stratified or uniform subsampling
                    sub_idx = rng.choice(N_tr, size=sub_n, replace=False)
                    X_sub = X_tr_full[sub_idx]
                    y_sub = y_tr_full[sub_idx]

                    res = ResearchModelFactory.train_and_evaluate(
                        model_family=m_str,
                        X_train=X_sub,
                        y_train=y_sub,
                        X_test=X_val,
                        y_test=y_val,
                        task_type=ds.task_type,
                        seed=s,
                        max_iter=15,
                    )
                    tr_scores.append(res["train_metric"])
                    val_scores.append(res["test_metric"])
                    times.append(res["fit_time_ms"])

                mean_tr = float(np.mean(tr_scores))
                std_tr = float(np.std(tr_scores))
                mean_val = float(np.mean(val_scores))
                std_val = float(np.std(val_scores))
                avg_time = float(np.mean(times))

                points.append(
                    LearningCurveFractionPoint(
                        model_family=m_str,
                        fraction=round(frac, 2),
                        train_samples=sub_n,
                        train_score_mean=round(mean_tr, 4),
                        train_score_std=round(std_tr, 4),
                        val_score_mean=round(mean_val, 4),
                        val_score_std=round(std_val, 4),
                        fit_time_ms=round(avg_time, 2),
                    )
                )

                if frac == 1.0:
                    model_scores[m_fam].append(mean_val)

        # Data efficiency rankings (sorted by asymptotic validation score)
        rankings = []
        for m_fam, scores in model_scores.items():
            m_name = m_fam.value if hasattr(m_fam, "value") else str(m_fam)
            rankings.append({
                "model_family": m_name,
                "asymptotic_score": round(float(np.mean(scores)), 4) if scores else 0.0,
            })
        rankings.sort(key=lambda x: x["asymptotic_score"], reverse=True)

        # Generalization gap analysis
        gap_100 = [p.train_score_mean - p.val_score_mean for p in points if p.fraction == 1.0]
        avg_gap = float(np.mean(gap_100)) if gap_100 else 0.0

        if avg_gap > 0.15:
            gap_summary = f"Significant generalization gap ({avg_gap:+.4f}) observed at full capacity, indicating potential overfitting."
        elif avg_gap < -0.05:
            gap_summary = f"Negative generalization gap ({avg_gap:+.4f}) reflects test-set distribution properties."
        else:
            gap_summary = f"Balanced generalization gap ({avg_gap:+.4f}) indicates good fit and healthy regularization."

        return LearningCurveResponse(
            experiment_id=f"learn_curve_{time.strftime('%Y%m%d_%H%M%S')}",
            dataset_name=ds.name,
            dataset_provenance=ds.provenance,
            points=points,
            data_efficiency_rankings=rankings,
            generalization_gap_analysis=gap_summary,
        )

