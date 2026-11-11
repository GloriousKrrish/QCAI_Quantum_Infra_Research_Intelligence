# QUANTUM ESTATE X — PHASE 07.5 RESOURCE PLANNING
## Time-Phased Labour Allocation, Heavy Equipment Fleet & Site Congestion Intelligence

**Document ID:** `QEX-METH-07.5-RES`  
**Phase:** Phase 07.5 — Project Scheduling & Engineering Risk Intelligence  

---

## 1. Multi-Tier Workforce Hierarchy

The resource scheduling engine breaks down construction manpower into 4 distinct skill and responsibility tiers:

1. **Skilled Artisans:**
   - Bar Benders (rebar cutting, bending, placement, tying).
   - Shuttering Carpenters (Mivan / aluminium or plywood formwork erection).
   - Masons (AAC blockwork, brick masonry, plastering).
   - MEP Technicians (licensed electricians, certified plumbing specialists, HVAC duct installers).
2. **Unskilled Labour:**
   - Material transport, mortar mixing, concrete vibrator assistance, earthwork cleanup, site housekeeping.
3. **Site Engineering Supervision:**
   - Resident Civil Site Engineers (quality checks, level surveys, pour-card inspections).
   - MEP Site Engineers (conduit testing, riser pressure testing).
4. **Project Management & Safety:**
   - Project Managers, Construction Superintendents, EHS Officers (safety barricades, harness compliance, mock drills).

---

## 2. Stage-Wise Manpower Allocation Norms

Based on empirical CPWD / PWD norms and PMRDA high-density commercial/residential practices:

| Construction Stage | Skilled / 1,000 m² BUA | Unskilled / 1,000 m² BUA | Engineers | Equipment Deployed |
| :--- | :---: | :---: | :---: | :--- |
| **Site Prep & Barricading** | 2 | 6 | 1 | 1 Excavator, 2 Dumpers |
| **Bulk Excavation & Shoring** | 3 | 8 | 2 | 3 Excavators, 6 Dumpers, 2 Dewatering Pumps |
| **Raft & Substructure** | 12 | 10 | 3 | 1 Tower Crane, 2 Concrete Boom Pumps |
| **RCC Superstructure** | 16 | 12 | 4 | 2 Tower Cranes, 2 Boom Pumps, 2 Twin Hoists |
| **Masonry & External Facade** | 10 | 6 | 2 | 2 Passenger Hoists, 4 Suspended Cradles |
| **Internal MEP Services** | 12 | 5 | 3 | Hand power tools, pipe threaders |
| **Flooring & Architectural Finishes**| 14 | 6 | 3 | Tile cutters, gypsum sprayers |
| **Testing, Commissioning & Handover**| 6 | 3 | 4 | Calibrated test rigs, smoke generators |

---

## 3. Heavy Construction Equipment Allocation & Density

### 3.1 Fixed-Base Tower Cranes
- **Height Threshold:** Buildings $> 15 \text{ m}$ (G+4 floors).
- **Radius Coverage:** Standard 50-metre jib radius covering $\approx 7,850 \text{ m}^2$ circular footprint.
- **Density Constraint:** For multi-tower developments, crane centers must be spaced $\ge 60 \text{ m}$ apart with anti-collision radio zoning to prevent jib overlaps.

### 3.2 High-Pressure Stationary Concrete Boom Pumps
- **Pumping Capacity:** Standard 60–80 m³/hour twin-cylinder pumps.
- **High-Rise Pumping:** Beyond 15 floors (45 m height), high-pressure staging pumps and hardened pipeline risers are scheduled to prevent segregation and pipe blockages.

### 3.3 External Twin-Cage Passenger-and-Material Hoists
- **Deployment Criteria:** Mandatory for structures exceeding 24 m height under Maharashtra Factory & Construction Safety rules.
- **Speed & Payload:** 36 m/minute, 2,000 kg capacity per cage.

---

## 4. Site Congestion & Over-Allocation Conflict Detection

The engine evaluates monthly workforce and equipment density against physical site constraints:
$$\text{Workforce Density} = \frac{\text{Total Active Workers}}{\text{Net Plot Area (Acres)}}$$
- **Thresholds:**
  - $\le 100 \text{ workers/acre}$: Normal operating capacity.
  - $100 - 200 \text{ workers/acre}$: High density (staggered shifts recommended).
  - $> 200 \text{ workers/acre}$: **Congestion Warning** (logistical friction, material laydown bottlenecks, increased safety incident risk).

