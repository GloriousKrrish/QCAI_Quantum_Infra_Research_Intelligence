# PHASE 05.9 — DATA ACQUISITION & ENRICHMENT API REFERENCE
## REST API Endpoint Specifications under `/api/data/*`

---

## 1. OVERVIEW & BASE CONFIGURATION

The Data Acquisition and Enrichment API provides 12 typed endpoints mounted in [`backend/app/api/routes_data.py`](file:///c:/Users/Krrish%20Pawar/Desktop/PROJECTS/Quantum_Infra_Industry_Intelligence-main/Quantum_Infra_Intelligence-main/backend/app/api/routes_data.py).

- **Base URL**: `http://localhost:8000/api/data`
- **Default Authentication**: Open in local development environment.
- **Content Types**: `application/json`, `multipart/form-data`.
- **Global Error Handling**: Standardized RFC 7807 problem details with `detail` error messages.

---

## 2. ENDPOINT SUMMARY MATRIX

| Method | Endpoint | Description | Request Type | Response Type |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/data/sources` | List all registered data sources | Query Params | `List[DataSourceRecord]` |
| `POST` | `/api/data/sources` | Register a new statutory/open source | JSON Body | `DataSourceRecord` |
| `GET` | `/api/data/sources/{source_id}` | Retrieve specific data source | Path Param | `DataSourceRecord` |
| `GET` | `/api/data/datasets` | List all stored spatial datasets | Query Params | `List[DatasetMetadata]` |
| `GET` | `/api/data/datasets/{dataset_id}` | Retrieve single dataset metadata | Path Param | `DatasetMetadata` |
| `GET` | `/api/data/datasets/{dataset_id}/geojson` | Export dataset as RFC 7946 GeoJSON | Path Param | `FeatureCollection JSON` |
| `GET` | `/api/data/datasets/{dataset_id}/versions`| Retrieve dataset version history | Path Param | `List[DatasetVersionRecord]` |
| `POST` | `/api/data/datasets/upload` | Upload & ingest spatial data file | `multipart/form-data` | `DatasetIngestResponse` |
| `POST` | `/api/data/datasets/import-url` | Import remote data via safe HTTP | JSON Body | `DatasetIngestResponse` |
| `POST` | `/api/data/datasets/{dataset_id}/quality-audit` | Run full 6-factor DQI quality audit | Path Param | `DataQualityReport` |
| `GET` | `/api/data/datasets/{dataset_id}/quality-audit` | Get latest quality audit report | Path Param | `DataQualityReport` |
| `POST` | `/api/data/datasets/refresh` | Trigger scheduled source refresh | JSON Body | `RefreshExecutionResponse` |

---

## 3. DETAILED ENDPOINT SPECIFICATIONS

### 3.1. List Registered Data Sources
`GET /api/data/sources`

Retrieves registered authoritative publishers (e.g. PMRDA, MahaMetro, PMC, OSM).

**Query Parameters**:
- `category` *(optional, string)*: Filter by category (`ADMINISTRATIVE`, `TRANSPORTATION`, `INFRASTRUCTURE`, `ENVIRONMENTAL`, `CADASTRAL`).
- `provenance_tier` *(optional, string)*: Filter by verification tier (`VERIFIED_OFFICIAL`, `VERIFIED_OPEN_DATA`).

**Response (`200 OK`)**:
```json
[
  {
    "source_id": "SRC_MAHA_METRO",
    "publisher": "Maharashtra Metro Rail Corporation Limited (MahaMetro)",
    "dataset_title": "Pune Metro Rail Project Phase 1 & 2 Station Survey",
    "provenance_tier": "VERIFIED_OFFICIAL",
    "source_type": "STATUTORY_AUTHORITY",
    "source_url": "https://www.punemetrorail.org/",
    "license": "Public Transit Master Infrastructure Plan",
    "data_category": "TRANSPORTATION",
    "coverage_extent": "Pune & Pimpri-Chinchwad Metro Corridors",
    "refresh_frequency": "QUARTERLY"
  }
]
```

---

### 3.2. Register a New Data Source
`POST /api/data/sources`

Adds a new verified source to the registry.

**Request Body**:
```json
{
  "source_id": "SRC_MAHA_TRANSCO",
  "publisher": "Maharashtra State Electricity Transmission Co. Ltd.",
  "dataset_title": "Pune 400kV / 220kV Substation Grid Network",
  "provenance_tier": "VERIFIED_OFFICIAL",
  "source_type": "STATUTORY_AUTHORITY",
  "source_url": "https://www.mahatransco.in/",
  "license": "State Grid Infrastructure Disclosure",
  "data_category": "INFRASTRUCTURE",
  "coverage_extent": "PMRDA Region",
  "refresh_frequency": "ANNUAL"
}
```

**Response (`201 Created`)**: Returns created `DataSourceRecord`.

---

### 3.3. List Spatial Datasets
`GET /api/data/datasets`

Lists all ingested spatial datasets stored in SQLite.

**Query Parameters**:
- `source_id` *(optional, string)*: Filter by publisher source ID.
- `category` *(optional, string)*: Filter by data category.
- `min_dqi` *(optional, float)*: Minimum composite Data Quality Index threshold (e.g. `0.80`).

**Response (`200 OK`)**:
```json
[
  {
    "dataset_id": "ds_4ec864f89f",
    "source_id": "SRC_MAHA_METRO",
    "name": "MahaMetro Pune Phase 1 Operational Stations & Transit Hubs",
    "description": "Surveyed multi-modal transit interchange coordinates from MahaMetro.",
    "data_category": "TRANSPORTATION",
    "geometry_type": "Point",
    "crs": "EPSG:4326",
    "provenance_tier": "VERIFIED_OFFICIAL",
    "current_version": "1.0",
    "feature_count": 8,
    "bounding_box": {
      "min_lat": 18.5018,
      "max_lat": 18.6278,
      "min_lng": 73.8078,
      "max_lng": 73.9450
    },
    "status": "PUBLISHED",
    "is_published": true,
    "dqi_score": 1.0,
    "last_updated": "2026-11-08T04:20:45Z",
    "attribution_text": "Maharashtra Metro Rail Corporation Limited (MahaMetro)",
    "license": "Public Transit Master Infrastructure Plan"
  }
]
```

---

### 3.4. Export Dataset as RFC 7946 GeoJSON
`GET /api/data/datasets/{dataset_id}/geojson`

Generates an RFC 7946 standard GeoJSON `FeatureCollection` directly loadable into MapLibre GL JS, QGIS, or ArcGIS.

**Path Parameters**:
- `dataset_id`: Unique identifier of dataset (`ds_xxxxxxxxxx`).

**Response (`200 OK`)**:
```json
{
  "type": "FeatureCollection",
  "crs": {
    "type": "name",
    "properties": { "name": "urn:ogc:def:crs:OGC:1.3:CRS84" }
  },
  "features": [
    {
      "type": "Feature",
      "id": "feat_swargate_metro",
      "geometry": {
        "type": "Point",
        "coordinates": [73.8567, 18.5018]
      },
      "properties": {
        "name": "Swargate Multi-Modal Transit Interchange",
        "line": "Line 1 (Purple Line)",
        "type": "Underground Interchange",
        "provenance_tier": "VERIFIED_OFFICIAL",
        "is_estimated": false
      }
    }
  ]
}
```

---

### 3.5. Upload Spatial Dataset File
`POST /api/data/datasets/upload`

Parses, validates, deduplicates, quality-scores, and persists spatial data uploaded from user workstation.

**Request (`multipart/form-data`)**:
- `file`: Binary file payload (`.geojson`, `.json`, `.csv`, `.kml`, `.zip`).
- `source_id`: Authorized source ID (e.g. `SRC_OSM_PUNE`).
- `name`: Human-readable dataset name.
- `data_category`: Domain category string.
- `description` *(optional)*: Extended dataset synopsis.

**Response (`201 Created`)**:
```json
{
  "dataset_id": "ds_a1b2c3d4e5",
  "name": "Pune Highway Logistics Corridors",
  "features_ingested": 142,
  "geometry_type": "LineString",
  "crs": "EPSG:4326",
  "dqi_score": 0.942,
  "quality_grade": "EXCELLENT",
  "duplicates_found": 0,
  "version": "1.0",
  "status": "PUBLISHED"
}
```

---

### 3.6. Import Remote Dataset via URL
`POST /api/data/datasets/import-url`

Streams and ingests a remote spatial payload with SSRF IP address validation and payload size limits.

**Request Body**:
```json
{
  "url": "https://opendata.punecorporation.org/api/export/geojson/pmc_parks.geojson",
  "source_id": "SRC_PMC_OPEN_DATA",
  "name": "PMC Public Parks & Green Envelopes",
  "data_category": "ENVIRONMENTAL",
  "description": "Geotagged public recreation and bio-reserve parks."
}
```

**Security Enforcements**:
- Private IPs (`10.0.0.0/8`, `127.0.0.0/8`, `192.168.0.0/16`, `169.254.169.254`) return `400 Bad Request` (`SSRF Violation: Target IP is in private address space`).
- Streaming ceiling: Transmissions exceeding 50MB terminate with `413 Payload Too Large`.

---

### 3.7. Execute Quality Audit
`POST /api/data/datasets/{dataset_id}/quality-audit`

Re-runs the 6-factor DQI engine on the specified dataset and saves an immutable audit record in `data_quality_audits`.

**Response (`200 OK`)**:
```json
{
  "audit_id": "audit_8f912e",
  "dataset_id": "ds_4ec864f89f",
  "coordinate_completeness": 1.0,
  "geometry_validity": 1.0,
  "attribute_completeness": 1.0,
  "temporal_currency": 0.98,
  "source_authority": 1.0,
  "topological_consistency": 1.0,
  "composite_dqi": 1.0,
  "quality_grade": "EXCELLENT",
  "duplicate_count": 0,
  "duplicate_penalty": 0.0,
  "audited_at": "2026-11-08T04:35:49Z"
}
```

---

## 4. CODE EXAMPLES

### Querying Datasets via PowerShell
```powershell
$response = Invoke-RestMethod -Uri "http://localhost:8000/api/data/datasets" -Method Get
$response | Select-Object dataset_id, name, data_category, dqi_score, feature_count | Format-Table
```

### Uploading a GeoJSON File via cURL
```bash
curl -X POST "http://localhost:8000/api/data/datasets/upload" \
  -F "file=@pune_roads.geojson" \
  -F "source_id=SRC_OSM_PUNE" \
  -F "name=Pune Primary Road Network" \
  -F "data_category=TRANSPORTATION"
```
