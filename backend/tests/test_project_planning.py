"""
Phase 07.5 — Project Scheduling & Engineering Risk Intelligence Test Suite.
Validates:
1. Working calendar, Maharashtra gazetted holidays, and monsoon factor calculations.
2. CPM algorithm: DAG validation, Kahn's cycle detection, forward/backward pass, float calculations, critical path.
3. Project schedule generation across 18 stages dynamically scaled to typology, BUA, and floors.
4. Resource scheduler: manpower, supervisory staffing, peak workforce, heavy equipment fleet, crane density.
5. Construction cash-flow S-curve: 20-component Capex distribution, 10% mobilization, 5% retention.
6. Monte Carlo schedule delay simulation: reproducibility, P50/P80/P90 quantile order, uncertainty contributors.
7. Engineering risk engine: 6 dimensions, strict UNKNOWN soil handling, 5x5 scoring matrix.
8. Project scenario comparator: multi-scenario comparative ranking.
9. SQLite WAL persistence and retrieval of project plans.
10. Complete FastAPI REST API endpoints under /api/development/project/*.
"""

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.app.engines.development_intelligence import (
    BuildingTypologyEnum,
    CPMValidationError,
    ComprehensiveProjectPlanResponse,
    DelaySimulationRequest,
    DevelopmentScenario,
    LandUseZone,
    PlanningAuthority,
    ProjectCalendarConfig,
    ProjectCompareRequest,
    ProjectReportRequest,
    ProjectScheduleRequest,
    ProjectStage,
    ResourceUtilizationSnapshot,
    RiskAssessmentRequest,
    ScheduleTask,
    TaskStatus,
    get_critical_path_engine,
    get_engineering_risk_engine,
    get_project_calendar_engine,
    get_project_repository,
    get_project_scenario_comparator,
    get_project_schedule_engine,
    get_resource_scheduler_engine,
    get_risk_scoring_engine,
    get_schedule_risk_engine,
    get_construction_cashflow_engine,
    get_scenario_generator,
    get_scenario_repository,
)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def sample_scenario():
    """Generates and persists a standard test scenario."""
    generator = get_scenario_generator()
    repo = get_scenario_repository()
    scen, _ = generator.generate_scenario_for_typology(
        parcel_id="test_plan_parcel_01",
        parcel_name="Balewadi High Street Sector 9",
        center_lat=18.5789,
        center_lng=73.7707,
        area_acres=3.5,
        road_width_m=30.0,
        zone=LandUseZone.COMMERCIAL_C2,
        authority=PlanningAuthority.PMC,
        typology=BuildingTypologyEnum.RESIDENTIAL_PREMIUM,
    )
    repo.save_scenario(scen)
    return scen


@pytest.fixture
def second_scenario():
    """Generates a second scenario for comparative testing."""
    generator = get_scenario_generator()
    repo = get_scenario_repository()
    scen, _ = generator.generate_scenario_for_typology(
        parcel_id="test_plan_parcel_02",
        parcel_name="Kharadi IT Park Sector 3",
        center_lat=18.5514,
        center_lng=73.9348,
        area_acres=4.0,
        road_width_m=30.0,
        zone=LandUseZone.COMMERCIAL_C2,
        authority=PlanningAuthority.PMC,
        typology=BuildingTypologyEnum.COMMERCIAL_OFFICE,
    )
    repo.save_scenario(scen)
    return scen


# ═══════════════════════════════════════════════════════════════════════
# 1. PROJECT CALENDAR ENGINE TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_project_calendar_working_days():
    calendar = get_project_calendar_engine()
    
    # 6-day work week: Monday to Saturday are working days, Sunday is off
    assert calendar.is_working_day("2026-06-01") is True   # Monday
    assert calendar.is_working_day("2026-06-07") is False  # Sunday
    
    # Maharashtra Gazetted Holiday (Independence Day 2026-08-15)
    assert calendar.is_working_day("2026-08-15") is False
    
    # Gandhi Jayanti (2026-10-02)
    assert calendar.is_working_day("2026-10-02") is False


def test_project_calendar_monsoon_attenuation():
    calendar = get_project_calendar_engine()
    
    # June, July, August, September have 0.70x monsoon attenuation
    assert calendar.get_monsoon_factor("2026-07-15") == 0.70
    assert calendar.get_monsoon_factor("2026-08-10") == 0.70
    
    # Non-monsoon months have 1.0x productivity
    assert calendar.get_monsoon_factor("2026-01-15") == 1.00
    assert calendar.get_monsoon_factor("2026-11-20") == 1.00


