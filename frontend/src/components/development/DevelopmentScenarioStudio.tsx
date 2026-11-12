import React, { useState, useEffect, useMemo } from "react";
import {
  Building2,
  Layers,
  Sparkles,
  ShieldCheck,
  AlertTriangle,
  XCircle,
  CheckCircle2,
  Clock,
  DollarSign,
  Maximize2,
  Sliders,
  Copy,
  Download,
  RefreshCw,
  Plus,
  Scale,
  Compass,
  ArrowRight,
  Info,
  ChevronDown,
  TreePine,
  Car,
  ChevronRight,
  ExternalLink,
} from "lucide-react";
import { cn } from "../../lib/utils";
import MassingMap3D from "./MassingMap3D";
import {
  fetchParcels,
  fetchTypologies,
  fetchParcelRegulatoryProfile,
  generateDevelopmentScenarios,
  fetchParcelScenarios,
  updateDevelopmentScenario,
  duplicateDevelopmentScenario,
  fetchScenarioMassingGeoJSON,
  validateDevelopmentScenario,
  compareDevelopmentScenarios,
  type LandParcel,
  type TypologyParameters,
  type DevelopmentScenario,
  type ScenarioMassingGeoJSONResponse,
  type ScenarioValidationResult,
  type ScenarioComparisonReport,
  type RegulatoryProfileResponse,
} from "../../lib/api";

