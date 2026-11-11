"""
Unit and Integration Tests for Phase 05.9 Real-World Data Acquisition, Quality, Provenance, and Persistence.
"""

import io
import json
import os
import struct
import tempfile
import zipfile
import pytest
from datetime import datetime, timezone

from backend.app.engines.data_acquisition import (
    AcquisitionOrchestrator,
    CANONICAL_PUNE_SOURCES,
    CoverageSummary,
    DataCategory,
    DataQualityReport,
    DatasetRecord,
    ExtendedVerificationStatus,
    FeatureRecord,
    FormatAdapters,
    GeometryTypeEnum,
    ProvenanceManager,
    RefreshScheduler,
    SourceRecord,
    SourceRegistry,
    StorageManager,
    deduplicate_features,
    evaluate_dataset_quality,
    fetch_remote_dataset_stream,
    is_safe_remote_url,
    normalize_crs_urn,
    validate_geometry,
    validate_single_coordinate,
    VersionManager,
)


@pytest.fixture
def temp_storage():
    """Provides an isolated SQLite database in a temporary directory."""
    tmpdir = tempfile.mkdtemp()
    db_path = os.path.join(tmpdir, "test_qex.db")
    sm = StorageManager(db_path=db_path)
    for s in CANONICAL_PUNE_SOURCES:
        sm.upsert_source(s)
    yield sm
    sm.close()
    try:
        import shutil
        shutil.rmtree(tmpdir, ignore_errors=True)
    except Exception:
        pass


# ── 1. Source Registry Tests ────────────────────────────────────────────

def test_source_registry_canonical_sources():
    sources = SourceRegistry.get_all_canonical_sources()
    assert len(sources) >= 10
    ids = {s.source_id for s in sources}
    assert "SRC_PMRDA_DP_2041" in ids
    assert "SRC_PMC_GIS" in ids
    assert "SRC_OSM_PUNE" in ids


def test_source_registry_search_and_filter():
    results = SourceRegistry.search_sources(query="Metro")
    assert len(results) >= 1
    assert any("MahaMetro" in r.publisher or "Metro" in r.dataset_title for r in results)

    cat_results = SourceRegistry.search_sources(category=DataCategory.ADMINISTRATIVE)
    for r in cat_results:
        assert r.data_category == DataCategory.ADMINISTRATIVE


# ── 2. Coordinate & CRS Validation Tests ────────────────────────────────

def test_crs_urn_normalization():
    assert normalize_crs_urn("urn:ogc:def:crs:OGC:1.3:CRS84") == "EPSG:4326"
    assert normalize_crs_urn("EPSG:4326") == "EPSG:4326"
    assert normalize_crs_urn("EPSG:32643") == "EPSG:32643"
    assert normalize_crs_urn({"properties": {"name": "EPSG:4326"}}) == "EPSG:4326"


def test_coordinate_validation():
    # Valid Pune coordinate (Hinjewadi)
    valid, err = validate_single_coordinate(73.7198, 18.5912, check_pmrda_bounds=True)
    assert valid is True
    assert err is None

    # Outside PMRDA bounds (New Delhi)
    valid_out, err_out = validate_single_coordinate(77.2090, 28.6139, check_pmrda_bounds=True)
    assert valid_out is False
    assert "outside the PMRDA envelope" in err_out

    # Out of global range
    valid_inv, err_inv = validate_single_coordinate(200.0, 18.5)
    assert valid_inv is False
    assert "Longitude" in err_inv


# ── 3. Geometry Topological Validation & Auto-Repair Tests ──────────────

def test_polygon_ring_auto_closure():
    # Unclosed polygon ring
    unclosed = {
        "type": "Polygon",
        "coordinates": [
            [[73.80, 18.50], [73.85, 18.50], [73.85, 18.55], [73.80, 18.55]]  # missing closure
        ],
    }
    is_valid, issues, cleaned, bbox, area = validate_geometry(unclosed, check_pmrda_bounds=False, auto_repair=True)
    assert is_valid is True
    assert any("auto-closed" in iss for iss in issues)
    assert cleaned["coordinates"][0][0] == cleaned["coordinates"][0][-1]
    assert bbox is not None
    assert area > 0.0


