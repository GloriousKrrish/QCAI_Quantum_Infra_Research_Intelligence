"""
Phase 06 — Network Resilience & Vulnerability Engine.
Analyzes road network topology to identify single points of failure (SPOF),
redundant egress corridors, bridge bottlenecks, and network isolation risks.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.infrastructure_intelligence.infrastructure_graph import (
    get_infrastructure_graph,
)
from backend.app.engines.infrastructure_intelligence.schemas import NetworkResilienceAnalysis


class NetworkResilienceEngine:
    """
    Evaluates topological resilience, alternative corridor availability,
    and single-point-of-failure exposure.
    """

    def __init__(self) -> None:
        self.graph = get_infrastructure_graph()

    def evaluate_resilience(self, lat: float, lng: float) -> NetworkResilienceAnalysis:
        nearest_node_id, dist_to_node_km = self.graph.find_nearest_node(lat, lng)

        # 1. Degree Centrality & Incident Corridors of Nearest Node
        incident_edges = list(self.graph.graph.edges(nearest_node_id, data=True))
        degree = len(incident_edges)

        # 2. Alternative Paths to Core Node (Shivajinagar)
        alt_paths = self.graph.find_alternative_paths(nearest_node_id, "SHIVAJINAGAR", max_paths=3)
        alt_count = max(1, len(alt_paths))

        # 3. Detect Single Points of Failure (SPOF)
        spof_detected: List[str] = []
        is_isolated = False

        if degree == 1:
            is_isolated = True
            spof_detected.append(
                f"Dead-end / cul-de-sac node: '{self.graph.graph.nodes[nearest_node_id]['name']}' "
                "possesses only a single ingress/egress road segment."
            )

        if dist_to_node_km > 5.0:
            spof_detected.append(
                f"Long local access spur ({dist_to_node_km:.1f} km) to primary road network graph. "
                "Local arterial blockage risks complete site isolation."
            )

        # 4. Bottleneck Index & Critical Bridges
        bottlenecks = self.graph.identify_critical_bottlenecks()
        bottleneck_index = round(bottlenecks[0]["betweenness_centrality"], 3) if bottlenecks else 0.15

        # 5. Composite Resilience Score [0, 100]
        # Formula: higher degree + more alternative paths + lower distance to network = higher resilience
        raw_resilience = (
            min(50.0, degree * 12.5)
            + min(30.0, alt_count * 10.0)
            + max(0.0, 20.0 - (dist_to_node_km * 3.0))
        )
        if is_isolated:
            raw_resilience = min(raw_resilience, 35.0)

        resilience_score = round(max(10.0, min(100.0, raw_resilience)), 1)

        # Redundancy classification
        if resilience_score >= 80.0:
            redundancy_lvl = "HIGH (Multi-Corridor Grid Network with Dual Highway / Transit Egress)"
        elif resilience_score >= 55.0:
            redundancy_lvl = "MODERATE (Standard Urban Arterial Network with 2 Independent Corridors)"
        else:
            redundancy_lvl = "LOW / VULNERABLE (Single Arterial Dependency; High Disruption Risk)"

        return NetworkResilienceAnalysis(
            resilience_score=resilience_score,
            redundancy_level=redundancy_lvl,
            single_points_of_failure_detected=spof_detected,
            egress_corridors_count=max(1, degree),
            network_bottleneck_index=bottleneck_index,
            isolated_node_risk=is_isolated,
        )
