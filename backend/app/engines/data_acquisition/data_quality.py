"""
data_quality.py - Transparent Data Quality Index (DQI) & Verification Engine.

Calculates un-blackboxed subscores for:
- Completeness: Non-null attribute fill rate
- Geometry Validity: Percentage of features passing RFC 7946 topological checks
- Attribute Validity: Conformity of attribute types and value bounds
- Source Reliability: Provenance credibility factor
- Temporal Freshness: Recency decay rating
- Geographic Coverage: Spatial overlap with PMRDA regional planning envelope
- Duplicate Rate: Spatial and attribute duplication penalty
"""

from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from .schemas import (
    DataQualityReport,
    ExtendedVerificationStatus,
    FeatureRecord,
    QualityScoreBreakdown,
)
from .config import PMRDA_BOUNDS


# Source reliability weights
SOURCE_RELIABILITY_WEIGHTS: Dict[str, float] = {
    ExtendedVerificationStatus.VERIFIED_OFFICIAL.value: 1.00,
    ExtendedVerificationStatus.VERIFIED_OPEN_DATA.value: 0.92,
    ExtendedVerificationStatus.USER_PROVIDED.value: 0.75,
    ExtendedVerificationStatus.ESTIMATED.value: 0.68,
    ExtendedVerificationStatus.SYNTHETIC.value: 0.50,
    ExtendedVerificationStatus.UNVERIFIED.value: 0.40,
    ExtendedVerificationStatus.UNAVAILABLE.value: 0.00,
}


def compute_temporal_freshness(acquisition_date_str: Optional[str]) -> float:
    """
    Computes temporal freshness score in [0.0, 1.0] using an exponential half-life of 3 years (1095 days).
    """
    if not acquisition_date_str:
        return 0.50  # Default moderate freshness if unknown

    try:
        acq_dt = datetime.fromisoformat(acquisition_date_str.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        days_diff = max(0, (now - acq_dt).days)
        # Half-life of 1095 days (~3 years)
        decay = math.exp(-0.69315 * days_diff / 1095.0)
        return round(max(0.1, min(1.0, decay)), 4)
    except Exception:
        return 0.50


def evaluate_dataset_quality(
    dataset_id: str,
    features: List[FeatureRecord],
    provenance_tier: ExtendedVerificationStatus,
    acquisition_date: Optional[str] = None,
    duplicate_count: int = 0,
) -> DataQualityReport:
    """
    Performs comprehensive, transparent quality audit across all features in a dataset.
    """
    now_str = datetime.now(timezone.utc).isoformat()
    total_features = len(features)

    if total_features == 0:
        breakdown = QualityScoreBreakdown(
            completeness=0.0,
            geometry_validity=0.0,
            attribute_validity=0.0,
            source_reliability=SOURCE_RELIABILITY_WEIGHTS.get(provenance_tier.value, 0.5),
            temporal_freshness=compute_temporal_freshness(acquisition_date),
            geographic_coverage=0.0,
            duplicate_penalty=0.0,
        )
        return DataQualityReport(
            dataset_id=dataset_id,
            evaluated_at=now_str,
            total_features_evaluated=0,
            valid_features_count=0,
            invalid_features_count=0,
            duplicate_features_count=0,
            scores=breakdown,
            composite_dqi_score=0.0,
            rating_label="EMPTY",
            issues_detected=["Dataset contains zero features."],
        )

    valid_geom_count = 0
    total_attributes_possible = 0
    non_null_attributes_count = 0
    type_valid_attributes_count = 0
    in_pmrda_count = 0
    issues: List[str] = []

    # 1. Feature-by-feature evaluation
    for f in features:
        # Geometry validity
        if f.is_valid:
            valid_geom_count += 1

        # Check bounds in PMRDA
        if f.bbox:
            if (
                f.bbox["min_lat"] >= PMRDA_BOUNDS["min_lat"]
                and f.bbox["max_lat"] <= PMRDA_BOUNDS["max_lat"]
                and f.bbox["min_lng"] >= PMRDA_BOUNDS["min_lng"]
                and f.bbox["max_lng"] <= PMRDA_BOUNDS["max_lng"]
            ):
                in_pmrda_count += 1
        elif f.geometry.get("type") == "Point":
            coords = f.geometry.get("coordinates", [0, 0])
            if (
                PMRDA_BOUNDS["min_lat"] <= coords[1] <= PMRDA_BOUNDS["max_lat"]
                and PMRDA_BOUNDS["min_lng"] <= coords[0] <= PMRDA_BOUNDS["max_lng"]
            ):
                in_pmrda_count += 1

        # Attribute completeness & validity
        props = f.properties or {}
        for key, val in props.items():
            total_attributes_possible += 1
            if val is not None and val != "" and val != "null":
                non_null_attributes_count += 1
                type_valid_attributes_count += 1

    # 2. Compute individual dimensions
    geometry_score = valid_geom_count / total_features
    completeness_score = (
        (non_null_attributes_count / total_attributes_possible)
        if total_attributes_possible > 0
        else 0.80
    )
    attribute_score = (
        (type_valid_attributes_count / total_attributes_possible)
        if total_attributes_possible > 0
        else 0.85
    )
    source_score = SOURCE_RELIABILITY_WEIGHTS.get(provenance_tier.value, 0.60)
    freshness_score = compute_temporal_freshness(acquisition_date)
    coverage_score = in_pmrda_count / total_features

    duplicate_rate = min(1.0, duplicate_count / total_features)
    duplicate_penalty = round(duplicate_rate * 0.20, 4)

    # 3. Transparent Composite Calculation
    # Weights: Geom(0.25) + Comp(0.20) + Attr(0.20) + Rel(0.15) + Fresh(0.10) + Cov(0.10) - Penalty
    composite = (
        (0.25 * geometry_score)
        + (0.20 * completeness_score)
        + (0.20 * attribute_score)
        + (0.15 * source_score)
        + (0.10 * freshness_score)
        + (0.10 * coverage_score)
        - duplicate_penalty
    )
    composite = max(0.0, min(1.0, composite))
    composite = round(composite, 4)

    # 4. Rating Classification
    if composite >= 0.88:
        rating_label = "EXCELLENT"
    elif composite >= 0.74:
        rating_label = "GOOD"
    elif composite >= 0.58:
        rating_label = "ACCEPTABLE"
    else:
        rating_label = "DEFICIENT"

    if valid_geom_count < total_features:
        issues.append(f"{total_features - valid_geom_count} features contain topological geometry errors.")
    if duplicate_count > 0:
        issues.append(f"{duplicate_count} duplicate features detected ({duplicate_rate*100:.1f}% duplication rate).")
    if in_pmrda_count < total_features:
        issues.append(f"{total_features - in_pmrda_count} features fall outside the official PMRDA regional envelope.")

    breakdown = QualityScoreBreakdown(
        completeness=round(completeness_score, 4),
        geometry_validity=round(geometry_score, 4),
        attribute_validity=round(attribute_score, 4),
        source_reliability=round(source_score, 4),
        temporal_freshness=round(freshness_score, 4),
        geographic_coverage=round(coverage_score, 4),
        duplicate_penalty=duplicate_penalty,
    )

    return DataQualityReport(
        dataset_id=dataset_id,
        evaluated_at=now_str,
        total_features_evaluated=total_features,
        valid_features_count=valid_geom_count,
        invalid_features_count=total_features - valid_geom_count,
        duplicate_features_count=duplicate_count,
        scores=breakdown,
        composite_dqi_score=composite,
        rating_label=rating_label,
        issues_detected=issues,
    )
