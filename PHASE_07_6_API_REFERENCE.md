# QUANTUM ESTATE X — PHASE 07.6 API REFERENCE
## Development Feasibility & Sustainability REST Endpoints

**Base Path:** `/api/development`  
**Protocol:** RESTful JSON over HTTP  
**Version:** Phase 07.6 (Q4-2026)  

---

## 1. Endpoints Summary

| Method | Endpoint | Description | Request Model | Response Model |
| :---: | :--- | :--- | :--- | :--- |
| `GET` | `/sustainability/health` | Service health and registered engines status. | — | `Dict[str, Any]` |
| `POST` | `/sustainability/analyze` | Standalone water balance, solar yield, open space evaluation. | `SustainabilityAnalyzeRequest` | `SustainabilityAssessmentResult` |
| `POST` | `/sustainability/scenarios` | Generates 6 strategic sustainability variants with Capex/OpEx deltas. | `SustainabilityAnalyzeRequest` | `List[SustainabilityScenarioVariant]` |
| `POST` | `/environmental-impact` | Cradle-to-gate embodied, operational, and 50-year lifecycle carbon. | `SustainabilityAnalyzeRequest` | `EnvironmentalImpactReport` |
| `POST` | `/feasibility/analyze` | Master 10-dimension feasibility assessment orchestrator. | `UnifiedFeasibilityRequest` | `UnifiedFeasibilityAssessment` |
| `POST` | `/feasibility/score` | Recalculate 10-dimension scores with customized weights. | `UnifiedFeasibilityRequest` | `Dict[str, Any]` |
| `POST` | `/feasibility/compare` | Multi-scenario feasibility comparison & Pareto frontier extraction. | `FeasibilityCompareRequest` | `ParetoComparisonReport` |
| `POST` | `/feasibility/pareto` | Alias endpoint for Pareto trade-off optimization. | `FeasibilityCompareRequest` | `ParetoComparisonReport` |
| `GET` | `/feasibility/executions/{execution_id}` | Retrieve persisted feasibility assessment from SQLite WAL. | `execution_id: str` (Path) | `UnifiedFeasibilityAssessment` |
| `GET` | `/feasibility/executions/scenario/{scenario_id}` | Retrieve latest feasibility assessment for a scenario. | `scenario_id: str` (Path) | `UnifiedFeasibilityAssessment` |
| `POST` | `/feasibility/report` | Generates exportable Markdown feasibility dossier. | `FeasibilityReportRequest` | `Dict[str, Any]` |

---

## 2. Request & Response Payload Examples

### 2.1 Feasibility Master Analysis (`POST /feasibility/analyze`)

**Request Payload:**
```json
{
  "scenario_id": "SCEN-KHARADI-IT-01",
  "parcel_id": "PMRDA_PUN_KHARADI_01",
  "has_geotechnical_borehole_report": true,
  "scoring_config": {
    "weight_regulatory": 0.15,
    "weight_capacity": 0.10,
    "weight_infrastructure": 0.10,
    "weight_engineering": 0.10,
    "weight_construction_cost": 0.10,
    "weight_financial_return": 0.15,
    "weight_schedule_velocity": 0.10,
    "weight_environmental": 0.10,
    "weight_sustainability": 0.10
  }
}
```

**Response Payload Structure:**
```json
{
  "execution_id": "UFA-7B2A9E10F4",
  "parcel_id": "PMRDA_PUN_KHARADI_01",
  "scenario_id": "SCEN-KHARADI-IT-01",
  "typology": "COMMERCIAL_OFFICE",
  "overall_classification": "FEASIBLE_WITH_VERIFIED_INPUTS",
  "overall_feasibility_score": 83.4,
  "has_fatal_blockers": false,
  "fatal_blockers": [],
  "conditional_requirements": [
    "Prior Environmental Clearance (EC) from SEIAA required (BUA >= 20,000 m²)."
  ],
  "recommended_investigations": [],
  "dimensions": {
    "regulatory_compliance": {
      "dimension_name": "Regulatory & Zoning Compliance",
      "raw_metric": "Zoning: PERMITTED | FSI Consumed: 2.20",
      "normalized_score": 88.0,
      "weight": 0.15,
      "weighted_score": 13.20,
      "is_fatal_constraint": true,
      "is_blocked": false,
      "provenance_status": "VERIFIED_OFFICIAL"
    }
  },
  "sustainability_profile": { ... },
  "environmental_impact": { ... },
  "sustainability_scenarios": [ ... ],
  "data_completeness": {
    "completeness_index_pct": 89.5,
    "verified_official_count": 9,
    "missing_unverified_count": 1
  },
  "provenance_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
  "created_at": "2026-11-09T17:10:00Z"
}
```

