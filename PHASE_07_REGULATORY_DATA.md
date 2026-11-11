# PHASE 07 — STATUTORY REGULATORY DATA SPECIFICATION
## Unified Development Control & Promotion Regulations (UDCPR 2020)
**Document Version:** 1.0.0  
**Status:** Approved & Implemented in Engine Registry  
**Applicability:** Pune Metropolitan Region (PMRDA, PMC, PCMC, MIDC jurisdictions)

---

### 1. REGULATORY FOUNDATION & LEGAL MANDATE

Development rights in the Pune Metropolitan Region are governed primarily by the **Unified Development Control and Promotion Regulations for Maharashtra State (UDCPR 2020)** sanctioned under the Maharashtra Regional and Town Planning Act, 1966 (MRTP Act 1966 Section 37(1AA)), along with the respective municipal Development Plans:
- **PMC Sanctioned Development Plan 2021-2041**
- **PCMC Sanctioned Development Plan**
- **PMRDA Draft Regional Development Plan 2021-2041**
- **MIDC Development Control Regulations (MID Act 1961)**
- **National Building Code of India 2016 (SP 7: 2016)**

**Core Anti-Hallucination Principle:**  
The engine does NOT apply a single hardcoded FSI scalar across Pune. FSI, setbacks, ground coverage, and height limits are mathematically computed as a piecewise function of:
1. Governing Planning Authority (Municipal vs Regional Authority vs MIDC vs Cantonment).
2. Abutting Road Width.
3. Cadastral Plot Area.
4. Statutory Land Use Zone (R1, R2, Commercial, Industrial, Agricultural, BDP).

---

### 2. UDCPR 2020 TABLE 6-A: FSI AS A FUNCTION OF ROAD WIDTH

#### 2.1 Municipal Corporations (PMC & PCMC Limits)
Under UDCPR Table 6-A, permissible Floor Space Index is tiered into three distinct components:
1. **Base FSI ($\text{FSI}_{\text{base}}$):** Inherent development right available without municipal premium.
2. **Premium FSI ($\text{FSI}_{\text{prem}}$):** Additional FSI purchasable from the planning authority charged at 35% of the Annual Statement of Rates (ASR / Ready Reckoner) land value.
3. **Transferable Development Rights ($\text{TDR}_{\text{max}}$):** Credit certificates purchased from the open market generated from road widening, reservations, or heritage surrender.

$$\text{FSI}_{\text{total}} = \text{FSI}_{\text{base}} + \text{FSI}_{\text{prem}} + \text{TDR}_{\text{max}}$$

| Abutting Road Width ($W$) | Road Classification | Base FSI | Premium FSI (Max) | TDR (Max) | Maximum Building Potential |
| :--- | :--- | :---: | :---: | :---: | :---: |
| $W < 9.0\text{ m}$ | Narrow Internal Lane | 1.10 | 0.00 | 0.00 | **1.10** |
| $9.0\text{ m} \le W < 12.0\text{ m}$ | Sub-Arterial Street | 1.10 | 0.30 | 0.40 | **1.80** |
| $12.0\text{ m} \le W < 15.0\text{ m}$ | Collector Road | 1.20 | 0.40 | 0.65 | **2.25** |
| $15.0\text{ m} \le W < 18.0\text{ m}$ | Secondary Arterial | 1.20 | 0.50 | 0.75 | **2.45** |
| $18.0\text{ m} \le W < 24.0\text{ m}$ | Primary Arterial | 1.20 | 0.50 | 0.90 | **2.60** |
| $24.0\text{ m} \le W < 30.0\text{ m}$ | Major Corridor | 1.30 | 0.50 | 1.10 | **2.90** |
| $W \ge 30.0\text{ m}$ | Highway / Mass Transit Spur | 1.40 | 0.50 | 1.40 | **3.30** |

#### 2.2 Regional Planning Authority (PMRDA Envelope Outside Municipal Limits)
In rural and peri-urban PMRDA growth centers, base FSI and TDR utilization are calibrated to regional infrastructure capacity:

| Abutting Road Width ($W$) | Base FSI | Premium FSI | TDR (Max) | Maximum Building Potential |
| :--- | :---: | :---: | :---: | :---: |
| $W < 9.0\text{ m}$ | 1.00 | 0.00 | 0.00 | **1.00** |
| $9.0\text{ m} \le W < 12.0\text{ m}$ | 1.00 | 0.20 | 0.20 | **1.40** |
| $12.0\text{ m} \le W < 15.0\text{ m}$ | 1.10 | 0.30 | 0.40 | **1.80** |
| $15.0\text{ m} \le W < 18.0\text{ m}$ | 1.10 | 0.40 | 0.50 | **2.00** |
| $18.0\text{ m} \le W < 24.0\text{ m}$ | 1.10 | 0.40 | 0.60 | **2.10** |
| $24.0\text{ m} \le W < 30.0\text{ m}$ | 1.20 | 0.40 | 0.70 | **2.30** |
| $W \ge 30.0\text{ m}$ | 1.20 | 0.40 | 0.80 | **2.40** |

