"""
Phase 06 — Multi-Modal Infrastructure Network Graph Engine.
Builds and analyzes a NetworkX topological graph for road corridors,
metro transit, and rail logistics in the Pune Metropolitan Region.
Provides Dijkstra routing, circuity calculation, alternative path discovery,
betweenness centrality bottleneck analysis, and isochrone reachability.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Set, Tuple

import networkx as nx

from backend.app.engines.geospatial.coordinate_transform import haversine_distance
from backend.app.engines.infrastructure_intelligence.config import ROAD_SPEED_PROFILES


# ═══════════════════════════════════════════════════════════════════════
# 1. NETWORK TOPOLOGY NODES & EDGES (PMRDA REGION)
# ═══════════════════════════════════════════════════════════════════════

GRAPH_NODES: Dict[str, Dict[str, Any]] = {
    # ── Expressways & Highway Interchanges ──────────────────────────────
    "URSE_TOLL": {"name": "Urse Toll Plaza (Mumbai-Pune Expressway)", "lat": 18.7180, "lng": 73.6930, "node_type": "Toll"},
    "DEHU_ROAD": {"name": "Dehu Road Junction (NH-48 & Expressway)", "lat": 18.6750, "lng": 73.7220, "node_type": "Junction"},
    "MAMURDI_INTERCHANGE": {"name": "Mamurdi Expressway Interchange", "lat": 18.6571, "lng": 73.7489, "node_type": "Interchange"},
    "WAKAD_FLYOVER": {"name": "Wakad Flyover (NH-48 & Hinjawadi Rd)", "lat": 18.5980, "lng": 73.7630, "node_type": "Junction"},
    "CHANDANI_CHOWK": {"name": "Chandani Chowk Multimodal Flyover", "lat": 18.5080, "lng": 73.7920, "node_type": "Interchange"},
    "WARJE_FLYOVER": {"name": "Warje Flyover (NH-48)", "lat": 18.4850, "lng": 73.8050, "node_type": "Junction"},
    "KATRAJ_CHOWK": {"name": "Katraj Chowk (NH-48 Southern Gateway)", "lat": 18.4550, "lng": 73.8560, "node_type": "Junction"},

    # ── PCMC & Industrial Corridors ─────────────────────────────────────
    "NIGDI_CHOWK": {"name": "Nigdi Pradhikaran Chowk", "lat": 18.6520, "lng": 73.7740, "node_type": "Junction"},
    "CHINCHWAD_STATION": {"name": "Chinchwad Station Chowk", "lat": 18.6280, "lng": 73.7840, "node_type": "Railway"},
    "PIMPRI_CHOWK": {"name": "Pimpri Chowk / PCMC Metro", "lat": 18.6240, "lng": 73.8010, "node_type": "Metro_Station"},
    "BHOSARI_MIDC": {"name": "Bhosari MIDC Industrial Gate (NH-60)", "lat": 18.6300, "lng": 73.8450, "node_type": "Industrial"},
    "MOSHI_TOLL": {"name": "Moshi Toll Plaza (NH-60)", "lat": 18.6810, "lng": 73.8510, "node_type": "Toll"},
    "CHAKAN_MIDC": {"name": "Chakan MIDC Industrial Corridor", "lat": 18.7650, "lng": 73.8550, "node_type": "Industrial"},
    "TALEGAON_DABHADE": {"name": "Talegaon Dabhade Industrial Hub", "lat": 18.7335, "lng": 73.6757, "node_type": "Industrial"},

    # ── Hinjawadi IT Corridor ───────────────────────────────────────────
    "HINJAWADI_PH1": {"name": "Hinjawadi Phase 1 (Shivaji Chowk)", "lat": 18.5912, "lng": 73.7380, "node_type": "IT_Hub"},
    "HINJAWADI_PH2": {"name": "Hinjawadi Phase 2 (Wipro Circle)", "lat": 18.5860, "lng": 73.7120, "node_type": "IT_Hub"},
    "HINJAWADI_PH3": {"name": "Hinjawadi Phase 3 (Megapolis Circle)", "lat": 18.5790, "lng": 73.6890, "node_type": "IT_Hub"},
    "PIRANGUT": {"name": "Pirangut Industrial Corridor", "lat": 18.5164, "lng": 73.6863, "node_type": "Industrial"},

    # ── Pune City Core & Eastern Corridor ───────────────────────────────
    "SHIVAJINAGAR": {"name": "Shivajinagar Multimodal Transit Hub", "lat": 18.5314, "lng": 73.8446, "node_type": "Transit_Hub"},
    "CIVIL_COURT": {"name": "Civil Court Metro Interchange", "lat": 18.5284, "lng": 73.8569, "node_type": "Metro_Interchange"},
    "PUNE_STATION": {"name": "Pune Junction Railway Station", "lat": 18.5289, "lng": 73.8744, "node_type": "Railway"},
    "SWARGATE": {"name": "Swargate Multimodal Bus & Metro Hub", "lat": 18.5018, "lng": 73.8567, "node_type": "Transit_Hub"},
    "YERAWADA": {"name": "Yerawada Gunjan Chowk", "lat": 18.5520, "lng": 73.8830, "node_type": "Junction"},
    "KALYANI_NAGAR": {"name": "Kalyani Nagar / Ramwadi", "lat": 18.5510, "lng": 73.9050, "node_type": "Commercial"},
    "PUNE_AIRPORT": {"name": "Pune International Airport (PNQ Lohegaon)", "lat": 18.5822, "lng": 73.9197, "node_type": "Airport"},
    "KHARADI_EON": {"name": "Kharadi EON Free Zone / WTC", "lat": 18.5535, "lng": 73.9455, "node_type": "IT_Hub"},
    "HADAPSAR_MAGARPATTA": {"name": "Hadapsar / Magarpatta Cybercity", "lat": 18.5089, "lng": 73.9260, "node_type": "Commercial"},
    "WAGHOLI_BYPASS": {"name": "Wagholi Bypass (SH-27 Nagar Road)", "lat": 18.5788, "lng": 73.9787, "node_type": "Junction"},
    "MARKETYARD": {"name": "Marketyard Gultekdi Logistics Anchor", "lat": 18.4920, "lng": 73.8640, "node_type": "Logistics"},
}

GRAPH_EDGES: List[Tuple[str, str, float, str]] = [
    # Expressway Corridor
    ("URSE_TOLL", "DEHU_ROAD", 8.2, "expressway"),
    ("DEHU_ROAD", "MAMURDI_INTERCHANGE", 4.1, "expressway"),
    ("MAMURDI_INTERCHANGE", "WAKAD_FLYOVER", 7.8, "national_highway"),
    ("WAKAD_FLYOVER", "CHANDANI_CHOWK", 10.4, "national_highway"),
    ("CHANDANI_CHOWK", "WARJE_FLYOVER", 4.5, "national_highway"),
    ("WARJE_FLYOVER", "KATRAJ_CHOWK", 8.6, "national_highway"),

    # Hinjawadi Links
    ("WAKAD_FLYOVER", "HINJAWADI_PH1", 3.8, "major_arterial"),
    ("HINJAWADI_PH1", "HINJAWADI_PH2", 3.2, "major_arterial"),
    ("HINJAWADI_PH2", "HINJAWADI_PH3", 3.9, "major_arterial"),
    ("HINJAWADI_PH3", "PIRANGUT", 9.4, "state_highway"),
    ("PIRANGUT", "CHANDANI_CHOWK", 11.8, "state_highway"),

    # PCMC Corridor
    ("DEHU_ROAD", "NIGDI_CHOWK", 6.2, "national_highway"),
    ("NIGDI_CHOWK", "CHINCHWAD_STATION", 3.9, "major_arterial"),
    ("CHINCHWAD_STATION", "PIMPRI_CHOWK", 2.8, "major_arterial"),
    ("PIMPRI_CHOWK", "BHOSARI_MIDC", 5.1, "major_arterial"),
    ("BHOSARI_MIDC", "MOSHI_TOLL", 6.3, "national_highway"),
    ("MOSHI_TOLL", "CHAKAN_MIDC", 11.2, "national_highway"),
    ("DEHU_ROAD", "TALEGAON_DABHADE", 7.5, "national_highway"),
    ("TALEGAON_DABHADE", "CHAKAN_MIDC", 18.5, "state_highway"),

    # PCMC to Pune Core
    ("PIMPRI_CHOWK", "SHIVAJINAGAR", 12.4, "major_arterial"),
    ("BHOSARI_MIDC", "YERAWADA", 10.2, "major_arterial"),

    # Pune Core Interconnections
    ("SHIVAJINAGAR", "CIVIL_COURT", 1.8, "major_arterial"),
    ("CIVIL_COURT", "PUNE_STATION", 1.6, "major_arterial"),
    ("CIVIL_COURT", "SWARGATE", 3.4, "major_arterial"),
    ("CHANDANI_CHOWK", "SHIVAJINAGAR", 7.9, "major_arterial"),
    ("SWARGATE", "KATRAJ_CHOWK", 5.2, "major_arterial"),
    ("SWARGATE", "MARKETYARD", 2.1, "major_arterial"),
    ("MARKETYARD", "HADAPSAR_MAGARPATTA", 6.2, "major_arterial"),

    # Eastern Nagar Road Corridor (SH-27)
    ("PUNE_STATION", "YERAWADA", 3.4, "major_arterial"),
    ("YERAWADA", "KALYANI_NAGAR", 3.1, "major_arterial"),
    ("YERAWADA", "PUNE_AIRPORT", 4.9, "major_arterial"),
    ("KALYANI_NAGAR", "KHARADI_EON", 4.8, "major_arterial"),
    ("KHARADI_EON", "WAGHOLI_BYPASS", 6.5, "state_highway"),
    ("KHARADI_EON", "HADAPSAR_MAGARPATTA", 5.9, "major_arterial"),

    # Rapid Transit (Metro Line 1 Purple: PCMC ↔ Swargate)
    ("PIMPRI_CHOWK", "SHIVAJINAGAR", 11.5, "metro_rail"),
    ("SHIVAJINAGAR", "CIVIL_COURT", 1.5, "metro_rail"),
    ("CIVIL_COURT", "SWARGATE", 3.2, "metro_rail"),

    # Rapid Transit (Metro Line 2 Aqua: Civil Court ↔ Ramwadi)
    ("CIVIL_COURT", "KALYANI_NAGAR", 5.4, "metro_rail"),
    ("KALYANI_NAGAR", "KHARADI_EON", 4.5, "metro_rail"),
]


# ═══════════════════════════════════════════════════════════════════════
# 2. MULTI-MODAL INFRASTRUCTURE GRAPH ENGINE
# ═══════════════════════════════════════════════════════════════════════

class MultiModalInfrastructureGraph:
    """
    Graph-theoretical routing and infrastructure network resilience engine.
    """

    def __init__(self) -> None:
        self.graph = nx.Graph()
        self._build_graph()

    def _build_graph(self) -> None:
        for node_id, data in GRAPH_NODES.items():
            self.graph.add_node(
                node_id,
                name=data["name"],
                lat=data["lat"],
                lng=data["lng"],
                node_type=data["node_type"],
            )

        for u, v, dist_km, road_type in GRAPH_EDGES:
            profile = ROAD_SPEED_PROFILES.get(road_type, ROAD_SPEED_PROFILES["major_arterial"])
            free_speed = profile["free_flow_speed_kmh"]
            peak_speed = profile["peak_speed_kmh"]

            time_free_min = (dist_km / free_speed) * 60.0
            time_peak_min = (dist_km / peak_speed) * 60.0

            self.graph.add_edge(
                u,
                v,
                distance_km=dist_km,
                road_type=road_type,
                speed_free_kmh=free_speed,
                speed_peak_kmh=peak_speed,
                time_free_min=round(time_free_min, 1),
                time_peak_min=round(time_peak_min, 1),
            )

    def find_nearest_node(self, lat: float, lng: float) -> Tuple[str, float]:
        """Find closest graph node to (lat, lng). Returns (node_id, distance_km)."""
        best_node = ""
        min_dist = float("inf")
        for node_id, data in GRAPH_NODES.items():
            dist = haversine_distance(lat, lng, data["lat"], data["lng"])
            if dist < min_dist:
                min_dist = dist
                best_node = node_id
        return best_node, round(min_dist, 2)

    def shortest_path_dijkstra(
        self,
        origin_node: str,
        destination_node: str,
        weight_key: str = "time_peak_min",
    ) -> Dict[str, Any]:
        """
        Compute Dijkstra shortest path between two nodes using network topology.
        weight_key can be 'distance_km', 'time_free_min', or 'time_peak_min'.
        """
        if origin_node not in self.graph:
            raise ValueError(f"Origin node '{origin_node}' not in graph.")
        if destination_node not in self.graph:
            raise ValueError(f"Destination node '{destination_node}' not in graph.")

        if origin_node == destination_node:
            node_data = self.graph.nodes[origin_node]
            return {
                "path_nodes": [origin_node],
                "path_names": [node_data["name"]],
                "total_distance_km": 0.0,
                "total_time_free_min": 0.0,
                "total_time_peak_min": 0.0,
                "segments": [],
            }

        try:
            path_nodes = nx.shortest_path(self.graph, origin_node, destination_node, weight=weight_key)
        except nx.NetworkXNoPath:
            raise ValueError(f"No path exists between '{origin_node}' and '{destination_node}'.")

        total_dist = 0.0
        total_time_free = 0.0
        total_time_peak = 0.0
        segments = []

        for i in range(len(path_nodes) - 1):
            u, v = path_nodes[i], path_nodes[i + 1]
            edge = self.graph[u][v]
            total_dist += edge["distance_km"]
            total_time_free += edge["time_free_min"]
            total_time_peak += edge["time_peak_min"]
            segments.append({
                "from": u,
                "to": v,
                "distance_km": edge["distance_km"],
                "road_type": edge["road_type"],
                "time_free_min": edge["time_free_min"],
                "time_peak_min": edge["time_peak_min"],
            })

        return {
            "path_nodes": path_nodes,
            "path_names": [self.graph.nodes[n]["name"] for n in path_nodes],
            "total_distance_km": round(total_dist, 2),
            "total_time_free_min": round(total_time_free, 1),
            "total_time_peak_min": round(total_time_peak, 1),
            "segments": segments,
        }

    def compute_circuity(
        self, origin_lat: float, origin_lng: float, dest_lat: float, dest_lng: float
    ) -> float:
        """
        Calculate Network Circuity C = (Network Distance) / (Straight-Line Distance).
        C >= 1.0. A value of 1.0 indicates a perfectly direct route.
        """
        haversine_km = haversine_distance(origin_lat, origin_lng, dest_lat, dest_lng)
        if haversine_km < 0.1:
            return 1.0

        u_node, dist_u = self.find_nearest_node(origin_lat, origin_lng)
        v_node, dist_v = self.find_nearest_node(dest_lat, dest_lng)

        if u_node == v_node:
            return 1.15  # Nominal local street circuity

        routing = self.shortest_path_dijkstra(u_node, v_node, weight_key="distance_km")
        total_network_km = dist_u + routing["total_distance_km"] + dist_v
        circuity = total_network_km / haversine_km
        return round(max(1.0, circuity), 2)

    def find_alternative_paths(
        self, origin_node: str, destination_node: str, max_paths: int = 3
    ) -> List[Dict[str, Any]]:
        """Discover alternative non-overlapping or secondary paths."""
        if origin_node not in self.graph or destination_node not in self.graph:
            return []

        try:
            generator = nx.shortest_simple_paths(
                self.graph, origin_node, destination_node, weight="time_peak_min"
            )
            results = []
            for i, path in enumerate(generator):
                if i >= max_paths:
                    break
                dist = sum(self.graph[path[j]][path[j + 1]]["distance_km"] for j in range(len(path) - 1))
                time_pk = sum(self.graph[path[j]][path[j + 1]]["time_peak_min"] for j in range(len(path) - 1))
                results.append({
                    "path_nodes": path,
                    "total_distance_km": round(dist, 2),
                    "total_time_peak_min": round(time_pk, 1),
                })
            return results
        except Exception:
            return []

    def compute_network_density(self, lat: float, lng: float, radius_km: float = 5.0) -> float:
        """
        Compute road network density (total edge kilometers / circular area km^2)
        within radius_km.
        """
        area_sqkm = math.pi * (radius_km ** 2)
        total_edge_km = 0.0

        seen_edges: Set[Tuple[str, str]] = set()
        for u, v, data in self.graph.edges(data=True):
            edge_key = tuple(sorted((u, v)))
            if edge_key in seen_edges:
                continue
            seen_edges.add(edge_key)

            u_lat, u_lng = self.graph.nodes[u]["lat"], self.graph.nodes[u]["lng"]
            v_lat, v_lng = self.graph.nodes[v]["lat"], self.graph.nodes[v]["lng"]

            # Edge is included if either endpoint or midpoint is within radius
            mid_lat = (u_lat + v_lat) / 2.0
            mid_lng = (u_lng + v_lng) / 2.0

            if (haversine_distance(lat, lng, u_lat, u_lng) <= radius_km or
                haversine_distance(lat, lng, v_lat, v_lng) <= radius_km or
                haversine_distance(lat, lng, mid_lat, mid_lng) <= radius_km):
                total_edge_km += data["distance_km"]

        density = total_edge_km / area_sqkm
        return round(density, 3)

    def identify_critical_bottlenecks(self) -> List[Dict[str, Any]]:
        """
        Identifies network bottleneck corridors using betweenness centrality.
        High edge betweenness signifies critical freight/transit conduits.
        """
        edge_centrality = nx.edge_betweenness_centrality(self.graph, weight="distance_km")
        sorted_edges = sorted(edge_centrality.items(), key=lambda x: x[1], reverse=True)

        bottlenecks = []
        for (u, v), centrality in sorted_edges[:6]:
            bottlenecks.append({
                "corridor": f"{self.graph.nodes[u]['name']} ↔ {self.graph.nodes[v]['name']}",
                "edge_nodes": [u, v],
                "betweenness_centrality": round(centrality, 4),
                "road_type": self.graph[u][v]["road_type"],
            })
        return bottlenecks

    def calculate_isochrone_reachability(
        self, start_node: str, max_minutes: float = 45.0, peak: bool = True
    ) -> Dict[str, float]:
        """
        Calculate reachability envelope: all nodes reachable within max_minutes.
        Returns dict: {node_id: travel_time_minutes}
        """
        if start_node not in self.graph:
            return {}

        weight_key = "time_peak_min" if peak else "time_free_min"
        lengths = nx.single_source_dijkstra_path_length(
            self.graph, start_node, cutoff=max_minutes, weight=weight_key
        )
        return {k: round(v, 1) for k, v in lengths.items()}

    @property
    def node_count(self) -> int:
        return self.graph.number_of_nodes()

    @property
    def edge_count(self) -> int:
        return self.graph.number_of_edges()


# Global graph instance
_GRAPH_INSTANCE: Optional[MultiModalInfrastructureGraph] = None


def get_infrastructure_graph() -> MultiModalInfrastructureGraph:
    global _GRAPH_INSTANCE
    if _GRAPH_INSTANCE is None:
        _GRAPH_INSTANCE = MultiModalInfrastructureGraph()
    return _GRAPH_INSTANCE
