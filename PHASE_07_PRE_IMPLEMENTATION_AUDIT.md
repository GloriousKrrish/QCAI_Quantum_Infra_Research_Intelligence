# PHASE 07 — PRE-IMPLEMENTATION AUDIT & ARCHITECTURAL SPECIFICATION
## Development & Engineering Intelligence Engine
**Generated:** 2026-11-08  
**Author:** Principal Development Intelligence Architect & Scientific Software Systems Engineer  
**Status:** Mandatory Pre-Implementation Audit (Phase 07.1 Foundation)  
**System Target:** QUANTUM ESTATE X | Pune Metropolitan Region (PMR)

---

### 1. AUDIT OBJECTIVE & EXECUTIVE SCOPE

The objective of Phase 07 is to implement the **Development & Engineering Intelligence Engine** for QUANTUM ESTATE X. This engine evaluates what can legitimately and sustainably be developed on a candidate land parcel in the Pune Metropolitan Region (PMRDA, PMC, PCMC, MIDC jurisdictions), identifies multi-dimensional engineering constraints, estimates buildable area and massing, projects construction costs and material schedules, and delivers an auditable development feasibility dossier.

This pre-implementation audit inspects the complete codebase across Phases 01 through 06, identifies reusable mathematical and geospatial assets, isolates gaps, establishes data governance boundaries (preventing artificial FSI or cost fabrication), and specifies the phased implementation roadmap.

---

### 2. AUDIT OF EXISTING REUSABLE SYSTEM ASSETS

A comprehensive scan of the repository reveals substantial reusable architecture that must be extended rather than rebuilt:

| Subsystem | Existing Module / Component | Reusable Capabilities | Integration Strategy in Phase 07 |
| :--- | :--- | :--- | :--- |
| **Cadastral Baseline** | `backend/app/engines/real_estate/land_intelligence.py` | 8 canonical PMRDA land parcels with coordinates, surveyed acreages, prices, zone types, and infrastructure scores. | Directly consume parcel geometries and baseline financial attributes. |
| **Preliminary Feasibility** | `backend/app/engines/real_estate/development_feasibility.py` | Baseline typologies (`residential`, `commercial`, `industrial`, `mixed`), rough FSI heuristics, NBC 2016 / UDCPR 2020 notes. | Refactor and elevate into a fully parameterized, road-width and authority-dependent regulatory engine. |
| **Statutory Geospatial Layers** | `backend/app/engines/geospatial/government_data_ingestion.py` | GeoJSON polygons for PMRDA (7,256 km²), PMC (516 km²), PCMC (181 km²); MIDC Chakan, Bhosari, Hinjawadi SEZ, Kharadi IT; Mula-Mutha river system; Taljai BDP hillslopes; NDA defence buffer. | Zone containment raycasting to automatically detect governing planning authority, river proximity, and statutory overlay restrictions. |
| **Geodetic Projections** | `backend/app/engines/geospatial/coordinate_transform.py` | Accurate ellipsoidal coordinate conversions between WGS-84 (EPSG:4326) and UTM Zone 43N (EPSG:32643). | Compute exact Euclidean plot areas ($m^2$ and sq.ft) and boundary perimeters without spherical distortion. |
| **Infrastructure Engine (Ph 06)** | `backend/app/engines/infrastructure_intelligence/` | 49 verified statutory assets, KD-Tree spatial index, road connectivity, utility substation voltages, Blue/Red floodline hazard buffers, BDP hillslopes. | Directly feed infrastructure proximity, utility headroom caveats, and floodline fatal defect triggers into the engineering risk assessment. |
| **Data Trust & Provenance** | `backend/app/data/provenance/` & `models/schemas.py` | `VerificationStatus` (`VERIFIED_OFFICIAL`, `VERIFIED_OPEN_DATA`, `USER_PROVIDED`, `ESTIMATED`, `SYNTHETIC`, `UNVERIFIED`, `UNAVAILABLE`) and SHA-256 integrity hashes. | Enforce strict provenance labeling across every regulatory parameter, FSI calculation, cost figure, and schedule duration. |
| **Persistent Storage** | `backend/app/engines/data_acquisition/storage_manager.py` | SQLite WAL connection pool, ACID transaction safety, table migrations. | Create persistent `development_evaluations` and `development_scenarios` tables in `quantum_estate_x.db`. |
| **MapLibre Digital Twin** | `frontend/src/components/gis/RealWorldMapLibre.tsx` & `InfrastructureMap.tsx` | MapLibre GL JS v4 3D canvas, Carto Positron / OSM basemaps, 52° tilt, GeoJSON extrusions, interactive marker placement. | Extend to render 3D conceptual building envelopes, setback buffer boundaries, and massing blocks on the actual geographic parcel footprint. |

---

### 3. IDENTIFIED CAPABILITY GAPS & SYSTEM REQUIREMENTS

