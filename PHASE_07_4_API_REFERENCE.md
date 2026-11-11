# QUANTUM ESTATE X — PHASE 07.4 API REFERENCE
# Construction Cost & Material Intelligence REST API Endpoints
## Base URI: `/api/development/cost`

---

## Endpoint Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/cost/health` | Health status, version, rate counts, and persistence mode |
| `GET`  | `/cost/rates` | List registered construction unit rates with category filters |
| `POST` | `/cost/rates` | Register or override a unit rate with audit tracking |
| `POST` | `/cost/estimate` | Compute 20-component cost estimate, materials, labor, and scenarios |
| `POST` | `/cost/materials` | Preliminary raw material consumption estimation |
| `POST` | `/cost/labour` | Labour mandays and plant equipment mobilization estimation |
| `POST` | `/cost/scenarios` | Generate LOW / BASE / HIGH cost scenario tiers |
| `POST` | `/cost/compare` | Multi-scenario cost comparison |
| `GET`  | `/cost/executions/{id}` | Retrieve persisted cost estimate from SQLite |
| `GET`  | `/cost/executions/scenario/{id}` | Retrieve latest cost execution for a scenario |
| `POST` | `/cost/report` | Generate structured markdown executive cost dossier |

---

## Detailed Endpoint Contracts

### 1. `GET /api/development/cost/health`
**Response:**
```json
{
  "status": "healthy",
  "engine": "Phase 07.4 Construction Cost & Material Intelligence Engine",
  "version": "Q4-2026",
  "jurisdiction": "Pune Metropolitan Region, Maharashtra, India",
  "registered_rates_count": 20,
  "supported_typologies_count": 9,
  "cost_components_count": 20,
  "storage": "ACID SQLite WAL"
}
```

### 2. `POST /api/development/cost/estimate`
**Request Payload:**
```json
{
  "scenario_id": "scen_896e35bf",
  "area_basis": "GROSS_BUILT_UP_AREA",
  "contingency_pct": 5.0,
  "gst_rate_pct": 18.0,
  "quality_tier": "STANDARD"
}
```
**Response:** `ComprehensiveCostEstimateResponse`
- `execution_id`: Unique audit string (`cst_...`).
- `total_cost_crore`: Total capex in INR Crore.
- `blended_cost_per_sqft`: Unit rate in INR per square foot.
- `components`: Array of 20 line items with quantities, rates, and provenance tiers.
- `material_summary`: Aggregated concrete, steel, cement, sand, and aggregate volumes.
- `labour_equipment_summary`: Skilled and unskilled mandays, supervisory man-months, and equipment fleet.
- `scenarios_range`: Breakdown across `LOW_COST`, `BASE_COST`, `HIGH_COST`.
- `sensitivity_analysis`: Impact matrix under $\pm 10\%, \pm 20\%$ commodity shocks.
- `financial_bridge`: Estimated capex, GDV, and developer ROI %.
- `provenance_hash`: SHA-256 cryptographic verification checksum.

### 3. `POST /api/development/cost/materials`
**Request Payload:**
```json
{
  "scenario_id": "test_mat_01",
  "typology": "RESIDENTIAL_STANDARD",
  "built_up_area_sqm": 10000.0,
  "area_basis": "GROSS_BUILT_UP_AREA"
}
```

### 4. `POST /api/development/cost/labour`
**Request Payload:**
```json
{
  "scenario_id": "test_labour_01",
  "typology": "RESIDENTIAL_STANDARD",
  "built_up_area_sqm": 10000.0,
  "estimated_duration_months": 24,
  "area_basis": "GROSS_BUILT_UP_AREA"
}
```

### 5. `POST /api/development/cost/report`
**Request Payload:**
```json
{
  "scenario_id": "scen_896e35bf"
}
```
**Response:**
```json
{
  "execution_id": "cst_379eb6fa",
  "scenario_id": "scen_896e35bf",
  "report_markdown": "# QUANTUM ESTATE X — CONSTRUCTION COST DOSSIER...",
  "created_at": "2026-11-09T08:00:00Z"
}
```

