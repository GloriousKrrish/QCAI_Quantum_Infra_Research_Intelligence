# QUANTUM ESTATE X — PHASE 07.5 CASH FLOW METHODOLOGY
## S-Curve Capital Expenditure Distribution, Mobilization Advance & Retention Mechanics

**Document ID:** `QEX-METH-07.5-CF`  
**Phase:** Phase 07.5 — Project Scheduling & Engineering Risk Intelligence  

---

## 1. Capital Expenditure Distribution Principles

The construction cash-flow engine converts the total Phase 07.4 construction Capex estimate ($C_{\text{total}}$ in ₹ Crore) into monthly earned value and cash-outflow milestones. Rather than applying an arbitrary polynomial curve, the distribution is anchored directly to the duration and calendar span of each active WBS task.

For each active task $t \in V$, its allocated Capex $C_t$ is distributed uniformly across the calendar months spanning $[Start_t, End_t]$:
$$c_{t, m} = C_t \times \frac{\text{Days}(t \cap m)}{D_t}$$
Total planned expenditure in month $m$:
$$E_m = \sum_{t \in V} c_{t, m}$$
Cumulative planned expenditure at month $M$:
$$C_M = \sum_{m=1}^M E_m$$
Budget utilization percentage:
$$U_M = \frac{C_M}{C_{\text{total}}} \times 100\%$$

This creates a realistic **S-Curve** pattern:
- **Months 1–4 (Pre-construction & Excavation):** Low burn rate (2%–5%/month).
- **Months 5–18 (Substructure, Superstructure, Envelope):** High burn rate (6%–10%/month). Peak monthly funding occurs during structural topping out.
- **Months 19–24 (Finishes, Commissioning, Handover):** Tapering burn rate (2%–4%/month).

---

## 2. Mobilization Advance Mechanics (10%)

In standard Indian construction contracts (FIDIC Red Book / CPWD Works Manual):
- **Advance Payment:** A 10% mobilization advance ($0.10 \times C_{\text{total}}$) is credited to the general contractor upon site takeover and bank guarantee submission (Month 1).
- **Recovery:** Recovered pro-rata from interim progress payment certificates once cumulative billing crosses 15%, fully liquidated when billing reaches 85%.

---

## 3. Contractor Retention Withholding (5%)

To ensure defect liability protection and quality compliance:
- **Withholding Rate:** 5% is withheld from each monthly interim payment certificate:
  $$R_m = 0.05 \times E_m$$
- **Release Schedule:**
  - 50% released upon issuance of municipal Part-2 Occupancy Certificate (Handover, `TSK-018-HND`).
  - 50% released at the end of the 12-month Defect Liability Period (DLP).

---

## 4. Net Monthly Billing vs Planned Expenditure

The net cash outflow required from project lenders or equity investors each month is:
$$\text{Net Payment}_m = E_m - R_m + \text{Advance Adjustment}$$

This distinction is maintained throughout the platform:
- **Planned Expenditure ($E_m$):** Reflects physical earned value of work performed on site.
- **Net Billing ($\text{Net Payment}_m$):** Reflects actual contractual cash wire disbursements.

