# QUANTUM ESTATE X — PHASE 07.6 SCORING METHODOLOGY
## Multi-Criteria Decision Analysis (MCDA), Dimension Normalization & Blocker Isolation

**Document ID:** QEX-PH07-6-SCORE-2026-V1  
**Module:** `backend/app/engines/development_intelligence/feasibility_scoring_engine.py`  
**Classification:** Analytical Formulation  

---

## 1. Multi-Criteria Scoring Principles

To provide meaningful decision support across diverse real estate typologies, Phase 07.6 uses an adapted **Multi-Attribute Utility Theory (MAUT)** framework governed by two non-negotiable principles:
1. **Dimension Normalization:** All raw physical, financial, and regulatory metrics are normalized to a consistent, unit-less $0.0$ to $100.0$ interval.
2. **Strict Blocker Isolation:** Deterministic fatal blockers (such as zoning prohibitions or river floodline encroachments) CANNOT be averaged away by high scores in other categories.

---

## 2. Dimension Normalization Functions

### 2.1 Regulatory Compliance ($S_1$)
- Permitted under DP without special sanction: $S_1 = 88.0$
- If high FSI requires heavy TDR loading ($>3.0$): $S_1 = 73.0$
- **If Prohibited or Fatal Blocked:** $S_1 = 0.0$ (Dimension Marked `BLOCKED`)

### 2.2 Development Capacity & Floor Plate Efficiency ($S_2$)
- Optimal ground coverage ($\le 45\%$): $S_2 = 85.0$ to $95.0$
- Excessive ground coverage ($>50\%$): $S_2 = \max(30.0, 85.0 - (\text{Coverage} - 50.0) \times 1.5)$

### 2.3 Infrastructure & Utility Connectivity ($S_3$)
- Approach road width $w \ge 18\text{m}$: $S_3 = 95.0$
- Road width $12\text{m} \le w < 18\text{m}$: $S_3 = 85.0$
- Road width $9\text{m} \le w < 12\text{m}$: $S_3 = 70.0$
- Road width $< 9\text{m}$: $S_3 = 35.0$
- **If sub-standard for typology (e.g. $<9\text{m}$ for commercial):** $S_3 = 0.0$ (Marked `BLOCKED`)

### 2.4 Engineering & Geotechnical Site Risk ($S_4$)
- Certified borehole report available with verified SBC: $S_4 = 80.0$
- Soil unverified (investigation required): $S_4 = 50.0$
- **If within Blue Floodline or Hill-Slope BDP:** $S_4 = 0.0$ (Marked `BLOCKED`)

### 2.5 Construction Feasibility & Capex Viability ($S_5$)
- Evaluates blended cost per sq.ft BUA against standard regional norms:
  $$S_5 = \max\left(40.0, \min\left(100.0, 85.0 - \max\left(0.0, \frac{\text{Cost/sqft} - 4500}{100}\right)\right)\right)$$

### 2.6 Financial Viability & Commercial Return ($S_6$)
- Calibrated to developer Projected IRR ($r_{\text{IRR}}$) and Developer Margin % ($m$):
  $$S_6 = \min(100.0, \max(20.0, 2.5 \times r_{\text{IRR}} + 1.5 \times m))$$

### 2.7 Project Schedule Velocity ($S_7$)
- Evaluates critical path duration in months:
  $$S_7 = \begin{cases} 84.0 & \text{if duration } \le 36 \text{ months} \\ 69.0 & \text{if duration } > 36 \text{ months} \end{cases}$$

### 2.8 Water Sustainability & Security ($S_8$)
- Baseline $75.0$; $+15.0$ for mandatory STP dual-plumbing reuse; $+10.0$ for $>1000\text{ kL/yr}$ RWH yield ($30.0 \le S_8 \le 100.0$).

### 2.9 Clean Energy & Carbon Performance ($S_9$)
- Baseline $50.0 + (2.0 \times \text{Renewable Solar Offset \%})$ ($35.0 \le S_9 \le 100.0$).

### 2.10 Environmental & Green Space Compliance ($S_{10}$)
- Derived from Urban Heat Island Mitigation score. Penalized by $50\%$ if mandatory 10% Recreational Open Space (RG) is non-compliant.

---

## 3. Configurable Multi-Criteria Weighting

Standard default baseline weights:
$$\begin{aligned}
W = \{& w_1: 0.15 \text{ (Regulatory)}, w_2: 0.10 \text{ (Capacity)}, w_3: 0.10 \text{ (Infra)}, \\
& w_4: 0.10 \text{ (Engineering)}, w_5: 0.10 \text{ (Capex)}, w_6: 0.15 \text{ (Financial)}, \\
& w_7: 0.10 \text{ (Schedule)}, w_8: 0.05 \text{ (Water)}, w_9: 0.05 \text{ (Energy)}, w_{10}: 0.10 \text{ (Greenspace)} \}
\end{aligned}$$
Total weight $\sum w_i = 1.00$.

### Aggregate Composite Score Formulation
$$\text{Raw Weighted Score} = \frac{\sum_{i=1}^{10} w_i \times S_i}{\sum_{i=1}^{10} w_i}$$

### The Blocker Override Law
$$\text{Overall Feasibility Score} = \begin{cases}
\min(25.0, \text{Raw Weighted Score}) & \text{if } \text{has\_fatal\_blockers} = \text{True} \\
\text{Raw Weighted Score} & \text{if } \text{has\_fatal\_blockers} = \text{False}
\end{cases}$$
This ensures that a project on an illegal floodline or prohibited zone with a 40% financial IRR receives an overall score $\le 25.0$ and is unmistakably marked **BLOCKED BY VERIFIED CONSTRAINTS**.

