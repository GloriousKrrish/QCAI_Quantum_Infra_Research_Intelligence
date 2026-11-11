"""
routes_data.py - Real-World Geospatial Data Acquisition & Management Router.

Phase 05.9 REST API:
Mounts at /api/data/*, providing typed, validated endpoints for:
- Authoritative source registration and catalog search
- Multi-format dataset ingestion (GeoJSON, CSV, KML, Shapefile ZIP)
- Remote URL public dataset import with SSRF protection
- Transparent Data Quality Index (DQI) audits
- Feature- and attribute-level provenance inspection
- Immutable dataset version history and delta change detection
- Spatial bounding-box queries for MapLibre dynamic layer rendering
- SQLite persistent storage health and coverage summaries
"""

from __future__ import annotations

import io
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile, status

from backend.app.engines.data_acquisition import (
    AcquisitionRecord,
    AcquisitionStatus,
    CoverageSummary,
    DataCategory,
    DataQualityReport,
    DatasetRecord,
    DatasetUploadRequest,
    DatasetURLImportRequest,
    DatasetVersionRecord,
    ExtendedVerificationStatus,
    FeatureRecord,
    SourceCreateRequest,
    SourceRecord,
    SourceRegistry,
    get_acquisition_orchestrator,
    get_storage_manager,
)
from backend.app.engines.data_acquisition.config import MAX_UPLOAD_SIZE_BYTES

router = APIRouter(prefix="/api/data", tags=["Real-World Data Acquisition & Storage"])


# ── 1. Health & Storage Status ──────────────────────────────────────────

@router.get("/health")
async def get_data_engine_health() -> Dict[str, Any]:
    """Operational status and storage health check."""
    storage = get_storage_manager()
    summary = storage.get_coverage_summary()
    return {
        "status": "operational",
        "engine": "Phase 05.9 Real-World Data Acquisition & Persistence Engine",
        "storage": "ACID SQLite with WAL Mode",
        "storage_path": storage.db_path,
        "database_connected": True,
        "total_datasets": summary.total_datasets,
        "total_features": summary.total_features,
        "pmrda_coverage_pct": summary.pmrda_envelope_coverage_pct,
        "supported_formats": ["GeoJSON", "CSV", "KML", "Shapefile ZIP"],
        "security_safeguards": ["SSRF Protection", "Upload Size Caps (25MB)", "Path Traversal Guards"],
    }


@router.get("/coverage", response_model=CoverageSummary)
async def get_coverage_summary() -> CoverageSummary:
    """Returns spatial data coverage statistics and envelope overlap for PMRDA."""
    storage = get_storage_manager()
    return storage.get_coverage_summary()


# ── 2. Source Registry Endpoints ────────────────────────────────────────

@router.get("/sources", response_model=List[SourceRecord])
async def list_sources(
    q: Optional[str] = Query(None, description="Search query"),
    category: Optional[DataCategory] = Query(None, description="Filter by data category"),
) -> List[SourceRecord]:
    """Lists registered government and open-data sources with filtering."""
    storage = get_storage_manager()
    sources = storage.list_sources()
    if not sources:
        # Bootstrap if table empty
        get_acquisition_orchestrator().bootstrap_canonical_datasets()
        sources = storage.list_sources()

    if category:
        sources = [s for s in sources if s.data_category == category]
    if q:
        q_clean = q.strip().lower()
        sources = [
            s for s in sources
            if q_clean in s.source_id.lower()
            or q_clean in s.publisher.lower()
            or q_clean in s.dataset_title.lower()
            or q_clean in s.coverage_area.lower()
        ]
    return sources


@router.post("/sources", response_model=SourceRecord, status_code=status.HTTP_201_CREATED)
async def register_source(req: SourceCreateRequest) -> SourceRecord:
    """Registers a new government or open-data source."""
    storage = get_storage_manager()
    existing = storage.get_source(req.source_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Source ID '{req.source_id}' is already registered.",
        )

    source = SourceRecord(**req.model_dump())
    storage.upsert_source(source)
    return source


