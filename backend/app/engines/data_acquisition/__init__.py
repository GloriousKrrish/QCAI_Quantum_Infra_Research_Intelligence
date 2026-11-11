"""
Phase 05.9 Real-World Data Acquisition, Enrichment & Persistence Package.
"""

from .config import SQLITE_DB_PATH, PMRDA_BOUNDS
from .schemas import (
    AcquisitionRecord,
    AcquisitionStatus,
    AttributeProvenance,
    CoverageSummary,
    DataCategory,
    DataQualityReport,
    DatasetRecord,
    DatasetUploadRequest,
    DatasetURLImportRequest,
    DatasetVersionRecord,
    ExtendedVerificationStatus,
    FeatureRecord,
    GeometryTypeEnum,
    QualityScoreBreakdown,
    SourceCreateRequest,
    SourceRecord,
)
from .storage_manager import StorageManager, get_storage_manager
from .source_registry import SourceRegistry, CANONICAL_PUNE_SOURCES
from .format_adapters import FormatAdapters
from .coordinate_validator import validate_single_coordinate, normalize_crs_urn
from .geometry_validator import validate_geometry
from .data_quality import evaluate_dataset_quality
from .provenance_manager import ProvenanceManager
from .deduplication import deduplicate_features
from .version_manager import VersionManager
from .source_connectors import is_safe_remote_url, fetch_remote_dataset_stream
from .refresh_scheduler import RefreshScheduler
from .acquisition_orchestrator import AcquisitionOrchestrator, get_acquisition_orchestrator

__all__ = [
    "SQLITE_DB_PATH",
    "PMRDA_BOUNDS",
    "AcquisitionRecord",
    "AcquisitionStatus",
    "AttributeProvenance",
    "CoverageSummary",
    "DataCategory",
    "DataQualityReport",
    "DatasetRecord",
    "DatasetUploadRequest",
    "DatasetURLImportRequest",
    "DatasetVersionRecord",
    "ExtendedVerificationStatus",
    "FeatureRecord",
    "GeometryTypeEnum",
    "QualityScoreBreakdown",
    "SourceCreateRequest",
    "SourceRecord",
    "StorageManager",
    "get_storage_manager",
    "SourceRegistry",
    "CANONICAL_PUNE_SOURCES",
    "FormatAdapters",
    "validate_single_coordinate",
    "normalize_crs_urn",
    "validate_geometry",
    "evaluate_dataset_quality",
    "ProvenanceManager",
    "deduplicate_features",
    "VersionManager",
    "is_safe_remote_url",
    "fetch_remote_dataset_stream",
    "RefreshScheduler",
    "AcquisitionOrchestrator",
    "get_acquisition_orchestrator",
]
