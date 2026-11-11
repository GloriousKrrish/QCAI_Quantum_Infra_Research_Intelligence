# QUANTUM ESTATE X — PHASE 07.5 API REFERENCE
## Development & Engineering Intelligence: Project Scheduling & Risk REST Endpoints

**Base URL:** `/api/development/project`  
**Authentication:** Standard Session / Token (where configured)  
**Response Format:** JSON (RFC 8259)  

---

## 1. Endpoints Overview

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Engine health status, version, WBS stage counts, algorithm specifications |
| `POST` | `/schedule` | Synthesize complete 18-stage construction plan with CPM, cash flow, and risk |
| `POST` | `/critical-path` | Validate arbitrary task DAG and compute Early/Late dates, Total/Free float |
| `POST` | `/resources` | Time-phased workforce and plant machinery mobilization timeline |
| `POST` | `/cashflow` | Monthly S-curve capital expenditure and net progress billing schedule |
| `POST` | `/delay-simulation` | Monte Carlo schedule delay analysis with P50/P80/P90 quantile dates |
| `POST` | `/risks` | 6-dimension engineering risk register evaluation and $5 \times 5$ scoring |
| `POST` | `/compare` | Multi-scenario comparative execution ranking |
| `POST` | `/report` | Generate executive markdown planning dossier |
| `GET` | `/executions/{id}` | Retrieve saved project planning execution from SQLite WAL |
| `GET` | `/executions/scenario/{id}` | Retrieve latest execution for a development scenario |

---

## 2. Detailed Endpoint Contracts

### 2.1 Health Check
- **Endpoint:** `GET /api/development/project/health`
- **Response `200 OK`:**
  ```json
  {
    "status": "healthy",
    "module": "Phase 07.5 Project Scheduling & Engineering Risk Intelligence",
    "engine": "Phase 07.5 Project Planning & Engineering Risk Intelligence Engine",
    "version": "Q4-2026",
    "wbs_stages_count": 18,
    "cpm_algorithm": "Topological Forward/Backward Pass (Kahn DAG)",
    "delay_simulation": "Monte Carlo Stochastic Sampling (PERT/Triangular)",
    "risk_framework": "5x5 Likelihood x Impact Matrix (6 Dimensions)",
    "geotechnical_protocol": "Anti-Hallucination: Unverified soil flagged as UNKNOWN",
    "persistence": "ACID SQLite WAL (quantum_estate_x.db)"
  }
  ```

### 2.2 Synthesize Construction Project Plan
- **Endpoint:** `POST /api/development/project/schedule`
- **Request Body (`ProjectScheduleRequest`):**
  ```json
  {
    "scenario_id": "scen_kharadi_res_01",
    "start_date": "2026-06-01",
    "working_days_per_week": 6,
    "monsoon_buffer": true,
    "quality_tier": "STANDARD"
  }
  ```
- **Response `200 OK` (`ComprehensiveProjectPlanResponse`):**
  Returns complete plan with 18 WBS tasks, critical path array, milestones, resource timeline, monthly cash flow, Monte Carlo results, and risk register.

### 2.3 Solve Critical Path Method (CPM)
- **Endpoint:** `POST /api/development/project/critical-path`
- **Request Body:**
  ```json
  {
    "tasks": [
      {
        "task_id": "T1",
        "name": "Site Survey",
        "duration_days": 5,
        "dependencies": []
      },
      {
        "task_id": "T2",
        "name": "Excavation",
        "duration_days": 10,
        "dependencies": ["T1"]
      }
    ]
  }
  ```
- **Response `200 OK`:**
  ```json
  {
    "is_valid_dag": true,
    "total_working_days": 15,
    "critical_path_task_ids": ["T1", "T2"],
    "tasks": { ... }
  }
  ```

### 2.4 Run Monte Carlo Delay Simulation
- **Endpoint:** `POST /api/development/project/delay-simulation`
- **Request Body (`DelaySimulationRequest`):**
  ```json
  {
    "scenario_id": "scen_kharadi_res_01",
    "simulation_runs": 500,
    "random_seed": 42,
    "target_completion_date": "2028-12-31"
  }
  ```
- **Response `200 OK` (`MonteCarloDelaySimulationResult`):**
  Contains deterministic duration, mean, P50, P80, P90 completion dates, probability of meeting target date, and top uncertainty contributors.

