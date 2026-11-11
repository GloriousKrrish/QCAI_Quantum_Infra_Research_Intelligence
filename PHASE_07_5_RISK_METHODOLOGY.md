# QUANTUM ESTATE X — PHASE 07.5 RISK METHODOLOGY
## 6-Dimension Engineering Risk Register, 5x5 Likelihood-Impact Matrix & Anti-Hallucination Protocol

**Document ID:** `QEX-METH-07.5-RISK`  
**Phase:** Phase 07.5 — Project Scheduling & Engineering Risk Intelligence  

---

## 1. 6-Dimension Risk Taxonomy

Engineering risk analysis evaluates threats across 6 core technical and commercial categories:

### 1. Site & Geotechnical Risks
- Subsurface strata variation (e.g. fissured basalt vs soft murrum vs black cotton clay in Pune).
- High seasonal groundwater table requiring continuous deep dewatering during basement excavation.
- Adjacent structural settlements during excavation shoring / micropiling.

### 2. Environmental & Climate Risks
- Proximity to Pune river floodlines (Mutha, Mula, Pavana, Indrayani Blue/Red lines).
- Hill-top & hill-slope Bio-Diversity Park (BDP) buffer encroachment.
- Monsoon site inundation and localized flooding (June–September).

### 3. Structural & Civil Engineering Risks
- Bureau of Indian Standards Seismic Zone III compliance (IS 1893:2016 ductile detailing).
- Tall building wind shear, vortex shedding, and lateral drift limits ($H / 500$).
- Heavy equipment placement and crane radius safety buffers.

### 4. Site Infrastructure & Utilities Risks
- Approach access road width $< 12 \text{ m}$ restricting ready-mix concrete (RMC) transit mixers.
- Inadequate municipal stormwater discharge capacity necessitating on-site rainwater harvesting tanks.
- Electrical transmission line easements (MSETCL high-tension corridors).

### 5. Regulatory & Sanction Risks
- PMRDA / PMC building plan sanction delays under Unified DCPR (UDCPR 2020).
- State Environmental Impact Assessment Authority (SEIAA) clearance backlog for projects $\ge 20,000 \text{ m}^2$.
- Fire Department (CFO) provisional vs final NOC requirements.

### 6. Commercial & Financial Risks
- Reinforcement steel (rebar) and cement market commodity price shocks ($\pm 15\%$).
- Liquidity and funding gaps during peak superstructure capital expenditure months.

---

## 2. 5x5 Likelihood x Impact Risk Matrix

Every identified risk is evaluated across Likelihood ($L \in \{1, \dots, 5\}$) and Impact ($I \in \{1, \dots, 5\}$):

$$\text{Severity Score} = L \times I \quad (1 \le \text{Score} \le 25)$$

| Likelihood ($L$) | Description | Impact ($I$) | Cost Impact | Schedule Delay |
| :---: | :--- | :---: | :--- | :--- |
| **1** | Rare ($< 5\%$ probability) | **1 (Negligible)** | $< 0.5\%$ Capex | $< 1$ week |
| **2** | Unlikely ($5\% - 20\%$) | **2 (Minor)** | $0.5\% - 2.0\%$ | $1 - 3$ weeks |
| **3** | Moderate ($20\% - 50\%$) | **3 (Moderate)** | $2.0\% - 5.0\%$ | $1 - 2$ months |
| **4** | Likely ($50\% - 80\%$) | **4 (Major)** | $5.0\% - 10.0\%$ | $2 - 4$ months |
| **5** | Almost Certain ($> 80\%$) | **5 (Catastrophic)**| $> 10.0\%$ Capex | $> 4$ months |

### Severity Tiers:
- **LOW (1–4):** Manage through standard site supervision and routine inspections.
- **MODERATE (5–9):** Requires formal mitigation plan, contractor warranties, and buffer allocation.
- **HIGH (10–14):** Demands executive management oversight, structural redesign, or hedging contracts.
- **CRITICAL (15–25):** Project-halting threshold; mandatory statutory clearance or geotechnical verification before ground works.

---

## 3. Strict Anti-Hallucination Geotechnical Protocol

> [!CAUTION]
> **ANTI-HALLUCINATION ENFORCEMENT:**
> The engine strictly prohibits fabricating or synthesizing geotechnical borehole findings, Safe Bearing Capacity (SBC in kN/m²), Standard Penetration Test (SPT N-values), or soil stratification.
>
> If a certified site borehole report is absent, the system **MUST** output:
> ```
> soil_data_status: "UNKNOWN (Geotechnical Borehole Investigation Required)"
> is_geotechnical_unknown: true
> ```
> And inject mandatory risk `RSK-GEO-001` with severity tier `HIGH` (Likelihood: 4, Impact: 4, Score: 16/25).

