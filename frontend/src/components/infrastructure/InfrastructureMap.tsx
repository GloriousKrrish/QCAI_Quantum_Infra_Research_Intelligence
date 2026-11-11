import { useEffect, useRef, useState } from "react";
import * as maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import {
  Layers,
  MapPin,
  RotateCcw,
  Maximize2,
  Minimize2,
  Sparkles,
  Eye,
  EyeOff,
  Building2,
  Route,
  Zap,
  Leaf,
  Factory,
} from "lucide-react";
import type { InfrastructureAssetRecord } from "../../lib/api";
import {
  BASEMAP_PROVIDERS,
  DEFAULT_BASEMAP_STYLE,
  DEFAULT_BASEMAP_ID,
  getBasemapStyle,
} from "../../lib/mapConfig";

export interface InfrastructureMapProps {
  assets: InfrastructureAssetRecord[];
  selectedAsset: InfrastructureAssetRecord | null;
  onSelectAsset?: (asset: InfrastructureAssetRecord) => void;
  activeCoords: [number, number]; // [lat, lng]
  onMapClickCoords?: (coords: [number, number]) => void;
  visibleLayers: {
    transportation: boolean;
    industrial: boolean;
    utilities: boolean;
    environmental: boolean;
    facilities: boolean;
  };
  onToggleLayer: (layer: "transportation" | "industrial" | "utilities" | "environmental" | "facilities") => void;
  selectedFacilities?: Array<{
    site_id?: string;
    site_name?: string;
    lat?: number;
    lng?: number;
    assigned_demand_nodes_count?: number;
    demand_served_pct?: number;
  }>;
  floodHazardLevel?: string;
  inBlueFloodZone?: boolean;
  inRedFloodZone?: boolean;
  className?: string;
}