def test_project_calendar_add_working_days():
    calendar = get_project_calendar_engine()
    
    # Adding 10 working days starting 2026-06-01 (Mon)
    end_date = calendar.add_working_days("2026-06-01", 10)
    assert calendar.is_working_day(end_date) is True
    assert end_date.isoformat() > "2026-06-10"  # Accounts for Sundays and non-working days


# ═══════════════════════════════════════════════════════════════════════
# 2. CRITICAL PATH METHOD (CPM) ENGINE TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_cpm_known_benchmark_network():
    """
    Benchmark Network:
    A (5d) -> B (3d) -> D (2d)  [Path A-B-D = 10d]
    A (5d) -> C (7d) -> D (2d)  [Path A-C-D = 14d] - CRITICAL
    """
    cpm = get_critical_path_engine()
    
    tasks = [
        ScheduleTask(
            task_id="A",
            task_name="Task A",
            description="Site Survey and soil test",
            stage=ProjectStage.SURVEY_SITE_INVESTIGATION,
            work_package="WP-01",
            duration_days=5,
            start_date="2026-06-01",
            end_date="2026-06-06",
            dependencies=[],
        ),
        ScheduleTask(
            task_id="B",
            task_name="Task B",
            description="Site excavation",
            stage=ProjectStage.EXCAVATION_EARTHWORK,
            work_package="WP-02",
            duration_days=3,
            start_date="2026-06-07",
            end_date="2026-06-10",
            dependencies=["A"],
        ),
        ScheduleTask(
            task_id="C",
            task_name="Task C",
            description="Foundation piling",
            stage=ProjectStage.FOUNDATION_SUBSTRUCTURE,
            work_package="WP-03",
            duration_days=7,
            start_date="2026-06-07",
            end_date="2026-06-14",
            dependencies=["A"],
        ),
        ScheduleTask(
            task_id="D",
            task_name="Task D",
            description="Structural basement",
            stage=ProjectStage.STRUCTURAL_CONSTRUCTION,
            work_package="WP-04",
            duration_days=2,
            start_date="2026-06-15",
            end_date="2026-06-17",
            dependencies=["B", "C"],
        ),
    ]
    
    solved_tasks, crit_path, total_dur = cpm.solve_cpm(tasks)
    
    assert total_dur == 14
    assert crit_path == ["A", "C", "D"]
    
    task_map = {t.task_id: t for t in solved_tasks}
    
    # Task A: Critical
    assert task_map["A"].early_start_day == 0
    assert task_map["A"].early_finish_day == 5
    assert task_map["A"].total_float_days == 0
    assert task_map["A"].is_critical is True
    
    # Task B: Non-critical, Total Float = 14 - 10 = 4 days
    assert task_map["B"].early_start_day == 5
    assert task_map["B"].early_finish_day == 8
    assert task_map["B"].total_float_days == 4
    assert task_map["B"].is_critical is False
    
    # Task C: Critical
    assert task_map["C"].early_start_day == 5
    assert task_map["C"].early_finish_day == 12
    assert task_map["C"].total_float_days == 0
    assert task_map["C"].is_critical is True
    
    # Task D: Critical
    assert task_map["D"].early_start_day == 12
    assert task_map["D"].early_finish_day == 14
    assert task_map["D"].total_float_days == 0
    assert task_map["D"].is_critical is True


def test_cpm_cycle_detection():
    """Validates that cyclic task dependencies raise CPMValidationError."""
    cpm = get_critical_path_engine()
    
    tasks = [
        ScheduleTask(
            task_id="T1", task_name="Task 1", description="", stage=ProjectStage.SURVEY_SITE_INVESTIGATION,
            work_package="WP-01", duration_days=5, start_date="2026-06-01", end_date="2026-06-06", dependencies=["T3"]
        ),
        ScheduleTask(
            task_id="T2", task_name="Task 2", description="", stage=ProjectStage.EXCAVATION_EARTHWORK,
            work_package="WP-02", duration_days=4, start_date="2026-06-07", end_date="2026-06-11", dependencies=["T1"]
        ),
        ScheduleTask(
            task_id="T3", task_name="Task 3", description="", stage=ProjectStage.FOUNDATION_SUBSTRUCTURE,
            work_package="WP-03", duration_days=6, start_date="2026-06-12", end_date="2026-06-18", dependencies=["T2"]
        ),
    ]
    
    with pytest.raises(CPMValidationError) as exc_info:
        cpm.solve_cpm(tasks)
    assert "cycle" in str(exc_info.value).lower() or "circular" in str(exc_info.value).lower()


