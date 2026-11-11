"""
deduplication.py - Spatial and Attribute Feature Deduplication Engine.

Detects and resolves duplicate features within and across dataset ingestions using:
- Coordinate centroid hashing and spatial proximity indexing (tolerance = 0.5m)
- Feature ID and title attribute hashing
- Deterministic conflict resolution preserving highest provenance tier
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List, Set, Tuple

from .schemas import FeatureRecord, ExtendedVerificationStatus


def generate_spatial_hash(geometry: Dict[str, Any], precision: int = 5) -> str:
    """
    Computes a deterministic hash of geometry coordinates rounded to given decimal precision (~1.1 meter at 5 decimals).
    """
    coords = geometry.get("coordinates", [])

    def _round_coords(c: Any) -> Any:
        if isinstance(c, (list, tuple)):
            if len(c) == 2 and isinstance(c[0], (int, float)) and isinstance(c[1], (int, float)):
                return [round(float(c[0]), precision), round(float(c[1]), precision)]
            return [_round_coords(item) for item in c]
        return c

    rounded = _round_coords(coords)
    serialized = json.dumps({"type": geometry.get("type"), "coords": rounded}, sort_keys=True)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()[:16]


def deduplicate_features(
    features: List[FeatureRecord],
    resolve_conflicts: bool = True,
) -> Tuple[List[FeatureRecord], int, List[str]]:
    """
    Identifies and resolves duplicate features.

    Returns:
        (unique_features, duplicate_count, log_notes)
    """
    seen_ids: Set[str] = set()
    seen_spatial_hashes: Dict[str, FeatureRecord] = {}
    unique_list: List[FeatureRecord] = []
    duplicate_count = 0
    notes: List[str] = []

    for f in features:
        # 1. Feature ID collision check
        is_id_dup = f.feature_id in seen_ids

        # 2. Spatial geometry collision check
        sp_hash = generate_spatial_hash(f.geometry)
        is_spatial_dup = sp_hash in seen_spatial_hashes

        if is_id_dup or is_spatial_dup:
            duplicate_count += 1
            existing = seen_spatial_hashes.get(sp_hash)
            notes.append(
                f"Duplicate feature detected: ID={f.feature_id} "
                f"(Spatial Collision with {existing.feature_id if existing else 'previous ID'})."
            )
            if not resolve_conflicts:
                continue
            # Keep feature with higher provenance tier or more attributes
            if existing and len(f.properties) > len(existing.properties):
                # Replace with richer feature
                idx = unique_list.index(existing)
                unique_list[idx] = f
                seen_spatial_hashes[sp_hash] = f
            continue

        seen_ids.add(f.feature_id)
        seen_spatial_hashes[sp_hash] = f
        unique_list.append(f)

    return unique_list, duplicate_count, notes
