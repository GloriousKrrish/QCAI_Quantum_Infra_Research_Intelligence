# QUANTUM ESTATE X — PHASE 07.4 ARCHITECTURE
# Construction Cost & Material Intelligence Engine
## Preliminary Cost Estimation, BOQ Intelligence & Parametric Commodity Modeling

---

## 1. Executive Summary & Objective

Phase 07.4 extends QUANTUM ESTATE X from statutory regulations (Phase 07.1), buildable area entitlement calculations (Phase 07.2), and multi-scenario 3D massing synthesis (Phase 07.3) into a deterministic preliminary construction engineering estimation platform.

The engine converts a selected development scenario into:
1. A **20-Component Bill of Quantities (BOQ)** preliminary cost breakdown conforming to CPWD and Maharashtra PWD Standard Schedule of Rates (SSR 2024-2026).
2. Empirical raw material consumption forecasts for 9 primary building materials (ready-mix concrete, Fe-550D rebar steel, cement, M-sand, basalt aggregate, AAC blocks, vitrified tiling, paint, waterproofing).
3. Labor manday requirements (skilled, unskilled, engineering supervision) and heavy plant/equipment mobilization costs.
4. Three-tier scenario models (**LOW_COST**, **BASE_COST**, **HIGH_COST**) accounting for contingency and market volatility.
5. Parametric commodity sensitivity matrices simulating price shocks ($\pm 10\%, \pm 20\%$) across steel, cement, and labor wages.
6. A **Financial Intelligence Bridge** connecting construction capital expenditures directly into Phase 01/05 discounted cash flow, GDV, and developer ROI models.

> **CRITICAL DISCLAIMER:** Phase 07.4 is a preliminary planning and feasibility estimation engine. It is explicitly **NOT** a certified structural design schedule, contractor quotation, tender commitment, or certified bill of quantities.

---

## 2. System Architecture & Component Interaction