export default function InfrastructureMap({
  assets,
  selectedAsset,
  onSelectAsset,
  activeCoords,
  onMapClickCoords,
  visibleLayers,
  onToggleLayer,
  selectedFacilities = [],
  floodHazardLevel,
  inBlueFloodZone = false,
  inRedFloodZone = false,
  className = "h-[560px] w-full",
}: InfrastructureMapProps) {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const activeMarkerRef = useRef<maplibregl.Marker | null>(null);
  const facilityMarkersRef = useRef<maplibregl.Marker[]>([]);
  const setupInfrastructureLayersRef = useRef<((m: maplibregl.Map) => void) | undefined>(undefined);

  const [is3DMode, setIs3DMode] = useState<boolean>(true);
  const [basemapStyle, setBasemapStyle] = useState<string>(DEFAULT_BASEMAP_ID);
  const [basemapError, setBasemapError] = useState<string | null>(null);
  const [isLayersDropdownOpen, setIsLayersDropdownOpen] = useState<boolean>(false);
  const [isFullscreen, setIsFullscreen] = useState<boolean>(false);

  // 1. Initialize Map
  useEffect(() => {
    if (!mapContainerRef.current) return;
    if (mapRef.current) return;

    const map = new maplibregl.Map({
      container: mapContainerRef.current,
      style: DEFAULT_BASEMAP_STYLE,
      center: [activeCoords[1], activeCoords[0]],
      zoom: 11.2,
      pitch: 48,
      bearing: -12,
      maxPitch: 70,
      attributionControl: false,
    });

    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "bottom-right");
    map.addControl(new maplibregl.ScaleControl({ unit: "metric" }), "bottom-left");

    const setupInfrastructureLayers = (m: maplibregl.Map) => {
      if (!m.getSource("infra-assets")) {
        // Create GeoJSON source for assets
        m.addSource("infra-assets", {
          type: "geojson",
          data: {
            type: "FeatureCollection",
            features: [],
          },
        });

        // Layer: Assets Circles with dynamic category coloring
        m.addLayer({
          id: "infra-assets-circle",
          type: "circle",
          source: "infra-assets",
          paint: {
            "circle-radius": [
              "interpolate",
              ["linear"],
              ["zoom"],
              9,
              5,
              12,
              8,
              15,
              14,
            ],
            "circle-color": [
              "match",
              ["get", "category"],
              "TRANSPORTATION",
              "#2563eb", // Blue
              "INDUSTRIAL_LOGISTICS",
              "#d97706", // Amber
              "UTILITIES",
              "#9333ea", // Purple
              "ENVIRONMENTAL",
              "#059669", // Emerald
              "#64748b", // Default Slate
            ],
            "circle-stroke-width": 2,
            "circle-stroke-color": "#ffffff",
            "circle-opacity": 0.9,
          },
        });

        // Layer: Asset Labels
        m.addLayer({
          id: "infra-assets-label",
          type: "symbol",
          source: "infra-assets",
          minzoom: 11.5,
          layout: {
            "text-field": ["get", "name"],
            "text-font": ["Open Sans Regular", "Arial Unicode MS Regular"],
            "text-size": 11,
            "text-offset": [0, 1.2],
            "text-anchor": "top",
            "text-max-width": 12,
          },
          paint: {
            "text-color": "#0f172a",
            "text-halo-color": "#ffffff",
            "text-halo-width": 1.5,
          },
        });
      }
    };

    setupInfrastructureLayersRef.current = setupInfrastructureLayers;

    map.on("load", () => {
      setupInfrastructureLayers(map);

      // Assets click listener
      map.on("click", "infra-assets-circle", (e: any) => {
        if (!e.features || e.features.length === 0) return;
        const feat = e.features[0];
        const props = feat.properties;
        const matched = assets.find((a) => a.asset_id === props.asset_id);
        if (matched && onSelectAsset) {
          onSelectAsset(matched);
        }
      });

      map.on("mouseenter", "infra-assets-circle", () => {
        map.getCanvas().style.cursor = "pointer";
      });
      map.on("mouseleave", "infra-assets-circle", () => {
        map.getCanvas().style.cursor = "";
      });

      // Free map canvas click -> set coordinate
      map.on("click", (e: any) => {
        // If clicking on an asset circle, don't override with map click
        const bbox: [maplibregl.PointLike, maplibregl.PointLike] = [
          [e.point.x - 5, e.point.y - 5],
          [e.point.x + 5, e.point.y + 5],
        ];
        const rendered = map.queryRenderedFeatures(bbox, {
          layers: ["infra-assets-circle"].filter((id) => map.getLayer(id)),
        });
        if (rendered && rendered.length > 0) return;

        const clickedLat = parseFloat(e.lngLat.lat.toFixed(5));
        const clickedLng = parseFloat(e.lngLat.lng.toFixed(5));
        if (onMapClickCoords) {
          onMapClickCoords([clickedLat, clickedLng]);
        }
      });

      // Error handler for tile connectivity
      map.on("error", (e) => {
        const msg = e.error?.message?.toLowerCase() || "";
        if (msg.includes("failed to fetch") || msg.includes("403") || msg.includes("404")) {
          console.warn("[InfrastructureMap] Basemap network notification:", e.error);
          setBasemapError("Basemap tiles temporarily unreachable. Infrastructure overlays remain active.");
        }
      });
    });

    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []);

  // Helper to sync asset features with map
  const updateAssetsGeoJson = (m: maplibregl.Map) => {
    const source = m.getSource("infra-assets") as maplibregl.GeoJSONSource | undefined;
    if (!source) return;

    const filtered = assets.filter((asset) => {
      if (asset.category === "TRANSPORTATION" && !visibleLayers.transportation) return false;
      if (asset.category === "INDUSTRIAL_LOGISTICS" && !visibleLayers.industrial) return false;
      if (asset.category === "UTILITIES" && !visibleLayers.utilities) return false;
      if (asset.category === "ENVIRONMENTAL" && !visibleLayers.environmental) return false;
      return true;
    });

    const geojsonData: GeoJSON.FeatureCollection = {
      type: "FeatureCollection",
      features: filtered.map((a) => ({
        type: "Feature",
        id: a.asset_id,
        geometry: {
          type: "Point",
          coordinates: [a.lng, a.lat],
        },
        properties: {
          asset_id: a.asset_id,
          name: a.name,
          category: a.category,
          asset_type: a.asset_type,
          capacity_status: a.capacity_status,
          jurisdiction: a.jurisdiction,
        },
      })),
    };

    source.setData(geojsonData);
  };

  // 2. Update Assets GeoJSON Source based on Visible Layers Filter
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    updateAssetsGeoJson(map);
  }, [assets, visibleLayers]);

  // 3. Render Active Coordinate Pin
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    if (activeMarkerRef.current) {
      activeMarkerRef.current.remove();
      activeMarkerRef.current = null;
    }

    const el = document.createElement("div");
    el.className = "group relative flex items-center justify-center cursor-pointer";
    el.innerHTML = `
      <div class="relative flex items-center justify-center">
        <span class="absolute inline-flex h-10 w-10 animate-ping rounded-full bg-blue-400 opacity-60"></span>
        <div class="relative flex h-8 w-8 items-center justify-center rounded-full bg-blue-600 text-white shadow-lg ring-4 ring-white border border-blue-700">
          <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7z"/>
            <circle cx="12" cy="9" r="2.5" fill="currentColor"/>
          </svg>
        </div>
      </div>
    `;

    const marker = new maplibregl.Marker({ element: el })
      .setLngLat([activeCoords[1], activeCoords[0]])
      .addTo(map);

    activeMarkerRef.current = marker;
  }, [activeCoords]);

  // 4. Render Selected Facilities Markers (MILP / QAOA Solution)
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    // Clean old markers
    facilityMarkersRef.current.forEach((m) => m.remove());
    facilityMarkersRef.current = [];

    if (!visibleLayers.facilities || selectedFacilities.length === 0) return;

    selectedFacilities.forEach((fac, idx) => {
      if (fac.lat == null || fac.lng == null) return;

      const el = document.createElement("div");
      el.className = "relative flex items-center justify-center cursor-pointer";
      el.innerHTML = `
        <div class="relative flex items-center justify-center">
          <span class="absolute inline-flex h-9 w-9 animate-ping rounded-full bg-emerald-400 opacity-40"></span>
          <div class="relative flex h-7 w-7 items-center justify-center rounded-lg bg-emerald-600 text-white shadow-md ring-2 ring-white font-bold text-xs">
            ${idx + 1}
          </div>
        </div>
      `;

      const popup = new maplibregl.Popup({ offset: 12, closeButton: false }).setHTML(`
        <div class="p-1 font-sans text-xs">
          <div class="font-bold text-emerald-800">Facility #${idx + 1}</div>
          <div class="text-slate-700">${fac.site_name || fac.site_id || "Hub"}</div>
          <div class="text-[10px] text-slate-500 font-mono">Demand Served: ${fac.demand_served_pct?.toFixed(1) || "100"}%</div>
        </div>
      `);

      const marker = new maplibregl.Marker({ element: el })
        .setLngLat([fac.lng, fac.lat])
        .setPopup(popup)
        .addTo(map);

      facilityMarkersRef.current.push(marker);
    });
  }, [selectedFacilities, visibleLayers.facilities]);

  // 5. Basemap switcher
  const handleBasemapChange = (providerId: string) => {
    setBasemapStyle(providerId);
    setBasemapError(null);
    if (!mapRef.current) return;
    const styleSpec = getBasemapStyle(providerId);
    mapRef.current.setStyle(styleSpec);
    mapRef.current.once("style.load", () => {
      if (mapRef.current) {
        setupInfrastructureLayersRef.current?.(mapRef.current);
        updateAssetsGeoJson(mapRef.current);
      }
    });
  };

  // 6. Camera reset
  const resetCamera = () => {
    if (!mapRef.current) return;
    mapRef.current.flyTo({
      center: [activeCoords[1], activeCoords[0]],
      zoom: 11.5,
      pitch: is3DMode ? 48 : 0,
      bearing: -12,
      essential: true,
    });
  };

  // 7. Toggle 3D Mode
  const toggle3D = () => {
    if (!mapRef.current) return;
    const next3D = !is3DMode;
    setIs3DMode(next3D);
    mapRef.current.easeTo({
      pitch: next3D ? 50 : 0,
      bearing: next3D ? -15 : 0,
      duration: 600,
    });
  };

  return (
    <div
      className={`relative overflow-hidden rounded-2xl border border-slate-200 bg-slate-50 shadow-xs transition-all ${className} ${
        isFullscreen ? "fixed inset-0 z-50 h-screen w-screen rounded-none" : ""
      }`}
    >
      {/* MapLibre DOM Target */}
      <div ref={mapContainerRef} className="h-full w-full" />

      {/* Floating Header Info Pill */}
      <div className="absolute left-4 top-4 z-10 flex flex-wrap items-center gap-2">
        <div className="flex items-center gap-2 rounded-xl border border-slate-200/90 bg-white/95 px-3 py-1.5 shadow-sm backdrop-blur-xs">
          <div className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
          <span className="font-display text-xs font-bold text-slate-800">PMR Multi-Modal Twin</span>
          <span className="font-mono text-[10px] text-slate-500">UTM Zone 43N</span>
        </div>

        {/* Flood Risk Pill if Near Water */}
        {inBlueFloodZone && (
          <div className="flex items-center gap-1.5 rounded-xl border border-rose-200 bg-rose-50/95 px-3 py-1.5 text-xs font-bold text-rose-700 shadow-sm backdrop-blur-xs">
            <span className="h-2 w-2 rounded-full bg-rose-600 animate-ping" />
            <span>BLUE FLOODLINE: Prohibited (0–50m)</span>
          </div>
        )}
        {!inBlueFloodZone && inRedFloodZone && (
          <div className="flex items-center gap-1.5 rounded-xl border border-amber-200 bg-amber-50/95 px-3 py-1.5 text-xs font-bold text-amber-700 shadow-sm backdrop-blur-xs">
            <span className="h-2 w-2 rounded-full bg-amber-500" />
            <span>RED FLOODLINE: Restrictive (50–100m)</span>
          </div>
        )}
      </div>

      {/* Top-Right Map Controls Toolbar */}
      <div className="absolute right-4 top-4 z-10 flex items-center gap-1.5">
        {/* Layer Manager Trigger */}
        <div className="relative">
          <button
            onClick={() => setIsLayersDropdownOpen(!isLayersDropdownOpen)}
            className={`flex h-9 items-center gap-1.5 rounded-xl border px-3 text-xs font-semibold shadow-sm backdrop-blur-xs transition-all ${
              isLayersDropdownOpen
                ? "border-blue-300 bg-blue-50 text-blue-700"
                : "border-slate-200/90 bg-white/95 text-slate-700 hover:bg-slate-50"
            }`}
          >
            <Layers className="h-4 w-4 text-blue-600" />
            <span>Layers</span>
          </button>

          {/* Layer Switcher Popover */}
          {isLayersDropdownOpen && (
            <div className="absolute right-0 top-11 w-64 rounded-2xl border border-slate-200 bg-white p-3 shadow-xl backdrop-blur-md">
              <div className="mb-2 flex items-center justify-between border-b border-slate-100 pb-2">
                <span className="font-display text-xs font-bold text-slate-900">Infrastructure Layers</span>
                <span className="font-mono text-[10px] text-slate-400">PMRDA 2041</span>
              </div>

              <div className="space-y-1.5">
                <button
                  onClick={() => onToggleLayer("transportation")}
                  className="flex w-full items-center justify-between rounded-lg px-2 py-1.5 text-xs hover:bg-slate-50"
                >
                  <div className="flex items-center gap-2">
                    <Route className="h-3.5 w-3.5 text-blue-600" />
                    <span className="text-slate-700">Transportation & Rail</span>
                  </div>
                  {visibleLayers.transportation ? (
                    <Eye className="h-3.5 w-3.5 text-blue-600" />
                  ) : (
                    <EyeOff className="h-3.5 w-3.5 text-slate-400" />
                  )}
                </button>

                <button
                  onClick={() => onToggleLayer("industrial")}
                  className="flex w-full items-center justify-between rounded-lg px-2 py-1.5 text-xs hover:bg-slate-50"
                >
                  <div className="flex items-center gap-2">
                    <Factory className="h-3.5 w-3.5 text-amber-600" />
                    <span className="text-slate-700">Industrial & MIDC</span>
                  </div>
                  {visibleLayers.industrial ? (
                    <Eye className="h-3.5 w-3.5 text-amber-600" />
                  ) : (
                    <EyeOff className="h-3.5 w-3.5 text-slate-400" />
                  )}
                </button>

                <button
                  onClick={() => onToggleLayer("utilities")}
                  className="flex w-full items-center justify-between rounded-lg px-2 py-1.5 text-xs hover:bg-slate-50"
                >
                  <div className="flex items-center gap-2">
                    <Zap className="h-3.5 w-3.5 text-purple-600" />
                    <span className="text-slate-700">Utilities & Grids</span>
                  </div>
                  {visibleLayers.utilities ? (
                    <Eye className="h-3.5 w-3.5 text-purple-600" />
                  ) : (
                    <EyeOff className="h-3.5 w-3.5 text-slate-400" />
                  )}
                </button>

                <button
                  onClick={() => onToggleLayer("environmental")}
                  className="flex w-full items-center justify-between rounded-lg px-2 py-1.5 text-xs hover:bg-slate-50"
                >
                  <div className="flex items-center gap-2">
                    <Leaf className="h-3.5 w-3.5 text-emerald-600" />
                    <span className="text-slate-700">Hydrology & Green</span>
                  </div>
                  {visibleLayers.environmental ? (
                    <Eye className="h-3.5 w-3.5 text-emerald-600" />
                  ) : (
                    <EyeOff className="h-3.5 w-3.5 text-slate-400" />
                  )}
                </button>

                <button
                  onClick={() => onToggleLayer("facilities")}
                  className="flex w-full items-center justify-between rounded-lg px-2 py-1.5 text-xs hover:bg-slate-50"
                >
                  <div className="flex items-center gap-2">
                    <Building2 className="h-3.5 w-3.5 text-emerald-700" />
                    <span className="text-slate-700">Optimized Hubs</span>
                  </div>
                  {visibleLayers.facilities ? (
                    <Eye className="h-3.5 w-3.5 text-emerald-700" />
                  ) : (
                    <EyeOff className="h-3.5 w-3.5 text-slate-400" />
                  )}
                </button>
              </div>

              {/* Basemap Switcher */}
              <div className="mt-3 border-t border-slate-100 pt-2.5">
                <span className="block text-[10px] font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                  Basemap Provider (Free / Zero Key)
                </span>
                <div className="flex flex-col gap-1">
                  {Object.values(BASEMAP_PROVIDERS).map((p) => (
                    <button
                      key={p.id}
                      onClick={() => handleBasemapChange(p.id)}
                      className={`flex items-center justify-between rounded-lg px-2 py-1 text-[11px] font-medium transition-all ${
                        basemapStyle === p.id
                          ? "bg-blue-600 text-white font-semibold"
                          : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                      }`}
                    >
                      <span>{p.name}</span>
                      <span className={`text-[9px] uppercase font-mono px-1 rounded ${
                        basemapStyle === p.id ? "bg-blue-700 text-blue-100" : "bg-slate-200 text-slate-500"
                      }`}>
                        {p.type}
                      </span>
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>

        {/* 3D Tilt Toggle */}
        <button
          onClick={toggle3D}
          className={`flex h-9 items-center gap-1 rounded-xl border px-2.5 text-xs font-semibold shadow-sm backdrop-blur-xs transition-all ${
            is3DMode
              ? "border-blue-300 bg-blue-50 text-blue-700"
              : "border-slate-200/90 bg-white/95 text-slate-700 hover:bg-slate-50"
          }`}
          title="Toggle 3D Perspective Tilt"
        >
          <Sparkles className="h-3.5 w-3.5" />
          <span>{is3DMode ? "3D Tilt" : "2D Flat"}</span>
        </button>

        {/* Reset Camera */}
        <button
          onClick={resetCamera}
          className="flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200/90 bg-white/95 text-slate-700 shadow-sm backdrop-blur-xs hover:bg-slate-50"
          title="Center on Active Coordinate"
        >
          <RotateCcw className="h-4 w-4" />
        </button>

        {/* Fullscreen Toggle */}
        <button
          onClick={() => setIsFullscreen(!isFullscreen)}
          className="flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200/90 bg-white/95 text-slate-700 shadow-sm backdrop-blur-xs hover:bg-slate-50"
          title="Toggle Fullscreen"
        >
          {isFullscreen ? <Minimize2 className="h-4 w-4" /> : <Maximize2 className="h-4 w-4" />}
        </button>
      </div>

      {/* Basemap Fallback Error Notice */}
      {basemapError && (
        <div className="absolute top-16 left-4 right-4 z-20 flex items-center justify-between rounded-xl bg-amber-50 border border-amber-200 px-3.5 py-2 text-xs text-amber-800 shadow-md backdrop-blur-md">
          <div className="flex items-center gap-2">
            <span className="font-semibold text-amber-700">Notice:</span>
            <span>{basemapError}</span>
          </div>
          <button
            onClick={() => setBasemapError(null)}
            className="text-amber-600 hover:text-amber-800 text-xs font-semibold"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Bottom Floating Coordinate Bar */}
      <div className="absolute bottom-4 left-4 z-10 flex items-center gap-3 rounded-xl border border-slate-200/90 bg-white/95 px-3 py-1.5 shadow-sm backdrop-blur-xs font-mono text-xs text-slate-700">
        <div className="flex items-center gap-1.5 text-blue-600 font-semibold">
          <MapPin className="h-3.5 w-3.5" />
          <span>Site Centroid:</span>
        </div>
        <span>Lat: {activeCoords[0].toFixed(4)}°N</span>
        <span className="text-slate-300">|</span>
        <span>Lng: {activeCoords[1].toFixed(4)}°E</span>
        <span className="hidden sm:inline text-[11px] text-slate-400">
          (Click anywhere on map to re-evaluate)
        </span>
      </div>

      {/* Bottom Floating Attribution Badge */}
      <div className="absolute bottom-4 right-4 z-10 hidden md:flex items-center gap-1.5 rounded-lg border border-slate-200/80 bg-white/90 px-2.5 py-1 text-[10px] text-slate-500 backdrop-blur-xs">
        <span className="font-semibold text-slate-700">OpenFreeMap</span>
        <span>•</span>
        <span>© OpenStreetMap contributors</span>
      </div>
    </div>
  );
}

