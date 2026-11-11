# PHASE 05.9 — PERSISTENT STORAGE & DATABASE SPECIFICATION
## SQLite WAL Spatial Architecture, Intelligence Ledger Durability & PostGIS Migration Path

---

## 1. ARCHITECTURAL OVERVIEW

Prior to Phase 05.9, historical intelligence workflows relied on transient in-memory dictionaries for execution traces, report archives, and temporary GeoJSON collections. A backend restart cleared this state, breaking auditability.

Phase 05.9 introduces an ACID-compliant, persistent spatial database engine implemented in [`storage_manager.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/storage_manager.py):
- **Database Engine**: Embedded SQLite 3 with Write-Ahead Logging (WAL).
- **Physical Location**: `backend/app/data/storage/quantum_estate_x.db`.
- **Zero Heavy Dependencies**: Pure standard library Python `sqlite3`, eliminating external C-bindings or dedicated GIS daemon requirements.
- **Dual Spatial & Analytical Ledger Role**: Persists spatial features with bounding-box indices alongside Phase 05.8 intelligence execution traces and publication dossiers.

---

## 2. SQLITE PRAGMA & CONCURRENCY CONFIGURATION

To provide high concurrency, low latency, and corruption resistance on Windows environments:

```sql
PRAGMA journal_mode = WAL;          -- Write-Ahead Logging enables concurrent readers & writer
PRAGMA busy_timeout = 10000;        -- 10-second retry ceiling on concurrent database access
PRAGMA synchronous = NORMAL;        -- Optimal durability without fsync bottlenecks on every write
PRAGMA foreign_keys = ON;           -- Enforces relational integrity across sources and features
PRAGMA cache_size = -64000;         -- 64MB memory page cache for high-speed spatial scans
```

---

## 3. RELATIONAL SCHEMA SPECIFICATION

The database comprises 8 normalized tables:

```mermaid
erDiagram
    sources ||--o{ datasets : hosts
    datasets ||--o{ dataset_versions : tracks
    datasets ||--o{ spatial_features : contains
    datasets ||--o{ data_quality_audits : audited_by
    sources ||--o{ acquisition_logs : logs
    intelligence_executions ||--o{ intelligence_reports : synthesizes

    sources {
        string source_id PK
        string publisher
        string dataset_title
        string provenance_tier
        string license
        string source_url
        string refresh_frequency
        string contact_info
        timestamp created_at
    }

    datasets {
        string dataset_id PK
        string source_id FK
        string name
        string description
        string data_category
        string geometry_type
        string crs
        string provenance_tier
        string current_version
        integer feature_count
        real min_lat
        real max_lat
        real min_lng
        real max_lng
        string status
        boolean is_published
        real dqi_score
        timestamp last_updated
        string attribution_text
        string license
    }

    dataset_versions {
        string version_id PK
        string dataset_id FK
        string version_number
        string changelog
        string checksum_sha256
        integer feature_count
        timestamp created_at
    }

    spatial_features {
        string feature_id PK
        string dataset_id FK
        string geometry_type
        text geometry_geojson
        real centroid_lat
        real centroid_lng
        real min_lat
        real max_lat
        real min_lng
        real max_lng
        text properties_json
        text provenance_json
        boolean is_duplicate
        string duplicate_of_id
        timestamp created_at
    }

    data_quality_audits {
        string audit_id PK
        string dataset_id FK
        real coordinate_completeness
        real geometry_validity
        real attribute_completeness
        real temporal_currency
        real source_authority
        real topological_consistency
        real composite_dqi
        string quality_grade
        integer duplicate_count
        real duplicate_penalty
        text audit_details_json
        timestamp audited_at
    }

    acquisition_logs {
        string log_id PK
        string source_id FK
        string acquisition_type
        string status
        integer features_acquired
        integer bytes_processed
        real duration_seconds
        string error_message
        timestamp timestamp
    }

    intelligence_executions {
        string execution_id PK
        timestamp created_at
        text parcel_input_json
        text feature_vector_json
        text suitability_json
        text risk_json
        text financial_json
        text qml_json
        text optimization_json
        text recommendation_json
        text provenance_json
        real execution_duration_sec
    }

    intelligence_reports {
        string report_id PK
        string execution_id FK
        timestamp created_at
        string parcel_id
        string parcel_name
        string recommendation_tier
        text markdown_content
        text executive_summary
        string integrity_hash
    }
```

---

## 4. SPATIAL QUERYING & INDEXING

Because pure SQLite lacks PostGIS's `GEOMETRY` column type, spatial queries are accelerated using indexed bounding-box coordinates and centroid approximations:

### Indices
```sql
CREATE INDEX idx_features_bbox ON spatial_features(min_lat, max_lat, min_lng, max_lng);
CREATE INDEX idx_features_centroid ON spatial_features(centroid_lat, centroid_lng);
CREATE INDEX idx_features_dataset ON spatial_features(dataset_id);
CREATE INDEX idx_datasets_category ON datasets(data_category);
```

### Fast Bounding-Box Spatial Query
To query features intersecting a viewport:
```sql
SELECT feature_id, geometry_type, geometry_geojson, properties_json, provenance_json
FROM spatial_features
WHERE dataset_id = ?
  AND min_lat <= :viewport_max_lat
  AND max_lat >= :viewport_min_lat
  AND min_lng <= :viewport_max_lng
  AND max_lng >= :viewport_min_lng;
```

### Centroid Proximity Metric Query
To find points within radius $R$ meters of target coordinates $(\phi_0, \lambda_0)$:
```python
# Degree window calculated via local meters-per-degree:
lat_deg_delta = radius_meters / 111320.0
lng_deg_delta = radius_meters / (111320.0 * math.cos(math.radians(target_lat)))

# Filter candidates in SQL bounding box, then compute exact haversine in Python
cursor.execute("""
    SELECT feature_id, centroid_lat, centroid_lng, properties_json
    FROM spatial_features
    WHERE centroid_lat BETWEEN ? AND ?
      AND centroid_lng BETWEEN ? AND ?
""", (target_lat - lat_deg_delta, target_lat + lat_deg_delta,
      target_lng - lng_deg_delta, target_lng + lng_deg_delta))
```

---

## 5. RESTART RECOVERY & DURABILITY VERIFICATION

A primary failure mode of embedded file databases on Windows is file-lock contention preventing clean process termination or restart.

[`SpatialStorageManager`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/engines/data_acquisition/storage_manager.py) implements explicit connection management and a thread-safe singleton pattern:
1. **Explicit `close()`**: Closes all active connection handles and releases Windows OS file locks.
2. **Crash-Safe Checkpoint**: WAL automatically recovers uncommitted journal frames upon reconnect.
3. **Automated Durability Test**: Verified in `test_storage_restart_recovery` in [`test_data_acquisition.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Industry_Intelligence-main/backend/backend/tests/test_data_acquisition.py):
   - Wrote sources, datasets, versions, features, execution traces, and decision reports.
   - Forcibly terminated and closed storage handle.
   - Re-instantiated storage manager on the same file path.
   - Verified that all datasets, features, execution traces, and decision reports retrieved identically with zero loss.

---

## 6. ENTERPRISE POSTGIS MIGRATION PATH

For enterprise deployments requiring multi-tenant clustering and distributed GIS calculations:

| SQLite Representation | PostgreSQL / PostGIS Mapping |
| :--- | :--- |
| `geometry_geojson TEXT` | `geom geometry(Geometry, 4326)` |
| `idx_features_bbox` | `CREATE INDEX idx_geom ON spatial_features USING GIST (geom);` |
| Shoelace Python calculation | `ST_Area(geom::geography)` / `ST_Length(geom::geography)` |
| Centroid BBox query | `ST_DWithin(geom::geography, ST_MakePoint(lng, lat)::geography, radius_m)` |
| `properties_json TEXT` | `properties JSONB` (GIN indexed) |
| `provenance_json TEXT` | `provenance JSONB` (GIN indexed) |

The storage manager's repository interface decouples data access, allowing a `PostGISStorageManager` subclass to replace `SpatialStorageManager` without changing API routes or business logic.
