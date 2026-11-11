"""
suitability_pipeline.py - Multi-Criteria Spatial & Infrastructure Suitability Engine.

Phase 05.8 Intelligence Integration Layer:
Evaluates land parcel development suitability across transportation connectivity,
civic infrastructure, social amenities, and statutory planning constraints.
"""

from __future__ import annotations
from typing import Dict, List, Optional, Any

from backend.app.engines.geospatial.suitability_scoring import (
    DEFAULT_SUITABILITY_WEIGHTS,
    compute_factor_score,
    evaluate_geographic_suitability,
)
from backend.app.engines.geospatial.geographic_queries import (
    analyze_location_geospatial,
    check_environmental_and_zoning_constraints,
)
from .config import SuitabilityWeightsConfig
from .schemas import (
    NormalizedParcelData,
    SuitabilityEvaluationResponse,
    SuitabilityFactorScore,
)


class SuitabilityIntelligencePipeline:
    """
    Executes multi-criteria spatial suitability scoring for real estate parcels.
    """

    @classmethod
    def evaluate(
        cls,
        parcel: NormalizedParcelData,
        custom_weights: Optional[SuitabilityWeightsConfig] = None,
    ) -> SuitabilityEvaluationResponse:
        weights_dict = custom_weights.to_dict() if custom_weights else DEFAULT_SUITABILITY_WEIGHTS

        # 1. Query spatial nearest POIs and environmental restrictions
        geo_res = analyze_location_geospatial(parcel.latitude, parcel.longitude)
        env_res = check_environmental_and_zoning_constraints(parcel.latitude, parcel.longitude)

        nearest_poi = geo_res.get("nearest_poi", {})
        distances = nearest_poi.get("distances_km", {})

        # Fallback to parcel raw metadata where available
        raw = parcel.raw_metadata

        # 2. Evaluate factor scores
        factors: List[SuitabilityFactorScore] = []
        raw_weighted_sum = 0.0
        total_active_weight = 0.0

        raw_factor_mappings = {
            "highway_access": raw.get("highway_access_score") or raw.get("road_score"),
            "metro_transit": raw.get("metro_transit_score") or raw.get("transit_score"),
            "commercial_hub": raw.get("commercial_proximity_score") or raw.get("commercial_score"),
            "healthcare": raw.get("healthcare_proximity_score") or raw.get("healthcare_score"),
            "education": raw.get("education_proximity_score") or raw.get("education_score"),
            "industrial_proximity": raw.get("industrial_proximity_score") or raw.get("industrial_score"),
            "railway_connectivity": raw.get("railway_score") or raw.get("railway_proximity_score"),
        }

        for f_name, weight in weights_dict.items():
            dist = distances.get(f_name)
            is_avail = dist is not None or raw_factor_mappings.get(f_name) is not None
            
            if raw_factor_mappings.get(f_name) is not None:
                val = float(raw_factor_mappings[f_name])
                score_1 = (val / 100.0) if val > 1.0 else val
            elif dist is not None:
                score_1 = compute_factor_score(dist, f_name)
            else:
                score_1 = 0.65

            score_100 = round(score_1 * 100.0, 1)

            factors.append(
                SuitabilityFactorScore(
                    factor_name=f_name,
                    weight=weight,
                    distance_km=round(dist, 2) if dist is not None else None,
                    score_0_to_100=score_100,
                    is_available=is_avail,
                    source_tier=parcel.source_tier,
                )
            )
            raw_weighted_sum += (score_100 * weight)
            total_active_weight += weight

        base_suitability = raw_weighted_sum / max(1.0, total_active_weight)

        # 3. Apply environmental & defence penalties
        flood_penalty = 15.0 if env_res.get("flood_hazard", {}).get("in_flood_zone") else 0.0
        slope_penalty = 10.0 if env_res.get("slope_hazard", {}).get("is_steep_slope") else 0.0
        defence_penalty = 25.0 if env_res.get("defence_restriction", {}).get("restricted") else 0.0

        total_env_penalty = flood_penalty + slope_penalty
        final_score = max(0.0, min(100.0, base_suitability - total_env_penalty - defence_penalty))

        # 4. Grade Assignment
        if final_score >= 85.0:
            grade = "A+"
        elif final_score >= 75.0:
            grade = "A"
        elif final_score >= 60.0:
            grade = "B"
        else:
            grade = "C"

        # 5. Confidence Score (function of data completeness and penalty severity)
        confidence = round(parcel.data_completeness_pct * 0.8 + (100.0 - total_env_penalty) * 0.2, 1)

        summary = (
            f"Parcel '{parcel.name}' Suitability evaluation: composite score {final_score:.1f}/100 (Grade: {grade}). "
            f"Road & highway access evaluated at {factors[0].score_0_to_100:.0f}/100. "
            f"Environmental penalty deduction: {total_env_penalty:.0f} pts. "
            f"Confidence indicator: {confidence:.1f}% based on {parcel.data_completeness_pct:.0f}% input completeness."
        )

        return SuitabilityEvaluationResponse(
            parcel_id=parcel.parcel_id,
            composite_suitability_score=round(final_score, 1),
            grade=grade,
            factors=factors,
            environmental_penalty_applied=round(total_env_penalty, 1),
            defence_restriction_penalty_applied=round(defence_penalty, 1),
            data_completeness_pct=parcel.data_completeness_pct,
            confidence_score=confidence,
            scientific_summary=summary,
        )
