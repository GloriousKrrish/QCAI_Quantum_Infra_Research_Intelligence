# QUANTUM ESTATE X
## PHASE 07.3 — 3D MASSING ENGINE & MAPLIBRE INTEGRATION
### Geodetic Projections, Setback Envelopes, and WebGL Extrusions

---

## 1. Geodetic Coordinate Systems & Projections

All geographic and metric coordinate transformations are governed by `backend/app/engines/geospatial/coordinate_transform.py`:

```
                 WGS-84 (EPSG:4326)
            [Longitude, Latitude in degrees]
                         │   ▲
     wgs84_to_utm43n()   │   │  utm43n_to_wgs84()
                         ▼   │
              UTM Zone 43N (EPSG:32643)
              [Easting, Northing in meters]
```

### 1.1 Why UTM Zone 43N for Pune
Pune Metropolitan Region lies between longitude $73^\circ 30'\text{ E}$ and $74^\circ 45'\text{ E}$, falling entirely inside Universal Transverse Mercator Zone 43N ($72^\circ\text{ E}$ to $78^\circ\text{ E}$ with Central Meridian $75^\circ\text{ E}$). 

Working in projected metric Cartesian coordinates allows:
- Insetting parcel boundary polygons by exact physical statutory setbacks (e.g. $4.5\text{ m}$, $6.0\text{ m}$, $9.0\text{ m}$) without latitude-dependent spherical distortions.
- Guaranteeing minimum $6.0\text{ m}$ to $9.0\text{ m}$ fire tender driveway spacing between towers per NBC 2016 Part 4.
- Calculating exact horizontal building block footprints ($m^2$) using the surveyor's shoelace formula.

---

## 2. Setback Envelope Insetting Algorithm

1. Parcel boundary vertices are projected to UTM Zone 43N meters $[x_i, y_i]$.
2. The bounding box $[x_{\min}, y_{\min}, x_{\max}, y_{\max}]$ and centroid $(c_x, c_y)$ are computed.
3. The buildable setback envelope is established by applying directional margins:
   - Front boundary (road frontage): $y_{\min} + \text{Setback}_{\text{front}}$
   - Rear boundary: $y_{\max} - \text{Setback}_{\text{rear}}$
   - Side boundaries: $x_{\min} + \text{Setback}_{\text{side1}}$ and $x_{\max} - \text{Setback}_{\text{side2}}$
4. The resulting metric setback ring is projected back to WGS-84 $[\text{lng}, \text{lat}]$ coordinates and emitted as a dedicated GeoJSON line layer with a red dashed styling (`#EF4444`, dasharray `[3, 2]`).

---

## 3. MapLibre GL 3D Extrusion Specification

The massing engine outputs a standard RFC 7946 GeoJSON `FeatureCollection` rendered natively by MapLibre GL using a `fill-extrusion` layer.

### 3.1 Feature Properties Schema
```json
{
  "type": "Feature",
  "id": "scen_98df31c0_t1",
  "properties": {
    "building_id": "scen_98df31c0_t1",
    "building_name": "Tower A",
    "block_type": "TOWER",
    "floor_count": 20,
    "height_m": 62.0,
    "fill-extrusion-height": 62.0,
    "fill-extrusion-base": 0.0,
    "fill-extrusion-color": "#2563EB",
    "fill-extrusion-opacity": 0.90,
    "footprint_sqm": 750.0,
    "footprint_sqft": 8072.9,
    "gross_floor_area_sqm": 15000.0,
    "gross_floor_area_sqft": 161458.5,
    "typology": "RESIDENTIAL_STANDARD",
    "color": "#2563EB"
  },
  "geometry": {
    "type": "Polygon",
    "coordinates": [[[73.8562, 18.5201], [73.8566, 18.5201], ...]]
  }
}
```

### 3.2 MapLibre Layer Definition
```typescript
map.addLayer({
  id: "massing-blocks-layer",
  type: "fill-extrusion",
  source: "massing-blocks-source",
  paint: {
    "fill-extrusion-color": ["coalesce", ["get", "fill-extrusion-color"], "#2563EB"],
    "fill-extrusion-height": ["coalesce", ["get", "fill-extrusion-height"], 15],
    "fill-extrusion-base": ["coalesce", ["get", "fill-extrusion-base"], 0],
    "fill-extrusion-opacity": 0.90,
  },
});
```

### 3.3 Visual Layers Hierarchy
1. **Basemap**: Carto Positron Light raster tiles.
2. **Recreational Ground (RG) Fill**: Green polygon (`#22C55E`, 35% opacity) showing mandatory 10% open space on ground.
3. **Statutory Setback Envelope**: Dashed red boundary (`#EF4444`) showing maximum developable envelope.
4. **3D Building Massing**: Extruded volumetric blocks colored according to typology (`fill-extrusion`).
5. **Interactive Hover Tooltip**: Dynamic DOM HUD displaying block height, floors, footprint, and BUA.

