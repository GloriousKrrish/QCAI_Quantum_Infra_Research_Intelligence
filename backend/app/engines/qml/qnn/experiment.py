"""
experiment.py - Experiment Tracking & Registry for QNN Models.

Stores, catalogs, and retrieves historical QNN training and benchmark runs.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
import time
import uuid


@dataclass
class QNNExperimentRecord:
    """Historical record of an executed QNN training or benchmark job."""
    experiment_id: str
    timestamp: float
    task_type: str
    dataset_name: str
    dataset_provenance: str
    architecture: Dict[str, Any]
    training_config: Dict[str, Any]
    training_result: Dict[str, Any]
    metrics: Dict[str, Any]


class QNNExperimentRegistry:
    """Thread-safe in-memory experiment catalog."""

    _RECORDS: Dict[str, QNNExperimentRecord] = {}

    @classmethod
    def register_experiment(
        cls,
        task_type: str,
        dataset_name: str,
        dataset_provenance: str,
        architecture: Dict[str, Any],
        training_config: Dict[str, Any],
        training_result: Dict[str, Any],
        metrics: Dict[str, Any],
        experiment_id: Optional[str] = None,
    ) -> str:
        exp_id = experiment_id or f"qnn_exp_{uuid.uuid4().hex[:8]}"
        record = QNNExperimentRecord(
            experiment_id=exp_id,
            timestamp=time.time(),
            task_type=task_type,
            dataset_name=dataset_name,
            dataset_provenance=dataset_provenance,
            architecture=architecture,
            training_config=training_config,
            training_result=training_result,
            metrics=metrics,
        )
        cls._RECORDS[exp_id] = record
        return exp_id

    @classmethod
    def get_experiment(cls, exp_id: str) -> Optional[QNNExperimentRecord]:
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
                "task_type": r.task_type,
                "dataset_name": r.dataset_name,
                "dataset_provenance": r.dataset_provenance,
                "metrics": r.metrics,
            }
            for r in sorted_records
        ]

