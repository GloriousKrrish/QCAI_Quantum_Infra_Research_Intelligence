# PHASE 07 — ARCHITECTURAL SPECIFICATION
## Development & Engineering Intelligence Engine
**Document Version:** 1.0.0  
**Phase Status:** Milestone 07.1 Implemented & Verified  
**Package:** `backend/app/engines/development_intelligence/`

---

### 1. HIGH-LEVEL ARCHITECTURAL TOPOLOGY

The Development & Engineering Intelligence Engine provides the scientific and regulatory computing backbone to determine feasible built-up area, massing envelopes, construction costs, materials, and development risk for any candidate parcel in the Pune Metropolitan Region.

```mermaid
graph TD
    ParcelInput[Parcel Coordinates / Boundary] --> ZoningEng[ZoningIntelligenceEngine]
    ZoningEng --> AuthorityDet[Planning Authority & Zone Classification]
    AuthorityDet --> RegRegistry[StatutoryDevelopmentRegistry]
    
    subgraph Milestone 07.1: Regulatory Foundation
        RegRegistry --> UDCPR[UDCPR 2020 Table 6-A & 6-B Lookups]
        AuthorityDet --> LandUseEng[LandUsePermissibilityEngine]
        LandUseEng --> Matrix[Permissibility Matrix across 7 Typologies]
        UDCPR --> RegEng[DevelopmentRegulatoryEngine]
        Matrix --> RegEng
        RegEng --> RegProfile[RegulatoryProfileResponse]
        RegEng --> Prov[DevelopmentProvenanceTracker]
    end

    subgraph Future Milestones (07.2 - 07.6)
        RegProfile --> BuildArea[Buildable Area Engine (07.2)]
        BuildArea --> Scenarios[Engineering Scenarios & 3D Massing (07.3)]
        Scenarios --> CostEngine[Construction Cost & Materials (07.4)]
        CostEngine --> ScheduleRisk[CPM Schedule & Engineering Risk (07.5)]
        ScheduleRisk --> MasterOrch[Master Feasibility Orchestrator (07.6)]
    end

    subgraph Storage & External Integration
        MasterOrch --> SQLite[(SQLite WAL Storage)]
        MasterOrch --> Dossier[Markdown Development Dossier]
        MasterOrch --> Frontend[Development Intelligence Studio (07.7)]
    end
```

---

### 2. CORE ENGINE MODULES (MILESTONE 07.1)

#### 2.1 `config.py`
- Holds engineering unit conversion factors ($10.7639\text{ sq.ft/m}^2$, $43,560\text{ sq.ft/acre}$, $10,000\text{ m}^2/\text{ha}$).
- Encapsulates statutory metadata for UDCPR 2020, PMC DP 2021-2041, PCMC DP, PMRDA Regional DP 2041, MIDC DCR, and NBC 2016.
- Configures standard road width tiers ($<9\text{m}$ to $>30\text{m}$) and conservative fallback values ($9.0\text{m}$ default road, $200\text{ kN/m}^2$ soil SBC).

#### 2.2 `schemas.py`
- Pydantic v2 data models enforcing strict mathematical boundaries, type safety, and JSON serialization.
- Models: `RegulatoryParameterRecord`, `FSIEntitlementBreakdown`, `SetbackRequirements`, `GroundCoverageNorms`, `HeightRestrictionDetails`, `LandUsePermissibilityRecord`, `ZoningAssessmentResponse`, `RegulatoryProfileResponse`.
- Contains forward-compatible models for buildable area, conceptual massing, construction cost breakdowns, material quantities, CPM project schedules, and sustainability metrics.

#### 2.3 `development_registry.py`
- In-memory statutory repository of Maharashtra UDCPR 2020 Tables 6-A and 6-B.
- Computes Base FSI, Premium FSI (chargeable at 35% of ASR rate), TDR utilization, and total potential FSI based on governing authority and road width.
- Computes front setbacks ($3\text{m}$ to $12\text{m}$) and side/rear margins ($H/3$ or $H/5$, minimum $3\text{m}$, fire tender access $\ge 9\text{m}$).
- Enforces zero FSI for BDP hillslopes and $0.05$ FSI for agricultural zones.

#### 2.4 `land_use_engine.py`
- Evaluates whether a proposed typology (Affordable Residential, Premium Residential, Commercial Office, Retail, Industrial Manufacturing, Warehouse Logistics, Mixed-Use) is:
  * `PERMITTED`
  * `PERMITTED_WITH_CONDITIONS`
  * `PROHIBITED`
  * `REQUIRES_SPECIAL_SANCTION`
- Automatically flags mandatory Environmental Clearance (EC) under EIA Notification 2006 when proposed BUA $\ge 20,000\text{ m}^2$.

#### 2.5 `zoning_engine.py`
- Performs spatial matching against known statutory envelopes:
  * Chakan MIDC (Heavy Industrial I2)
  * Bhosari Industrial (Light Industrial I1)
  * Hinjawadi Infotech SEZ (Commercial C2 IT)
  * Kharadi EON Free Zone (Commercial C2)
  * Taljai Hills (Bio-Diversity Park BDP)
  * NDA Khadakwasla (Defence 500m Buffer)
  * Talegaon MIDC (Industrial I2)
- Infers municipal authorities (PMC vs PCMC vs PMRDA) for unzoned parcels and identifies river confluence floodline zones.

#### 2.6 `regulatory_engine.py`
- Master orchestrator for Milestone 07.1.
- Synthesizes zoning, FSI, setbacks, coverage, and height restrictions into a unified `RegulatoryProfileResponse`.
- Implements conservative recovery for unverified inputs (e.g. unspecified road width defaults to 9m with explicit disclaimer).
- Computes SHA-256 cryptographic provenance hash.

#### 2.7 `provenance.py`
- Computes deterministic SHA-256 hashes for data integrity.
- Audits input completeness and documents missing cadastral items (geotechnical boreholes, DILR demarcation, road line certificates).

---

### 3. INTEGRATION WITH EXISTING PHASES

1. **Phase 01–03 Core GIS & Parcels:**
   - Cadastral parcels from `land_intelligence.py` feed directly into `regulatory_engine.py`.
2. **Phase 05 Unified Intelligence:**
   - Regulatory outputs feed into Phase 05.8 financial scenarios and feasibility workflows.
3. **Phase 06 Infrastructure Engine:**
   - 49 verified PMRDA infrastructure assets provide road width verification, highway distances, and floodline overlays to ground the regulatory analysis.
4. **Data Acquisition (Phase 05.9):**
   - StorageManager SQLite WAL instance (`quantum_estate_x.db`) provides transaction durability for development execution records.

