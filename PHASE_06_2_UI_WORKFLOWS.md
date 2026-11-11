# PHASE 06.2 — USER INTERFACE WORKFLOWS & OPERATIONAL MANUAL
## QUANTUM ESTATE X | Infrastructure Intelligence Frontend Division
**Document Version:** 1.0.0  
**Phase Status:** Fully Implemented & Verified  
**Mount Point:** `/infrastructure`

---

### 1. OVERVIEW & WORKSPACE LAYOUT

The **Infrastructure Intelligence Command Center** provides a single-pane-of-glass spatial decision support environment. The workspace is divided into three primary zones:

1. **Executive Header & Health Ribbon:** System version, active graph topology ($29\text{ Nodes} / 35\text{ Edges}$), 49 registered assets, and KD-Tree indexing status.
2. **Interactive Location & Preset Control Card:** Instant switching between key PMRDA industrial/tech corridors, manual coordinate inputs, and development use-case selectors.
3. **Multi-Tab Analytical Workspace:** 10 dedicated tabs encompassing 12 distinct analytical dimensions.

---

### 2. DETAILED TAB WORKFLOWS

#### Workflow 1: Executive Overview & Digital Twin Map
1. **Explore the Digital Twin:**
   - Use left-click drag to pan across Pune Metropolitan Region.
   - Hold right-click or use the **3D Tilt** button to engage the 52° perspective view.
   - Toggle the **Layers** dropdown to independently show or hide *Transportation & Rail*, *Industrial & MIDC*, *Utilities & Grids*, *Hydrology & Green*, and *Optimized Hubs*.
   - Switch between **Carto Positron** (enterprise porcelain white) and **OSM Standard** basemaps.
2. **Select a Target Parcel:**
   - Click anywhere on the map canvas to set a survey centroid pin.
   - Alternatively, click one of the quick corridor presets (*Chakan MIDC*, *Hinjewadi Phase 3*, *Talegaon MIDC*, *Wakad Junction*, *Urse Expressway*, *Bhosari MIDC*, *Sangam Bridge*).
   - The system immediately raycasts coordinates, updates the pulsing marker pin, and runs the multi-modal evaluation engine.
3. **Review the Executive Scorecard:**
   - Review the **Composite Suitability Score** (0–100) and tier badge (*HIGHLY SUITABLE*, *SUITABLE*, *CONDITIONALLY SUITABLE*, *UNSUITABLE*).
   - Inspect the **MCDA Radar Progress Bars** across transportation, industrial accessibility, utilities proximity, environmental safety, and network resilience.
   - Review bulleted **Positive Drivers**, **Risk Factors / Constraints**, and **Data Deficiencies**.

---

#### Workflow 2: Road & Multi-Modal Connectivity Inspection
1. Switch to the **Road & Multi-Modal** tab (`Route` icon).
2. Examine statutory proximity metrics:
   - Nearest National Highway (e.g., NH-60, NH-48) distance in kilometers.
   - Nearest Expressway (Mumbai-Pune Expressway) distance in kilometers.
   - Nearest Metro Station (Pune Metro Line 1 & Line 3) distance.
   - Nearest Railway Terminal and Commercial Airport (Pune Lohegaon Airport / Purandar).
3. Inspect network efficiency indices:
   - **Circuity Factor ($\tau$):** Measures the detour ratio (network distance divided by Euclidean straight-line distance).
   - **IRC-106 Congestion Multiplier:** Directly compares free-flow transit minutes against peak traffic transit minutes.
   - **Catchment Road Density:** Kilometers of paved roadway per square kilometer.

---

#### Workflow 3: Industrial Logistics & Cluster Adjacency
1. Switch to the **Industrial & Logistics** tab (`Factory` icon).
2. View cluster synergy indicators:
   - Distance to closest MIDC industrial area (Chakan, Talegaon, Bhosari, Ranjangaon).
   - Distance to closest IT/tech SEZ (Hinjewadi Infotech, Magarpatta, Kharadi WTC).
   - Distance to closest container freight station (ICD Dighi, Talegaon Dry Port).
3. Review the **Freight Dependency Note** highlighting vehicle weight limits, clearance restrictions, and arterial connection quality.

---

#### Workflow 4: Utilities Proximity & Statutory Headroom Caveat
1. Switch to the **Utilities Proximity** tab (`Zap` icon).
2. **Mandatory Due-Diligence Caveat Banner:**
   - Prominently displays the warning:
     > *"CRITICAL NOTICE: Geographic proximity to a utility asset (substation/pipeline) indicates network adjacency but does NOT prove available capacity or sanctioned headroom. Formal utility feeder sanctions from MSETCL/MSEDCL and PMC Water Dept are required."*
