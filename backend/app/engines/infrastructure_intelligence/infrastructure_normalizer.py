"""
Phase 06 — Infrastructure Spatial Normalizer & Coordinate Transformer.
Validates geographic coordinates against PMRDA jurisdictional boundaries,
performs WGS-84 to UTM Zone 43N metric projections, computes planar and
geodesic buffers, and normalizes GeoJSON representations.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.geospatial.coordinate_transform import (
    haversine_distance,
    utm43n_to_wgs84,
    wgs84_to_utm43n,
)
from backend.app.engines.infrastructure_intelligence.config import PMRDA_BOUNDS


class InfrastructureNormalizer:
    """
    Ensures numerical robustness, coordinate sanity, and metric projections
    for all spatial analysis in Phase 06.
    """

    @staticmethod
    def validate_coordinates(lat: float, lng: float) -> Tuple[bool, str]:
        """Verify coordinate is finite and within the Pune Metropolitan Region envelope."""
        if math.isnan(lat) or math.isnan(lng):
            return False, "Coordinate contains NaN values."
        if math.isinf(lat) or math.isinf(lng):
            return False, "Coordinate contains Infinite values."
        if not (-90.0 <= lat <= 90.0):
            return False, f"Latitude {lat} is out of valid geodetic range [-90, 90]."
        if not (-180.0 <= lng <= 180.0):
            return False, f"Longitude {lng} is out of valid geodetic range [-180, 180]."

        # PMRDA envelope check
        if not (PMRDA_BOUNDS.min_lat <= lat <= PMRDA_BOUNDS.max_lat and
                PMRDA_BOUNDS.min_lng <= lng <= PMRDA_BOUNDS.max_lng):
            return False, (
                f"Coordinates ({lat:.4f}, {lng:.4f}) lie outside the Pune Metropolitan "
                f"Region planning envelope [{PMRDA_BOUNDS.min_lat}-{PMRDA_BOUNDS.max_lat}°N, "
                f"{PMRDA_BOUNDS.min_lng}-{PMRDA_BOUNDS.max_lng}°E]."
            )

        return True, "Valid PMRDA coordinate."

    @staticmethod
    def project_to_utm43n(lat: float, lng: float) -> Tuple[float, float]:
        """Convert WGS-84 geodetic coordinates to UTM Zone 43N Easting and Northing (meters)."""
        return wgs84_to_utm43n(lat, lng)

    @staticmethod
    def unproject_from_utm43n(easting: float, northing: float) -> Tuple[float, float]:
        """Convert UTM Zone 43N Easting/Northing back to WGS-84 (lat, lng)."""
        return utm43n_to_wgs84(easting, northing)

    @staticmethod
    def compute_distance_meters(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """Compute metric distance using projected UTM Zone 43N coordinates."""
        e1, n1 = wgs84_to_utm43n(lat1, lng1)
        e2, n2 = wgs84_to_utm43n(lat2, lng2)
        return float(math.hypot(e2 - e1, n2 - n1))

    @staticmethod
    def generate_circular_buffer_geojson(
        lat: float, lng: float, radius_meters: float, num_points: int = 36
    ) -> Dict[str, Any]:
        """
        Generate an RFC 7946 polygon representing a circular buffer around (lat, lng).
        Calculates buffer in projected UTM 43N space to prevent spherical distortion.
        """
        center_e, center_n = wgs84_to_utm43n(lat, lng)
        ring_coords: List[List[float]] = []

        # Counter-Clockwise winding (exterior ring)
        for i in range(num_points):
            angle = (2.0 * math.pi * i) / num_points
            e = center_e + radius_meters * math.cos(angle)
            n = center_n + radius_meters * math.sin(angle)
            pt_lat, pt_lng = utm43n_to_wgs84(e, n)
            ring_coords.append([round(pt_lng, 6), round(pt_lat, 6)])

        # RFC 7946 closure: first coordinate matches last
        ring_coords.append(ring_coords[0])

        return {
            "type": "Polygon",
            "coordinates": [ring_coords],
        }
