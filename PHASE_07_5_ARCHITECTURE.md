# QUANTUM ESTATE X — PHASE 07.5 ARCHITECTURE
## Project Scheduling & Engineering Risk Intelligence System Architecture

**Document ID:** `QEX-ARCH-07.5`  
**Phase:** Phase 07.5 — Project Scheduling, Critical Path Method, Resource Planning & Engineering Risk Register  
**Jurisdiction:** Pune Metropolitan Region (PMRDA / PMC / PCMC), Maharashtra, India  
**Status:** Certified & Implemented  
**Date:** November 2026  

---

## 1. Executive Summary & Vision

Phase 07.5 introduces deterministic project scheduling and multi-dimensional engineering risk intelligence to the QUANTUM ESTATE X ecosystem. Building directly upon the spatial scenarios of Phase 07.3 and the 20-component construction cost breakdowns of Phase 07.4, Phase 07.5 translates physical built-up area and structural parameters into an executable 18-stage Work Breakdown Structure (WBS).

The system integrates:
1. **Deterministic Critical Path Method (CPM):** Directed Acyclic Graph (DAG) cycle detection via Kahn's algorithm, forward pass (Early Start, Early Finish), backward pass (Late Start, Late Finish), and float calculations ($TF = LS - ES, FF = \min(ES_{succ}) - EF$).
2. **Calendar & Monsoon Attenuation:** Working-day calendars (5/6/7 day shifts) factoring Maharashtra statutory gazetted holidays and empirical monsoon productivity dampening (0.70x from June 15 to September 30).
3. **Time-Phased Resource Mobilization:** Skilled/unskilled manpower, supervision staffing, and heavy equipment allocation (tower cranes, boom pumps, passenger hoists, excavators) with site conflict and density alerts.
4. **Capital Expenditure S-Curve:** Monthly distribution of 20 Capex categories, 10% mobilization advance recovery, 5% contractor retention withholdings, and progress billings.
5. **Monte Carlo Delay Simulation:** 500–1000 stochastic iterations with PERT/triangular distributions, computing P50, P80, and P90 completion dates and identifying top uncertainty drivers.
6. **Multi-Dimensional Engineering Risk Register:** 6 risk categories (Site/Geotechnical, Environmental, Structural, Infrastructure, Regulatory, Financial) with a $5 \times 5$ Likelihood $\times$ Impact matrix and strict unknown soil handling.
7. **ACID SQLite WAL Persistence:** Table `project_planning_executions` storing comprehensive plan snapshots with SHA-256 provenance hashes.

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                      QUANTUM ESTATE X — PHASE 07.5 PIPELINE                      │
└─────────────────────────────────────────────────────────────────────────────────┘
                                         │
                 ┌───────────────────────┴───────────────────────┐
                 ▼                                               ▼
   Phase 07.3 Development Scenario                 Phase 07.4 Cost Estimate
   (BUA, Floors, Footprint, Typology)              (20 Capex Components, INR Cr)
                 │                                               │
                 └───────────────────────┬───────────────────────┘
                                         ▼
                     ┌───────────────────────────────────────┐
                     │         ProjectScheduleEngine         │
                     │  - Generates 18-Stage WBS Tasks       │
                     │  - Dynamically scales task durations  │
                     └───────────────────┬───────────────────┘
                                         │
                 ┌───────────────────────┼───────────────────────┐
                 ▼                       ▼                       ▼
    ┌────────────────────────┐┌──────────────────────┐┌──────────────────────┐
    │   CriticalPathEngine   ││ ProjectCalendarEngine││ ResourceScheduler    │
    │ - Kahn's DAG cycle chk ││ - Maharashtra Gaz.   ││ - Skilled/unskilled  │
    │ - Forward sweep (ES/EF)││ - 0.70x Monsoon Damp.││ - Tower Cranes/Pumps │
    │ - Backward sweep(LS/LF)││ - 9 Milestones (M1-M9││ - Site Congestion    │
    │ - Zero Float = CritPath││ - ISO Date mapping   ││ - Over-allocation    │
    └────────────┬───────────┘└──────────┬───────────┘└──────────┬───────────┘
                 │                       │                       │
                 └───────────────────────┼───────────────────────┘
                                         ▼
                 ┌───────────────────────────────────────────────┐
                 │       ConstructionCashFlowEngine              │
                 │ - Monthly S-Curve Capex Outflows              │
                 │ - 10% Mobilization Advance in Month 1         │
                 │ - 5% Contractor Retention Reserve             │
                 │ - Net Progress Billing Milestones             │
                 └───────────────────────┬───────────────────────┘
                                         │
                 ┌───────────────────────┴───────────────────────┐
                 ▼                                               ▼
    ┌─────────────────────────┐                     ┌────────────────────────┐
    │ ScheduleRiskSimulation  │                     │ EngineeringRiskEngine  │
    │ - Monte Carlo (500 runs)│                     │ - 6 Risk Dimensions    │
    │ - Seed 42 Reproducibility│                    │ - Unknown Soil Rule    │
    │ - P50 / P80 / P90 Dates │                     │ - 5x5 LikelihoodxImpact│
    │ - Top Uncertainty Drivers│                    │ - Residual Risk Calc   │
    └────────────┬────────────┘                     └───────────┬────────────┘
                 │                                               │
                 └───────────────────────┬───────────────────────┘
                                         ▼
                     ┌───────────────────────────────────────┐
                     │    ProjectPlanningRepository (WAL)    │
                     │ - Table: project_planning_executions  │
                     │ - SHA-256 Provenance Ledger           │
                     └───────────────────┬───────────────────┘
                                         ▼
                     ┌───────────────────────────────────────┐
                     │  Frontend ProjectPlanningStudio.tsx   │
                     │ - 12 Interactive Porcelain Workspaces │
                     └───────────────────────────────────────┘
```

---

## 2. Component Subsystem Architecture

### 2.1 Project Calendar Engine (`project_calendar.py`)
- Models 5, 6, and 7-day working weeks.
- Enforces statutory Maharashtra gazetted holidays for Pune/PMRDA jurisdiction (Republic Day, Holi, Gudi Padwa, Ambedkar Jayanti, Maharashtra Day, Independence Day, Ganesh Chaturthi, Gandhi Jayanti, Diwali, Christmas).
- Implements monsoon productivity attenuation factor of $0.70\times$ for outdoor civil works during June, July, August, and September.
- Translates integer working-day offsets into ISO 8601 calendar dates (`YYYY-MM-DD`).

### 2.2 Critical Path Method Engine (`critical_path_engine.py`)
- Validates Directed Acyclic Graph (DAG) integrity using Kahn's topological sort; raises `CPMValidationError` on circular dependencies.
- Forward Pass:
  $$ES_j = \max_{i \in Pred(j)} (EF_i), \quad EF_j = ES_j + D_j$$
- Backward Pass:
  $$LF_i = \min_{j \in Succ(i)} (LS_j), \quad LS_i = LF_i - D_i$$
- Float Calculations:
  $$\text{Total Float (TF)} = LS_i - ES_i = LF_i - EF_i$$
  $$\text{Free Float (FF)} = \min_{j \in Succ(i)} (ES_j) - EF_i$$
- Critical Path Identification: Activities where $TF = 0$.

### 2.3 Project Schedule Engine (`project_schedule_engine.py`)
Synthesizes the standard 18-stage Work Breakdown Structure:
1. `TSK-001-INV`: Preliminary Site Due Diligence & Boundary Survey
2. `TSK-002-SRV`: Detailed Topographical & Drone LiDAR Survey
3. `TSK-003-DSN`: Architectural Concept & Structural Schematics
4. `TSK-004-APP`: Statutory PMRDA Sanction & MoEF Environmental Clearance
5. `TSK-005-PRC`: Contractor Tender & Long-Lead Procurement
6. `TSK-006-MOB`: Site Mobilization & Temporary Utilities
7. `TSK-007-PRP`: Ground Clearing, Grubbing & Perimeter Barricading
8. `TSK-008-EXC`: Bulk Earthwork Excavation & Dewatering
9. `TSK-009-FND`: Piling / Raft Foundation & Substructure Retaining Walls
10. `TSK-010-STR`: RCC Superstructure Erection & PT Slabs
11. `TSK-011-MSN`: AAC Block Masonry & External Facade Walls
12. `TSK-012-ROF`: Terrace Screed, Parapet & Thermal Insulation
13. `TSK-013-MEP`: Electrical Conduiting, Plumbing Risers & Drainage
14. `TSK-014-HVC`: HVAC Ducting, Fire Hydrants & Elevator Installation
15. `TSK-015-FIN`: Flooring, Gypsum Plaster, UPVC Windows & Painting
16. `TSK-016-INF`: Internal Concrete Roads, Stormwater Drains & STP
17. `TSK-017-COM`: Integrated Testing, Commissioning & Fire Mock Drill
18. `TSK-018-HND`: Municipal Part-2 OC Sanction & Client Handover

### 2.4 Resource Scheduler (`resource_scheduler.py`)
- Translates task activities into monthly manpower profiles:
  - Skilled artisans (masons, bar benders, shuttering carpenters, plumbers, electricians).
  - Unskilled helpers and earthwork labour.
  - Resident site engineers and QA/QC supervisors.
- Manages heavy plant equipment deployments:
  - Fixed-base tower cranes (scaled by building height and footprint).
  - Stationary high-pressure concrete pumps.
  - Hydraulic crawler excavators and dumpers.
  - External twin-cage passenger-and-material hoists.
- Detects equipment conflicts and crane radius overlaps.

### 2.5 Construction Cash Flow Engine (`construction_cashflow_engine.py`)
- Maps the 20-component Capex budget from Phase 07.4 across project months following WBS progress.
- Allocates a 10% mobilization advance at Month 1.
- Withholds a 5% contractor retention reserve across progress billings.
- Tracks monthly planned spend, cumulative spend, and budget utilization percentages.

### 2.6 Schedule Risk & Monte Carlo Simulation Engine (`schedule_risk_engine.py`)
- Evaluates stochastic variability across 500–1000 simulated iterations.
- Applies PERT / triangular distribution sampling to task durations:
  - Optimistic duration: $D_{opt} = 0.85 \times D$
  - Most likely duration: $D_{mode} = 1.00 \times D$
  - Pessimistic duration: $D_{pess} = 1.45 \times D$ (further compounded during monsoon months)
- Computes P50 (median), P80 (recommended commitment), and P90 (worst-case contingency) dates.
- Identifies top uncertainty contributors based on delay sensitivity index.

### 2.7 Engineering Risk Engine (`engineering_risk_engine.py`)
- Assesses risks across 6 critical dimensions:
  1. **Site & Geotechnical:** Subsurface bearing capacity, high water table, slope stability.
  2. **Environmental:** Proximity to river blue lines, PMRDA hill-slope buffers, tree preservation.
  3. **Structural:** Seismic Zone III detailing, tall building wind shear, thermal expansion.
  4. **Infrastructure:** Inadequate approach road width (<12m), storm drainage capacity, power substation load.
  5. **Regulatory:** RERA registration milestones, SEIAA environmental clearance timeline, Part-2 OC sanction.
  6. **Financial:** Commodity rebar/cement price volatility, cash flow liquidity gaps.
- Anti-Hallucination Protocol: Explicitly flags unverified soil data as `UNKNOWN - Geotechnical Borehole Survey Required`.
- Scores risks on a $5 \times 5$ Likelihood $\times$ Impact matrix (1–25 scale) with mapped severity tiers (`LOW`, `MODERATE`, `HIGH`, `CRITICAL`).

### 2.8 SQLite WAL Repository (`project_repository.py`)
- Provides ACID storage in `backend/app/data/storage/quantum_estate_x.db`.
- Schema:
  ```sql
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
  ```

---

## 3. Technology Stack & Verification
- **Backend:** FastAPI, Python 3.12, SQLite WAL mode, Pydantic v2.
- **Frontend:** React 19, TypeScript 5.8, Tailwind CSS v4, Lucide React.
- **Verification:** 22/22 dedicated unit tests, 456/456 backend regression tests, TypeScript 0-error build.

