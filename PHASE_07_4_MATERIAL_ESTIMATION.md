# QUANTUM ESTATE X — PHASE 07.4 MATERIAL ESTIMATION
# Raw Material Quantities, Empirical Coefficients & Wastage Factors
## Conforming to IS Codes, CPWD Analysis of Rates & Pune Benchmarks

---

## 1. Material Estimation Principles

Material forecasting in QUANTUM ESTATE X provides early-stage procurement estimates prior to detailed structural drafting. The engine relies on empirical material consumption indices per unit of Gross Built-Up Area ($m^2$ GBUA) derived from CPWD Analysis of Rates and historical construction audits across Pune.

Every material line item incorporates:
- **Base Quantity:** $\text{Gross Built-Up Area} \times \text{Empirical Coefficient}$
- **Wastage Factor:** Added to account for cutting scrap, site spillage, and transit losses ($2.5\% - 10.0\%$).
- **Gross Planning Quantity:** $\text{Base Quantity} \times (1 + \frac{\text{Wastage \%}}{100})$.
- **Uncertainty Bounds:** Fixed at $\pm 10\%$ for preliminary engineering feasibility.

---

## 2. Typology Material Consumption Matrix (per $m^2$ GBUA)

| Material | Unit | Res. Standard | Res. Premium | Comm. Office | Warehouse | Ind. Mfg. |
|----------|------|---------------|--------------|--------------|-----------|-----------|
| **Ready-Mix Concrete** | $m^3$ | 0.40 | 0.45 | 0.44 | 0.22 | 0.32 |
| **Fe-550D Rebar Steel** | kg | 44.0 | 52.0 | 50.0 | 22.0 | 36.0 |
| **Cement (PPC 50kg Bags)** | bags | 3.60 | 4.20 | 3.80 | 1.80 | 2.60 |
| **Manufactured Sand (M-Sand)** | $m^3$ | 0.25 | 0.28 | 0.26 | 0.14 | 0.19 |
| **Coarse Basalt Aggregate** | $m^3$ | 0.36 | 0.40 | 0.38 | 0.20 | 0.28 |
| **AAC Blocks (150/200mm)** | $m^2$ | 1.10 | 1.25 | 0.65 | 0.35 | 0.50 |
| **Vitrified Flooring** | $m^2$ | 0.88 | 0.92 | 0.85 | 0.10 | 0.20 |
| **Acrylic Paint** | $m^2$ | 2.80 | 3.20 | 2.40 | 0.80 | 1.20 |
| **Waterproofing Systems** | $m^2$ | 0.30 | 0.35 | 0.28 | 0.15 | 0.20 |

---

## 3. Wastage Factors & Indian Standard Specifications

| Material Code | Material Name | Wastage % | Applicable Standard | Primary Purpose |
|---------------|---------------|-----------|---------------------|-----------------|
| `concrete` | Ready-Mix Concrete (M25/M35) | 3.0% | IS 456:2000 / IS 10262 | Footings, Columns, Slabs |
| `steel` | TMT Reinforcement Steel | 4.5% | IS 1786:2008 Fe-550D | Tensile reinforcement |
| `cement` | Portland Pozzolana Cement | 3.5% | IS 1489 Part 1 | Brickwork, plastering |
| `sand` | Manufactured Crushed Sand | 6.0% | IS 383:2016 Zone II | Mortar & fine aggregate |
| `aggregate` | Coarse Basalt Aggregate | 4.0% | IS 383:2016 (10/20mm) | Concrete mix |
| `aac_blocks` | Autoclaved Aerated Blocks | 5.0% | IS 2185 Part 3 | Internal / external walls |
| `flooring` | Vitrified Tile Tiling | 7.5% | IS 15622:2017 | Living & office floors |
| `paint` | Acrylic Emulsion & Primer | 5.0% | IS 5411 / IS 15489 | Wall & ceiling finishes |
| `waterproofing`| Elastomeric / Polymer Membrane | 5.0% | IS 1346 / IS 3037 | Terraces, Podiums, Basements |

