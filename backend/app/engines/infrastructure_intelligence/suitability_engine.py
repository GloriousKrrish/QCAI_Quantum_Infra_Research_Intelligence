"""
Phase 06 — Infrastructure Multi-Criteria Suitability Engine.
Evaluates development potential across 8 distinct land-use archetypes
(Residential, Commercial, Industrial, Warehousing, IT Park, Data Center, Mixed-Use, Infrastructure).
Supports configurable MCDA weight profiles, sensitivity analysis, and explicit evidence drivers.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.infrastructure_intelligence.config import (
    SUITABILITY_WEIGHT_PROFILES,
)
from backend.app.engines.infrastructure_intelligence.schemas import (
    DevelopmentUseCase,
    EnvironmentalAnalysis,
    IndustrialLogisticsAnalysis,
    NetworkResilienceAnalysis,
    RoadConnectivityAnalysis,
    SuitabilityScoreBreakdown,
    SuitabilityTier,
    UtilitiesProximityAnalysis,
)


class InfrastructureSuitabilityEngine:
    """
    Computes evidence-grounded multi-criteria suitability scores and sensitivity matrices.
    """

    def evaluate_suitability(
        self,
        use_case: DevelopmentUseCase,
        transport: RoadConnectivityAnalysis,
        logistics: IndustrialLogisticsAnalysis,
        utilities: UtilitiesProximityAnalysis,
        environmental: EnvironmentalAnalysis,
        resilience: NetworkResilienceAnalysis,
        custom_weights: Optional[Dict[str, float]] = None,
    ) -> SuitabilityScoreBreakdown:
        # 1. Normalized Factor Scores [0.0 - 100.0]
        # Transport Score
        f_transport = max(
            10.0,
            100.0 - (transport.nearest_highway_distance_km * 4.0) - (transport.circuity_factor - 1.0) * 35.0
        )
        # Metro Transit Score
        f_metro = max(10.0, 100.0 - (transport.nearest_metro_distance_km * 12.0))
        # Utilities Score
        f_utilities = utilities.utility_accessibility_score
        # Industrial / Logistics Score
        f_industrial = logistics.industrial_accessibility_score
        f_logistics = logistics.logistics_connectivity_score
        # Environmental Clearances (100 = unconstrained)
        f_environmental = environmental.environmental_constraint_score
        # Resilience Score
        f_resilience = resilience.resilience_score

        # Factor pool
        factors: Dict[str, float] = {
            "transportation": round(f_transport, 1),
            "metro_transit": round(f_metro, 1),
            "utilities": round(f_utilities, 1),
            "industrial_cluster": round(f_industrial, 1),
            "highway_freight": round(f_logistics, 1),
            "environmental": round(f_environmental, 1),
            "network_resilience": round(f_resilience, 1),
            "power_water_utilities": round(f_utilities, 1),
            "expressway_interchange": round(max(10.0, 100.0 - transport.nearest_expressway_distance_km * 3.5), 1),
            "circuity_and_access": round(max(10.0, 100.0 - (transport.circuity_factor - 1.0) * 80.0), 1),
            "power_telecom_reliability": round(utilities.utility_accessibility_score * 0.9, 1),
            "commercial_amenities": round(f_metro * 0.5 + f_transport * 0.5, 1),
            "civic_amenities": round(f_metro * 0.6 + f_utilities * 0.4, 1),
            "substation_dual_feed": round(max(10.0, 100.0 - (utilities.nearest_substation_distance_m / 40.0)), 1),
            "flood_free_elevation": round(100.0 if not environmental.in_blue_flood_zone and not environmental.in_red_flood_zone else 20.0, 1),
            "fiber_telecom_access": round(f_transport * 0.8 + 20.0, 1),
            "environmental_clearance": round(f_environmental, 1),
            "arterial_road_access": round(f_transport, 1),
            "network_centrality": round(resilience.resilience_score, 1),
            "arterial_connectivity": round(f_transport, 1),
            "land_buffer_separation": round(f_environmental, 1),
        }

        # 2. Retrieve Weight Profile
        default_profile = SUITABILITY_WEIGHT_PROFILES.get(
            use_case.value, SUITABILITY_WEIGHT_PROFILES["COMMERCIAL"]
        )
        weights = custom_weights if custom_weights else default_profile

        # Normalize weights to sum to 1.0
        total_w = sum(weights.values())
        norm_weights = {k: v / total_w for k, v in weights.items()}

        # 3. Calculate Weighted Composite Suitability Score
        composite_score = 0.0
        applied_factor_scores: Dict[str, float] = {}
        for dim, w in norm_weights.items():
            val = factors.get(dim, 50.0)
            applied_factor_scores[dim] = val
            composite_score += val * w

        # Hard constraint deductions (e.g. Blue Flood Line or BDP)
        if environmental.in_blue_flood_zone:
            composite_score = min(composite_score, 25.0)
        elif environmental.is_bdp_or_hill_zone:
            composite_score = min(composite_score, 20.0)

        composite_score = round(max(5.0, min(100.0, composite_score)), 1)

        # 4. Classify Tier
        if composite_score >= 80.0:
            tier = SuitabilityTier.HIGHLY_SUITABLE
        elif composite_score >= 65.0:
            tier = SuitabilityTier.SUITABLE
        elif composite_score >= 50.0:
            tier = SuitabilityTier.CONDITIONALLY_SUITABLE
        else:
            tier = SuitabilityTier.UNSUITABLE

        # 5. Positive and Negative Drivers
        pos_drivers: List[str] = []
        neg_drivers: List[str] = []
        missing_alarms: List[str] = []

        if transport.nearest_highway_distance_km <= 3.0:
            pos_drivers.append(f"Direct highway proximity ({transport.nearest_highway_distance_km:.1f} km to {transport.nearest_highway_name}).")
        else:
            neg_drivers.append(f"Distant highway connection ({transport.nearest_highway_distance_km:.1f} km).")

        if transport.nearest_metro_distance_km <= 2.0:
            pos_drivers.append(f"High transit accessibility ({transport.nearest_metro_distance_km:.1f} km to {transport.nearest_metro_station_name}).")

        if utilities.nearest_substation_distance_m <= 1500.0:
            pos_drivers.append(f"Substation within immediate feeder radius ({utilities.nearest_substation_distance_m:.0f}m).")
        else:
            neg_drivers.append(f"Extended substation distance ({utilities.nearest_substation_distance_m / 1000.0:.1f} km) increases electrification Capex.")

        if environmental.in_blue_flood_zone:
            neg_drivers.append("FATAL DEFECT: Prohibited zone inside 25-Year Blue Flood Line.")
        if environmental.is_bdp_or_hill_zone:
            neg_drivers.append("FATAL DEFECT: Bio-Diversity Park reservation (UDCPR Zero FSI).")

        # Missing data alarms
        missing_alarms.append(
            "MSEDCL electrical feeder capacity headroom status is UNAVAILABLE from statutory open data."
        )
        missing_alarms.append(
            "Municipal bulk water supply pipeline flow rate requires on-ground TILR / PMC site verification."
        )

        return SuitabilityScoreBreakdown(
            development_use_case=use_case,
            composite_suitability_score=composite_score,
            suitability_tier=tier,
            factor_scores=applied_factor_scores,
            positive_drivers=pos_drivers,
            negative_drivers=neg_drivers,
            missing_data_alarms=missing_alarms,
            confidence_score=0.92 if not environmental.in_blue_flood_zone else 0.98,
        )

    def run_sensitivity_analysis(
        self,
        use_case: DevelopmentUseCase,
        transport: RoadConnectivityAnalysis,
        logistics: IndustrialLogisticsAnalysis,
        utilities: UtilitiesProximityAnalysis,
        environmental: EnvironmentalAnalysis,
        resilience: NetworkResilienceAnalysis,
        perturbation_pct: float = 20.0,
    ) -> Dict[str, Any]:
        """
        Perturbs individual MCDA weights by +/- perturbation_pct to test ranking stability.
        """
        baseline = self.evaluate_suitability(
            use_case, transport, logistics, utilities, environmental, resilience
        )
        base_weights = SUITABILITY_WEIGHT_PROFILES.get(
            use_case.value, SUITABILITY_WEIGHT_PROFILES["COMMERCIAL"]
        )

        sensitivities = {}
        for key in base_weights:
            # Perturb upward
            perturbed_up = dict(base_weights)
            perturbed_up[key] *= (1.0 + perturbation_pct / 100.0)
            score_up = self.evaluate_suitability(
                use_case, transport, logistics, utilities, environmental, resilience, custom_weights=perturbed_up
            ).composite_suitability_score

            # Perturb downward
            perturbed_down = dict(base_weights)
            perturbed_down[key] *= (1.0 - perturbation_pct / 100.0)
            score_down = self.evaluate_suitability(
                use_case, transport, logistics, utilities, environmental, resilience, custom_weights=perturbed_down
            ).composite_suitability_score

            sensitivities[key] = {
                "base_score": baseline.composite_suitability_score,
                "score_plus_20pct": score_up,
                "score_minus_20pct": score_down,
                "swing": round(abs(score_up - score_down), 2),
            }

        return {
            "baseline_score": baseline.composite_suitability_score,
            "perturbation_percent": perturbation_pct,
            "factor_sensitivities": sensitivities,
        }