While the existing platform models parcel scores and rough feasibility heuristics, several critical development intelligence capabilities are currently missing:

1. **Authority-Specific & Road-Width Dependent Regulations:**
   - *Current limitation:* FSI is treated as a static scalar (e.g., 1.75 for residential).
   - *Requirement:* FSI under Maharashtra UDCPR 2020 is a complex piecewise function of:
     * Governing planning authority (PMC, PCMC, PMRDA, MIDC, Cantonment).
     * Plot abutting road width ($<9\text{m}$, $9\text{--}12\text{m}$, $12\text{--}15\text{m}$, $15\text{--}18\text{m}$, $18\text{--}24\text{m}$, $24\text{--}30\text{m}$, $>30\text{m}$).
     * Plot area (different rules for plots under 0.4 ha vs large layouts).
     * FSI composition: Base FSI + Premium FSI (chargeable at 35% of ASR rate) + TDR (Transferable Development Rights) + Ancillary FSI (60% commercial / 80% residential).
2. **Setbacks & Development Envelopes:**
   - *Current limitation:* No calculation of building setbacks or permissible ground coverage.
   - *Requirement:* Standard front setbacks ($3\text{m}$ to $12\text{m}$ based on road width) and side/rear setbacks ($H/3$ or $H/5$ subject to minimums) to calculate the net developable building footprint.
3. **Multi-Scenario Typology Generation:**
   - *Current limitation:* Evaluates single development types in isolation.
   - *Requirement:* Simultaneous generation and side-by-side comparison of 4 to 7 development typologies (Residential, Premium High-Rise, Commercial IT, Warehousing Logistics, Industrial, Mixed-Use) on the identical parcel boundary.
4. **Detailed Construction Cost & Material Quantity Intelligence:**
   - *Current limitation:* Single aggregate rate per square foot.
   - *Requirement:* Structural, Civil, Finishing, MEP, Fire Safety, and Elevator cost sub-components; low/base/high sensitivity envelopes; material quantity breakdowns (concrete $m^3$, reinforcement steel tonnes, cement bags, bricks, flooring) with transparent engineering coefficients.
5. **Critical Path Scheduling (CPM):**
   - *Current limitation:* Duration expressed only as a single integer (months).
   - *Requirement:* 10-stage development timeline with task dependencies, critical path duration, statutory approval leads, and delay risk modeling.
6. **Integrated Engineering Risk & Sustainability Metrics:**
   - *Current limitation:* Risk and sustainability are evaluated in disconnected silos.
   - *Requirement:* Unified 10-dimension risk profile (geotechnical unknowns, floodline proximity, terrain slope, utility access) and sustainability scorecard (rainwater harvesting potential, rooftop solar PV capacity, domestic water demand).

---

### 4. DATA LIMITATIONS & STATUTORY SAFEGUARDS

To maintain scientific credibility and prevent regulatory misrepresentation, Phase 07 enforces strict operational safeguards:

1. **Anti-Hallucination of Development Rights:**
   - Never present an algorithmically estimated built-up area as an approved building permission or sanctioned sanction drawing.
   - When road width or zoning is unverified, the engine must return `REQUIRES_VERIFICATION` or `UNAVAILABLE` rather than defaulting to maximum high-density allowances.
2. **Anti-Fabrication of Material Rates & Geotechnical Data:**
   - Construction cost rates must be explicitly documented as *historical regional benchmarks* (referenced to CPWD / Pune Builders Association benchmarks) and clearly labeled with assumption registers.
   - If no site-specific geotechnical borehole survey is provided, soil-bearing capacity must be reported as `UNKNOWN (Assumed 180-220 kN/m² for preliminary modeling only; geotechnical boreholes required)`.
3. **Anti-Quantum Washing Safeguard:**
   - Deterministic structural arithmetic, FSI formulas, and material quantity multipliers must remain 100% classical.
   - Quantum optimization (QUBO/QAOA) will be reserved strictly for combinatorial scenario selection, portfolio resource allocation, and multi-site capital deployment where mathematically justified.

---

### 5. TARGET BACKEND ARCHITECTURE (`backend/app/engines/development_intelligence/`)

The Phase 07 backend package will be structured modularly:

