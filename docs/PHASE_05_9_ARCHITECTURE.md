# PHASE 05.9 — REAL-WORLD DATA ACQUISITION, ENRICHMENT & INTELLIGENCE VALIDATION
## System Architecture Specification

---

## 1. EXECUTIVE OVERVIEW

Phase 05.9 transitions **QUANTUM ESTATE X** from an analytical framework operating on synthetic fixtures and mock profiles into a geographically grounded, data-driven real-estate and infrastructure intelligence ecosystem.

Focusing initially on the **Pune Metropolitan Region (PMR)** under the jurisdiction of the Pune Metropolitan Region Development Authority (PMRDA), Pune Municipal Corporation (PMC), and Pimpri-Chinchwad Municipal Corporation (PCMC), Phase 05.9 establishes:

1. **ACID-Compliant Persistent Storage Engine**: An embedded SQLite spatial and intelligence ledger database with Write-Ahead Logging (WAL) and busy timeouts, guaranteeing 100% data durability across backend restarts without requiring heavy external GIS server daemons.
2. **Multi-Format Ingestion Adapters**: Pure-Python stream parsers for RFC 7946 GeoJSON, CSV (with heuristic spatial coordinate column autodetection), OGC KML 2.2, and ESRI Shapefile ZIP archives.
3. **Rigorous Coordinate & Geometry Validation**: RFC 7946 linear ring auto-closure, counter-clockwise (CCW) exterior winding enforcement, spherical coordinate bound validation ($18.0^\circ\text{–}19.2^\circ\text{N}, 73.3^\circ\text{–}74.5^\circ\text{E}$ for PMRDA), CRS URN normalization, and geodesic/planar area calculation.
4. **Transparent Data Quality Index (DQI)**: An auditable 6-factor composite quality score $[0.0, 1.0]$ with duplicate penalties, replacing arbitrary ratings with quantifiable completeness, topological validity, and attribute fidelity metrics.
5. **Granular Attribute-Level Provenance Engine**: Cryptographic SHA-256 provenance tracking distinguishing verified official survey records from modeled, crowdsourced, or estimated values (e.g. differentiating physically surveyed building heights from floor-count multipliers).
6. **Unified REST API & Interactive UI**: 12 typed endpoints under `/api/data/*` powering the React 19 "Real-World Data Management Center" at `/data`.

---

## 2. HIGH-LEVEL SYSTEM TOPOLOGY

```
                         ┌─────────────────────────────────────────────────────────┐
                         │         Real-World Data Management Center (React 19)    │
                         │                   /data  (Port 8080)                    │
                         └──────────────────────────┬──────────────────────────────┘
                                                    │ HTTP / JSON / Multipart
                                                    ▼
                         ┌─────────────────────────────────────────────────────────┐
                         │       FastAPI Data Acquisition Router (/api/data)       │
                         │                    12 Typed Endpoints                   │
                         └──────────────────────────┬──────────────────────────────┘
                                                    │
             ┌──────────────────────────────────────┴──────────────────────────────────────┐
             ▼                                                                             ▼
┌──────────────────────────────┐                                            ┌──────────────────────────────┐
│     Ingestion & Parsing      │                                            │  Data Quality & Deduplication│
├──────────────────────────────┤                                            ├──────────────────────────────┤
│ • RFC 7946 GeoJSON Parser    │                                            │ • 6-Factor DQI Calculator    │
│ • Heuristic CSV Lat/Lng      │                                            │ • Deduplication Engine       │
│ • OGC KML 2.2 XML Adapter    │                                            │   - Exact Coordinate Hash    │
│ • ESRI Shapefile ZIP Stream  │                                            │   - Centroid Proximity BBox  │
│ • Safe HTTP Remote Stream    │                                            │   - Source ID Collision      │
└────────────┬─────────────────┘                                            └──────────────┬───────────────┘
             │                                                                             │
             ▼                                                                             │
┌──────────────────────────────┐                                                           │
│  Topological & CRS Engine    │                                                           │
├──────────────────────────────┤                                                           │
│ • CRS Normalizer (4326/32643)│                                                           │
│ • Ring Auto-Closure          │                                                           │
│ • CCW Exterior / CW Holes    │                                                           │
│ • PMRDA Bounding Box Filter  │                                                           │
│ • Geodesic & Planar Shoelace │                                                           │
└────────────┬─────────────────┘                                                           │
             │                                                                             │
             └──────────────────────────────────────┬──────────────────────────────────────┘
                                                    ▼
                         ┌─────────────────────────────────────────────────────────┐
                         │        Granular Attribute-Level Provenance Engine       │
                         │ • Verification Tiers (OFFICIAL -> ESTIMATED)           │
                         │ • Method-Specific Attribution (SURVEYED vs MODELED)     │
                         │ • Anti-Hallucination Disclaimers & Missing Value Flags  │
                         └──────────────────────────┬──────────────────────────────┘
                                                    │
                                                    ▼
                         ┌─────────────────────────────────────────────────────────┐
                         │   ACID Spatial & Intelligence Storage (SQLite 3 WAL)    │
                         │        backend/app/data/storage/quantum_estate_x.db     │
                         ├─────────────────────────────────────────────────────────┤
                         │ • sources                  • datasets                   │
                         │ • dataset_versions         • spatial_features           │
                         │ • acquisition_logs         • data_quality_audits        │
                         │ • intelligence_executions  • intelligence_reports       │
                         └─────────────────────────────────────────────────────────┘
```

