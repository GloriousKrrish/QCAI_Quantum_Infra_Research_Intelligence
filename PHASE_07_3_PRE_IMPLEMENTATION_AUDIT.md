# PHASE 07.3 — PRE-IMPLEMENTATION AUDIT & SYSTEM SPECIFICATION
## Development Scenario Generation & Conceptual 3D Massing Engine
**Generated:** 2026-11-09  
**Author:** Principal Development Intelligence Architect & Scientific Systems Engineer  
**Status:** Approved Pre-Implementation Audit  
**Scope:** Phase 07.3 Interactive Land-to-Development Intelligence

---

### 1. AUDIT OBJECTIVE & EXECUTIVE SCOPE

Phase 07.3 extends the **Development & Engineering Intelligence Engine** established in Phase 07.1 into an interactive scenario generation, regulatory validation, and conceptual 3D massing platform. It bridges the gap between land parcel intelligence and physical development planning by translating regulatory entitlements (UDCPR 2020) and site constraints into configurable 3D building blocks situated on actual geographic parcels in the Pune Metropolitan Region (PMR).

**Core Operating Principle:**  
This is a **conceptual development-planning tool** for feasibility analysis, spatial envelope verification, and capital allocation. It is explicitly **not** a certified architectural CAD/BIM model or structural engineering drawing. All generated building volumes and envelopes carry explicit geometry classifications, provenance tags, and regulatory validation badges.

---

### 2. REPOSITORY AUDIT OF EXISTING ENGINE ASSETS

Before writing code, an exhaustive audit of the existing codebase was conducted:

| Subsystem / Path | Existing Capability | Reusability in Phase 07.3 |
| :--- | :--- | :--- |
| **`development_intelligence/config.py`** | Planning authorities (PMRDA, PMC, PCMC, MIDC), road width tiers, statutory references, engineering constants ($43,560\text{ sqft/acre}$, $10.7639\text{ sqft/m}^2$). | Directly utilized for floor plate, area, and road setback lookups. |
| **`development_intelligence/development_registry.py`** | UDCPR 2020 Table 6-A FSI lookups, Table 6-B front setbacks ($3\text{m}$ to $12\text{m}$), side/rear setbacks ($H/3$, $H/5$, min $3\text{m}$), ground coverage norms, layout deductions (10% RG for $\ge 0.4$ ha). | Primary statutory benchmark engine for validating scenario BUA, coverage, and heights. |
| **`development_intelligence/zoning_engine.py`** | Spatial identification of statutory zones (Chakan MIDC, Bhosari MIDC, Hinjawadi SEZ, Kharadi EON, Taljai BDP, NDA Defence buffer). | Governs permitted typologies and flags non-development zones (BDP). |
| **`development_intelligence/land_use_engine.py`** | Evaluates permissibility across typologies; flags EIA 2006 Environment Clearance ($>20,000\text{ m}^2$). | Direct integration into `scenario_validator.py` to prevent illegal land uses. |
| **`development_intelligence/regulatory_engine.py`** | Synthesizes authority, zone, FSI breakdown, setbacks, and height ceilings with SHA-256 provenance hashing. | Generates baseline regulatory envelope for every scenario. |
| **`geospatial/coordinate_transform.py`** | Forward and inverse Transverse Mercator projections: WGS-84 (EPSG:4326) $\leftrightarrow$ UTM Zone 43N (EPSG:32643). | Enables metric 2D coordinate calculations (meters) for building footprint offsets, setbacks, and rotations without spherical distortion. |
| **`data/provenance/verification.py`** | Validates WGS-84 coordinates, GeoJSON Polygons, and generates approximate rectangular bounding perimeters (`generate_approximate_parcel_polygon`). | Used as geometric boundary when surveyor cadastral polygon is pending. |
| **`data_acquisition/storage_manager.py`** | SQLite WAL connection pool with thread-local ACID transaction safety. | Manages persistent `development_scenarios` table with full version history and duplication support. |
| **`frontend/src/components/gis/RealWorldMapLibre.tsx`** | MapLibre GL JS v4 with 3D perspective pitch (52°), Carto Positron / OSM tiles, and 3D building extrusion layers. | Architectural blueprint for rendering 3D conceptual building blocks on actual parcel footprints. |

---

### 3. MISSING COMPONENTS & ARCHITECTURAL GAPS IDENTIFIED

1. **Building Typology Specification Engine (`building_typology.py`):**
   - *Status:* Missing.
   - *Requirement:* Must support 9 distinct typologies:
     1. Affordable Residential
     2. Standard Residential Apartments
     3. Premium Residential Apartments
     4. Commercial Office
     5. Retail Commercial
     6. Industrial Manufacturing
     7. Logistics & Warehousing
     8. Mixed-Use Integrated
     9. Institutional Development
   - Each typology must define floor-to-floor heights, typical floor plates, core/circulation ratios, parking norms (NBC 2016 Part 3), structural complexity, and MEP tiers.
