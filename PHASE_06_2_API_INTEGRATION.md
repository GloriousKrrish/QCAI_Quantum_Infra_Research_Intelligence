# PHASE 06.2 — API INTEGRATION SPECIFICATION & CONTRACT AUDIT
## QUANTUM ESTATE X | Infrastructure Intelligence API Division
**Document Version:** 1.0.0  
**Phase Status:** Fully Implemented & Live  
**Base URL:** `/api/infrastructure/*` (Proxied via Vite dev server `0.0.0.0:8080`)

---

### 1. OVERVIEW & CONTRACT ARCHITECTURE

Phase 06.2 integrates the frontend TypeScript client (`frontend/src/lib/api.ts`) with 17 FastAPI REST endpoints mounted under `/api/infrastructure/*`. All contracts utilize strict Pydantic v2 schemas on the backend and matching TypeScript interfaces on the frontend.

```mermaid
sequenceDiagram
    autonumber
    participant UI as InfrastructureCommandCenter
    participant API as api.ts (Axios)
    participant Backend as FastAPI Router (/api/infrastructure/*)
    participant Graph as MultiModalGraph (29 Nodes)
    participant KDTree as KD-Tree Spatial Index
    participant DB as SQLite WAL (quantum_estate_x.db)

    UI->>API: evaluateInfrastructureSite(request)
    API->>Backend: POST /api/infrastructure/analyze/site
    Backend->>KDTree: Query nearest statutory assets (UTM Zone 43N)
    Backend->>Graph: Calculate Dijkstra network distance & IRC-106 travel times
    Backend->>DB: INSERT into infrastructure_evaluations
    Backend-->>API: 200 OK (InfrastructureSiteEvaluation)
    API-->>UI: Typed Site Evaluation State
```

---

### 2. ENDPOINT MAPPINGS & TYPED CONTRACTS

| # | Endpoint URL | HTTP Method | Frontend Wrapper Function | Request Payload / Params | Return Type |
|---|--------------|-------------|---------------------------|--------------------------|-------------|
| 1 | `/api/infrastructure/health` | `GET` | `fetchInfrastructureHealth()` | None | `InfrastructureHealthResponse` |
| 2 | `/api/infrastructure/assets` | `GET` | `fetchInfrastructureAssets()` | `category`, `asset_type` | `InfrastructureAssetRecord[]` |
| 3 | `/api/infrastructure/assets/{id}` | `GET` | `fetchInfrastructureAssetById()` | Path: `id` | `InfrastructureAssetRecord` |
| 4 | `/api/infrastructure/analyze/site` | `POST` | `evaluateInfrastructureSite()` | `SiteEvaluationRequest` | `InfrastructureSiteEvaluation` |
| 5 | `/api/infrastructure/analyze/accessibility` | `POST` | `analyzeAccessibilityProfile()` | `{ lat, lng }` | `Record<string, Any>` |
| 6 | `/api/infrastructure/analyze/transport` | `POST` | `analyzeTransportation()` | `{ lat, lng }` | `RoadConnectivityAnalysis` |
| 7 | `/api/infrastructure/analyze/logistics` | `POST` | `analyzeLogistics()` | `{ lat, lng }` | `IndustrialLogisticsAnalysis` |
| 8 | `/api/infrastructure/analyze/utilities` | `POST` | `analyzeUtilities()` | `{ lat, lng }` | `UtilitiesProximityAnalysis` |
| 9 | `/api/infrastructure/analyze/environment` | `POST` | `analyzeEnvironment()` | `{ lat, lng }` | `EnvironmentalAnalysis` |
| 10 | `/api/infrastructure/analyze/network` | `POST` | `analyzeNetworkRoute()` | `{ origin_node, destination_node, weight_key }` | `Record<string, Any>` |
| 11 | `/api/infrastructure/analyze/resilience` | `POST` | `analyzeResilience()` | `{ lat, lng }` | `NetworkResilienceAnalysis` |
| 12 | `/api/infrastructure/compare/sites` | `POST` | `compareInfrastructureSites()` | `SiteComparisonRequest` | `SiteComparisonResponse` |
| 13 | `/api/infrastructure/optimize/facility-location` | `POST` | `optimizeFacilityLocation()` | `FacilityLocationOptimizationRequest` | `FacilityLocationOptimizationResponse` |
| 14 | `/api/infrastructure/executions/{id}` | `GET` | `fetchInfrastructureExecutionTrace()` | Path: `id` | `InfrastructureSiteEvaluation` |
| 15 | `/api/infrastructure/report/generate` | `POST` | `generateInfrastructureReport()` | `InfrastructureReportRequest` | `InfrastructureReportResponse` |

