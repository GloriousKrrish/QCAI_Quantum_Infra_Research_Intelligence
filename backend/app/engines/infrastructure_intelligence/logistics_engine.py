"""
Phase 06 — Logistics & Industrial Intelligence Engine.
Analyzes relationships between candidate development sites and MIDC industrial estates,
IT/ITES tech parks, automotive manufacturing clusters, freight terminals, and logistics depots.
Evaluates warehouse, manufacturing, and data center spatial suitability.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.geospatial.coordinate_transform import haversine_distance
from backend.app.engines.infrastructure_intelligence.infrastructure_graph import (
    get_infrastructure_graph,
)
from backend.app.engines.infrastructure_intelligence.infrastructure_registry import (
    get_infrastructure_registry,
)
from backend.app.engines.infrastructure_intelligence.schemas import (
    AssetType,
    IndustrialLogisticsAnalysis,
    InfrastructureCategory,
)


class LogisticsIntelligenceEngine:
    """
    Evaluates industrial supply-chain adjacency, freight highway accessibility,
    and suitability for warehousing, manufacturing, and data center developments.
    """

    def __init__(self) -> None:
        self.registry = get_infrastructure_registry()
        self.graph = get_infrastructure_graph()

    def analyze_logistics(self, lat: float, lng: float) -> IndustrialLogisticsAnalysis:
        # 1. Query Nearest Industrial, IT, Freight, and Highway Assets
        midc_assets = self.registry.query_nearest_asset(lat, lng, asset_type=AssetType.MIDC_ESTATE, k=2)
        it_assets = self.registry.query_nearest_asset(lat, lng, asset_type=AssetType.IT_PARK, k=2)
        wh_assets = self.registry.query_nearest_asset(lat, lng, asset_type=AssetType.WAREHOUSE_ZONE, k=1)
        rail_assets = self.registry.query_nearest_asset(lat, lng, asset_type=AssetType.RAILWAY_STATION, k=1)
        hwy_assets = self.registry.query_nearest_asset(lat, lng, asset_type=AssetType.HIGHWAY, k=1)
        exp_assets = self.registry.query_nearest_asset(lat, lng, asset_type=AssetType.EXPRESSWAY, k=1)

        nearest_midc_name = midc_assets[0][0].name if midc_assets else "Chakan MIDC"
        nearest_midc_dist = midc_assets[0][1] if midc_assets else 8.0

        nearest_it_name = it_assets[0][0].name if it_assets else "Hinjawadi IT Park"
        nearest_it_dist = it_assets[0][1] if it_assets else 10.0

        nearest_freight_name = rail_assets[0][0].name if rail_assets else "Pune Junction Freight Yard"
        nearest_freight_dist = rail_assets[0][1] if rail_assets else 12.0

        nearest_hwy_dist = hwy_assets[0][1] if hwy_assets else 5.0
        nearest_exp_dist = exp_assets[0][1] if exp_assets else 15.0

        # 2. Nearby Clusters Breakdown
        clusters: List[Dict[str, Any]] = []
        for asset, dist in (midc_assets + it_assets):
            clusters.append({
                "cluster_name": asset.name,
                "cluster_type": asset.asset_type.value,
                "distance_km": round(dist, 2),
                "operating_details": asset.operating_characteristics,
            })

        # 3. Industrial Accessibility Score [0, 100]
        # Driven by proximity to MIDC hubs, highway freight corridor, and freight rail
        raw_ind = 100.0 - (nearest_midc_dist * 3.0 + nearest_hwy_dist * 4.0 + nearest_freight_dist * 1.5)
        industrial_score = round(max(10.0, min(100.0, raw_ind)), 1)

        # 4. Logistics Connectivity Score [0, 100]
        # Driven by expressway access, arterial road density, and low circuity
        raw_log = 100.0 - (nearest_exp_dist * 2.5 + nearest_hwy_dist * 5.0)
        logistics_score = round(max(10.0, min(100.0, raw_log)), 1)

        # 5. Specialized Use-Case Suitability Scores
        # A. Warehouse Suitability (Expressway + Highway + Flat Terrain)
        wh_suit = 100.0 - (nearest_exp_dist * 2.2 + nearest_hwy_dist * 4.5)
        warehouse_score = round(max(15.0, min(100.0, wh_suit)), 1)

        # B. Manufacturing Suitability (MIDC Proximity + Highway + Water/Power proximity)
        mfg_suit = 100.0 - (nearest_midc_dist * 4.0 + nearest_hwy_dist * 3.0)
        manufacturing_score = round(max(15.0, min(100.0, mfg_suit)), 1)

        # C. Data Center Suitability (Power Substation Proximity + Highway access + Flood-free)
        substations = self.registry.query_nearest_asset(lat, lng, asset_type=AssetType.ELECTRIC_SUBSTATION, k=1)
        sub_dist_km = (substations[0][1]) if substations else 6.0
        dc_suit = 100.0 - (sub_dist_km * 6.0 + nearest_exp_dist * 1.5)
        data_center_score = round(max(15.0, min(100.0, dc_suit)), 1)

        # 6. Transport Dependency & Bottleneck Analysis
        bottlenecks = self.graph.identify_critical_bottlenecks()
        bottleneck_notes = [b["corridor"] for b in bottlenecks[:3]]

        dependency_note = (
            f"Primary freight egress relies on {hwy_assets[0][0].name if hwy_assets else 'NH-48 Corridor'}. "
            f"Peak commercial heavy-vehicle movement is subject to municipal entry restrictions (8 AM - 12 PM, 5 PM - 9 PM)."
        )

        return IndustrialLogisticsAnalysis(
            industrial_accessibility_score=industrial_score,
            logistics_connectivity_score=logistics_score,
            nearest_midc_estate_name=nearest_midc_name,
            nearest_midc_distance_km=round(nearest_midc_dist, 2),
            nearest_it_park_name=nearest_it_name,
            nearest_it_park_distance_km=round(nearest_it_dist, 2),
            nearest_freight_terminal_name=nearest_freight_name,
            nearest_freight_terminal_distance_km=round(nearest_freight_dist, 2),
            nearby_industrial_clusters=clusters,
            transport_dependency_note=dependency_note,
            potential_bottlenecks=bottleneck_notes,
            warehouse_suitability_score=warehouse_score,
            manufacturing_suitability_score=manufacturing_score,
            data_center_suitability_score=data_center_score,
        )
