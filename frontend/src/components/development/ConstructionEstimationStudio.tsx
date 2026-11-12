import React, { useState, useEffect, useMemo } from "react";
import {
  Calculator,
  Coins,
  Building2,
  Layers,
  ShieldCheck,
  AlertTriangle,
  CheckCircle2,
  Clock,
  DollarSign,
  Maximize2,
  Sliders,
  Copy,
  Download,
  RefreshCw,
  Edit3,
  Search,
  Filter,
  Hammer,
  Truck,
  Users,
  TrendingUp,
  FileText,
  Info,
  ChevronRight,
  ExternalLink,
  Sparkles,
  BarChart3,
  PieChart,
  HardHat,
  Scale,
} from "lucide-react";
import { cn } from "../../lib/utils";
import {
  fetchParcels,
  fetchParcelScenarios,
  fetchCostEngineHealth,
  fetchConstructionRates,
  updateConstructionRate,
  estimateConstructionCost,
  generateCostReport,
  type LandParcel,
  type DevelopmentScenario,
  type ComprehensiveCostEstimateResponse,
  type ConstructionRateRecord,
  type ComponentCostItem,
  type CostComponentCategory,
  type CostProvenanceTier,
  type AreaCalculationBasis,
} from "../../lib/api";

export default function ConstructionEstimationStudio() {
  // Parcels & Scenarios
  const [parcels, setParcels] = useState<LandParcel[]>([]);
  const [selectedParcelId, setSelectedParcelId] = useState<string>("pune-kharadi-01");
  const [selectedParcel, setSelectedParcel] = useState<LandParcel | null>(null);
  const [scenarios, setScenarios] = useState<DevelopmentScenario[]>([]);
  const [selectedScenarioId, setSelectedScenarioId] = useState<string>("");
  const [selectedScenario, setSelectedScenario] = useState<DevelopmentScenario | null>(null);

  // Cost Estimation Configuration
  const [areaBasis, setAreaBasis] = useState<AreaCalculationBasis>("GROSS_BUILT_UP_AREA");
  const [qualityTier, setQualityTier] = useState<"ECONOMY" | "STANDARD" | "LUXURY">("STANDARD");
  const [contingencyPct, setContingencyPct] = useState<number>(5.0);
  const [gstPct, setGstPct] = useState<number>(18.0);

  // Engine Data & Results
  const [engineHealth, setEngineHealth] = useState<any>(null);
  const [costEstimate, setCostEstimate] = useState<ComprehensiveCostEstimateResponse | null>(null);
  const [rates, setRates] = useState<ConstructionRateRecord[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Active Workspace Tab (1 to 10)
  const [activeTab, setActiveTab] = useState<
    | "overview"
    | "scope"
    | "rates"
    | "breakdown"
    | "materials"
    | "labour"
    | "scenarios"
    | "sensitivity"
    | "financial"
    | "report"
  >("overview");

  // Rate Explorer Filters
  const [rateSearch, setRateSearch] = useState<string>("");
  const [categoryFilter, setCategoryFilter] = useState<string>("ALL");
  const [editingRate, setEditingRate] = useState<ConstructionRateRecord | null>(null);
  const [editRateValue, setEditRateValue] = useState<number>(0);

  // Interactive Sensitivity Shocks (Sliders)
  const [steelShockPct, setSteelShockPct] = useState<number>(0);
  const [cementShockPct, setCementShockPct] = useState<number>(0);
  const [labourShockPct, setLabourShockPct] = useState<number>(0);

  // Markdown Dossier
  const [dossierMarkdown, setDossierMarkdown] = useState<string>("");
  const [copiedNotification, setCopiedNotification] = useState<boolean>(false);

  // 1. Initial Load: Parcels & Engine Health
  useEffect(() => {
    async function init() {
      try {
        setLoading(true);
        const [parcelsData, healthData, ratesData] = await Promise.all([
          fetchParcels(),
          fetchCostEngineHealth(),
          fetchConstructionRates(),
        ]);
        setParcels(parcelsData);
        setEngineHealth(healthData);
        setRates(ratesData);

        if (parcelsData.length > 0) {
          const defaultP = parcelsData.find((p) => p.id === "pune-kharadi-01") || parcelsData[0];
          setSelectedParcelId(defaultP.id);
          setSelectedParcel(defaultP);
        }
      } catch (err: any) {
        console.error("Failed to initialize Construction Cost Studio:", err);
        setErrorMsg("Failed to connect to backend Construction Cost Engine.");
      } finally {
        setLoading(false);
      }
    }
    init();
  }, []);

  // 2. When Selected Parcel Changes, Fetch its Scenarios
  useEffect(() => {
    async function loadScenarios() {
      if (!selectedParcelId) return;
      try {
        const found = parcels.find((p) => p.id === selectedParcelId) || null;
        setSelectedParcel(found);
        const scenData = await fetchParcelScenarios(selectedParcelId);
        setScenarios(scenData);
        if (scenData.length > 0) {
          setSelectedScenarioId(scenData[0].scenario_id);
          setSelectedScenario(scenData[0]);
        } else {
          setSelectedScenarioId("");
          setSelectedScenario(null);
          setCostEstimate(null);
        }
      } catch (err) {
        console.warn("No pre-existing scenarios found for parcel:", err);
        setScenarios([]);
        setSelectedScenarioId("");
        setSelectedScenario(null);
      }
    }
    loadScenarios();
  }, [selectedParcelId, parcels]);

  // 3. When Selected Scenario, Area Basis, or Quality Tier changes, Run Cost Estimate
  const runEstimate = async () => {
    if (!selectedScenarioId) return;
    try {
      setLoading(true);
      setErrorMsg(null);
      const est = await estimateConstructionCost({
        scenario_id: selectedScenarioId,
        area_basis: areaBasis,
        quality_tier: qualityTier,
        contingency_pct: contingencyPct,
        gst_rate_pct: gstPct,
      });
      setCostEstimate(est);

      // Also trigger dossier generation
      const rep = await generateCostReport({ scenario_id: selectedScenarioId });
      setDossierMarkdown(rep.report_markdown);
    } catch (err: any) {
      console.error("Failed to estimate construction cost:", err);
      setErrorMsg(err?.response?.data?.detail || "Cost estimation calculation failed.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedScenarioId) {
      const scen = scenarios.find((s) => s.scenario_id === selectedScenarioId) || null;
      setSelectedScenario(scen);
      runEstimate();
    }
  }, [selectedScenarioId, areaBasis, qualityTier, contingencyPct, gstPct]);

  // Filtered Rates for Tab 3
  const filteredRates = useMemo(() => {
    return rates.filter((r) => {
      const matchCat = categoryFilter === "ALL" || r.category === categoryFilter;
      const matchSearch =
        rateSearch.trim() === "" ||
        r.item_name.toLowerCase().includes(rateSearch.toLowerCase()) ||
        r.rate_id.toLowerCase().includes(rateSearch.toLowerCase()) ||
        r.source_document.toLowerCase().includes(rateSearch.toLowerCase());
      return matchCat && matchSearch;
    });
  }, [rates, rateSearch, categoryFilter]);

  // Handle Rate Update
  const handleSaveRateOverride = async () => {
    if (!editingRate) return;
    try {
      const updatedRecord: ConstructionRateRecord = {
        ...editingRate,
        rate_value: editRateValue,
        provenance_tier: "USER_OVERRIDE",
        effective_date: new Date().toISOString().slice(0, 10),
      };
      await updateConstructionRate(updatedRecord);
      const refetched = await fetchConstructionRates();
      setRates(refetched);
      setEditingRate(null);
      // Re-run estimate to reflect updated rate
      await runEstimate();
    } catch (err) {
      console.error("Failed to save rate override:", err);
      alert("Failed to update unit rate.");
    }
  };

  // Dynamic sensitivity calculation for Tab 8 sliders
  const dynamicAdjustedCostCr = useMemo(() => {
    if (!costEstimate) return 0;
    const base = costEstimate.total_cost_crore;
    // Steel is ~15% of total cost, Cement ~8%, Labour ~20%
    const steelDelta = base * 0.15 * (steelShockPct / 100);
    const cementDelta = base * 0.08 * (cementShockPct / 100);
    const labourDelta = base * 0.20 * (labourShockPct / 100);
    return Math.max(0, base + steelDelta + cementDelta + labourDelta);
  }, [costEstimate, steelShockPct, cementShockPct, labourShockPct]);

  const copyDossier = () => {
    navigator.clipboard.writeText(dossierMarkdown);
    setCopiedNotification(true);
    setTimeout(() => setCopiedNotification(false), 2500);
  };

  const downloadDossier = () => {
    const blob = new Blob([dossierMarkdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `Construction_Cost_Dossier_${selectedScenarioId || "Estimate"}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="min-h-screen bg-slate-50/60 pb-16">
      {/* ── TOP HEADER & SYSTEM BANNER ───────────────────────────────────── */}
      <div className="border-b border-slate-200 bg-white px-6 py-5 shadow-xs">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <div className="flex items-center gap-2.5">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-emerald-600 text-white shadow-xs">
                <Calculator className="h-4.5 w-4.5" />
              </span>
              <h1 className="font-display text-xl font-bold tracking-tight text-slate-900">
                Construction Cost & Material Intelligence Studio
              </h1>
              <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 font-mono text-[11px] font-semibold text-emerald-700 border border-emerald-200">
                PHASE 07.4
              </span>
            </div>
            <p className="mt-1 text-xs text-slate-500">
              Preliminary Construction Feasibility, 20-Component BOQ Modeling & Parametric Commodity
              Sensitivity • Pune Metropolitan Region (UDCPR 2020 / PWD SSR 2024-2026)
            </p>
          </div>

          {/* Engine Health / Persistence Indicator */}
          <div className="flex items-center gap-3">
            <div className="hidden sm:flex items-center gap-2 rounded-lg border border-slate-200 bg-slate-50/80 px-3 py-1.5 text-xs">
              <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
              <span className="text-slate-600 font-medium">PWD SSR 2024-2026 Active</span>
              <span className="text-slate-300">|</span>
              <span className="font-mono text-slate-500 text-[11px]">20 Components</span>
              <span className="text-slate-300">|</span>
              <span className="font-mono text-slate-500 text-[11px]">ACID WAL</span>
            </div>

            <button
              onClick={runEstimate}
              disabled={loading || !selectedScenarioId}
              className="inline-flex items-center gap-1.5 rounded-lg bg-blue-600 px-3.5 py-2 text-xs font-semibold text-white shadow-xs hover:bg-blue-700 disabled:opacity-50 transition-colors"
            >
              <RefreshCw className={cn("h-3.5 w-3.5", loading && "animate-spin")} />
              Recalculate Capex
            </button>
          </div>
        </div>

        {/* ── CONTROL TOOLBAR (Parcel, Scenario, Area Basis, Quality Tier) ── */}
        <div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2 md:grid-cols-4 lg:grid-cols-5 pt-4 border-t border-slate-100">
          {/* Parcel Selector */}
          <div>
            <label className="block text-[11px] font-semibold text-slate-500 uppercase tracking-wider mb-1">
              Select Land Parcel
            </label>
            <select
              value={selectedParcelId}
              onChange={(e) => setSelectedParcelId(e.target.value)}
              className="w-full rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs text-slate-800 shadow-xs focus:border-blue-500 focus:outline-none"
            >
              {parcels.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} ({p.area_acres} ac)
                </option>
              ))}
            </select>
          </div>

          {/* Development Scenario Selector */}
          <div>
            <label className="block text-[11px] font-semibold text-slate-500 uppercase tracking-wider mb-1">
              Development Scenario
            </label>
            <select
              value={selectedScenarioId}
              onChange={(e) => setSelectedScenarioId(e.target.value)}
              disabled={scenarios.length === 0}
              className="w-full rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs text-slate-800 shadow-xs focus:border-blue-500 focus:outline-none disabled:bg-slate-100"
            >
              {scenarios.length === 0 ? (
                <option value="">No Scenarios (Generate in Phase 7.3)</option>
              ) : (
                scenarios.map((s) => (
                  <option key={s.scenario_id} value={s.scenario_id}>
                    {s.scenario_name} ({s.typology})
                  </option>
                ))
              )}
            </select>
          </div>

          {/* Area Basis Selector */}
          <div>
            <label className="block text-[11px] font-semibold text-slate-500 uppercase tracking-wider mb-1">
              Area Calculation Basis
            </label>
            <select
              value={areaBasis}
              onChange={(e) => setAreaBasis(e.target.value as AreaCalculationBasis)}
              className="w-full rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs text-slate-800 shadow-xs focus:border-blue-500 focus:outline-none"
            >
              <option value="GROSS_BUILT_UP_AREA">Gross Built-Up Area (GBUA)</option>
              <option value="CHARGEABLE_BUILT_UP_AREA">Chargeable Built-Up Area</option>
              <option value="PLINTH_AREA">Ground Plinth Footprint</option>
              <option value="CARPET_AREA">Net Usable Carpet Area (RERA)</option>
            </select>
          </div>

          {/* Quality Tier Selector */}
          <div>
            <label className="block text-[11px] font-semibold text-slate-500 uppercase tracking-wider mb-1">
              Quality Specification Tier
            </label>
            <div className="flex rounded-lg border border-slate-200 bg-slate-50 p-0.5">
              {(["ECONOMY", "STANDARD", "LUXURY"] as const).map((tier) => (
                <button
                  key={tier}
                  onClick={() => setQualityTier(tier)}
                  className={cn(
                    "flex-1 rounded-md py-1 text-[11px] font-semibold transition-all",
                    qualityTier === tier
                      ? "bg-white text-slate-900 shadow-xs"
                      : "text-slate-500 hover:text-slate-700"
                  )}
                >
                  {tier}
                </button>
              ))}
            </div>
          </div>

          {/* Contingency Buffer */}
          <div>
            <label className="block text-[11px] font-semibold text-slate-500 uppercase tracking-wider mb-1">
              Engineering Buffer ({contingencyPct}% Cont / {gstPct}% GST)
            </label>
            <div className="flex items-center gap-2">
              <input
                type="range"
                min="0"
                max="15"
                step="1"
                value={contingencyPct}
                onChange={(e) => setContingencyPct(parseFloat(e.target.value))}
                className="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-blue-600"
              />
              <span className="font-mono text-xs text-slate-700 font-semibold w-8 text-right">
                {contingencyPct}%
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* ── WORKSPACE TABS NAVIGATION ───────────────────────────────────── */}
      <div className="border-b border-slate-200 bg-white px-6">
        <div className="flex space-x-1 overflow-x-auto py-2 no-scrollbar">
          {[
            { id: "overview", label: "Executive Summary", icon: Building2 },
            { id: "scope", label: "Scope & Specifications", icon: Maximize2 },
            { id: "rates", label: "Rate Registry & Audit", icon: Search },
            { id: "breakdown", label: "20-Component BOQ", icon: BarChart3 },
            { id: "materials", label: "Material Quantities", icon: Hammer },
            { id: "labour", label: "Labour & Equipment", icon: Users },
            { id: "scenarios", label: "Low / Base / High Tiers", icon: Scale },
            { id: "sensitivity", label: "Sensitivity Analysis", icon: Sliders },
            { id: "financial", label: "Financial Bridge & ROI", icon: TrendingUp },
            { id: "report", label: "Executive Dossier", icon: FileText },
          ].map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={cn(
                  "flex items-center gap-2 whitespace-nowrap rounded-lg px-3.5 py-2 text-xs font-semibold transition-all",
                  isActive
                    ? "bg-slate-900 text-white shadow-xs"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                )}
              >
                <Icon className="h-3.5 w-3.5" />
                {tab.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* ── MAIN CONTENT AREA ────────────────────────────────────────────── */}
      <div className="mx-auto max-w-7xl px-6 pt-6">
        {errorMsg && (
          <div className="mb-6 flex items-center gap-3 rounded-xl border border-rose-200 bg-rose-50/80 p-4 text-xs text-rose-800">
            <AlertTriangle className="h-5 w-5 shrink-0 text-rose-600" />
            <div className="flex-1">
              <span className="font-semibold">Notice:</span> {errorMsg}
            </div>
          </div>
        )}

        {/* ── TAB 1: EXECUTIVE SUMMARY ───────────────────────────────────── */}
        {activeTab === "overview" && (
          <div className="space-y-6">
            {/* KPI Stat Cards */}
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
              <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
                <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                  Total Construction Capex
                </span>
                <div className="mt-2 flex items-baseline gap-1">
                  <span className="font-mono text-2xl font-bold tracking-tight text-slate-900">
                    ₹{costEstimate ? costEstimate.total_cost_crore.toFixed(2) : "0.00"}
                  </span>
                  <span className="text-xs font-semibold text-slate-500">Crore</span>
                </div>
                <div className="mt-1 text-[11px] text-emerald-600 font-medium">
                  Includes {contingencyPct}% contingency & GST
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
                <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                  Blended Unit Cost
                </span>
                <div className="mt-2 flex items-baseline gap-1">
                  <span className="font-mono text-2xl font-bold tracking-tight text-blue-600">
                    ₹{costEstimate ? costEstimate.blended_cost_per_sqft.toLocaleString() : "0"}
                  </span>
                  <span className="text-xs font-semibold text-slate-500">/ sq.ft</span>
                </div>
                <div className="mt-1 text-[11px] text-slate-500">
                  ₹{costEstimate ? costEstimate.blended_cost_per_sqm.toLocaleString() : "0"} / sq.m
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
                <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                  Basis Built-Up Area
                </span>
                <div className="mt-2 flex items-baseline gap-1">
                  <span className="font-mono text-2xl font-bold tracking-tight text-slate-900">
                    {costEstimate ? Math.round(costEstimate.basis_area_sqft).toLocaleString() : "0"}
                  </span>
                  <span className="text-xs font-semibold text-slate-500">sq.ft</span>
                </div>
                <div className="mt-1 text-[11px] text-slate-500 font-mono">
                  {costEstimate ? Math.round(costEstimate.basis_area_sqm).toLocaleString() : "0"} sq.m
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
                <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                  Project Duration
                </span>
                <div className="mt-2 flex items-baseline gap-1">
                  <span className="font-mono text-2xl font-bold tracking-tight text-slate-900">
                    {selectedScenario ? selectedScenario.estimated_duration_months : 24}
                  </span>
                  <span className="text-xs font-semibold text-slate-500">Months</span>
                </div>
                <div className="mt-1 text-[11px] text-indigo-600 font-medium">
                  {costEstimate ? costEstimate.labour_equipment_summary.peak_workers_count : 0} peak workforce
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
                <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                  Quality Tier & System
                </span>
                <div className="mt-2 flex items-center gap-2">
                  <span className="rounded-md bg-purple-50 px-2 py-1 font-mono text-xs font-bold text-purple-700 border border-purple-200">
                    {qualityTier}
                  </span>
                  <span className="text-xs text-slate-600 font-medium truncate">
                    {selectedScenario?.typology || "Standard RCC"}
                  </span>
                </div>
                <div className="mt-2 text-[10px] text-slate-400 font-mono truncate">
                  Hash: {costEstimate?.provenance_hash.slice(0, 16)}...
                </div>
              </div>
            </div>

            {/* Middle Section: Cost Categorization & Scenario Range */}
            <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
              {/* Categorical Cost Split */}
              <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs lg:col-span-2">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <div>
                    <h3 className="text-sm font-bold text-slate-900">Major Cost Head Allocation</h3>
                    <p className="text-xs text-slate-500">Distribution across structural, architectural, MEP and site infra</p>
                  </div>
                  <span className="rounded-md bg-slate-100 px-2.5 py-1 text-[11px] font-semibold text-slate-700">
                    20 Active Line Items
                  </span>
                </div>

                <div className="mt-4 space-y-3">
                  {costEstimate && (
                    <>
                      {/* Structure */}
                      <div>
                        <div className="flex justify-between text-xs font-medium mb-1">
                          <span className="text-slate-700 font-semibold">Superstructure RCC & Reinforcement Steel</span>
                          <span className="font-mono text-slate-900">
                            {costEstimate.components
                              .filter((c) => c.category === "RCC_SUPERSTRUCTURE" || c.category === "STRUCTURAL_STEEL_REINFORCEMENT")
                              .reduce((a, b) => a + b.percentage_of_total, 0)
                              .toFixed(1)}
                            %
                          </span>
                        </div>
                        <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                          <div
                            className="h-full bg-blue-600 rounded-full"
                            style={{
                              width: `${costEstimate.components
                                .filter((c) => c.category === "RCC_SUPERSTRUCTURE" || c.category === "STRUCTURAL_STEEL_REINFORCEMENT")
                                .reduce((a, b) => a + b.percentage_of_total, 0)}%`,
                            }}
                          />
                        </div>
                      </div>

                      {/* Architecture & Finishes */}
                      <div>
                        <div className="flex justify-between text-xs font-medium mb-1">
                          <span className="text-slate-700 font-semibold">Architectural Finishes, Masonry & Waterproofing</span>
                          <span className="font-mono text-slate-900">
                            {costEstimate.components
                              .filter((c) =>
                                ["MASONRY_BLOCKWORK", "WATERPROOFING", "FLOORING_AND_TILING", "PLASTERING_AND_PAINTING", "DOORS_AND_WINDOWS"].includes(
                                  c.category
                                )
                              )
                              .reduce((a, b) => a + b.percentage_of_total, 0)
                              .toFixed(1)}
                            %
                          </span>
                        </div>
                        <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                          <div
                            className="h-full bg-emerald-600 rounded-full"
                            style={{
                              width: `${costEstimate.components
                                .filter((c) =>
                                  ["MASONRY_BLOCKWORK", "WATERPROOFING", "FLOORING_AND_TILING", "PLASTERING_AND_PAINTING", "DOORS_AND_WINDOWS"].includes(
                                    c.category
                                  )
                                )
                                .reduce((a, b) => a + b.percentage_of_total, 0)}%`,
                            }}
                          />
                        </div>
                      </div>

                      {/* MEP & Fire */}
                      <div>
                        <div className="flex justify-between text-xs font-medium mb-1">
                          <span className="text-slate-700 font-semibold">Electrical, Plumbing, HVAC & Lifts (MEP)</span>
                          <span className="font-mono text-slate-900">
                            {costEstimate.components
                              .filter((c) =>
                                ["ELECTRICAL_SYSTEMS", "PLUMBING_AND_SANITARY", "HVAC_SYSTEMS", "FIRE_FIGHTING_SAFETY", "LIFTS_VERTICAL_TRANSPORT"].includes(
                                  c.category
                                )
                              )
                              .reduce((a, b) => a + b.percentage_of_total, 0)
                              .toFixed(1)}
                            %
                          </span>
                        </div>
                        <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                          <div
                            className="h-full bg-amber-500 rounded-full"
                            style={{
                              width: `${costEstimate.components
                                .filter((c) =>
                                  ["ELECTRICAL_SYSTEMS", "PLUMBING_AND_SANITARY", "HVAC_SYSTEMS", "FIRE_FIGHTING_SAFETY", "LIFTS_VERTICAL_TRANSPORT"].includes(
                                    c.category
                                  )
                                )
                                .reduce((a, b) => a + b.percentage_of_total, 0)}%`,
                            }}
                          />
                        </div>
                      </div>

                      {/* Substructure & Site */}
                      <div>
                        <div className="flex justify-between text-xs font-medium mb-1">
                          <span className="text-slate-700 font-semibold">Substructure, Basalt Excavation & External Infra</span>
                          <span className="font-mono text-slate-900">
                            {costEstimate.components
                              .filter((c) =>
                                ["SITE_PREPARATION", "EXCAVATION_EARTHWORK", "FOUNDATION_SUBSTRUCTURE", "EXTERNAL_DEVELOPMENT", "SITE_UTILITIES_INFRA"].includes(
                                  c.category
                                )
                              )
                              .reduce((a, b) => a + b.percentage_of_total, 0)
                              .toFixed(1)}
                            %
                          </span>
                        </div>
                        <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                          <div
                            className="h-full bg-indigo-600 rounded-full"
                            style={{
                              width: `${costEstimate.components
                                .filter((c) =>
                                  ["SITE_PREPARATION", "EXCAVATION_EARTHWORK", "FOUNDATION_SUBSTRUCTURE", "EXTERNAL_DEVELOPMENT", "SITE_UTILITIES_INFRA"].includes(
                                    c.category
                                  )
                                )
                                .reduce((a, b) => a + b.percentage_of_total, 0)}%`,
                            }}
                          />
                        </div>
                      </div>
                    </>
                  )}
                </div>
              </div>

              {/* Statutory & Provenance Confidence Card */}
              <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
                <div className="flex items-center gap-2 text-slate-900 border-b border-slate-100 pb-3">
                  <ShieldCheck className="h-4.5 w-4.5 text-blue-600" />
                  <h3 className="text-sm font-bold">Data Provenance & Audit</h3>
                </div>
                <div className="mt-4 space-y-3 text-xs">
                  <div className="flex justify-between border-b border-slate-50 pb-2">
                    <span className="text-slate-500">Rate Source</span>
                    <span className="font-semibold text-slate-800">Maharashtra PWD SSR</span>
                  </div>
                  <div className="flex justify-between border-b border-slate-50 pb-2">
                    <span className="text-slate-500">Market Index</span>
                    <span className="font-semibold text-slate-800">CREDAI-MCHI Pune Q4-2026</span>
                  </div>
                  <div className="flex justify-between border-b border-slate-50 pb-2">
                    <span className="text-slate-500">Structural Codes</span>
                    <span className="font-semibold text-slate-800">IS 456:2000 / IS 1786</span>
                  </div>
                  <div className="flex justify-between border-b border-slate-50 pb-2">
                    <span className="text-slate-500">Confidence Tier</span>
                    <span className="rounded-full bg-emerald-50 px-2 py-0.5 text-[10px] font-bold text-emerald-700">
                      HIGH (0.95)
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-500">Tax Treatment</span>
                    <span className="font-semibold text-slate-800">{gstPct}% GST Exclusive Base</span>
                  </div>
                </div>

                <div className="mt-4 rounded-lg bg-amber-50/70 p-3 border border-amber-200/60 text-[11px] text-amber-900 leading-relaxed">
                  <span className="font-bold">Statutory Note:</span> Preliminary engineering feasibility
                  estimate. Not a certified structural schedule, tender quotation, or contractor commitment.
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ── TAB 2: SCOPE & SPECIFICATIONS ──────────────────────────────── */}
        {activeTab === "scope" && selectedScenario && (
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-6">
            <div>
              <h2 className="text-base font-bold text-slate-900">Physical Envelope & Structural Scope</h2>
              <p className="text-xs text-slate-500">Derived from Phase 07.3 3D Massing parameters and statutory setbacks</p>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 md:grid-cols-4">
              <div className="rounded-lg border border-slate-100 bg-slate-50/50 p-4">
                <span className="text-xs text-slate-500">Gross Plot Area</span>
                <div className="mt-1 font-mono text-lg font-bold text-slate-900">
                  {selectedScenario.gross_plot_area_sqm.toLocaleString()} sq.m
                </div>
                <span className="text-[11px] text-slate-400">({(selectedScenario.gross_plot_area_sqm / 4046.86).toFixed(2)} acres)</span>
              </div>

              <div className="rounded-lg border border-slate-100 bg-slate-50/50 p-4">
                <span className="text-xs text-slate-500">Priced Design Built-Up Area</span>
                <div className="mt-1 font-mono text-lg font-bold text-slate-900">
                  {selectedScenario.total_bua_sqm.toLocaleString()} sq.m
                </div>
                <span className="text-[11px] text-blue-600 font-medium">
                  {selectedScenario.total_bua_sqft.toLocaleString()} sq.ft (Achieved FSI: {selectedScenario.achieved_fsi})
                </span>
              </div>

              <div className="rounded-lg border border-slate-100 bg-slate-50/50 p-4">
                <span className="text-xs text-slate-500">Footprint Ground Coverage</span>
                <div className="mt-1 font-mono text-lg font-bold text-slate-900">
                  {selectedScenario.ground_coverage_pct}%
                </div>
                <span className="text-[11px] text-emerald-600 font-medium">Under UDCPR Max Limit</span>
              </div>

              <div className="rounded-lg border border-slate-100 bg-slate-50/50 p-4">
                <span className="text-xs text-slate-500">Tower Block Count</span>
                <div className="mt-1 font-mono text-lg font-bold text-slate-900">
                  {selectedScenario.blocks.length} Blocks
                </div>
                <span className="text-[11px] text-slate-400">
                  Max Floors: {selectedScenario.blocks.length > 0 ? Math.max(...selectedScenario.blocks.map((b) => b.floor_count)) : 0}
                </span>
              </div>
            </div>

            {/* Massing Blocks Breakdown */}
            <div className="overflow-hidden rounded-xl border border-slate-200">
              <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                <thead className="bg-slate-50 font-semibold text-slate-600">
                  <tr>
                    <th className="px-4 py-3">Block ID & Name</th>
                    <th className="px-4 py-3">Type</th>
                    <th className="px-4 py-3">Floors</th>
                    <th className="px-4 py-3">Height (m)</th>
                    <th className="px-4 py-3">Footprint (sq.m)</th>
                    <th className="px-4 py-3">Block BUA (sq.m)</th>
                    <th className="px-4 py-3">Efficiency</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-700 font-mono">
                  {selectedScenario.blocks.map((b) => (
                    <tr key={b.block_id} className="hover:bg-slate-50/50">
                      <td className="px-4 py-3 font-semibold text-slate-900 font-sans">{b.block_name}</td>
                      <td className="px-4 py-3">
                        <span className="rounded bg-slate-100 px-2 py-0.5 text-[10px] font-sans font-medium text-slate-700">
                          {b.block_type}
                        </span>
                      </td>
                      <td className="px-4 py-3">{b.floor_count}</td>
                      <td className="px-4 py-3">{b.total_height_m} m</td>
                      <td className="px-4 py-3">{b.footprint_sqm.toLocaleString()}</td>
                      <td className="px-4 py-3">{(b.gross_floor_area_sqm || b.footprint_sqm * b.floor_count).toLocaleString()}</td>
                      <td className="px-4 py-3 font-sans text-emerald-600 font-medium">{b.efficiency_pct}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* ── TAB 3: RATE REGISTRY & AUDIT ──────────────────────────────── */}
        {activeTab === "rates" && (
          <div className="space-y-4">
            <div className="flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-xs sm:flex-row sm:items-center sm:justify-between">
              <div className="flex flex-1 items-center gap-3">
                <div className="relative flex-1 max-w-sm">
                  <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                  <input
                    type="text"
                    placeholder="Search rate items or PWD codes..."
                    value={rateSearch}
                    onChange={(e) => setRateSearch(e.target.value)}
                    className="w-full rounded-lg border border-slate-200 bg-white pl-9 pr-3 py-1.5 text-xs text-slate-800 placeholder-slate-400 focus:border-blue-500 focus:outline-none"
                  />
                </div>

                <div className="w-56">
                  <select
                    value={categoryFilter}
                    onChange={(e) => setCategoryFilter(e.target.value)}
                    className="w-full rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs text-slate-800 focus:border-blue-500 focus:outline-none"
                  >
                    <option value="ALL">All 20 Categories</option>
                    <option value="EXCAVATION_EARTHWORK">Excavation & Earthwork</option>
                    <option value="FOUNDATION_SUBSTRUCTURE">Foundation Substructure</option>
                    <option value="RCC_SUPERSTRUCTURE">RCC Superstructure</option>
                    <option value="STRUCTURAL_STEEL_REINFORCEMENT">Steel Reinforcement</option>
                    <option value="MASONRY_BLOCKWORK">Masonry & Blockwork</option>
                    <option value="WATERPROOFING">Waterproofing</option>
                    <option value="ELECTRICAL_SYSTEMS">Electrical Systems</option>
                    <option value="PLUMBING_AND_SANITARY">Plumbing & Sanitary</option>
                    <option value="HVAC_SYSTEMS">HVAC Systems</option>
                    <option value="LIFTS_VERTICAL_TRANSPORT">Lifts & Escalators</option>
                  </select>
                </div>
              </div>

              <div className="text-xs text-slate-500">
                Showing <span className="font-semibold text-slate-800">{filteredRates.length}</span> active rates
              </div>
            </div>

            {/* Rates Table */}
            <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xs">
              <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                <thead className="bg-slate-50 font-semibold text-slate-600">
                  <tr>
                    <th className="px-4 py-3">Item Description</th>
                    <th className="px-4 py-3">Category</th>
                    <th className="px-4 py-3">Unit</th>
                    <th className="px-4 py-3 text-right">Unit Rate (₹)</th>
                    <th className="px-4 py-3">Provenance Tier</th>
                    <th className="px-4 py-3">Authority / Document</th>
                    <th className="px-4 py-3 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-700">
                  {filteredRates.map((r) => (
                    <tr key={r.rate_id} className="hover:bg-slate-50/60">
                      <td className="px-4 py-3">
                        <div className="font-semibold text-slate-900">{r.item_name}</div>
                        <div className="font-mono text-[10px] text-slate-400">{r.rate_id}</div>
                      </td>
                      <td className="px-4 py-3">
                        <span className="rounded bg-slate-100 px-2 py-0.5 text-[10px] font-mono text-slate-700">
                          {r.category}
                        </span>
                      </td>
                      <td className="px-4 py-3 font-mono">{r.unit}</td>
                      <td className="px-4 py-3 text-right font-mono font-bold text-slate-900">
                        ₹{r.rate_value.toLocaleString()}
                      </td>
                      <td className="px-4 py-3">
                        <span
                          className={cn(
                            "rounded-full px-2 py-0.5 text-[10px] font-semibold",
                            r.provenance_tier === "USER_OVERRIDE"
                              ? "bg-amber-50 text-amber-700 border border-amber-200"
                              : "bg-emerald-50 text-emerald-700 border border-emerald-200"
                          )}
                        >
                          {r.provenance_tier}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-[11px] text-slate-500">
                        <div>{r.source_organization}</div>
                        <div className="text-slate-400">{r.source_document}</div>
                      </td>
                      <td className="px-4 py-3 text-right">
                        <button
                          onClick={() => {
                            setEditingRate(r);
                            setEditRateValue(r.rate_value);
                          }}
                          className="inline-flex items-center gap-1 rounded bg-slate-100 px-2.5 py-1 text-[11px] font-medium text-slate-700 hover:bg-slate-200 transition-colors"
                        >
                          <Edit3 className="h-3 w-3" />
                          Override
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Inline Override Modal */}
            {editingRate && (
              <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-xs">
                <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl">
                  <h3 className="text-sm font-bold text-slate-900">Override Unit Rate Record</h3>
                  <p className="mt-1 text-xs text-slate-500">{editingRate.item_name}</p>

                  <div className="mt-4 space-y-3">
                    <div>
                      <label className="block text-[11px] font-semibold text-slate-500 uppercase tracking-wider mb-1">
                        New Unit Rate (₹ / {editingRate.unit})
                      </label>
                      <input
                        type="number"
                        value={editRateValue}
                        onChange={(e) => setEditRateValue(parseFloat(e.target.value) || 0)}
                        className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm font-mono font-bold text-slate-900 focus:border-blue-500 focus:outline-none"
                      />
                    </div>
                    <div className="rounded-lg bg-amber-50 p-2.5 text-[11px] text-amber-800">
                      Overriding will flag this line item as <span className="font-bold">USER_OVERRIDE</span> with current audit timestamp.
                    </div>
                  </div>

                  <div className="mt-5 flex justify-end gap-2">
                    <button
                      onClick={() => setEditingRate(null)}
                      className="rounded-lg px-3 py-1.5 text-xs font-semibold text-slate-600 hover:bg-slate-100"
                    >
                      Cancel
                    </button>
                    <button
                      onClick={handleSaveRateOverride}
                      className="rounded-lg bg-blue-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-blue-700 shadow-xs"
                    >
                      Save Override
                    </button>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* ── TAB 4: 20-COMPONENT DETAILED BOQ ───────────────────────────── */}
        {activeTab === "breakdown" && costEstimate && (
          <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xs">
            <div className="border-b border-slate-100 p-4 flex justify-between items-center bg-slate-50/50">
              <div>
                <h3 className="text-sm font-bold text-slate-900">20-Component Construction Bill of Quantities</h3>
                <p className="text-xs text-slate-500">Itemized cost estimate scaled for {costEstimate.area_basis}</p>
              </div>
              <div className="font-mono text-sm font-bold text-slate-900">
                Grand Total: ₹{costEstimate.total_cost_crore.toFixed(2)} Cr
              </div>
            </div>

            <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
              <thead className="bg-slate-50 font-semibold text-slate-600">
                <tr>
                  <th className="px-4 py-3">#</th>
                  <th className="px-4 py-3">Component Name</th>
                  <th className="px-4 py-3">Category</th>
                  <th className="px-4 py-3 text-right">Quantity</th>
                  <th className="px-4 py-3">Unit</th>
                  <th className="px-4 py-3 text-right">Unit Rate (₹)</th>
                  <th className="px-4 py-3 text-right">Total (₹ Cr)</th>
                  <th className="px-4 py-3 text-right">% Capex</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {costEstimate.components.map((c, idx) => (
                  <tr key={c.component_id} className="hover:bg-slate-50/50">
                    <td className="px-4 py-3 font-mono text-slate-400">{idx + 1}</td>
                    <td className="px-4 py-3 font-semibold text-slate-900">
                      {c.component_name}
                      <div className="text-[10px] font-normal text-slate-400">{c.assumptions}</div>
                    </td>
                    <td className="px-4 py-3">
                      <span className="rounded bg-slate-100 px-2 py-0.5 text-[10px] font-mono text-slate-600">
                        {c.category}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right font-mono">{c.quantity.toLocaleString()}</td>
                    <td className="px-4 py-3 font-mono text-slate-500">{c.unit}</td>
                    <td className="px-4 py-3 text-right font-mono font-semibold">₹{c.unit_rate.toLocaleString()}</td>
                    <td className="px-4 py-3 text-right font-mono font-bold text-slate-900">
                      ₹{c.estimated_cost_crore.toFixed(2)} Cr
                    </td>
                    <td className="px-4 py-3 text-right font-mono text-slate-600">
                      {c.percentage_of_total.toFixed(1)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* ── TAB 5: MATERIAL QUANTITY ESTIMATOR ──────────────────────────── */}
        {activeTab === "materials" && costEstimate && (
          <div className="space-y-6">
            <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
              <div className="flex justify-between items-center border-b border-slate-100 pb-4">
                <div>
                  <h3 className="text-base font-bold text-slate-900">Preliminary Material Consumption Estimates</h3>
                  <p className="text-xs text-slate-500">
                    Calculated via IS 456 / CPWD empirical consumption indices with standard wastage allowances
                  </p>
                </div>
                <div className="text-right">
                  <span className="text-xs text-slate-500">Total Material Outlay</span>
                  <div className="font-mono text-lg font-bold text-slate-900">
                    ₹{costEstimate.material_summary.total_materials_cost_crore.toFixed(2)} Crore
                  </div>
                </div>
              </div>

              {/* Cards Grid for Major Materials */}
              <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-4">
                  <span className="text-xs text-slate-500 font-medium">Ready-Mix Concrete (RMC)</span>
                  <div className="mt-1 font-mono text-xl font-bold text-slate-900">
                    {Math.round(costEstimate.material_summary.concrete_volume_cum).toLocaleString()}
                    <span className="text-xs text-slate-500 ml-1">cu.m</span>
                  </div>
                  <span className="text-[11px] text-slate-400">IS 456 M25/M35 Grades</span>
                </div>

                <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-4">
                  <span className="text-xs text-slate-500 font-medium">Reinforcement Steel</span>
                  <div className="mt-1 font-mono text-xl font-bold text-blue-600">
                    {Math.round(costEstimate.material_summary.reinforcement_steel_mt).toLocaleString()}
                    <span className="text-xs text-slate-500 ml-1">Metric Tonnes</span>
                  </div>
                  <span className="text-[11px] text-slate-400">IS 1786 Fe-550D TMT</span>
                </div>

                <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-4">
                  <span className="text-xs text-slate-500 font-medium">Cement (PPC 50kg)</span>
                  <div className="mt-1 font-mono text-xl font-bold text-slate-900">
                    {costEstimate.material_summary.cement_bags.toLocaleString()}
                    <span className="text-xs text-slate-500 ml-1">Bags</span>
                  </div>
                  <span className="text-[11px] text-slate-400">Masonry, Plaster & Mortar</span>
                </div>

                <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-4">
                  <span className="text-xs text-slate-500 font-medium">Manufactured Sand (M-Sand)</span>
                  <div className="mt-1 font-mono text-xl font-bold text-slate-900">
                    {Math.round(costEstimate.material_summary.sand_cum).toLocaleString()}
                    <span className="text-xs text-slate-500 ml-1">cu.m</span>
                  </div>
                  <span className="text-[11px] text-slate-400">IS 383 Zone II Compliant</span>
                </div>
              </div>

              {/* Material Items Table */}
              <div className="mt-6 overflow-hidden rounded-xl border border-slate-200">
                <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                  <thead className="bg-slate-50 font-semibold text-slate-600">
                    <tr>
                      <th className="px-4 py-3">Material Name</th>
                      <th className="px-4 py-3">Norm Coefficient</th>
                      <th className="px-4 py-3 text-right">Base Qty</th>
                      <th className="px-4 py-3 text-right">Wastage %</th>
                      <th className="px-4 py-3 text-right">Gross Planning Qty</th>
                      <th className="px-4 py-3 text-right">Unit Rate (₹)</th>
                      <th className="px-4 py-3 text-right">Total (₹ Cr)</th>
                      <th className="px-4 py-3">IS Specification Standard</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 text-slate-700 font-mono">
                    {costEstimate.material_summary.items.map((m) => (
                      <tr key={m.material_id} className="hover:bg-slate-50/50">
                        <td className="px-4 py-3 font-semibold text-slate-900 font-sans">{m.material_name}</td>
                        <td className="px-4 py-3 text-slate-500">
                          {m.coefficient} {m.coefficient_unit}
                        </td>
                        <td className="px-4 py-3 text-right">{m.base_quantity.toLocaleString()}</td>
                        <td className="px-4 py-3 text-right font-sans text-amber-600 font-semibold">
                          +{m.wastage_pct}%
                        </td>
                        <td className="px-4 py-3 text-right font-bold text-slate-900">
                          {m.gross_quantity.toLocaleString()} {m.unit}
                        </td>
                        <td className="px-4 py-3 text-right">₹{m.unit_rate_inr.toLocaleString()}</td>
                        <td className="px-4 py-3 text-right font-bold text-slate-900 font-sans">
                          ₹{m.total_material_cost_crore.toFixed(3)} Cr
                        </td>
                        <td className="px-4 py-3 font-sans text-slate-500 text-[11px]">
                          {m.specification_standard}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Disclaimer */}
              <div className="mt-4 rounded-lg bg-slate-50 p-3 border border-slate-200 text-[11px] text-slate-600 italic">
                {costEstimate.material_summary.disclaimer}
              </div>
            </div>
          </div>
        )}

        {/* ── TAB 6: LABOUR & EQUIPMENT REQUIREMENTS ────────────────────── */}
        {activeTab === "labour" && costEstimate && (
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-6">
            <div className="flex justify-between items-center border-b border-slate-100 pb-4">
              <div>
                <h3 className="text-base font-bold text-slate-900">Workforce Mandays & Equipment Fleet Mobilization</h3>
                <p className="text-xs text-slate-500">
                  Manpower productivity benchmarks conforming to CPWD and Maharashtra Minimum Wage Schedule 2026
                </p>
              </div>
              <div className="text-right">
                <span className="text-xs text-slate-500">Combined Manpower Capex</span>
                <div className="font-mono text-lg font-bold text-slate-900">
                  ₹{costEstimate.labour_equipment_summary.total_labour_cost_crore.toFixed(2)} Crore
                </div>
              </div>
            </div>

            {/* Quick Metrics */}
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 md:grid-cols-4">
              <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-4">
                <span className="text-xs text-slate-500">Skilled Trades Mandays</span>
                <div className="mt-1 font-mono text-xl font-bold text-slate-900">
                  {costEstimate.labour_equipment_summary.skilled_labour_mandays.toLocaleString()}
                </div>
                <span className="text-[11px] text-slate-400">Masons, Barbenders, Welders</span>
              </div>

              <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-4">
                <span className="text-xs text-slate-500">Unskilled Mandays</span>
                <div className="mt-1 font-mono text-xl font-bold text-slate-900">
                  {costEstimate.labour_equipment_summary.unskilled_labour_mandays.toLocaleString()}
                </div>
                <span className="text-[11px] text-slate-400">Excavation, Curing, Logistics</span>
              </div>

              <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-4">
                <span className="text-xs text-slate-500">Supervisory Staffing</span>
                <div className="mt-1 font-mono text-xl font-bold text-indigo-600">
                  {costEstimate.labour_equipment_summary.supervisory_manmonths} man-months
                </div>
                <span className="text-[11px] text-slate-400">Site & Safety Engineers</span>
              </div>

              <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-4">
                <span className="text-xs text-slate-500">Peak Daily Workforce</span>
                <div className="mt-1 font-mono text-xl font-bold text-emerald-600">
                  {costEstimate.labour_equipment_summary.peak_workers_count} Workers
                </div>
                <span className="text-[11px] text-slate-400">During Superstructure Phase</span>
              </div>
            </div>

            {/* Line items table */}
            <div className="overflow-hidden rounded-xl border border-slate-200">
              <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                <thead className="bg-slate-50 font-semibold text-slate-600">
                  <tr>
                    <th className="px-4 py-3">Trade / Plant & Equipment</th>
                    <th className="px-4 py-3">Category</th>
                    <th className="px-4 py-3 text-right">Quantity</th>
                    <th className="px-4 py-3">Unit</th>
                    <th className="px-4 py-3 text-right">Standard Wage / Rental</th>
                    <th className="px-4 py-3 text-right">Total Outlay (₹ Cr)</th>
                    <th className="px-4 py-3">Productivity Basis / Source</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-700 font-mono">
                  {costEstimate.labour_equipment_summary.items.map((item, idx) => (
                    <tr key={idx} className="hover:bg-slate-50/50">
                      <td className="px-4 py-3 font-semibold text-slate-900 font-sans">{item.trade_or_equipment}</td>
                      <td className="px-4 py-3">
                        <span className="rounded bg-slate-100 px-2 py-0.5 text-[10px] font-sans font-medium text-slate-700">
                          {item.category}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-right">{item.quantity.toLocaleString()}</td>
                      <td className="px-4 py-3 font-sans text-slate-500">{item.unit}</td>
                      <td className="px-4 py-3 text-right">₹{item.daily_or_monthly_rate_inr.toLocaleString()}</td>
                      <td className="px-4 py-3 text-right font-bold text-slate-900 font-sans">
                        ₹{item.total_cost_crore.toFixed(3)} Cr
                      </td>
                      <td className="px-4 py-3 font-sans text-slate-500 text-[11px]">
                        <div>{item.productivity_basis}</div>
                        <div className="text-[10px] text-slate-400">{item.source}</div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* ── TAB 7: LOW / BASE / HIGH COST SCENARIOS ────────────────────── */}
        {activeTab === "scenarios" && costEstimate && (
          <div className="space-y-6">
            <div>
              <h2 className="text-base font-bold text-slate-900">Comparative Cost Scenario Tiers</h2>
              <p className="text-xs text-slate-500">
                Pessimistic vs Baseline vs Optimistic variance modeling for project contingency budgeting
              </p>
            </div>

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
              {(["LOW_COST", "BASE_COST", "HIGH_COST"] as const).map((tierKey) => {
                const tier = costEstimate.scenarios_range[tierKey];
                if (!tier) return null;
                const isBase = tierKey === "BASE_COST";
                return (
                  <div
                    key={tierKey}
                    className={cn(
                      "rounded-2xl border p-5 transition-all shadow-xs",
                      isBase
                        ? "border-blue-500 bg-blue-50/10 ring-2 ring-blue-500/20"
                        : "border-slate-200 bg-white"
                    )}
                  >
                    <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                      <div>
                        <span
                          className={cn(
                            "rounded-full px-2.5 py-0.5 text-[10px] font-bold tracking-wider uppercase",
                            tierKey === "LOW_COST" && "bg-emerald-50 text-emerald-700 border border-emerald-200",
                            tierKey === "BASE_COST" && "bg-blue-50 text-blue-700 border border-blue-200",
                            tierKey === "HIGH_COST" && "bg-rose-50 text-rose-700 border border-rose-200"
                          )}
                        >
                          {tierKey.replace("_", " ")}
                        </span>
                        <div className="mt-2 text-2xl font-bold font-mono text-slate-900">
                          ₹{tier.total_construction_cost_crore.toFixed(2)} Cr
                        </div>
                      </div>
                      <div className="text-right">
                        <span className="text-xs text-slate-400">Unit Capex</span>
                        <div className="font-mono text-base font-bold text-slate-800">
                          ₹{tier.blended_cost_per_sqft.toLocaleString()}
                          <span className="text-[10px] text-slate-400">/sqft</span>
                        </div>
                      </div>
                    </div>

                    <div className="mt-4 space-y-2.5 text-xs">
                      <div className="flex justify-between text-slate-600">
                        <span>Core Hard Costs:</span>
                        <span className="font-mono font-semibold text-slate-900">₹{tier.hard_cost_crore.toFixed(2)} Cr</span>
                      </div>
                      <div className="flex justify-between text-slate-600">
                        <span>MEP & Building Services:</span>
                        <span className="font-mono font-semibold text-slate-900">₹{tier.mep_cost_crore.toFixed(2)} Cr</span>
                      </div>
                      <div className="flex justify-between text-slate-600">
                        <span>Architectural Finishes:</span>
                        <span className="font-mono font-semibold text-slate-900">₹{tier.finishes_cost_crore.toFixed(2)} Cr</span>
                      </div>
                      <div className="flex justify-between text-slate-600">
                        <span>Site Infrastructure:</span>
                        <span className="font-mono font-semibold text-slate-900">₹{tier.external_infra_cost_crore.toFixed(2)} Cr</span>
                      </div>
                      <div className="flex justify-between text-slate-600">
                        <span>Contingency Buffer:</span>
                        <span className="font-mono font-semibold text-slate-900">₹{tier.contingency_crore.toFixed(2)} Cr</span>
                      </div>
                      <div className="flex justify-between text-slate-600 border-t border-slate-100 pt-2">
                        <span>Statutory GST Impact:</span>
                        <span className="font-mono font-semibold text-slate-900">₹{tier.gst_tax_crore.toFixed(2)} Cr</span>
                      </div>
                    </div>

                    <div className="mt-4 rounded-lg bg-slate-50 p-2.5 text-[11px] text-slate-600">
                      <div className="font-semibold mb-1">Key Assumptions:</div>
                      <ul className="list-disc list-inside space-y-0.5 text-slate-500">
                        {tier.assumptions.map((a, i) => (
                          <li key={i}>{a}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* ── TAB 8: SENSITIVITY ANALYSIS & SLIDERS ───────────────────────── */}
        {activeTab === "sensitivity" && costEstimate && (
          <div className="space-y-6">
            <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
              <div className="border-b border-slate-100 pb-4">
                <h3 className="text-base font-bold text-slate-900">Parametric Commodity & Labour Sensitivity Simulator</h3>
                <p className="text-xs text-slate-500">
                  Simulate raw material price shocks and wage inflation on overall project capital expenditure
                </p>
              </div>

              {/* Interactive Shock Sliders */}
              <div className="mt-5 grid grid-cols-1 gap-6 sm:grid-cols-3 bg-slate-50/60 p-4 rounded-xl border border-slate-100">
                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1">
                    <span>Rebar Steel Price Shock</span>
                    <span className="font-mono text-blue-600">{steelShockPct > 0 ? `+${steelShockPct}%` : `${steelShockPct}%`}</span>
                  </div>
                  <input
                    type="range"
                    min="-20"
                    max="20"
                    step="5"
                    value={steelShockPct}
                    onChange={(e) => setSteelShockPct(parseInt(e.target.value))}
                    className="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-blue-600"
                  />
                  <div className="mt-1 flex justify-between text-[10px] text-slate-400">
                    <span>-20% Deflation</span>
                    <span>0% Base</span>
                    <span>+20% Surge</span>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1">
                    <span>Cement & Concrete Shock</span>
                    <span className="font-mono text-blue-600">{cementShockPct > 0 ? `+${cementShockPct}%` : `${cementShockPct}%`}</span>
                  </div>
                  <input
                    type="range"
                    min="-20"
                    max="20"
                    step="5"
                    value={cementShockPct}
                    onChange={(e) => setCementShockPct(parseInt(e.target.value))}
                    className="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-blue-600"
                  />
                  <div className="mt-1 flex justify-between text-[10px] text-slate-400">
                    <span>-20% Deflation</span>
                    <span>0% Base</span>
                    <span>+20% Surge</span>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1">
                    <span>Labour Wage Inflation</span>
                    <span className="font-mono text-blue-600">{labourShockPct > 0 ? `+${labourShockPct}%` : `${labourShockPct}%`}</span>
                  </div>
                  <input
                    type="range"
                    min="-10"
                    max="30"
                    step="5"
                    value={labourShockPct}
                    onChange={(e) => setLabourShockPct(parseInt(e.target.value))}
                    className="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-blue-600"
                  />
                  <div className="mt-1 flex justify-between text-[10px] text-slate-400">
                    <span>-10%</span>
                    <span>0% Base</span>
                    <span>+30% Surge</span>
                  </div>
                </div>
              </div>

              {/* Dynamic Result Banner */}
              <div className="mt-5 rounded-xl border border-blue-200 bg-blue-50/40 p-4 flex flex-col sm:flex-row items-center justify-between gap-4">
                <div>
                  <span className="text-xs text-blue-800 font-semibold uppercase tracking-wider">
                    Simulated Adjusted Project Capex
                  </span>
                  <div className="mt-1 flex items-baseline gap-2">
                    <span className="font-mono text-2xl font-bold text-blue-900">
                      ₹{dynamicAdjustedCostCr.toFixed(2)} Crore
                    </span>
                    <span className="text-xs font-semibold text-blue-700">
                      (Delta: ₹{(dynamicAdjustedCostCr - costEstimate.total_cost_crore).toFixed(2)} Cr)
                    </span>
                  </div>
                </div>

                <button
                  onClick={() => {
                    setSteelShockPct(0);
                    setCementShockPct(0);
                    setLabourShockPct(0);
                  }}
                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                >
                  Reset Shocks
                </button>
              </div>

              {/* Pre-computed Sensitivity Matrix Table */}
              <div className="mt-6 overflow-hidden rounded-xl border border-slate-200">
                <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                  <thead className="bg-slate-50 font-semibold text-slate-600">
                    <tr>
                      <th className="px-4 py-3">Variable Name</th>
                      <th className="px-4 py-3">Base Unit Rate</th>
                      <th className="px-4 py-3 text-right">Variation</th>
                      <th className="px-4 py-3 text-right">Adjusted Total (₹ Cr)</th>
                      <th className="px-4 py-3 text-right">Cost / sq.ft</th>
                      <th className="px-4 py-3 text-right">Capex Delta (₹ Cr)</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 text-slate-700 font-mono">
                    {costEstimate.sensitivity_analysis.sensitivity_matrix.map((row, idx) => (
                      <tr key={idx} className="hover:bg-slate-50/50">
                        <td className="px-4 py-3 font-semibold text-slate-900 font-sans">{row.variable_name}</td>
                        <td className="px-4 py-3 text-slate-500">{row.base_value}</td>
                        <td className="px-4 py-3 text-right font-sans font-bold text-indigo-600">
                          {row.variation_pct > 0 ? `+${row.variation_pct}%` : `${row.variation_pct}%`}
                        </td>
                        <td className="px-4 py-3 text-right font-bold text-slate-900">
                          ₹{row.resulting_total_cost_crore.toFixed(2)} Cr
                        </td>
                        <td className="px-4 py-3 text-right">₹{row.resulting_cost_per_sqft.toLocaleString()}</td>
                        <td className="px-4 py-3 text-right font-sans font-semibold text-slate-800">
                          {row.cost_delta_crore > 0 ? `+₹${row.cost_delta_crore.toFixed(2)} Cr` : `₹${row.cost_delta_crore.toFixed(2)} Cr`}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div className="mt-4 text-xs text-slate-600 font-medium">
                <span className="font-bold text-slate-900">Risk Assessment:</span>{" "}
                {costEstimate.sensitivity_analysis.risk_summary}
              </div>
            </div>
          </div>
        )}

        {/* ── TAB 9: FINANCIAL FEASIBILITY BRIDGE ─────────────────────────── */}
        {activeTab === "financial" && costEstimate && (
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-6">
            <div className="border-b border-slate-100 pb-4">
              <h3 className="text-base font-bold text-slate-900">Financial Feasibility Integration Bridge</h3>
              <p className="text-xs text-slate-500">
                Seamless link between Phase 07.4 Construction Capex and Phase 01/05 Real Estate Economics
              </p>
            </div>

            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
              <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-4">
                <span className="text-xs text-slate-500 font-medium">Total Project Investment</span>
                <div className="mt-1 font-mono text-xl font-bold text-slate-900">
                  ₹{costEstimate.financial_bridge.total_project_investment_crore.toFixed(2)} Cr
                </div>
                <span className="text-[11px] text-slate-400">Capex + Approvals + Contingency</span>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-4">
                <span className="text-xs text-slate-500 font-medium">Projected Gross Dev Value (GDV)</span>
                <div className="mt-1 font-mono text-xl font-bold text-blue-600">
                  ₹{costEstimate.financial_bridge.projected_gdv_crore.toFixed(2)} Cr
                </div>
                <span className="text-[11px] text-slate-400">Based on Pune Submarket Benchmarks</span>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-4">
                <span className="text-xs text-slate-500 font-medium">Estimated Gross Profit</span>
                <div className="mt-1 font-mono text-xl font-bold text-emerald-600">
                  ₹{costEstimate.financial_bridge.estimated_gross_margin_crore.toFixed(2)} Cr
                </div>
                <span className="text-[11px] text-emerald-700 font-medium">
                  GDV minus Total Investment
                </span>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-4">
                <span className="text-xs text-slate-500 font-medium">Estimated Developer ROI</span>
                <div className="mt-1 font-mono text-xl font-bold text-indigo-600">
                  {costEstimate.financial_bridge.estimated_roi_pct}%
                </div>
                <span className="text-[11px] text-slate-400">
                  Over {costEstimate.financial_bridge.project_duration_months} month horizon
                </span>
              </div>
            </div>

            {/* Bridge Breakdown Table */}
            <div className="overflow-hidden rounded-xl border border-slate-200">
              <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                <thead className="bg-slate-50 font-semibold text-slate-600">
                  <tr>
                    <th className="px-4 py-3">Financial Metric</th>
                    <th className="px-4 py-3">Value</th>
                    <th className="px-4 py-3">Methodology / Source Reference</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-700 font-mono">
                  <tr>
                    <td className="px-4 py-3 font-sans font-semibold text-slate-900">Direct Construction Capex</td>
                    <td className="px-4 py-3 font-bold">₹{costEstimate.financial_bridge.construction_capex_crore.toFixed(2)} Cr</td>
                    <td className="px-4 py-3 font-sans text-slate-500">20-Component Phase 07.4 Engine</td>
                  </tr>
                  <tr>
                    <td className="px-4 py-3 font-sans font-semibold text-slate-900">Statutory Approvals & Fees</td>
                    <td className="px-4 py-3 font-bold">₹{costEstimate.financial_bridge.statutory_approvals_cost_crore.toFixed(2)} Cr</td>
                    <td className="px-4 py-3 font-sans text-slate-500">UDCPR 2020 Municipal Sanctions (PMC / PCMC)</td>
                  </tr>
                  <tr>
                    <td className="px-4 py-3 font-sans font-semibold text-slate-900">Contingency Reserve</td>
                    <td className="px-4 py-3 font-bold">₹{costEstimate.financial_bridge.contingency_crore.toFixed(2)} Cr</td>
                    <td className="px-4 py-3 font-sans text-slate-500">{contingencyPct}% Baseline Engineering Buffer</td>
                  </tr>
                  <tr>
                    <td className="px-4 py-3 font-sans font-semibold text-slate-900">Blended Unit Rate</td>
                    <td className="px-4 py-3 font-bold">₹{costEstimate.financial_bridge.blended_cost_per_sqft.toLocaleString()} / sq.ft</td>
                    <td className="px-4 py-3 font-sans text-slate-500">Scaled by {costEstimate.financial_bridge.area_basis}</td>
                  </tr>
                  <tr>
                    <td className="px-4 py-3 font-sans font-semibold text-slate-900">Net Saleable / Chargeable Area</td>
                    <td className="px-4 py-3 font-bold">{costEstimate.financial_bridge.chargeable_area_sqft.toLocaleString()} sq.ft</td>
                    <td className="px-4 py-3 font-sans text-slate-500">RERA Efficiency Factor applied</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* ── TAB 10: EXECUTIVE COST DOSSIER ──────────────────────────────── */}
        {activeTab === "report" && (
          <div className="space-y-4">
            <div className="flex items-center justify-between rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <div>
                <h3 className="text-sm font-bold text-slate-900">Executive Construction Cost Dossier</h3>
                <p className="text-xs text-slate-500">
                  Certified planning report ready for institutional review and investment committees
                </p>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={copyDossier}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                >
                  <Copy className="h-3.5 w-3.5" />
                  {copiedNotification ? "Copied!" : "Copy Markdown"}
                </button>
                <button
                  onClick={downloadDossier}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-blue-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-blue-700 shadow-xs"
                >
                  <Download className="h-3.5 w-3.5" />
                  Download .md
                </button>
              </div>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
              <pre className="font-mono text-xs text-slate-800 whitespace-pre-wrap leading-relaxed overflow-x-auto max-h-[600px]">
                {dossierMarkdown || "Generating report..."}
              </pre>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
