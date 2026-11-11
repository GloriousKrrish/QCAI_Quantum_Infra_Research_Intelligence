"""
Phase 06 — Infrastructure Scenario Comparison & Spatial Gap Analysis.
Enables cross-site comparative evaluation, Pareto efficiency frontier discovery,
and spatial infrastructure gap identification across the Pune Metropolitan Region.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.infrastructure_intelligence.schemas import (
    DevelopmentUseCase,
    InfrastructureGapAnalysis,
    InfrastructureSiteEvaluation,
    SiteComparisonRequest,
    SiteComparisonResponse,
)


class InfrastructureScenarioEngine:
    """
    Compares candidate sites and evaluates infrastructure gap distributions.
    """

    def analyze_infrastructure_gaps(
        self,
        transport_gaps: List[str],
        utility_gaps: List[str],
        restriction_flags: List[str],
        road_density: float,
    ) -> InfrastructureGapAnalysis:
        """
        Synthesizes identified physical deficits and distinguishes them from missing data.
        """
        observed: List[str] = []
        observed.extend(transport_gaps)
        observed.extend(utility_gaps)
        observed.extend(restriction_flags)

        data_deficiencies = [
            "Official MSETCL substation transformer headroom is unpublished.",
            "Municipal bulk water pipeline pressure gradient is unmapped in open GIS.",
            "Detailed secondary stormwater drainage channel network is unmapped for peri-urban areas.",
        ]

        # Calculate Gap Severity Index [0, 100]
        # High score indicates high gap / severe infrastructure deficit
        base_severity = min(100.0, len(observed) * 15.0 + max(0.0, (0.50 - road_density) * 60.0))
        gap_severity = round(base_severity, 1)

        density_pct = round(min(100.0, max(5.0, road_density * 120.0)), 1)

        return InfrastructureGapAnalysis(
            observed_gaps=observed,
            data_deficiencies=data_deficiencies,
            infrastructure_density_percentile=density_pct,
            gap_severity_index=gap_severity,
        )

    def compare_candidate_sites(
        self,
        evaluated_sites: List[InfrastructureSiteEvaluation],
        target_use_case: DevelopmentUseCase,
    ) -> SiteComparisonResponse:
        """
        Ranks multiple candidate development sites and identifies the Pareto-optimal frontier.
        """
        if len(evaluated_sites) < 2:
            raise ValueError("Comparison requires at least 2 evaluated sites.")

        # Rank by composite suitability score descending
        sorted_sites = sorted(
            evaluated_sites,
            key=lambda s: s.suitability.composite_suitability_score,
            reverse=True,
        )

        ranking: List[Dict[str, Any]] = []
        for idx, s in enumerate(sorted_sites):
            ranking.append({
                "rank": idx + 1,
                "site_id": s.site_id,
                "site_name": s.site_name,
                "composite_suitability_score": s.suitability.composite_suitability_score,
                "suitability_tier": s.suitability.suitability_tier.value,
                "nearest_highway_dist_km": s.transportation.nearest_highway_distance_km,
                "nearest_metro_dist_km": s.transportation.nearest_metro_distance_km,
                "nearest_substation_dist_m": s.utilities.nearest_substation_distance_m,
                "resilience_score": s.resilience.resilience_score,
            })

        # Identify Pareto Frontier (Maximizing Suitability while Minimizing Distance to Highway)
        pareto_sites: List[str] = []
        for s in evaluated_sites:
            s_score = s.suitability.composite_suitability_score
            s_hwy = s.transportation.nearest_highway_distance_km

            is_dominated = False
            for other in evaluated_sites:
                if other.site_id == s.site_id:
                    continue
                o_score = other.suitability.composite_suitability_score
                o_hwy = other.transportation.nearest_highway_distance_km

                # other dominates s if other has higher/equal score AND strictly smaller/equal highway distance
                if o_score >= s_score and o_hwy <= s_hwy and (o_score > s_score or o_hwy < s_hwy):
                    is_dominated = True
                    break

            if not is_dominated:
                pareto_sites.append(s.site_id)

        trade_off_summary = (
            f"Evaluated {len(evaluated_sites)} sites for {target_use_case.value}. "
            f"Top ranked site is '{sorted_sites[0].site_name}' with score {sorted_sites[0].suitability.composite_suitability_score:.1f}. "
            f"Found {len(pareto_sites)} Pareto-optimal investment candidates on the efficiency frontier."
        )

        return SiteComparisonResponse(
            comparison_id=f"comp_{sorted_sites[0].site_id[:6]}_{len(evaluated_sites)}",
            target_use_case=target_use_case,
            evaluated_sites=evaluated_sites,
            ranking=ranking,
            pareto_frontier_sites=pareto_sites,
            trade_off_analysis=trade_off_summary,
        )