# ── 3. Dataset Catalogue Endpoints ──────────────────────────────────────

@router.get("/datasets", response_model=List[DatasetRecord])
async def list_datasets(
    category: Optional[str] = Query(None, description="Filter by category"),
    published_only: bool = Query(True, description="Only published datasets"),
) -> List[DatasetRecord]:
    """Lists registered geographic datasets."""
    storage = get_storage_manager()
    datasets = storage.list_datasets(category=category, published_only=published_only)
    if not datasets:
        # Bootstrap default Pune sets if empty
        get_acquisition_orchestrator().bootstrap_canonical_datasets()
        datasets = storage.list_datasets(category=category, published_only=published_only)
    return datasets


@router.get("/datasets/{dataset_id}", response_model=DatasetRecord)
async def get_dataset_details(dataset_id: str) -> DatasetRecord:
    """Retrieves metadata and status for a specific dataset."""
    storage = get_storage_manager()
    ds = storage.get_dataset(dataset_id)
    if not ds:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset '{dataset_id}' not found.",
        )
    return ds


@router.get("/datasets/{dataset_id}/features")
async def get_dataset_features(
    dataset_id: str,
    limit: int = Query(2000, ge=1, le=10000),
    offset: int = Query(0, ge=0),
    as_geojson: bool = Query(True, description="Return as RFC 7946 FeatureCollection"),
) -> Any:
    """Retrieves spatial features belonging to a dataset with optional GeoJSON wrapping."""
    storage = get_storage_manager()
    ds = storage.get_dataset(dataset_id)
    if not ds:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found.")

    features = storage.get_features_by_dataset(dataset_id=dataset_id, limit=limit, offset=offset)

    if as_geojson:
        return {
            "type": "FeatureCollection",
            "properties": {
                "dataset_id": ds.dataset_id,
                "dataset_name": ds.name,
                "attribution": ds.attribution_text,
                "license": ds.license,
                "provenance_tier": ds.provenance_tier.value,
                "total_in_batch": len(features),
            },
            "features": [
                {
                    "type": "Feature",
                    "id": f.feature_id,
                    "geometry": f.geometry,
                    "properties": {
                        **f.properties,
                        "name": f.feature_name,
                        "type": f.feature_type,
                        "dataset_id": f.dataset_id,
                        "provenance_tier": f.provenance_tier.value,
                    },
                }
                for f in features
            ],
        }

    return [f.model_dump() for f in features]


@router.get("/datasets/{dataset_id}/quality", response_model=DataQualityReport)
async def get_dataset_quality_report(dataset_id: str) -> DataQualityReport:
    """Retrieves un-blackboxed Data Quality Index (DQI) breakdown."""
    storage = get_storage_manager()
    qr = storage.get_quality_report(dataset_id)
    if not qr:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quality audit not found for dataset '{dataset_id}'.",
        )
    return qr


@router.get("/datasets/{dataset_id}/versions", response_model=List[DatasetVersionRecord])
async def list_dataset_versions(dataset_id: str) -> List[DatasetVersionRecord]:
    """Lists historical versions and change summaries for a dataset."""
    storage = get_storage_manager()
    return storage.list_versions_for_dataset(dataset_id)


# ── 4. Ingestion & Upload Workflows ─────────────────────────────────────

@router.post("/datasets/upload", response_model=DatasetRecord)
async def upload_dataset_file(
    file: UploadFile = File(...),
    dataset_name: str = Form(...),
    source_id: str = Form("SRC_USER_IMPORT"),
    data_category: DataCategory = Form(DataCategory.BUILDINGS_LAND),
    provenance_tier: ExtendedVerificationStatus = Form(ExtendedVerificationStatus.USER_PROVIDED),
    description: Optional[str] = Form(None),
    auto_publish: bool = Form(True),
) -> DatasetRecord:
    """
    Uploads and ingests a local geographic file (GeoJSON, CSV, KML, Shapefile ZIP).
    Validates geometries, assesses quality, records versioning, and persists to SQLite.
    """
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File must have a name.")

    content = await file.read()
    if len(content) > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum upload size of {MAX_UPLOAD_SIZE_BYTES // (1024*1024)} MB.",
        )

    orchestrator = get_acquisition_orchestrator()
    try:
        ds_record, _, _ = orchestrator.ingest_dataset_bytes(
            raw_bytes=content,
            file_name=file.filename,
            dataset_name=dataset_name,
            source_id=source_id,
            data_category=data_category,
            provenance_tier=provenance_tier,
            description=description,
            auto_publish=auto_publish,
        )
        return ds_record
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Dataset ingestion failed: {str(e)}")