# ═══════════════════════════════════════════════════════════════════════
# 3. PROJECT SCHEDULE GENERATION TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_project_schedule_generation_18_stages(sample_scenario):
    scheduler = get_project_schedule_engine()
    
    req = ProjectScheduleRequest(
        scenario_id=sample_scenario.scenario_id,
        start_date="2026-07-01",
        typology=sample_scenario.typology,
        plot_area_sqm=sample_scenario.gross_plot_area_sqm,
        gross_built_up_area_sqm=sample_scenario.gross_built_up_area_sqm,
        floors_above_ground=sample_scenario.floors_above_ground,
        basement_levels=sample_scenario.basement_levels,
    )
    
    plan = scheduler.generate_schedule(req)
    
    assert plan.scenario_id == sample_scenario.scenario_id
    assert len(plan.tasks) == 18, "Must generate all 18 standard project stages"
    assert plan.total_duration_working_days > 0
    assert plan.total_duration_calendar_days > plan.total_duration_working_days
    assert len(plan.critical_path_task_ids) > 0
    assert len(plan.milestones) == 9, "Must generate 9 milestone checkpoints"
    
    # Verify stages present
    stages = {t.stage for t in plan.tasks}
    assert ProjectStage.PRELIMINARY_INVESTIGATION in stages
    assert ProjectStage.STRUCTURAL_CONSTRUCTION in stages
    assert ProjectStage.HANDOVER in stages


def test_schedule_typology_duration_scaling():
    scheduler = get_project_schedule_engine()
    
    # Low-rise affordable project (4 floors, 2,000 sqm)
    req_affordable = ProjectScheduleRequest(
        scenario_id="scen_affordable",
        typology=BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE,
        plot_area_sqm=1500.0,
        gross_built_up_area_sqm=2000.0,
        floors_above_ground=4,
        basement_levels=0,
    )
    plan_affordable = scheduler.generate_schedule(req_affordable)
    
    # High-rise premium tower (25 floors, 25,000 sqm)
    req_highrise = ProjectScheduleRequest(
        scenario_id="scen_highrise",
        typology=BuildingTypologyEnum.RESIDENTIAL_PREMIUM,
        plot_area_sqm=10000.0,
        gross_built_up_area_sqm=25000.0,
        floors_above_ground=25,
        basement_levels=2,
    )
    plan_highrise = scheduler.generate_schedule(req_highrise)
    
    assert plan_highrise.total_duration_working_days > plan_affordable.total_duration_working_days * 1.35, \
        "High-rise tower must require significantly longer duration than a low-rise building"


# ═══════════════════════════════════════════════════════════════════════
# 4. RESOURCE SCHEDULER TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_resource_scheduler_profiles(sample_scenario):
    scheduler = get_project_schedule_engine()
    resource_engine = get_resource_scheduler_engine()
    
    req = ProjectScheduleRequest(
        scenario_id=sample_scenario.scenario_id,
        typology=sample_scenario.typology,
        plot_area_sqm=sample_scenario.gross_plot_area_sqm,
        gross_built_up_area_sqm=sample_scenario.gross_built_up_area_sqm,
        floors_above_ground=sample_scenario.floors_above_ground,
        basement_levels=sample_scenario.basement_levels,
    )
    plan = scheduler.generate_schedule(req)
    snapshots = resource_engine.generate_resource_schedule(plan.tasks, sample_scenario.typology)
    
    assert len(snapshots) == len(plan.tasks)
    
    # Structural superstructure should have peak workforce
    superstructure_snap = next(s for s in snapshots if s.stage == ProjectStage.STRUCTURAL_CONSTRUCTION)
    assert superstructure_snap.total_workforce >= 50
    assert superstructure_snap.skilled_labour_count > superstructure_snap.unskilled_labour_count
    assert superstructure_snap.tower_crane_count >= 1


# ═══════════════════════════════════════════════════════════════════════
# 5. CONSTRUCTION CASH-FLOW S-CURVE TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_construction_cashflow_scurve(sample_scenario):
    scheduler = get_project_schedule_engine()
    cashflow_engine = get_construction_cashflow_engine()
    
    req = ProjectScheduleRequest(
        scenario_id=sample_scenario.scenario_id,
        typology=sample_scenario.typology,
        plot_area_sqm=sample_scenario.gross_plot_area_sqm,
        gross_built_up_area_sqm=sample_scenario.gross_built_up_area_sqm,
        floors_above_ground=sample_scenario.floors_above_ground,
        basement_levels=sample_scenario.basement_levels,
    )
    plan = scheduler.generate_schedule(req)
    
    # Assume 45.0 Crore Capex
    total_budget_crore = 45.0
    cashflow = cashflow_engine.calculate_cashflow(plan, total_budget_crore=total_budget_crore)
    
    assert cashflow.total_budget_crore == total_budget_crore
    assert cashflow.mobilization_advance_crore == round(total_budget_crore * 0.10, 4)
    assert cashflow.retention_total_crore == round(total_budget_crore * 0.05, 4)
    assert len(cashflow.monthly_items) > 0
    
    # Cumulative percentage at final month should be 100.0%
    last_month = cashflow.monthly_items[-1]
    assert abs(last_month.cumulative_percent - 100.0) < 0.5
    
    # Peak monthly outlay should be positive
    assert cashflow.peak_monthly_funding_crore > 0.5