3. View asset proximity metrics:
   - Nearest Electrical Substation name, voltage level (400kV, 220kV, 132kV, 33kV), and distance in meters.
   - Nearest Water Treatment Plant (WTP) distance in meters.
   - Nearest Sewage Treatment Plant (STP) distance in meters.
   - Nearest Solid Waste Facility distance in meters.

---

#### Workflow 5: Hydrology & Statutory River Floodline Verification
1. Switch to the **Hydrology & Floodlines** tab (`Leaf` icon).
2. **Statutory River Flood Hazard Detection:**
   - **Blue Floodline Prohibited Zone ($0\text{–}50\text{m}$):** If detected, triggers a critical red alert: *"FATAL DEFECT: Under Maharashtra Irrigation & Water Resources statutory guidelines, all permanent construction is strictly PROHIBITED."*
   - **Red Floodline Restrictive Zone ($50\text{–}100\text{m}$):** Triggers an amber alert detailing restrictive development conditions.
3. **Terrain & Hill Slope Preservations:**
   - Ground elevation in meters Above Sea Level (ASL).
   - Terrain slope percentage and classification (Flat, Gentle, Moderate, Steep).
   - PMRDA **Biodiversity Park (BDP) / Hilltop-Hillside** prohibition verification.
   - **Forest Reserve 100m Buffer** check.

---

#### Workflow 6: Network Resilience & Single Points of Failure (SPOF)
1. Switch to the **Network Resilience** tab (`ShieldAlert` icon).
2. Review resilience score (0–100) and classification (*Low*, *Moderate*, *High*, *Resilient*).
3. Inspect independent **Egress Corridors Count** (outward escape and evacuation routes).
4. Review **Network Bottleneck Index** and specific identified failure points (e.g., single river bridge crossing dependencies in Sangamwadi, Bund Garden, or Harris Bridge).

---

#### Workflow 7: Quantum-Classical Facility Location Optimization
1. Switch to the **Facility Placement (HiGHS / QAOA)** tab (`Cpu` icon).
2. Set optimization parameters:
   - Number of facilities to open $P$ (1 to 10).
   - Redundancy penalty radius in kilometers (e.g., 4.0 km).
   - Toggle **Run Qiskit Aer QAOA Emulation** checkbox.
   - Set QAOA Repetition layers $p$ (1 to 4).
3. Click **Optimize Facility Network**.
4. Review comparative results:
   - **Classical SciPy HiGHS MILP:** Exact global optimality ($1.000\alpha$), zero gap.
   - **Qiskit Aer QAOA Statevector Emulation:** Simulated on classical CPU, reporting solution agreement percentage.
   - **Selected Facility Locations:** Green numbered hub cards detailing latitude, longitude, and assigned demand served percentage.
   - Selected hubs automatically appear on the MapLibre Digital Twin as green pulsing pins.

---

#### Workflow 8: Multi-Site Comparative Benchmark
1. Switch to the **Multi-Site Benchmark** tab (`Scale` icon).
2. Add up to 10 candidate parcels for simultaneous multi-criteria evaluation.
3. Click **Compare Sites**.
4. Inspect the comparative table:
   - Composite Suitability Score & Tier.
   - Peak Transit Travel Times.
   - Substation Proximity.
   - Flood Hazard Classification.
   - **Pareto Frontier Indicator:** Identifies non-dominated optimal choices across conflicting criteria (e.g., lowest transit time vs lowest flood risk).
5. Read the **Trade-Off Analysis Synthesis** narrative for executive decision-making.

---

#### Workflow 9: Statutory Asset Catalog Explorer
1. Switch to the **Asset Catalog (49)** tab (`Layers` icon).
2. Filter by category pills: *ALL*, *TRANSPORTATION*, *INDUSTRIAL LOGISTICS*, *UTILITIES*, *ENVIRONMENTAL*.
3. Search by keyword or asset ID.
4. Click **Evaluate At** on any row to immediately center the command center and run an evaluation at that asset's exact coordinates.

---

#### Workflow 10: Publication Dossier & SQLite WAL Traces
1. Switch to the **Report Dossier** tab (`FileText` icon).
2. **SQLite Trace Retrieval:**
   - Enter a previously issued Evaluation ID (`eval_infra_site_...`).
   - Click **Load Trace** to re-hydrate the evaluation directly from `quantum_estate_x.db`.
3. **Markdown Dossier Generation:**
   - Click **Generate Dossier** to compile a complete publication report.
   - Review executive summary, statutory due-diligence checklist, and methodology.
   - Click **Copy Markdown** to copy to clipboard or **Download .md** to save as a local file.