#### 2.3 Special Incentive FSI (IT/ITES SEZ & Industrial)
- **UDCPR Clause 10.3 (IT/ITES SEZs):** Where road width $W \ge 18.0\text{m}$, designated IT/ITES parks (e.g. Hinjawadi, Kharadi, Magarpatta) may claim incentive FSI up to **3.00 to 4.00**, subject to payment of premium charges.
- **MIDC Standard Industrial:** Base FSI 1.00, Premium FSI 0.25 (Total 1.25 FSI). Warehousing and logistics corridors may receive up to 1.20–1.50 FSI.

---

### 3. STATUTORY SETBACK & MARGINAL DISTANCE RULES

#### 3.1 Front Setback (UDCPR Table 6-B)
Front marginal distance is strictly governed by abutting road width to ensure statutory line of street and road widening buffers:
- Road width $< 12.0\text{m}$: **3.0 meters**
- Road width $12.0\text{m} \le W < 18.0\text{m}$: **4.5 meters**
- Road width $18.0\text{m} \le W < 24.0\text{m}$: **6.0 meters**
- Road width $24.0\text{m} \le W < 30.0\text{m}$: **9.0 meters**
- Road width $\ge 30.0\text{m}$: **12.0 meters**

#### 3.2 Side and Rear Setbacks (UDCPR Clause 6.2)
Side and rear margins are governed by building height $H$ to guarantee adequate light, ventilation, and emergency fire tender access:
- $H \le 15.0\text{m}$ (Low-Rise): **3.0 meters**
- $15.0\text{m} < H \le 24.0\text{m}$ (Medium-Rise): **4.5 meters**
- $24.0\text{m} < H \le 36.0\text{m}$ (High-Rise): **6.0 meters**
- $H > 36.0\text{m}$ (Super High-Rise): **$\max(9.0\text{m}, H/5)$** (conforming to NBC 2016 Part 4 for 9m clear hydraulic platform driveway)

---

### 4. GROUND COVERAGE & STATUTORY OPEN SPACE DEDUCTIONS

#### 4.1 Permissible Ground Coverage Ceilings
- **Residential (R1/R2):** Maximum 40% (for plots $> 4,000\text{ m}^2$) or 45% (for plots $\le 4,000\text{ m}^2$).
- **Commercial (C1/C2):** Maximum 50%.
- **Industrial (I1/I2):** Maximum 50% to 55%.

#### 4.2 Mandatory Layout Deductions (UDCPR Clause 3.4)
1. **Recreational Open Space (RG):**
   - For plot layouts $\ge 0.40\text{ ha}$ ($4,000\text{ m}^2$ / $1.0\text{ acre}$), **10.0% of the gross land area** must be reserved as unpaved, open-to-sky ground-level recreational space.
2. **Amenity Space:**
   - For plot layouts $\ge 1.0\text{ ha}$ ($10,000\text{ m}^2$ / $2.47\text{ acres}$), **5.0% of the gross land area** must be surrendered or designated for public civic amenities (substation, school, public health post).

---

### 5. SPECIAL RESTRICTION OVERLAYS

1. **Statutory River Floodlines (Maharashtra Water Resources Dept):**
   - **Blue Floodline ($0\text{–}50\text{m}$ from river edge):** 25-year flood contour. All permanent construction is **STRICTLY PROHIBITED**.
   - **Red Floodline ($50\text{–}100\text{m}$ from river edge):** 100-year flood contour. Plinth must be raised $0.60\text{m}$ above Highest Flood Level (HFL); non-habitable parking permitted on ground.
2. **Bio-Diversity Park (BDP) / Hill-Top & Hill-Slope:**
   - Slopes exceeding 1:5 or areas notified as BDP (e.g. Taljai, Vetal Tekdi) have **0.0 FSI**; zero permanent building allowed.
3. **Defence Security Buffer (Works of Defence Act 1903):**
   - 500-meter security radius surrounding ammunition depots and military academies (e.g. NDA Khadakwasla, Dehu Road, Khadki). Building height capped at **15.0m**; MoD NOC mandatory.
4. **Airport Funnel Obstacle Limitation Surface (OLS):**
   - Civil Aviation Funnel (Pune Lohegaon Airport): Building height requires Airports Authority of India (AAI) NOC.

