# PHASE 05.8 — UNIFIED QUANTUM-CLASSICAL REAL ESTATE INTELLIGENCE INTEGRATION
## System Architecture Specification

---

## 1. EXECUTIVE OVERVIEW

Phase 05.8 unifies the entire analytical, spatial, financial, machine learning, and quantum optimization stack of **QUANTUM ESTATE X** into one operational decision-support platform.

Prior phases implemented specialized engines:
- **Phase 1.6**: Real Estate Intelligence Studio
- **Phase 1.8**: Geospatial Intelligence Engine (WGS-84 / UTM 43N CRS transformations)
- **Phase 1.8.5**: MapLibre Digital Twin
- **Phase 1.8.6**: Digital Twin Authenticity & Provenance safeguards
- **Phase 04**: Advanced Quantum Optimization Engine (QUBO, Ising, QAOA, MILP, Greedy, SA)
- **Phase 05.1–05.5**: Quantum ML Framework (Encoding, VQC, QNN, QSVM, Hybrid QML)
- **Phase 05.6**: QML Scientific Research & Validation Engine
- **Phase 05.7**: Quantum Optimization Scientific Research & Benchmarking Engine

Phase 05.8 provides the non-destructive integration layer (`backend/app/engines/intelligence/`) that orchestrates these engines into an auditable workflow for institutional land acquisition, spatial feasibility, and capital allocation.

---

## 2. HIGH-LEVEL SYSTEM TOPOLOGY

```
                  ┌─────────────────────────────────────────────────────────┐
                  │   Real Estate Intelligence Command Center (React 19)    │
                  │              /intelligence  (Port 8080)                 │
                  └──────────────────────────┬──────────────────────────────┘
                                             │ HTTP / JSON
                                             ▼
                  ┌─────────────────────────────────────────────────────────┐
                  │       FastAPI Intelligence Router (/api/intelligence)    │
                  │                    14 Typed Endpoints                   │
                  └──────────────────────────┬──────────────────────────────┘
                                             │
                      ┌──────────────────────┴──────────────────────┐
                      ▼                                             ▼
       ┌──────────────────────────────┐              ┌──────────────────────────────┐
       │   Spatial & Feasibility      │              │     Quantum & Hybrid AI      │
       ├──────────────────────────────┤              ├──────────────────────────────┤
       │ • Data Normalizer (CRS 43N)  │              │ • QML Model Registry         │
       │ • Feature Builder (12D)      │              │ • VQC / QNN / QSVM / Hybrid  │
       │ • Multi-Criteria Suitability │              │ • Classical ML Baselines     │
       │ • 5D Risk Engine             │              │ • Portfolio QUBO Builder     │
       │ • Financial Feasibility (5T) │              │ • HiGHS MILP Exact Solver    │
       │ • Pareto Scenario Engine     │              │ • QAOA Simulation (Aer CPU)  │
       └──────────────┬───────────────┘              └──────────────┬───────────────┘
                      │                                             │
                      └──────────────────────┬──────────────────────┘
                                             ▼
                  ┌─────────────────────────────────────────────────────────┐
                  │          Decision Intelligence & Audit Engine           │
                  │ • Transparent Recommendations (4 Stat Tiers)          │
                  │ • Positive & Negative Evidence Drivers                  │
                  │ • Missing Data Alarms (Zero Hallucination)              │
                  │ • Mandatory Human-in-the-Loop Due Diligence Checklist   │
                  │ • SHA-256 Reproducibility Signature                     │
                  └─────────────────────────────────────────────────────────┘
```

---

## 3. ENGINE MODULE DECOMPOSITION

The integration layer resides strictly in `backend/app/engines/intelligence/`:

