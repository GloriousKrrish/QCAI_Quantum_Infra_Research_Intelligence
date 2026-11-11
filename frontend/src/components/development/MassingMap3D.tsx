import React, { useEffect, useRef, useState } from "react";
import * as maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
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
import { DEFAULT_BASEMAP_STYLE } from "../../lib/mapConfig";

export interface MassingMap3DProps {
  massingData: ScenarioMassingGeoJSONResponse | null;
  activeCoords: [number, number]; // [lat, lng]
  selectedBlockId: string | null;
  onSelectBlock?: (blockId: string) => void;
  className?: string;
}

export default function MassingMap3D({
  massingData,
  activeCoords,
  selectedBlockId,
  onSelectBlock,
  className,
}: MassingMap3DProps) {
  const mapContainerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const popupRef = useRef<maplibregl.Popup | null>(null);

  const [is3DMode, setIs3DMode] = useState(true);
  const [showSetbacks, setShowSetbacks] = useState(true);
  const [showOpenSpace, setShowOpenSpace] = useState(true);
  const [hoveredBlock, setHoveredBlock] = useState<any | null>(null);
  const [basemapError, setBasemapError] = useState<string | null>(null);

  // Initialize MapLibre
  useEffect(() => {
    if (!mapContainerRef.current) return;

    const initialLng = activeCoords[1] || 73.8567;
    const initialLat = activeCoords[0] || 18.5204;

    const map = new maplibregl.Map({
      container: mapContainerRef.current,
      style: DEFAULT_BASEMAP_STYLE,
      center: [initialLng, initialLat],
      zoom: 16.5,
      pitch: 52,
      bearing: -20,
      maxPitch: 75,
    });

    mapRef.current = map;

    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "top-right");

    map.on("error", (e) => {
      const msg = e.error?.message?.toLowerCase() || "";
      if (msg.includes("failed to fetch") || msg.includes("403") || msg.includes("404")) {
        console.warn("[MassingMap3D] Basemap network notification:", e.error);
        setBasemapError("Basemap tiles temporarily unreachable. 3D massing and setback envelopes remain fully interactive.");
      }
    });

    map.on("load", () => {
      // 1. Add 3D Building Extrusions Source
      map.addSource("massing-blocks-source", {
        type: "geojson",
        data: massingData?.feature_collection || { type: "FeatureCollection", features: [] },
      });

      // 2. Add 3D Extrusion Layer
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

      // 3. Add Statutory Setback Envelope Source & Layer
      map.addSource("setback-envelope-source", {
        type: "geojson",
        data: massingData?.setback_boundary_geojson || {
          type: "Feature",
          geometry: { type: "Polygon", coordinates: [] },
          properties: {},
        },
      });

      map.addLayer({
        id: "setback-envelope-line-layer",
        type: "line",
        source: "setback-envelope-source",
        layout: {
          "line-join": "round",
          "line-cap": "round",
          visibility: "visible",
        },
        paint: {
          "line-color": "#EF4444",
          "line-width": 2.5,
          "line-dasharray": [3, 2],
        },
      });

      // 4. Add Open Space / RG Source & Layer
      map.addSource("open-space-source", {
        type: "geojson",
        data: massingData?.open_space_geojson || {
          type: "Feature",
          geometry: { type: "Polygon", coordinates: [] },
          properties: {},
        },
      });

      map.addLayer({
        id: "open-space-fill-layer",
        type: "fill",
        source: "open-space-source",
        layout: { visibility: "visible" },
        paint: {
          "fill-color": "#22C55E",
          "fill-opacity": 0.35,
        },
      });

      map.addLayer({
        id: "open-space-outline-layer",
        type: "line",
        source: "open-space-source",
        layout: { visibility: "visible" },
        paint: {
          "line-color": "#16A34A",
          "line-width": 1.5,
        },
      });

      // Interactive Events on 3D Blocks
      map.on("mousemove", "massing-blocks-layer", (e) => {
        if (!e.features || e.features.length === 0) return;
        map.getCanvas().style.cursor = "pointer";
        const feat = e.features[0];
        setHoveredBlock(feat.properties);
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

    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []);

  // Sync data updates to map layers
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !map.isStyleLoaded()) return;

    if (massingData) {
      const blockSource = map.getSource("massing-blocks-source") as maplibregl.GeoJSONSource;
      if (blockSource) {
        blockSource.setData(massingData.feature_collection);
      }

      const setbackSource = map.getSource("setback-envelope-source") as maplibregl.GeoJSONSource;
      if (setbackSource && massingData.setback_boundary_geojson) {
        setbackSource.setData(massingData.setback_boundary_geojson as any);
      }

      const openSpaceSource = map.getSource("open-space-source") as maplibregl.GeoJSONSource;
      if (openSpaceSource && massingData.open_space_geojson) {
        openSpaceSource.setData(massingData.open_space_geojson as any);
      }
    }
  }, [massingData]);

  // Center flyTo when activeCoords change
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    map.flyTo({
      center: [activeCoords[1], activeCoords[0]],
      zoom: 16.8,
      essential: true,
      duration: 1200,
    });
  }, [activeCoords]);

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
    map.flyTo({
      center: [activeCoords[1], activeCoords[0]],
      zoom: 16.8,
      pitch: 52,
      bearing: -20,
      duration: 900,
    });
    setIs3DMode(true);
  };

  return (
    <div className={cn("relative w-full h-full overflow-hidden rounded-2xl bg-slate-50 border border-slate-200 shadow-xs", className)}>
      {/* MapLibre DOM Node */}
      <div ref={mapContainerRef} className="w-full h-full" />

      {/* 3D Massing Map Controls Header Overlay */}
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
      </div>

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

      {/* Basemap Attribution Badge at Bottom Left */}
      <div className="absolute bottom-4 left-4 z-10 bg-white/90 backdrop-blur-md px-2.5 py-1 rounded-lg border border-slate-200 shadow-xs text-[10px] text-slate-500 flex items-center gap-1.5">
        <span className="font-semibold text-slate-700">OpenFreeMap</span>
        <span>•</span>
        <span>© OpenStreetMap contributors</span>
      </div>

      {/* Legend Overlay at Bottom Right */}
      <div className="absolute bottom-4 right-4 z-10 bg-white/90 backdrop-blur-md px-3 py-2 rounded-xl border border-slate-200 shadow-xs text-[10px] font-mono text-slate-600 flex flex-col gap-1">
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
    </div>
  );
}
