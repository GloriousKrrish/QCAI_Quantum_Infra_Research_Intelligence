# PHASE 05.8 — API REFERENCE MANUAL
## Unified Quantum-Classical Real Estate Intelligence Router

Base URL: `/api/intelligence`

All endpoints are strictly typed with Pydantic contracts and support JSON serialization.

---

## 1. HEALTH & METADATA

### `GET /api/intelligence/health`
Returns integration status, connected subsystem engines, registered QML models, available optimization solvers, and hardware disclaimers.

**Response Schema (`IntelligenceHealthResponse`):**
```json
{
  "status": "OPERATIONAL",
  "version": "1.0.0",
  "connected_subsystems": [
    "Real Estate Intelligence Studio (Phase 1.6)",
    "Geospatial Intelligence Engine (Phase 1.8)",
    "MapLibre Digital Twin (Phase 1.8.5)",
    "Data Provenance & Authenticity Guard (Phase 1.8.6)",
    "Advanced Quantum Optimization Engine (Phase 04)",
    "Quantum Machine Learning Framework (Phase 05.1-05.5)",
    "QML Scientific Research Engine (Phase 05.6)",
    "Quantum Optimization Research Engine (Phase 05.7)"
  ],
  "qml_models_registered": ["VQC (Ansatz 4Q)", "QNN (Estimator)", "QSVM (Projected Kernel)", "Hybrid QML MLP"],
  "optimization_solvers_available": ["HiGHS MILP", "Greedy", "Simulated Annealing", "Brute Force", "QAOA (Qiskit Aer)"],
  "supported_scenario_templates": ["conservative", "balanced", "aggressive", "infrastructure_led", "budget_constrained", "custom"],
  "disclaimer": "Simulated locally via Qiskit Aer 0.18.2 on classical CPU. No quantum hardware or quantum supremacy claimed."
}
```

---

## 2. PARCEL EVALUATION & DECISION REPORTS

### `POST /api/intelligence/evaluate-parcel`
Executes end-to-end evaluation for a single parcel: spatial suitability, 5-dimensional risk profile, multi-tier financial scenarios, QML inference, and generates an auditable investment recommendation.

**Request Schema (`ParcelEvaluationRequest`):**
```json
{
  "parcel_id": "PUN-HNW-01",
  "budget_cr": 40.0,
  "run_qml": true,
  "qml_model": "vqc"
}
```

**Response Schema (`DecisionReportResponse`):**
```json
{
  "report_id": "REP-PUN-HNW-01-1794107800",
  "execution_id": "exec_intel_9a2f1c8e",
  "timestamp": "2026-11-08T03:15:00.000000+00:00",
  "parcel_id": "PUN-HNW-01",
  "parcel_name": "Hinjewadi Phase 3 Tech Corridor",
  "location_coordinates": { "latitude": 18.5912, "longitude": 73.7198 },
  "recommendation": "STRONG_ACQUISITION",
  "recommendation_rationale": "Exceptional institutional profile: top-tier spatial suitability, manageable risk, and robust financial margins above benchmark hurdles.",
  "suitability": {
    "composite_suitability_score": 84.5,
    "grade": "A",
    "factors": [...],
    "environmental_penalty_applied": 0.0,
    "defence_restriction_penalty_applied": 0.0,
    "data_completeness_pct": 91.7,
    "confidence_score": 93.4,
    "scientific_summary": "..."
  },
  "risk": {
    "composite_risk_score": 21.5,
    "overall_risk_level": "LOW",
    "dimensions": [...],
    "flood_hazard_detected": false,
    "hill_slope_hazard_detected": false,
    "defence_buffer_violation": false,
    "regulatory_friction_index": 20.0,
    "scientific_summary": "..."
  },
  "financial": {
    "parcel_id": "PUN-HNW-01",
    "scenarios": [...],
    "baseline_roi_pct": 22.4,
    "sensitivity_analysis": { ... },
    "disclaimer": "..."
  },
  "qml_assessment": {
    "model_type": "vqc",
    "task": "suitability",
    "predicted_class": 1,
    "predicted_label": "High Development Suitability",
    "prediction_probability": 0.8845,
    "classical_baseline_prediction": "High Development Suitability",
    "classical_baseline_probability": 0.8250,
    "model_agreement": true,
    "model_version": "VQC-Phase05.2-HardwareEfficientAnsatz",
    "simulation_backend": "AerSimulator (statevector) - Local CPU Simulation",
    "uncertainty_limitation": "NISQ simulation on CPU without fault-tolerant error correction..."
  },
  "decision_drivers": [...],
  "missing_data_warnings": [],
  "human_review_required": true,
  "human_review_checklist": [
    "Verify official 7/12 extract, 8A land revenue records, and mutation entries at local Talathi/Tahsil office.",
    "Confirm statutory zoning classification against PMRDA / PMC Draft Development Plan 2041.",
    "Verify site boundary coordinates against official City Survey / DLR demarcated map.",
    "Conduct environmental site assessment for natural drainage streams, nallas, and groundwater table.",
    "Verify MSEDCL power substation evacuation capacity and MIDC/PMRDA water supply sanction.",
    "Confirm physical road access right-of-way and absence of disputed access easements."
  ],
  "reproducibility_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
  "disclaimer": "This automated evaluation is an analytical decision-support tool..."
}
```

