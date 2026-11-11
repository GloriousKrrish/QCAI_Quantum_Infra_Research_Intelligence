"""
schemas.py - Pydantic v2 schemas for Phase 05.9 Data Acquisition, Quality, Provenance, and Persistence.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ExtendedVerificationStatus(str, Enum):
    """Extended provenance tiers supporting Phase 05.9 requirements."""
    VERIFIED_OFFICIAL = "VERIFIED_OFFICIAL"
    VERIFIED_OPEN_DATA = "VERIFIED_OPEN_DATA"
    USER_PROVIDED = "USER_PROVIDED"
    ESTIMATED = "ESTIMATED"
    SYNTHETIC = "SYNTHETIC"
    UNVERIFIED = "UNVERIFIED"
    UNAVAILABLE = "UNAVAILABLE"


class DataCategory(str, Enum):
    """Broad geospatial domain categories."""
    ADMINISTRATIVE = "ADMINISTRATIVE"
    TRANSPORTATION = "TRANSPORTATION"
    ENVIRONMENTAL = "ENVIRONMENTAL"
    ECONOMIC_INDUSTRIAL = "ECONOMIC_INDUSTRIAL"
    BUILDINGS_LAND = "BUILDINGS_LAND"
    UTILITIES = "UTILITIES"
    SYNTHETIC_BENCHMARK = "SYNTHETIC_BENCHMARK"


class GeometryTypeEnum(str, Enum):
    """Standard spatial geometry types."""
    POINT = "Point"
    LINESTRING = "LineString"
    POLYGON = "Polygon"
    MULTIPOLYGON = "MultiPolygon"
    MULTILINESTRING = "MultiLineString"
    MULTIPOINT = "MultiPoint"
    GEOMETRYCOLLECTION = "GeometryCollection"
    UNKNOWN = "Unknown"


class AcquisitionStatus(str, Enum):
    """Lifecycle status of a data acquisition event."""
    PENDING = "PENDING"
    DOWNLOADING = "DOWNLOADING"
    VALIDATING = "VALIDATING"
    PUBLISHED = "PUBLISHED"
    FAILED = "FAILED"
    ARCHIVED = "ARCHIVED"


# ── Attribute-Level Provenance ──────────────────────────────────────────

class AttributeProvenance(BaseModel):
    """Traceable provenance attached to a specific attribute."""
    model_config = ConfigDict(from_attributes=True)

    attribute_name: str
    value: Any
    source_dataset_id: str
    acquisition_date: str
    measurement_unit: Optional[str] = None
    calculation_method: Optional[str] = None  # e.g., "HAVERSINE_STRAIGHT_LINE", "NETWORK_ROUTING", "SURVEYOR_MEASURED"
    is_modeled: bool = False
    confidence_score: float = Field(default=1.0, ge=0.0, le=1.0)
    notes: Optional[str] = None


# ── Source Registry Schemas ─────────────────────────────────────────────

class SourceRecord(BaseModel):
    """Registered geographic data source metadata."""
    model_config = ConfigDict(from_attributes=True)

    source_id: str = Field(..., description="Unique source code, e.g. 'SRC_OSM_PUNE'")
    publisher: str = Field(..., description="Publishing body or organization")
    dataset_title: str = Field(..., description="Official title of the dataset or feed")
    official_source_url: str = Field(..., description="Canonical URL or API documentation endpoint")
    data_category: DataCategory = Field(default=DataCategory.ADMINISTRATIVE)
    coverage_area: str = Field(default="Pune Metropolitan Region (PMRDA)")
    geometry_type: GeometryTypeEnum = Field(default=GeometryTypeEnum.POLYGON)
    native_crs: str = Field(default="EPSG:4326")
    license: str = Field(..., description="Applicable license (e.g. ODbL 1.0, Govt Open Data)")
    usage_restrictions: Optional[str] = None
    provenance_tier: ExtendedVerificationStatus = Field(default=ExtendedVerificationStatus.VERIFIED_OPEN_DATA)
    is_automated_download_permitted: bool = False
    rate_limit_per_minute: int = 30
    last_checked: Optional[str] = None
    created_at: Optional[str] = None


class SourceCreateRequest(BaseModel):
    source_id: str
    publisher: str
    dataset_title: str
    official_source_url: str
    data_category: DataCategory
    coverage_area: str = "Pune Metropolitan Region"
    geometry_type: GeometryTypeEnum = GeometryTypeEnum.POLYGON
    native_crs: str = "EPSG:4326"
    license: str
    usage_restrictions: Optional[str] = None
    provenance_tier: ExtendedVerificationStatus = ExtendedVerificationStatus.UNVERIFIED
    is_automated_download_permitted: bool = False


# ── Quality Scoring Schemas ─────────────────────────────────────────────

class QualityScoreBreakdown(BaseModel):
    """Subscores determining the transparent Data Quality Index (DQI)."""
    completeness: float = Field(..., ge=0.0, le=1.0, description="Attribute fill-rate")
    geometry_validity: float = Field(..., ge=0.0, le=1.0, description="Topological validity rate")
    attribute_validity: float = Field(..., ge=0.0, le=1.0, description="Schema and type conformity")
    source_reliability: float = Field(..., ge=0.0, le=1.0, description="Weight based on provenance tier")
    temporal_freshness: float = Field(..., ge=0.0, le=1.0, description="Recency score")
    geographic_coverage: float = Field(..., ge=0.0, le=1.0, description="PMRDA envelope intersection")
    duplicate_penalty: float = Field(default=0.0, ge=0.0, le=1.0, description="Deduction for duplicate features")


class DataQualityReport(BaseModel):
    """Transparent, un-blackboxed Data Quality Index (DQI) evaluation."""
    model_config = ConfigDict(from_attributes=True)

    dataset_id: str
    evaluated_at: str
    total_features_evaluated: int
    valid_features_count: int
    invalid_features_count: int
    duplicate_features_count: int
    scores: QualityScoreBreakdown
    composite_dqi_score: float = Field(..., ge=0.0, le=1.0)
    rating_label: str  # e.g., "EXCELLENT", "GOOD", "ACCEPTABLE", "DEFICIENT"
    issues_detected: List[str] = Field(default_factory=list)
    formula_explanation: str = Field(
        default="DQI = 0.25*Geom + 0.20*Comp + 0.20*Attr + 0.15*Rel + 0.10*Fresh + 0.10*Cov - DupPenalty"
    )


# ── Dataset & Version Schemas ───────────────────────────────────────────

class DatasetVersionRecord(BaseModel):
    """Immutable version entry for a dataset."""
    model_config = ConfigDict(from_attributes=True)

    version_id: str
    dataset_id: str
    version_number: str  # e.g. "1.0", "1.1"
    feature_count: int
    file_format: str
    file_size_bytes: int
    sha256_checksum: str
    created_at: str
    change_summary: str


class DatasetRecord(BaseModel):
    """Primary metadata for an imported or managed geographic dataset."""
    model_config = ConfigDict(from_attributes=True)

    dataset_id: str
    source_id: str
    name: str
    description: Optional[str] = None
    data_category: DataCategory
    geometry_type: GeometryTypeEnum
    crs: str = "EPSG:4326"
    provenance_tier: ExtendedVerificationStatus
    current_version: str = "1.0"
    feature_count: int = 0
    bounding_box: Optional[Dict[str, float]] = None
    status: AcquisitionStatus = AcquisitionStatus.PUBLISHED
    is_published: bool = True
    dqi_score: Optional[float] = None
    last_updated: str
    attribution_text: str
    license: str


class FeatureRecord(BaseModel):
    """Spatial feature persisted to the database."""
    model_config = ConfigDict(from_attributes=True)

    feature_id: str
    dataset_id: str
    version_id: str
    feature_name: Optional[str] = None
    feature_type: Optional[str] = None
    geometry: Dict[str, Any]
    properties: Dict[str, Any] = Field(default_factory=dict)
    attribute_provenance: Dict[str, AttributeProvenance] = Field(default_factory=dict)
    bbox: Optional[Dict[str, float]] = None
    provenance_tier: ExtendedVerificationStatus
    is_valid: bool = True


class DatasetUploadRequest(BaseModel):
    dataset_name: str
    source_id: str = "SRC_USER_IMPORT"
    data_category: DataCategory = DataCategory.BUILDINGS_LAND
    provenance_tier: ExtendedVerificationStatus = ExtendedVerificationStatus.USER_PROVIDED
    auto_publish: bool = True
    description: Optional[str] = None


class DatasetURLImportRequest(BaseModel):
    url: str
    dataset_name: str
    source_id: str
    data_category: DataCategory
    provenance_tier: ExtendedVerificationStatus = ExtendedVerificationStatus.VERIFIED_OPEN_DATA
    auto_publish: bool = True
    description: Optional[str] = None


# ── Audit & Change Reports ──────────────────────────────────────────────

class AcquisitionRecord(BaseModel):
    """Log entry documenting a single data acquisition attempt."""
    model_config = ConfigDict(from_attributes=True)

    acquisition_id: str
    dataset_id: Optional[str] = None
    source_id: str
    status: AcquisitionStatus
    started_at: str
    completed_at: Optional[str] = None
    features_ingested: int = 0
    file_format: Optional[str] = None
    error_message: Optional[str] = None
    log_messages: List[str] = Field(default_factory=list)


class ChangeDetectionReport(BaseModel):
    """Report comparing an updated dataset version to its predecessor."""
    dataset_id: str
    from_version: str
    to_version: str
    compared_at: str
    added_features_count: int
    modified_features_count: int
    deleted_features_count: int
    unchanged_features_count: int
    sample_changes: List[Dict[str, Any]] = Field(default_factory=list)


class CoverageSummary(BaseModel):
    """Summary of spatial coverage in the database."""
    total_datasets: int
    total_features: int
    category_counts: Dict[str, int]
    provenance_counts: Dict[str, int]
    pmrda_envelope_coverage_pct: float
    last_database_update: str
