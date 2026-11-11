# QUANTUM ESTATE X — PHASE 07.5 SCHEDULING METHODOLOGY
## 18-Stage Work Breakdown Structure (WBS), Duration Calibration & Calendar Mechanics

**Document ID:** `QEX-METH-07.5-SCHED`  
**Phase:** Phase 07.5 — Project Scheduling & Engineering Risk Intelligence  
**Jurisdiction:** Pune Metropolitan Region (PMRDA, PMC, PCMC), Maharashtra, India  

---

## 1. 18-Stage Work Breakdown Structure (WBS)

The engine models the complete lifecycle of property development through 18 discrete, standardized activities:

| Stage ID | Stage Name | Category | Scope Description | Predecessors | Outdoor? |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `TSK-001-INV` | Preliminary Site Investigation | Pre-Construction | Boundary demarcation, title verification, physical encumbrance check | None | Yes |
| `TSK-002-SRV` | Detailed Surveys & LiDAR | Pre-Construction | Drone LiDAR, contour mapping, utility locate, access verification | `TSK-001-INV` | Yes |
| `TSK-003-DSN` | Architectural & Structural Design | Design & Eng. | GFC drawing issuance, MEP schematics, 3D BIM coordination | `TSK-002-SRV` | No |
| `TSK-004-APP` | Regulatory Sanctions & EC | Statutory | PMRDA/PMC building sanction, SEIAA Environment Clearance, CFO NOC | `TSK-003-DSN` | No |
| `TSK-005-PRC` | Procurement & Tendering | Commercial | Contractor selection, rebar/cement supply tenders, long-lead equipment | `TSK-004-APP` | No |
| `TSK-006-MOB` | Site Mobilization | Site Setup | Labour colony, batching plant erection, temporary water/power lines | `TSK-005-PRC` | Yes |
| `TSK-007-PRP` | Site Preparation & Barricading | Civil Works | Ground clearing, grubbing, topsoil stockpiling, MS perimeter hoarding | `TSK-006-MOB` | Yes |
| `TSK-008-EXC` | Bulk Earthwork & Excavation | Civil Works | Mechanical basement excavation, dewatering, slope shoring / soil nailing | `TSK-007-PRP` | Yes |
| `TSK-009-FND` | Foundation & Substructure | Structural | PCC bed, rebar fabrication, raft/pile cap casting, retaining walls | `TSK-008-EXC` | Yes |
| `TSK-010-STR` | RCC Superstructure Erection | Structural | Columns, shear walls, post-tensioned beam/slab casting floor-by-floor | `TSK-009-FND` | Yes |
| `TSK-011-MSN` | Masonry Envelope & Facade | Envelope | Autoclaved Aerated Concrete (AAC) blocks, lintels, perimeter envelope | `TSK-010-STR` | No |
| `TSK-012-ROF` | Roofing & Waterproofing | Envelope | Terrace screed, polyurethane waterproofing membrane, parapet coping | `TSK-010-STR` | Yes |
| `TSK-013-MEP` | Electrical & Plumbing Risers | MEP Services | Concealed conduit routing, CPVC water supply risers, PVC soil drainage | `TSK-011-MSN` | No |
| `TSK-014-HVC` | HVAC, Fire & Elevators | MEP Services | Fire hydrant wet risers, automatic sprinklers, elevator guide rails & cars | `TSK-013-MEP` | No |
| `TSK-015-FIN` | Architectural Finishes | Finishes | Gypsum plastering, vitrified tile flooring, UPVC window frames, painting | `TSK-013-MEP` | No |
| `TSK-016-INF` | Site Roads & External Utilities | Infrastructure | PMRDA compliant internal concrete roads, drainage swales, packaged STP | `TSK-010-STR` | Yes |
| `TSK-017-COM` | Testing & Commissioning | Closeout | Fire NOC mock drills, transformer energization, lift load testing | `TSK-014, 15, 16` | No |
| `TSK-018-HND` | OC Sanction & Handover | Closeout | Municipal joint inspection, Part-2 Occupancy Certificate, client possession | `TSK-017-COM` | No |

---

## 2. Dynamic Duration Scaling Formulations

Task durations are dynamically calibrated to the physical scope of the scenario (Gross Built-Up Area, Footprint, Number of Floors, and Building Typology):

### 2.1 RCC Superstructure Erection (`TSK-010-STR`)
The duration depends on the formwork system and typology:
$$\text{Duration (working days)} = \max(45, N_{\text{floors}} \times \text{DaysPerFloor})$$
where $\text{DaysPerFloor}$ is calibrated as follows:
- **Residential Affordable (Mivan Alu-Formwork):** 8 days/floor.
- **Residential Standard (Conventional Shuttering):** 11 days/floor.
- **Commercial Office / Residential Premium (Post-Tensioned Slabs):** 14 days/floor.
- **Industrial / Logistics Warehouse (Pre-Engineered Building):** 6 days/floor.

### 2.2 Bulk Excavation (`TSK-008-EXC`)
Calibrated based on plot area, basement levels, and mechanical excavator capacity:
$$\text{Excavation Volume} = A_{\text{plot}} \times 0.45 \times (N_{\text{basement}} \times 3.5) \quad (\text{m}^3)$$
$$\text{Duration} = \max\left(25, \min\left(90, \left\lfloor \frac{\text{Excavation Volume}}{250} \right\rfloor\right)\right)$$

### 2.3 Substructure & Foundation (`TSK-009-FND`)
$$\text{Duration} = \max(35, \min(100, \lfloor N_{\text{floors}} \times 3.5 + 20 \rfloor))$$

### 2.4 Regulatory Sanctions (`TSK-004-APP`)
Under Maharashtra Unified DCR (UDCPR 2020) and PMRDA guidelines:
- If $\text{BUA} < 20,000 \text{ m}^2$: 75 working days (Standard municipal single-window sanction).
- If $\text{BUA} \ge 20,000 \text{ m}^2$: 110 working days (Mandatory SEIAA State Environmental Clearance + High-Rise Committee review).

---

## 3. Calendar Mechanics & Working Day Conversion

### 3.1 Working Shifts & Weekly Rest Days
- **5-Day Work Week:** Monday–Friday active; Saturday and Sunday non-working.
- **6-Day Work Week (Default):** Monday–Saturday active; Sunday non-working.
- **7-Day Work Week:** Monday–Sunday active (continuous shifts).

### 3.2 Statutory Gazetted Holidays
The calendar engine embeds the Maharashtra statutory public holidays:
- Republic Day (Jan 26)
- Holi / Dhulivandan (Mar 4)
- Gudi Padwa (Mar 20)
- Dr. Babasaheb Ambedkar Jayanti (Apr 14)
- Maharashtra Day / Labour Day (May 1)
- Independence Day (Aug 15)
- Ganesh Chaturthi (Sep 14)
- Mahatma Gandhi Jayanti (Oct 2)
- Diwali / Laxmi Pujan (Nov 8)
- Christmas (Dec 25)

### 3.3 Monsoon Productivity Attenuation (June 15 – September 30)
In Pune Metropolitan Region, monsoon precipitation averages 750–1,100 mm. Outdoor activities (`is_outdoor = True`: earthwork excavation, foundation pouring, external paving, roofing) experience productivity loss.
The calendar models this by scaling daily progress by a factor of:
$$f_{\text{monsoon}} = 0.70$$
This requires $1 / 0.70 \approx 1.43$ elapsed calendar days to complete 1 working-day equivalent of outdoor civil output. Indoor activities (plastering, internal plumbing, conduit wiring) remain at $1.00\times$.

