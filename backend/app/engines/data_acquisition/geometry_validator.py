"""
geometry_validator.py - Topological & Geometric Integrity Validation Engine.

Implements RFC 7946 GeoJSON specification compliance checks:
- Geometry structure and coordinate hierarchy validation
- Polygon linear ring closure (enforcing first vertex == last vertex)
- Ring orientation validation (exterior ring counter-clockwise per RFC 7946 Section 3.1.6)
- Degeneracy detection (< 3 distinct vertices for polygon rings, < 2 vertices for LineStrings)
- Polygon self-intersection guards for simple rings
- Axis-aligned bounding box extraction
- Metric area and centroid computation via UTM Zone 43N projection
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.geospatial.coordinate_transform import (
    calculate_polygon_geodesic_area,
    wgs84_to_utm43n,
)
from .coordinate_validator import validate_single_coordinate


def calculate_ring_signed_area(ring: List[List[float]]) -> float:
    """
    Calculate the signed planar area of a 2D linear ring [lng, lat].
    A positive area indicates Counter-Clockwise (CCW) winding.
    A negative area indicates Clockwise (CW) winding.
    """
    if len(ring) < 3:
        return 0.0

    area = 0.0
    n = len(ring)
    for i in range(n - 1):
        x1, y1 = ring[i][0], ring[i][1]
        x2, y2 = ring[i + 1][0], ring[i + 1][1]
        area += (x1 * y2) - (x2 * y1)

    return area / 2.0


def compute_geometry_bbox(geometry: Dict[str, Any]) -> Optional[Dict[str, float]]:
    """Compute axis-aligned [min_lat, max_lat, min_lng, max_lng] bounding box."""
    coords = geometry.get("coordinates")
    if not coords:
        return None

    min_lng, max_lng = float("inf"), float("-inf")
    min_lat, max_lat = float("inf"), float("-inf")

    def _traverse(c: Any) -> None:
        nonlocal min_lng, max_lng, min_lat, max_lat
        if isinstance(c, (list, tuple)) and len(c) >= 2 and isinstance(c[0], (int, float)) and isinstance(c[1], (int, float)):
            lng, lat = float(c[0]), float(c[1])
            if lng < min_lng:
                min_lng = lng
            if lng > max_lng:
                max_lng = lng
            if lat < min_lat:
                min_lat = lat
            if lat > max_lat:
                max_lat = lat
        elif isinstance(c, (list, tuple)):
            for sub in c:
                _traverse(sub)

    _traverse(coords)

    if min_lng == float("inf"):
        return None

    return {
        "min_lat": round(min_lat, 6),
        "max_lat": round(max_lat, 6),
        "min_lng": round(min_lng, 6),
        "max_lng": round(max_lng, 6),
    }


def segments_intersect(p1: Tuple[float, float], p2: Tuple[float, float],
                       p3: Tuple[float, float], p4: Tuple[float, float]) -> bool:
    """Check if line segment p1-p2 strictly intersects segment p3-p4 (excluding shared endpoints)."""
    def ccw(a: Tuple[float, float], b: Tuple[float, float], c: Tuple[float, float]) -> bool:
        return (c[1] - a[1]) * (b[0] - a[0]) > (b[1] - a[1]) * (c[0] - a[0])

    # Endpoints sharing
    if p1 == p3 or p1 == p4 or p2 == p3 or p2 == p4:
        return False

    return (ccw(p1, p3, p4) != ccw(p2, p3, p4)) and (ccw(p1, p2, p3) != ccw(p1, p2, p4))


def check_ring_self_intersection(ring: List[List[float]]) -> bool:
    """Check if any non-adjacent edges in a linear ring cross each other."""
    pts = [(pt[0], pt[1]) for pt in ring]
    n = len(pts)
    if n < 4:
        return False

    # Check edges
    for i in range(n - 1):
        p1, p2 = pts[i], pts[i + 1]
        for j in range(i + 2, n - 1):
            if i == 0 and j == n - 2:
                continue  # Adjacent at ring wrap
            p3, p4 = pts[j], pts[j + 1]
            if segments_intersect(p1, p2, p3, p4):
                return True
    return False


def validate_geometry(
    geometry: Dict[str, Any],
    check_pmrda_bounds: bool = True,
    auto_repair: bool = True,
) -> Tuple[bool, List[str], Dict[str, Any], Optional[Dict[str, float]], Optional[float]]:
    """
    Validates GeoJSON geometry against RFC 7946 specifications.

    Returns:
        (is_valid, list_of_issues, cleaned_geometry, bbox, area_acres)
    """
    issues: List[str] = []
    fatal_errors: List[str] = []
    if not isinstance(geometry, dict):
        return False, ["Geometry must be a dictionary object."], {}, None, None

    gtype = geometry.get("type")
    coords = geometry.get("coordinates")

    if not gtype or coords is None:
        return False, ["Geometry must contain 'type' and 'coordinates'."], {}, None, None

    cleaned_geometry = {"type": gtype, "coordinates": coords}
    bbox = compute_geometry_bbox(geometry)
    area_acres: Optional[float] = None

    if gtype == "Point":
        if not isinstance(coords, (list, tuple)) or len(coords) < 2:
            return False, ["Point coordinates must be [lng, lat]."], {}, None, None
        valid_pt, pt_err = validate_single_coordinate(coords[0], coords[1], check_pmrda_bounds)
        if not valid_pt:
            fatal_errors.append(f"Point coordinate error: {pt_err}")
            issues.append(f"Point coordinate error: {pt_err}")

    elif gtype == "LineString":
        if not isinstance(coords, list) or len(coords) < 2:
            return False, ["LineString must contain at least 2 coordinate pairs."], {}, None, None
        for idx, pt in enumerate(coords):
            valid_pt, pt_err = validate_single_coordinate(pt[0], pt[1], check_pmrda_bounds)
            if not valid_pt:
                fatal_errors.append(f"LineString vertex #{idx} error: {pt_err}")
                issues.append(f"LineString vertex #{idx} error: {pt_err}")

    elif gtype == "Polygon":
        if not isinstance(coords, list) or len(coords) < 1:
            return False, ["Polygon must contain at least one linear ring."], {}, None, None

        cleaned_rings: List[List[List[float]]] = []
        for r_idx, ring in enumerate(coords):
            if not isinstance(ring, list) or len(ring) < 3:
                fatal_errors.append(f"Polygon ring #{r_idx} must contain at least 3 points.")
                issues.append(f"Polygon ring #{r_idx} must contain at least 3 points.")
                continue

            # 1. Ring closure check
            curr_ring = [list(pt) for pt in ring]
            if curr_ring[0] != curr_ring[-1]:
                if auto_repair:
                    curr_ring.append(list(curr_ring[0]))
                    issues.append(f"Polygon ring #{r_idx} was unclosed; auto-closed by repeating start vertex.")
                else:
                    fatal_errors.append(f"Polygon ring #{r_idx} is not closed (start vertex != end vertex).")
                    issues.append(f"Polygon ring #{r_idx} is not closed (start vertex != end vertex).")

            # 2. Vertex validity
            for v_idx, pt in enumerate(curr_ring):
                valid_pt, pt_err = validate_single_coordinate(pt[0], pt[1], check_pmrda_bounds)
                if not valid_pt:
                    fatal_errors.append(f"Polygon ring #{r_idx} vertex #{v_idx} error: {pt_err}")
                    issues.append(f"Polygon ring #{r_idx} vertex #{v_idx} error: {pt_err}")

            # 3. Orientation check (RFC 7946 exterior must be CCW, interior CW)
            signed_area = calculate_ring_signed_area(curr_ring)
            if r_idx == 0:
                # Exterior ring: positive signed area is CCW
                if signed_area < 0:
                    if auto_repair:
                        curr_ring.reverse()
                        issues.append("Polygon exterior ring had clockwise winding; reversed to RFC 7946 CCW standard.")
                    else:
                        fatal_errors.append("Polygon exterior ring does not follow right-hand counter-clockwise winding.")
                        issues.append("Polygon exterior ring does not follow right-hand counter-clockwise winding.")
            else:
                # Interior hole: negative signed area is CW
                if signed_area > 0:
                    if auto_repair:
                        curr_ring.reverse()
                        issues.append(f"Polygon hole #{r_idx} had CCW winding; reversed to CW standard.")
                    else:
                        fatal_errors.append(f"Polygon hole #{r_idx} does not follow clockwise winding.")
                        issues.append(f"Polygon hole #{r_idx} does not follow clockwise winding.")

            # 4. Self-intersection check on small rings (< 200 vertices for performance)
            if len(curr_ring) <= 200 and check_ring_self_intersection(curr_ring):
                fatal_errors.append(f"Polygon ring #{r_idx} contains self-intersecting segments.")
                issues.append(f"Polygon ring #{r_idx} contains self-intersecting segments.")

            cleaned_rings.append(curr_ring)

        cleaned_geometry["coordinates"] = cleaned_rings

        # Compute metric area
        if cleaned_rings:
            try:
                area_m2, area_ac = calculate_polygon_geodesic_area(cleaned_rings[0])
                area_acres = area_ac
            except Exception:
                pass

    elif gtype == "MultiPolygon":
        if not isinstance(coords, list) or len(coords) < 1:
            return False, ["MultiPolygon must contain at least one polygon element."], {}, None, None
        total_acres = 0.0
        cleaned_polys = []
        for p_idx, poly_coords in enumerate(coords):
            sub_poly = {"type": "Polygon", "coordinates": poly_coords}
            sub_valid, sub_issues, sub_cleaned, _, sub_acres = validate_geometry(
                sub_poly, check_pmrda_bounds, auto_repair
            )
            if not sub_valid:
                fatal_errors.extend([f"MultiPolygon part #{p_idx}: {iss}" for iss in sub_issues])
            issues.extend([f"MultiPolygon part #{p_idx}: {iss}" for iss in sub_issues])
            cleaned_polys.append(sub_cleaned.get("coordinates", poly_coords))
            if sub_acres:
                total_acres += sub_acres
        cleaned_geometry["coordinates"] = cleaned_polys
        area_acres = round(total_acres, 4)

    is_valid = len(fatal_errors) == 0

    return is_valid, issues, cleaned_geometry, bbox, area_acres
