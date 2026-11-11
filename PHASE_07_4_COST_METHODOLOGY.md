# QUANTUM ESTATE X — PHASE 07.4 COST METHODOLOGY
# Construction Cost Estimation Methodology & Standard Practices
## Pune Metropolitan Region (PMR), Maharashtra, India

---

## 1. Statutory & Industry Standard Alignment

Construction costing in QUANTUM ESTATE X adheres strictly to regional and national engineering standards:
1. **Maharashtra PWD Standard Schedule of Rates (SSR 2024-2026):** Unit rate baselines for site clearance, earthwork excavation, concrete works, structural steel, brick/block masonry, plastering, and waterproofing.
2. **Central Public Works Department (CPWD) Analysis of Rates 2023-2026:** Material consumption coefficients and labor productivity norms.
3. **Bureau of Indian Standards (BIS):**
   - **IS 456:2000:** Code of practice for plain and reinforced concrete.
   - **IS 1786:2008:** High strength deformed steel bars and wires for concrete reinforcement (Grade Fe 550D).
   - **IS 383:2016:** Coarse and fine aggregate for concrete.
   - **IS 2185 / IS 1077:** Concrete masonry units and autoclaved aerated concrete (AAC) blocks.
4. **CREDAI-MCHI Pune Market Indices (Q4-2026):** Local labor wage rates, mechanical plant rentals, and developer overhead benchmarks.

---

## 2. The 20 Standard Cost Components

The engine divides the preliminary construction capital expenditure into 20 distinct components:

| # | Component Name | Category | Calculation Basis | Typical Share (%) |
|---|----------------|----------|-------------------|-------------------|
| 1 | Site Preparation & Demarcation | `SITE_PREPARATION` | Gross Plot Area ($m^2$) | 0.1% - 0.3% |
| 2 | Excavation & Subsurface Earthwork | `EXCAVATION_EARTHWORK` | Plinth Footprint $\times$ Depth ($m^3$) | 2.0% - 3.5% |
| 3 | Foundation Substructure Concrete | `FOUNDATION_SUBSTRUCTURE` | Footprint $\times$ Substructure Factor ($m^3$) | 4.0% - 6.5% |
| 4 | Superstructure RCC Framework | `RCC_SUPERSTRUCTURE` | Gross Built-Up Area ($m^3$) | 14.0% - 18.0% |
| 5 | Reinforcement Steel (Fe-550D) | `STRUCTURAL_STEEL_REINFORCEMENT` | Metric Tonnes consumption | 12.0% - 16.0% |
| 6 | Masonry & AAC Blockwork | `MASONRY_BLOCKWORK` | Wall Area ($m^2$) | 4.0% - 6.0% |
| 7 | Roofing, Terracing & Parapets | `ROOFING_AND_PARAPET` | Roof Slab Area ($m^2$) | 1.0% - 2.0% |
| 8 | Waterproofing (Terrace & Basement) | `WATERPROOFING` | Waterproofed Area ($m^2$) | 1.5% - 2.5% |
| 9 | Doors, Windows & Glazing | `DOORS_AND_WINDOWS` | Built-Up Area ($m^2$) | 5.0% - 7.5% |
| 10| Flooring & Wall Tiling | `FLOORING_AND_TILING` | Usable Floor Area ($m^2$) | 5.0% - 8.0% |
| 11| Internal Plaster & External Paint | `PLASTERING_AND_PAINTING` | Wall & Ceiling Surface ($m^2$) | 4.5% - 6.5% |
| 12| Electrical Systems & Cabling | `ELECTRICAL_SYSTEMS` | Built-Up Area ($m^2$) | 6.0% - 8.5% |
| 13| Plumbing, Drainage & Sanitaryware | `PLUMBING_AND_SANITARY` | Built-Up Area ($m^2$) | 4.5% - 6.5% |
| 14| HVAC & Mechanical Ventilation | `HVAC_SYSTEMS` | Built-Up Area ($m^2$) | 1.0% - 9.0% |
| 15| Fire Fighting & Sprinkler Systems | `FIRE_FIGHTING_SAFETY` | Built-Up Area ($m^2$) | 2.0% - 3.5% |
| 16| High-Speed Elevators & Hoists | `LIFTS_VERTICAL_TRANSPORT` | Building Height & Number of Lifts | 2.5% - 4.5% |
| 17| Internal Roads, Paving & Hardscape | `EXTERNAL_DEVELOPMENT` | Net Open Space ($m^2$) | 1.5% - 3.0% |
| 18| Landscaping & Recreation Ground | `LANDSCAPING_HORTICULTURE` | Mandatory RG Area ($m^2$) | 0.8% - 1.5% |
| 19| External Utilities & Sewage Treatment | `SITE_UTILITIES_INFRA` | Lumpsum / Plot Area | 2.0% - 3.5% |
| 20| Unforeseen Contingency Reserve | `CONTINGENCY_ALLOWANCE` | % of Hard Construction Capex | 3.0% - 8.0% |

---

## 3. Area Basis Scaling Logic

The engine allows selecting from four standard area calculation bases:
1. **Gross Built-Up Area (GBUA):**
   The primary default for superstructure civil work, MEP distribution, and external architectural finishes. Represents the complete enclosed slab area.
2. **Chargeable Built-Up Area:**
   GBUA plus balcony and proportional common circulation area. Used for commercial and institutional leasing benchmarks.
3. **Plinth Area:**
   The exact ground-level building footprint area within the statutory setbacks. Used for site clearance, bulk basalt rock excavation, and foundation concrete.
4. **Net Usable Carpet Area (RERA):**
   Internal living or usable office area within the external walls.

---

## 4. Quality Specification Tiers

To model variance between low-cost housing and high-end commercial headquarters:

| Specification Quality Tier | Finishes Multiplier | MEP Multiplier | Structural Multiplier | Target Typology Examples |
|----------------------------|---------------------|----------------|-----------------------|--------------------------|
| **ECONOMY** | $\times 0.85$ | $\times 0.90$ | $\times 0.98$ | Affordable Housing (PMAY), Warehouses |
| **STANDARD** | $\times 1.00$ | $\times 1.00$ | $\times 1.00$ | Standard Residential Apartments, Retail |
| **LUXURY** | $\times 1.35$ | $\times 1.25$ | $\times 1.08$ | Premium High-Rise, Grade-A IT Parks |

---

## 5. Parametric Sensitivity Formulation

To evaluate budget fragility against macroeconomic volatility, the engine calculates:
$$\Delta \text{Capex} = \text{Base Capex} \times \sum_{i} (w_i \times \delta_i)$$
Where:
- $w_{\text{steel}} \approx 0.15$ (Steel weighting)
- $w_{\text{cement}} \approx 0.08$ (Cement weighting)
- $w_{\text{labour}} \approx 0.20$ (Labor wage weighting)
- $\delta_i$ is the simulated price shock ($\pm 10\%, \pm 20\%$).

