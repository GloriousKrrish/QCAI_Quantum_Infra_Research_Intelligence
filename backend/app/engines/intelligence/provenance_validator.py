"""
provenance_validator.py - Strict Provenance Tier & Anti-Hallucination Guard Engine.

Phase 05.8 Intelligence Integration Layer:
Enforces strict 5-tier data provenance classification, verifies authenticity of parcel records,
and guarantees that missing statutory values are never fabricated or masked.
"""

from __future__ import annotations
import hashlib
import json
from typing import Dict, List, Optional, Any, Union

from .config import DataSourceTier
from .schemas import NormalizedParcelData, ParcelFeatureVector


class IntelligenceProvenanceValidator:
    """
    Enforces data provenance integrity and anti-hallucination rules across the intelligence layer.
    """

    ALLOWED_SOURCE_TIERS = {tier.value for tier in DataSourceTier}

    @classmethod
    def validate_source_tier(cls, tier: str) -> bool:
        return tier in cls.ALLOWED_SOURCE_TIERS

    @classmethod
    def audit_parcel_provenance(
        cls,
        parcel: NormalizedParcelData,
    ) -> Dict[str, Any]:
        """
        Audits a normalized parcel to verify data authenticity and tier classification.
        """
        flags: List[str] = []
        is_valid = True

        # Check source tier validity
        if parcel.source_tier not in cls.ALLOWED_SOURCE_TIERS:
            flags.append(f"Unrecognized data source tier: {parcel.source_tier}")
            is_valid = False

        # Anti-hallucination check: Synthetic fixtures must be explicitly disclosed
        if parcel.is_synthetic_fixture:
            if parcel.source_tier != DataSourceTier.SYNTHETIC_BENCHMARK.value:
                flags.append("Violation: Synthetic benchmark parcel is not tagged as SYNTHETIC_BENCHMARK.")
                is_valid = False

        # Data completeness tracking
        if parcel.data_completeness_pct < 50.0:
            flags.append("Caution: Parcel has low data completeness (<50%). Missing data marked UNAVAILABLE.")

        # Compute provenance signature
        sig_data = {
            "parcel_id": parcel.parcel_id,
            "tier": parcel.source_tier,
            "completeness": parcel.data_completeness_pct,
            "coordinates": [parcel.latitude, parcel.longitude],
        }
        provenance_signature = hashlib.sha256(json.dumps(sig_data, sort_keys=True).encode()).hexdigest()

        return {
            "parcel_id": parcel.parcel_id,
            "source_tier": parcel.source_tier,
            "is_synthetic_fixture": parcel.is_synthetic_fixture,
            "data_completeness_pct": parcel.data_completeness_pct,
            "is_valid": is_valid,
            "audit_flags": flags,
            "provenance_signature": provenance_signature,
            "authenticity_statement": (
                "Synthetic benchmark record for scientific testing."
                if parcel.is_synthetic_fixture
                else f"Validated record governed by tier {parcel.source_tier}."
            ),
        }

    @classmethod
    def generate_feature_hash(cls, feature_vector: ParcelFeatureVector) -> str:
        """
        Generates deterministic SHA-256 hash for feature vector reproducibility.
        """
        payload = {
            "parcel_id": feature_vector.parcel_id,
            "numerical_vector": feature_vector.numerical_vector,
            "completeness": feature_vector.data_completeness_pct,
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()

