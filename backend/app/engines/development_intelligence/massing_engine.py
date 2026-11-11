"""
Phase 07.3 — Conceptual 3D Massing & Spatial Geometry Engine.
Generates deterministic 3D building block geometries, setback envelopes, and open space polygons
projected between WGS-84 (EPSG:4326) and UTM Zone 43N (EPSG:32643) for MapLibre fill-extrusion visualization.
"""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, List, Optional, Tuple

from backend.app.engines.geospatial.coordinate_transform import (
    SQ_METERS_PER_ACRE,
    utm43n_to_wgs84,
    wgs84_to_utm43n,
)
from .schemas import (
    BuildingBlockMassing,
    BuildingTypologyEnum,
    MassingBlockType,
    ScenarioMassingGeoJSONResponse,
    SetbackRequirements,
)

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════
# 1. GEODETIC PROJECTION & GEOMETRY HELPERS
# ═══════════════════════════════════════════════════════════════════════

def create_canonical_parcel_polygon_utm(
    center_lat: float,
    center_lng: float,
    area_sqm: float,
    aspect_ratio: float = 1.25,
) -> List[Tuple[float, float]]:
    """
    Generate a rectangular parcel boundary in UTM 43N coordinates (meters)
    centered around the given WGS-84 location for parcels lacking certified cadastral rings.
    """
    cx, cy = wgs84_to_utm43n(center_lat, center_lng)
    # Area = W * L, where L = W * aspect_ratio -> W = sqrt(Area / aspect_ratio)
    width = math.sqrt(area_sqm / aspect_ratio)
    length = width * aspect_ratio

    hw = width / 2.0
    hl = length / 2.0

    # Counter-clockwise closed ring in UTM (Easting, Northing)
    return [
        (cx - hw, cy - hl),
        (cx + hw, cy - hl),
        (cx + hw, cy + hl),
        (cx - hw, cy + hl),
        (cx - hw, cy - hl),
    ]


def convert_wgs84_ring_to_utm(ring_wgs84: List[List[float]]) -> List[Tuple[float, float]]:
    """
    Convert GeoJSON ring [[lng, lat], ...] to UTM 43N [(easting, northing), ...].
    """
    utm_ring = []
    for pt in ring_wgs84:
        lng, lat = pt[0], pt[1]
        e, n = wgs84_to_utm43n(lat, lng)
        utm_ring.append((e, n))
    return utm_ring


def convert_utm_ring_to_wgs84(ring_utm: List[Tuple[float, float]]) -> List[List[float]]:
    """
    Convert UTM 43N [(easting, northing), ...] back to GeoJSON ring [[lng, lat], ...].
    """
    wgs84_ring = []
    for e, n in ring_utm:
        lat, lng = utm43n_to_wgs84(e, n)
        wgs84_ring.append([round(lng, 6), round(lat, 6)])
    return wgs84_ring


def compute_utm_polygon_bounds(ring_utm: List[Tuple[float, float]]) -> Tuple[float, float, float, float]:
    """Return (min_x, min_y, max_x, max_y) for a UTM ring."""
    xs = [pt[0] for pt in ring_utm]
    ys = [pt[1] for pt in ring_utm]
    return min(xs), min(ys), max(xs), max(ys)


# ═══════════════════════════════════════════════════════════════════════
# 2. MASSING GENERATOR CLASS
# ═══════════════════════════════════════════════════════════════════════

