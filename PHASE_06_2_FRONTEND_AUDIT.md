# PHASE 06.2 — PRE-IMPLEMENTATION FRONTEND AUDIT & ARCHITECTURAL BLUEPRINT
## QUANTUM ESTATE X | Infrastructure Intelligence Frontend Division
**Generated:** 2026-11-08  
**Audit Target:** Frontend UI Architecture, MapLibre Engine, API Client, and Route Integration for Phase 06.2 Infrastructure Intelligence Command Center.

---

### 1. EXECUTIVE SUMMARY & AUDIT OBJECTIVE

The Phase 06 backend implementation established an enterprise-grade infrastructure intelligence engine in Pune Metropolitan Region (PMR), Maharashtra, featuring:
- **49 verified statutory assets** indexed via KD-Tree (UTM Zone 43N).
- **29 network vertices and 35 multi-modal edges** with IRC-106 peak/free-flow travel times.
- **17 typed REST endpoints** mounted under `/api/infrastructure/*`.
- **Exact HiGHS MILP and Qiskit Aer QAOA statevector simulation** for P-Median facility location optimization.
- **Persistent SQLite WAL storage** for evaluation traces.

The objective of Phase 06.2 is to build the comprehensive frontend user experience: the **Infrastructure Intelligence Command Center** mounted at `/infrastructure`. This audit verifies existing frontend architectural foundations, assesses MapLibre GL JS layer capabilities, specifies API integration contracts, and outlines the component hierarchy to guarantee 100% type safety, zero TypeScript errors, and zero visual or behavioral regressions.

---

### 2. EXISTING FRONTEND CODEBASE AUDIT

#### 2.1 Route Management & Layout Hierarchy
- **`App.tsx`**: Uses React Router DOM v6 with a parent layout route `<Route element={<AppLayout />}>`. Current routes include `/` (Dashboard/Digital Twin), `/intelligence` (Phase 05.8 Command Center), `/data` (Phase 05.9 Data Center), `/land` (Land Studio), and `/quantum` (Quantum Lab).
  - *Required Change*: Register route `<Route path="infrastructure" element={<InfrastructurePage />} />`.
- **`Sidebar.tsx`**: High-density porcelain-white collapsible sidebar. Lists 5 primary modules with Lucide icons and badge tags (`3D GIS`, `Phase 5.8`, `Phase 5.9`, `Qiskit Aer`, `IS 1172`).
  - *Required Change*: Add navigation item `{ label: "Infrastructure Intelligence", path: "/infrastructure", icon: Network, badge: "Phase 6" }`.
- **`AppLayout.tsx` & `Header.tsx`**: Provides consistent fixed sidebar offset (`pl-64` or `pl-18`), header status indicators, and clean white content container.

#### 2.2 MapLibre Digital Twin Infrastructure (`RealWorldMapLibre.tsx`)
- **Map Engine**: MapLibre GL JS v4 with Carto Positron vector/raster tiles (`https://a.basemaps.cartocdn.com/light_all/{z}/{x}/{y}.png`) and OSM Standard tiles.
- **3D Pitch & Camera**: Configured for 52° tilt, 11.4 initial zoom over Pune (centered at `[73.805, 18.56]`).
- **Existing Layers**:
  - `pune-buildings-extrusion`: 3D building polygons with height/level extrusions.
  - `admin-boundaries-line`: PMRDA and PMC boundary dashed lines.
  - `infra-corridors-line`: Primary road corridors (NH-48, NH-60, Expressway).
  - `water-rivers-line`: Mula-Mutha, Pawana, and Indrayani rivers.
  - `candidate-parcels-fill`: Interactive land parcels with hover and click raycasting.
- *Infrastructure Layer Integration Strategy*:
  - To support Phase 06.2 without duplicating map instances or conflicting with parcel workflows, the Command Center will feature a specialized, highly responsive MapLibre component (`InfrastructureMapLibre.tsx` or integrated inside `InfrastructureCommandCenter.tsx`) that directly consumes `/api/infrastructure/assets` GeoJSON points, clusters them by category (Transportation, Industrial, Utilities, Environmental), renders buffer circles (e.g., 500m/1000m proximity, Blue Line/Red Line floodline hazard zones), and displays candidate facility locations with QAOA/MILP assignment links.

#### 2.3 API Layer (`frontend/src/lib/api.ts`)
- **Axios Client**: Configured with baseURL `/api`, standard JSON headers, and timeout interceptors.
- **Existing Scope**: 4,245 lines covering Phases 01 through 05.9 (real estate valuation, quantum circuits, VQC/QNN/QSVM, research benchmarks, geospatial ingestion, provenance DQI).
- *Required Additions*:
  - Export all 12 Phase 06 data contract interfaces (`InfrastructureAssetRecord`, `InfrastructureSiteEvaluation`, `RoadConnectivityAnalysis`, `IndustrialLogisticsAnalysis`, `UtilitiesProximityAnalysis`, `EnvironmentalAnalysis`, `NetworkResilienceAnalysis`, `InfrastructureGapAnalysis`, `SuitabilityScoreBreakdown`, `FacilityLocationOptimizationRequest`, `FacilityLocationOptimizationResponse`, `SiteComparisonRequest`, `SiteComparisonResponse`, `InfrastructureReportResponse`, `InfrastructureHealthResponse`).
  - Export 10 typed client methods matching all endpoints in `routes_infrastructure_intelligence.py`.

