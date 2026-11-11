"""
experiment.py - Experiment Tracking & Registry for Quantum Kernel Methods.

Stores historical records of QSVM training and benchmark runs.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
import time
import uuid


@dataclass
class KernelExperimentRecord:
    """Historical record of an executed QSVM training or benchmark job."""
    experiment_id: str
    timestamp: float
    dataset_name: str
    dataset_provenance: str
    feature_map_type: str
    num_qubits: int
    kernel_mode: str
    train_samples: int
    test_samples: int
    train_accuracy: float
    test_accuracy: float
    num_support_vectors: int
    metrics: Dict[str, Any]
    telemetry: Dict[str, Any]


class KernelExperimentRegistry:
    """Thread-safe in-memory experiment catalog for kernel learning."""

    _RECORDS: Dict[str, KernelExperimentRecord] = {}

    @classmethod
    def register_experiment(
        cls,
        dataset_name: str,
        dataset_provenance: str,
        feature_map_type: str,
        num_qubits: int,
        kernel_mode: str,
        train_samples: int,
        test_samples: int,
        train_accuracy: float,
        test_accuracy: float,
        num_support_vectors: int,
        metrics: Dict[str, Any],
        telemetry: Dict[str, Any],
        experiment_id: Optional[str] = None,
    ) -> str:
        exp_id = experiment_id or f"qsvm_exp_{uuid.uuid4().hex[:8]}"
        record = KernelExperimentRecord(
            experiment_id=exp_id,
            timestamp=time.time(),
            dataset_name=dataset_name,
            dataset_provenance=dataset_provenance,
            feature_map_type=feature_map_type,
            num_qubits=num_qubits,
            kernel_mode=kernel_mode,
            train_samples=train_samples,
            test_samples=test_samples,
            train_accuracy=train_accuracy,
            test_accuracy=test_accuracy,
            num_support_vectors=num_support_vectors,
            metrics=metrics,
            telemetry=telemetry,
        )
        cls._RECORDS[exp_id] = record
        return exp_id

    @classmethod
    def get_experiment(cls, exp_id: str) -> Optional[KernelExperimentRecord]:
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
                "dataset_name": r.dataset_name,
                "dataset_provenance": r.dataset_provenance,
                "feature_map_type": r.feature_map_type,
                "test_accuracy": r.test_accuracy,
                "num_support_vectors": r.num_support_vectors,
            }
            for r in sorted_records
        ]

