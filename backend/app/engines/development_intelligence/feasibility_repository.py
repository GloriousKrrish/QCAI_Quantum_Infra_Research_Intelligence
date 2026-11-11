"""
QUANTUM ESTATE X — DEVELOPMENT INTELLIGENCE ENGINE (PHASE 07.6)
Unified Feasibility Persistence Repository.
Provides ACID durability for master feasibility assessments, 10-dimension scores,
sustainability profiles, and decision classifications in SQLite (WAL mode).
"""

from __future__ import annotations

import datetime
import json
import logging
import os
import sqlite3
import threading
from typing import Any, Dict, List, Optional

from backend.app.engines.data_acquisition.config import SQLITE_DB_PATH
from .schemas import UnifiedFeasibilityAssessment

logger = logging.getLogger(__name__)

_local = threading.local()


class FeasibilityRepository:
    """
    Manages SQLite persistence for Phase 07.6 unified feasibility executions.
    """

    def __init__(self, db_path: str = SQLITE_DB_PATH) -> None:
        self.db_path = db_path
        os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
        self.init_table()

    def _get_connection(self) -> sqlite3.Connection:
        conn = getattr(_local, "feasibility_connection", None)
        if conn is None:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")
            conn.execute("PRAGMA foreign_keys=ON;")
            _local.feasibility_connection = conn
        return conn

    def init_table(self) -> None:
        """Create unified_feasibility_executions table and indexes if not exists."""
        conn = self._get_connection()
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS unified_feasibility_executions (
                    execution_id TEXT PRIMARY KEY,
                    parcel_id TEXT NOT NULL,
                    scenario_id TEXT NOT NULL,
                    typology TEXT NOT NULL,
                    overall_classification TEXT NOT NULL,
                    overall_feasibility_score REAL NOT NULL,
                    has_fatal_blockers INTEGER NOT NULL,
                    provenance_hash TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_ufe_scenario ON unified_feasibility_executions(scenario_id);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_ufe_parcel ON unified_feasibility_executions(parcel_id);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_ufe_created ON unified_feasibility_executions(created_at DESC);"
            )

    def save_assessment(self, assessment: UnifiedFeasibilityAssessment) -> bool:
        """Save a unified feasibility assessment to SQLite WAL."""
        conn = self._get_connection()
        payload = assessment.model_dump_json() if hasattr(assessment, "model_dump_json") else assessment.json()
        now = datetime.datetime.utcnow().isoformat()
        try:
            with conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO unified_feasibility_executions (
                        execution_id, parcel_id, scenario_id, typology,
                        overall_classification, overall_feasibility_score,
                        has_fatal_blockers, provenance_hash, payload_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        assessment.execution_id,
                        assessment.parcel_id,
                        assessment.scenario_id,
                        assessment.typology.value if hasattr(assessment.typology, "value") else str(assessment.typology),
                        assessment.overall_classification.value if hasattr(assessment.overall_classification, "value") else str(assessment.overall_classification),
                        assessment.overall_feasibility_score,
                        1 if assessment.has_fatal_blockers else 0,
                        assessment.provenance_hash,
                        payload,
                        assessment.created_at or now
                    )
                )
            logger.info("Successfully persisted unified feasibility execution %s", assessment.execution_id)
            return True
        except Exception as e:
            logger.error("Failed to persist feasibility execution %s: %s", assessment.execution_id, e)
            return False

    def get_assessment(self, execution_id: str) -> Optional[UnifiedFeasibilityAssessment]:
        """Fetch unified feasibility assessment by execution_id."""
        conn = self._get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT payload_json FROM unified_feasibility_executions WHERE execution_id = ?",
            (execution_id,)
        )
        row = cur.fetchone()
        if not row:
            return None
        data = json.loads(row["payload_json"])
        return UnifiedFeasibilityAssessment.model_validate(data) if hasattr(UnifiedFeasibilityAssessment, "model_validate") else UnifiedFeasibilityAssessment.parse_obj(data)

    def get_latest_for_scenario(self, scenario_id: str) -> Optional[UnifiedFeasibilityAssessment]:
        """Fetch latest unified feasibility assessment for a given scenario_id."""
        conn = self._get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT payload_json FROM unified_feasibility_executions WHERE scenario_id = ? ORDER BY created_at DESC LIMIT 1",
            (scenario_id,)
        )
        row = cur.fetchone()
        if not row:
            return None
        data = json.loads(row["payload_json"])
        return UnifiedFeasibilityAssessment.model_validate(data) if hasattr(UnifiedFeasibilityAssessment, "model_validate") else UnifiedFeasibilityAssessment.parse_obj(data)

    def list_recent_executions(self, limit: int = 50) -> List[Dict[str, Any]]:
        """List summary of recent executions."""
        conn = self._get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            SELECT execution_id, parcel_id, scenario_id, typology,
                   overall_classification, overall_feasibility_score,
                   has_fatal_blockers, provenance_hash, created_at
            FROM unified_feasibility_executions
            ORDER BY created_at DESC LIMIT ?
            """,
            (limit,)
        )
        rows = cur.fetchall()
        return [
            {
                "execution_id": r["execution_id"],
                "parcel_id": r["parcel_id"],
                "scenario_id": r["scenario_id"],
                "typology": r["typology"],
                "overall_classification": r["overall_classification"],
                "overall_feasibility_score": r["overall_feasibility_score"],
                "has_fatal_blockers": bool(r["has_fatal_blockers"]),
                "provenance_hash": r["provenance_hash"],
                "created_at": r["created_at"]
            }
            for r in rows
        ]


_feasibility_repo_instance: Optional[FeasibilityRepository] = None

def get_feasibility_repository() -> FeasibilityRepository:
    global _feasibility_repo_instance
    if _feasibility_repo_instance is None:
        _feasibility_repo_instance = FeasibilityRepository()
    return _feasibility_repo_instance