| Module | Core Class | Mission |
|:-------|:-----------|:--------|
| `config.py` | `IntelligenceConfig` | Analytical weight profiles, threshold configurations, tier definitions. |
| `schemas.py` | `Pydantic Contracts` | Request/response DTOs connecting spatial, financial, QML, and solver data. |
| `data_normalizer.py` | `IntelligenceDataNormalizer` | Coordinate validation, WGS-84 to UTM 43N transformation, completeness calculation. |
| `feature_builder.py` | `IntelligenceFeatureBuilder` | Assembles 12-dimensional model-ready numerical feature vectors with SHA-256 hashes. |
| `suitability_pipeline.py` | `SuitabilityIntelligencePipeline` | Multi-criteria spatial scoring (highway, metro, civic infrastructure) & letter grades (A+ to C). |
| `risk_pipeline.py` | `RiskIntelligencePipeline` | 5 orthogonal risk dimensions (environmental flood/slope, statutory zoning, infra deficit, finance, data). |
| `financial_pipeline.py` | `FinancialIntelligencePipeline` | 5-tier financial scenarios (Conservative, Balanced, Aggressive, Infrastructure-Led, Budget-Constrained) & sensitivity matrix. |
| `qml_integration.py` | `QMLIntelligenceAdapter` | Bridges parcel features to VQC, QNN, QSVM, and Hybrid QML with classical baselines. |
| `optimization_integration.py` | `OptimizationIntelligenceAdapter` | Real estate portfolio QUBO formulation, HiGHS MILP solve, user-triggered QAOA simulation. |
| `classical_quantum_comparator.py` | `ClassicalQuantumComparator` | Synthesizes comparative matrices, agreement indices, and scientific narratives. |
| `scenario_engine.py` | `ScenarioIntelligenceEngine` | Multi-parcel multi-scenario cross-comparison and Pareto efficiency frontiers. |
| `decision_engine.py` | `DecisionIntelligenceEngine` | Synthesizes transparent recommendations, decision drivers, and human-in-the-loop checklists. |
| `provenance_validator.py` | `IntelligenceProvenanceValidator` | Enforces 5 data source tiers and rejects synthetic data disguised as statutory records. |
| `orchestration.py` | `IntelligenceOrchestrator` | Central execution coordinator, trace ledger (`exec_intel_xxxx`), and report ledger. |
| `report_generator.py` | `DecisionReportGenerator` | Publication-grade Markdown dossier synthesizer with integrity badges. |

---

## 4. MATHEMATICAL AND ANALYTICAL CONTRACTS

### 4.1. Coordinate Reference System (CRS) Transformation
All spatial queries project raw WGS-84 geographic coordinates $(\phi, \lambda)$ into Universal Transverse Mercator (UTM) Zone 43N (EPSG:32643) with central meridian $\lambda_0 = 75.0^\circ\text{ E}$, eliminating spherical degree distortion when computing metric buffers and parcel surface areas.

### 4.2. 12-Dimensional Model-Ready Feature Vector
Across all QML and classical models, parcels are standardized into the vector:
$$\mathbf{x} = [x_1, x_2, \dots, x_{12}]^T$$
1. `area_acres`: Total land surface in Acres.
2. `price_per_acre_crore`: Normalized land valuation (₹ Cr / Acre).
3. `highway_access_score`: Proximity index to national/state expressways $[0, 100]$.
4. `metro_transit_score`: Proximity index to PMRDA metro stations $[0, 100]$.
5. `commercial_proximity_score`: Distance to IT parks and commercial centers $[0, 100]$.
6. `healthcare_proximity_score`: Proximity index to tertiary hospital clusters $[0, 100]$.
7. `education_proximity_score`: Proximity index to university nodes $[0, 100]$.
8. `industrial_proximity_score`: Proximity index to MIDC manufacturing clusters $[0, 100]$.
9. `water_sanitation_score`: Water and sewage network availability $[0, 100]$.
10. `electricity_grid_score`: Substation evacuation headroom index $[0, 100]$.
11. `environmental_hazard_penalty`: Deduction points for river floodlines or steep terrain $[0, 100]$.
12. `projected_return_pct`: Baseline empirical return on development capital.

### 4.3. Portfolio QUBO Formulation & Independent Objective Separation
For $N$ candidate parcels, Markowitz mean-variance optimization is mapped to QUBO:
$$\min_{\mathbf{x} \in \{0, 1\}^N} \mathbf{x}^T Q \mathbf{x} + c_0$$
Where $Q$ balances unpenalized asset returns $-\mu_i$, risk variance $\lambda \sigma_i^2$, geographic micro-market concentration $\gamma$, and capital budget constraints:
$$P \cdot \left(\sum_{i=1}^N c_i x_i - B\right)^2$$
**Strict Business Safeguard:** When presenting optimization results, raw capital expenditures $\sum c_i x_i$, budget violations $\max(0, \sum c_i x_i - B)$, and unpenalized ROI $\sum \mu_i x_i$ are evaluated independently from the quadratic penalty energy.

---

## 5. HARDWARE DISCLOSURES & SCIENTIFIC PRINCIPLES

1. **Local Classical CPU Simulation**: All quantum circuit evaluations (VQC, QNN, QSVM, QAOA) are simulated locally on classical CPUs using Qiskit Aer 0.18.2 statevector and shot simulators.
2. **Zero Quantum Advantage Claims**: No claims of quantum supremacy or physical quantum device execution are made. Current NISQ CPU simulation serves exploratory research and algorithmic benchmarking.
3. **Explicit User Triggering**: QAOA optimization is never triggered automatically in the background; it requires an explicit user command in the interface.

