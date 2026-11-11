"""
Phase 06 — Spatial Accessibility & Isochrone Engine.
Calculates multi-source network travel times and reachability envelopes
to key employment, logistics, and civic centers across the Pune Metropolitan Region.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.infrastructure_intelligence.infrastructure_graph import (
    get_infrastructure_graph,
)
from backend.app.engines.infrastructure_intelligence.infrastructure_registry import (
    get_infrastructure_registry,
)


class AccessibilityIntelligenceEngine:
    """
    Computes travel time matrices, employment catchment accessibility,
    and isochrone reachability envelopes.
    """

    PRIMARY_REGIONAL_DESTINATIONS = [
        {"id": "SHIVAJINAGAR", "name": "Pune City Core (Shivajinagar / Swargate)", "weight": 0.25},
        {"id": "HINJAWADI_PH1", "name": "Hinjawadi IT SEZ (Western Tech Corridor)", "weight": 0.25},
        {"id": "CHAKAN_MIDC", "name": "Chakan MIDC (Northern Auto & Industrial Hub)", "weight": 0.20},
        {"id": "KHARADI_EON", "name": "Kharadi EON Free Zone (Eastern Tech Corridor)", "weight": 0.15},
        {"id": "HADAPSAR_MAGARPATTA", "name": "Magarpatta / Hadapsar (Southeast Commercial)", "weight": 0.15},
    ]

    def __init__(self) -> None:
        self.graph = get_infrastructure_graph()

    def evaluate_accessibility_profile(
        self, lat: float, lng: float
    ) -> Dict[str, Any]:
        """
        Evaluate travel time and accessibility scores to primary regional economic engines.
        """
        nearest_node_id, local_access_km = self.graph.find_nearest_node(lat, lng)
        local_access_time_min = (local_access_km / 25.0) * 60.0

        destination_times: List[Dict[str, Any]] = []
        weighted_peak_time = 0.0

        for dest in self.PRIMARY_REGIONAL_DESTINATIONS:
            dest_node = dest["id"]
            routing = self.graph.shortest_path_dijkstra(
                nearest_node_id, dest_node, weight_key="time_peak_min"
            )

            total_dist_km = round(local_access_km + routing["total_distance_km"], 2)
            total_time_free = round(local_access_time_min + routing["total_time_free_min"], 1)
            total_time_peak = round(local_access_time_min + routing["total_time_peak_min"], 1)

            weighted_peak_time += total_time_peak * dest["weight"]

            destination_times.append({
                "destination_id": dest["id"],
                "destination_name": dest["name"],
                "network_distance_km": total_dist_km,
                "transit_time_free_min": total_time_free,
                "transit_time_peak_min": total_time_peak,
                "routing_path": routing["path_names"],
            })

        # Calculate composite Accessibility Score [0, 100]
        # Formula: 100 for <= 20 min weighted peak time, decaying to 0 at 90 min
        raw_score = 100.0 * (1.0 - max(0.0, (weighted_peak_time - 20.0) / 70.0))
        composite_score = round(max(0.0, min(100.0, raw_score)), 1)

        # Isochrone reachability bins from current node
        reach_30 = self.graph.calculate_isochrone_reachability(nearest_node_id, max_minutes=30.0, peak=True)
        reach_45 = self.graph.calculate_isochrone_reachability(nearest_node_id, max_minutes=45.0, peak=True)
        reach_60 = self.graph.calculate_isochrone_reachability(nearest_node_id, max_minutes=60.0, peak=True)

        return {
            "origin_nearest_node": self.graph.graph.nodes[nearest_node_id]["name"],
            "local_access_distance_km": local_access_km,
            "weighted_peak_transit_time_min": round(weighted_peak_time, 1),
            "composite_accessibility_score": composite_score,
            "destination_breakdown": destination_times,
            "isochrone_reachability": {
                "nodes_reachable_30_min": len(reach_30),
                "nodes_reachable_45_min": len(reach_45),
                "nodes_reachable_60_min": len(reach_60),
            },
        }
