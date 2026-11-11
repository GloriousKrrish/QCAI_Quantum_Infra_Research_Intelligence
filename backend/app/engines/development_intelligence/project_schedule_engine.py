"""
Phase 07.5 — Project Schedule Engine.
Synthesizes comprehensive 18-stage Work Breakdown Structure (WBS) construction schedules,
dynamically calibrated to development typology, floor counts, built-up area, and site geometry.
"""

from __future__ import annotations

import datetime
import logging
import math
from typing import Any, Dict, List, Optional, Tuple

from .critical_path_engine import CriticalPathEngine, get_critical_path_engine
from .project_calendar import ProjectCalendarEngine, get_project_calendar_engine
from .schemas import (
    BuildingTypologyEnum,
    DevelopmentScenario,
    ProjectCalendarConfig,
    ProjectStage,
    ScheduleTask,
    TaskStatus,
)

logger = logging.getLogger(__name__)


class ProjectScheduleEngine:
    """
    Synthesizes and manages full construction project schedules for development scenarios.
    """

    def __init__(
        self,
        cpm_engine: Optional[CriticalPathEngine] = None,
        calendar_engine: Optional[ProjectCalendarEngine] = None,
    ) -> None:
        self.cpm_engine = cpm_engine or get_critical_path_engine()
        self.calendar_engine = calendar_engine or get_project_calendar_engine()

    def generate_wbs_tasks_for_scenario(
        self,
        scenario: DevelopmentScenario,
        start_date_str: Optional[str] = None,
        calendar_config: Optional[ProjectCalendarConfig] = None,
        task_duration_overrides: Optional[Dict[str, int]] = None,
        estimated_capex_cr: float = 50.0,
    ) -> Tuple[List[ScheduleTask], int, int, str, str, List[str]]:
        """
        Generates full 18-stage construction tasks, solves Critical Path, and applies calendar.
        Returns:
            (tasks, total_working_days, total_calendar_days, start_date_str, completion_date_str, critical_path)
        """
        cal = self.calendar_engine
        if calendar_config:
            cal = ProjectCalendarEngine(calendar_config)

        # Baseline start date (default to tomorrow or provided date)
        if start_date_str:
            try:
                base_start = datetime.date.fromisoformat(start_date_str)
            except Exception:
                base_start = datetime.date.today() + datetime.timedelta(days=1)
        else:
            base_start = datetime.date.today() + datetime.timedelta(days=1)

        bua_sqm = scenario.total_bua_sqm
        plot_sqm = scenario.gross_plot_area_sqm
        max_floors = 15
        if scenario.blocks:
            max_floors = max(b.floor_count for b in scenario.blocks)
        typology = scenario.typology

        # 1. Calibrate durations (in working days) based on physical scope
        # Days per floor for RCC structural erection
        if typology == BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE:
            days_per_floor = 8  # Monolithic Mivan alu-formwork
        elif typology in (BuildingTypologyEnum.COMMERCIAL_OFFICE, BuildingTypologyEnum.RESIDENTIAL_PREMIUM):
            days_per_floor = 14  # Large floor plate / post-tensioned slabs
        elif typology in (BuildingTypologyEnum.WAREHOUSE_LOGISTICS, BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING):
            days_per_floor = 6  # Pre-engineered steel building
        else:
            days_per_floor = 11  # Standard RCC frame

        # Stage durations (working days)
        d_investigation = 20
        d_survey = 25
        d_design = 45
        # Regulatory approvals: 75 days standard, 110 days if BUA >= 20,000 sqm (SEIAA Environmental Clearance)
        d_approvals = 110 if bua_sqm >= 20000 else 75
        d_procurement = 30
        d_mobilization = 20
        d_site_prep = max(15, min(40, int(round(plot_sqm / 500.0))))
        d_excavation = max(25, min(90, int(round(plot_sqm * 0.45 * 2.5 / 250.0))))
        d_foundation = max(35, min(100, int(round(max_floors * 3.5 + 20))))
        d_structural = max(45, max_floors * days_per_floor)
        d_masonry = max(30, int(round(d_structural * 0.75)))
        d_roofing = 25
        d_mep = max(40, int(round(d_structural * 0.85)))
        d_hvac_fire = max(35, int(round(d_structural * 0.70)))
        d_finishing = max(45, int(round(bua_sqm / 350.0)))
        d_external_infra = max(30, min(75, int(round(plot_sqm / 400.0))))
        d_commissioning = 25
        d_handover = 15

        # 2. Raw task specification dictionary with logical dependencies
        raw_tasks: Dict[str, Dict[str, Any]] = {
            "TSK-001-INV": {
                "task_id": "TSK-001-INV",
                "task_name": "Preliminary Title Search & Legal Due Diligence",
                "description": "7/12 extract verification, revenue survey boundary search, and encumbrance certification.",
                "stage": ProjectStage.PRELIMINARY_INVESTIGATION,
                "work_package": "WP-01 Feasibility",
                "duration_days": d_investigation,
                "dependencies": [],
                "responsible_role": "Legal & Conveyancing Counsel",
                "is_outdoor": False,
                "cost_pct": 0.005,
            },
            "TSK-002-SRV": {
                "task_id": "TSK-002-SRV",
                "task_name": "Topographical Survey & Geotechnical Boreholes",
                "description": "Total station boundary contouring and exploratory core drilling (minimum 3 boreholes).",
                "stage": ProjectStage.SURVEY_SITE_INVESTIGATION,
                "work_package": "WP-01 Feasibility",
                "duration_days": d_survey,
                "dependencies": ["TSK-001-INV"],
                "responsible_role": "Geotechnical Survey Consultant",
                "is_outdoor": True,
                "cost_pct": 0.010,
            },
            "TSK-003-DSN": {
                "task_id": "TSK-003-DSN",
                "task_name": "Architectural Concept & Detailed Structural Design",
                "description": "UDCPR 2020 building plan drawing, IS 456 RCC framing, MEP service coordination.",
                "stage": ProjectStage.CONCEPT_DETAILED_DESIGN,
                "work_package": "WP-02 Design & Engineering",
                "duration_days": d_design,
                "dependencies": ["TSK-002-SRV"],
                "responsible_role": "Principal Architect & Structural Engineer",
                "is_outdoor": False,
                "cost_pct": 0.025,
            },
            "TSK-004-APP": {
                "task_id": "TSK-004-APP",
                "task_name": "Municipal Sanctions & Statutory Clearances",
                "description": "PMC/PCMC/PMRDA Building Permission, Fire NOC, and Environmental Clearance (SEIAA).",
                "stage": ProjectStage.REGULATORY_APPROVALS,
                "work_package": "WP-03 Regulatory Approvals",
                "duration_days": d_approvals,
                "dependencies": ["TSK-003-DSN"],
                "responsible_role": "Liaison Officer & Environmental Consultant",
                "is_outdoor": False,
                "cost_pct": 0.035,
            },
            "TSK-005-PRC": {
                "task_id": "TSK-005-PRC",
                "task_name": "Contractor Tendering & Long-Lead Procurement",
                "description": "General contractor award, rebar steel and cement vendor framework contracts.",
                "stage": ProjectStage.PROCUREMENT_PLANNING,
                "work_package": "WP-04 Procurement",
                "duration_days": d_procurement,
                "dependencies": ["TSK-004-APP"],
                "responsible_role": "Procurement & Contracts Lead",
                "is_outdoor": False,
                "cost_pct": 0.015,
            },
            "TSK-006-MOB": {
                "task_id": "TSK-006-MOB",
                "task_name": "Site Office, Labour Colony & Temporary Power/Water",
                "description": "Batching plant staging, site perimeter hoarding, security post, and MSEDCL temporary power.",
                "stage": ProjectStage.MOBILIZATION,
                "work_package": "WP-05 Site Setup",
                "duration_days": d_mobilization,
                "dependencies": ["TSK-005-PRC"],
                "responsible_role": "Project Manager",
                "is_outdoor": True,
                "cost_pct": 0.015,
            },
            "TSK-007-STP": {
                "task_id": "TSK-007-STP",
                "task_name": "Site Clearance, Grubbing & Topsoil Scraping",
                "description": "Clearing vegetation, topsoil preservation, baseline surveyor grid pegging.",
                "stage": ProjectStage.SITE_PREPARATION,
                "work_package": "WP-06 Civil Substructure",
                "duration_days": d_site_prep,
                "dependencies": ["TSK-006-MOB"],
                "responsible_role": "Civil Contractor",
                "is_outdoor": True,
                "cost_pct": 0.005,
            },
            "TSK-008-EXC": {
                "task_id": "TSK-008-EXC",
                "task_name": "Bulk Basalt Rock Excavation & Slope Shoring",
                "description": "Hydraulic breaker / trenching for basement and raft pits with soil nailing/shoring.",
                "stage": ProjectStage.EXCAVATION_EARTHWORK,
                "work_package": "WP-06 Civil Substructure",
                "duration_days": d_excavation,
                "dependencies": ["TSK-007-STP"],
                "responsible_role": "Earthwork Contractor",
                "is_outdoor": True,
                "cost_pct": 0.035,
            },
            "TSK-009-FND": {
                "task_id": "TSK-009-FND",
                "task_name": "Raft / Footing PCC & Foundation RCC Casting",
                "description": "Plain cement concrete bed, heavy Fe-550D rebar cage, and M30/M35 foundation pour.",
                "stage": ProjectStage.FOUNDATION_SUBSTRUCTURE,
                "work_package": "WP-06 Civil Substructure",
                "duration_days": d_foundation,
                "dependencies": ["TSK-008-EXC"],
                "responsible_role": "Civil Contractor",
                "is_outdoor": True,
                "cost_pct": 0.080,
            },
            "TSK-010-STR": {
                "task_id": "TSK-010-STR",
                "task_name": "RCC Columns, Shear Walls & Floor Slabs Erection",
                "description": "Multi-floor superstructure casting, tower crane operations, and concrete pump cycling.",
                "stage": ProjectStage.STRUCTURAL_CONSTRUCTION,
                "work_package": "WP-07 Civil Superstructure",
                "duration_days": d_structural,
                "dependencies": ["TSK-009-FND"],
                "responsible_role": "Civil Contractor",
                "is_outdoor": True,
                "cost_pct": 0.350,
            },
            "TSK-011-MSN": {
                "task_id": "TSK-011-MSN",
                "task_name": "AAC Block Masonry & External Facade Walls",
                "description": "Autoclaved aerated block internal partitions, lintels, and perimeter envelope walls.",
                "stage": ProjectStage.MASONRY_ENVELOPE,
                "work_package": "WP-08 Building Envelope",
                "duration_days": d_masonry,
                "dependencies": ["TSK-010-STR"],
                "responsible_role": "Masonry Subcontractor",
                "is_outdoor": False,
                "cost_pct": 0.060,
            },
            "TSK-012-ROF": {
                "task_id": "TSK-012-ROF",
                "task_name": "Terrace Screed, Parapet & Thermal Insulation",
                "description": "Terrace weatherproofing, solar reflectance coating, and parapet concrete coping.",
                "stage": ProjectStage.ROOFING_WATERPROOFING,
                "work_package": "WP-08 Building Envelope",
                "duration_days": d_roofing,
                "dependencies": ["TSK-010-STR"],
                "responsible_role": "Waterproofing Specialist",
                "is_outdoor": True,
                "cost_pct": 0.020,
            },
            "TSK-013-MEP": {
                "task_id": "TSK-013-MEP",
                "task_name": "Electrical Conduiting, Plumbing Risers & Drainage",
                "description": "Internal concealed electrical wiring, CPVC water supply risers, and sewage soil stacks.",
                "stage": ProjectStage.ELECTRICAL_PLUMBING,
                "work_package": "WP-09 MEP Services",
                "duration_days": d_mep,
                "dependencies": ["TSK-011-MSN"],
                "responsible_role": "MEP Contractor",
                "is_outdoor": False,
                "cost_pct": 0.120,
            },
            "TSK-014-HVC": {
                "task_id": "TSK-014-HVC",
                "task_name": "HVAC Ducting, Fire Hydrants & Elevator Installation",
                "description": "Wet risers, sprinkler grid, ventilation shafts, and high-speed gearless lift rails.",
                "stage": ProjectStage.HVAC_FIRE_PROTECTION,
                "work_package": "WP-09 MEP Services",
                "duration_days": d_hvac_fire,
                "dependencies": ["TSK-013-MEP"],
                "responsible_role": "Fire & Lift Vendors",
                "is_outdoor": False,
                "cost_pct": 0.080,
            },
            "TSK-015-FIN": {
                "task_id": "TSK-015-FIN",
                "task_name": "Flooring, Wall Plaster, Doors/Windows & Paint",
                "description": "Vitrified tiling, gypsum plaster, internal primer/emulsion, and UPVC window fixtures.",
                "stage": ProjectStage.FLOORING_FINISHING,
                "work_package": "WP-10 Architectural Finishes",
                "duration_days": d_finishing,
                "dependencies": ["TSK-013-MEP"],
                "responsible_role": "Finishing Contractor",
                "is_outdoor": False,
                "cost_pct": 0.110,
            },
            "TSK-016-INF": {
                "task_id": "TSK-016-INF",
                "task_name": "Internal Roads, Stormwater Drains & Sewage Plant",
                "description": "PMRDA compliant internal concrete paving, perimeter drainage, and packaged STP plant.",
                "stage": ProjectStage.EXTERNAL_INFRASTRUCTURE,
                "work_package": "WP-11 Site Infrastructure",
                "duration_days": d_external_infra,
                "dependencies": ["TSK-010-STR"],
                "responsible_role": "Civil & Utility Contractor",
                "is_outdoor": True,
                "cost_pct": 0.035,
            },
            "TSK-017-COM": {
                "task_id": "TSK-017-COM",
                "task_name": "Integrated Testing & System Commissioning",
                "description": "Fire safety mock drill, lift load testing, transformer energization, and hydrostatic line tests.",
                "stage": ProjectStage.TESTING_COMMISSIONING,
                "work_package": "WP-12 Closeout",
                "duration_days": d_commissioning,
                "dependencies": ["TSK-014-HVC", "TSK-015-FIN", "TSK-016-INF"],
                "responsible_role": "Commissioning Authority",
                "is_outdoor": False,
                "cost_pct": 0.010,
            },
            "TSK-018-HND": {
                "task_id": "TSK-018-HND",
                "task_name": "Occupancy Certificate (OC) Inspection & Handover",
                "description": "Municipal authority joint inspection for Part-2 OC sanction and client handover.",
                "stage": ProjectStage.HANDOVER,
                "work_package": "WP-12 Closeout",
                "duration_days": d_handover,
                "dependencies": ["TSK-017-COM"],
                "responsible_role": "Project Director",
                "is_outdoor": False,
                "cost_pct": 0.005,
            },
        }

        # Apply any custom PM overrides
        if task_duration_overrides:
            for tid, ov_dur in task_duration_overrides.items():
                if tid in raw_tasks and ov_dur > 0:
                    raw_tasks[tid]["duration_days"] = ov_dur

        # 3. Solve Critical Path Method
        updated_tasks_dict, total_working_days, critical_path = self.cpm_engine.calculate_cpm(raw_tasks)

        # 4. Map Working Day Offsets to Calendar Dates
        schedule_tasks: List[ScheduleTask] = []
        for tid, t in updated_tasks_dict.items():
            es_days = t["early_start_day"]
            dur = t["duration_days"]
            is_outdoor = t.get("is_outdoor", False)

            # Task start calendar date
            t_start = cal.add_working_days(base_start, es_days, is_outdoor_heavy=is_outdoor)
            # Task end calendar date
            t_end = cal.add_working_days(t_start, dur, is_outdoor_heavy=is_outdoor)

            allocated_inr = round(estimated_capex_cr * t.get("cost_pct", 0.05) * 10_000_000.0, 2)
            allocated_cr = round(allocated_inr / 10_000_000.0, 3)

            schedule_tasks.append(
                ScheduleTask(
                    task_id=t["task_id"],
                    task_name=t["task_name"],
                    description=t["description"],
                    stage=t["stage"],
                    work_package=t["work_package"],
                    duration_days=dur,
                    start_date=t_start.isoformat(),
                    end_date=t_end.isoformat(),
                    dependencies=t["dependencies"],
                    responsible_role=t["responsible_role"],
                    cost_allocation_inr=allocated_inr,
                    cost_allocation_crore=allocated_cr,
                    progress_status=TaskStatus.NOT_STARTED,
                    assumptions=f"Calibrated for {max_floors} floors & {round(bua_sqm)} sqm BUA.",
                    provenance="CPWD / Maharashtra PWD Empirical Schedule 2026",
                    confidence=0.90,
                    early_start_day=t["early_start_day"],
                    early_finish_day=t["early_finish_day"],
                    late_start_day=t["late_start_day"],
                    late_finish_day=t["late_finish_day"],
                    total_float_days=t["total_float_days"],
                    free_float_days=t["free_float_days"],
                    is_critical=t["is_critical"],
                )
            )

        # Overall Project End Date
        completion_date = max(t.end_date for t in schedule_tasks) if schedule_tasks else base_start.isoformat()
        comp_date_obj = datetime.date.fromisoformat(completion_date)
        total_calendar_days = (comp_date_obj - base_start).days

        return (
            schedule_tasks,
            total_working_days,
            total_calendar_days,
            base_start.isoformat(),
            completion_date,
            critical_path,
        )

    def generate_schedule(
        self,
        request: Any,
    ) -> Any:
        """
        Unified schedule generator accepting ProjectScheduleRequest or DevelopmentScenario.
        Returns a rich plan object with tasks, milestones, durations, and critical path.
        """
        from .scenario_repository import get_scenario_repository

        # If already a DevelopmentScenario
        if isinstance(request, DevelopmentScenario):
            scen = request
            start_date_str = None
            cal_config = None
            task_overrides = None
        else:
            scen_id = getattr(request, "scenario_id", "default_scen")
            start_date_str = getattr(request, "start_date", None)
            w_days_pw = getattr(request, "working_days_per_week", 6)
            cal_config = ProjectCalendarConfig(working_days_per_week=w_days_pw)
            task_overrides = getattr(request, "task_duration_overrides", None)

            # Try to fetch scenario from repository
            repo = get_scenario_repository()
            scen = repo.get_scenario(scen_id)

            if not scen:
                # Construct synthetic scenario from request parameters
                from .schemas import LandUseZone, PlanningAuthority
                typology = getattr(request, "typology", None) or BuildingTypologyEnum.RESIDENTIAL_STANDARD
                plot_area = float(getattr(request, "plot_area_sqm", None) or 5000.0)
                bua = float(getattr(request, "gross_built_up_area_sqm", None) or (plot_area * 2.0))
                floors = int(getattr(request, "floors_above_ground", None) or 10)

                now_str = datetime.datetime.now(datetime.timezone.utc).isoformat()
                scen = DevelopmentScenario(
                    scenario_id=scen_id,
                    parcel_id="synth_parcel",
                    scenario_name=f"Synthetic {typology.value if hasattr(typology, 'value') else typology}",
                    typology=typology,
                    description="Synthetically generated scenario for project scheduling",
                    blocks=[],
                    gross_plot_area_sqm=plot_area,
                    net_plot_area_sqm=plot_area * 0.9,
                    total_bua_sqm=bua,
                    total_bua_sqft=bua * 10.7639,
                    achieved_fsi=round(bua / max(1.0, plot_area), 2),
                    total_footprint_sqm=plot_area * 0.4,
                    ground_coverage_pct=40.0,
                    open_space_sqm=plot_area * 0.6,
                    open_space_pct=60.0,
                    mandatory_rg_provided_sqm=plot_area * 0.1,
                    parking_bays_required=50,
                    parking_bays_provided=50,
                    estimated_cost_crore=round(bua * 3500.0 / 10000000.0, 2),
                    estimated_duration_months=24,
                    created_at=now_str,
                    updated_at=now_str,
                )

        tasks, total_w_days, total_cal_days, s_date, c_date, crit_path = (
            self.generate_wbs_tasks_for_scenario(
                scenario=scen,
                start_date_str=start_date_str,
                calendar_config=cal_config,
                task_duration_overrides=task_overrides,
            )
        )

        cal = self.calendar_engine if not cal_config else ProjectCalendarEngine(cal_config)
        tasks_dict = {t.task_id: t.model_dump() for t in tasks}
        milestones = cal.generate_milestone_tracking(tasks_dict, s_date)

        class PlanResult:
            def __init__(self, **kwargs):
                self.__dict__.update(kwargs)

        return PlanResult(
            scenario_id=scen.scenario_id,
            parcel_id=scen.parcel_id,
            typology=scen.typology,
            tasks=tasks,
            total_duration_working_days=total_w_days,
            total_duration_calendar_days=total_cal_days,
            start_date=s_date,
            deterministic_completion_date=c_date,
            critical_path_task_ids=crit_path,
            milestones=milestones,
        )


_default_schedule_engine: Optional[ProjectScheduleEngine] = None


def get_project_schedule_engine() -> ProjectScheduleEngine:
    """Retrieve singleton ProjectScheduleEngine."""
    global _default_schedule_engine
    if _default_schedule_engine is None:
        _default_schedule_engine = ProjectScheduleEngine()
    return _default_schedule_engine