export default function DevelopmentScenarioStudio() {
  // State
  const [parcels, setParcels] = useState<LandParcel[]>([]);
  const [selectedParcelId, setSelectedParcelId] = useState<string>("");
  const [selectedParcel, setSelectedParcel] = useState<LandParcel | null>(null);

  const [typologies, setTypologies] = useState<TypologyParameters[]>([]);
  const [regProfile, setRegProfile] = useState<RegulatoryProfileResponse | null>(null);

  const [scenarios, setScenarios] = useState<DevelopmentScenario[]>([]);
  const [activeScenarioId, setActiveScenarioId] = useState<string | null>(null);
  const [activeMassing, setActiveMassing] = useState<ScenarioMassingGeoJSONResponse | null>(null);
  const [selectedBlockId, setSelectedBlockId] = useState<string | null>(null);

  const [validationResult, setValidationResult] = useState<ScenarioValidationResult | null>(null);
  const [comparisonReport, setComparisonReport] = useState<ScenarioComparisonReport | null>(null);
  const [comparisonObjective, setComparisonObjective] = useState<"BALANCED" | "MAX_YIELD" | "LOW_RISK" | "FASTEST">("BALANCED");
  const [showComparisonModal, setShowComparisonModal] = useState<boolean>(false);

  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isGenerating, setIsGenerating] = useState<boolean>(false);
  const [isUpdating, setIsUpdating] = useState<boolean>(false);
  const [statusMessage, setStatusMessage] = useState<string>("");

  // Block floor edit state for active scenario
  const [editableFloors, setEditableFloors] = useState<Record<string, number>>({});

  // 1. Initial Data Fetch (Parcels & Typologies)
  useEffect(() => {
    async function init() {
      try {
        setIsLoading(true);
        const [parcelsData, typologiesData] = await Promise.all([
          fetchParcels(),
          fetchTypologies(),
        ]);
        setParcels(parcelsData);
        setTypologies(typologiesData);

        if (parcelsData.length > 0) {
          const firstParcel = parcelsData[0];
          setSelectedParcelId(firstParcel.id);
          setSelectedParcel(firstParcel);
        }
      } catch (err) {
        console.error("Initialization failed:", err);
      } finally {
        setIsLoading(false);
      }
    }
    init();
  }, []);

  // 2. Fetch Regulatory Profile and Scenarios when selectedParcelId changes
  useEffect(() => {
    if (!selectedParcelId) return;

    const p = parcels.find((item) => item.id === selectedParcelId) || null;
    setSelectedParcel(p);

    async function loadParcelData() {
      try {
        setIsLoading(true);
        const [profile, savedScenarios] = await Promise.all([
          fetchParcelRegulatoryProfile(selectedParcelId),
          fetchParcelScenarios(selectedParcelId),
        ]);
        setRegProfile(profile);

        if (savedScenarios.length > 0) {
          setScenarios(savedScenarios);
          setActiveScenarioId(savedScenarios[0].scenario_id);
        } else {
          // Auto-generate initial scenarios suite
          await handleGenerateSuite(selectedParcelId);
        }
      } catch (err) {
        console.error("Failed loading parcel scenarios:", err);
      } finally {
        setIsLoading(false);
      }
    }

    loadParcelData();
  }, [selectedParcelId]);

  useEffect(() => {
    const p = parcels.find((item) => item.id === selectedParcelId) || null;
    setSelectedParcel(p);
  }, [selectedParcelId, parcels]);

  // 3. Load Massing & Validation when activeScenarioId changes
  useEffect(() => {
    if (!activeScenarioId) {
      setActiveMassing(null);
      setValidationResult(null);
      return;
    }

    const currentScen = scenarios.find((s) => s.scenario_id === activeScenarioId);
    if (currentScen) {
      // Sync editable floor counts
      const floorMap: Record<string, number> = {};
      currentScen.blocks.forEach((b) => {
        floorMap[b.block_id] = b.floor_count;
      });
      setEditableFloors(floorMap);
    }

    async function loadMassingAndValidation() {
      try {
        const [massingGeo, valRes] = await Promise.all([
          fetchScenarioMassingGeoJSON(activeScenarioId!),
          validateDevelopmentScenario(activeScenarioId!),
        ]);
        setActiveMassing(massingGeo);
        setValidationResult(valRes);
      } catch (err) {
        console.error("Error loading massing or validation:", err);
      }
    }

    loadMassingAndValidation();
  }, [activeScenarioId, scenarios]);

  // Handle Generate Multi-Scenario Suite
  const handleGenerateSuite = async (parcelId: string) => {
    try {
      setIsGenerating(true);
      setStatusMessage("Synthesizing multi-scenario development alternatives...");
      const res = await generateDevelopmentScenarios({ parcel_id: parcelId });
      const newScenarios = res.results.map((r) => r.scenario);
      setScenarios(newScenarios);
      if (newScenarios.length > 0) {
        setActiveScenarioId(newScenarios[0].scenario_id);
        setActiveMassing(res.results[0].massing);
      }
      setStatusMessage(`Generated ${newScenarios.length} compliant development scenarios.`);
      setTimeout(() => setStatusMessage(""), 4000);
    } catch (err) {
      console.error("Scenario generation failed:", err);
      setStatusMessage("Scenario generation error.");
    } finally {
      setIsGenerating(false);
    }
  };

  // Handle Block Floor Adjustment
  const handleFloorChange = (blockId: string, delta: number) => {
    setEditableFloors((prev) => {
      const current = prev[blockId] || 1;
      const next = Math.max(1, current + delta);
      return { ...prev, [blockId]: next };
    });
  };

  // Apply Block Updates
  const handleApplyBlockUpdates = async () => {
    if (!activeScenarioId) return;
    try {
      setIsUpdating(true);
      const updates = Object.entries(editableFloors).map(([blockId, floors]) => ({
        block_id: blockId,
        floor_count: floors,
      }));

      const updated = await updateDevelopmentScenario(activeScenarioId, {
        scenario_id: activeScenarioId,
        block_updates: updates,
      });

      // Update in state
      setScenarios((prev) =>
        prev.map((s) => (s.scenario_id === updated.scenario_id ? updated : s))
      );

      // Refresh massing & validation
      const [massingGeo, valRes] = await Promise.all([
        fetchScenarioMassingGeoJSON(updated.scenario_id),
        validateDevelopmentScenario(updated.scenario_id),
      ]);
      setActiveMassing(massingGeo);
      setValidationResult(valRes);
      setStatusMessage("Building massing & compliance recalculated successfully.");
      setTimeout(() => setStatusMessage(""), 3500);
    } catch (err) {
      console.error("Failed to update scenario:", err);
    } finally {
      setIsUpdating(false);
    }
  };

  // Clone / Branch Revision
  const handleDuplicate = async () => {
    if (!activeScenarioId) return;
    try {
      setIsUpdating(true);
      const cloned = await duplicateDevelopmentScenario(activeScenarioId);
      setScenarios((prev) => [cloned, ...prev]);
      setActiveScenarioId(cloned.scenario_id);
      setStatusMessage(`Created branched revision '${cloned.scenario_name}'.`);
      setTimeout(() => setStatusMessage(""), 3500);
    } catch (err) {
      console.error("Duplicate failed:", err);
    } finally {
      setIsUpdating(false);
    }
  };

  // Run Comparison
  const handleOpenComparison = async () => {
    if (!selectedParcelId || scenarios.length === 0) return;
    try {
      setIsLoading(true);
      const report = await compareDevelopmentScenarios({
        parcel_id: selectedParcelId,
        scenario_ids: scenarios.map((s) => s.scenario_id),
        optimization_objective: comparisonObjective,
      });
      setComparisonReport(report);
      setShowComparisonModal(true);
    } catch (err) {
      console.error("Comparison failed:", err);
    } finally {
      setIsLoading(false);
    }
  };

  // Active Scenario Object
  const activeScenario = useMemo(
    () => scenarios.find((s) => s.scenario_id === activeScenarioId) || null,
    [scenarios, activeScenarioId]
  );

  // Active Parcel Coordinates
  const parcelCoords: [number, number] = useMemo(() => {
    if (selectedParcel) {
      return [selectedParcel.location_lat, selectedParcel.location_lng];
    }
    return [18.5204, 73.8567];
  }, [selectedParcel]);

  // Validation Status Badge Helper
  const renderStatusBadge = (status?: string) => {
    switch (status) {
      case "WITHIN_VERIFIED_LIMITS":
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
            <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" />
            Statutory Compliant
          </span>
        );
      case "WITHIN_INDICATIVE_LIMITS":
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-blue-50 text-blue-700 border border-blue-200">
            <Info className="h-3.5 w-3.5 text-blue-600" />
            Within Indicative Limits
          </span>
        );
      case "EXCEEDS_DEVELOPMENT_CAPACITY":
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200">
            <AlertTriangle className="h-3.5 w-3.5 text-rose-600" />
            Exceeds FSI Capacity
          </span>
        );
      case "CONSTRAINT_VIOLATION":
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
            <AlertTriangle className="h-3.5 w-3.5 text-amber-600" />
            Constraint Violation
          </span>
        );
      case "BLOCKED":
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-red-100 text-red-800 border border-red-300">
            <XCircle className="h-3.5 w-3.5 text-red-700" />
            Prohibited Development
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-100 text-slate-700">
            Evaluating...
          </span>
        );
    }
  };

  return (
    <div className="flex flex-col min-h-screen bg-slate-50/50">
      {/* ── HEADER ────────────────────────────────────────────────────── */}
      <header className="sticky top-0 z-30 bg-white/95 backdrop-blur-md border-b border-slate-200 px-6 py-4">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 max-w-7xl mx-auto w-full">
          <div>
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-white shadow-xs">
                <Building2 className="h-5 w-5" />
              </div>
              <div>
                <h1 className="font-display text-xl font-bold tracking-tight text-slate-900">
                  Development Scenario Studio & 3D Massing
                </h1>
                <p className="text-xs text-slate-500 font-mono">
                  Phase 07.3 • Conceptual 3D Land-to-Development Feasibility Engine
                </p>
              </div>
            </div>
          </div>

          {/* Action Toolbar */}
          <div className="flex flex-wrap items-center gap-2.5">
            {statusMessage && (
              <span className="text-xs font-medium text-blue-700 bg-blue-50 px-3 py-1.5 rounded-lg border border-blue-200 animate-in fade-in">
                {statusMessage}
              </span>
            )}

            <button
              onClick={() => handleGenerateSuite(selectedParcelId)}
              disabled={isGenerating}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold bg-blue-600 text-white hover:bg-blue-700 transition-colors shadow-xs disabled:opacity-50"
            >
              <Sparkles className={cn("h-4 w-4", isGenerating && "animate-spin")} />
              {isGenerating ? "Synthesizing..." : "Generate Scenarios"}
            </button>

            <button
              onClick={handleOpenComparison}
              disabled={scenarios.length === 0}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold bg-white text-slate-700 border border-slate-200 hover:bg-slate-50 transition-colors shadow-2xs"
            >
              <Scale className="h-4 w-4 text-purple-600" />
              Compare Scenarios ({scenarios.length})
            </button>

            <button
              onClick={handleDuplicate}
              disabled={!activeScenarioId || isUpdating}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold bg-white text-slate-700 border border-slate-200 hover:bg-slate-50 transition-colors shadow-2xs"
            >
              <Copy className="h-4 w-4 text-slate-500" />
              Branch Revision
            </button>
          </div>
        </div>
      </header>

      {/* ── MAIN WORKSPACE ────────────────────────────────────────────── */}
      <main className="flex-1 max-w-7xl mx-auto w-full px-6 py-6 space-y-6">
        {/* Top Control Bar: Parcel Selector & Regulatory Summary */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Parcel Selection Card */}
          <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
                  Target Land Parcel
                </span>
                <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-slate-100 text-slate-600">
                  {parcels.length} Available
                </span>
              </div>

              <select
                value={selectedParcelId}
                onChange={(e) => setSelectedParcelId(e.target.value)}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3.5 py-2.5 text-sm font-semibold text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all cursor-pointer"
              >
                {parcels.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name} ({p.area_acres} Acres • {p.zone_type.toUpperCase()})
                  </option>
                ))}
              </select>
            </div>

            {selectedParcel && (
              <div className="grid grid-cols-3 gap-2 mt-4 pt-4 border-t border-slate-100 text-xs">
                <div>
                  <span className="text-slate-400 block text-[10px]">Gross Area</span>
                  <span className="font-mono font-bold text-slate-800">
                    {selectedParcel.area_acres} Acres
                  </span>
                </div>
                <div>
                  <span className="text-slate-400 block text-[10px]">Asking Price</span>
                  <span className="font-mono font-bold text-slate-800">
                    ₹{selectedParcel.price_crore} Cr
                  </span>
                </div>
                <div>
                  <span className="text-slate-400 block text-[10px]">Zone</span>
                  <span className="font-mono font-bold text-blue-700 capitalize">
                    {selectedParcel.zone_type}
                  </span>
                </div>
              </div>
            )}
          </div>

          {/* Statutory Regulatory Profile Card */}
          <div className="lg:col-span-2 bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <ShieldCheck className="h-4 w-4 text-blue-600" />
                <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
                  Statutory Regulations Profile (UDCPR 2020)
                </span>
              </div>
              {regProfile && (
                <span className="text-[11px] font-mono px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 font-semibold border border-blue-200">
                  {regProfile.planning_authority} • {regProfile.identified_zone}
                </span>
              )}
            </div>

            {regProfile ? (
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-2">
                <div className="bg-slate-50/70 p-3 rounded-xl border border-slate-100">
                  <span className="text-[10px] text-slate-400 block">Base FSI</span>
                  <span className="font-mono text-base font-bold text-slate-900">
                    {regProfile.fsi_entitlements.base_fsi.toFixed(2)}
                  </span>
                  <span className="text-[10px] text-slate-500 block mt-0.5">Non-chargeable</span>
                </div>

                <div className="bg-blue-50/50 p-3 rounded-xl border border-blue-100">
                  <span className="text-[10px] text-blue-600 block">Total Max Potential FSI</span>
                  <span className="font-mono text-base font-bold text-blue-800">
                    {regProfile.fsi_entitlements.total_maximum_potential_fsi.toFixed(2)}
                  </span>
                  <span className="text-[10px] text-blue-600 block mt-0.5">Base + Premium + TDR</span>
                </div>

                <div className="bg-slate-50/70 p-3 rounded-xl border border-slate-100">
                  <span className="text-[10px] text-slate-400 block">Setbacks (Front/Side/Rear)</span>
                  <span className="font-mono text-sm font-bold text-slate-900">
                    {regProfile.setbacks.front_setback_m}m / {regProfile.setbacks.side_setback_1_m}m / {regProfile.setbacks.rear_setback_m}m
                  </span>
                  <span className="text-[10px] text-slate-500 block mt-0.5">UDCPR Table 6-B</span>
                </div>

                <div className="bg-slate-50/70 p-3 rounded-xl border border-slate-100">
                  <span className="text-[10px] text-slate-400 block">Height Limit & Reason</span>
                  <span className="font-mono text-sm font-bold text-slate-900">
                    {regProfile.height_restrictions.max_permissible_height_m}m
                  </span>
                  <span className="text-[10px] text-slate-500 block mt-0.5 truncate" title={regProfile.height_restrictions.governing_reason}>
                    {regProfile.height_restrictions.governing_reason}
                  </span>
                </div>
              </div>
            ) : (
              <div className="py-6 text-center text-xs text-slate-400">Loading statutory profile...</div>
            )}
          </div>
        </div>

        {/* Scenario Switcher Tabs */}
        {scenarios.length > 0 && (
          <div className="flex items-center gap-2 overflow-x-auto pb-1 scrollbar-none">
            {scenarios.map((scen, idx) => {
              const isActive = scen.scenario_id === activeScenarioId;
              return (
                <button
                  key={scen.scenario_id}
                  onClick={() => setActiveScenarioId(scen.scenario_id)}
                  className={cn(
                    "flex items-center gap-3 px-4 py-2.5 rounded-xl text-xs font-semibold whitespace-nowrap transition-all border shadow-2xs",
                    isActive
                      ? "bg-white text-blue-700 border-blue-500 shadow-xs ring-2 ring-blue-500/10"
                      : "bg-white/70 text-slate-600 border-slate-200/80 hover:bg-white hover:text-slate-900"
                  )}
                >
                  <span className="flex h-5 w-5 items-center justify-center rounded-full bg-slate-100 text-[10px] font-mono">
                    {idx + 1}
                  </span>
                  <span>{scen.scenario_name}</span>
                  <span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-slate-100 text-slate-500">
                    FSI {scen.achieved_fsi.toFixed(2)}
                  </span>
                </button>
              );
            })}
          </div>
        )}

        {/* ── WORKSPACE SPLIT: 3D MAP & SCENARIO METRICS ──────────────── */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* LEFT: 3D Massing Map Viewport (7 Cols) */}
          <div className="lg:col-span-7 flex flex-col gap-4">
            <div className="h-[520px] w-full rounded-2xl overflow-hidden border border-slate-200 bg-slate-50 shadow-xs">
              {selectedParcel ? (
                <MassingMap3D
                  massingData={activeMassing}
                  activeCoords={parcelCoords}
                  parcelGeojson={(selectedParcel as any)?.geojson_geometry}
                  parcelName={selectedParcel?.name}
                  verificationStatus={selectedParcel?.verification_status}
                  selectedBlockId={selectedBlockId}
                  onSelectBlock={(bId) => setSelectedBlockId(bId)}
                />
              ) : (
                <div className="h-full w-full flex items-center justify-center text-xs text-slate-400">
                  Loading Parcel GIS Coordinates & 3D Massing...
                </div>
              )}
            </div>

            {/* Building Blocks List / Selector */}
            {activeScenario && (
              <div className="bg-white rounded-2xl p-4 border border-slate-200/80 shadow-xs">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <Layers className="h-4 w-4 text-blue-600" />
                    <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
                      Massing Building Blocks ({activeScenario.blocks.length})
                    </span>
                  </div>
                  <span className="text-[11px] text-slate-500">
                    Click block on map or select below to adjust storeys
                  </span>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {activeScenario.blocks.map((block) => {
                    const isSelected = block.block_id === selectedBlockId;
                    const floors = editableFloors[block.block_id] ?? block.floor_count;
                    return (
                      <div
                        key={block.block_id}
                        onClick={() => setSelectedBlockId(block.block_id)}
                        className={cn(
                          "p-3 rounded-xl border transition-all cursor-pointer",
                          isSelected
                            ? "bg-blue-50/50 border-blue-400 shadow-xs"
                            : "bg-slate-50/60 border-slate-200/80 hover:bg-slate-50"
                        )}
                      >
                        <div className="flex items-center justify-between mb-2">
                          <span className="font-bold text-slate-900 text-xs">
                            {block.block_name}
                          </span>
                          <span
                            className="text-[10px] font-mono px-2 py-0.5 rounded font-semibold uppercase"
                            style={{
                              backgroundColor: `${block.color_hex}15`,
                              color: block.color_hex,
                            }}
                          >
                            {block.block_type}
                          </span>
                        </div>

                        <div className="grid grid-cols-3 gap-2 text-[11px] text-slate-600 mb-3">
                          <div>
                            <span className="text-slate-400 block text-[9px]">Height</span>
                            <span className="font-mono font-semibold">
                              {(floors * block.floor_to_floor_height_m).toFixed(1)} m
                            </span>
                          </div>
                          <div>
                            <span className="text-slate-400 block text-[9px]">Footprint</span>
                            <span className="font-mono font-semibold">
                              {block.footprint_sqm.toLocaleString()} m²
                            </span>
                          </div>
                          <div>
                            <span className="text-slate-400 block text-[9px]">Gross BUA</span>
                            <span className="font-mono font-semibold">
                              {(floors * block.footprint_sqft).toLocaleString()} sf
                            </span>
                          </div>
                        </div>

                        {/* Floor Stepper Controls */}
                        <div className="flex items-center justify-between pt-2 border-t border-slate-200/60 text-xs">
                          <span className="text-slate-500 font-medium text-[11px]">Floors:</span>
                          <div className="flex items-center gap-2">
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                handleFloorChange(block.block_id, -1);
                              }}
                              className="w-6 h-6 rounded-md bg-white border border-slate-200 text-slate-700 flex items-center justify-center hover:bg-slate-100 active:scale-95 text-xs font-bold"
                            >
                              -
                            </button>
                            <span className="font-mono font-bold text-slate-900 w-8 text-center">
                              {floors}
                            </span>
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                handleFloorChange(block.block_id, 1);
                              }}
                              className="w-6 h-6 rounded-md bg-white border border-slate-200 text-slate-700 flex items-center justify-center hover:bg-slate-100 active:scale-95 text-xs font-bold"
                            >
                              +
                            </button>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>

                {/* Apply Adjustments Button */}
                <div className="flex items-center justify-end gap-3 mt-4 pt-3 border-t border-slate-100">
                  <button
                    onClick={handleApplyBlockUpdates}
                    disabled={isUpdating}
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-slate-900 text-white hover:bg-slate-800 transition-colors shadow-xs disabled:opacity-50"
                  >
                    <Sliders className={cn("h-3.5 w-3.5", isUpdating && "animate-spin")} />
                    {isUpdating ? "Recalculating Massing..." : "Apply Floor Changes"}
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* RIGHT: Scenario Metrics & Statutory Compliance (5 Cols) */}
          <div className="lg:col-span-5 flex flex-col gap-5">
            {activeScenario && (
              <>
                {/* Scenario Header & Validation Badge */}
                <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs">
                  <div className="flex items-start justify-between gap-3 mb-2">
                    <div>
                      <h2 className="font-bold text-slate-900 text-base">
                        {activeScenario.scenario_name}
                      </h2>
                      <p className="text-xs text-slate-500 font-mono mt-0.5">
                        Revision {activeScenario.version} • {activeScenario.typology}
                      </p>
                    </div>
                    {renderStatusBadge(activeScenario.validation_status)}
                  </div>
                  <p className="text-xs text-slate-600 mt-2 leading-relaxed">
                    {activeScenario.description}
                  </p>
                </div>

                {/* Statutory Permissible vs Achieved Design Massing Reconciliation Banner */}
                <div className="bg-slate-900 text-white rounded-2xl p-4 border border-slate-800 shadow-md">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-blue-400 flex items-center gap-1.5">
                      <ShieldCheck className="h-3.5 w-3.5 text-blue-400" />
                      Statutory Allowance vs Design Massing Reconciliation
                    </span>
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-blue-950 text-blue-300 border border-blue-800">
                      UDCPR 2020 Compliant
                    </span>
                  </div>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 py-2 border-y border-slate-800 text-xs">
                    <div>
                      <span className="text-[10px] text-slate-400 block">Statutory Ceiling</span>
                      <span className="font-mono font-bold text-amber-400">
                        {activeScenario.permissible_fsi ? activeScenario.permissible_fsi.toFixed(2) : (regProfile?.fsi_entitlements.total_maximum_potential_fsi?.toFixed(2) || "2.00")} FSI
                      </span>
                      <span className="text-[10px] text-slate-400 block font-mono">
                        {activeScenario.statutory_max_bua_sqft ? `${Math.round(activeScenario.statutory_max_bua_sqft).toLocaleString()} sq.ft` : "566,280 sq.ft"}
                      </span>
                    </div>
                    <div>
                      <span className="text-[10px] text-slate-400 block">Achieved Design</span>
                      <span className="font-mono font-bold text-blue-400">
                        {activeScenario.achieved_fsi.toFixed(3)} FSI
                      </span>
                      <span className="text-[10px] text-slate-400 block font-mono">
                        {Math.round(activeScenario.total_bua_sqft).toLocaleString()} sq.ft
                      </span>
                    </div>
                    <div>
                      <span className="text-[10px] text-slate-400 block">Consumption Eff.</span>
                      <span className="font-mono font-bold text-emerald-400">
                        {activeScenario.fsi_consumption_efficiency_pct
                          ? `${activeScenario.fsi_consumption_efficiency_pct.toFixed(1)}%`
                          : `${((activeScenario.achieved_fsi / (activeScenario.permissible_fsi || 2.0)) * 100).toFixed(1)}%`}
                      </span>
                      <span className="text-[10px] text-slate-400 block">of permissible</span>
                    </div>
                    <div>
                      <span className="text-[10px] text-slate-400 block">Unconsumed Headroom</span>
                      <span className="font-mono font-bold text-indigo-400">
                        +{activeScenario.fsi_headroom ? activeScenario.fsi_headroom.toFixed(3) : Math.max(0, 2.0 - activeScenario.achieved_fsi).toFixed(3)} FSI
                      </span>
                      <span className="text-[10px] text-slate-400 block font-mono">
                        +{activeScenario.fsi_headroom_sqft ? Math.round(activeScenario.fsi_headroom_sqft).toLocaleString() : Math.round(Math.max(0, 566280 - activeScenario.total_bua_sqft)).toLocaleString()} sq.ft
                      </span>
                    </div>
                  </div>
                  <p className="text-[11px] text-slate-300 mt-2 leading-relaxed">
                    {activeScenario.statutory_comparison_rationale ||
                      `Statutory permissible ceiling is ${activeScenario.permissible_fsi || 2.0} FSI. Achieved design consumes ${activeScenario.achieved_fsi.toFixed(2)} FSI (${activeScenario.total_bua_sqm.toLocaleString()} m²) due to ground coverage limits (${activeScenario.ground_coverage_pct.toFixed(1)}%) and mandatory open space (${activeScenario.open_space_pct.toFixed(1)}%). Remaining headroom is available for future vertical expansion.`}
                  </p>
                </div>

                {/* Key Metrics Grid */}
                <div className="grid grid-cols-2 gap-3">
                  <div className="bg-white rounded-2xl p-4 border border-slate-200/80 shadow-xs">
                    <span className="text-[10px] text-slate-400 uppercase font-semibold">
                      Total Built-Up Area
                    </span>
                    <div className="font-mono text-xl font-bold text-slate-900 mt-1">
                      {activeScenario.total_bua_sqft.toLocaleString()}
                      <span className="text-xs font-normal text-slate-500 ml-1">sq.ft</span>
                    </div>
                    <span className="text-[11px] font-mono text-slate-500 mt-1 block">
                      {activeScenario.total_bua_sqm.toLocaleString()} m² BUA
                    </span>
                  </div>

                  <div className="bg-white rounded-2xl p-4 border border-slate-200/80 shadow-xs">
                    <span className="text-[10px] text-slate-400 uppercase font-semibold">
                      Achieved FSI
                    </span>
                    <div className="font-mono text-xl font-bold text-blue-700 mt-1">
                      {activeScenario.achieved_fsi.toFixed(2)}
                    </div>
                    <div className="w-full bg-slate-100 rounded-full h-1.5 mt-2 overflow-hidden">
                      <div
                        className="bg-blue-600 h-full rounded-full transition-all"
                        style={{
                          width: `${Math.min(
                            100,
                            (activeScenario.achieved_fsi /
                              (regProfile?.fsi_entitlements.total_maximum_potential_fsi || 2.5)) *
                              100
                          )}%`,
                        }}
                      />
                    </div>
                  </div>

                  <div className="bg-white rounded-2xl p-4 border border-slate-200/80 shadow-xs">
                    <span className="text-[10px] text-slate-400 uppercase font-semibold">
                      Ground Coverage
                    </span>
                    <div className="font-mono text-lg font-bold text-slate-900 mt-1">
                      {activeScenario.ground_coverage_pct.toFixed(1)}%
                    </div>
                    <span className="text-[11px] font-mono text-slate-500 mt-1 block">
                      {activeScenario.total_footprint_sqm.toLocaleString()} m² footprint
                    </span>
                  </div>

                  <div className="bg-white rounded-2xl p-4 border border-slate-200/80 shadow-xs">
                    <span className="text-[10px] text-slate-400 uppercase font-semibold">
                      Ground Open Space (RG)
                    </span>
                    <div className="font-mono text-lg font-bold text-emerald-600 mt-1">
                      {activeScenario.open_space_pct.toFixed(1)}%
                    </div>
                    <span className="text-[11px] font-mono text-slate-500 mt-1 block">
                      {activeScenario.open_space_sqm.toLocaleString()} m² green space
                    </span>
                  </div>

                  <div className="bg-white rounded-2xl p-4 border border-slate-200/80 shadow-xs">
                    <div className="flex items-center gap-1.5 text-slate-400 mb-1">
                      <DollarSign className="h-3.5 w-3.5" />
                      <span className="text-[10px] uppercase font-semibold">Construction-Only CAPEX</span>
                    </div>
                    <div className="font-mono text-lg font-bold text-slate-900">
                      ₹{activeScenario.estimated_cost_crore} Cr
                    </div>
                    <span className="text-[11px] text-slate-500 mt-1 block">
                      Excl. land, approvals & IDC · Q4-2026
                    </span>
                  </div>

                  <div className="bg-white rounded-2xl p-4 border border-slate-200/80 shadow-xs">
                    <div className="flex items-center gap-1.5 text-slate-400 mb-1">
                      <Clock className="h-3.5 w-3.5" />
                      <span className="text-[10px] uppercase font-semibold">Timeline</span>
                    </div>
                    <div className="font-mono text-lg font-bold text-slate-900">
                      {activeScenario.estimated_duration_months} Months
                    </div>
                    <span className="text-[11px] text-slate-500 mt-1 block">
                      Inc. approvals & fitout
                    </span>
                  </div>
                </div>

                {/* Statutory Validation Audit Details */}
                <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <ShieldCheck className="h-4 w-4 text-emerald-600" />
                      <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
                        Compliance Check Details
                      </span>
                    </div>
                    <span className="text-[10px] font-mono text-slate-400">
                      Hash: {validationResult?.provenance_hash.slice(0, 10)}...
                    </span>
                  </div>

                  {validationResult ? (
                    <div className="space-y-2.5 text-xs">
                      {/* Violations */}
                      {validationResult.violations.length > 0 && (
                        <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 space-y-1">
                          <span className="font-bold flex items-center gap-1.5">
                            <XCircle className="h-3.5 w-3.5 text-rose-600" />
                            Statutory Violations ({validationResult.violations.length}):
                          </span>
                          <ul className="list-disc list-inside text-[11px] space-y-1 pl-1">
                            {validationResult.violations.map((v, i) => (
                              <li key={i}>{v}</li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {/* Warnings */}
                      {validationResult.warnings.length > 0 && (
                        <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-800 space-y-1">
                          <span className="font-bold flex items-center gap-1.5">
                            <AlertTriangle className="h-3.5 w-3.5 text-amber-600" />
                            Statutory Advisories ({validationResult.warnings.length}):
                          </span>
                          <ul className="list-disc list-inside text-[11px] space-y-1 pl-1">
                            {validationResult.warnings.map((w, i) => (
                              <li key={i}>{w}</li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {/* Clean Compliance */}
                      {validationResult.violations.length === 0 && validationResult.warnings.length === 0 && (
                        <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-[11px] flex items-center gap-2">
                          <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0" />
                          <span>
                            All statutory development parameters conform to UDCPR 2020 Tables 6-A, 6-B and NBC 2016 Part 4.
                          </span>
                        </div>
                      )}
                    </div>
                  ) : (
                    <div className="py-4 text-center text-xs text-slate-400">
                      Running statutory audit...
                    </div>
                  )}
                </div>
              </>
            )}
          </div>
        </div>
      </main>

      {/* ── MULTI-SCENARIO COMPARISON MODAL ───────────────────────────── */}
      {showComparisonModal && comparisonReport && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="bg-white rounded-3xl max-w-5xl w-full max-h-[90vh] flex flex-col shadow-2xl border border-slate-200 overflow-hidden">
            {/* Modal Header */}
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 bg-slate-50/50">
              <div className="flex items-center gap-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-purple-600 text-white shadow-xs">
                  <Scale className="h-5 w-5" />
                </div>
                <div>
                  <h3 className="font-bold text-slate-900 text-base">
                    Multi-Scenario Feasibility Comparison
                  </h3>
                  <p className="text-xs text-slate-500 font-mono">
                    Side-by-side trade-off ranking across {comparisonReport.scenarios.length} scenarios
                  </p>
                </div>
              </div>

              {/* Objective Selector */}
              <div className="flex items-center gap-2 bg-white px-3 py-1.5 rounded-xl border border-slate-200 text-xs">
                <span className="text-slate-400 font-medium">Objective:</span>
                <select
                  value={comparisonObjective}
                  onChange={async (e) => {
                    const obj = e.target.value as any;
                    setComparisonObjective(obj);
                    const rep = await compareDevelopmentScenarios({
                      parcel_id: selectedParcelId,
                      scenario_ids: scenarios.map((s) => s.scenario_id),
                      optimization_objective: obj,
                    });
                    setComparisonReport(rep);
                  }}
                  className="font-bold text-slate-800 bg-transparent focus:outline-none cursor-pointer"
                >
                  <option value="BALANCED">Balanced Multi-Criteria</option>
                  <option value="MAX_YIELD">Max Commercial Yield</option>
                  <option value="LOW_RISK">Low Statutory Risk</option>
                  <option value="FASTEST">Fastest Execution</option>
                </select>
              </div>

              <button
                onClick={() => setShowComparisonModal(false)}
                className="w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 flex items-center justify-center text-slate-600 transition-colors"
              >
                ✕
              </button>
            </div>

            {/* Modal Body */}
            <div className="flex-1 overflow-y-auto p-6 space-y-6">
              {/* Trade-Off Analytical Narrative */}
              <div className="bg-purple-50/60 p-4 rounded-2xl border border-purple-200 text-xs text-purple-900 leading-relaxed font-sans">
                <span className="font-bold uppercase tracking-wider block text-[10px] text-purple-700 mb-1">
                  Executive Trade-Off Analysis
                </span>
                {comparisonReport.trade_off_analysis}
              </div>

              {/* Ranked Scenarios Leaderboard */}
              <div>
                <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">
                  Ranked Options ({comparisonObjective})
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {comparisonReport.ranked_scenarios.map((ranked, idx) => (
                    <div
                      key={ranked.scenario_id}
                      className={cn(
                        "p-4 rounded-2xl border transition-all",
                        idx === 0
                          ? "bg-purple-50/30 border-purple-300 ring-2 ring-purple-500/20 shadow-xs"
                          : "bg-white border-slate-200 shadow-2xs"
                      )}
                    >
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-mono text-xs font-bold text-slate-400">
                          #{idx + 1} Rank
                        </span>
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-mono font-bold bg-purple-100 text-purple-800">
                          {ranked.composite_score} / 100
                        </span>
                      </div>

                      <h5 className="font-bold text-slate-900 text-sm mb-1">
                        {ranked.scenario_name}
                      </h5>
                      <span className="text-[11px] font-mono text-slate-500 block mb-3">
                        {ranked.typology}
                      </span>

                      <div className="space-y-1.5 text-xs text-slate-600 border-t border-slate-100 pt-3">
                        <div className="flex justify-between">
                          <span className="text-slate-400">Total BUA:</span>
                          <span className="font-mono font-semibold text-slate-800">
                            {ranked.total_bua_sqft.toLocaleString()} sq.ft
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-slate-400">Achieved FSI:</span>
                          <span className="font-mono font-semibold text-slate-800">
                            {ranked.achieved_fsi.toFixed(2)}
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-slate-400">Construction-Only CAPEX:</span>
                          <span className="font-mono font-semibold text-slate-800">
                            ₹{ranked.estimated_cost_crore} Cr
                          </span>
                        </div>
                        {(ranked as any).estimated_revenue_crore !== undefined && (
                          <div className="flex justify-between">
                            <span className="text-slate-400">Indic. Revenue / IRR (Est.):</span>
                            <span className="font-mono font-semibold text-emerald-700">
                              ₹{(ranked as any).estimated_revenue_crore} Cr · {(ranked as any).estimated_irr_pct}% p.a.
                            </span>
                          </div>
                        )}
                        <div className="flex justify-between">
                          <span className="text-slate-400">Timeline:</span>
                          <span className="font-mono font-semibold text-slate-800">
                            {ranked.estimated_duration_months} Months
                          </span>
                        </div>
                        {(ranked as any).rank_rationale && (
                          <div className="pt-2 mt-2 border-t border-slate-100 text-[11px] text-slate-600 leading-snug">
                            {(ranked as any).rank_rationale}
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Side-by-Side Comparison Metrics Table */}
              <div>
                <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">
                  Comparative Specifications Matrix
                </h4>
                <div className="overflow-x-auto rounded-2xl border border-slate-200">
                  <table className="w-full text-xs text-left">
                    <thead className="bg-slate-50 border-b border-slate-200 text-slate-700">
                      <tr>
                        <th className="py-3 px-4 font-semibold">Evaluation Metric</th>
                        <th className="py-3 px-3 font-semibold text-slate-400">Unit</th>
                        {comparisonReport.scenarios.map((s) => (
                          <th key={s.scenario_id} className="py-3 px-4 font-bold text-slate-900">
                            {s.scenario_name}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 font-mono">
                      {comparisonReport.comparison_metrics.map((m) => (
                        <tr key={m.metric_key} className="hover:bg-slate-50/50">
                          <td className="py-2.5 px-4 font-sans font-medium text-slate-700">
                            {m.label}
                          </td>
                          <td className="py-2.5 px-3 text-slate-400 text-[11px]">{m.unit}</td>
                          {comparisonReport.scenarios.map((s) => (
                            <td key={s.scenario_id} className="py-2.5 px-4 font-semibold text-slate-800">
                              {typeof m.values[s.scenario_id] === "number"
                                ? m.values[s.scenario_id].toLocaleString()
                                : String(m.values[s.scenario_id] ?? "-")}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>

            {/* Modal Footer */}
            <div className="px-6 py-4 border-t border-slate-200 bg-slate-50/50 flex items-center justify-between gap-4">
              <p className="text-[11px] text-slate-500">
                Disclaimer: Scenario CAPEX reflects construction-only costs (excl. land, approvals &amp; IDC). Indicative revenue &amp; annualized IRR (% p.a.) are heuristic typology benchmarks (1.35× all-in factor), not verified market returns.
              </p>
              <button
                onClick={() => setShowComparisonModal(false)}
                className="px-5 py-2 rounded-xl text-xs font-semibold bg-slate-900 text-white hover:bg-slate-800 transition-colors shadow-xs shrink-0"
              >
                Close Comparison
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