2. **Development Scenario Generator (`scenario_generator.py`):**
   - *Status:* Missing.
   - *Requirement:* Translates parcel acreage and regulatory profile into multiple alternative development scenarios (Residential vs Commercial vs Mixed-Use vs Industrial vs Logistics) with discrete building block allocation.
3. **Scenario Capacity Validator (`scenario_validator.py`):**
   - *Status:* Missing.
   - *Requirement:* Audits proposed built-up area, ground coverage, building heights, setbacks, and environmental restrictions against UDCPR 2020 rules, returning validation tiers (`WITHIN_VERIFIED_LIMITS`, `WITHIN_INDICATIVE_LIMITS`, `EXCEEDS_DEVELOPMENT_CAPACITY`, `CONSTRAINT_VIOLATION`, `REQUIRES_REGULATORY_REVIEW`, `BLOCKED`).
4. **Conceptual 3D Massing Engine (`massing_engine.py`):**
   - *Status:* Missing.
   - *Requirement:* Generates 3D GeoJSON FeatureCollections containing building footprints, heights, floor counts, colors, open spaces, and parking zones within the setback-buffered parcel envelope.
5. **Scenario Comparison & Trade-off Engine (`scenario_comparator.py`):**
   - *Status:* Missing.
   - *Requirement:* Side-by-side benchmark of alternative scenarios with configurable multi-criteria weighting (BUA efficiency, open space, capital requirement, risk score).
6. **Scenario Editor & Version Control (`scenario_editor.py`):**
   - *Status:* Missing.
   - *Requirement:* Allows parametric modifications (moving/rotating blocks, altering floor counts) and branches immutable scenario versions in SQLite WAL.
7. **REST API Router (`routes_development_intelligence.py`):**
   - *Status:* Missing.
   - *Requirement:* Endpoints for typologies, scenario generation, validation, 3D massing GeoJSON, comparisons, and persistence.
8. **Frontend Scenario Studio (`DevelopmentScenarioStudio.tsx`):**
   - *Status:* Missing.
   - *Requirement:* Interactive porcelain-white workspace with 3D MapLibre view, scenario switcher, building block inspector, validation alerts, and version drawer.

---

### 4. GEODETIC & GEOMETRIC TRANSFORMATION METHODOLOGY

Building footprints must be mathematically positioned within the parcel without crossing setback lines. The engine implements a geodetic pipeline:
1. **Projection:** Project parcel WGS-84 coordinates to metric UTM Zone 43N (meters East, meters North) using `wgs84_to_utm43n`.
2. **Setback Inset:** Compute the setback envelope polygon by offsetting plot boundaries inward by front setback ($S_f$) and side/rear margins ($S_{sr}$).
3. **Massing Block Placement:** Compute optimal building block coordinates (e.g. $[X_i, Y_i]$) oriented along the primary road frontage with required inter-block fire spacing (NBC 2016 Part 4: min 6.0m to 9.0m).
4. **Inverse Projection:** Unproject metric building vertices back to WGS-84 (`utm43n_to_wgs84`) for standard GeoJSON compatibility in MapLibre GL.

---

### 5. PERSISTENCE SCHEMA (`development_scenarios` in SQLite WAL)

```sql
CREATE TABLE IF NOT EXISTS development_scenarios (
    scenario_id TEXT PRIMARY KEY,
    parcel_id TEXT NOT NULL,
    parent_scenario_id TEXT,
    version INTEGER NOT NULL DEFAULT 1,
    typology TEXT NOT NULL,
    scenario_name TEXT NOT NULL,
    input_parameters JSON NOT NULL,
    regulatory_snapshot JSON NOT NULL,
    validation_result JSON NOT NULL,
    massing_geometry JSON NOT NULL,
    provenance_record JSON NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_dev_scenarios_parcel ON development_scenarios(parcel_id);
```

---

### 6. IMPLEMENTATION ROADMAP FOR PHASE 07.3

1. **Step 1:** Extend `schemas.py` with Phase 07.3 models (Typology, Scenario, BuildingBlock, MassingGeometry, Validation, Comparison).
2. **Step 2:** Implement `building_typology.py` (9 configurable typologies).
3. **Step 3:** Implement `scenario_generator.py` (multi-scenario generator).
4. **Step 4:** Implement `scenario_validator.py` (statutory capacity validation).
5. **Step 5:** Implement `massing_engine.py` (3D building footprint & volume generator).
6. **Step 6:** Implement `scenario_comparator.py` (trade-off & scoring engine).
7. **Step 7:** Implement `scenario_editor.py` & SQLite WAL persistence.
8. **Step 8:** Create `backend/app/api/routes_development_intelligence.py` and register in `backend/main.py`.
9. **Step 9:** Author dedicated test suite `backend/tests/test_development_scenarios.py` and run full regression suite.
10. **Step 10:** Build `DevelopmentScenarioStudio.tsx` in frontend, wire routing in `App.tsx`, and update `Sidebar.tsx`.
11. **Step 11:** Author documentation, update status/changelog, and mirror to OneDrive.

