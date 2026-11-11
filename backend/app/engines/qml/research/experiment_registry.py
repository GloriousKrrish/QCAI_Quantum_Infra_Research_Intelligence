"""
experiment_registry.py - In-Memory and Persistent Registry for QML Research Studies.

Phase 05.6 Scientific Validation:
Maintains experiment ledgers, reproducibility configurations, and scientific reports.
"""

from __future__ import annotations
import hashlib
import json
import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict


@dataclass
class ResearchExperimentRecord:
    experiment_id: str
    experiment_type: str
    dataset_name: str
    dataset_provenance: str
    sample_count: int
    models_evaluated: List[str]
    parameters: Dict[str, Any]
    metrics: Dict[str, Any]
    reproducibility_hash: str
    status: str
    created_at: str
    report: Optional[Dict[str, Any]] = None


class ResearchExperimentRegistry:
    """
    Central repository for tracking and reproducing completed research experiments.
    """

    _EXPERIMENTS: Dict[str, ResearchExperimentRecord] = {}

    @classmethod
    def generate_reproducibility_hash(cls, config_dict: Dict[str, Any]) -> str:
        """Computes deterministic SHA-256 fingerprint from experiment configuration."""
        sorted_repr = json.dumps(config_dict, sort_keys=True, default=str)
        return hashlib.sha256(sorted_repr.encode("utf-8")).hexdigest()

    @classmethod
    def register_experiment(
        cls,
        experiment_type: str,
        dataset_name: str,
        dataset_provenance: str,
        sample_count: int,
        models_evaluated: List[str],
        parameters: Dict[str, Any],
        metrics: Dict[str, Any],
        report: Optional[Dict[str, Any]] = None,
        experiment_id: Optional[str] = None,
    ) -> str:
        """Saves a research experiment into the central registry."""
        exp_id = experiment_id or f"exp_{experiment_type}_{time.strftime('%Y%m%d_%H%M%S')}"
        rep_hash = cls.generate_reproducibility_hash(parameters)

        rec = ResearchExperimentRecord(
            experiment_id=exp_id,
            experiment_type=experiment_type,
            dataset_name=dataset_name,
            dataset_provenance=dataset_provenance,
            sample_count=sample_count,
            models_evaluated=models_evaluated,
            parameters=parameters,
            metrics=metrics,
            reproducibility_hash=rep_hash,
            status="COMPLETED",
            created_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            report=report,
        )

        cls._EXPERIMENTS[exp_id] = rec
        return exp_id

    @classmethod
    def get_experiment(cls, experiment_id: str) -> Optional[Dict[str, Any]]:
        rec = cls._EXPERIMENTS.get(experiment_id)
        return asdict(rec) if rec else None

    @classmethod
    def list_experiments(cls, limit: int = 50) -> List[Dict[str, Any]]:
        recs = sorted(cls._EXPERIMENTS.values(), key=lambda r: r.created_at, reverse=True)
        return [asdict(r) for r in recs[:limit]]

    @classmethod
    def get_report(cls, experiment_id: str) -> Optional[Dict[str, Any]]:
        rec = cls._EXPERIMENTS.get(experiment_id)
        if rec and rec.report:
            return rec.report
        return None