def test_polygon_orientation_reversal():
    # Clockwise exterior ring (negative signed area)
    cw_ring = {
        "type": "Polygon",
        "coordinates": [
            [[73.80, 18.50], [73.80, 18.55], [73.85, 18.55], [73.85, 18.50], [73.80, 18.50]]
        ],
    }
    is_valid, issues, cleaned, _, _ = validate_geometry(cw_ring, check_pmrda_bounds=False, auto_repair=True)
    assert is_valid is True
    assert any("reversed to RFC 7946 CCW" in iss for iss in issues)


def test_invalid_geometry_rejections():
    # Degenerate polygon (< 3 vertices)
    degen = {"type": "Polygon", "coordinates": [[[73.8, 18.5], [73.8, 18.5]]]}
    is_valid, issues, _, _, _ = validate_geometry(degen, check_pmrda_bounds=False)
    assert is_valid is False

    # LineString with < 2 points
    degen_line = {"type": "LineString", "coordinates": [[73.8, 18.5]]}
    is_valid_l, issues_l, _, _, _ = validate_geometry(degen_line, check_pmrda_bounds=False)
    assert is_valid_l is False


# ── 4. Deduplication Tests ──────────────────────────────────────────────

def test_spatial_and_id_deduplication():
    f1 = FeatureRecord(
        feature_id="F1",
        dataset_id="DS1",
        version_id="V1",
        feature_name="Anchor Alpha",
        geometry={"type": "Point", "coordinates": [73.8567, 18.5204]},
        properties={"score": 85},
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OPEN_DATA,
    )
    f2 = FeatureRecord(
        feature_id="F2",  # Different ID but identical coordinates (spatial duplicate)
        dataset_id="DS1",
        version_id="V1",
        feature_name="Anchor Alpha Duplicate",
        geometry={"type": "Point", "coordinates": [73.8567, 18.5204]},
        properties={"score": 85},
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OPEN_DATA,
    )
    f3 = FeatureRecord(
        feature_id="F3",
        dataset_id="DS1",
        version_id="V1",
        feature_name="Anchor Beta",
        geometry={"type": "Point", "coordinates": [73.7198, 18.5912]},
        properties={"score": 90},
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OPEN_DATA,
    )

    unique, dup_count, notes = deduplicate_features([f1, f2, f3], resolve_conflicts=True)
    assert len(unique) == 2
    assert dup_count == 1
    assert len(notes) >= 1


# ── 5. Data Quality Index (DQI) Tests ───────────────────────────────────

def test_data_quality_index_evaluation():
    features = [
        FeatureRecord(
            feature_id=f"F_{i}",
            dataset_id="DS_TEST",
            version_id="V1",
            feature_name=f"Feature {i}",
            geometry={"type": "Point", "coordinates": [73.72 + (i * 0.01), 18.55 + (i * 0.01)]},
            properties={"zone": "commercial", "fsi": 2.5, "status": "active"},
            bbox={"min_lat": 18.55, "max_lat": 18.55, "min_lng": 73.72, "max_lng": 73.72},
            provenance_tier=ExtendedVerificationStatus.VERIFIED_OFFICIAL,
            is_valid=True,
        )
        for i in range(10)
    ]

    report = evaluate_dataset_quality(
        dataset_id="DS_TEST",
        features=features,
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OFFICIAL,
        acquisition_date=datetime.now(timezone.utc).isoformat(),
        duplicate_count=0,
    )

    assert report.composite_dqi_score >= 0.85
    assert report.rating_label in ("EXCELLENT", "GOOD")
    assert report.scores.geometry_validity == 1.0
    assert report.scores.completeness == 1.0


# ── 6. Provenance Manager Tests ─────────────────────────────────────────

