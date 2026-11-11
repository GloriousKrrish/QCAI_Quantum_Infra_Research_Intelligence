# QUANTUM ESTATE X — PHASE 07.6 SUSTAINABILITY METHODOLOGY
## Water Balance, Rooftop Solar PV, Open Space & GRIHA Rating Formulations

**Document ID:** QEX-PH07-6-SUST-2026-V1  
**Standards:** UDCPR Maharashtra 2020, NBC 2016 Part 9, GRIHA v2019, MSEDCL Solar Net-Metering 2020  

---

## 1. Water Sustainability & Rainwater Harvesting

### 1.1 Occupancy Estimation & Consumption Norms
Occupancy is estimated based on building gross built-up area (BUA) and statutory density norms:
- **Residential Affordable / Midstage:** $25.0 \text{ m}^2 / \text{capita}$ (or 5 persons / unit)
- **Residential Premium:** $35.0 \text{ m}^2 / \text{capita}$
- **Commercial Office:** $10.0 \text{ m}^2 / \text{capita}$
- **Retail Commercial:** $15.0 \text{ m}^2 / \text{capita}$
- **Industrial / Logistics:** $45.0 \text{ m}^2 / \text{capita}$

Water consumption conforms to NBC 2016 Table 1:
- Residential: Domestic $= 135\text{ LPCD}$, Flushing $= 45\text{ LPCD}$ (Total $= 180\text{ LPCD}$)
- Commercial / Retail: Domestic $= 15\text{ LPCD}$, Flushing $= 30\text{ LPCD}$ (Total $= 45\text{ LPCD}$)

### 1.2 Rainwater Harvesting (RWH) Potential
Calculated using the standard hydrological rational method:
$$V_{\text{RWH}} = A_{\text{roof}} \times P_{\text{rain}} \times C_{\text{runoff}} \times \eta_{\text{filter}} \times 10^{-3} \quad (\text{kL/year})$$
where:
- $A_{\text{roof}} = \text{Usable roof catchment area } (\text{m}^2) = \text{Building Footprint} \times 0.90$
- $P_{\text{rain}} = \text{Pune average annual rainfall} = 850\text{ mm}$ (IMD 1991–2020 long-term climate normal)
- $C_{\text{runoff}} = 0.85$ (concrete terrace / metal roof runoff factor)
- $\eta_{\text{filter}} = 0.80$ (first-flush discard & sand-gravel filtration efficiency)

### 1.3 Sewage Treatment Plant (STP) & Dual-Plumbing Reuse
- **Mandatory Threshold:** $\text{BUA} \ge 20,000 \text{ m}^2$ or daily wastewater $\ge 20 \text{ kL/day}$ (MPCB / MoEFCC).
- **Daily Wastewater Generated:** $80\%$ of total daily water intake.
- **Treated Effluent Recovered:** $85\%$ of raw sewage through tertiary filtration.
- **Dual-Plumbing Recycle:** Treated water satisfies $100\%$ of toilet flushing and external landscape irrigation demand, reducing net freshwater municipal withdrawal by $25\%$ to $35\%$.

---

## 2. Energy Performance Index (EPI) & Rooftop Solar PV Yield

### 2.1 Baseline Energy Performance Index (EPI)
Baseline operational energy is defined by typology pursuant to the Energy Conservation Building Code (ECBC India) & GRIHA benchmarks:
- Residential Affordable: $45 \text{ kWh}/\text{m}^2/\text{year}$
- Residential Standard: $60 \text{ kWh}/\text{m}^2/\text{year}$
- Residential Premium: $85 \text{ kWh}/\text{m}^2/\text{year}$
- Commercial Grade-A Office: $135 \text{ kWh}/\text{m}^2/\text{year}$
- Retail Commercial: $160 \text{ kWh}/\text{m}^2/\text{year}$
- Warehouse / Logistics: $50 \text{ kWh}/\text{m}^2/\text{year}$

### 2.2 Rooftop Solar PV Generation Sizing
1. **Usable Rooftop Area:** $65\%$ of gross building footprint (the remaining $35\%$ is reserved for lift motor room, staircase mumty, solar water heaters, and HVAC outdoor units).
2. **Installed Capacity:** Standard high-efficiency monocrystalline PV modules ($20\%$ efficiency) require $8.0 \text{ m}^2 / \text{kWp}$ including maintenance aisles:
   $$\text{Capacity } (\text{kWp}) = \frac{A_{\text{usable roof}}}{8.0 \text{ m}^2/\text{kWp}}$$
3. **Annual Solar Generation:**
   $$\text{Solar Yield } (\text{kWh/year}) = \text{Capacity } (\text{kWp}) \times 1550 \text{ kWh/kWp/year}$$
   *(Calibrated against Pune Global Horizontal Irradiance $1,900 \text{ kWh/m}^2/\text{year}$ and $0.75$ System Performance Ratio).*
4. **Renewable Energy Offset:**
   $$\text{Renewable Offset \%} = \min\left(100.0, \frac{\text{Solar Yield}}{\text{Annual Building Demand}} \times 100\right)$$

---

## 3. Green Space, Recreational Ground (RG) & Heat Island Mitigation

### 3.1 UDCPR Rule 3.4.1 Recreational Open Space Compliance
- Plots $\ge 4,000 \text{ m}^2$: Mandatory minimum $10\%$ of gross plot area must be contiguous open ground (RG).
- Plots $< 4,000 \text{ m}^2$: Setbacks provide open circulation; mandatory RG is exempted.

### 3.2 Tree Plantation Norm
- Pursuant to the Maharashtra Urban Areas Protection and Preservation of Trees Act and PMC Tree Authority norms:
  $$\text{Mandatory Tree Count} = \max\left(5, \left\lfloor \frac{\text{Gross Plot Area } (\text{m}^2)}{80} \right\rfloor\right)$$

### 3.3 Urban Heat Island Mitigation Score (0–100)
Derived from ground permeability, vegetative shading, and Solar Reflectance Index (SRI) roof coating:
$$\text{Score} = \min\left(100.0, 0.6 \times \text{Open Space \%} + 1.5 \times \text{Green Cover \%} + 20.0\right)$$
Penalized by $50\%$ if non-compliant with mandatory RG open space.

---

## 4. Indicative GRIHA Rating Tiers

The composite sustainability score ($0$ to $100$) maps to an indicative green building rating:
- $\ge 80.0$: **GRIHA 5-Star (Exemplary Practice)**
- $68.0 - 79.9$: **GRIHA 4-Star (High Efficiency)**
- $55.0 - 67.9$: **GRIHA 3-Star (Standard Green Compliance)**
- $40.0 - 54.9$: **GRIHA 2-Star (Basic Compliance)**
- $< 40.0$: **GRIHA 1-Star / Unrated Baseline**

