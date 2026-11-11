# QUANTUM ESTATE X
## PHASE 07.3 — ARCHITECTURAL SPECIFICATION & SYSTEM DESIGN
### Development Scenario Generation & Conceptual 3D Massing Engine

---

## 1. Executive Summary & Purpose

Phase 07.3 transforms QUANTUM ESTATE X from an analytical parcel intelligence engine into an interactive, volumetric **Land-to-Development Feasibility & 3D Conceptual Massing Studio**.

### Critical Scope Boundary
> [!IMPORTANT]
> **Conceptual Planning Disclaimer**: The Phase 07.3 Engine is an enterprise development planning, massing envelope synthesis, and statutory capacity screening tool. It is **explicitly not** an architectural CAD/BIM drafting suite, certified structural engineering calculation, or stamp-ready statutory plan sanction submission. All geometric extrusions, cost numbers, and timelines are indicative feasibility benchmarks.

---

## 2. Core Architectural Pillars

```
+---------------------------------------------------------------------------------------+
|                                    QUANTUM ESTATE X                                   |
|                          PHASE 07.3 MASSING & SCENARIO ENGINE                          |
+---------------------------------------------------------------------------------------+
                                           |
         +---------------------------------+---------------------------------+
         |                                 |                                 |
         v                                 v                                 v
+-----------------------+       +-----------------------+       +-----------------------+
|  TYPOLOGY REGISTRY    |       |   REGULATORY ENGINE   |       |   GEODETIC MASSING    |
| 9 Canonical Profiles  |       |   UDCPR 2020 Tables   |       |  UTM Zone 43N Insets  |
| F2F, Core %, Coverage |       |  Base + Premium + TDR |       | MapLibre Extrusions   |
+-----------------------+       +-----------------------+       +-----------------------+
         |                                 |                                 |
         +---------------------------------+---------------------------------+
                                           |
                                           v
                        +-------------------------------------+
                        |     DEVELOPMENT SCENARIO GENERATOR   |
                        | Multi-Block Decomposition (Towers)  |
                        | Net Area Deductions (RG, Amenities) |
                        | Capex & Timeline Benchmark Indices  |
                        +-------------------------------------+
                                           |
                    +----------------------+----------------------+
                    |                                             |
                    v                                             v
+---------------------------------------+     +---------------------------------------+
|      SCENARIO VALIDATION ENGINE       |     |     SCENARIO COMPARATOR ENGINE        |
| Multi-Point Statutory & Site Audit    |     | Multi-Criteria Scoring (Yield, Capex) |
| FSI, Coverage, Height, Setback Checks |     | Trade-Off Analytical Leaderboard      |
+---------------------------------------+     +---------------------------------------+
                    |                                             |
                    +----------------------+----------------------+
                                           |
                                           v
                        +-------------------------------------+
                        |     SQLITE REPOSITORY (WAL MODE)    |
                        | Versioned Revisions & Block Edits   |
                        +-------------------------------------+
                                           |
                                           v
                        +-------------------------------------+
                        |     FASTAPI ROUTER & MAPLIBRE 3D    |
                        | /api/development/* Endpoints        |
                        | Isometric 3D Viewport Controls      |
                        +-------------------------------------+
```

---

## 3. Module Breakdown & File Map

| Subsystem Component | Module Location | Core Responsibility |
|:---|:---|:---|
| **Pydantic Data Contracts** | `backend/app/engines/development_intelligence/schemas.py` | Typed schemas for typologies, massing blocks, scenarios, validation, and comparisons. |
| **Typology Registry** | `backend/app/engines/development_intelligence/building_typology.py` | Canonical parameters for 9 building typologies under NBC 2016 and UDCPR 2020. |
| **3D Massing Engine** | `backend/app/engines/development_intelligence/massing_engine.py` | Geodetic projections (UTM 43N), setback insetting, building blocks layout, and MapLibre GeoJSON. |
| **Scenario Generator** | `backend/app/engines/development_intelligence/scenario_generator.py` | Synthesizes multi-block development scenarios with statutory deductions and preliminary costing. |
| **Scenario Validator** | `backend/app/engines/development_intelligence/scenario_validator.py` | Statutory checks for FSI, ground coverage, setbacks, building heights, open space, and overlays. |
| **Scenario Comparator** | `backend/app/engines/development_intelligence/scenario_comparator.py` | Multi-criteria evaluation, trade-off narrative, and scenario ranking across 4 objective profiles. |
| **Scenario Repository** | `backend/app/engines/development_intelligence/scenario_repository.py` | Persistent SQLite storage in `quantum_estate_x.db`, revision branching, and block edits. |
| **REST API Router** | `backend/app/api/routes_development_intelligence.py` | FastAPI endpoints under `/api/development/*` for scenarios, typologies, massing, and audits. |
| **MapLibre 3D Massing** | `frontend/src/components/development/MassingMap3D.tsx` | Interactive 3D WebGL viewport with pitch controls, fill-extrusion layers, and setback outlines. |
| **Scenario Studio UI** | `frontend/src/components/development/DevelopmentScenarioStudio.tsx` | Porcelain-white interactive command center for scenario switching, block editing, and comparison. |

---

## 4. Key Mathematical & Regulatory Formulations

### 4.1 Geodetic Coordinate Reference System
- **Geographic CRS**: WGS-84 (`EPSG:4326`) in decimal degrees $[\lambda, \phi]$.
- **Projected Metric Plane**: Universal Transverse Mercator (UTM) Zone 43N (`EPSG:32643`), Central Meridian $75^\circ\text{ E}$.
- Metric transformations eliminate latitude-dependent spherical cosine distortions, ensuring exact setbacks in meters:
  $$\Delta x = \text{Easting}_2 - \text{Easting}_1, \quad \Delta y = \text{Northing}_2 - \text{Northing}_1$$
  $$\text{Distance} = \sqrt{\Delta x^2 + \Delta y^2}$$

### 4.2 Net Developable Plot Area Formula
$$\text{Net Plot Area} = \text{Gross Plot Area} - \text{Road Widening} - \text{Statutory Amenity Space}$$
- Amenity space deduction = $5.0\%$ of Gross Area for layouts $\ge 1.0\text{ ha}$ ($10,000\text{ m}^2$) under UDCPR Clause 3.5.
- Recreational Open Space (RG) = $10.0\%$ of Net Area retained on contiguous unpaved ground for layouts $\ge 0.40\text{ ha}$ ($4,000\text{ m}^2$) under UDCPR Clause 3.4.

### 4.3 Permissible Built-Up Area (BUA)
$$\text{Permissible BUA} = \text{Net Plot Area} \times (\text{Base FSI} + \text{Premium FSI} + \text{TDR})$$
governed strictly by abutting road width tiers under UDCPR 2020 Table 6-A.

