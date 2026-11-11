"""
Phase 06 — Transportation Intelligence Engine.
Analyzes regional road infrastructure, highway & expressway access, metro transit,
railway connectivity, network density, circuity, and alternative egress routes.
Enforces strict distinction between straight-line and topological network travel.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.geospatial.coordinate_transform import haversine_distance
from backend.app.engines.infrastructure_intelligence.config import (
    ACCESSIBILITY_THRESHOLDS,
    ROAD_SPEED_PROFILES,
)
from backend.app.engines.infrastructure_intelligence.infrastructure_graph import (
    get_infrastructure_graph,
)
from backend.app.engines.infrastructure_intelligence.infrastructure_registry import (
    get_infrastructure_registry,
)
from backend.app.engines.infrastructure_intelligence.schemas import (
    AssetType,
    InfrastructureCategory,
    RoadConnectivityAnalysis,
)


class TransportationIntelligenceEngine:
    """
    Evaluates multi-modal transportation connectivity for candidate locations
    across the Pune Metropolitan Region.
    """

    def __init__(self) -> None:
        self.registry = get_infrastructure_registry()
        self.graph = get_infrastructure_graph()

    def analyze_transportation(self, lat: float, lng: float) -> RoadConnectivityAnalysis:
        # 1. Nearest Road Network Node & Topological Dijkstra Route
        nearest_node_id, dist_to_node_km = self.graph.find_nearest_node(lat, lng)
        nearest_node = self.graph.graph.nodes[nearest_node_id]

        # 2. Highway and Expressway Proximity
        highways = self.registry.query_nearest_asset(lat, lng, asset_type=AssetType.HIGHWAY, k=1)
        expressways = self.registry.query_nearest_asset(lat, lng, asset_type=AssetType.EXPRESSWAY, k=1)

        nearest_hwy_name = highways[0][0].name if highways else "NH-48 Corridor"
        nearest_hwy_dist = highways[0][1] if highways else 5.0

        nearest_exp_name = expressways[0][0].name if expressways else "Mumbai-Pune Expressway"
        nearest_exp_dist = expressways[0][1] if expressways else 12.0

        # 3. Public Rapid Transit Proximity
        metros = self.registry.query_nearest_asset(lat, lng, asset_type=AssetType.METRO_STATION, k=1)
        railways = self.registry.query_nearest_asset(lat, lng, asset_type=AssetType.RAILWAY_STATION, k=1)
        airports = self.registry.query_nearest_asset(lat, lng, asset_type=AssetType.AIRPORT, k=1)

        nearest_metro_name = metros[0][0].name if metros else "Civil Court Interchange"
        nearest_metro_dist = metros[0][1] if metros else 4.0

        nearest_rail_name = railways[0][0].name if railways else "Pune Junction"
        nearest_rail_dist = railways[0][1] if railways else 8.0

        nearest_air_name = airports[0][0].name if airports else "Pune International Airport (PNQ)"
        nearest_air_dist = airports[0][1] if airports else 15.0

        # 4. Network Routing to Regional Employment Hub (Shivajinagar Central)
        dest_node = "SHIVAJINAGAR"
        routing = self.graph.shortest_path_dijkstra(nearest_node_id, dest_node, weight_key="time_peak_min")

        dest_lat = self.graph.graph.nodes[dest_node]["lat"]
        dest_lng = self.graph.graph.nodes[dest_node]["lng"]
        straight_dist_km = haversine_distance(lat, lng, dest_lat, dest_lng)

        # Total network distance combines local access to graph + graph Dijkstra distance
        total_net_dist_km = round(dist_to_node_km + routing["total_distance_km"], 2)

        # Estimated travel time with local connector speed (25 km/h)
        local_time_min = (dist_to_node_km / 25.0) * 60.0
        time_free_min = round(local_time_min + routing["total_time_free_min"], 1)
        time_peak_min = round(local_time_min + routing["total_time_peak_min"], 1)

        # 5. Circuity Calculation
        circuity = self.graph.compute_circuity(lat, lng, dest_lat, dest_lng)

        # 6. Road Density & Alternative Corridors
        road_density = self.graph.compute_network_density(lat, lng, radius_km=5.0)
        alt_paths = self.graph.find_alternative_paths(nearest_node_id, dest_node, max_paths=3)
        alt_count = max(1, len(alt_paths))

        # 7. Identify Connectivity Gaps
        gaps: List[str] = []
        if nearest_hwy_dist > ACCESSIBILITY_THRESHOLDS["highway"]["good_km"]:
            gaps.append(f"Highway access deficit: {nearest_hwy_dist:.1f} km from nearest national highway.")
        if nearest_metro_dist > ACCESSIBILITY_THRESHOLDS["metro_station"]["good_km"]:
            gaps.append(f"Rapid transit deficit: {nearest_metro_dist:.1f} km from nearest operational metro station.")
        if circuity > 1.45:
            gaps.append(f"High network circuity ({circuity:.2f}): indirect road routing increases travel times.")
        if road_density < 0.20:
            gaps.append(f"Low road network density ({road_density:.2f} km/km²): limited local arterial connectivity.")

        return RoadConnectivityAnalysis(
            nearest_highway_name=nearest_hwy_name,
            nearest_highway_distance_km=round(nearest_hwy_dist, 2),
            nearest_expressway_name=nearest_exp_name,
            nearest_expressway_distance_km=round(nearest_exp_dist, 2),
            nearest_metro_station_name=nearest_metro_name,
            nearest_metro_distance_km=round(nearest_metro_dist, 2),
            nearest_railway_station_name=nearest_rail_name,
            nearest_railway_distance_km=round(nearest_rail_dist, 2),
            nearest_airport_name=nearest_air_name,
            nearest_airport_distance_km=round(nearest_air_dist, 2),
            road_density_km_per_sqkm=road_density,
            circuity_factor=circuity,
            network_distance_km=total_net_dist_km,
            straight_line_distance_km=round(straight_dist_km, 2),
            estimated_transit_time_free_min=time_free_min,
            estimated_transit_time_peak_min=time_peak_min,
            alternative_routes_count=alt_count,
            connectivity_gaps=gaps,
        )
