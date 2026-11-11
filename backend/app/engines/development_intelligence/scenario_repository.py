"""
Phase 07.3 — Development Scenario Repository & SQLite Persistence.
Provides ACID persistence in SQLite (WAL mode) for generated and customized development scenarios,
supporting version history branching, block editing, and retrieval.
"""

from __future__ import annotations

import datetime
import json
import logging
import os
import sqlite3
import threading
import uuid
from typing import Any, Dict, List, Optional

from backend.app.engines.data_acquisition.config import SQLITE_DB_PATH
from .config import SQFT_PER_SQM
from .massing_engine import get_massing_engine
from .regulatory_engine import get_regulatory_engine
from .scenario_validator import get_scenario_validator
from .schemas import (
    BuildingBlockMassing,
    BuildingTypologyEnum,
    DevelopmentScenario,
    LandUseZone,
    PlanningAuthority,
    ScenarioValidationStatus,
)

logger = logging.getLogger(__name__)

_local = threading.local()


class DevelopmentScenarioRepository:
    """
    Manages persistent SQLite transactions for development scenarios.
    """

    def __init__(self, db_path: str = SQLITE_DB_PATH) -> None:
        self.db_path = db_path
        os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
        self.init_table()

    def _get_connection(self) -> sqlite3.Connection:
        conn = getattr(_local, "scenario_connection", None)
        if conn is None:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")
            conn.execute("PRAGMA foreign_keys=ON;")
            _local.scenario_connection = conn
        return conn

    def init_table(self) -> None:
        """Create development_scenarios table and indexes if they do not exist."""
        conn = self._get_connection()
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS development_scenarios (
                    scenario_id TEXT PRIMARY KEY,
                    parcel_id TEXT NOT NULL,
                    parent_scenario_id TEXT,
                    version INTEGER NOT NULL DEFAULT 1,
                    scenario_name TEXT NOT NULL,
                    typology TEXT NOT NULL,
                    scenario_data TEXT NOT NULL,
                    validation_status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_dev_scenarios_parcel ON development_scenarios(parcel_id);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_dev_scenarios_updated ON development_scenarios(updated_at);"
            )

    def save_scenario(self, scenario: DevelopmentScenario) -> None:
        """Upsert a development scenario into the SQLite database."""
        conn = self._get_connection()
        now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
        scenario.updated_at = now_iso
        data_json = json.dumps(scenario.model_dump(), default=str)

        with conn:
            conn.execute(
                """
                INSERT INTO development_scenarios (
                    scenario_id, parcel_id, parent_scenario_id, version,
                    scenario_name, typology, scenario_data, validation_status,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(scenario_id) DO UPDATE SET
                    scenario_name = excluded.scenario_name,
                    version = excluded.version,
                    scenario_data = excluded.scenario_data,
                    validation_status = excluded.validation_status,
                    updated_at = excluded.updated_at;
                """,
                (
                    scenario.scenario_id,
                    scenario.parcel_id,
                    scenario.parent_scenario_id,
                    scenario.version,
                    scenario.scenario_name,
                    str(scenario.typology),
                    data_json,
                    str(scenario.validation_status),
                    scenario.created_at,
                    scenario.updated_at,
                ),
            )

    def get_scenario(self, scenario_id: str) -> Optional[DevelopmentScenario]:
        """Retrieve a specific scenario by its identifier."""
        conn = self._get_connection()
        row = conn.execute(
            "SELECT scenario_data FROM development_scenarios WHERE scenario_id = ?;",
            (scenario_id,),
        ).fetchone()

        if not row:
            return None

        data = json.loads(row["scenario_data"])
        return DevelopmentScenario.model_validate(data)

    def list_scenarios_for_parcel(self, parcel_id: str) -> List[DevelopmentScenario]:
        """List all development scenarios created for a given parcel."""
        conn = self._get_connection()
        rows = conn.execute(
            "SELECT scenario_data FROM development_scenarios WHERE parcel_id = ? ORDER BY updated_at DESC;",
            (parcel_id,),
        ).fetchall()

        scenarios = []
        for r in rows:
            try:
                data = json.loads(r["scenario_data"])
                scenarios.append(DevelopmentScenario.model_validate(data))
            except Exception as e:
                logger.error(f"Error parsing scenario record: {e}")
        return scenarios

    def delete_scenario(self, scenario_id: str) -> bool:
        """Delete a scenario from the database."""
        conn = self._get_connection()
        with conn:
            cur = conn.execute(
                "DELETE FROM development_scenarios WHERE scenario_id = ?;",
                (scenario_id,),
            )
            return cur.rowcount > 0

    def duplicate_scenario(
        self, scenario_id: str, new_name: Optional[str] = None
    ) -> Optional[DevelopmentScenario]:
        """Clone an existing scenario into a new branched revision."""
        original = self.get_scenario(scenario_id)
        if not original:
            return None

        now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
        cloned_id = f"scen_{uuid.uuid4().hex[:8]}"
        cloned_name = new_name or f"{original.scenario_name} (Rev {original.version + 1})"

        # Deep copy blocks with new IDs
        cloned_blocks = []
        for idx, b in enumerate(original.blocks):
            b_dict = b.model_dump()
            b_dict["block_id"] = f"{cloned_id}_b{idx+1}"
            cloned_blocks.append(BuildingBlockMassing.model_validate(b_dict))

        cloned = DevelopmentScenario(
            scenario_id=cloned_id,
            parcel_id=original.parcel_id,
            parent_scenario_id=original.scenario_id,
            version=original.version + 1,
            scenario_name=cloned_name,
            typology=original.typology,
            description=f"Branch of {original.scenario_id}: {original.description}",
            blocks=cloned_blocks,
            gross_plot_area_sqm=original.gross_plot_area_sqm,
            net_plot_area_sqm=original.net_plot_area_sqm,
            total_bua_sqm=original.total_bua_sqm,
            total_bua_sqft=original.total_bua_sqft,
            achieved_fsi=original.achieved_fsi,
            total_footprint_sqm=original.total_footprint_sqm,
            ground_coverage_pct=original.ground_coverage_pct,
            open_space_sqm=original.open_space_sqm,
            open_space_pct=original.open_space_pct,
            mandatory_rg_provided_sqm=original.mandatory_rg_provided_sqm,
            parking_bays_required=original.parking_bays_required,
            parking_bays_provided=original.parking_bays_provided,
            estimated_cost_crore=original.estimated_cost_crore,
            estimated_duration_months=original.estimated_duration_months,
            validation_status=original.validation_status,
            validation_messages=list(original.validation_messages),
            is_statutory_compliant=original.is_statutory_compliant,
            created_at=now_iso,
            updated_at=now_iso,
            created_by="QuantumEstateX_Editor",
        )

        self.save_scenario(cloned)
        return cloned

    def update_scenario_blocks(
        self,
        scenario_id: str,
        block_updates: List[Dict[str, Any]],
        new_name: Optional[str] = None,
    ) -> Optional[DevelopmentScenario]:
        """
        Apply adjustments (e.g. floor count, footprint) to building blocks and re-evaluate compliance.
        """
        scenario = self.get_scenario(scenario_id)
        if not scenario:
            return None

        if new_name:
            scenario.scenario_name = new_name

        # Map block updates by block_id
        update_map = {u.get("block_id"): u for u in block_updates if u.get("block_id")}

        updated_blocks: List[BuildingBlockMassing] = []
        for b in scenario.blocks:
            if b.block_id in update_map:
                u = update_map[b.block_id]
                new_floors = int(u.get("floor_count", b.floor_count))
                f2f = float(u.get("floor_to_floor_height_m", b.floor_to_floor_height_m))
                new_height = round(new_floors * f2f, 2)
                new_plate = float(u.get("footprint_sqm", b.footprint_sqm))

                b_dict = b.model_dump()
                b_dict["floor_count"] = new_floors
                b_dict["floor_to_floor_height_m"] = f2f
                b_dict["total_height_m"] = new_height
                b_dict["footprint_sqm"] = new_plate
                b_dict["footprint_sqft"] = round(new_plate * 10.7639, 2)
                b_dict["gross_floor_area_sqm"] = round(new_plate * new_floors, 2)
                b_dict["gross_floor_area_sqft"] = round(new_plate * new_floors * 10.7639, 2)
                b_dict["net_usable_area_sqm"] = round(new_plate * new_floors * (b.efficiency_pct / 100.0), 2)
                updated_blocks.append(BuildingBlockMassing.model_validate(b_dict))
            else:
                updated_blocks.append(b)

        scenario.blocks = updated_blocks

        # Recalculate metrics
        tot_footprint = sum(b.footprint_sqm for b in updated_blocks)
        tot_bua = sum(b.gross_floor_area_sqm for b in updated_blocks)
        scenario.total_footprint_sqm = round(tot_footprint, 2)
        scenario.total_bua_sqm = round(tot_bua, 2)
        scenario.total_bua_sqft = round(tot_bua * SQFT_PER_SQM, 2)
        scenario.achieved_fsi = round(tot_bua / max(1.0, scenario.net_plot_area_sqm), 3)
        scenario.ground_coverage_pct = round((tot_footprint / max(1.0, scenario.net_plot_area_sqm)) * 100.0, 2)
        scenario.open_space_sqm = round(max(0.0, scenario.net_plot_area_sqm - tot_footprint), 2)
        scenario.open_space_pct = round((scenario.open_space_sqm / max(1.0, scenario.net_plot_area_sqm)) * 100.0, 2)

        # Re-validate with regulatory engine
        reg_engine = get_regulatory_engine()
        reg_profile = reg_engine.generate_regulatory_profile(
            parcel_id=scenario.parcel_id,
            parcel_name=scenario.parcel_id,
            lat=18.5204,
            lng=73.8567,
            road_width_m=18.0,
            plot_area_sqm=scenario.gross_plot_area_sqm,
        )

        validator = get_scenario_validator()
        val_res = validator.validate_scenario(scenario, reg_profile)
        scenario.validation_status = val_res.status
        scenario.is_statutory_compliant = val_res.is_compliant
        scenario.validation_messages = val_res.violations + val_res.warnings

        self.save_scenario(scenario)
        return scenario


# Global singleton
_scenario_repo: Optional[DevelopmentScenarioRepository] = None


def get_scenario_repository() -> DevelopmentScenarioRepository:
    """Obtain or initialize the singleton DevelopmentScenarioRepository."""
    global _scenario_repo
    if _scenario_repo is None:
        _scenario_repo = DevelopmentScenarioRepository()
    return _scenario_repo
