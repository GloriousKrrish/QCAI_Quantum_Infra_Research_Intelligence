# PHASE 06.2 — FRONTEND ARCHITECTURAL SPECIFICATION
## QUANTUM ESTATE X | Infrastructure Intelligence Frontend Division
**Document Version:** 1.0.0  
**Phase Status:** Fully Implemented & Verified  
**Mount Point:** `/infrastructure`  
**Base Route:** `App.tsx` $\to$ `<Route path="infrastructure" element={<InfrastructurePage />} />`

---

### 1. SYSTEM ARCHITECTURE & COMPONENT TOPOLOGY

Phase 06.2 delivers the **Infrastructure Intelligence Command Center**, an enterprise-grade spatial intelligence interface built using React 19, TypeScript, Tailwind CSS v4, and MapLibre GL JS v4. It transforms the underlying Phase 06 analytical modules into a high-density, map-centric decision portal for the Pune Metropolitan Region (PMR).

```mermaid
graph TD
    App[App.tsx / Routing] --> AppLayout[AppLayout / Sidebar Navigation]
    AppLayout --> InfraPage[InfrastructurePage.tsx]
    InfraPage --> CommandCenter[InfrastructureCommandCenter.tsx]
    CommandCenter --> MapComponent[InfrastructureMap.tsx]
    CommandCenter --> APIClient[frontend/src/lib/api.ts]
    
    subgraph MapLibre GL Digital Twin
        MapComponent --> CartoTiles[Carto Positron Light Tiles]
        MapComponent --> OSMTiles[OSM Standard Tiles]
        MapComponent --> AssetGeoJSON[GeoJSON Source: 49 PMRDA Assets]
        MapComponent --> MarkerSite[Active Centroid Marker Pin]
        MapComponent --> FacilityPins[Optimized Hub Placement Pins]
        MapComponent --> FloodOverlay[Blue/Red Floodline Indicators]
    end

    subgraph Analytical Subsystems
        CommandCenter --> SubOverview[Overview & MCDA Radar Card]
        CommandCenter --> SubTransport[Road & Multi-Modal Connectivity]
        CommandCenter --> SubLogistics[Industrial Logistics & MIDC]
        CommandCenter --> SubUtilities[Utilities & Capacity Disclaimer]
        CommandCenter --> SubEnvironment[Hydrology & Statutory Floodlines]
        CommandCenter --> SubResilience[Network Resilience & SPOF]
        CommandCenter --> SubOptimization[Facility Location: HiGHS vs QAOA]
        CommandCenter --> SubComparison[Multi-Site Pareto Benchmark]
        CommandCenter --> SubCatalog[49 Verified Asset Explorer]
        CommandCenter --> SubReport[Markdown Dossier & SQLite Traces]
    end

    subgraph Backend REST Integration
        APIClient --> FastAPIRoutes[/api/infrastructure/*]
        FastAPIRoutes --> SQLite[(quantum_estate_x.db / WAL)]
    end
```

---

### 2. CORE COMPONENT ROLES

#### 2.1 `InfrastructurePage.tsx`
- **Location:** `frontend/src/pages/InfrastructurePage.tsx`
- **Responsibility:** Lightweight route entrypoint mounting `<InfrastructureCommandCenter />` within the global layout container.

#### 2.2 `InfrastructureCommandCenter.tsx`
- **Location:** `frontend/src/components/infrastructure/InfrastructureCommandCenter.tsx`
- **Responsibility:**
  - Manages master application state: active site centroid (`siteLat`, `siteLng`), site name, target development use case (from 8 options), active workspace tab (10 tabs), and evaluation results.
  - Houses the top executive metrics ribbon (PMRDA 2041 status, active graph topology $29\text{N} / 35\text{E}$, 49 statutory assets, KD-Tree UTM43N status).
  - Integrates corridor presets (`Chakan MIDC Phase 2`, `Hinjewadi Phase 3`, `Talegaon MIDC`, `Wakad Highway Junction`, `Urse Expressway Toll`, `Bhosari MIDC`, `Sangam Bridge Confluence`).
  - Implements the multi-site comparison engine and quantum-classical facility placement optimizer.
  - Generates publication-grade Markdown dossiers and interfaces with SQLite WAL execution trace storage.

#### 2.3 `InfrastructureMap.tsx`
- **Location:** `frontend/src/components/infrastructure/InfrastructureMap.tsx`
- **Responsibility:**
  - MapLibre GL JS v4 vector/raster digital twin canvas centered over Pune PMR (`[73.805, 18.56]`, 52° 3D tilt).
  - Dynamically updates GeoJSON source `infra-assets` with category-coded circles:
    - 🔵 Royal Blue: Transportation & Rail
    - 🟠 Amber: Industrial Clusters & MIDC
    - 🟣 Purple: Electrical Substations & Utilities
    - 🟢 Emerald: Rivers, Hydrology & Environmental Reserves
  - Supports interactive layer toggling (Transportation, Industrial, Utilities, Environmental, Facilities).
  - Provides dual basemaps: Carto Positron (porcelain white aesthetic) and OpenStreetMap Standard.
  - Interactive canvas raycasting: clicking anywhere on the map immediately repositions the survey pin and initiates site evaluation.
  - Plots facility location solutions with green numbered hub markers and demand allocation popups.

#### 2.4 Strongly Typed API Client (`frontend/src/lib/api.ts`)
- **Location:** `frontend/src/lib/api.ts`
- **Responsibility:**
  - Contains TypeScript definitions for all 12 Phase 06 data contracts.
  - Exports 15 typed methods mapping directly to FastAPI endpoints mounted under `/api/infrastructure/*`.

---

### 3. STATE MANAGEMENT & DATA FLOW

The Command Center employs optimistic local state synchronized with asynchronous REST queries:

1. **Initialization Cycle:**
   - On component mount, `fetchInfrastructureHealth()` and `fetchInfrastructureAssets()` execute concurrently.
   - Initial site evaluation runs for the default site (`Chakan MIDC Phase 2 Logistics Hub`) to ensure zero empty state.
2. **Raycasting / Re-Centering Cycle:**
   - When the user clicks the map canvas or selects a corridor preset, `onMapClickCoords([lat, lng])` updates coordinates and immediately invokes `evaluateInfrastructureSite()`.
   - The map updates the pulsing marker and pans camera smoothly.
3. **Layer Switcher Propagation:**
   - Layer toggles update `visibleLayers` state, immediately executing a `setData` GeoJSON re-filter in MapLibre without re-fetching from the network.
4. **Optimization Cycle:**
   - Parameters ($P$, redundancy radius, QAOA rep count) are passed to `optimizeFacilityLocation()`.
   - The response populates the comparison cards and automatically activates the `facilities` map layer to show pins.

---

### 4. DESIGN LANGUAGE & DESIGN SYSTEM ADHERENCE

- **Canvas Palette:** High-density porcelain enterprise theme (`bg-slate-50/50`, `bg-white`, borders `border-slate-200`).
- **Typography:** Inter (`font-sans`) for primary labels and headers; JetBrains Mono (`font-mono`) for coordinates, metric scores, voltages, and IDs.
- **Micro-Interactions:** Pulsing radar rings for active coordinates, smooth hover transitions (`transition-all duration-300`), and non-intrusive collapsible side drawers.
- **Scientific Honesty:** Clear visual disclaimers for unverified utility headroom and classical CPU simulation of QAOA circuits.

