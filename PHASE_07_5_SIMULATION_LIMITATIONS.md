# QUANTUM ESTATE X — PHASE 07.5 SIMULATION LIMITATIONS
## Scope Boundaries, Legal Disclaimers, Stochastic Assumptions & Anti-Hallucination Boundaries

**Document ID:** `QEX-LIM-07.5`  
**Phase:** Phase 07.5 — Project Scheduling & Engineering Risk Intelligence  

---

## 1. Scope & Purpose Boundaries

QUANTUM ESTATE X Phase 07.5 is an **executive planning, spatial analytics, and decision-support modeling platform**. It is designed for preliminary feasibility screening, investor due diligence, and capital allocation assessments.

It is **EXPLICITLY NOT**:
1. A substitute for a licensed General Contractor's contractual baseline schedule (Primavera P6 or MS Project tender commitment).
2. A structural safety certificate or licensed civil engineering design sign-off.
3. A geotechnical borehole investigation or soil mechanics laboratory report.
4. A statutory single-window approval, environmental clearance, or municipal building sanction from PMRDA, PMC, or PCMC.

---

## 2. Monte Carlo Simulation Assumptions & Limitations

The schedule risk engine applies Monte Carlo simulations across 500 to 1,000 stochastic iterations based on generalized PERT / triangular distribution bounds:
- **Sample Bounds:** Minimum duration $0.85\times$, mode $1.00\times$, maximum duration $1.45\times$ (increased to $1.65\times$ for outdoor activities during peak monsoon).
- **Statistical Independence:** Tasks are treated as conditionally independent given their topological precedence constraints, except where correlated weather dampening applies.
- **Unforeseen Events:** The model does not predict catastrophic force majeure events (e.g. unpredicted earthquakes, war, pandemic shutdowns, statutory moratoriums).
- **P80 Interpretations:** The P80 quantile date represents an indicative 80% statistical confidence target assuming normal execution efficiency and timely payments.

---

## 3. Anti-Hallucination Safeguards

1. **No Synthetic Soil Profiles:** If no physical borehole soil report is uploaded, bearing capacity is explicitly marked as `UNKNOWN`.
2. **No False Quantum Advantage Claims:** All Critical Path calculations use deterministic classical graph algorithms (Kahn's topological sort, forward/backward passes). Monte Carlo simulations use pseudorandom pseudo-stochastic generation. Quantum algorithms are isolated to Phase 04/05/06 optimization engines.
3. **Statutory Advisory Banners:** Every schedule export and API response includes explicit disclaimers regarding PMRDA compliance and site verification prerequisites.

