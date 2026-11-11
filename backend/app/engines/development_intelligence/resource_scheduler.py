"""
Phase 07.5 — Resource Scheduling & Over-Allocation Engine.
Aggregates time-phased manpower (skilled, unskilled, supervision) and plant equipment
(tower cranes, concrete pumps, excavators, builder hoists), detecting resource bottlenecks and site conflicts.
"""

from __future__ import annotations

import collections
import datetime
import logging
import math
from typing import Any, Dict, List, Optional, Tuple

from .schemas import (
    DevelopmentScenario,
    ResourceUtilizationSnapshot,
    ScheduleTask,
)

logger = logging.getLogger(__name__)


class ResourceSchedulerEngine:
    """
    Simulates monthly and stage-wise resource mobilization and identifies over-allocation conflicts.
    """

    def generate_resource_timeline(
        self,
        tasks: List[ScheduleTask],
        scenario: DevelopmentScenario,
        max_site_workers_limit: int = 350,
        max_cranes_limit: int = 2,
    ) -> List[ResourceUtilizationSnapshot]:
        """
        Synthesizes monthly resource utilization profile and flags resource conflicts.
        """
        if not tasks:
            return []

        # Find project date bounds
        start_dates = [datetime.date.fromisoformat(t.start_date) for t in tasks]
        end_dates = [datetime.date.fromisoformat(t.end_date) for t in tasks]
        min_date = min(start_dates)
        max_date = max(end_dates)

        # Generate month periods from min_date to max_date
        current_m = datetime.date(min_date.year, min_date.month, 1)
        end_m = datetime.date(max_date.year, max_date.month, 1)

        snapshots: List[ResourceUtilizationSnapshot] = []
        period_idx = 1

        bua_scale = max(1.0, scenario.total_bua_sqm / 10000.0)

        while current_m <= end_m:
            month_label = current_m.strftime("%Y-%m")
            # Calculate next month start for interval overlap
            if current_m.month == 12:
                next_m = datetime.date(current_m.year + 1, 1, 1)
            else:
                next_m = datetime.date(current_m.year, current_m.month + 1, 1)

            # Find tasks active in this month
            active_tasks = []
            for t in tasks:
                t_s = datetime.date.fromisoformat(t.start_date)
                t_e = datetime.date.fromisoformat(t.end_date)
                if not (t_e < current_m or t_s >= next_m):
                    active_tasks.append(t)

            # Sum resources for active tasks
            skilled = 0
            unskilled = 0
            engineers = 2  # Baseline minimum site engineers
            supervisors = 2
            cranes = 0
            pumps = 0
            excavators = 0
            hoists = 0

            for at in active_tasks:
                stg = at.stage.value if hasattr(at.stage, "value") else str(at.stage)
                if "STRUCTURAL" in stg:
                    skilled += int(round(65 * bua_scale))
                    unskilled += int(round(75 * bua_scale))
                    engineers += 3
                    supervisors += 3
                    cranes += 1
                    pumps += 1
                    hoists += 1
                elif "FOUNDATION" in stg:
                    skilled += int(round(45 * bua_scale))
                    unskilled += int(round(55 * bua_scale))
                    engineers += 2
                    supervisors += 2
                    pumps += 1
                elif "EXCAVATION" in stg or "SITE_PREPARATION" in stg:
                    skilled += int(round(20 * bua_scale))
                    unskilled += int(round(35 * bua_scale))
                    excavators += 2
                elif "MASONRY" in stg or "FLOORING" in stg:
                    skilled += int(round(50 * bua_scale))
                    unskilled += int(round(40 * bua_scale))
                    hoists += 1
                elif "MEP" in stg or "ELECTRICAL" in stg or "HVAC" in stg:
                    skilled += int(round(35 * bua_scale))
                    unskilled += int(round(20 * bua_scale))
                    engineers += 2
                elif "EXTERNAL" in stg:
                    skilled += int(round(15 * bua_scale))
                    unskilled += int(round(25 * bua_scale))
                else:
                    skilled += 10
                    unskilled += 15

            total_workers = skilled + unskilled
            has_conflict = False
            conflict_notes = []

            # Check peak worker congestion
            if total_workers > max_site_workers_limit:
                has_conflict = True
                conflict_notes.append(
                    f"Peak workforce ({total_workers}) exceeds site logistics threshold ({max_site_workers_limit})."
                )

            # Check crane density
            if cranes > max_cranes_limit:
                has_conflict = True
                conflict_notes.append(
                    f"Tower crane demand ({cranes}) exceeds site spatial boundary ({max_cranes_limit})."
                )

            snapshots.append(
                ResourceUtilizationSnapshot(
                    period_index=period_idx,
                    period_label=month_label,
                    date=current_m.isoformat(),
                    skilled_labour_count=skilled,
                    unskilled_labour_count=unskilled,
                    engineers_count=engineers,
                    supervisors_count=supervisors,
                    equipment_deployed={
                        "tower_cranes": cranes,
                        "concrete_pumps": pumps,
                        "heavy_excavators": excavators,
                        "builder_hoists": hoists,
                    },
                    has_resource_conflict=has_conflict,
                    conflict_details="; ".join(conflict_notes) if conflict_notes else None,
                )
            )

            current_m = next_m
            period_idx += 1

        return snapshots

    def generate_resource_schedule(
        self,
        tasks: List[ScheduleTask],
        typology: Optional[Any] = None,
    ) -> List[Any]:
        """
        Stage-wise workforce and equipment utilization summary for tasks.
        """
        from .schemas import ProjectStage

        snapshots = []
        for i, t in enumerate(tasks):
            stage = t.stage
            if stage in (ProjectStage.FOUNDATION_SUBSTRUCTURE, ProjectStage.STRUCTURAL_CONSTRUCTION):
                skilled = 65
                unskilled = 45
                eng = 4
                sup = 6
                eq = {"tower_cranes": 2, "concrete_pumps": 2, "excavators": 1, "passenger_hoists": 2}
            elif stage in (ProjectStage.SITE_PREPARATION, ProjectStage.EXCAVATION_EARTHWORK):
                skilled = 15
                unskilled = 30
                eng = 2
                sup = 3
                eq = {"excavators": 3, "dumpers": 6}
            elif stage in (
                ProjectStage.MASONRY_ENVELOPE,
                ProjectStage.FLOORING_FINISHING,
                ProjectStage.ELECTRICAL_PLUMBING,
                ProjectStage.HVAC_FIRE_PROTECTION,
            ):
                skilled = 40
                unskilled = 20
                eng = 3
                sup = 4
                eq = {"passenger_hoists": 2}
            else:
                skilled = 10
                unskilled = 5
                eng = 2
                sup = 2
                eq = {}

            class StageSnapshot:
                def __init__(self, **kw):
                    self.__dict__.update(kw)

            snap = StageSnapshot(
                period_index=i + 1,
                period_label=t.task_name,
                date=t.start_date,
                stage=t.stage,
                skilled_labour_count=skilled,
                unskilled_labour_count=unskilled,
                engineers_count=eng,
                supervisors_count=sup,
                total_workforce=skilled + unskilled + eng + sup,
                equipment_deployed=eq,
                tower_crane_count=eq.get("tower_cranes", 0),
                concrete_pump_count=eq.get("concrete_pumps", 0),
                excavator_count=eq.get("excavators", 0),
                has_resource_conflict=False,
                conflict_details=None,
            )
            snapshots.append(snap)
        return snapshots


_default_resource_scheduler: Optional[ResourceSchedulerEngine] = None


def get_resource_scheduler_engine() -> ResourceSchedulerEngine:
    """Retrieve singleton ResourceSchedulerEngine."""
    global _default_resource_scheduler
    if _default_resource_scheduler is None:
        _default_resource_scheduler = ResourceSchedulerEngine()
    return _default_resource_scheduler
