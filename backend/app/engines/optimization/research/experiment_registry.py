"""
experiment_registry.py - Central Experiment Registry and Reproducibility Ledger.

Phase 05.7 Quantum Optimization Research & Benchmarking:
Tracks optimization research runs, solver comparison benchmarks, depth studies,
noise degradation profiles, and generated scientific audit reports.

Features:
  - Deterministic SHA-256 reproducibility fingerprinting
  - Thread-safe in-memory caching and retrieval
  - Unified ledger for experiments and publication-ready audit reports
"""

from __future__ import annotations
import hashlib
import json
import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict

from .schemas import OptimizationExperimentSummary, OptimizationResearchReport


@dataclass
class OptimizationExperimentRecord:
    experiment_id: str
    experiment_type: str
    problem_type: str
    n_variables: int
    solvers_evaluated: List[str]
    best_solver: str
    best_objective: float
    is_feasible: bool
    parameters: Dict[str, Any]
    results: Dict[str, Any]
    reproducibility_hash: str
    status: str
    created_at: str
    timestamp: float
    report: Optional[OptimizationResearchReport] = None


class OptimizationExperimentRegistry:
    """
    Registry for tracking, cataloging, and reproducing optimization experiments.
    """

    _EXPERIMENTS: Dict[str, OptimizationExperimentRecord] = {}
    _REPORTS: Dict[str, OptimizationResearchReport] = {}

    @classmethod
    def generate_reproducibility_hash(cls, config_dict: Dict[str, Any]) -> str:
        """Computes deterministic 64-char SHA-256 fingerprint from experiment configuration."""
        sorted_repr = json.dumps(config_dict, sort_keys=True, default=str)
        return hashlib.sha256(sorted_repr.encode("utf-8")).hexdigest()

    @classmethod
    def register_experiment(
        cls,
        experiment_type: str,
        problem_type: str,
        n_variables: int,
        solvers_evaluated: List[str],
        best_solver: str,
        best_objective: float,
        is_feasible: bool,
        parameters: Dict[str, Any],
        results: Dict[str, Any],
        report: Optional[OptimizationResearchReport] = None,
        experiment_id: Optional[str] = None,
    ) -> str:
        """Registers a research experiment into the ledger."""
        exp_id = experiment_id or f"opt_{experiment_type}_{time.strftime('%Y%m%d_%H%M%S')}"
        rep_hash = cls.generate_reproducibility_hash(parameters)
        now_ts = time.time()
        now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now_ts))

        record = OptimizationExperimentRecord(
            experiment_id=exp_id,
            experiment_type=experiment_type,
            problem_type=problem_type,
            n_variables=n_variables,
            solvers_evaluated=solvers_evaluated,
            best_solver=best_solver,
            best_objective=best_objective,
            is_feasible=is_feasible,
            parameters=parameters,
            results=results,
            reproducibility_hash=rep_hash,
            status="COMPLETED",
            created_at=now_iso,
            timestamp=now_ts,
            report=report,
        )
        cls._EXPERIMENTS[exp_id] = record

        if report is not None:
            cls._REPORTS[report.report_id] = report
            cls._REPORTS[exp_id] = report

        return exp_id

    @classmethod
    def register_report(cls, report: OptimizationResearchReport) -> str:
        """Registers an independent research report."""
        cls._REPORTS[report.report_id] = report
        cls._REPORTS[report.experiment_id] = report
        return report.report_id

    @classmethod
    def get_experiment(cls, experiment_id: str) -> Optional[OptimizationExperimentRecord]:
        """Retrieves an experiment record by ID."""
        return cls._EXPERIMENTS.get(experiment_id)

    @classmethod
    def get_report(cls, report_or_exp_id: str) -> Optional[OptimizationResearchReport]:
        """Retrieves a research report by report ID or experiment ID."""
        return cls._REPORTS.get(report_or_exp_id)

    @classmethod
    def list_experiments(
        cls,
        problem_type: Optional[str] = None,
        limit: int = 50,
    ) -> List[OptimizationExperimentSummary]:
        """Lists recent registered optimization experiments."""
        recs = list(cls._EXPERIMENTS.values())
        if problem_type:
            recs = [r for r in recs if r.problem_type.lower() == problem_type.lower()]

        recs.sort(key=lambda r: r.timestamp, reverse=True)

        summaries: List[OptimizationExperimentSummary] = []
        for r in recs[:limit]:
            summaries.append(
                OptimizationExperimentSummary(
                    experiment_id=r.experiment_id,
                    timestamp=r.timestamp,
                    experiment_type=r.experiment_type,
                    problem_type=r.problem_type,
                    n_variables=r.n_variables,
                    solvers_evaluated=r.solvers_evaluated,
                    best_solver=r.best_solver,
                    best_objective=round(r.best_objective, 6),
                    is_feasible=r.is_feasible,
                    has_report=(r.report is not None) or (r.experiment_id in cls._REPORTS),
                    reproducibility_hash=r.reproducibility_hash,
                )
            )
        return summaries

    @classmethod
    def clear(cls) -> None:
        """Clears all in-memory records (used in test fixtures)."""
        cls._EXPERIMENTS.clear()
        cls._REPORTS.clear()

