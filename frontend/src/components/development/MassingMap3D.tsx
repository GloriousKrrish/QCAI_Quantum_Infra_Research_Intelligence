import React, { useEffect, useRef, useState } from "react";
import * as maplibregl from "maplibre-gl";
import maplibreWorkerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?url";
import "maplibre-gl/dist/maplibre-gl.css";

if (typeof window !== "undefined" && typeof maplibregl.setWorkerUrl === "function") {
  maplibregl.setWorkerUrl(maplibreWorkerUrl);
}
import {
  Layers,
  RotateCcw,
  Compass,
  Eye,
  EyeOff,
  Maximize2,
  Building2,
  Sparkles,
  TreePine,
  ShieldAlert,
} from "lucide-react";
import { cn } from "../../lib/utils";
import type { ScenarioMassingGeoJSONResponse, BuildingBlockMassing } from "../../lib/api";
import { DEFAULT_BASEMAP_STYLE, OSM_STANDARD_STYLE, ESRI_SATELLITE_STYLE, FALLBACK_BLANK_STYLE } from "../../lib/mapConfig";

export interface MassingMap3DProps {
  massingData: ScenarioMassingGeoJSONResponse | null;
  activeCoords: [number, number]; // [lat, lng]
  parcelGeojson?: any;
  parcelName?: string;
  verificationStatus?: string;
  selectedBlockId: string | null;
  onSelectBlock?: (blockId: string) => void;
  className?: string;
  compact?: boolean;
}

const EMPTY_FC = { type: "FeatureCollection" as const, features: [] as any[] };
const EMPTY_POLY = { type: "Feature" as const, geometry: { type: "Polygon" as const, coordinates: [] as any[] }, properties: {} };

function collectCoords(geom: any, out: [number, number][]) {
  if (!geom) return;
  if (geom.type === "FeatureCollection" && Array.isArray(geom.features)) {
    geom.features.forEach((f: any) => collectCoords(f, out));
  } else if (geom.type === "Feature" && geom.geometry) {
    collectCoords(geom.geometry, out);
  } else if (geom.type === "Polygon" && Array.isArray(geom.coordinates)) {
    geom.coordinates.forEach((ring: any[]) =>
      ring.forEach((pt: any) => {
        if (Array.isArray(pt) && pt.length >= 2 && Number.isFinite(pt[0]) && Number.isFinite(pt[1])) {
          out.push([Number(pt[0]), Number(pt[1])]);
        }
      })
    );
  } else if (geom.type === "MultiPolygon" && Array.isArray(geom.coordinates)) {
    geom.coordinates.forEach((poly: any[]) =>
      poly.forEach((ring: any[]) =>
        ring.forEach((pt: any) => {
          if (Array.isArray(pt) && pt.length >= 2 && Number.isFinite(pt[0]) && Number.isFinite(pt[1])) {
            out.push([Number(pt[0]), Number(pt[1])]);
          }
        })
      )
    );
  } else if (geom.type === "Point" && Array.isArray(geom.coordinates) && geom.coordinates.length >= 2) {
    out.push([Number(geom.coordinates[0]), Number(geom.coordinates[1])]);
  }
}

function computeGeoBounds(
  parcelGeojson: any,
  massingData: ScenarioMassingGeoJSONResponse | null
): [[number, number], [number, number]] | null {
  const pts: [number, number][] = [];
  collectCoords(parcelGeojson, pts);
  if (massingData) {
    collectCoords(massingData.setback_boundary_geojson, pts);
    collectCoords(massingData.open_space_geojson, pts);
    collectCoords(massingData.feature_collection, pts);
  }
  const valid = pts.filter(([lng, lat]) => Math.abs(lng) > 1 && Math.abs(lat) > 1 && Math.abs(lng) <= 180 && Math.abs(lat) <= 90);
  if (valid.length < 2) return null;

  let minLng = valid[0][0], maxLng = valid[0][0];
  let minLat = valid[0][1], maxLat = valid[0][1];
  for (const [lng, lat] of valid) {
    if (lng < minLng) minLng = lng;
    if (lng > maxLng) maxLng = lng;
    if (lat < minLat) minLat = lat;
    if (lat > maxLat) maxLat = lat;
  }
  if (maxLng - minLng < 1e-6 && maxLat - minLat < 1e-6) return null;
  return [[minLng, minLat], [maxLng, maxLat]];
}

