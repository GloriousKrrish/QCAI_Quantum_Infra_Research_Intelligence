"""
Phase 07.4 — Construction Cost Persistence Repository.
Provides ACID durability for construction cost estimations, rate snapshots,
and material calculations in SQLite (WAL mode).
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
from .schemas import ComprehensiveCostEstimateResponse

logger = logging.getLogger(__name__)

_local = threading.local()


class ConstructionCostRepository:
    """
    Manages SQLite persistence for construction cost executions.
    """

    def __init__(self, db_path: str = SQLITE_DB_PATH) -> None:
        self.db_path = db_path
        os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
        self.init_table()

    def _get_connection(self) -> sqlite3.Connection:
        conn = getattr(_local, "cost_connection", None)
        if conn is None:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")
            conn.execute("PRAGMA foreign_keys=ON;")
            _local.cost_connection = conn
        return conn

    def init_table(self) -> None:
        """Create construction_cost_executions table and indexes if not exists."""
        conn = self._get_connection()
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS construction_cost_executions (
                    execution_id TEXT PRIMARY KEY,
                    scenario_id TEXT NOT NULL,
                    parcel_id TEXT NOT NULL,
                    area_basis TEXT NOT NULL,
                    quality_tier TEXT NOT NULL,
                    total_cost_crore REAL NOT NULL,
                    blended_cost_per_sqft REAL NOT NULL,
                    cost_data TEXT NOT NULL,
                    provenance_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_cost_exec_scenario ON construction_cost_executions(scenario_id);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_cost_exec_parcel ON construction_cost_executions(parcel_id);"
            )

    def save_cost_execution(
        self,
        estimate: ComprehensiveCostEstimateResponse,
        quality_tier: str = "STANDARD",
    ) -> None:
        """Persist a full cost estimation response in SQLite."""
        conn = self._get_connection()
        data_json = json.dumps(estimate.model_dump(), default=str)

        with conn:
            conn.execute(
                """
                INSERT INTO construction_cost_executions (
                    execution_id, scenario_id, parcel_id, area_basis,
                    quality_tier, total_cost_crore, blended_cost_per_sqft,
                    cost_data, provenance_hash, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(execution_id) DO UPDATE SET
                    cost_data = excluded.cost_data,
                    total_cost_crore = excluded.total_cost_crore,
                    blended_cost_per_sqft = excluded.blended_cost_per_sqft;
                """,
                (
                    estimate.execution_id,
                    estimate.scenario_id,
                    estimate.parcel_id,
                    str(estimate.area_basis),
                    quality_tier,
                    estimate.total_cost_crore,
                    estimate.blended_cost_per_sqft,
                    data_json,
                    estimate.provenance_hash,
                    estimate.created_at,
                ),
            )

    def get_cost_execution(self, execution_id: str) -> Optional[ComprehensiveCostEstimateResponse]:
        """Retrieve cost estimate by execution ID."""
        conn = self._get_connection()
        row = conn.execute(
            "SELECT cost_data FROM construction_cost_executions WHERE execution_id = ?;",
            (execution_id,),
        ).fetchone()

        if not row:
            return None

        data = json.loads(row["cost_data"])
        return ComprehensiveCostEstimateResponse.model_validate(data)

    def get_latest_for_scenario(
        self, scenario_id: str
    ) -> Optional[ComprehensiveCostEstimateResponse]:
        """Retrieve the most recent cost estimation executed for a development scenario."""
        conn = self._get_connection()
        row = conn.execute(
            "SELECT cost_data FROM construction_cost_executions WHERE scenario_id = ? ORDER BY created_at DESC LIMIT 1;",
            (scenario_id,),
        ).fetchone()

        if not row:
            return None

        data = json.loads(row["cost_data"])
        return ComprehensiveCostEstimateResponse.model_validate(data)

    def list_executions_for_parcel(
        self, parcel_id: str
    ) -> List[ComprehensiveCostEstimateResponse]:
        """List all cost executions for a parcel."""
        conn = self._get_connection()
        rows = conn.execute(
            "SELECT cost_data FROM construction_cost_executions WHERE parcel_id = ? ORDER BY created_at DESC;",
            (parcel_id,),
        ).fetchall()

        results = []
        for r in rows:
            try:
                data = json.loads(r["cost_data"])
                results.append(ComprehensiveCostEstimateResponse.model_validate(data))
            except Exception as e:
                logger.error(f"Error parsing cost execution record: {e}")
        return results


# Global singleton
_cost_repo: Optional[ConstructionCostRepository] = None


def get_cost_repository() -> ConstructionCostRepository:
    """Obtain or initialize the singleton ConstructionCostRepository."""
    global _cost_repo
    if _cost_repo is None:
        _cost_repo = ConstructionCostRepository()
    return _cost_repo

