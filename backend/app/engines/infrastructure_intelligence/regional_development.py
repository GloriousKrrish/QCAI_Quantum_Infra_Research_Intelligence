"""
Phase 06 — Regional Development Corridors & Growth Vector Engine.
Maps site locations to strategic planning corridors (PMRDA Draft DP 2041),
emerging industrial belts, and Transit-Oriented Development (TOD) overlays.
STRICT COMPLIANCE: Avoids speculative property appreciation forecasts;
clearly demarcates factual infrastructure adjacency from planning scenarios.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.geospatial.coordinate_transform import haversine_distance


# Master Regional Development Corridors in Pune Metropolitan Region
REGIONAL_GROWTH_CORRIDORS = [
    {
        "corridor_id": "CORRIDOR_NORTH_WEST_AUTO",
        "name": "North-West Industrial & Automotive Growth Spine",
        "axis": "Talegaon ↔ Chakan ↔ Bhosari (NH-48 & NH-60)",
        "economic_focus": "Automotive OEMs, Industrial Logistics, Heavy Engineering, Tier-1 Tooling",
        "planning_status": "Established Industrial Zone (PMRDA Master Plan)",
        "key_nodes": ["Talegaon Dabhade", "Chakan MIDC", "Moshi", "Bhosari"],
        "center_lat": 18.7000,
        "center_lng": 73.7800,
        "influence_radius_km": 15.0,
    },
    {
        "corridor_id": "CORRIDOR_WEST_TECH",
        "name": "Western Technology & High-Density Residential Corridor",
        "axis": "Hinjawadi ↔ Wakad ↔ Baner ↔ Balewadi (NH-48 Western Bypass)",
        "economic_focus": "IT/ITES SEZs, Global Capability Centers, Premium Housing, Commercial High Streets",
        "planning_status": "High-Density Urban Growth Corridor with Metro Line 3 TOD",
        "key_nodes": ["Hinjawadi Ph 1-3", "Wakad", "Baner", "Balewadi Stadium"],
        "center_lat": 18.5750,
        "center_lng": 73.7500,
        "influence_radius_km": 8.0,
    },
    {
        "corridor_id": "CORRIDOR_EAST_FINTECH_LOGISTICS",
        "name": "Eastern IT, FinTech & Freight Logistics Corridor",
        "axis": "Yerawada ↔ Kalyani Nagar ↔ Kharadi ↔ Wagholi (SH-27 Nagar Road)",
        "economic_focus": "Commercial Business Parks, BFSI Global Centers, Eastern Freight Warehousing",
        "planning_status": "Rapid Urbanization & Multi-Modal Transit Reach (Metro Line 2 Extension)",
        "key_nodes": ["Yerawada", "Kharadi EON", "Wagholi Bypass", "Lonikand"],
        "center_lat": 18.5600,
        "center_lng": 73.9400,
        "influence_radius_km": 10.0,
    },
    {
        "corridor_id": "CORRIDOR_SOUTH_LOGISTICS_RESIDENTIAL",
        "name": "Southern Logistics & Peri-Urban Development Belt",
        "axis": "Swargate ↔ Katraj ↔ Khed Shivapur (NH-48 Southern Highway)",
        "economic_focus": "Regional Agro-Logistics, Wholesale Distribution, Affordable Housing",
        "planning_status": "PMRDA Fringe Expansion & Planned Outer Ring Road South Junction",
        "key_nodes": ["Swargate", "Marketyard", "Katraj Chowk", "Khed Shivapur"],
        "center_lat": 18.4600,
        "center_lng": 73.8400,
        "influence_radius_km": 12.0,
    },
    {
        "corridor_id": "CORRIDOR_PMRDA_RING_ORBITAL",
        "name": "PMRDA 128 km Orbital Ring Road Growth Envelope",
        "axis": "Urse ↔ Hinjawadi Ph 3 ↔ Pirangut ↔ Katraj ↔ Wagholi ↔ Chakan",
        "economic_focus": "De-congestive Freight Transit, Multi-Modal Logistics Parks, Town Planning Schemes (TPS)",
        "planning_status": "Statutory Special Planning Authority Right-of-Way (Under Acquisition)",
        "key_nodes": ["Urse Toll", "Pirangut Industrial", "Khed Shivapur", "Theur", "Chakan"],
        "center_lat": 18.6000,
        "center_lng": 73.8000,
        "influence_radius_km": 20.0,
    },
]


class RegionalDevelopmentEngine:
    """
    Identifies contextual corridor alignment and regional planning factors.
    """

    def analyze_regional_context(self, lat: float, lng: float) -> Dict[str, Any]:
        matched_corridors: List[Dict[str, Any]] = []
        closest_corridor = None
        min_dist = float("inf")

        for corridor in REGIONAL_GROWTH_CORRIDORS:
            dist = haversine_distance(lat, lng, corridor["center_lat"], corridor["center_lng"])
            in_influence = dist <= corridor["influence_radius_km"]

            if dist < min_dist:
                min_dist = dist
                closest_corridor = corridor

            if in_influence:
                matched_corridors.append({
                    "corridor_id": corridor["corridor_id"],
                    "corridor_name": corridor["name"],
                    "axis": corridor["axis"],
                    "economic_focus": corridor["economic_focus"],
                    "planning_status": corridor["planning_status"],
                    "distance_to_axis_center_km": round(dist, 1),
                })

        return {
            "primary_corridor": closest_corridor["name"] if closest_corridor else "Central PMR Envelope",
            "distance_to_primary_axis_km": round(min_dist, 1),
            "intersected_growth_corridors": matched_corridors,
            "planning_designation": closest_corridor["planning_status"] if closest_corridor else "General Regional Zone",
            "regional_economic_drivers": closest_corridor["economic_focus"] if closest_corridor else "Mixed Urban-Rural Economy",
        }