@router.post("/datasets/import", response_model=DatasetRecord)
async def import_dataset_from_url(req: DatasetURLImportRequest) -> DatasetRecord:
    """
    Safely downloads and ingests a public geographic dataset from a remote URL.
    Applies SSRF security protection, streaming byte limits, and rate throttling.
    """
    orchestrator = get_acquisition_orchestrator()
    try:
        ds_record, _, _ = orchestrator.ingest_from_remote_url(
            url=req.url,
            dataset_name=req.dataset_name,
            source_id=req.source_id,
            data_category=req.data_category,
            provenance_tier=req.provenance_tier,
            description=req.description,
            auto_publish=req.auto_publish,
        )
        return ds_record
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Remote URL import failed: {str(e)}")


# ── 5. Spatial Query & Feature Inspection ───────────────────────────────

@router.get("/spatial/query")
async def query_spatial_features(
    min_lat: float = Query(..., ge=-90.0, le=90.0),
    max_lat: float = Query(..., ge=-90.0, le=90.0),
    min_lng: float = Query(..., ge=-180.0, le=180.0),
    max_lng: float = Query(..., ge=-180.0, le=180.0),
    category: Optional[str] = Query(None),
    limit: int = Query(500, ge=1, le=2000),
) -> Dict[str, Any]:
    """
    Performs high-performance bounding-box spatial search across all published datasets.
    Returns GeoJSON FeatureCollection formatted for direct MapLibre rendering.
    """
    storage = get_storage_manager()
    features = storage.query_features_bbox(
        min_lat=min_lat,
        max_lat=max_lat,
        min_lng=min_lng,
        max_lng=max_lng,
        category=category,
        limit=limit,
    )
    return {
        "type": "FeatureCollection",
        "bbox": [min_lng, min_lat, max_lng, max_lat],
        "features": [
            {
                "type": "Feature",
                "id": f.feature_id,
                "geometry": f.geometry,
                "properties": {
                    **f.properties,
                    "feature_name": f.feature_name,
                    "feature_type": f.feature_type,
                    "dataset_id": f.dataset_id,
                    "provenance_tier": f.provenance_tier.value,
                },
            }
            for f in features
        ],
    }


@router.get("/features/{feature_id}/provenance")
async def inspect_feature_provenance(feature_id: str) -> Dict[str, Any]:
    """Inspects detailed feature- and attribute-level provenance."""
    storage = get_storage_manager()
    feat = storage.get_feature_by_id(feature_id)
    if not feat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Feature '{feature_id}' not found.")

    ds = storage.get_dataset(feat.dataset_id)
    return {
        "feature_id": feat.feature_id,
        "feature_name": feat.feature_name,
        "feature_type": feat.feature_type,
        "provenance_tier": feat.provenance_tier.value,
        "dataset": {
            "dataset_id": ds.dataset_id if ds else feat.dataset_id,
            "dataset_name": ds.name if ds else "Unknown",
            "publisher": ds.attribution_text if ds else "Unknown",
            "license": ds.license if ds else "Unknown",
            "dqi_score": ds.dqi_score if ds else None,
        },
        "attribute_provenance": {
            k: v.model_dump() for k, v in feat.attribute_provenance.items()
        },
        "coordinates": feat.geometry.get("coordinates"),
        "bounding_box": feat.bbox,
        "is_topologically_valid": feat.is_valid,
    }
