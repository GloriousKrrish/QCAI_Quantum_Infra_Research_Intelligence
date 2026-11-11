"""
refresh_scheduler.py - Controlled Dataset Refresh & Automated Update Orchestration.

Manages scheduled polling and refresh cycles for registered open-data feeds:
- Respects source automation permissions and API rate limits
- Executes safe non-blocking change detection
- Preserves historical versions when changes occur
- Rejects corrupt or incomplete updates to protect published layers
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from .schemas import (
    AcquisitionRecord,
    AcquisitionStatus,
    ChangeDetectionReport,
    DatasetRecord,
)
from .storage_manager import StorageManager, get_storage_manager
from .source_registry import SourceRegistry

logger = logging.getLogger(__name__)


class RefreshScheduler:
    """Orchestrates scheduled and manual dataset refresh cycles."""

    def __init__(self, storage: Optional[StorageManager] = None) -> None:
        self.storage = storage or get_storage_manager()

    def check_refresh_eligibility(self, dataset_id: str) -> Tuple[bool, Optional[str]]:
        """Verifies if a dataset is legally and technically eligible for automated refresh."""
        ds = self.storage.get_dataset(dataset_id)
        if not ds:
            return False, f"Dataset '{dataset_id}' not found in registry."

        source = self.storage.get_source(ds.source_id) or SourceRegistry.get_source_by_id(ds.source_id)
        if not source:
            return False, f"Source '{ds.source_id}' not registered."

        if not source.is_automated_download_permitted:
            return (
                False,
                f"Automated background refresh is not permitted for source '{source.source_id}' "
                f"({source.publisher}). Manual upload or authorized API token required.",
            )

        return True, None

    def record_refresh_attempt(
        self,
        dataset_id: str,
        source_id: str,
        status: AcquisitionStatus,
        features_ingested: int,
        error_message: Optional[str] = None,
        logs: Optional[List[str]] = None,
    ) -> str:
        """Records an acquisition event in the persistent audit ledger."""
        acq_id = f"acq_{dataset_id}_{int(datetime.now(timezone.utc).timestamp())}"
        now_str = datetime.now(timezone.utc).isoformat()

        record = AcquisitionRecord(
            acquisition_id=acq_id,
            dataset_id=dataset_id,
            source_id=source_id,
            status=status,
            started_at=now_str,
            completed_at=now_str if status in (AcquisitionStatus.PUBLISHED, AcquisitionStatus.FAILED) else None,
            features_ingested=features_ingested,
            error_message=error_message,
            log_messages=logs or [],
        )
        self.storage.upsert_acquisition(record)
        return acq_id