### `POST /api/intelligence/evaluate-batch`
Executes sequential evaluation across an array of parcel identifiers.

---

## 3. SPECIALIZED PIPELINES

### `POST /api/intelligence/suitability`
Evaluates multi-criteria spatial accessibility and infrastructure connectivity.
- Input: `LandParcel` dictionary or `NormalizedParcelData`.
- Output: `SuitabilityEvaluationResponse`.

### `POST /api/intelligence/risk`
Evaluates 5 orthogonal risk dimensions: Environmental Hazard, Regulatory Zoning, Infrastructure Deficits, Financial Sensitivity, and Data Uncertainty.
- Input: `LandParcel` dictionary or `NormalizedParcelData`.
- Output: `RiskEvaluationResponse`.

### `POST /api/intelligence/financial-scenario`
Models 5-tier financial scenarios (Conservative, Balanced Baseline, Aggressive, Infrastructure-Led, Budget-Constrained) and computes price-cost sensitivity matrices.
- Query Parameter: `budget_cr` (default: 40.0).
- Output: `FinancialScenarioResponse`.

### `POST /api/intelligence/scenario/compare`
Cross-parcel scenario comparison identifying Pareto-efficient investment assets.
- Input: `ScenarioComparisonRequest` (`parcel_ids`, `scenarios`, `budget_cr`).
- Output: `ScenarioComparisonResponse`.

---

## 4. PORTFOLIO OPTIMIZATION ENDPOINTS

### `POST /api/intelligence/portfolio/prepare`
Returns the available universe of candidate real estate parcels for portfolio optimization.

### `POST /api/intelligence/portfolio/solve-classical`
Solves the parcel portfolio acquisition problem using the exact classical HiGHS MILP branch-and-bound solver.
- Input: `PortfolioOptimizationRequest`.
- Output: `PortfolioOptimizationResponse` with `classical_optimal` solution.

### `POST /api/intelligence/portfolio/solve-qaoa`
Triggers simulated QAOA quantum optimization on the formulated QUBO alongside classical exact verification.
- Input: `PortfolioOptimizationRequest` (`budget_cr`, `run_qaoa: true`, `qaoa_depth: 1..5`, `shots: 1024`).
- Output: `PortfolioOptimizationResponse` containing both `classical_optimal` and `qaoa_solution`.

### `POST /api/intelligence/portfolio/compare`
Generates side-by-side solver metrics comparing HiGHS MILP and QAOA:
- Selected parcels overlap (Jaccard similarity).
- Capital spent vs budget violation.
- Approximation ratio and optimality gap.
- Latency differential ratio.

---

## 5. AUDIT TRACES & PROVENANCE

### `GET /api/intelligence/executions/{execution_id}`
Retrieves audit ledger execution record including start timestamp, duration in milliseconds, status, summary, and reproducibility hash.

### `GET /api/intelligence/reports/{report_id}`
Retrieves persisted decision report by its unique report identifier.

### `GET /api/intelligence/reports/{report_id}/markdown`
Renders the decision report as publication-grade Markdown text ready for committee circulation.

### `GET /api/intelligence/provenance/{parcel_id}`
Audits parcel data provenance and validates against the 5 recognized source tiers.

