# PHASE 05.9 — DATA PROVENANCE & ANTI-HALLUCINATION FRAMEWORK
## Attribute-Level Lineage, Verification Tiers, and Cryptographic Traceability

---

## 1. EXECUTIVE PRINCIPLES

In institutional real-estate and infrastructure intelligence, blending verified statutory land titles with speculative crowdsourced estimates without transparent attribution exposes capital to catastrophic legal and financial risk.

**QUANTUM ESTATE X** implements a strict **Attribute-Level Data Provenance Architecture**:
1. **Granularity Beyond Dataset Level**: A dataset may originate from an authentic source (e.g., OpenStreetMap or municipal open data), yet individual attributes within a single feature may possess divergent provenance (e.g., an authentic polygon footprint paired with an estimated floor count).
2. **Zero Hallucination Safeguard**: If an attribute (such as zoning classification, boundary easement, or physical surveyed height) is absent from the original source record, the system is strictly prohibited from fabricating a plausible value. It must flag the field with an explicit missing data alarm (`MISSING_STATUTORY_RECORD`).
3. **Cryptographic Immutability**: Every ingested feature and its constituent attribute provenance record is hashed using SHA-256 to ensure complete auditability across all subsequent analytical, machine learning, and quantum stages.

---

## 2. PROVENANCE VERIFICATION TIERS

All spatial entities and data sources are assigned to one of five mutually exclusive verification tiers:

```
┌────────────────────────────────────────────────────────────────────────┐
│  TIER 1: VERIFIED_OFFICIAL                                             │
│  Gazetted government records, statutory master plans, registered land  │
│  revenue maps, MahaRERA filings, official metro alignment surveys.     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│  TIER 2: VERIFIED_OPEN_DATA                                            │
│  Community open data with validated change history, topological audits,│
│  and open licensing (OpenStreetMap ODbL, Bhuvan public layers).        │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│  TIER 3: COMMERCIAL_LICENSED                                           │
│  Licensed commercial satellite, telecom mobility, or mapping data with │
│  verified enterprise SLA and documented collection methodology.       │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│  TIER 4: ESTIMATED / DERIVED                                           │
│  Calculated attributes derived via deterministic models, geometric     │
│  algorithms, spatial interpolations, or engineering heuristics.        │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│  TIER 5: UNVERIFIED_CROWDSOURCED                                       │
│  Raw submissions, unverified social points of interest, or unverified   │
│  public web extracts. Strictly excluded from statutory decisions.      │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. ATTRIBUTE-LEVEL PROVENANCE SPECIFICATION

In [`provenance_manager.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/provenance_manager.py), every property of a spatial feature is represented by an `AttributeProvenance` schema:

```python
class AcquisitionMethod(str, Enum):
    SURVEYED = "SURVEYED"                   # Physical geodetic / GPS survey
    STATUTORY_FILING = "STATUTORY_FILING"   # Official government gazette / filing
    DIGITIZED = "DIGITIZED"                 # Manual GIS vectorization of maps
    MODELED = "MODELED"                     # Algorithmic derivation (e.g. Dijkstra)
    INTERPOLATED = "INTERPOLATED"           # Spatial interpolation (e.g. Kriging)
    ESTIMATED = "ESTIMATED"                 # Heuristic multiplier (e.g. levels * 3.2m)
    UNKNOWN = "UNKNOWN"

class AttributeProvenance(BaseModel):
    attribute_name: str
    value: Any
    provenance_tier: ProvenanceTier
    acquisition_method: AcquisitionMethod
    source_id: str
    source_attribution: str
    is_estimated: bool
    estimation_method: Optional[str] = None
    confidence_score: float = Field(ge=0.0, le=1.0)
    audit_hash: str                         # SHA-256 hash of value + source + method
```

### Real-World Case Study: Building Height vs Floor Count

When importing building footprints from OpenStreetMap into Pune micro-markets:
- **Geometry (Polygon Coordinates)**:
  - Tier: `VERIFIED_OPEN_DATA`
  - Method: `DIGITIZED` (derived from satellite imagery alignment)
  - `is_estimated`: `False`
- **Building Height (`height_m`)**:
  - If explicitly tagged in OSM (`height="45"`):
    - Tier: `VERIFIED_OPEN_DATA`
    - Method: `SURVEYED`
    - `is_estimated`: `False`
  - If derived from `building:levels="14"` ($14 \times 3.2\text{m} = 44.8\text{m}$):
    - Tier: `ESTIMATED`
    - Method: `ESTIMATED`
    - `is_estimated`: `True`
    - `estimation_method`: `"Calculated as building:levels * 3.2m standard floor height"`
    - `confidence_score`: $0.70$
- **Downstream Safeguard**: In 3D Digital Twin visualization, the building renders with its estimated height, but in statutory FSI/FAR calculations, the system flags that physical surveyed elevation has not been certified.

### Real-World Case Study: Transit Distance & Routing

When evaluating distance from an investment parcel to the nearest MahaMetro station:
- **Straight-Line Euclidean Distance**:
  - Method: `MODELED`
  - `estimation_method`: `"Haversine / Vincenty Euclidean geodetic distance"`
  - `confidence_score`: $0.60$
- **Network Dijkstra Route Distance**:
  - Method: `SURVEYED` (mapped road network)
  - `estimation_method`: `"NetworkX road network graph with IRC-106 speed profiles"`
  - `confidence_score`: $0.95$

---

## 4. CRYPTOGRAPHIC TRACEABILITY & AUDIT HASH

To guarantee that provenance metadata cannot be tampered with between acquisition and downstream decision reporting, an **Audit Hash** is generated for every attribute:

$$\text{Hash}_{\text{attr}} = \text{SHA-256}\Big(\text{attr\_name} \parallel \text{str}(\text{value}) \parallel \text{tier} \parallel \text{method} \parallel \text{source\_id}\Big)$$

When a decision report is generated in the Intelligence Command Center, all constituent attribute hashes are rolled up into the report's root Merkle signature:
$$\text{Merkle}_{\text{root}} = \text{SHA-256}\left(\sum_{k} \text{Hash}_k\right)$$

Any modification to an underlying attribute value, or any unauthorized upgrade of an attribute's tier from `ESTIMATED` to `VERIFIED_OFFICIAL`, invalidates the root signature immediately.

---

## 5. ANTI-HALLUCINATION ENFORCEMENT RULES

The following rules are enforced globally across backend pipelines:

1. **Missing Coordinate Rejection**:
   Features with null, NaN, or infinite coordinates are rejected outright. Coordinates cannot be imputed from surrounding centroids unless explicitly tagged as `ESTIMATED_CENTROID`.
2. **Statutory Title Non-Fabrication**:
   The system never generates synthetic land survey numbers (e.g. "Survey No. 42A") or fictitious land owners. Missing parcel boundaries must be requested via TILR survey or user GeoJSON upload.
3. **No Phantom Quantum Advantage Claims**:
   Provenance metadata includes flags indicating whether optimization solutions were derived via classical HiGHS MILP, Simulated Annealing, or QAOA simulation on CPU statevectors, explicitly forbidding unsubstantiated claims of quantum speedup.
4. **Transparent Disclaimer Presentation**:
   Every report and export includes machine-readable disclaimers indicating the percentage of attributes in the analysis that are `VERIFIED_OFFICIAL` versus `ESTIMATED`.
