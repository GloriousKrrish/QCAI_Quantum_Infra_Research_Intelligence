"""
multi_seed.py - Multi-Seed Reproducibility & Variance Analysis Engine.

Phase 05.6 Scientific Validation:
Executes repeated experiments across deterministic random seed sequences
to quantify model stability, initialization variance, and failure rates.
"""

from __future__ import annotations
import time
from typing import List, Dict, Any, Optional
import numpy as np

from .config import MultiSeedConfig
from .schemas import MultiSeedResponse, SeedRunRecord
from .statistical_tests import compute_distribution_summary
from .model_factory import ResearchModelFactory
from backend.app.engines.qml.kernels.datasets import QuantumKernelDatasetLibrary


class MultiSeedExperimentEngine:
    """
    Executes controlled repeated experiments across multiple deterministic seeds.
    """

    @classmethod
    def run_multi_seed_study(
        cls,
        config: Optional[MultiSeedConfig] = None,
    ) -> MultiSeedResponse:
        """
        Runs repeated evaluations across seeds and calculates distribution statistics.
        """
        cfg = config or MultiSeedConfig()
        t0_total = time.perf_counter()

        runs: List[SeedRunRecord] = []
        train_metrics: List[float] = []
        test_metrics: List[float] = []
        failure_count = 0

        # Load reference dataset metadata
        ref_ds = QuantumKernelDatasetLibrary.load_dataset(
            name=cfg.dataset_name,
            n_samples=cfg.sample_count,
            noise=cfg.noise,
            test_size=cfg.test_split,
            seed=cfg.seeds[0] if cfg.seeds else 42,
        )

        for s in cfg.seeds:
            # Deterministic dataset loading per seed
            try:
                ds = QuantumKernelDatasetLibrary.load_dataset(
                    name=cfg.dataset_name,
                    n_samples=cfg.sample_count,
                    noise=cfg.noise,
                    test_size=cfg.test_split,
                    seed=s,
                )

                res = ResearchModelFactory.train_and_evaluate(
                    model_family=cfg.model_family.value if hasattr(cfg.model_family, "value") else str(cfg.model_family),
                    X_train=ds.X_train,
                    y_train=ds.y_train,
                    X_test=ds.X_test,
                    y_test=ds.y_test,
                    task_type=ds.task_type,
                    seed=s,
                    max_iter=cfg.max_iter,
                    learning_rate=cfg.learning_rate,
                )

                run_rec = SeedRunRecord(
                    seed=s,
                    train_metric=res["train_metric"],
                    test_metric=res["test_metric"],
                    fit_time_ms=res["fit_time_ms"],
                    converged=res["converged"],
                    circuit_evaluations=res["circuit_evaluations"],
                )
                runs.append(run_rec)
                train_metrics.append(res["train_metric"])
                test_metrics.append(res["test_metric"])

            except Exception as e:
                failure_count += 1
                runs.append(
                    SeedRunRecord(
                        seed=s,
                        train_metric=0.0,
                        test_metric=0.0,
                        fit_time_ms=0.0,
                        converged=False,
                        circuit_evaluations=0,
                    )
                )

        train_dist = compute_distribution_summary(train_metrics, failure_count=failure_count, total_runs=len(cfg.seeds))
        test_dist = compute_distribution_summary(test_metrics, failure_count=failure_count, total_runs=len(cfg.seeds))

        total_elapsed = (time.perf_counter() - t0_total) * 1000.0

        summary = (
            f"Evaluated model '{cfg.model_family}' across {len(cfg.seeds)} deterministic seeds on {ref_ds.name} ({ref_ds.provenance}). "
            f"Test Metric Mean: {test_dist.mean:.4f} ± {test_dist.std:.4f} "
            f"(Median: {test_dist.median:.4f}, IQR: {test_dist.iqr:.4f}, 95% CI: [{test_dist.ci_lower_95:.4f}, {test_dist.ci_upper_95:.4f}]). "
            f"Observed Range: [{test_dist.min_val:.4f}, {test_dist.max_val:.4f}]. "
            f"Failure Rate: {test_dist.failure_rate * 100:.1f}%. "
            f"Performance variations reflect initialization and split sensitivity."
        )

        return MultiSeedResponse(
            experiment_id=f"multiseed_{time.strftime('%Y%m%d_%H%M%S')}",
            dataset_name=ref_ds.name,
            dataset_provenance=ref_ds.provenance,
            model_family=cfg.model_family.value if hasattr(cfg.model_family, "value") else str(cfg.model_family),
            seeds_evaluated=cfg.seeds,
            runs=runs,
            train_summary=train_dist,
            test_summary=test_dist,
            scientific_summary=summary,
            execution_time_ms=round(total_elapsed, 2),
        )