# ═══════════════════════════════════════════════════════════════════════
# 6. MONTE CARLO SCHEDULE DELAY SIMULATION TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_monte_carlo_delay_simulation(sample_scenario):
    scheduler = get_project_schedule_engine()
    sim_engine = get_schedule_risk_engine()
    
    req = ProjectScheduleRequest(
        scenario_id=sample_scenario.scenario_id,
        typology=sample_scenario.typology,
        plot_area_sqm=sample_scenario.gross_plot_area_sqm,
        gross_built_up_area_sqm=sample_scenario.gross_built_up_area_sqm,
        floors_above_ground=sample_scenario.floors_above_ground,
        basement_levels=sample_scenario.basement_levels,
    )
    plan = scheduler.generate_schedule(req)
    
    sim_req = DelaySimulationRequest(
        scenario_id=sample_scenario.scenario_id,
        simulation_runs=500,
        random_seed=42,
    )
    
    res = sim_engine.run_simulation(plan, sim_req)
    
    assert res.simulation_runs == 500
    assert res.deterministic_duration_days == plan.total_duration_working_days
    
    # Quantile order: P50 <= P80 <= P90
    assert res.median_duration_days <= res.p80_duration_days
    assert res.p80_duration_days <= res.p90_duration_days
    
    # Standard construction delay characteristics
    assert res.mean_duration_days >= res.deterministic_duration_days * 0.95
    assert len(res.top_uncertainty_contributors) > 0
    assert len(res.histogram_bins) > 0


def test_monte_carlo_seed_reproducibility(sample_scenario):
    """Validates that the same random seed yields identical simulation results."""
    scheduler = get_project_schedule_engine()
    sim_engine = get_schedule_risk_engine()
    
    plan = scheduler.generate_schedule(ProjectScheduleRequest(scenario_id=sample_scenario.scenario_id))
    sim_req = DelaySimulationRequest(scenario_id=sample_scenario.scenario_id, simulation_runs=200, random_seed=999)
    
    res1 = sim_engine.run_simulation(plan, sim_req)
    res2 = sim_engine.run_simulation(plan, sim_req)
    
    assert res1.median_duration_days == res2.median_duration_days
    assert res1.p80_duration_days == res2.p80_duration_days
    assert res1.mean_duration_days == res2.mean_duration_days


# ═══════════════════════════════════════════════════════════════════════
# 7. ENGINEERING RISK ENGINE & SCORING TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_engineering_risk_soil_unknown_rule(sample_scenario):
    """Anti-hallucination test: soil conditions must strictly register as UNKNOWN."""
    risk_engine = get_engineering_risk_engine()
    
    register = risk_engine.assess_risks(
        scenario=sample_scenario,
        soil_borehole_report_available=False,
    )
    
    assert "UNKNOWN" in register.soil_data_status
    soil_risk = next((r for r in register.risks if "Borehole" in r.title or "Geotechnical" in r.title or "Soil" in r.title), None)
    assert soil_risk is not None
    assert "Borehole" in soil_risk.description or "borehole" in soil_risk.description.lower()


def test_engineering_risk_dimensions_and_scoring(sample_scenario):
    risk_engine = get_engineering_risk_engine()
    
    register = risk_engine.assess_risks(scenario=sample_scenario)
    
    assert len(register.risks) >= 6, "Must assess across all 6 engineering risk dimensions"
    assert 0 <= register.overall_risk_index <= 100
    
    # 5x5 scoring validation: severity_score = likelihood * impact (1-25)
    for r in register.risks:
        assert 1 <= r.likelihood <= 5
        assert 1 <= r.impact <= 5
        assert r.severity_score == r.likelihood * r.impact
        assert r.residual_score <= r.severity_score


