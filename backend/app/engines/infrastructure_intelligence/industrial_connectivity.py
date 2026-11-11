"""
Phase 06 — Industrial Cluster Adjacency & Supply-Chain Connectivity.
Quantifies industrial ecosystem relationships across automotive, precision engineering,
IT/ITES, electronics, and heavy fabrication clusters in the Pune Metropolitan Region.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.geospatial.coordinate_transform import haversine_distance
from backend.app.engines.infrastructure_intelligence.infrastructure_registry import (
    get_infrastructure_registry,
)
from backend.app.engines.infrastructure_intelligence.schemas import (
    AssetType,
    InfrastructureCategory,
)


# Canonical Industrial & Tech Clusters in PMR
PMR_INDUSTRIAL_CLUSTERS = [
    {
        "cluster_id": "CLUSTER_AUTO_CHAKAN",
        "name": "Chakan-Talegaon Auto & Heavy Engineering Cluster",
        "primary_industry": "Automotive OEMs, EV Assembly, Heavy Fabrication, Tier-1 Tooling",
        "centroid_lat": 18.7500,
        "centroid_lng": 73.8100,
        "anchor_firms": ["Mercedes-Benz", "Bajaj Auto", "Mahindra & Mahindra", "Volkswagen", "JCB"],
        "supply_chain_role": "Primary North-West Manufacturing Spine",
    },
    {
        "cluster_id": "CLUSTER_PRECISION_BHOSARI",
        "name": "Bhosari-Pimpri Precision Engineering & Ancillary Cluster",
        "primary_industry": "CNC Machining, Auto Components, Die Casting, Press Tooling",
        "centroid_lat": 18.6300,
        "centroid_lng": 73.8350,
        "anchor_firms": ["Tata Motors", "Bharat Forge", "Thermax", "Sandvik"],
        "supply_chain_role": "Precision Ancillary & Supplier Ecosystem",
    },
    {
        "cluster_id": "CLUSTER_IT_HINJAWADI",
        "name": "Hinjawadi IT/ITES & Technology SEZ Corridor",
        "primary_industry": "Software Engineering, Cloud Infrastructure, Global In-house Centers (GICs)",
        "centroid_lat": 18.5910,
        "centroid_lng": 73.7380,
        "anchor_firms": ["Infosys", "Wipro", "TCS", "Cognizant", "Tech Mahindra"],
        "supply_chain_role": "Western Knowledge & Tech Corridor",
    },
    {
        "cluster_id": "CLUSTER_COMMERCIAL_KHARADI",
        "name": "Kharadi-Magarpatta FinTech & Commercial SEZ Corridor",
        "primary_industry": "Financial Technology, Global Capability Centers (GCCs), Enterprise Software",
        "centroid_lat": 18.5510,
        "centroid_lng": 73.9450,
        "anchor_firms": ["Credit Suisse", "UBS", "Barclays", "Allianz", "Zensar"],
        "supply_chain_role": "Eastern Financial & Tech Corridor",
    },
    {
        "cluster_id": "CLUSTER_ELECTRONICS_RANJANGAON",
        "name": "Ranjangaon MIDC White Goods & Electronics Zone",
        "primary_industry": "Consumer Electronics, Heavy Machinery, Food Processing",
        "centroid_lat": 18.7800,
        "centroid_lng": 74.2200,
        "anchor_firms": ["LG Electronics", "Whirlpool", "Haier", "Fiat Chrysler"],
        "supply_chain_role": "Eastern Industrial & Appliance Manufacturing Hub",
    },
]


class IndustrialConnectivityEngine:
    """
    Evaluates industrial supply chain synergies and geographic cluster adjacency.
    """

    def evaluate_cluster_connectivity(self, lat: float, lng: float) -> Dict[str, Any]:
        cluster_proximities: List[Dict[str, Any]] = []
        min_cluster_dist = float("inf")
        dominant_cluster = None

        for cluster in PMR_INDUSTRIAL_CLUSTERS:
            dist_km = haversine_distance(lat, lng, cluster["centroid_lat"], cluster["centroid_lng"])
            if dist_km < min_cluster_dist:
                min_cluster_dist = dist_km
                dominant_cluster = cluster

            cluster_proximities.append({
                "cluster_id": cluster["cluster_id"],
                "cluster_name": cluster["name"],
                "primary_industry": cluster["primary_industry"],
                "distance_km": round(dist_km, 2),
                "anchor_firms": cluster["anchor_firms"],
                "supply_chain_role": cluster["supply_chain_role"],
            })

        cluster_proximities.sort(key=lambda x: x["distance_km"])

        # Supply chain synergy index [0, 100]
        # Highest when located within 15 km of precision tooling or auto cluster
        synergy_score = round(max(15.0, min(100.0, 100.0 - (min_cluster_dist * 2.5))), 1)

        return {
            "dominant_adjacent_cluster": dominant_cluster["name"] if dominant_cluster else "None",
            "distance_to_dominant_cluster_km": round(min_cluster_dist, 2),
            "supply_chain_synergy_score": synergy_score,
            "regional_clusters": cluster_proximities,
            "strategic_implication": (
                f"Location is positioned {min_cluster_dist:.1f} km from {dominant_cluster['name'] if dominant_cluster else ''}. "
                f"Ideal for supply-chain vendors and logistics staging within a 30-minute freight transit radius."
            ),
        }