---

## 3. ENGINE MODULE DECOMPOSITION

All Phase 05.9 services reside in [`backend/app/engines/data_acquisition/`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition):

| Module | Core Classes & Functions | Architectural Role |
| :--- | :--- | :--- |
| [`config.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/config.py) | `AcquisitionConfig`, `PMRDABounds` | System limits (25MB upload, 50MB download), SSRF CIDR blocklist, PMRDA coordinate envelopes, timeouts. |
| [`schemas.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/schemas.py) | `DataSourceRecord`, `DatasetMetadata`, `SpatialFeatureRecord`, `DataQualityReport`, `AttributeProvenance` | Pydantic v2 DTOs enforcing strict typing, ISO timestamps, and validation enums. |
| [`storage_manager.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/storage_manager.py) | `SpatialStorageManager` | SQLite persistent connection manager, WAL mode initialization, spatial indexing, Phase 05.8 ledger persistence bridge. |
| [`coordinate_validator.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/coordinate_validator.py) | `CoordinateValidator` | Coordinate Reference System (CRS) URN normalization, NaN/Infinity guards, spherical bounds checks. |
| [`geometry_validator.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/geometry_validator.py) | `GeometryValidator` | RFC 7946 linear ring auto-closure, winding orientation correction (CCW exterior), self-intersection checks, geodesic Shoelace area calculation. |
| [`data_quality.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/data_quality.py) | `DataQualityEvaluator` | Computes the multi-factor Data Quality Index (DQI), subscores for completeness, validity, and lineage, and grade assignments. |
| [`provenance_manager.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/provenance_manager.py) | `AttributeProvenanceManager` | Enforces attribution tagging per property; flags synthetic, modeled, or straight-line distances. |
| [`deduplication.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/deduplication.py) | `SpatialDeduplicator` | Identifies duplicate features via coordinate hashing ($\approx 1\text{m}$ precision), centroid proximity, and source ID matching. |
| [`version_manager.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/version_manager.py) | `DatasetVersionManager` | Immutable semantic version tracking (`1.0`, `1.1`), SHA-256 payload checksums, and version diff calculation. |
| [`source_registry.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/source_registry.py) | `SourceRegistry` | Catalogues canonical Pune statutory and open data providers (PMRDA, MahaMetro, PMC, PCMC, OSM, etc.). |
| [`format_adapters.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/format_adapters.py) | `FormatAdapterFactory`, `GeoJSONAdapter`, `CSVAdapter`, `KMLAdapter`, `ShapefileAdapter` | Pure-Python format ingestion engines parsing binary and text formats into standardized GeoJSON FeatureCollections. |
| [`source_connectors.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/source_connectors.py) | `HTTPConnector`, `SSRFGuard` | Secure remote data acquisition with private IP address blocking, byte-length ceilings, and timeout handling. |
| [`refresh_scheduler.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/refresh_scheduler.py) | `RefreshScheduler` | Governs automated refresh policies, rate limits, staleness monitoring, and acquisition event logging. |
| [`acquisition_orchestrator.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/acquisition_orchestrator.py) | `AcquisitionOrchestrator` | Master pipeline controller coordinating validation, ingestion, quality scoring, deduplication, and database insertion. Seeds canonical Pune datasets. |
| [`__init__.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/__init__.py) | Module Exports | Clean public API exports for external consumers and API routers. |

---

## 4. DATA ACQUISITION & PROCESSING PIPELINE

The end-to-end data pipeline guarantees that no raw, invalid, or unverified spatial data enters the analytical engines or persistent tables:

```mermaid
flowchart TD
    A[Raw Ingestion Source\nFile Upload / Remote URL] --> B{Format Adapter\nGeoJSON, CSV, KML, SHP}
    B -->|Parse to FeatureCollection| C[Coordinate & CRS Normalizer]
    C -->|Normalize URNs to EPSG:4326\nValidate Bounds| D[Topological Geometry Validator]
    D -->|Ring Closure\nCCW Winding\nShoelace Area| E[Spatial Deduplication Engine]
    E -->|Tag Duplicates\nCompute Hash| F[Data Quality Index Engine\n6-Factor DQI Evaluation]
    F -->|Compute Subscores| G[Attribute-Level Provenance Tagging]
    G -->|Tag Attributes with Tiers\nAttach SHA-256| H[SQLite Persistent Storage Engine]
    H -->|Insert Records into WAL DB| I[(quantum_estate_x.db)]
    I --> J[REST API Response\nRealWorldDataManager UI]
```

### Stage 1: Ingestion & Adaption
The incoming payload is accepted via HTTP multipart upload (`/api/data/datasets/upload`) or remote URL import (`/api/data/datasets/import-url`). The [`FormatAdapterFactory`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/format_adapters.py) delegates the payload to the appropriate adapter:
- **GeoJSON**: Direct JSON parsing with validation of top-level `type`, `features`, and geometry objects.
- **CSV**: Automatic header scanning for latitude columns (`lat`, `latitude`, `y`, `northing`, `lat_deg`) and longitude columns (`lon`, `lng`, `longitude`, `x`, `easting`). Generates GeoJSON Point geometries and preserves remaining columns as properties.
- **KML**: Pure-Python XML parsing extracting `<Placemark>`, `<Point>`, `<Polygon>`, `<LineString>`, coordinates, names, and descriptions.
- **Shapefile**: Pure-Python ZIP parser that reads the `.shp` (binary coordinate records) and `.dbf` (dBase table attributes) without native C-bindings or external GIS libraries.

### Stage 2: Coordinate & CRS Normalization
Coordinates are examined by [`CoordinateValidator`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/coordinate_validator.py):
- Standardizes diverse CRS representations (`urn:ogc:def:crs:OGC:1.3:CRS84`, `urn:ogc:def:crs:EPSG::4326`, `EPSG:4326`) to canonical `EPSG:4326`.
- Checks for `NaN`, `Infinity`, and out-of-range latitude ($[-90, 90]$) and longitude ($[-180, 180]$) values.
- Filters and tags geometries within the Pune Metropolitan Region envelope ($18.0^\circ\text{–}19.2^\circ\text{N}, 73.3^\circ\text{–}74.5^\circ\text{E}$).

### Stage 3: Topological Geometry Validation
Geometry rings are sanitized by [`GeometryValidator`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/geometry_validator.py):
- **Ring Auto-Closure**: Enforces RFC 7946 Section 3.1.6: if the last coordinate does not match the first, the first coordinate is appended.
- **Winding Order**: Corrects exterior rings to counter-clockwise (CCW, positive signed area) and interior hole rings to clockwise (CW, negative signed area).
- **Metric Area & Perimeter**: Calculates planar and geodesic surface areas in square meters and acres using the Shoelace formula on projected coordinates.

### Stage 4: Deduplication & Quality Assessment
- [`SpatialDeduplicator`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/deduplication.py) hashes centroid coordinates rounded to 5 decimal places ($\approx 1.1\text{m}$). Features matching existing entries are flagged with `duplicate_of_id`.
- [`DataQualityEvaluator`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/data_quality.py) evaluates 6 subscores and applies duplicate penalties to calculate the final composite DQI score.

### Stage 5: Granular Provenance & Storage
- Properties are audited and assigned verification tiers (`VERIFIED_OFFICIAL`, `VERIFIED_OPEN_DATA`, `ESTIMATED`, etc.) and acquisition methods (`SURVEYED`, `MODELED`, `INTERPOLATED`).
- All records, datasets, metadata, version history, quality audits, and spatial features are committed to SQLite tables under Write-Ahead Logging (WAL).

---

## 5. PERSISTENCE & LEDGER DURABILITY BRIDGE

A major architectural achievement of Phase 05.9 is the establishment of ACID-compliant SQLite persistence that bridges historical Phase 05.8 intelligence executions and reports into permanent disk storage.

Prior to Phase 05.9, Phase 05.8 maintained an in-memory execution ledger (`_execution_ledger`) and report ledger (`_report_ledger`). In Phase 05.9, [`backend/app/engines/intelligence/orchestration.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/intelligence/orchestration.py) connects directly to [`SpatialStorageManager`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/app/engines/data_acquisition/storage_manager.py):

