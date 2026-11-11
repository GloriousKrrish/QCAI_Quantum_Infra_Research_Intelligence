"""
coordinate_validator.py - Rigorous Geodetic & Coordinate Reference System Validation.

Validates:
- Coordinate Reference System (CRS) identifiers and specifications
- WGS-84 coordinate numerical validity (NaN, infinity, non-numeric guards)
- Global lat/lng bounding limits ([-90, 90] and [-180, 180])
- RFC 7946 axis order [longitude, latitude] compliance
- Regional containment within the Pune Metropolitan Region (PMRDA) boundary envelope
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from .config import PMRDA_BOUNDS, DEFAULT_GEOGRAPHIC_CRS


def normalize_crs_urn(crs_input: Optional[Union[str, Dict[str, Any]]]) -> str:
    """Normalize arbitrary CRS representations to standard EPSG code string."""
    if crs_input is None:
        return DEFAULT_GEOGRAPHIC_CRS

    if isinstance(crs_input, dict):
        props = crs_input.get("properties", {})
        name = props.get("name", "")
        if "4326" in name or "CRS84" in name:
            return "EPSG:4326"
        if "32643" in name:
            return "EPSG:32643"
        return name or DEFAULT_GEOGRAPHIC_CRS

    s = str(crs_input).strip().upper()
    if "4326" in s or "WGS84" in s or "CRS84" in s:
        return "EPSG:4326"
    if "32643" in s or "UTM 43N" in s:
        return "EPSG:32643"
    return str(crs_input).strip()


def validate_single_coordinate(
    lng: float,
    lat: float,
    check_pmrda_bounds: bool = True,
) -> Tuple[bool, Optional[str]]:
    """
    Validate a single (lng, lat) pair per RFC 7946 ordering.
    """
    if not isinstance(lng, (int, float)) or not isinstance(lat, (int, float)):
        return False, "Coordinate components must be numeric numbers."

    if math.isnan(lng) or math.isnan(lat) or math.isinf(lng) or math.isinf(lat):
        return False, "Coordinate values cannot be NaN or Infinite."

    if not (-180.0 <= lng <= 180.0):
        return False, f"Longitude {lng} is outside valid range [-180.0, 180.0]."

    if not (-90.0 <= lat <= 90.0):
        return False, f"Latitude {lat} is outside valid range [-90.0, 90.0]."

    if check_pmrda_bounds:
        if not (PMRDA_BOUNDS["min_lat"] <= lat <= PMRDA_BOUNDS["max_lat"]) or not (
            PMRDA_BOUNDS["min_lng"] <= lng <= PMRDA_BOUNDS["max_lng"]
        ):
            return (
                False,
                f"Coordinates ({lat:.4f}° N, {lng:.4f}° E) lie outside the PMRDA envelope "
                f"[{PMRDA_BOUNDS['min_lat']}..{PMRDA_BOUNDS['max_lat']}° N, "
                f"{PMRDA_BOUNDS['min_lng']}..{PMRDA_BOUNDS['max_lng']}° E].",
            )

    return True, None


def check_coordinates_in_pmrda(coordinates: List[Any], geom_type: str) -> Tuple[int, int]:
    """
    Counts total points and how many fall within the PMRDA regional envelope.
    Returns (inside_count, total_count).
    """
    points: List[Tuple[float, float]] = []

    def _extract_points(c: Any) -> None:
        if not isinstance(c, (list, tuple)):
            return
        if len(c) >= 2 and isinstance(c[0], (int, float)) and isinstance(c[1], (int, float)):
            points.append((float(c[0]), float(c[1])))
        else:
            for item in c:
                _extract_points(item)

    _extract_points(coordinates)

    if not points:
        return 0, 0

    inside_count = 0
    for lng, lat in points:
        if (
            PMRDA_BOUNDS["min_lat"] <= lat <= PMRDA_BOUNDS["max_lat"]
            and PMRDA_BOUNDS["min_lng"] <= lng <= PMRDA_BOUNDS["max_lng"]
        ):
            inside_count += 1

    return inside_count, len(points)
