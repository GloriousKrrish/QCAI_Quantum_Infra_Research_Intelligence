# QUANTUM ESTATE X
## PHASE 07.3 — REST API SPECIFICATION & REFERENCE
### Development & Engineering Intelligence Endpoints

---

## 1. Overview

The Phase 07.3 Development Intelligence API is mounted at prefix `/api/development` on port `8000`. All requests and responses conform to strict Pydantic v2 data models with RFC 7946 GeoJSON representations.

---

## 2. Endpoint Index

| Method | Endpoint | Description |
|:---|:---|:---|
| `GET` | `/api/development/typologies` | Returns all 9 building typologies with architectural and statutory parameters. |
| `GET` | `/api/development/typologies/{typology}` | Retrieves detailed specifications for a specific building typology. |
| `GET` | `/api/development/parcels/{parcel_id}/regulatory-profile` | Computes FSI, setbacks, coverage, and height limits under UDCPR 2020. |
| `POST` | `/api/development/scenarios/generate` | Synthesizes compliant multi-block development scenarios with 3D massing. |
| `GET` | `/api/development/scenarios/{scenario_id}` | Retrieves a saved scenario by identifier from SQLite persistence. |
| `GET` | `/api/development/parcels/{parcel_id}/scenarios` | Lists all development scenarios associated with a specific parcel. |
| `POST` | `/api/development/scenarios/{scenario_id}/update` | Adjusts block storeys or footprints and recalculates compliance metrics. |
| `POST` | `/api/development/scenarios/{scenario_id}/duplicate` | Clones an existing scenario into a new branched revision. |
| `POST` | `/api/development/massing/generate` | Computes and returns MapLibre 3D massing GeoJSON for a scenario. |
| `POST` | `/api/development/scenarios/validate` | Executes statutory, structural, and site constraint audits on a scenario. |
| `POST` | `/api/development/scenarios/compare` | Evaluates and ranks multiple scenarios across multi-criteria objectives. |

---

## 3. Detailed Request & Response Contracts

### 3.1 `GET /api/development/typologies`
- **Response**: `List[TypologyParameters]`
```json
[
  {
    "typology": "RESIDENTIAL_STANDARD",
    "typology_label": "Mid-Market Residential Apartments",
    "description": "Standard 2BHK/3BHK multi-storey residential towers...",
    "floor_to_floor_height_m": 3.10,
    "typical_floor_plate_min_sqm": 650.0,
    "typical_floor_plate_max_sqm": 1200.0,
    "core_circulation_pct": 14.0,
    "efficiency_ratio": 0.78,
    "parking_norm_ecs_per_100sqm": 1.25,
    "parking_norm_description": "1.0 bay per unit + 10% visitor parking (UDCPR Table 11-A)",
    "max_typical_floors": 28,
    "target_coverage_pct": 35.0,
    "structural_system": "RCC Framed Structure with AAC block infill",
    "mep_complexity": "MEDIUM",
    "indicative_cost_per_sqft": 3100.0,
    "construction_speed_months_base": 24,
    "color_hex": "#2563EB",
    "statutory_standard": "NBC 2016 Part 4 / UDCPR 2020 Clause 6.1",
    "provenance_tag": "CREDAI-MCHI Pune Benchmark Cost Schedule Q4-2026",
    "is_user_configurable": true
  }
]
```

### 3.2 `POST /api/development/scenarios/generate`
- **Request Body**:
```json
{
  "parcel_id": "pune-hinjawadi-02",
  "typologies": ["COMMERCIAL_OFFICE"],
  "target_road_width_m": 24.0,
  "fsi_override": null,
  "custom_name": "Hinjawadi IT Hub Scenario"
}
```
- **Response Body**:
```json
{
  "parcel_id": "pune-hinjawadi-02",
  "parcel_name": "Hinjawadi IT SEZ Plot",
  "scenarios_count": 1,
  "results": [
    {
      "scenario": {
        "scenario_id": "scen_a1b2c3d4",
        "parcel_id": "pune-hinjawadi-02",
        "scenario_name": "Hinjawadi IT Hub Scenario",
        "typology": "COMMERCIAL_OFFICE",
        "blocks": [
          {
            "block_id": "scen_a1b2c3d4_office_t1",
            "block_name": "Grade-A IT Tech Tower",
            "block_type": "OFFICE_BLOCK",
            "floor_count": 12,
            "height_m": 46.2,
            "footprint_sqm": 1800.0,
            "gross_floor_area_sqft": 232500.0,
            "color_hex": "#0D9488"
          }
        ],
        "gross_plot_area_sqm": 10117.14,
        "net_plot_area_sqm": 9611.28,
        "total_bua_sqft": 232500.0,
        "achieved_fsi": 2.25,
        "ground_coverage_pct": 18.7,
        "open_space_pct": 81.3,
        "estimated_cost_crore": 83.70,
        "estimated_duration_months": 26,
        "validation_status": "WITHIN_INDICATIVE_LIMITS"
      },
      "massing": {
        "scenario_id": "scen_a1b2c3d4",
        "feature_collection": { "type": "FeatureCollection", "features": [...] },
        "setback_boundary_geojson": { "type": "Feature", "geometry": {...} },
        "open_space_geojson": { "type": "Feature", "geometry": {...} }
      }
    }
  ]
}
```

### 3.3 `POST /api/development/scenarios/compare`
- **Request Body**:
```json
{
  "parcel_id": "pune-kharadi-01",
  "scenario_ids": ["scen_res_01", "scen_comm_01"],
  "optimization_objective": "BALANCED"
}
```
- **Response Body**:
```json
{
  "parcel_id": "pune-kharadi-01",
  "ranked_scenarios": [
    {
      "scenario_id": "scen_comm_01",
      "scenario_name": "Grade-A IT Park",
      "composite_score": 88.5,
      "total_bua_sqft": 245000.0,
      "achieved_fsi": 2.45,
      "estimated_cost_crore": 88.2,
      "estimated_duration_months": 26
    }
  ],
  "comparison_metrics": [...],
  "trade_off_analysis": "Evaluated 2 candidate development scenarios for parcel 'pune-kharadi-01'..."
}
```