1. **Dual-Write on Execution**: When `run_unified_intelligence_evaluation` completes, the execution record is written to both in-memory cache and the `intelligence_executions` SQLite table.
2. **Dual-Write on Report Generation**: When `generate_decision_report` produces a report, the complete record is persisted to the `intelligence_reports` SQLite table.
3. **Transparent Recovery on Boot**: When the backend server restarts, queries to `/api/intelligence/trace/{execution_id}` and `/api/intelligence/report/{report_id}` query the SQLite database if an in-memory miss occurs.
4. **Verified Durability**: Verified via automated test `test_storage_restart_recovery`, proving datasets, versions, execution traces, and decision reports survive complete Python process teardown and database reconnect.

---

## 6. INTEGRATION WITH EXISTING QUANTUM & GEOSPATIAL STACK

Phase 05.9 cleanly feeds authentic real-world infrastructure into the existing pipeline without breaking interfaces:

```mermaid
flowchart LR
    A[Data Acquisition Engine\nPMRDA & MahaMetro Data] --> B[Real Geospatial Intelligence Engine\nRGIE 1.8]
    B --> C[Intelligence Feature Builder\n12D Feature Vector]
    C --> D[Multi-Criteria Suitability\n& 5D Risk Engine]
    C --> E[Hybrid QML Framework\nVQC, QNN, QSVM]
    C --> F[Quantum Optimization Engine\nPortfolio QUBO & QAOA]
    D & E & F --> G[Decision Intelligence Engine\nAuditable Reports & Ledger]
```

- **Feature Builder Compatibility**: Ingested transit stations and arterial corridors update the proximity calculation matrices in `feature_builder.py` (`metro_transit_score`, `highway_access_score`), grounding the 12D feature vector in surveyed transit coordinates.
- **Zero Hallucination Safeguard**: Parcels lacking authentic proximity data trigger explicit missing data alarms rather than substituting synthetic placeholder coordinates.
- **MapLibre Digital Twin Sync**: Ingested datasets published with status `PUBLISHED` can be loaded dynamically into the MapLibre GL JS client via `/api/data/datasets/{dataset_id}/geojson`.
