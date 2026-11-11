"""
Phase 07.1 — Development Intelligence Data Provenance & Trust Framework.
Enforces rigorous validation tagging, cryptographic SHA-256 lineage tracking,
and transparent distinction between statutory approvals and engineering models.
"""

from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .schemas import RegulatoryConfidence

logger = logging.getLogger(__name__)


class DevelopmentProvenanceTracker:
    """
    Manages data provenance audit records, input snapshot hashing,
    and missing data deficiency detection for development intelligence.
    """

    @staticmethod
    def compute_hash(payload: Any) -> str:
        """Compute SHA-256 hash over deterministic JSON serialization."""
        try:
            if hasattr(payload, "model_dump"):
                raw = payload.model_dump(mode="json")
            elif isinstance(payload, dict):
                raw = payload
            else:
                raw = str(payload)

            serialized = json.dumps(raw, sort_keys=True, default=str)
            return "sha256:" + hashlib.sha256(serialized.encode("utf-8")).hexdigest()
        except Exception as e:
            logger.warning("Failed to serialize payload for hash: %s", e)
            fallback = f"hash_fallback_{datetime.now(timezone.utc).timestamp()}"
            return "sha256:" + hashlib.sha256(fallback.encode("utf-8")).hexdigest()

    @staticmethod
    def audit_input_completeness(
        road_width_m: Optional[float],
        plot_area_sqm: Optional[float],
        soil_sbc_kn_m2: Optional[float],
        has_geotechnical_survey: bool = False,
        has_sanctioned_demarcation: bool = False,
    ) -> Dict[str, Any]:
        """
        Audit inputs to detect unverified parameters and missing cadastral data.
        """
        missing_items: List[str] = []
        assumptions: List[str] = []
        overall_confidence = RegulatoryConfidence.VERIFIED_OFFICIAL

        if road_width_m is None or road_width_m <= 0:
            missing_items.append("Abutting road width unverified; municipal road certificate required.")
            assumptions.append("Applied conservative baseline road width of 9.0m for FSI calculation.")
            overall_confidence = RegulatoryConfidence.ESTIMATED_STATUTORY_RULE

        if plot_area_sqm is None or plot_area_sqm <= 0:
            missing_items.append("Surveyed parcel area missing.")
            overall_confidence = RegulatoryConfidence.UNVERIFIED_PENDING_SURVEY

        if not has_geotechnical_survey or soil_sbc_kn_m2 is None:
            missing_items.append("No site-specific geotechnical borehole investigation provided.")
            assumptions.append("Assumed standard soil bearing capacity (SBC 180-220 kN/m²); foundation depth unknown.")

        if not has_sanctioned_demarcation:
            missing_items.append("Cadastral boundary demarcation pending from District Inspector of Land Records (DILR).")

        completeness_pct = round(
            (5 - len(missing_items)) / 5.0 * 100.0, 1
        )

        return {
            "completeness_percentage": max(0.0, completeness_pct),
            "missing_deficiencies": missing_items,
            "applied_assumptions": assumptions,
            "overall_confidence": overall_confidence.value,
            "audited_at": datetime.now(timezone.utc).isoformat(),
        }