```
backend/app/engines/development_intelligence/
├── __init__.py                     # Clean package exports
├── config.py                       # Planning authorities, road classifications, UDCPR standard tables
├── schemas.py                      # Pydantic v2 typed contracts (all regulatory, massing, cost, schedule models)
├── development_registry.py         # Statutory reference tables (UDCPR 2020 Tables 6-A, 6-B, 6-C, Setbacks)
├── land_use_engine.py              # Permitted/prohibited activities, DP reservations, zoning checks
├── regulatory_engine.py            # Road-width-dependent FSI, Premium FSI, TDR, and statutory rules
├── zoning_engine.py                # Zone classifications (R1, R2, Commercial, Industrial, Agricultural, BDP)
├── development_rights.py           # Transferable Development Rights (TDR) and premium FSI valuation
├── buildable_area_engine.py        # Gross vs net plot area, mandatory deductions, setbacks, permissible BUA
├── site_constraints.py             # Floodline, BDP, defence, airport funnel, and slope constraint overlays
├── building_typology.py            # Typology profiles (Residential, Commercial, Industrial, Logistics, Mixed-Use)
├── massing_engine.py               # 3D conceptual building blocks, floor plates, heights, open spaces
├── construction_cost_engine.py     # Multi-component cost breakdown (Civil, MEP, Structure, Finishing, Contingency)
├── material_estimator.py           # Material quantities (Concrete, Steel, Cement, Sand, Aggregate, Masonry)
├── project_schedule_engine.py      # 10-stage CPM project scheduling, dependencies, critical path
├── construction_risk_engine.py     # 10-dimension engineering risk analysis & mitigation recommendations
├── sustainability_engine.py        # Rainwater harvesting, solar rooftop PV potential, water/energy demand
├── engineering_scenarios.py        # Multi-scenario generator and comparative trade-off evaluator
├── feasibility_orchestrator.py     # Master orchestrator connecting parcel, rules, cost, schedule & risk
├── provenance.py                   # Cryptographic SHA-256 provenance tracker and validation state manager
└── report_generator.py             # Publication-grade Markdown Development Dossier compiler
```

---

### 6. PHASE 07 IMPLEMENTATION MILESTONES

Implementation will proceed strictly in sequential milestones, verifying tests and builds at each step:

```mermaid
graph TD
    M1["Milestone 07.1: Architecture & Regulatory Foundation"] --> M2["Milestone 07.2: Buildable Area & Development Rights"]
    M2 --> M3["Milestone 07.3: Development Scenarios & Conceptual 3D Massing"]
    M3 --> M4["Milestone 07.4: Construction Cost & Material Quantity Intelligence"]
    M4 --> M5["Milestone 07.5: Project Scheduling (CPM) & Engineering Risk"]
    M5 --> M6["Milestone 07.6: Sustainability & Unified Feasibility Integration"]
    M6 --> M7["Milestone 07.7: Frontend Development Intelligence Studio"]
    M7 --> M8["Milestone 07.8: Full Validation, Regression Closure & Final Dossier"]
```

#### Detailed Milestone Definitions:
- **Milestone 07.1 (Current Focus): Architecture & Regulatory Data Foundation**
  - Implement `config.py`, `schemas.py`, `development_registry.py`, `land_use_engine.py`, `regulatory_engine.py`, `zoning_engine.py`, and `provenance.py`.
  - Author comprehensive test suite in `backend/tests/test_development_intelligence.py` covering regulatory lookups, road width rules, missing data guards, and provenance tracking.
  - Verify 398/398 backend tests continue to pass with zero regressions.
- **Milestone 07.2: Buildable Area and Development Rights Engine**
  - Implement `development_rights.py`, `buildable_area_engine.py`, and `site_constraints.py`.
  - Step-by-step arithmetic deductions (Gross $\to$ Net $\to$ Permissible Ground Coverage $\to$ BUA $\to$ Floors).
- **Milestone 07.3: Building Typology & Conceptual 3D Massing**
  - Implement `building_typology.py`, `massing_engine.py`, and `engineering_scenarios.py`.
  - Multi-scenario generation and MapLibre volumetric extrusion geometries.
- **Milestone 07.4: Construction Cost & Material Quantity Intelligence**
  - Implement `construction_cost_engine.py` and `material_estimator.py`.
  - Multi-component cost breakdown and transparent material bill of quantities (BOQ) estimators.
- **Milestone 07.5: Project Scheduling & Engineering Risk Engine**
  - Implement `project_schedule_engine.py` (CPM network, dependencies) and `construction_risk_engine.py`.
- **Milestone 07.6: Sustainability & Master Feasibility Orchestration**
  - Implement `sustainability_engine.py`, `feasibility_orchestrator.py`, and `report_generator.py`.
  - Database persistence in SQLite WAL (`development_evaluations` table).
- **Milestone 07.7: Development Intelligence Studio Frontend**
  - Build `DevelopmentIntelligenceStudio.tsx`, register route `/development`, and add navigation link in `Sidebar.tsx`.
- **Milestone 07.8: Final Regression Audit, Verification & Closure**
  - End-to-end full regression audit, documentation generation, and OneDrive mirroring.

---

### 7. AUDIT APPROVAL & NEXT STEPS

The audit is complete and confirms that:
1. No existing functionality will be disrupted or duplicated.
2. All statutory rules (UDCPR 2020) will be rigorously parameterized.
3. We are clear to begin **Milestone 07.1 — Architecture and Regulatory Data Foundation**.

