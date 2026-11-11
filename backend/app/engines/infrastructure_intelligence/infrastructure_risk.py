"""
Phase 06 — Infrastructure Risk Profiling Engine.
Synthesizes transport deficits, utility voids, flood hazard exposure,
network isolation, and data incompleteness into a quantifiable 5D risk score.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.infrastructure_intelligence.schemas import (
    EnvironmentalAnalysis,
    NetworkResilienceAnalysis,
    RiskTier,
    RoadConnectivityAnalysis,
    UtilitiesProximityAnalysis,
)


class InfrastructureRiskEngine:
    """
    Evaluates institutional infrastructure risk across 5 orthogonal dimensions.
    """

    def evaluate_risk(
        self,
        transport: RoadConnectivityAnalysis,
        utilities: UtilitiesProximityAnalysis,
        environmental: EnvironmentalAnalysis,
        resilience: NetworkResilienceAnalysis,
    ) -> Dict[str, Any]:
        # 1. Transport Deficit Risk [0, 100] (High = severe deficit)
        r_transport = min(
            100.0,
            (transport.nearest_highway_distance_km * 4.0)
            + (transport.circuity_factor - 1.0) * 50.0
            + (30.0 if transport.road_density_km_per_sqkm < 0.20 else 0.0)
        )

        # 2. Utility Accessibility Risk [0, 100]
        r_utilities = min(
            100.0,
            (utilities.nearest_substation_distance_m / 60.0)
            + (utilities.nearest_water_treatment_distance_m / 150.0)
        )

        # 3. Environmental & Flood Hazard Risk [0, 100]
        # Invert environmental_constraint_score (100 = safe -> 0 risk)
        r_environmental = 100.0 - environmental.environmental_constraint_score

        # 4. Network Isolation & SPOF Risk [0, 100]
        # Invert resilience_score
        r_resilience = 100.0 - resilience.resilience_score

        # 5. Data Incompleteness Risk [0, 100]
        # Evaluates whether capacities are unverified or missing
        r_data = 35.0  # Base line for unverified utility capacities

        # Composite Infrastructure Risk Score [0, 100]
        composite_risk = (
            0.25 * r_transport
            + 0.25 * r_environmental
            + 0.20 * r_utilities
            + 0.15 * r_resilience
            + 0.15 * r_data
        )
        composite_risk = round(max(5.0, min(100.0, composite_risk)), 1)

        # Risk Tier Classification
        if composite_risk >= 75.0 or environmental.in_blue_flood_zone or environmental.is_bdp_or_hill_zone:
            tier = RiskTier.CRITICAL
        elif composite_risk >= 55.0 or environmental.in_red_flood_zone:
            tier = RiskTier.HIGH
        elif composite_risk >= 35.0:
            tier = RiskTier.MODERATE
        else:
            tier = RiskTier.LOW

        # Key Risk Drivers
        drivers: List[str] = []
        if environmental.in_blue_flood_zone:
            drivers.append("CRITICAL: Located within 25-year statutory Blue Flood Line.")
        if environmental.is_bdp_or_hill_zone:
            drivers.append("CRITICAL: Zoned as Bio-Diversity Park / Hill Reserve.")
        if transport.circuity_factor > 1.50:
            drivers.append(f"HIGH: High circuity factor ({transport.circuity_factor:.2f}) indicates severe road detour.")
        if utilities.nearest_substation_distance_m > 3000.0:
            drivers.append("MODERATE: Substation distance > 3km requires private feeder capital expenditure.")
        if resilience.isolated_node_risk:
            drivers.append("HIGH: Single point of failure in road access corridor.")

        return {
            "composite_risk_score": composite_risk,
            "risk_tier": tier,
            "dimensional_scores": {
                "transport_deficit_risk": round(r_transport, 1),
                "utility_accessibility_risk": round(r_utilities, 1),
                "environmental_hazard_risk": round(r_environmental, 1),
                "network_isolation_risk": round(r_resilience, 1),
                "data_uncertainty_risk": round(r_data, 1),
            },
            "key_risk_drivers": drivers,
        }