def test_attribute_level_provenance_enforcement():
    feat = FeatureRecord(
        feature_id="BLD_101",
        dataset_id="DS_BLD",
        version_id="V1",
        feature_name="Cyber Tower",
        geometry={"type": "Polygon", "coordinates": [[[73.71, 18.59], [73.72, 18.59], [73.72, 18.60], [73.71, 18.59]]]},
        properties={"levels": 6},  # No measured height
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OPEN_DATA,
    )

    enriched = ProvenanceManager.attach_building_provenance(feat, "DS_BLD")
    assert "height_m" in enriched.attribute_provenance
    assert enriched.attribute_provenance["height_m"].is_modeled is True
    assert enriched.attribute_provenance["height_m"].value == 6 * 3.5

    # Guard against false official claim
    valid, err = ProvenanceManager.validate_provenance_integrity(
        ExtendedVerificationStatus.VERIFIED_OFFICIAL,
        {"height_m": ProvenanceManager.create_attribute_provenance("height_m", 12.0, "DS_BLD", is_modeled=True, confidence_score=0.45)}
    )
    assert valid is False
    assert "Cannot claim VERIFIED_OFFICIAL" in err


# ── 7. Multi-Format Adapters Tests ──────────────────────────────────────

def test_csv_ingestion_adapter():
    csv_text = "id,name,latitude,longitude,category,fsi\nP1,Alpha Point,18.552,73.801,Commercial,2.5\nP2,Beta Point,18.556,73.805,Residential,1.8\n"
    csv_bytes = csv_text.encode("utf-8")

    features = FormatAdapters.parse_csv(
        content_bytes=csv_bytes,
        dataset_id="DS_CSV",
        version_id="V1",
        provenance_tier=ExtendedVerificationStatus.USER_PROVIDED,
    )
    assert len(features) == 2
    assert features[0].geometry["type"] == "Point"
    assert features[0].geometry["coordinates"] == [73.801, 18.552]
    assert features[0].properties["category"] == "Commercial"


def test_kml_ingestion_adapter():
    kml_text = """<?xml version="1.0" encoding="UTF-8"?>
    <kml xmlns="http://www.opengis.net/kml/2.2">
      <Document>
        <Placemark>
          <name>KML Metro Station</name>
          <Point>
            <coordinates>73.8567,18.5204,0</coordinates>
          </Point>
        </Placemark>
      </Document>
    </kml>"""
    kml_bytes = kml_text.encode("utf-8")

    features = FormatAdapters.parse_kml(
        content_bytes=kml_bytes,
        dataset_id="DS_KML",
        version_id="V1",
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OPEN_DATA,
    )
    assert len(features) == 1
    assert features[0].feature_name == "KML Metro Station"
    assert features[0].geometry["coordinates"] == [73.8567, 18.5204]


# ── 8. Security & SSRF Protection Tests ─────────────────────────────────

def test_ssrf_blocking_security():
    # Localhost prohibited
    safe_lh, err_lh = is_safe_remote_url("http://localhost:8000/secret.geojson")
    assert safe_lh is False

    # Private IP prohibited
    safe_ip, err_ip = is_safe_remote_url("http://127.0.0.1:5000/data.json")
    assert safe_ip is False

    # AWS metadata service prohibited
    safe_meta, err_meta = is_safe_remote_url("http://169.254.169.254/latest/meta-data")
    assert safe_meta is False

    # Non-HTTP protocol prohibited
    safe_file, err_file = is_safe_remote_url("file:///etc/passwd")
    assert safe_file is False


# ── 9. Storage & Backend Restart Durability Tests ────────────────────────

def test_storage_restart_recovery(temp_storage):
    # 1. Initialize and insert a dataset and features
    ds = DatasetRecord(
        dataset_id="DS_PERSIST_01",
        source_id="SRC_OSM_PUNE",
        name="Persistence Test Dataset",
        data_category=DataCategory.TRANSPORTATION,
        geometry_type=GeometryTypeEnum.POINT,
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OPEN_DATA,
        current_version="1.0",
        feature_count=1,
        status="PUBLISHED",
        is_published=True,
        dqi_score=0.92,
        last_updated=datetime.now(timezone.utc).isoformat(),
        attribution_text="Test Attribution",
        license="ODbL 1.0",
    )
    temp_storage.upsert_dataset(ds)

    # 2. Simulate Backend Server Shutdown and Restart by creating new StorageManager on same file
    restarted_storage = StorageManager(db_path=temp_storage.db_path)
    recovered_ds = restarted_storage.get_dataset("DS_PERSIST_01")

    assert recovered_ds is not None
    assert recovered_ds.name == "Persistence Test Dataset"
    assert recovered_ds.feature_count == 1
    assert recovered_ds.dqi_score == 0.92
    restarted_storage.close()