---

### 3. SAMPLE PAYLOADS & RESPONSES

#### 3.1 Site Evaluation Request (`POST /api/infrastructure/analyze/site`)
```json
{
  "site_name": "Chakan MIDC Phase 2 Logistics Hub",
  "lat": 18.7562,
  "lng": 73.8540,
  "target_use_case": "WAREHOUSING_LOGISTICS"
}
```

**Response (Summary):**
```json
{
  "evaluation_id": "eval_infra_site_487107_1794120487",
  "site_id": "site_chakan_midc_phase_2_logistics_hub",
  "site_name": "Chakan MIDC Phase 2 Logistics Hub",
  "lat": 18.7562,
  "lng": 73.8540,
  "target_use_case": "WAREHOUSING_LOGISTICS",
  "transportation": {
    "nearest_highway_name": "NH-60 Pune-Nashik Highway Bypass",
    "nearest_highway_distance_km": 0.45,
    "nearest_expressway_name": "Mumbai-Pune Expressway (Talegaon Spur)",
    "nearest_expressway_distance_km": 8.42,
    "nearest_metro_station_name": "PCMC Metro Terminal (Line 1 Extension)",
    "nearest_metro_distance_km": 14.80,
    "circuity_factor": 1.18,
    "estimated_transit_time_free_min": 18.5,
    "estimated_transit_time_peak_min": 32.4
  },
  "logistics": {
    "nearest_midc_estate_name": "MIDC Chakan Industrial Belt",
    "nearest_midc_distance_km": 0.35,
    "warehouse_suitability_score": 92.5
  },
  "utilities": {
    "nearest_substation_name": "MSETCL Chakan 220kV Substation",
    "nearest_substation_distance_m": 820.0,
    "nearest_substation_voltage": "220kV",
    "capacity_status": "PROXIMITY_ONLY",
    "capacity_disclaimer": "CRITICAL NOTICE: Geographic proximity to a utility asset indicates network adjacency but does NOT prove available capacity or sanctioned headroom."
  },
  "environmental": {
    "nearest_river_name": "Indrayani River",
    "nearest_river_distance_m": 2450.0,
    "in_blue_flood_zone": false,
    "in_red_flood_zone": false,
    "flood_hazard_level": "NONE",
    "terrain_elevation_m": 612.4,
    "terrain_slope_pct": 2.1
  },
  "suitability": {
    "development_use_case": "WAREHOUSING_LOGISTICS",
    "composite_suitability_score": 87.8,
    "suitability_tier": "HIGHLY_SUITABLE",
    "confidence_score": 0.94
  },
  "provenance_hash": "sha256:7e8d2...",
  "evaluated_at": "2026-11-08T06:48:07.155490+00:00"
}
```

---

#### 3.2 Facility Location Optimization (`POST /api/infrastructure/optimize/facility-location`)
```json
{
  "problem_name": "PMR Regional Logistics Hub Placement",
  "num_facilities_to_open": 3,
  "redundancy_penalty_radius_km": 4.0,
  "use_quantum_qaoa": true,
  "qaoa_reps": 1,
  "qaoa_shots": 1024
}
```

**Response (Summary):**
```json
{
  "optimization_id": "opt_fac_loc_918237_102938",
  "problem_name": "PMR Regional Logistics Hub Placement",
  "num_facilities_to_open": 3,
  "candidate_sites_count": 8,
  "demand_points_count": 29,
  "classical_solution": {
    "status": "Optimal (HiGHS MILP)",
    "optimality_gap": 0.0,
    "objective_value": 412.8,
    "selected_indices": [0, 2, 4]
  },
  "qaoa_solution": {
    "status": "Simulated (Qiskit Aer CPU)",
    "shots": 1024,
    "reps": 1,
    "selected_indices": [0, 2, 4],
    "hardware_disclaimer": "Simulated on classical CPU via Qiskit Aer statevector emulation. No quantum advantage claimed."
  },
  "solution_agreement_pct": 1.0,
  "total_demand_weighted_distance_km": 412.8,
  "total_setup_cost_crore": 105.0,
  "execution_duration_sec": 0.428,
  "provenance_hash": "sha256:1a2b3c..."
}
```

---

### 4. ERROR HANDLING & RESILIENCE

- All API errors are typed and parsed: HTTP 400 Bad Request (coordinate validation bounds), HTTP 404 Not Found (invalid asset or trace ID), and HTTP 500 Internal Error (solver divergence) display cleanly in inline user-facing error cards.
- Network timeouts are set to 15,000ms with retry policies managed via Axios.