class Conceptual3DMassingEngine:
    """
    Generates compliant 3D massing building blocks within statutory setback envelopes.
    """

    def generate_massing(
        self,
        parcel_id: str,
        scenario_id: str,
        center_lat: float,
        center_lng: float,
        gross_plot_area_sqm: float,
        net_plot_area_sqm: float,
        setbacks: SetbackRequirements,
        blocks_data: List[Dict[str, Any]],
        existing_geojson_polygon: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[BuildingBlockMassing], ScenarioMassingGeoJSONResponse]:
        """
        Synthesize building block footprints and produce MapLibre GeoJSON extrusions.

        Args:
            parcel_id: Target parcel identifier.
            scenario_id: Development scenario identifier.
            center_lat: Centroid latitude.
            center_lng: Centroid longitude.
            gross_plot_area_sqm: Gross area in square meters.
            net_plot_area_sqm: Net area after statutory deductions.
            setbacks: Front, rear, and side setback distances in meters.
            blocks_data: Specifications of blocks (name, type, floors, height_m, plate_sqm, bua_sqm, typology, color).
            existing_geojson_polygon: Optional real cadastral GeoJSON polygon.

        Returns:
            Tuple of (List[BuildingBlockMassing], ScenarioMassingGeoJSONResponse).
        """
        # 1. Establish parcel polygon in UTM 43N meters
        if existing_geojson_polygon and existing_geojson_polygon.get("coordinates"):
            try:
                coords = existing_geojson_polygon["coordinates"]
                ring = coords[0] if isinstance(coords[0][0], list) else coords
                utm_parcel_ring = convert_wgs84_ring_to_utm(ring)
            except Exception as e:
                logger.warning(f"Error parsing existing parcel GeoJSON: {e}. Falling back to canonical parcel.")
                utm_parcel_ring = create_canonical_parcel_polygon_utm(
                    center_lat, center_lng, gross_plot_area_sqm
                )
        else:
            utm_parcel_ring = create_canonical_parcel_polygon_utm(
                center_lat, center_lng, gross_plot_area_sqm
            )

        min_x, min_y, max_x, max_y = compute_utm_polygon_bounds(utm_parcel_ring)
        cx = (min_x + max_x) / 2.0
        cy = (min_y + max_y) / 2.0
        plot_w = max_x - min_x
        plot_h = max_y - min_y

        # 2. Derive buildable envelope within statutory setbacks
        front_sb = setbacks.front_setback_m
        rear_sb = setbacks.rear_setback_m
        side_sb_1 = setbacks.side_setback_1_m
        side_sb_2 = setbacks.side_setback_2_m

        env_min_x = min_x + side_sb_1
        env_max_x = max_x - side_sb_2
        env_min_y = min_y + front_sb  # Front setback along south/road face
        env_max_y = max_y - rear_sb

        # Guard against zero or negative envelope on narrow plots
        if env_max_x <= env_min_x:
            env_min_x = min_x + 3.0
            env_max_x = max_x - 3.0
        if env_max_y <= env_min_y:
            env_min_y = min_y + 3.0
            env_max_y = max_y - 3.0

        env_w = max(10.0, env_max_x - env_min_x)
        env_h = max(10.0, env_max_y - env_min_y)

        # Setback ring in UTM and WGS-84
        setback_ring_utm = [
            (env_min_x, env_min_y),
            (env_max_x, env_min_y),
            (env_max_x, env_max_y),
            (env_min_x, env_max_y),
            (env_min_x, env_min_y),
        ]
        setback_ring_wgs84 = convert_utm_ring_to_wgs84(setback_ring_utm)

        # 3. Create Open Space / RG Polygon (10% of net plot placed in open setback pocket)
        rg_area_target = net_plot_area_sqm * 0.10
        rg_w = min(env_w * 0.45, math.sqrt(rg_area_target * 1.5))
        rg_h = rg_area_target / max(5.0, rg_w)
        # Place RG along north-east or edge of parcel
        rg_min_x = min_x + 1.0
        rg_min_y = max_y - rg_h - 1.0
        open_space_ring_utm = [
            (rg_min_x, rg_min_y),
            (rg_min_x + rg_w, rg_min_y),
            (rg_min_x + rg_w, rg_min_y + rg_h),
            (rg_min_x, rg_min_y + rg_h),
            (rg_min_x, rg_min_y),
        ]
        open_space_ring_wgs84 = convert_utm_ring_to_wgs84(open_space_ring_utm)

        # 4. Position building blocks within the buildable envelope
        num_blocks = len(blocks_data)
        building_blocks: List[BuildingBlockMassing] = []
        geojson_features: List[Dict[str, Any]] = []

        # Spacing constants per NBC 2016 Part 4 Fire Safety
        fire_separation_m = 9.0 if num_blocks > 1 else 0.0

        if num_blocks == 1:
            # Single block (e.g. logistics shed or single apartment tower)
            b_info = blocks_data[0]
            plate_sqm = b_info.get("footprint_sqm", 800.0)
            aspect = b_info.get("aspect_ratio", 1.3)
            bw = min(env_w * 0.90, math.sqrt(plate_sqm / aspect))
            bl = plate_sqm / max(1.0, bw)
            # Center in envelope
            bx = env_min_x + (env_w - bw) / 2.0
            by = env_min_y + (env_h - bl) / 2.0

            block_rings_utm = [[
                (bx, by),
                (bx + bw, by),
                (bx + bw, by + bl),
                (bx, by + bl),
                (bx, by),
            ]]
            block_positions = [(bx, by, bw, bl)]

        elif num_blocks == 2:
            # Dual block layout: placed side by side along the major axis
            block_positions = []
            if env_w >= env_h:
                # Place horizontally
                avail_w_per_block = (env_w - fire_separation_m) / 2.0
                for i, b_info in enumerate(blocks_data):
                    plate_sqm = b_info.get("footprint_sqm", 700.0)
                    bw = min(avail_w_per_block * 0.88, math.sqrt(plate_sqm))
                    bl = plate_sqm / max(1.0, bw)
                    bl = min(env_h * 0.85, bl)
                    bx = env_min_x + i * (avail_w_per_block + fire_separation_m) + (avail_w_per_block - bw) / 2.0
                    by = env_min_y + (env_h - bl) / 2.0
                    block_positions.append((bx, by, bw, bl))
            else:
                # Place vertically
                avail_h_per_block = (env_h - fire_separation_m) / 2.0
                for i, b_info in enumerate(blocks_data):
                    plate_sqm = b_info.get("footprint_sqm", 700.0)
                    bl = min(avail_h_per_block * 0.88, math.sqrt(plate_sqm))
                    bw = plate_sqm / max(1.0, bl)
                    bw = min(env_w * 0.85, bw)
                    bx = env_min_x + (env_w - bw) / 2.0
                    by = env_min_y + i * (avail_h_per_block + fire_separation_m) + (avail_h_per_block - bl) / 2.0
                    block_positions.append((bx, by, bw, bl))

        else:
            # 3 or more blocks: 2x2 grid or linear layout
            cols = 2
            rows = math.ceil(num_blocks / cols)
            avail_w = (env_w - (cols - 1) * fire_separation_m) / cols
            avail_h = (env_h - (rows - 1) * fire_separation_m) / rows

            block_positions = []
            for i, b_info in enumerate(blocks_data):
                col = i % cols
                row = i // cols
                plate_sqm = b_info.get("footprint_sqm", 600.0)
                bw = min(avail_w * 0.85, math.sqrt(plate_sqm))
                bl = min(avail_h * 0.85, plate_sqm / max(1.0, bw))
                bx = env_min_x + col * (avail_w + fire_separation_m) + (avail_w - bw) / 2.0
                by = env_min_y + row * (avail_h + fire_separation_m) + (avail_h - bl) / 2.0
                block_positions.append((bx, by, bw, bl))

        # 5. Build BuildingBlockMassing and GeoJSON Features
        for idx, (bx, by, bw, bl) in enumerate(block_positions):
            b_info = blocks_data[idx]
            block_id = b_info.get("block_id", f"{scenario_id}_b{idx+1}")
            block_name = b_info.get("block_name", f"Building Block {idx+1}")
            block_type = b_info.get("block_type", MassingBlockType.TOWER)
            floor_count = int(b_info.get("floor_count", 15))
            f2f = float(b_info.get("floor_to_floor_height_m", 3.10))
            height_m = round(floor_count * f2f, 2)
            base_elevation = float(b_info.get("base_elevation_m", 0.0))
            color_hex = b_info.get("color_hex", "#2563EB")
            typology = b_info.get("typology", BuildingTypologyEnum.RESIDENTIAL_STANDARD)
            efficiency = float(b_info.get("efficiency_pct", 78.0))

            footprint_sqm = round(bw * bl, 2)
            footprint_sqft = round(footprint_sqm * 10.7639, 2)
            gfa_sqm = round(footprint_sqm * floor_count, 2)
            gfa_sqft = round(gfa_sqm * 10.7639, 2)
            net_usable_sqm = round(gfa_sqm * (efficiency / 100.0), 2)

            ring_utm = [
                (bx, by),
                (bx + bw, by),
                (bx + bw, by + bl),
                (bx, by + bl),
                (bx, by),
            ]
            ring_wgs84 = convert_utm_ring_to_wgs84(ring_utm)

            massing_block = BuildingBlockMassing(
                block_id=block_id,
                block_name=block_name,
                block_type=block_type,
                floor_count=floor_count,
                floor_to_floor_height_m=f2f,
                total_height_m=height_m,
                base_elevation_m=base_elevation,
                footprint_sqm=footprint_sqm,
                footprint_sqft=footprint_sqft,
                gross_floor_area_sqm=gfa_sqm,
                gross_floor_area_sqft=gfa_sqft,
                efficiency_pct=efficiency,
                net_usable_area_sqm=net_usable_sqm,
                polygon_coordinates_wgs84=ring_wgs84,
                color_hex=color_hex,
                orientation_deg=0.0,
                notes=f"{floor_count} floors @ {f2f}m floor height. {block_type} system.",
            )
            building_blocks.append(massing_block)

            # MapLibre fill-extrusion Feature
            geojson_features.append({
                "type": "Feature",
                "id": block_id,
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [ring_wgs84],
                },
                "properties": {
                    "building_id": block_id,
                    "building_name": block_name,
                    "block_type": str(block_type),
                    "floor_count": floor_count,
                    "height_m": height_m,
                    "fill-extrusion-height": height_m,
                    "fill-extrusion-base": base_elevation,
                    "fill-extrusion-color": color_hex,
                    "fill-extrusion-opacity": 0.88,
                    "footprint_sqm": footprint_sqm,
                    "footprint_sqft": footprint_sqft,
                    "gross_floor_area_sqm": gfa_sqm,
                    "gross_floor_area_sqft": gfa_sqft,
                    "typology": str(typology),
                    "color": color_hex,
                    "is_wireframe": False,
                },
            })

        feature_collection = {
            "type": "FeatureCollection",
            "features": geojson_features,
        }

        setback_geojson = {
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [setback_ring_wgs84],
            },
            "properties": {
                "layer_type": "statutory_setback_envelope",
                "front_setback_m": front_sb,
                "rear_setback_m": rear_sb,
                "side_setback_1_m": side_sb_1,
                "side_setback_2_m": side_sb_2,
                "stroke": "#EF4444",
                "stroke-width": 2,
                "stroke-dasharray": [4, 4],
            },
        }

        open_space_geojson = {
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [open_space_ring_wgs84],
            },
            "properties": {
                "layer_type": "mandatory_recreational_ground",
                "required_rg_pct": 10.0,
                "area_sqm": round(rg_area_target, 2),
                "fill": "#22C55E",
                "fill-opacity": 0.35,
            },
        }

        massing_response = ScenarioMassingGeoJSONResponse(
            scenario_id=scenario_id,
            parcel_id=parcel_id,
            feature_collection=feature_collection,
            setback_boundary_geojson=setback_geojson,
            open_space_geojson=open_space_geojson,
            metadata={
                "parcel_id": parcel_id,
                "gross_plot_area_sqm": round(gross_plot_area_sqm, 2),
                "net_plot_area_sqm": round(net_plot_area_sqm, 2),
                "blocks_count": len(building_blocks),
                "envelope_width_m": round(env_w, 2),
                "envelope_depth_m": round(env_h, 2),
                "crs": "EPSG:4326 via UTM Zone 43N",
            },
        )

        return building_blocks, massing_response


# Global singleton
_massing_engine: Optional[Conceptual3DMassingEngine] = None


def get_massing_engine() -> Conceptual3DMassingEngine:
    """Obtain or initialize the singleton Conceptual3DMassingEngine."""
    global _massing_engine
    if _massing_engine is None:
        _massing_engine = Conceptual3DMassingEngine()
    return _massing_engine