---

### 3. FRONTEND DESIGN SYSTEM & UX CONVENTIONS

To preserve complete design cohesion with the rest of QUANTUM ESTATE X, Phase 06.2 adheres strictly to:
1. **Porcelain Enterprise Theme**:
   - Backgrounds: Clean slate-50 canvas (`bg-slate-50/50`), pure white cards (`bg-white`), subtle zinc/slate borders (`border-slate-200/80`).
   - Accents: Royal Blue (`text-blue-600`, `bg-blue-50`), Emerald for verified capacity/low risk (`text-emerald-600`, `bg-emerald-50`), Amber for caveats/moderate risk (`text-amber-600`, `bg-amber-50`), Crimson for fatal defects/blue floodline prohibitions (`text-rose-600`, `bg-rose-50`).
   - Typography: Sans-serif body (`font-sans`), tabular monospaced numbers and codes (`font-mono text-xs`).
2. **Anti-Quantum Washing Safeguards**:
   - QAOA facility location outputs must prominently display the disclaimer:
     > *"Qiskit Aer statevector emulation executed on classical CPU. Classical HiGHS MILP provides guaranteed global optimality ($1.000\alpha$)."*
3. **Capacity Disclosure Rigor**:
   - Utility panels must display prominent notices distinguishing geographical proximity from sanctioned distribution headroom (`PROXIMITY_ONLY` vs `VERIFIED_CAPACITY`).

---

### 4. COMPONENT ARCHITECTURE & 12 WORKSPACE PANELS

The Command Center is structured into 12 coherent functional panels:
1. **Interactive Map Canvas**: MapLibre GL map with layer toggles, coordinate crosshair, interactive asset pins, floodline buffer rings, and facility placement visualizations.
2. **Layer Manager**: Toggles for Transportation, Industrial, Utilities, Environmental Constraints, and Analytical Heatmaps.
3. **Asset Explorer**: Searchable, filterable catalog of all 49 PMRDA statutory infrastructure assets with metadata inspector.
4. **Site Intelligence Runner**: Centroid coordinate evaluator across 8 development use-cases with live MCDA radar/spider scoring.
5. **Road & Multi-Modal Connectivity**: Highway, expressway, and metro distance indicators, circuity factors, and IRC-106 free-flow vs peak transit times.
6. **Industrial Logistics Hub**: MIDC proximity, freight terminal accessibility, dry port access, and warehouse suitability metrics.
7. **Utilities Proximity & Gaps**: Substation voltage ratings, water/sewer proximity, and statutory capacity headroom caveats.
8. **Environmental & Flood Hazard**: Statutory Blue Line (0–50m prohibited) and Red Line (50–100m restricted) floodline warnings, BDP hill zoning, and terrain slope indices.
9. **Network Resilience & SPOF**: Egress corridor counts, single points of failure, bridge bottleneck indicators, and rerouting penalties.
10. **Facility Location Optimization**: Interactive P-Median solver comparing SciPy HiGHS MILP against Qiskit Aer QAOA with placement pins.
11. **Multi-Site Comparison**: Parallel benchmarking of 2–10 candidate sites with Pareto frontier calculation and trade-off synthesis.
12. **Dossier Generator & SQLite Traces**: Markdown report export, print view, and instant historical trace retrieval from WAL storage.

---

### 5. INTEGRATION PLAN & REGRESSION DEFENSE

1. **Step 1: Update API Client (`frontend/src/lib/api.ts`)**:
   - Append Phase 06 types and asynchronous methods.
   - Verify zero type errors via `pnpm run build` or `npx tsc --noEmit`.
2. **Step 2: Build `InfrastructureCommandCenter.tsx`**:
   - Construct modular subcomponents or unified master workspace in `frontend/src/components/infrastructure/`.
3. **Step 3: Create `InfrastructurePage.tsx` and Wire Routing**:
   - Connect `/infrastructure` in `App.tsx` and add menu pill in `Sidebar.tsx`.
4. **Step 4: End-to-End Verification**:
   - Verify frontend production build (`tsc -b && vite build`).
   - Run complete backend test suite (398/398 regression tests).
   - Test live endpoints and UI interactivity against running backend and frontend daemons.
5. **Step 5: Documentation & File Mirroring**:
   - Author all 4 required Phase 06.2 documentation files and mirror to OneDrive directory.

