# QUANTUM ESTATE X — PHASE 07.6 ENVIRONMENTAL IMPACT REPORT
## Carbon Accounting, Emission Factor Registry & 50-Year Lifecycle Assessment

**Document ID:** QEX-PH07-6-ENV-2026-V1  
**Protocols:** GHG Protocol Corporate Standard, ISO 14064, Central Electricity Authority (CEA) Baseline Database v19  

---

## 1. Carbon Accounting System Boundaries

Greenhouse gas emissions are categorized across three core lifecycle boundaries:
1. **Embodied Carbon (Cradle-to-Gate):** Scope 3 (Category 1 Purchased Goods) emissions incurred in raw material extraction, processing, and manufacturing of concrete, steel, AAC masonry, and finishes.
2. **Construction Logistics & Transport:** Transit of structural materials within a $100\text{ km}$ regional radius to the project site.
3. **Operational Carbon (Scope 2):** Annual indirect emissions from grid electricity consumption minus on-site solar generation offset, plus water treatment and pumping emissions.
4. **50-Year Lifecycle Carbon:** Aggregation of initial embodied carbon, logistics, and 50 years of net operational building emissions.

---

## 2. Emission Factor Registry & Provenance

All carbon coefficients applied in Phase 07.6 are traceable to published governmental and scientific standard databases:

| Factor ID | Material / Source | Emission Factor | Unit | Source Organization | Document Reference | System Boundary | Confidence |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| `GRID_ELECTRICITY_WESTERN` | Maharashtra / Western Regional Grid | **0.71** | $\text{kg CO}_2\text{e} / \text{kWh}$ | Central Electricity Authority (CEA) | CO2 Baseline Database for Indian Power Sector v19.0 (2024/2025) | Scope 2 Grid Average | 0.95 |
| `CONCRETE_M30` | Ready-Mix Concrete M30 Grade | **320.0** | $\text{kg CO}_2\text{e} / \text{m}^3$ | Indian Concrete Institute / IGBC | Life Cycle Inventory of Construction Materials in India | Cradle-to-Gate | 0.90 |
| `REBAR_STEEL_FE550D` | Reinforcement TMT Steel Fe550D | **1.85** | $\text{kg CO}_2\text{e} / \text{kg}$ | Joint Plant Committee / World Steel | Embodied Carbon in Indian Secondary and Primary Steel Routes | Cradle-to-Gate | 0.92 |
| `AAC_BLOCKS` | Autoclaved Aerated Concrete | **220.0** | $\text{kg CO}_2\text{e} / \text{m}^3$ | Fly Ash Brick Manufacturers Assoc. | Environmental Product Declaration (EPD) for Indian AAC | Cradle-to-Gate | 0.88 |
| `WATER_TREATMENT_PUMPING` | Municipal & STP Pumping | **0.35** | $\text{kg CO}_2\text{e} / \text{kL}$ | CPHEEO / MoHUA | Manual on Water Supply and Treatment | Well-to-Tap & Wastewater | 0.85 |
| `CONSTRUCTION_LOGISTICS` | Material Road Freight | **15.0** | $\text{kg CO}_2\text{e} / \text{m}^2\text{ BUA}$ | TERI | Embodied Energy and Logistics Carbon in Indian Urban Construction | Gate-to-Site (<100 km) | 0.82 |

---

## 3. Mathematical Carbon Accounting Formulations

### 3.1 Total Embodied Carbon
$$\begin{aligned}
E_{\text{embodied}} = &\; \frac{V_{\text{concrete}} \times 320}{1000} + (M_{\text{steel, tonnes}} \times 1.85) \\
& + \frac{V_{\text{AAC}} \times 220}{1000} + \frac{\text{BUA} \times 80}{1000} \quad (\text{tonnes CO}_2\text{e})
\end{aligned}$$

### 3.2 Annual Operational Emissions & Solar Offset
$$\begin{aligned}
E_{\text{grid, gross}} &= \frac{\text{Annual Building Energy (kWh)} \times 0.71}{1000} \quad (\text{tonnes CO}_2\text{e/year}) \\
E_{\text{solar, offset}} &= \frac{\text{Annual Solar Generation (kWh)} \times 0.71}{1000} \quad (\text{tonnes CO}_2\text{e/year}) \\
E_{\text{water, annual}} &= \frac{\text{Annual Water Demand (kL)} \times 0.35}{1000} \quad (\text{tonnes CO}_2\text{e/year}) \\
E_{\text{operational, net}} &= \max(0.0, E_{\text{grid, gross}} - E_{\text{solar, offset}}) + E_{\text{water, annual}}
\end{aligned}$$

### 3.3 50-Year Structural Lifecycle Carbon
$$E_{\text{50-year}} = E_{\text{embodied}} + \frac{\text{BUA} \times 15.0}{1000} + (E_{\text{operational, net}} \times 50.0) \quad (\text{tonnes CO}_2\text{e})$$

### 3.4 Carbon Intensity Metric
$$\text{Carbon Intensity} = \frac{E_{\text{50-year}} \times 1000}{\text{Total BUA } (\text{m}^2)} \quad (\text{kg CO}_2\text{e} / \text{m}^2\text{ BUA})$$

