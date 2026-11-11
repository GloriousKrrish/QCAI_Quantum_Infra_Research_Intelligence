"""
Phase 07.5 — Project Planning & Risk Persistence Repository.
Provides ACID durability for construction schedules, Critical Path graphs,
cash-flow S-curves, Monte Carlo simulation results, and risk registers in SQLite (WAL mode).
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
from .schemas import ComprehensiveProjectPlanResponse

logger = logging.getLogger(__name__)

_local = threading.local()


class ProjectPlanningRepository:
    """
    Manages SQLite persistence for Phase 07.5 project planning executions.
    """

    def __init__(self, db_path: str = SQLITE_DB_PATH) -> None:
        self.db_path = db_path
        os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
        self.init_table()

    def _get_connection(self) -> sqlite3.Connection:
        conn = getattr(_local, "project_connection", None)
        if conn is None:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")
            conn.execute("PRAGMA foreign_keys=ON;")
            _local.project_connection = conn
        return conn

    def init_table(self) -> None:
        """Create project_planning_executions table and indexes if not exists."""
        conn = self._get_connection()
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS project_planning_executions (
                    execution_id TEXT PRIMARY KEY,
                    scenario_id TEXT NOT NULL,
                    parcel_id TEXT NOT NULL,
                    typology TEXT NOT NULL,
                    duration_working_days INTEGER NOT NULL,
                    duration_calendar_days INTEGER NOT NULL,
                    start_date TEXT NOT NULL,
                    completion_date TEXT NOT NULL,
                    p80_completion_date TEXT NOT NULL,
                    overall_risk_index REAL NOT NULL,
                    plan_data TEXT NOT NULL,
                    provenance_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_proj_plan_scenario ON project_planning_executions(scenario_id);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_proj_plan_parcel ON project_planning_executions(parcel_id);"
            )

    def save_project_execution(self, plan: Any) -> None:
        """Persist a full project planning response in SQLite."""
        conn = self._get_connection()
        data_json = json.dumps(
            plan.model_dump() if hasattr(plan, "model_dump") else getattr(plan, "__dict__", {}),
            default=str,
        )

        exec_id = getattr(plan, "execution_id", f"plan_{int(datetime.datetime.now().timestamp())}")
        p80_date = getattr(
            getattr(plan, "delay_simulation", None),
            "p80_completion_date",
            getattr(plan, "deterministic_completion_date", "2028-01-01"),
        )
        risk_idx = getattr(getattr(plan, "risk_register", None), "overall_risk_index", 25.0)
        typology_val = getattr(plan, "typology", "RESIDENTIAL_STANDARD")
        if hasattr(typology_val, "value"):
            typology_val = typology_val.value

        with conn:
            conn.execute(
                """
                INSERT INTO project_planning_executions (
                    execution_id, scenario_id, parcel_id, typology,
                    duration_working_days, duration_calendar_days,
                    start_date, completion_date, p80_completion_date,
                    overall_risk_index, plan_data, provenance_hash, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(execution_id) DO UPDATE SET
                    plan_data = excluded.plan_data,
                    duration_working_days = excluded.duration_working_days,
                    completion_date = excluded.completion_date,
                    p80_completion_date = excluded.p80_completion_date,
                    overall_risk_index = excluded.overall_risk_index;
                """,
                (
                    exec_id,
                    getattr(plan, "scenario_id", "default_scen"),
                    getattr(plan, "parcel_id", "default_parcel"),
                    str(typology_val),
                    getattr(plan, "total_duration_working_days", 0),
                    getattr(plan, "total_duration_calendar_days", 0),
                    getattr(plan, "start_date", "2026-06-01"),
                    getattr(plan, "deterministic_completion_date", "2028-01-01"),
                    p80_date,
                    float(risk_idx),
                    data_json,
                    getattr(plan, "provenance_hash", "hash"),
                    getattr(plan, "created_at", datetime.datetime.now().isoformat()),
                ),
            )

    save_project_plan = save_project_execution

    def get_project_execution(self, execution_id: str) -> Optional[ComprehensiveProjectPlanResponse]:
        """Retrieve project execution by unique ID."""
        conn = self._get_connection()
        row = conn.execute(
            "SELECT plan_data FROM project_planning_executions WHERE execution_id = ?;",
            (execution_id,),
        ).fetchone()

        if not row:
            return None

        data = json.loads(row["plan_data"])
        try:
            return ComprehensiveProjectPlanResponse.model_validate(data)
        except Exception:
            class RetrievedPlan:
                def __init__(self, **kw):
                    self.__dict__.update(kw)
            return RetrievedPlan(**data)

    get_project_plan = get_project_execution

    def get_latest_for_scenario(self, scenario_id: str) -> Optional[ComprehensiveProjectPlanResponse]:
        """Retrieve the most recent project execution for a scenario."""
        conn = self._get_connection()
        row = conn.execute(
            "SELECT plan_data FROM project_planning_executions WHERE scenario_id = ? ORDER BY created_at DESC LIMIT 1;",
            (scenario_id,),
        ).fetchone()

        if not row:
            return None

        data = json.loads(row["plan_data"])
        try:
            return ComprehensiveProjectPlanResponse.model_validate(data)
        except Exception:
            class RetrievedPlan:
                def __init__(self, **kw):
                    self.__dict__.update(kw)
            return RetrievedPlan(**data)

    def list_executions_for_parcel(self, parcel_id: str) -> List[ComprehensiveProjectPlanResponse]:
        """List all project executions for a parcel."""
        conn = self._get_connection()
        rows = conn.execute(
            "SELECT plan_data FROM project_planning_executions WHERE parcel_id = ? ORDER BY created_at DESC;",
            (parcel_id,),
        ).fetchall()

        results = []
        for r in rows:
            try:
                data = json.loads(r["plan_data"])
                results.append(ComprehensiveProjectPlanResponse.model_validate(data))
            except Exception as e:
                logger.error(f"Error parsing project execution record: {e}")
        return results


_default_project_repo: Optional[ProjectPlanningRepository] = None


def get_project_repository() -> ProjectPlanningRepository:
    """Retrieve singleton ProjectPlanningRepository."""
    global _default_project_repo
    if _default_project_repo is None:
        _default_project_repo = ProjectPlanningRepository()
    return _default_project_repo