```
┌────────────────────────────────────────────────────────────────────────┐
│                   PHASE 07.3 DEVELOPMENT SCENARIO                      │
│        (Massing Blocks, Footprints, Floor Counts, Height, BUA)          │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│             PHASE 07.4 CONSTRUCTION COST ENGINE SUBSYSTEMS              │
├────────────────────────────────────────────────────────────────────────┤
│  1. CostRateRegistry                                                   │
│     - 20 Component rates referencing PWD SSR 2024-2026 / CREDAI Pune    │
│     - Custom user overrides & contractor quotation tracking             │
├────────────────────────────────────────────────────────────────────────┤
│  2. MaterialQuantityEstimator                                          │
│     - IS 456 / CPWD empirical material consumption coefficients         │
│     - Typology-specific wastage margins (2.5% - 10.0%)                  │
├────────────────────────────────────────────────────────────────────────┤
│  3. LabourEquipmentEngine                                              │
│     - Skilled / Unskilled mandays based on CPWD productivity norms      │
│     - Site supervision man-months (1 engineer per 5,000 sqm)            │
│     - Equipment fleet mobilization (Tower cranes, Boom pumps, Hoists)   │
├────────────────────────────────────────────────────────────────────────┤
│  4. ConstructionCostEngine                                             │
│     - 20-component arithmetic across 4 Area Calculation Bases           │
│     - Quality specification multipliers (ECONOMY, STANDARD, LUXURY)     │
├────────────────────────────────────────────────────────────────────────┤
│  5. CostScenarioEngine & Sensitivity Engine                            │
│     - LOW (-6%), BASE (0%), HIGH (+12%) scenario tier generation       │
│     - Parametric commodity price shocks (±10%, ±20%)                   │
│     - Financial Feasibility Bridge (Land + Capex -> GDV & ROI)          │
├────────────────────────────────────────────────────────────────────────┤
│  6. ConstructionCostRepository                                         │
│     - SQLite ACID WAL durability (quantum_estate_x.db)                  │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                   FRONTEND INTERACTIVE EXPERIENCES                     │
│               - ConstructionEstimationStudio.tsx (10 Workspaces)       │
│               - Route: /development/cost-estimation                    │
│               - Exportable Markdown Dossier & Interactive Sliders      │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Modular Engine Breakdown

### 3.1 CostRateRegistry (`cost_rate_registry.py`)
Maintains 20 standard construction rate records applicable to Pune Metropolitan Region. Every unit rate possesses:
- `rate_id`: Unique identifier (e.g. `rate_superstructure_01`).
- `category`: Cost component category.
- `unit`: Physical unit (e.g., `sqm`, `cum`, `MT`, `lumpsum`, `pct`).
- `rate_value`: Unit rate in INR.
- `source_organization`: Official publisher (Maharashtra PWD, CPWD, CREDAI-MCHI).
- `provenance_tier`: `OFFICIAL_PWD_SSR`, `CPWD_SCHEDULE`, `MARKET_BENCHMARK`, or `USER_OVERRIDE`.
- `tax_treatment`: `EXCLUSIVE_OF_GST`.

### 3.2 MaterialQuantityEstimator (`material_estimator.py`)
Computes planning quantities for:
1. Ready-Mix Concrete ($m^3$): $0.36 - 0.48\ m^3 / m^2$ GBUA depending on typology.
2. TMT Fe-550D Reinforcement Steel ($kg$): $38 - 56\ kg / m^2$ GBUA.
3. PPC Cement (Bags): $3.2 - 4.2\ \text{bags} / m^2$ GBUA.
4. Manufactured Sand / M-Sand ($m^3$): $0.22 - 0.30\ m^3 / m^2$ GBUA.
5. Coarse Basalt Aggregates ($m^3$): $0.32 - 0.44\ m^3 / m^2$ GBUA.
6. AAC Block Masonry ($m^2$): $0.85 - 1.25\ m^2 / m^2$ GBUA.
7. Vitrified Flooring ($m^2$): $0.80 - 0.92\ m^2 / m^2$ GBUA.
8. Acrylic Paint ($m^2$): $2.20 - 3.20\ m^2 / m^2$ GBUA.
9. Waterproofing ($m^2$): $0.20 - 0.35\ m^2 / m^2$ GBUA.

### 3.3 LabourEquipmentEngine (`labour_equipment_engine.py`)
- **Skilled Labour:** 35 to 110 mandays per 100 $m^2$ BUA.
- **Unskilled Labour:** 45 to 130 mandays per 100 $m^2$ BUA.
- **Site Supervision:** 1 site engineer per 5,000 $m^2$ active development area (minimum 2 engineers).
- **Major Equipment Fleet:** Tower cranes (1 per 15,000 $m^2$), stationary boom concrete pumps, heavy excavators, and builder material hoists.

### 3.4 ConstructionCostEngine (`construction_cost_engine.py`)
Computes the 20 distinct component costs. It supports 4 area calculation bases:
- `GROSS_BUILT_UP_AREA`: Total slab area including structural elements.
- `CHARGEABLE_BUILT_UP_AREA`: Built-up area plus common circulation.
- `PLINTH_AREA`: Ground-level footprint area.
- `CARPET_AREA`: Net usable living / office area.

It applies specification quality multipliers:
- `ECONOMY`: Finishes $\times 0.85$, MEP $\times 0.90$, Structural $\times 0.98$.
- `STANDARD`: Finishes $\times 1.00$, MEP $\times 1.00$, Structural $\times 1.00$.
- `LUXURY`: Finishes $\times 1.35$, MEP $\times 1.25$, Structural $\times 1.08$.

### 3.5 CostScenarioEngine (`cost_scenario_engine.py`)
Generates:
- `LOW_COST`: 6% discount on finishes, 3% contingency buffer.
- `BASE_COST`: Standard rates with user-selected contingency (default 5%).
- `HIGH_COST`: 10% commodity inflation, 8% contingency buffer.
- Parametric sensitivity matrix analyzing $\pm 10\%$ and $\pm 20\%$ variations in steel, cement, and labor wages.
- Financial feasibility bridge calculating Total Investment, Gross Margin, and ROI %.

### 3.6 ConstructionCostRepository (`cost_repository.py`)
Provides ACID persistence in SQLite (WAL mode) under `construction_cost_executions` table in `backend/app/data/storage/quantum_estate_x.db`.

---

## 4. Frontend Studio Implementation

The frontend is housed in:
`frontend/src/components/development/ConstructionEstimationStudio.tsx`
Accessed via:
`/development/cost-estimation`

Includes 10 interactive workspaces:
1. **Executive Summary**: KPI metrics, categorical splits, and provenance confidence card.
2. **Scope & Specifications**: Physical envelope, block count, floor counts, ground coverage, and achieved FSI.
3. **Rate Registry & Audit**: Searchable rate explorer with inline override modal and category filtering.
4. **20-Component BOQ**: Full table of all 20 cost components with quantities, rates, and % capex share.
5. **Material Quantities**: Aggregated and itemized raw materials with wastage margins and IS standards.
6. **Labour & Equipment**: Skilled/unskilled mandays, engineering staffing, and plant rental costs.
7. **Low / Base / High Tiers**: Three-column comparative card layout.
8. **Sensitivity Analysis**: Interactive sliders for Rebar Steel, Cement, and Labour wage shocks.
9. **Financial Bridge & ROI**: Land acquisition + Capex + Approvals -> GDV and Return on Investment.
10. **Executive Dossier**: Full markdown report preview with copy and download buttons.

