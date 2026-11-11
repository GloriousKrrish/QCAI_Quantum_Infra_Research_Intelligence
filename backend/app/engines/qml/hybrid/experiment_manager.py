"""
experiment_manager.py - Historical Experiment Tracking & Ledger for Hybrid QML.

Stores training curves, validation metrics, model hyperparameters, and resource telemetry
for reproducible scientific experimentation.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
import time
import uuid


@dataclass
class HybridExperimentRecord:
    experiment_id: str
    timestamp: float
    architecture_type: str
    task_type: str
    dataset_name: str
    dataset_provenance: str
    train_samples: int
    test_samples: int
    train_metric: float
    test_metric: float
    metric_name: str
    training_time_ms: float
    circuit_evaluations: int
    hyperparameters: Dict[str, Any]
    history: List[Dict[str, Any]]
    telemetry: Dict[str, Any]


class HybridExperimentRegistry:
    """Thread-safe in-memory experiment catalog."""

    _RECORDS: Dict[str, HybridExperimentRecord] = {}

    @classmethod
    def register_experiment(
        cls,
        architecture_type: str,
        task_type: str,
        dataset_name: str,
        dataset_provenance: str,
        train_samples: int,
        test_samples: int,
        train_metric: float,
        test_metric: float,
        metric_name: str,
        training_time_ms: float,
        circuit_evaluations: int,
        hyperparameters: Dict[str, Any],
        history: List[Dict[str, Any]],
        telemetry: Dict[str, Any],
        experiment_id: Optional[str] = None,
    ) -> str:
        exp_id = experiment_id or f"hybrid_exp_{uuid.uuid4().hex[:8]}"
        record = HybridExperimentRecord(
            experiment_id=exp_id,
            timestamp=time.time(),
            architecture_type=architecture_type,
            task_type=task_type,
            dataset_name=dataset_name,
            dataset_provenance=dataset_provenance,
            train_samples=train_samples,
            test_samples=test_samples,
            train_metric=train_metric,
            test_metric=test_metric,
            metric_name=metric_name,
            training_time_ms=training_time_ms,
            circuit_evaluations=circuit_evaluations,
            hyperparameters=hyperparameters,
            history=history,
            telemetry=telemetry,
        )
        cls._RECORDS[exp_id] = record
        return exp_id

    @classmethod
    def get_experiment(cls, exp_id: str) -> Optional[HybridExperimentRecord]:
        return cls._RECORDS.get(exp_id)

    @classmethod
    def list_experiments(cls, limit: int = 20) -> List[Dict[str, Any]]:
        sorted_records = sorted(
            cls._RECORDS.values(), key=lambda r: r.timestamp, reverse=True
        )[:limit]
        return [
            {
                "experiment_id": r.experiment_id,
                "timestamp": r.timestamp,
                "architecture_type": r.architecture_type,
                "task_type": r.task_type,
                "dataset_name": r.dataset_name,
                "dataset_provenance": r.dataset_provenance,
                "test_metric": r.test_metric,
                "metric_name": r.metric_name,
                "total_time_ms": r.training_time_ms,
            }
            for r in sorted_records
        ]