export default function MassingMap3D({
  massingData,
  activeCoords,
  parcelGeojson,
  parcelName,
  verificationStatus,
  selectedBlockId,
  onSelectBlock,
  className,
  compact = false,
}: MassingMap3DProps) {
  const mapContainerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const styleReadyRef = useRef<boolean>(false);

  const massingRef = useRef(massingData);
  const parcelGeojsonRef = useRef(parcelGeojson);
  const activeCoordsRef = useRef(activeCoords);
  const is3DRef = useRef(true);
  const showSetbacksRef = useRef(true);
  const showOpenSpaceRef = useRef(true);

  massingRef.current = massingData;
  parcelGeojsonRef.current = parcelGeojson;
  activeCoordsRef.current = activeCoords;

  const [is3DMode, setIs3DMode] = useState(true);
  const [showSetbacks, setShowSetbacks] = useState(true);
  const [showOpenSpace, setShowOpenSpace] = useState(true);
  const [basemapMode, setBasemapMode] = useState<"osm" | "satellite" | "vector">("osm");
  const [hoveredBlock, setHoveredBlock] = useState<any | null>(null);
  const [basemapError, setBasemapError] = useState<string | null>(null);
  const [showCompactLegend, setShowCompactLegend] = useState(false);

  is3DRef.current = is3DMode;
  showSetbacksRef.current = showSetbacks;
  showOpenSpaceRef.current = showOpenSpace;

  const syncDataAndCamera = (map: maplibregl.Map) => {
    const curMassing = massingRef.current;
    const curParcel = parcelGeojsonRef.current;
    const curCoords = activeCoordsRef.current;

    const parcelSrc = map.getSource("parcel-boundary-source") as maplibregl.GeoJSONSource | undefined;
    if (parcelSrc) {
      parcelSrc.setData(curParcel || EMPTY_POLY);
    }

    const blockSrc = map.getSource("massing-blocks-source") as maplibregl.GeoJSONSource | undefined;
    if (blockSrc) {
      blockSrc.setData(curMassing?.feature_collection || EMPTY_FC);
    }

    const setbackSrc = map.getSource("setback-envelope-source") as maplibregl.GeoJSONSource | undefined;
    if (setbackSrc) {
      setbackSrc.setData((curMassing?.setback_boundary_geojson as any) || EMPTY_POLY);
    }

    const openSpaceSrc = map.getSource("open-space-source") as maplibregl.GeoJSONSource | undefined;
    if (openSpaceSrc) {
      openSpaceSrc.setData((curMassing?.open_space_geojson as any) || EMPTY_POLY);
    }

    const bounds = computeGeoBounds(curParcel, curMassing);
    if (bounds) {
      map.fitBounds(bounds, {
        padding: 48,
        pitch: is3DRef.current ? 52 : 0,
        bearing: is3DRef.current ? -20 : 0,
        maxZoom: 18.2,
        duration: 0,
      });
    } else if (curCoords && curCoords[0] !== 0 && curCoords[1] !== 0) {
      map.jumpTo({
        center: [curCoords[1], curCoords[0]],
        zoom: 16.5,
        pitch: is3DRef.current ? 52 : 0,
        bearing: is3DRef.current ? -20 : 0,
      });
    }
  };

  const ensureLayers = (map: maplibregl.Map) => {
    if (!map.getSource("parcel-boundary-source")) {
      map.addSource("parcel-boundary-source", {
        type: "geojson",
        data: parcelGeojsonRef.current || EMPTY_POLY,
      });
      map.addLayer({
        id: "parcel-boundary-fill",
        type: "fill",
        source: "parcel-boundary-source",
        paint: {
          "fill-color": "#3B82F6",
          "fill-opacity": 0.08,
        },
      });
      map.addLayer({
        id: "parcel-boundary-outline",
        type: "line",
        source: "parcel-boundary-source",
        paint: {
          "line-color": "#1D4ED8",
          "line-width": 2.5,
        },
      });
    }

    if (!map.getSource("open-space-source")) {
      map.addSource("open-space-source", {
        type: "geojson",
        data: (massingRef.current?.open_space_geojson as any) || EMPTY_POLY,
      });
      map.addLayer({
        id: "open-space-fill-layer",
        type: "fill",
        source: "open-space-source",
        layout: { visibility: showOpenSpaceRef.current ? "visible" : "none" },
        paint: {
          "fill-color": "#22C55E",
          "fill-opacity": 0.35,
        },
      });
      map.addLayer({
        id: "open-space-outline-layer",
        type: "line",
        source: "open-space-source",
        layout: { visibility: showOpenSpaceRef.current ? "visible" : "none" },
        paint: {
          "line-color": "#16A34A",
          "line-width": 1.5,
        },
      });
    }

    if (!map.getSource("setback-envelope-source")) {
      map.addSource("setback-envelope-source", {
        type: "geojson",
        data: (massingRef.current?.setback_boundary_geojson as any) || EMPTY_POLY,
      });
      map.addLayer({
        id: "setback-envelope-line-layer",
        type: "line",
        source: "setback-envelope-source",
        layout: {
          "line-join": "round",
          "line-cap": "round",
          visibility: showSetbacksRef.current ? "visible" : "none",
        },
        paint: {
          "line-color": "#EF4444",
          "line-width": 2.5,
          "line-dasharray": [3, 2],
        },
      });
    }

    if (!map.getSource("massing-blocks-source")) {
      map.addSource("massing-blocks-source", {
        type: "geojson",
        data: massingRef.current?.feature_collection || EMPTY_FC,
      });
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
    }

    styleReadyRef.current = true;
    syncDataAndCamera(map);
  };

  // Initialize MapLibre
  useEffect(() => {
    if (!mapContainerRef.current) return;

    const initialLng = activeCoords[1] || 73.8567;
    const initialLat = activeCoords[0] || 18.5204;

    const map = new maplibregl.Map({
      container: mapContainerRef.current,
      style: OSM_STANDARD_STYLE as any,
      center: [initialLng, initialLat],
      zoom: 16.5,
      pitch: 52,
      bearing: -20,
      maxPitch: 75,
      canvasContextAttributes: { preserveDrawingBuffer: true, antialias: true },
    });

    mapRef.current = map;

    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "top-right");

    map.on("error", (e) => {
      const msg = e.error?.message?.toLowerCase() || "";
      if (msg.includes("failed to fetch") || msg.includes("403") || msg.includes("404") || msg.includes("style")) {
        console.warn("[MassingMap3D] Basemap tile fallback:", e.error);
        setBasemapError("External basemap tiles unreachable — showing offline GIS grid with exact parcel & 3D massing.");
        if (!styleReadyRef.current) {
          map.setStyle(FALLBACK_BLANK_STYLE as any);
        }
      }
    });

    map.on("style.load", () => {
      ensureLayers(map);
    });

    map.on("load", () => {
      ensureLayers(map);

      map.on("mousemove", "massing-blocks-layer", (e) => {
        if (!e.features || e.features.length === 0) return;
        map.getCanvas().style.cursor = "pointer";
        setHoveredBlock(e.features[0].properties);
      });

      map.on("mouseleave", "massing-blocks-layer", () => {
        map.getCanvas().style.cursor = "";
        setHoveredBlock(null);
      });

      map.on("click", "massing-blocks-layer", (e) => {
        if (!e.features || e.features.length === 0) return;
        const feat = e.features[0];
        const blockId = feat.properties?.building_id || feat.id;
        if (blockId && onSelectBlock) {
          onSelectBlock(String(blockId));
        }
      });
    });

    const resizeObserver = new ResizeObserver(() => {
      if (mapRef.current) {
        mapRef.current.resize();
      }
    });
    if (mapContainerRef.current) {
      resizeObserver.observe(mapContainerRef.current);
    }

    return () => {
      resizeObserver.disconnect();
      styleReadyRef.current = false;
      map.remove();
      mapRef.current = null;
    };
  }, []);

  // Sync data & bounds whenever massing, parcel polygon, or coordinates update
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !styleReadyRef.current) return;
    syncDataAndCamera(map);
  }, [massingData, parcelGeojson, activeCoords]);

  const switchBasemap = (mode: "osm" | "satellite" | "vector") => {
    const map = mapRef.current;
    if (!map) return;
    setBasemapMode(mode);
    setBasemapError(null);
    styleReadyRef.current = false;
    if (mode === "osm") map.setStyle(OSM_STANDARD_STYLE as any);
    else if (mode === "satellite") map.setStyle(ESRI_SATELLITE_STYLE as any);
    else map.setStyle(DEFAULT_BASEMAP_STYLE as any);
  };

  // Toggle 2D / 3D Pitch
  const togglePitchMode = () => {
    const map = mapRef.current;
    if (!map) return;
    if (is3DMode) {
      map.easeTo({ pitch: 0, bearing: 0, duration: 800 });
      setIs3DMode(false);
    } else {
      map.easeTo({ pitch: 55, bearing: -25, duration: 800 });
      setIs3DMode(true);
    }
  };

  // Toggle Setback Lines
  const toggleSetbacks = () => {
    const map = mapRef.current;
    if (!map || !map.isStyleLoaded()) return;
    const next = !showSetbacks;
    setShowSetbacks(next);
    map.setLayoutProperty("setback-envelope-line-layer", "visibility", next ? "visible" : "none");
  };

  // Toggle Open Space
  const toggleOpenSpace = () => {
    const map = mapRef.current;
    if (!map || !map.isStyleLoaded()) return;
    const next = !showOpenSpace;
    setShowOpenSpace(next);
    map.setLayoutProperty("open-space-fill-layer", "visibility", next ? "visible" : "none");
    map.setLayoutProperty("open-space-outline-layer", "visibility", next ? "visible" : "none");
  };

  const resetView = () => {
    const map = mapRef.current;
    if (!map) return;
    const bounds = computeGeoBounds(parcelGeojsonRef.current, massingRef.current);
    setIs3DMode(true);
    if (bounds) {
      map.fitBounds(bounds, { padding: 48, pitch: 52, bearing: -20, maxZoom: 18.2, duration: 700 });
    } else {
      map.flyTo({
        center: [activeCoords[1], activeCoords[0]],
        zoom: 16.5,
        pitch: 52,
        bearing: -20,
        duration: 700,
      });
    }
  };

  return (
    <div className={cn("relative w-full h-full overflow-hidden rounded-2xl bg-slate-50 border border-slate-200 shadow-xs", className)}>
      {/* MapLibre DOM Node */}
      <div ref={mapContainerRef} className="w-full h-full" />

      {/* Top Controls Overlay */}
      {compact ? (
        <div className="absolute top-2 left-2 z-10 flex items-center gap-1 bg-white/95 backdrop-blur-md px-2 py-1 rounded-lg border border-slate-200 shadow-xs text-[10px] text-slate-700">
          <div className="flex items-center pr-1.5 border-r border-slate-200">
            <Building2 className="h-3.5 w-3.5 text-blue-600" />
          </div>

          {/* 2D / 3D Toggle */}
          <button
            onClick={togglePitchMode}
            title={is3DMode ? "Switch to 2D Top-Down" : "Switch to 3D Isometric"}
            className={cn(
              "flex items-center gap-1 px-1.5 py-0.5 rounded font-mono text-[10px] transition-colors",
              is3DMode
                ? "bg-blue-600 text-white font-semibold shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200"
            )}
          >
            <Compass className="h-3 w-3" />
            <span>{is3DMode ? "3D" : "2D"}</span>
          </button>

          {/* Setbacks & RG Toggles (shown when massing is active) */}
          {massingData && (
            <>
              <button
                onClick={toggleSetbacks}
                title="Toggle Statutory Setbacks"
                className={cn(
                  "p-1 rounded transition-colors",
                  showSetbacks
                    ? "bg-rose-50 text-rose-700 border border-rose-200 font-semibold"
                    : "bg-slate-100 text-slate-400 hover:bg-slate-200"
                )}
              >
                <ShieldAlert className="h-3 w-3 text-rose-600" />
              </button>

              <button
                onClick={toggleOpenSpace}
                title="Toggle 10% RG Green Space"
                className={cn(
                  "p-1 rounded transition-colors",
                  showOpenSpace
                    ? "bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold"
                    : "bg-slate-100 text-slate-400 hover:bg-slate-200"
                )}
              >
                <TreePine className="h-3 w-3 text-emerald-600" />
              </button>
            </>
          )}

          {/* Reset Camera */}
          <button
            onClick={resetView}
            title="Reset 3D Camera"
            className="p-1 rounded text-slate-500 hover:bg-slate-100 transition-colors"
          >
            <RotateCcw className="h-3 w-3" />
          </button>

          {/* Basemap Toggle */}
          <div className="flex items-center gap-0.5 pl-1 border-l border-slate-200">
            {(["osm", "satellite"] as const).map((m) => (
              <button
                key={m}
                onClick={() => switchBasemap(m)}
                className={cn(
                  "px-1.5 py-0.5 rounded text-[9px] font-mono uppercase transition-colors",
                  basemapMode === m
                    ? "bg-slate-900 text-white font-semibold"
                    : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                )}
              >
                {m === "osm" ? "OSM" : "Sat"}
              </button>
            ))}
          </div>
        </div>
      ) : (
        <div className="absolute top-4 left-4 z-10 flex flex-wrap items-center gap-2 bg-white/90 backdrop-blur-md px-3 py-2 rounded-xl border border-slate-200/80 shadow-xs text-xs font-medium text-slate-700">
          <div className="flex items-center gap-1.5 pr-2 border-r border-slate-200">
            <Building2 className="h-4 w-4 text-blue-600" />
            <span className="font-semibold text-slate-900">MapLibre 3D Massing</span>
          </div>

          {/* 2D / 3D Toggle */}
          <button
            onClick={togglePitchMode}
            className={cn(
              "flex items-center gap-1 px-2.5 py-1 rounded-lg transition-colors font-mono text-[11px]",
              is3DMode
                ? "bg-blue-600 text-white font-semibold shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200"
            )}
          >
            <Compass className="h-3.5 w-3.5" />
            {is3DMode ? "3D Isometric (55°)" : "2D Top-Down (0°)"}
          </button>

          {/* Setbacks Toggle */}
          <button
            onClick={toggleSetbacks}
            className={cn(
              "flex items-center gap-1 px-2.5 py-1 rounded-lg transition-colors font-mono text-[11px]",
              showSetbacks
                ? "bg-rose-50 text-rose-700 border border-rose-200 font-semibold"
                : "bg-slate-100 text-slate-400 hover:bg-slate-200"
            )}
          >
            <ShieldAlert className="h-3.5 w-3.5 text-rose-600" />
            Setbacks
          </button>

          {/* Open Space / RG Toggle */}
          <button
            onClick={toggleOpenSpace}
            className={cn(
              "flex items-center gap-1 px-2.5 py-1 rounded-lg transition-colors font-mono text-[11px]",
              showOpenSpace
                ? "bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold"
                : "bg-slate-100 text-slate-400 hover:bg-slate-200"
            )}
          >
            <TreePine className="h-3.5 w-3.5 text-emerald-600" />
            10% RG Green
          </button>

          {/* Reset Camera */}
          <button
            onClick={resetView}
            title="Reset 3D Camera"
            className="p-1 rounded-lg text-slate-500 hover:bg-slate-100 transition-colors ml-1"
          >
            <RotateCcw className="h-3.5 w-3.5" />
          </button>

          {/* Basemap Mode */}
          <div className="flex items-center gap-1 pl-2 border-l border-slate-200">
            {(["osm", "satellite", "vector"] as const).map((m) => (
              <button
                key={m}
                onClick={() => switchBasemap(m)}
                className={cn(
                  "px-2 py-0.5 rounded text-[10px] font-mono uppercase transition-colors",
                  basemapMode === m
                    ? "bg-slate-900 text-white font-semibold"
                    : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                )}
              >
                {m === "osm" ? "OSM" : m === "satellite" ? "Sat" : "Vec"}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Hovered Block Information Pill */}
      {hoveredBlock && (
        <div className="absolute bottom-4 left-4 z-10 max-w-sm bg-white/95 backdrop-blur-md p-3 rounded-xl border border-slate-200 shadow-md text-xs pointer-events-none animate-in fade-in slide-in-from-bottom-2 duration-200">
          <div className="flex items-center justify-between gap-3 mb-1.5">
            <span className="font-bold text-slate-900 text-sm">
              {hoveredBlock.building_name || "Building Block"}
            </span>
            <span
              className="px-2 py-0.5 rounded text-[10px] font-mono font-semibold uppercase"
              style={{
                backgroundColor: `${hoveredBlock.color || "#2563EB"}15`,
                color: hoveredBlock.color || "#2563EB",
              }}
            >
              {hoveredBlock.block_type || "TOWER"}
            </span>
          </div>

          <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-slate-600 text-[11px]">
            <div>
              <span className="text-slate-400">Floors: </span>
              <span className="font-mono font-semibold text-slate-800">
                {hoveredBlock.floor_count} storeys
              </span>
            </div>
            <div>
              <span className="text-slate-400">Height: </span>
              <span className="font-mono font-semibold text-slate-800">
                {Number(hoveredBlock.height_m).toFixed(1)} m
              </span>
            </div>
            <div>
              <span className="text-slate-400">Footprint: </span>
              <span className="font-mono font-semibold text-slate-800">
                {Number(hoveredBlock.footprint_sqm).toLocaleString()} m²
              </span>
            </div>
            <div>
              <span className="text-slate-400">Gross BUA: </span>
              <span className="font-mono font-semibold text-slate-800">
                {Number(hoveredBlock.gross_floor_area_sqft).toLocaleString()} sq.ft
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Basemap Fallback Error Notice */}
      {basemapError && (
        <div className="absolute top-14 left-4 right-4 z-20 flex items-center justify-between rounded-xl bg-amber-50 border border-amber-200 px-3 py-1.5 text-xs text-amber-800 shadow-sm backdrop-blur-md">
          <span>{basemapError}</span>
          <button onClick={() => setBasemapError(null)} className="text-amber-600 font-bold ml-2">×</button>
        </div>
      )}

      {/* Bottom Overlays */}
      {compact ? (
        <>
          {/* Compact Bottom Left Info Badge */}
          <div
            className="absolute bottom-2 left-2 z-10 flex items-center gap-1.5 bg-white/95 backdrop-blur-md px-2 py-0.5 rounded-md border border-slate-200 shadow-xs text-[9px] text-slate-600 max-w-[calc(100%-80px)] truncate"
            title={`${parcelName || "Parcel"} (${activeCoords[0]?.toFixed(4)}°N, ${activeCoords[1]?.toFixed(4)}°E) · Centroid-derived illustrative bounding polygon; not a legal survey cadastral polygon.`}
          >
            <span className="font-semibold text-slate-800 truncate">{parcelName || "Parcel"}</span>
            <span className="text-slate-300">·</span>
            <span className="font-mono text-slate-500 hidden sm:inline">
              {activeCoords[0]?.toFixed(3)}°N, {activeCoords[1]?.toFixed(3)}°E
            </span>
            <span className="px-1 py-0.2 rounded bg-amber-50 text-amber-800 border border-amber-200 font-mono text-[8px] whitespace-nowrap">
              Illustrative
            </span>
          </div>

          {/* Compact Bottom Right Legend Popover Toggle */}
          <div className="absolute bottom-2 right-2 z-10">
            {showCompactLegend && (
              <div className="absolute bottom-7 right-0 z-20 w-44 bg-white/95 backdrop-blur-md p-2 rounded-xl border border-slate-200 shadow-lg text-[10px] font-mono text-slate-600 flex flex-col gap-1.5 animate-in fade-in zoom-in-95">
                <div className="flex items-center justify-between pb-1 border-b border-slate-100 text-[10px] font-semibold text-slate-700">
                  <span>GIS Layers</span>
                  <button
                    type="button"
                    onClick={() => setShowCompactLegend(false)}
                    className="text-slate-400 hover:text-slate-600 font-bold px-1"
                  >
                    ×
                  </button>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-xs border-2 border-blue-700 bg-blue-500/15" />
                  <span>Parcel Boundary</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-xs bg-blue-600 shadow-2xs" />
                  <span>Building Massing</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-0.5 border-t-2 border-dashed border-rose-500" />
                  <span>Statutory Setback</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-xs bg-emerald-500/50 border border-emerald-600" />
                  <span>10% Mandatory RG</span>
                </div>
              </div>
            )}
            <button
              type="button"
              onClick={() => setShowCompactLegend(!showCompactLegend)}
              className={cn(
                "px-2 py-1 rounded-md border shadow-xs text-[10px] flex items-center gap-1 font-mono transition-colors backdrop-blur-md",
                showCompactLegend
                  ? "bg-blue-50 text-blue-700 border-blue-200 font-semibold"
                  : "bg-white/95 text-slate-600 hover:text-slate-900 border-slate-200"
              )}
            >
              <Layers className="h-3 w-3 text-blue-600" />
              <span>Legend</span>
            </button>
          </div>
        </>
      ) : (
        <>
          {/* Parcel Boundary & Coordinate Disclosure Pill */}
          <div className="absolute bottom-11 left-4 z-10 bg-white/95 backdrop-blur-md px-2.5 py-1 rounded-lg border border-slate-200 shadow-xs text-[10px] text-slate-600 flex flex-wrap items-center gap-1.5 max-w-[calc(100%-220px)]">
            <span className="font-semibold text-slate-800">{parcelName || "Selected Parcel"}</span>
            <span className="font-mono text-slate-500">
              {activeCoords[0]?.toFixed(4)}°N, {activeCoords[1]?.toFixed(4)}°E
            </span>
            <span
              className="px-1.5 py-0.5 rounded bg-amber-50 text-amber-800 border border-amber-200 font-mono text-[9px]"
              title="Centroid-derived illustrative bounding polygon; not a legal survey cadastral polygon."
            >
              {verificationStatus || "Centroid Ref"} · Illustrative Envelope (Non-Cadastral)
            </span>
          </div>

          {/* Basemap Attribution Badge at Bottom Left */}
          <div className="absolute bottom-4 left-4 z-10 bg-white/90 backdrop-blur-md px-2.5 py-1 rounded-lg border border-slate-200 shadow-xs text-[10px] text-slate-500 flex items-center gap-1.5">
            <span className="font-semibold text-slate-700">
              {basemapMode === "osm" ? "OpenStreetMap" : basemapMode === "satellite" ? "Esri World Imagery" : "OpenFreeMap"}
            </span>
            <span>•</span>
            <span>
              {basemapMode === "satellite" ? "© Esri, Maxar" : "© OpenStreetMap contributors"}
            </span>
          </div>

          {/* Legend Overlay at Bottom Right */}
          <div className="absolute bottom-4 right-4 z-10 bg-white/90 backdrop-blur-md px-3 py-2 rounded-xl border border-slate-200 shadow-xs text-[10px] font-mono text-slate-600 flex flex-col gap-1">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-xs border-2 border-blue-700 bg-blue-500/15" />
              <span>Parcel Boundary</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-xs bg-blue-600 shadow-2xs" />
              <span>Building Massing</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-0.5 border-t-2 border-dashed border-rose-500" />
              <span>Statutory Setback</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-xs bg-emerald-500/50 border border-emerald-600" />
              <span>10% Mandatory RG</span>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
