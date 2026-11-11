"""
format_adapters.py - Multi-Format Geospatial Data Ingestion Adapters.

Supports parsing and normalized Feature extraction for:
- RFC 7946 GeoJSON (FeatureCollection, Feature, Geometry)
- Delimited CSV (Latitude/Longitude and Easting/Northing autodetection)
- KML (Placemarks, Polygons, LineStrings, Points via pure-Python ElementTree)
- Shapefile ZIP Archives (Pure-Python .shp geometry parser without external C libraries)
"""

from __future__ import annotations

import csv
import io
import json
import struct
import uuid
import xml.etree.ElementTree as ET
import zipfile
from typing import Any, Dict, List, Optional, Tuple

from .schemas import (
    ExtendedVerificationStatus,
    FeatureRecord,
    GeometryTypeEnum,
)
from .geometry_validator import validate_geometry


class FormatAdapters:
    """Dispatches raw file bytes to appropriate format parser."""

    @staticmethod
    def parse_geojson(
        content_bytes: bytes,
        dataset_id: str,
        version_id: str,
        provenance_tier: ExtendedVerificationStatus,
    ) -> List[FeatureRecord]:
        """Parses RFC 7946 GeoJSON into standardized FeatureRecord list."""
        data = json.loads(content_bytes.decode("utf-8-sig"))
        features_list: List[FeatureRecord] = []

        raw_features = []
        if isinstance(data, dict):
            if data.get("type") == "FeatureCollection":
                raw_features = data.get("features", [])
            elif data.get("type") == "Feature":
                raw_features = [data]
            elif "type" in data and "coordinates" in data:
                # Bare geometry
                raw_features = [{"type": "Feature", "geometry": data, "properties": {}}]
        elif isinstance(data, list):
            raw_features = data

        for idx, feat in enumerate(raw_features):
            fid = feat.get("id") or f"{dataset_id}_{idx+1}"
            geom = feat.get("geometry", {})
            props = feat.get("properties") or {}

            # Validate geometry
            is_valid, _, cleaned_geom, bbox, _ = validate_geometry(geom, check_pmrda_bounds=False)

            feat_name = (
                props.get("name")
                or props.get("title")
                or props.get("NAME")
                or props.get("id")
                or f"Feature #{idx+1}"
            )
            feat_type = props.get("type") or props.get("building") or props.get("amenity") or cleaned_geom.get("type")

            features_list.append(FeatureRecord(
                feature_id=str(fid),
                dataset_id=dataset_id,
                version_id=version_id,
                feature_name=str(feat_name),
                feature_type=str(feat_type),
                geometry=cleaned_geom,
                properties=props,
                bbox=bbox,
                provenance_tier=provenance_tier,
                is_valid=is_valid,
            ))

        return features_list

    @staticmethod
    def parse_csv(
        content_bytes: bytes,
        dataset_id: str,
        version_id: str,
        provenance_tier: ExtendedVerificationStatus,
    ) -> List[FeatureRecord]:
        """Parses CSV text into Point FeatureRecord list with coordinate autodetection."""
        text = content_bytes.decode("utf-8-sig", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            return []

        fieldnames_lower = {fn.strip().lower(): fn for fn in reader.fieldnames}

        # Search for latitude / longitude columns
        lat_col = None
        lng_col = None
        for cand in ["latitude", "lat", "y", "location_lat", "point_y"]:
            if cand in fieldnames_lower:
                lat_col = fieldnames_lower[cand]
                break

        for cand in ["longitude", "lng", "lon", "long", "x", "location_lng", "point_x"]:
            if cand in fieldnames_lower:
                lng_col = fieldnames_lower[cand]
                break

        if not lat_col or not lng_col:
            raise ValueError(
                f"CSV must contain recognizable latitude/longitude columns. Found: {reader.fieldnames}"
            )

        features: List[FeatureRecord] = []
        for idx, row in enumerate(reader):
            try:
                lat_val = float(row[lat_col])
                lng_val = float(row[lng_col])
            except (ValueError, TypeError):
                continue

            geom = {"type": "Point", "coordinates": [lng_val, lat_val]}
            is_valid, _, cleaned_geom, bbox, _ = validate_geometry(geom, check_pmrda_bounds=False)

            fid = (
                row.get("id")
                or row.get("ID")
                or row.get("code")
                or f"{dataset_id}_csv_{idx+1}"
            )
            fname = (
                row.get("name")
                or row.get("NAME")
                or row.get("title")
                or f"CSV Record #{idx+1}"
            )
            ftype = row.get("category") or row.get("type") or "Point"

            features.append(FeatureRecord(
                feature_id=str(fid),
                dataset_id=dataset_id,
                version_id=version_id,
                feature_name=str(fname),
                feature_type=str(ftype),
                geometry=cleaned_geom,
                properties=dict(row),
                bbox=bbox,
                provenance_tier=provenance_tier,
                is_valid=is_valid,
            ))

        return features

    @staticmethod
    def parse_kml(
        content_bytes: bytes,
        dataset_id: str,
        version_id: str,
        provenance_tier: ExtendedVerificationStatus,
    ) -> List[FeatureRecord]:
        """Parses KML Placemarks (Points, LineStrings, Polygons) into FeatureRecord list."""
        root = ET.fromstring(content_bytes)
        features: List[FeatureRecord] = []

        # Remove XML namespace prefix if present
        def strip_ns(tag: str) -> str:
            return tag.split("}")[-1] if "}" in tag else tag

        placemark_idx = 0
        for elem in root.iter():
            if strip_ns(elem.tag).lower() == "placemark":
                placemark_idx += 1
                name = None
                desc = None
                geom = None
                props: Dict[str, Any] = {}

                for child in elem:
                    ctag = strip_ns(child.tag).lower()
                    if ctag == "name":
                        name = child.text
                    elif ctag == "description":
                        desc = child.text
                    elif ctag == "point":
                        coords_txt = child.find(".//{*}coordinates")
                        if coords_txt is None:
                            coords_txt = child.find(".//coordinates")
                        if coords_txt is not None and coords_txt.text:
                            parts = [p.strip() for p in coords_txt.text.strip().split(",")]
                            if len(parts) >= 2:
                                geom = {"type": "Point", "coordinates": [float(parts[0]), float(parts[1])]}
                    elif ctag == "linestring":
                        coords_txt = child.find(".//{*}coordinates") or child.find(".//coordinates")
                        if coords_txt is not None and coords_txt.text:
                            line_pts = []
                            for pt_str in coords_txt.text.strip().split():
                                parts = [p.strip() for p in pt_str.split(",")]
                                if len(parts) >= 2:
                                    line_pts.append([float(parts[0]), float(parts[1])])
                            if len(line_pts) >= 2:
                                geom = {"type": "LineString", "coordinates": line_pts}
                    elif ctag == "polygon":
                        coords_txt = child.find(".//{*}coordinates") or child.find(".//coordinates")
                        if coords_txt is not None and coords_txt.text:
                            poly_pts = []
                            for pt_str in coords_txt.text.strip().split():
                                parts = [p.strip() for p in pt_str.split(",")]
                                if len(parts) >= 2:
                                    poly_pts.append([float(parts[0]), float(parts[1])])
                            if len(poly_pts) >= 3:
                                geom = {"type": "Polygon", "coordinates": [poly_pts]}

                if geom:
                    if desc:
                        props["description"] = desc
                    fid = f"{dataset_id}_kml_{placemark_idx}"
                    is_valid, _, cleaned_geom, bbox, _ = validate_geometry(geom, check_pmrda_bounds=False)
                    features.append(FeatureRecord(
                        feature_id=fid,
                        dataset_id=dataset_id,
                        version_id=version_id,
                        feature_name=name or f"Placemark #{placemark_idx}",
                        feature_type=geom.get("type"),
                        geometry=cleaned_geom,
                        properties=props,
                        bbox=bbox,
                        provenance_tier=provenance_tier,
                        is_valid=is_valid,
                    ))

        return features

    @staticmethod
    def parse_shapefile_zip(
        content_bytes: bytes,
        dataset_id: str,
        version_id: str,
        provenance_tier: ExtendedVerificationStatus,
    ) -> List[FeatureRecord]:
        """
        Pure-Python Shapefile (.shp/.dbf) parser from a ZIP stream.
        Decodes ESRI Shapefile binary specifications (Shape Type 1=Point, 3=PolyLine, 5=Polygon).
        """
        features: List[FeatureRecord] = []
        with zipfile.ZipFile(io.BytesIO(content_bytes)) as zf:
            shp_name = next((name for name in zf.namelist() if name.lower().endswith(".shp")), None)
            if not shp_name:
                raise ValueError("ZIP archive does not contain a .shp file.")

            shp_bytes = zf.read(shp_name)

        # Parse ESRI Header (100 bytes)
        if len(shp_bytes) < 100:
            raise ValueError("Corrupt or incomplete Shapefile header.")

        file_code, = struct.unpack(">i", shp_bytes[0:4])
        if file_code != 9994:
            raise ValueError(f"Invalid Shapefile signature (expected 9994, got {file_code}).")

        shape_type, = struct.unpack("<i", shp_bytes[32:36])

        # Record reading loop
        offset = 100
        total_len = len(shp_bytes)
        record_idx = 0

        while offset < total_len:
            if offset + 8 > total_len:
                break
            rec_num, content_len = struct.unpack(">ii", shp_bytes[offset:offset+8])
            rec_bytes_len = content_len * 2
            rec_data_start = offset + 8
            rec_data_end = rec_data_start + rec_bytes_len
            if rec_data_end > total_len:
                break

            rec_data = shp_bytes[rec_data_start:rec_data_end]
            offset = rec_data_end
            record_idx += 1

            if len(rec_data) < 4:
                continue
            rec_shape_type, = struct.unpack("<i", rec_data[0:4])

            geom = None
            if rec_shape_type == 1:  # Point
                x, y = struct.unpack("<dd", rec_data[4:20])
                geom = {"type": "Point", "coordinates": [x, y]}

            elif rec_shape_type in (3, 5):  # 3 = PolyLine, 5 = Polygon
                box = struct.unpack("<4d", rec_data[4:36])
                num_parts, num_points = struct.unpack("<2i", rec_data[36:44])
                parts = struct.unpack(f"<{num_parts}i", rec_data[44:44 + num_parts * 4])
                pts_offset = 44 + num_parts * 4
                raw_points = struct.unpack(f"<{num_points * 2}d", rec_data[pts_offset:pts_offset + num_points * 16])

                all_pts = [[raw_points[i * 2], raw_points[i * 2 + 1]] for i in range(num_points)]
                rings = []
                for p_idx in range(num_parts):
                    start_idx = parts[p_idx]
                    end_idx = parts[p_idx + 1] if p_idx + 1 < num_parts else num_points
                    rings.append(all_pts[start_idx:end_idx])

                if rec_shape_type == 3:
                    geom = {"type": "LineString", "coordinates": rings[0]} if len(rings) == 1 else {"type": "MultiLineString", "coordinates": rings}
                else:
                    geom = {"type": "Polygon", "coordinates": rings}

            if geom:
                is_valid, _, cleaned_geom, bbox, _ = validate_geometry(geom, check_pmrda_bounds=False)
                features.append(FeatureRecord(
                    feature_id=f"{dataset_id}_shp_{record_idx}",
                    dataset_id=dataset_id,
                    version_id=version_id,
                    feature_name=f"Feature #{record_idx}",
                    feature_type=cleaned_geom.get("type"),
                    geometry=cleaned_geom,
                    properties={"record_number": rec_num},
                    bbox=bbox,
                    provenance_tier=provenance_tier,
                    is_valid=is_valid,
                ))

        return features

    @classmethod
    def parse_file(
        cls,
        content_bytes: bytes,
        file_name: str,
        dataset_id: str,
        version_id: str,
        provenance_tier: ExtendedVerificationStatus,
    ) -> List[FeatureRecord]:
        """Universal parser dispatch based on filename extension."""
        fname = file_name.lower()
        if fname.endswith(".geojson") or fname.endswith(".json"):
            return cls.parse_geojson(content_bytes, dataset_id, version_id, provenance_tier)
        elif fname.endswith(".csv"):
            return cls.parse_csv(content_bytes, dataset_id, version_id, provenance_tier)
        elif fname.endswith(".kml"):
            return cls.parse_kml(content_bytes, dataset_id, version_id, provenance_tier)
        elif fname.endswith(".zip"):
            return cls.parse_shapefile_zip(content_bytes, dataset_id, version_id, provenance_tier)
        else:
            # Fallback attempt as GeoJSON
            try:
                return cls.parse_geojson(content_bytes, dataset_id, version_id, provenance_tier)
            except Exception:
                raise ValueError(f"Unsupported file format for '{file_name}'. Supported: GeoJSON, CSV, KML, Shapefile ZIP.")