# ═══════════════════════════════════════════════════════════════════════
# 8. PROJECT SCENARIO COMPARATOR TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_project_scenario_comparator():
    comparator = get_project_scenario_comparator()
    scheduler = get_project_schedule_engine()
    
    plan_a = scheduler.generate_schedule(ProjectScheduleRequest(
        scenario_id="scen_residential",
        typology=BuildingTypologyEnum.RESIDENTIAL_STANDARD,
        gross_built_up_area_sqm=8000.0,
        floors_above_ground=10,
    ))
    plan_b = scheduler.generate_schedule(ProjectScheduleRequest(
        scenario_id="scen_commercial",
        typology=BuildingTypologyEnum.COMMERCIAL_OFFICE,
        gross_built_up_area_sqm=15000.0,
        floors_above_ground=18,
    ))
    
    comparison = comparator.compare_plans([plan_a, plan_b])
    
    assert len(comparison["scenarios"]) == 2
    assert "ranking" in comparison
    assert "insights" in comparison


# ═══════════════════════════════════════════════════════════════════════
# 9. SQLITE WAL PERSISTENCE TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_project_repository_save_and_retrieve(sample_scenario):
    scheduler = get_project_schedule_engine()
    repo = get_project_repository()
    
    plan = scheduler.generate_schedule(ProjectScheduleRequest(
        scenario_id=sample_scenario.scenario_id,
        typology=sample_scenario.typology,
    ))
    plan.execution_id = "test_exec_001"
    
    # Save plan
    repo.save_project_plan(plan)
    
    # Retrieve plan
    retrieved = repo.get_project_plan("test_exec_001")
    assert retrieved is not None
    assert retrieved.execution_id == "test_exec_001"
    assert retrieved.scenario_id == plan.scenario_id
    assert len(retrieved.tasks) == len(plan.tasks)


# ═══════════════════════════════════════════════════════════════════════
# 10. FASTAPI REST API ENDPOINT TESTS
# ═══════════════════════════════════════════════════════════════════════

def test_api_project_health(client):
    res = client.get("/api/development/project/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] in ("ok", "healthy")
    assert "Phase 07.5" in data["module"]


def test_api_generate_project_schedule(client, sample_scenario):
    payload = {
        "scenario_id": sample_scenario.scenario_id,
        "start_date": "2026-08-01",
        "typology": sample_scenario.typology.value,
        "gross_built_up_area_sqm": sample_scenario.gross_built_up_area_sqm,
        "floors_above_ground": sample_scenario.floors_above_ground,
    }
    res = client.post("/api/development/project/schedule", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["scenario_id"] == sample_scenario.scenario_id
    assert "tasks" in data
    assert len(data["tasks"]) == 18
    assert "critical_path_task_ids" in data
    assert "delay_simulation" in data
    assert "cashflow_plan" in data
    assert "risk_register" in data


def test_api_solve_critical_path(client):
    payload = {
        "tasks": [
            {"task_id": "T1", "name": "Task 1", "stage": "SURVEY_SITE_INVESTIGATION", "duration_days": 4, "dependencies": []},
            {"task_id": "T2", "name": "Task 2", "stage": "EXCAVATION_EARTHWORK", "duration_days": 6, "dependencies": ["T1"]},
        ]
    }
    res = client.post("/api/development/project/critical-path", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["total_working_days"] == 10
    assert data["critical_path_task_ids"] == ["T1", "T2"]


def test_api_run_delay_simulation(client, sample_scenario):
    payload = {
        "scenario_id": sample_scenario.scenario_id,
        "simulation_runs": 300,
        "random_seed": 42,
    }
    res = client.post("/api/development/project/delay-simulation", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["simulation_runs"] == 300
    assert data["median_duration_days"] <= data["p80_duration_days"]


def test_api_assess_engineering_risks(client, sample_scenario):
    payload = {
        "scenario_id": sample_scenario.scenario_id,
        "soil_borehole_report_available": False,
    }
    res = client.post("/api/development/project/risks", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "UNKNOWN" in data["soil_data_status"]
    assert len(data["risks"]) >= 6


def test_api_compare_project_scenarios(client, sample_scenario, second_scenario):
    payload = {
        "scenario_ids": [sample_scenario.scenario_id, second_scenario.scenario_id]
    }
    res = client.post("/api/development/project/compare", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "scenarios" in data
    assert "ranking" in data


def test_api_generate_project_report(client, sample_scenario):
    payload = {
        "scenario_id": sample_scenario.scenario_id
    }
    res = client.post("/api/development/project/report", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "report_markdown" in data
    assert "# QUANTUM ESTATE X — PROJECT PLANNING & ENGINEERING RISK DOSSIER" in data["report_markdown"]
    assert "STATUTORY DISCLAIMER" in data["report_markdown"]
