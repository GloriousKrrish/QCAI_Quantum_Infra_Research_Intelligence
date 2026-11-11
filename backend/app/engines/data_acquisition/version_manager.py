"""
version_manager.py - Dataset Versioning & Change Detection Engine.

Manages immutable dataset version lifecycles:
- Version numbering (v1.0, v1.1, etc.)
- SHA-256 checksum calculation for content integrity
- Change detection between versions (added, modified, deleted, unchanged features)
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Set, Tuple

from .schemas import (
    ChangeDetectionReport,
    DatasetVersionRecord,
    FeatureRecord,
)
from .storage_manager import StorageManager


class VersionManager:
    """Handles dataset version incrementing, checksumming, and delta comparisons."""

    @staticmethod
    def calculate_checksum(data_bytes: bytes) -> str:
        """Computes SHA-256 hexadecimal hash of raw dataset bytes."""
        return hashlib.sha256(data_bytes).hexdigest()

    @staticmethod
    def next_version_number(current_version: str) -> str:
        """Computes next minor version string, e.g. '1.0' -> '1.1'."""
        try:
            parts = current_version.split(".")
            major = int(parts[0])
            minor = int(parts[1]) if len(parts) > 1 else 0
            return f"{major}.{minor + 1}"
        except Exception:
            return "1.1"

    @staticmethod
    def create_version_record(
        dataset_id: str,
        version_number: str,
        features: List[FeatureRecord],
        file_format: str,
        file_size_bytes: int,
        raw_bytes: bytes,
        change_summary: str = "Initial dataset release",
    ) -> DatasetVersionRecord:
        """Constructs an immutable DatasetVersionRecord."""
        checksum = VersionManager.calculate_checksum(raw_bytes)
        now_str = datetime.now(timezone.utc).isoformat()
        version_id = f"ver_{dataset_id}_{version_number.replace('.', '_')}"

        return DatasetVersionRecord(
            version_id=version_id,
            dataset_id=dataset_id,
            version_number=version_number,
            feature_count=len(features),
            file_format=file_format,
            file_size_bytes=file_size_bytes,
            sha256_checksum=checksum,
            created_at=now_str,
            change_summary=change_summary,
        )

    @staticmethod
    def compare_feature_sets(
        dataset_id: str,
        from_version: str,
        to_version: str,
        old_features: List[FeatureRecord],
        new_features: List[FeatureRecord],
    ) -> ChangeDetectionReport:
        """
        Analyzes geometric and attribute differences between two versions of a dataset.
        """
        old_map: Dict[str, FeatureRecord] = {f.feature_id: f for f in old_features}
        new_map: Dict[str, FeatureRecord] = {f.feature_id: f for f in new_features}

        added = []
        modified = []
        unchanged = []
        deleted = []

        for fid, n_feat in new_map.items():
            if fid not in old_map:
                added.append({"feature_id": fid, "type": "ADDED", "name": n_feat.feature_name})
            else:
                o_feat = old_map[fid]
                if n_feat.geometry != o_feat.geometry or n_feat.properties != o_feat.properties:
                    modified.append({
                        "feature_id": fid,
                        "type": "MODIFIED",
                        "geometry_changed": n_feat.geometry != o_feat.geometry,
                        "properties_changed": n_feat.properties != o_feat.properties,
                    })
                else:
                    unchanged.append(fid)

        for fid, o_feat in old_map.items():
            if fid not in new_map:
                deleted.append({"feature_id": fid, "type": "DELETED", "name": o_feat.feature_name})

        sample_changes = (added[:5] + modified[:5] + deleted[:5])

        return ChangeDetectionReport(
            dataset_id=dataset_id,
            from_version=from_version,
            to_version=to_version,
            compared_at=datetime.now(timezone.utc).isoformat(),
            added_features_count=len(added),
            modified_features_count=len(modified),
            deleted_features_count=len(deleted),
            unchanged_features_count=len(unchanged),
            sample_changes=sample_changes,
        )
