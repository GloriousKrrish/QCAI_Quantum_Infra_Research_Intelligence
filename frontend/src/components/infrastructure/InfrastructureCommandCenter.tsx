import { useState, useEffect, useMemo } from "react";
import {
  Compass,
  MapPin,
  ShieldCheck,
  AlertTriangle,
  TrendingUp,
  Cpu,
  Layers,
  FileText,
  CheckCircle2,
  XCircle,
  Clock,
  ArrowRight,
  ExternalLink,
  Copy,
  Check,
  RefreshCw,
  Sliders,
  DollarSign,
  Maximize2,
  BarChart3,
  Scale,
  Sparkles,
  Info,
  ChevronDown,
  Activity,
  Factory,
  Zap,
  Leaf,
  Route,
  Building2,
  Download,
  Search,
  Radio,
  Navigation,
  ShieldAlert,
} from "lucide-react";
import { cn } from "../../lib/utils";
import InfrastructureMap from "./InfrastructureMap";
import { QuantumAutomationBar } from "../common/QuantumAutomationBar";
import {
  fetchInfrastructureHealth,
  fetchInfrastructureAssets,
  fetchInfrastructureAssetById,
  evaluateInfrastructureSite,
  compareInfrastructureSites,
  optimizeFacilityLocation,
  fetchInfrastructureExecutionTrace,
  generateInfrastructureReport,
  type InfrastructureHealthResponse,
  type InfrastructureAssetRecord,
  type InfrastructureSiteEvaluation,
  type DevelopmentUseCase,
  type InfrastructureCategory,
  type SiteEvaluationRequest,
  type SiteComparisonResponse,
  type FacilityLocationOptimizationResponse,
  type InfrastructureReportResponse,
} from "../../lib/api";

type TabId =
  | "overview"
  | "connectivity"
  | "logistics"
  | "utilities"
  | "environment"
  | "resilience"
  | "optimization"
  | "comparison"
  | "assets"
  | "report";

interface PresetSite {
  name: string;
  lat: number;
  lng: number;
  useCase: DevelopmentUseCase;
  corridor: string;
}

const PRESET_SITES: PresetSite[] = [
  {
    name: "Chakan MIDC Phase 2 Logistics Hub",
    lat: 18.7562,
    lng: 73.854,
    useCase: "WAREHOUSING_LOGISTICS",
    corridor: "NH-60 Auto & Engineering Corridor",
  },
  {
    name: "Hinjewadi Phase 3 Infotech Park",
    lat: 18.5912,
    lng: 73.7198,
    useCase: "IT_PARK",
    corridor: "Pune-Bangalore IT High Street",
  },
  {
    name: "Talegaon MIDC Heavy Engineering",
    lat: 18.728,
    lng: 73.682,
    useCase: "INDUSTRIAL",
    corridor: "Mumbai-Pune Expressway Spur",
  },
  {
    name: "Wakad Highway Junction",
    lat: 18.5987,
    lng: 73.7651,
    useCase: "COMMERCIAL",
    corridor: "Wakad-Baner Urban Axis",
  },
  {
    name: "Urse Expressway Toll Freight Hub",
    lat: 18.718,
    lng: 73.652,
    useCase: "WAREHOUSING_LOGISTICS",
    corridor: "Mumbai-Pune Expressway Gateway",
  },
  {
    name: "Bhosari MIDC Auto Cluster",
    lat: 18.625,
    lng: 73.845,
    useCase: "INDUSTRIAL",
    corridor: "PCMC Central Industrial Belt",
  },
  {
    name: "Sangam Bridge River Confluence",
    lat: 18.528,
    lng: 73.856,
    useCase: "MIXED_USE",
    corridor: "Mula-Mutha Confluence Center",
  },
];

export default function InfrastructureCommandCenter() {
  // Navigation & Active View
  const [activeTab, setActiveTab] = useState<TabId>("overview");

  // Health and Asset Registry
  const [health, setHealth] = useState<InfrastructureHealthResponse | null>(null);
  const [assets, setAssets] = useState<InfrastructureAssetRecord[]>([]);
  const [selectedAsset, setSelectedAsset] = useState<InfrastructureAssetRecord | null>(null);
  const [assetFilterCategory, setAssetFilterCategory] = useState<string>("ALL");
  const [assetSearchQuery, setAssetSearchQuery] = useState<string>("");

  // Target Site Coordinate & Input
  const [siteName, setSiteName] = useState<string>("Chakan MIDC Phase 2 Logistics Hub");
  const [siteLat, setSiteLat] = useState<number>(18.7562);
  const [siteLng, setSiteLng] = useState<number>(73.854);
  const [targetUseCase, setTargetUseCase] = useState<DevelopmentUseCase>("WAREHOUSING_LOGISTICS");

  // Evaluation Execution State
  const [isEvaluating, setIsEvaluating] = useState<boolean>(false);
  const [evaluation, setEvaluation] = useState<InfrastructureSiteEvaluation | null>(null);
  const [evalError, setEvalError] = useState<string | null>(null);

  // Map Layer Visibility
  const [visibleLayers, setVisibleLayers] = useState({
    transportation: true,
    industrial: true,
    utilities: true,
    environmental: true,
    facilities: true,
  });

  // Facility Location Optimization Form & Results
  const [optFacilitiesCount, setOptFacilitiesCount] = useState<number>(3);
  const [optRedundancyRadius, setOptRedundancyRadius] = useState<number>(4.0);
  const [optUseQAOA, setOptUseQAOA] = useState<boolean>(true);
  const [optQaoaReps, setOptQaoaReps] = useState<number>(1);
  const [isOptimizing, setIsOptimizing] = useState<boolean>(false);
  const [optResult, setOptResult] = useState<FacilityLocationOptimizationResponse | null>(null);
  const [optError, setOptError] = useState<string | null>(null);

  // Multi-Site Comparison State
  const [comparisonSites, setComparisonSites] = useState<Array<{ name: string; lat: number; lng: number }>>([
    { name: "Chakan Logistics Hub", lat: 18.7562, lng: 73.854 },
    { name: "Talegaon Freight Yard", lat: 18.728, lng: 73.682 },
    { name: "Urse Expressway Gate", lat: 18.718, lng: 73.652 },
  ]);
  const [isComparing, setIsComparing] = useState<boolean>(false);
  const [comparisonResult, setComparisonResult] = useState<SiteComparisonResponse | null>(null);
  const [comparisonError, setComparisonError] = useState<string | null>(null);

  // Report & Persistence State
  const [isGeneratingReport, setIsGeneratingReport] = useState<boolean>(false);
  const [report, setReport] = useState<InfrastructureReportResponse | null>(null);
  const [reportCopied, setReportCopied] = useState<boolean>(false);
  const [lookupId, setLookupId] = useState<string>("");
  const [isLookingUp, setIsLookingUp] = useState<boolean>(false);
  const [lookupError, setLookupError] = useState<string | null>(null);

  // 1. Initial Data Fetch: System Health and Asset Registry
  useEffect(() => {
    async function initData() {
      try {
        const [healthRes, assetsRes] = await Promise.all([
          fetchInfrastructureHealth(),
          fetchInfrastructureAssets(),
        ]);
        setHealth(healthRes);
        setAssets(assetsRes);
      } catch (err) {
        console.warn("Failed to fetch infrastructure initial data:", err);
      }
    }
    initData();
  }, []);

  // 2. Initial Evaluation on Mount
  useEffect(() => {
    handleRunSiteEvaluation();
  }, []);

  // Handler: Run Site Evaluation
  const handleRunSiteEvaluation = async (
    overrideLat?: number,
    overrideLng?: number,
    overrideName?: string
  ) => {
    const lat = overrideLat ?? siteLat;
    const lng = overrideLng ?? siteLng;
    const name = overrideName ?? siteName;

    setIsEvaluating(true);
    setEvalError(null);
    try {
      const res = await evaluateInfrastructureSite({
        site_name: name,
        lat,
        lng,
        target_use_case: targetUseCase,
      });
      setEvaluation(res);
      setSiteLat(lat);
      setSiteLng(lng);
      setSiteName(name);
    } catch (err: any) {
      console.error("Evaluation error:", err);
      setEvalError(err?.response?.data?.detail || err?.message || "Site evaluation failed.");
    } finally {
      setIsEvaluating(false);
    }
  };

  // Handler: Select Preset Site
  const handleSelectPreset = (preset: PresetSite) => {
    setSiteName(preset.name);
    setSiteLat(preset.lat);
    setSiteLng(preset.lng);
    setTargetUseCase(preset.useCase);
    handleRunSiteEvaluation(preset.lat, preset.lng, preset.name);
  };

  // Handler: Click Map Coordinate
  const handleMapClickCoords = (coords: [number, number]) => {
    const [lat, lng] = coords;
    setSiteLat(lat);
    setSiteLng(lng);
    const newName = `Custom Parcel (${lat.toFixed(4)}, ${lng.toFixed(4)})`;
    setSiteName(newName);
    handleRunSiteEvaluation(lat, lng, newName);
  };

  // Handler: Toggle Layer
  const handleToggleLayer = (
    layer: "transportation" | "industrial" | "utilities" | "environmental" | "facilities"
  ) => {
    setVisibleLayers((prev) => ({
      ...prev,
      [layer]: !prev[layer],
    }));
  };

  // Handler: Run Facility Location Optimization
  const handleRunOptimization = async () => {
    setIsOptimizing(true);
    setOptError(null);
    try {
      const res = await optimizeFacilityLocation({
        problem_name: "PMR Regional Hub Optimization",
        num_facilities_to_open: optFacilitiesCount,
        redundancy_penalty_radius_km: optRedundancyRadius,
        use_quantum_qaoa: optUseQAOA,
        qaoa_reps: optQaoaReps,
        qaoa_shots: 1024,
      });
      setOptResult(res);
      // Auto-enable facilities layer
      setVisibleLayers((prev) => ({ ...prev, facilities: true }));
    } catch (err: any) {
      console.error("Optimization error:", err);
      setOptError(err?.response?.data?.detail || err?.message || "Facility optimization failed.");
    } finally {
      setIsOptimizing(false);
    }
  };

  // Handler: Run Multi-Site Comparison
  const handleRunComparison = async () => {
    if (comparisonSites.length < 2) return;
    setIsComparing(true);
    setComparisonError(null);
    try {
      const res = await compareInfrastructureSites({
        sites: comparisonSites.map((s) => ({
          site_name: s.name,
          lat: s.lat,
          lng: s.lng,
          target_use_case: targetUseCase,
        })),
        target_use_case: targetUseCase,
      });
      setComparisonResult(res);
    } catch (err: any) {
      console.error("Comparison error:", err);
      setComparisonError(err?.response?.data?.detail || err?.message || "Comparison failed.");
    } finally {
      setIsComparing(false);
    }
  };

  // Handler: Generate Markdown Dossier
  const handleGenerateReport = async () => {
    if (!evaluation) return;
    setIsGeneratingReport(true);
    try {
      const res = await generateInfrastructureReport({
        site_evaluation: evaluation,
        include_methodology: true,
        include_due_diligence_checklist: true,
      });
      setReport(res);
    } catch (err) {
      console.error("Failed to generate report:", err);
    } finally {
      setIsGeneratingReport(false);
    }
  };

  // Handler: Historical Trace Lookup
  const handleTraceLookup = async () => {
    if (!lookupId.trim()) return;
    setIsLookingUp(true);
    setLookupError(null);
    try {
      const res = await fetchInfrastructureExecutionTrace(lookupId.trim());
      setEvaluation(res);
      setSiteLat(res.lat);
      setSiteLng(res.lng);
      setSiteName(res.site_name);
      setTargetUseCase(res.target_use_case);
      setActiveTab("overview");
    } catch (err: any) {
      setLookupError(err?.response?.data?.detail || "Execution trace not found in SQLite storage.");
    } finally {
      setIsLookingUp(false);
    }
  };

  // Filtered Assets for Explorer
  const filteredAssets = useMemo(() => {
    return assets.filter((a) => {
      const matchesCategory =
        assetFilterCategory === "ALL" || a.category === assetFilterCategory;
      const matchesSearch =
        !assetSearchQuery ||
        a.name.toLowerCase().includes(assetSearchQuery.toLowerCase()) ||
        a.asset_id.toLowerCase().includes(assetSearchQuery.toLowerCase()) ||
        a.jurisdiction.toLowerCase().includes(assetSearchQuery.toLowerCase());
      return matchesCategory && matchesSearch;
    });
  }, [assets, assetFilterCategory, assetSearchQuery]);

  return (
    <div className="flex flex-col min-h-screen">
      <QuantumAutomationBar
        currentModule="infrastructure"
        onPipelineCompleted={(res) => {
          if (res.infrastructure) {
            setEvaluation(res.infrastructure);
            setVisibleLayers((prev) => ({ ...prev, transportation: true, industrial: true, utilities: true }));
          }
        }}
      />
      <div className="flex-1 space-y-6 p-6 lg:p-8">
      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 1. TOP EXECUTIVE HEADER & PMRDA METRICS RIBBON */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between border-b border-slate-200 pb-5">
        <div>
          <div className="flex items-center gap-2">
            <span className="inline-flex items-center gap-1.5 rounded-md bg-blue-50 px-2.5 py-0.5 text-xs font-semibold text-blue-700 ring-1 ring-inset ring-blue-700/10">
              <Compass className="h-3.5 w-3.5" />
              Phase 06.2 Command Center
            </span>
            <span className="font-mono text-xs text-slate-500">PMRDA Regional Masterplan 2041</span>
          </div>
          <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-slate-900">
            Infrastructure Intelligence & Spatial Operations
          </h1>
          <p className="text-xs text-slate-500">
            Multi-modal transport topology, industrial logistics adjacency, statutory floodlines &amp; dual-engine facility optimization.
          </p>
        </div>

        {/* System Health Indicators */}
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-3 rounded-2xl border border-slate-200 bg-white px-4 py-2 text-xs shadow-2xs">
            <div className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
              <span className="font-semibold text-slate-700">Topology:</span>
              <span className="font-mono font-bold text-slate-900">
                {health ? `${health.graph_nodes_count}N / ${health.graph_edges_count}E` : "29N / 35E"}
              </span>
            </div>
            <span className="text-slate-300">|</span>
            <div className="flex items-center gap-1.5">
              <Factory className="h-3.5 w-3.5 text-amber-600" />
              <span className="font-semibold text-slate-700">Assets:</span>
              <span className="font-mono font-bold text-slate-900">
                {health ? health.registered_assets_count : assets.length || 49}
              </span>
            </div>
            <span className="text-slate-300">|</span>
            <div className="flex items-center gap-1.5">
              <ShieldCheck className="h-3.5 w-3.5 text-blue-600" />
              <span className="font-semibold text-slate-700">Index:</span>
              <span className="font-mono text-[10px] text-slate-600">KD-Tree (UTM43N)</span>
            </div>
          </div>
        </div>
      </div>

      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 2. LOCATION & USE-CASE CONTROLS CARD */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          {/* Quick Preset Selector */}
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Corridor Presets:
            </span>
            {PRESET_SITES.map((preset) => (
              <button
                key={preset.name}
                onClick={() => handleSelectPreset(preset)}
                className={`rounded-xl px-2.5 py-1 text-xs font-medium transition-all ${
                  siteName === preset.name
                    ? "bg-blue-600 text-white shadow-xs"
                    : "border border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100"
                }`}
              >
                {preset.name.split(" ")[0]} {preset.name.split(" ")[1]}
              </button>
            ))}
          </div>

          {/* Target Use Case */}
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold text-slate-600 whitespace-nowrap">
              Target Use-Case:
            </span>
            <select
              value={targetUseCase}
              onChange={(e) => {
                setTargetUseCase(e.target.value as DevelopmentUseCase);
                handleRunSiteEvaluation();
              }}
              className="rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-800 shadow-2xs focus:border-blue-500 focus:outline-none"
            >
              <option value="WAREHOUSING_LOGISTICS">Warehousing &amp; Logistics Hub</option>
              <option value="INDUSTRIAL">Manufacturing &amp; Heavy Industrial</option>
              <option value="DATA_CENTER">Data Center Campus</option>
              <option value="IT_PARK">IT / Tech SEZ Campus</option>
              <option value="COMMERCIAL">High Street Commercial</option>
              <option value="RESIDENTIAL">Integrated Residential Township</option>
              <option value="MIXED_USE">Mixed-Use Urban Center</option>
              <option value="INFRASTRUCTURE_FACILITY">Substation / Terminal Utility</option>
            </select>
          </div>
        </div>

        {/* Coordinate Input Bar */}
        <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 md:grid-cols-4 lg:grid-cols-6 border-t border-slate-100 pt-4">
          <div className="sm:col-span-2">
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              Site / Parcel Name
            </label>
            <input
              type="text"
              value={siteName}
              onChange={(e) => setSiteName(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-800 shadow-2xs focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              Latitude (°N)
            </label>
            <input
              type="number"
              step="0.0001"
              value={siteLat}
              onChange={(e) => setSiteLat(parseFloat(e.target.value) || 0)}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-1.5 font-mono text-xs font-medium text-slate-800 shadow-2xs focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              Longitude (°E)
            </label>
            <input
              type="number"
              step="0.0001"
              value={siteLng}
              onChange={(e) => setSiteLng(parseFloat(e.target.value) || 0)}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-1.5 font-mono text-xs font-medium text-slate-800 shadow-2xs focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div className="flex items-end sm:col-span-2">
            <button
              onClick={() => handleRunSiteEvaluation()}
              disabled={isEvaluating}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 px-4 py-2 text-xs font-bold text-white shadow-xs transition-all hover:bg-blue-700 disabled:opacity-50"
            >
              {isEvaluating ? (
                <>
                  <RefreshCw className="h-4 w-4 animate-spin" />
                  <span>Evaluating Spatial Topology...</span>
                </>
              ) : (
                <>
                  <Activity className="h-4 w-4" />
                  <span>Run Multi-Modal Evaluation</span>
                </>
              )}
            </button>
          </div>
        </div>

        {evalError && (
          <div className="mt-3 flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 p-2.5 text-xs text-rose-700">
            <AlertTriangle className="h-4 w-4 shrink-0 text-rose-600" />
            <span>{evalError}</span>
          </div>
        )}

        {/* Multi-Modal Evaluation Summary Banner (Prominent executive synthesis) */}
        {evaluation && (
          <div className="mt-4 rounded-2xl border border-blue-200 bg-gradient-to-r from-blue-50/95 via-indigo-50/95 to-purple-50/95 p-4 shadow-sm animate-fadeIn">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-xl bg-blue-600 flex items-center justify-center text-white shadow-md">
                  <Activity className="h-5 w-5" />
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-slate-900 text-sm">
                      {evaluation.site_name} Multi-Modal Synthesis
                    </span>
                    <span className="rounded-full bg-blue-600 text-white font-mono text-[10px] font-bold px-2.5 py-0.5">
                      {evaluation.suitability.suitability_tier.replace(/_/g, " ")}
                    </span>
                  </div>
                  <p className="text-xs text-slate-600 mt-0.5">
                    Lat: {evaluation.lat.toFixed(4)}°N, Lng: {evaluation.lng.toFixed(4)}°E • Target: {evaluation.target_use_case.replace(/_/g, " ")}
                  </p>
                </div>
              </div>

              {/* Fast Metrics Badges */}
              <div className="flex flex-wrap items-center gap-2">
                <div className="rounded-xl border border-slate-200 bg-white px-3 py-1.5 shadow-2xs">
                  <div className="text-[10px] uppercase font-bold text-slate-400">Suitability Index</div>
                  <div className="font-mono text-sm font-extrabold text-blue-700">
                    {evaluation.suitability.composite_suitability_score.toFixed(1)} / 100
                  </div>
                </div>

                <div className="rounded-xl border border-slate-200 bg-white px-3 py-1.5 shadow-2xs" title="Statutory DP flood line intersection. Approximate open-data geometry, requires ground cadastral survey.">
                  <div className="text-[10px] uppercase font-bold text-slate-400">Flood Overlay Status</div>
                  <div className={`font-mono text-xs font-bold ${
                    evaluation.environmental.in_red_flood_zone || evaluation.environmental.in_blue_flood_zone
                      ? "text-rose-600"
                      : "text-emerald-700"
                  }`}>
                    {evaluation.environmental.in_red_flood_zone
                      ? "Prohibitive (PMC Red Line DP)"
                      : evaluation.environmental.in_blue_flood_zone
                      ? "Restricted (PMC Blue Line DP)"
                      : "Outside Mapped Flood Line (Non-Statutory Overlay)"}
                  </div>
                </div>

                <div className="rounded-xl border border-slate-200 bg-white px-3 py-1.5 shadow-2xs" title="Great-circle distance (Haversine formula) to state/national highway node. Not road-network driving distance.">
                  <div className="text-[10px] uppercase font-bold text-slate-400">Highway Proximity (Great-Circle)</div>
                  <div className="font-mono text-xs font-bold text-slate-800">
                    ~{evaluation.transportation.nearest_highway_distance_km.toFixed(1)} km
                  </div>
                </div>

                <div className="rounded-xl border border-slate-200 bg-white px-3 py-1.5 shadow-2xs" title="Great-circle distance (Haversine formula) to recorded MSEDCL substation node. Not road-network or electrical grid routing.">
                  <div className="text-[10px] uppercase font-bold text-slate-400">Power Substation (Great-Circle)</div>
                  <div className="font-mono text-xs font-bold text-slate-800">
                    ~{(evaluation.utilities.nearest_substation_distance_m / 1000.0).toFixed(1)} km
                  </div>
                </div>
              </div>
            </div>

            {/* Quick-Jump Tabs Navigation */}
            <div className="mt-3 flex flex-wrap items-center gap-2 border-t border-blue-200/60 pt-3">
              <span className="text-[11px] font-semibold text-slate-500">Quick Analysis Views:</span>
              <button
                onClick={() => setActiveTab("connectivity")}
                className="rounded-lg bg-white border border-slate-300 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-blue-50 hover:text-blue-700 transition-colors cursor-pointer"
              >
                Road Connectivity ({evaluation.transportation.road_density_km_per_sqkm.toFixed(1)} km/km²)
              </button>
              <button
                onClick={() => setActiveTab("logistics")}
                className="rounded-lg bg-white border border-slate-300 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-blue-50 hover:text-blue-700 transition-colors cursor-pointer"
              >
                Industrial & Logistics ({evaluation.logistics.logistics_connectivity_score.toFixed(0)}/100)
              </button>
              <button
                onClick={() => setActiveTab("utilities")}
                className="rounded-lg bg-white border border-slate-300 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-blue-50 hover:text-blue-700 transition-colors cursor-pointer"
              >
                Utilities & Substation
              </button>
              <button
                onClick={() => setActiveTab("optimization")}
                className="rounded-lg bg-purple-600 text-white px-2.5 py-1 text-xs font-bold hover:bg-purple-700 transition-colors cursor-pointer shadow-xs"
              >
                ⚡ Run QAOA / HiGHS Facility Placement
              </button>
            </div>
          </div>
        )}
      </div>

      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 3. WORKSPACE TAB NAVIGATION */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      <div className="flex flex-wrap items-center gap-1.5 border-b border-slate-200 pb-2">
        {[
          { id: "overview", label: "Overview & Map", icon: Compass },
          { id: "connectivity", label: "Road & Multi-Modal", icon: Route },
          { id: "logistics", label: "Industrial & Logistics", icon: Factory },
          { id: "utilities", label: "Utilities Proximity", icon: Zap },
          { id: "environment", label: "Hydrology & Floodlines", icon: Leaf },
          { id: "resilience", label: "Network Resilience", icon: ShieldAlert },
          { id: "optimization", label: "Facility Placement (HiGHS / QAOA)", icon: Cpu },
          { id: "comparison", label: "Multi-Site Benchmark", icon: Scale },
          { id: "assets", label: "Asset Catalog (49)", icon: Layers },
          { id: "report", label: "Report Dossier", icon: FileText },
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as TabId)}
              className={`flex items-center gap-2 rounded-xl px-3 py-2 text-xs font-semibold transition-all ${
                isActive
                  ? "bg-blue-600 text-white shadow-xs"
                  : "border border-transparent bg-white text-slate-600 hover:border-slate-200 hover:bg-slate-50 hover:text-slate-900"
              }`}
            >
              <Icon className={`h-3.5 w-3.5 ${isActive ? "text-white" : "text-slate-500"}`} />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 4. TAB CONTENT: OVERVIEW (MAP + SUITABILITY RADAR) */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      {activeTab === "overview" && (
        <div className="space-y-6">
          {/* Map Section */}
          <InfrastructureMap
            assets={assets}
            selectedAsset={selectedAsset}
            onSelectAsset={(a) => {
              setSelectedAsset(a);
              setActiveTab("assets");
            }}
            activeCoords={[siteLat, siteLng]}
            onMapClickCoords={handleMapClickCoords}
            visibleLayers={visibleLayers}
            onToggleLayer={handleToggleLayer}
            selectedFacilities={optResult?.selected_facility_locations}
            inBlueFloodZone={evaluation?.environmental.in_blue_flood_zone}
            inRedFloodZone={evaluation?.environmental.in_red_flood_zone}
          />

          {/* Quick Metrics Cards */}
          {evaluation && (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
              {/* Suitability Score Card */}
              <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Suitability Score
                  </span>
                  <span
                    className={cn(
                      "rounded-lg px-2 py-0.5 font-mono text-[10px] font-bold uppercase",
                      evaluation.suitability.suitability_tier === "HIGHLY_SUITABLE"
                        ? "bg-emerald-50 text-emerald-700"
                        : evaluation.suitability.suitability_tier === "SUITABLE"
                        ? "bg-blue-50 text-blue-700"
                        : evaluation.suitability.suitability_tier === "CONDITIONALLY_SUITABLE"
                        ? "bg-amber-50 text-amber-700"
                        : "bg-rose-50 text-rose-700"
                    )}
                  >
                    {evaluation.suitability.suitability_tier.replace("_", " ")}
                  </span>
                </div>
                <div className="mt-3 flex items-baseline gap-2">
                  <span className="font-display text-3xl font-extrabold text-slate-900">
                    {evaluation.suitability.composite_suitability_score.toFixed(1)}
                  </span>
                  <span className="text-xs text-slate-400">/ 100</span>
                </div>
                <div className="mt-2 text-[11px] text-slate-500">
                  Target Use:{" "}
                  <b className="text-slate-800">{evaluation.target_use_case.replace("_", " ")}</b>
                </div>
              </div>

              {/* Transit & Free Flow vs Peak */}
              <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    IRC-106 Travel Time
                  </span>
                  <Route className="h-4 w-4 text-blue-600" />
                </div>
                <div className="mt-3 flex items-baseline gap-2">
                  <span className="font-display text-3xl font-extrabold text-slate-900">
                    {evaluation.transportation.estimated_transit_time_peak_min.toFixed(0)}m
                  </span>
                  <span className="text-xs text-amber-600 font-semibold">(Peak)</span>
                </div>
                <div className="mt-2 text-[11px] text-slate-500">
                  Free Flow:{" "}
                  <b className="text-slate-700">
                    {evaluation.transportation.estimated_transit_time_free_min.toFixed(0)}m
                  </b>{" "}
                  · Circuity: {evaluation.transportation.circuity_factor.toFixed(2)}x
                </div>
              </div>

              {/* Utility Substation & Capacity Warning */}
              <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Grid Proximity
                  </span>
                  <Zap className="h-4 w-4 text-purple-600" />
                </div>
                <div className="mt-3 flex items-baseline gap-2">
                  <span className="font-display text-2xl font-extrabold text-slate-900">
                    {evaluation.utilities.nearest_substation_distance_m.toFixed(0)}m
                  </span>
                  <span className="text-xs font-mono text-purple-700">
                    {evaluation.utilities.nearest_substation_voltage}
                  </span>
                </div>
                <div className="mt-2 flex items-center gap-1 text-[10px] text-amber-700">
                  <AlertTriangle className="h-3 w-3 shrink-0" />
                  <span>Proximity only; capacity unverified.</span>
                </div>
              </div>

              {/* Environmental & Flood Hazard */}
              <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Flood Hazard Level
                  </span>
                  <Leaf className="h-4 w-4 text-emerald-600" />
                </div>
                <div className="mt-3 flex items-baseline gap-2">
                  <span
                    className={cn(
                      "font-display text-2xl font-extrabold",
                      evaluation.environmental.flood_hazard_level === "CRITICAL"
                        ? "text-rose-600"
                        : evaluation.environmental.flood_hazard_level === "HIGH"
                        ? "text-rose-500"
                        : evaluation.environmental.flood_hazard_level === "MODERATE"
                        ? "text-amber-600"
                        : "text-emerald-600"
                    )}
                  >
                    {evaluation.environmental.flood_hazard_level}
                  </span>
                </div>
                <div className="mt-2 text-[11px] text-slate-500">
                  River: {evaluation.environmental.nearest_river_name} (
                  {evaluation.environmental.nearest_river_distance_m.toFixed(0)}m)
                </div>
              </div>
            </div>
          )}

          {/* Factor Breakdown & Positive/Negative Drivers */}
          {evaluation && (
            <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
              {/* Factor Scores Progress */}
              <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
                <h3 className="font-display text-sm font-bold text-slate-900 mb-4">
                  Multi-Criteria Evaluation Scores (MCDA)
                </h3>
                <div className="space-y-3">
                  {Object.entries(evaluation.suitability.factor_scores).map(([factor, score]) => (
                    <div key={factor}>
                      <div className="flex items-center justify-between text-xs mb-1">
                        <span className="font-medium text-slate-700 capitalize">
                          {factor.replace(/_/g, " ")}
                        </span>
                        <span className="font-mono font-bold text-slate-900">
                          {score.toFixed(1)} / 100
                        </span>
                      </div>
                      <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
                        <div
                          className={cn(
                            "h-full rounded-full transition-all duration-500",
                            score >= 80
                              ? "bg-emerald-500"
                              : score >= 65
                              ? "bg-blue-600"
                              : score >= 50
                              ? "bg-amber-500"
                              : "bg-rose-500"
                          )}
                          style={{ width: `${Math.min(100, Math.max(0, score))}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Drivers & Missing Data */}
              <div className="space-y-4">
                {/* Positive Drivers */}
                <div className="rounded-2xl border border-emerald-100 bg-emerald-50/50 p-4">
                  <div className="flex items-center gap-2 font-display text-xs font-bold text-emerald-900 mb-2">
                    <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                    <span>Positive Development Drivers</span>
                  </div>
                  <ul className="space-y-1 text-xs text-emerald-800">
                    {evaluation.suitability.positive_drivers.map((d, i) => (
                      <li key={i} className="flex items-start gap-1.5">
                        <span className="text-emerald-500 font-bold">•</span>
                        <span>{d}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Negative Drivers */}
                <div className="rounded-2xl border border-rose-100 bg-rose-50/50 p-4">
                  <div className="flex items-center gap-2 font-display text-xs font-bold text-rose-900 mb-2">
                    <XCircle className="h-4 w-4 text-rose-600" />
                    <span>Risk Factors &amp; Development Constraints</span>
                  </div>
                  <ul className="space-y-1 text-xs text-rose-800">
                    {evaluation.suitability.negative_drivers.map((d, i) => (
                      <li key={i} className="flex items-start gap-1.5">
                        <span className="text-rose-500 font-bold">•</span>
                        <span>{d}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Data Deficiencies */}
                {evaluation.gaps.data_deficiencies.length > 0 && (
                  <div className="rounded-2xl border border-amber-100 bg-amber-50/50 p-4">
                    <div className="flex items-center gap-2 font-display text-xs font-bold text-amber-900 mb-1">
                      <AlertTriangle className="h-4 w-4 text-amber-600" />
                      <span>Data Deficiencies &amp; Field Reconnaissance Required</span>
                    </div>
                    <ul className="space-y-0.5 text-xs text-amber-800">
                      {evaluation.gaps.data_deficiencies.map((gap, i) => (
                        <li key={i}>• {gap}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 5. TAB: CONNECTIVITY & TRANSPORTATION */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      {activeTab === "connectivity" && evaluation && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-2xs">
            <h3 className="font-display text-base font-bold text-slate-900 mb-2">
              Multi-Modal Transportation Accessibility Profile
            </h3>
            <p className="text-xs text-slate-500 mb-6">
              Network distance and IRC-106 free-flow vs peak congestion travel times across PMR regional arterial corridors.
            </p>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Nearest Highway</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.transportation.nearest_highway_name}</div>
                <div className="mt-1 font-mono text-xs text-blue-600 font-bold">
                  {evaluation.transportation.nearest_highway_distance_km.toFixed(2)} km
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Nearest Expressway</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.transportation.nearest_expressway_name}</div>
                <div className="mt-1 font-mono text-xs text-blue-600 font-bold">
                  {evaluation.transportation.nearest_expressway_distance_km.toFixed(2)} km
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Nearest Metro Station</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.transportation.nearest_metro_station_name}</div>
                <div className="mt-1 font-mono text-xs text-blue-600 font-bold">
                  {evaluation.transportation.nearest_metro_distance_km.toFixed(2)} km
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Railway Terminal</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.transportation.nearest_railway_station_name}</div>
                <div className="mt-1 font-mono text-xs text-blue-600 font-bold">
                  {evaluation.transportation.nearest_railway_distance_km.toFixed(2)} km
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Commercial Airport</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.transportation.nearest_airport_name}</div>
                <div className="mt-1 font-mono text-xs text-blue-600 font-bold">
                  {evaluation.transportation.nearest_airport_distance_km.toFixed(2)} km
                </div>
              </div>
            </div>

            <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
              <div className="rounded-xl border border-slate-200 bg-white p-4">
                <h4 className="text-xs font-bold text-slate-900 mb-3">Circuity &amp; Network Efficiency</h4>
                <div className="space-y-2 text-xs">
                  <div className="flex justify-between py-1 border-b border-slate-100">
                    <span className="text-slate-500">Straight-Line Distance to Main Arterial:</span>
                    <span className="font-mono font-bold text-slate-800">
                      {evaluation.transportation.straight_line_distance_km.toFixed(2)} km
                    </span>
                  </div>
                  <div className="flex justify-between py-1 border-b border-slate-100">
                    <span className="text-slate-500">Network Road Route Distance:</span>
                    <span className="font-mono font-bold text-slate-800">
                      {evaluation.transportation.network_distance_km.toFixed(2)} km
                    </span>
                  </div>
                  <div className="flex justify-between py-1 border-b border-slate-100">
                    <span className="text-slate-500">Circuity Factor ($\tau$):</span>
                    <span className="font-mono font-bold text-blue-600">
                      {evaluation.transportation.circuity_factor.toFixed(2)}x
                    </span>
                  </div>
                  <div className="flex justify-between py-1">
                    <span className="text-slate-500">Road Density in Catchment:</span>
                    <span className="font-mono font-bold text-slate-800">
                      {evaluation.transportation.road_density_km_per_sqkm.toFixed(2)} km/km²
                    </span>
                  </div>
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-4">
                <h4 className="text-xs font-bold text-slate-900 mb-3">Identified Route Bottlenecks</h4>
                {evaluation.transportation.connectivity_gaps.length > 0 ? (
                  <ul className="space-y-1.5 text-xs text-amber-800">
                    {evaluation.transportation.connectivity_gaps.map((gap, i) => (
                      <li key={i} className="flex items-start gap-1.5">
                        <AlertTriangle className="h-3.5 w-3.5 shrink-0 text-amber-600 mt-0.5" />
                        <span>{gap}</span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <div className="flex items-center gap-2 text-xs text-emerald-700">
                    <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                    <span>No severe network circuity or connectivity deficits observed.</span>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 6. TAB: INDUSTRIAL LOGISTICS */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      {activeTab === "logistics" && evaluation && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-2xs">
            <h3 className="font-display text-base font-bold text-slate-900 mb-2">
              Industrial Cluster Adjacency &amp; Logistics Readiness
            </h3>
            <p className="text-xs text-slate-500 mb-6">
              Synergy with MIDC industrial estates, dry ports, and multi-modal freight corridors.
            </p>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Nearest MIDC Estate</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.logistics.nearest_midc_estate_name}</div>
                <div className="mt-1 font-mono text-xs text-amber-700 font-bold">
                  {evaluation.logistics.nearest_midc_distance_km.toFixed(2)} km
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Nearest IT Park</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.logistics.nearest_it_park_name}</div>
                <div className="mt-1 font-mono text-xs text-blue-600 font-bold">
                  {evaluation.logistics.nearest_it_park_distance_km.toFixed(2)} km
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Nearest Freight Terminal</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.logistics.nearest_freight_terminal_name}</div>
                <div className="mt-1 font-mono text-xs text-emerald-700 font-bold">
                  {evaluation.logistics.nearest_freight_terminal_distance_km.toFixed(2)} km
                </div>
              </div>
            </div>

            <div className="mt-6 rounded-xl border border-slate-200 bg-white p-4">
              <h4 className="text-xs font-bold text-slate-900 mb-2">Freight Dependency Note</h4>
              <p className="text-xs text-slate-600 leading-relaxed">
                {evaluation.logistics.transport_dependency_note}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 7. TAB: UTILITIES PROXIMITY & CAPACITY CAVEAT */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      {activeTab === "utilities" && evaluation && (
        <div className="space-y-6">
          {/* Statutory Capacity Notice Banner */}
          <div className="rounded-2xl border border-amber-200 bg-amber-50/90 p-5 shadow-xs">
            <div className="flex items-start gap-3">
              <ShieldAlert className="h-5 w-5 text-amber-600 shrink-0 mt-0.5" />
              <div>
                <h4 className="font-display text-sm font-bold text-amber-900">
                  STATUTORY UTILITY CAPACITY DISCLAIMER
                </h4>
                <p className="mt-1 text-xs text-amber-800 leading-relaxed">
                  {evaluation.utilities.capacity_disclaimer}
                </p>
                <div className="mt-2 flex items-center gap-2">
                  <span className="rounded-md bg-amber-200/60 px-2 py-0.5 font-mono text-[10px] font-bold text-amber-900">
                    STATUS: {evaluation.utilities.capacity_status}
                  </span>
                  <span className="text-[11px] text-amber-700">
                    Formal MSEDCL/MSETCL power allocation and PMC water line sanction required before construction.
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-2xs">
            <h3 className="font-display text-base font-bold text-slate-900 mb-4">
              Utility Network Proximity Metrics
            </h3>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Electrical Substation</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.utilities.nearest_substation_name}</div>
                <div className="mt-1 text-xs text-slate-600 font-mono">
                  Voltage: <b>{evaluation.utilities.nearest_substation_voltage}</b>
                </div>
                <div className="mt-1 font-mono text-xs font-bold text-purple-700">
                  {evaluation.utilities.nearest_substation_distance_m.toFixed(0)} meters
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Water Treatment (WTP)</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.utilities.nearest_water_treatment_name}</div>
                <div className="mt-1 font-mono text-xs font-bold text-blue-600">
                  {evaluation.utilities.nearest_water_treatment_distance_m.toFixed(0)} meters
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Sewage Treatment (STP)</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.utilities.nearest_sewage_treatment_name}</div>
                <div className="mt-1 font-mono text-xs font-bold text-slate-700">
                  {evaluation.utilities.nearest_sewage_treatment_distance_m.toFixed(0)} meters
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Solid Waste Management</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.utilities.nearest_waste_facility_name}</div>
                <div className="mt-1 font-mono text-xs font-bold text-slate-700">
                  {evaluation.utilities.nearest_waste_facility_distance_m.toFixed(0)} meters
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 8. TAB: ENVIRONMENT & STATUTORY FLOODLINES */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      {activeTab === "environment" && evaluation && (
        <div className="space-y-6">
          {/* Fatal Defect Alert if in Blue Floodline */}
          {evaluation.environmental.in_blue_flood_zone && (
            <div className="rounded-2xl border border-rose-300 bg-rose-50 p-5 shadow-xs">
              <div className="flex items-start gap-3">
                <XCircle className="h-6 w-6 text-rose-600 shrink-0 mt-0.5" />
                <div>
                  <h4 className="font-display text-sm font-bold text-rose-900">
                    FATAL DEFECT: BLUE FLOODLINE PROHIBITED ZONE
                  </h4>
                  <p className="mt-1 text-xs text-rose-800 leading-relaxed">
                    This parcel falls within the 50-meter statutory Blue Floodline of {evaluation.environmental.nearest_river_name}.
                    Under Maharashtra Irrigation &amp; Water Resources statutory guidelines, all permanent construction is strictly <b>PROHIBITED</b>.
                  </p>
                </div>
              </div>
            </div>
          )}

          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-2xs">
            <h3 className="font-display text-base font-bold text-slate-900 mb-2">
              Hydrological &amp; Environmental Protection Overlays
            </h3>
            <p className="text-xs text-slate-500 mb-6">
              Mula, Mutha, Pawana &amp; Indrayani statutory river buffers and BDP/Bio-Diversity Park restrictions.
            </p>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Nearest River</span>
                <div className="mt-1 font-bold text-slate-900">{evaluation.environmental.nearest_river_name}</div>
                <div className="mt-1 font-mono text-xs font-bold text-blue-600">
                  {evaluation.environmental.nearest_river_distance_m.toFixed(0)} meters
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Terrain Elevation</span>
                <div className="mt-1 font-bold text-slate-900">
                  {evaluation.environmental.terrain_elevation_m.toFixed(1)} m ASL
                </div>
                <div className="mt-1 text-xs text-slate-500">
                  Slope: <b>{evaluation.environmental.terrain_slope_pct.toFixed(1)}%</b> ({evaluation.environmental.slope_category})
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">BDP / Hill Restriction</span>
                <div className="mt-1 font-bold text-slate-900">
                  {evaluation.environmental.is_bdp_or_hill_zone ? (
                    <span className="text-rose-600 font-bold">BDP HILL ZONE RESTRICTED</span>
                  ) : (
                    <span className="text-emerald-700">Standard Development Plain</span>
                  )}
                </div>
                <div className="mt-1 text-xs text-slate-500">PMRDA Hill slope preservation</div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Forest Reserve Buffer</span>
                <div className="mt-1 font-bold text-slate-900">
                  {evaluation.environmental.in_forest_reserve_buffer ? (
                    <span className="text-amber-700 font-bold">100m Forest Buffer Alert</span>
                  ) : (
                    <span className="text-emerald-700">Clear of Forest Buffers</span>
                  )}
                </div>
                <div className="mt-1 text-xs text-slate-500">Forest Conservation Act</div>
              </div>
            </div>

            <div className="mt-6 rounded-xl border border-slate-100 bg-slate-50 p-4 text-xs text-slate-600">
              <span className="font-semibold text-slate-800">Statutory Notice: </span>
              {evaluation.environmental.statutory_disclaimer}
            </div>
          </div>
        </div>
      )}

      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 9. TAB: NETWORK RESILIENCE */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      {activeTab === "resilience" && evaluation && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-2xs">
            <h3 className="font-display text-base font-bold text-slate-900 mb-2">
              Network Resilience &amp; Single Points of Failure (SPOF)
            </h3>
            <p className="text-xs text-slate-500 mb-6">
              Evaluation of corridor redundancy, river crossing bottlenecks, and rerouting penalties during disruptions.
            </p>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Resilience Score</span>
                <div className="mt-2 font-display text-3xl font-extrabold text-slate-900">
                  {evaluation.resilience.resilience_score.toFixed(1)}
                  <span className="text-xs text-slate-400">/100</span>
                </div>
                <div className="mt-1 text-xs font-semibold text-blue-600">
                  Level: {evaluation.resilience.redundancy_level}
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Egress Corridors</span>
                <div className="mt-2 font-display text-3xl font-extrabold text-slate-900">
                  {evaluation.resilience.egress_corridors_count}
                </div>
                <div className="mt-1 text-xs text-slate-500">Independent outward road links</div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <span className="text-[11px] font-semibold text-slate-400 uppercase">Bottleneck Index</span>
                <div className="mt-2 font-display text-3xl font-extrabold text-slate-900">
                  {(evaluation.resilience.network_bottleneck_index * 100).toFixed(0)}%
                </div>
                <div className="mt-1 text-xs text-slate-500">Bridge &amp; flyover dependency ratio</div>
              </div>
            </div>

            <div className="mt-6">
              <h4 className="text-xs font-bold text-slate-900 mb-2">Identified Vulnerabilities</h4>
              {evaluation.resilience.single_points_of_failure_detected.length > 0 ? (
                <ul className="space-y-1.5 text-xs text-rose-800">
                  {evaluation.resilience.single_points_of_failure_detected.map((spof, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <AlertTriangle className="h-4 w-4 shrink-0 text-rose-600" />
                      <span>{spof}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <div className="flex items-center gap-2 text-xs text-emerald-700">
                  <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                  <span>High corridor redundancy; no fatal single points of failure detected.</span>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 10. TAB: QUANTUM-CLASSICAL FACILITY LOCATION OPTIMIZATION */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      {activeTab === "optimization" && (
        <div className="space-y-6">
          {/* Scientific Anti-Quantum Washing Banner */}
          <div className="rounded-2xl border border-blue-200 bg-blue-50/80 p-4 text-xs text-blue-900 shadow-2xs">
            <div className="flex items-center gap-2 font-bold mb-1">
              <Cpu className="h-4 w-4 text-blue-700" />
              <span>Rigorous Dual-Engine Formulation: Classical MILP vs QAOA Simulation</span>
            </div>
            <p className="text-blue-800 leading-relaxed text-[11px]">
              This solver formulates the P-Median facility location problem as a Mixed-Integer Linear Program (MILP) solved to guaranteed global optimality via <b>SciPy HiGHS ($1.000\alpha$)</b>.
              The optional quantum branch executes the Quantum Approximate Optimization Algorithm (QAOA) on <b>Qiskit Aer statevector emulation on a classical CPU</b>.
              No quantum advantage is claimed; QAOA is benchmarked to inspect approximation ratios and quantum hardware readiness.
            </p>
          </div>

          {/* Form */}
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
            <h3 className="font-display text-sm font-bold text-slate-900 mb-4">
              Regional Facility Location Parameters
            </h3>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 md:grid-cols-4">
              <div>
                <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                  Facilities to Open ($P$)
                </label>
                <input
                  type="number"
                  min="1"
                  max="10"
                  value={optFacilitiesCount}
                  onChange={(e) => setOptFacilitiesCount(parseInt(e.target.value) || 1)}
                  className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-1.5 font-mono text-xs font-semibold text-slate-800 shadow-2xs"
                />
              </div>

              <div>
                <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                  Redundancy Radius (km)
                </label>
                <input
                  type="number"
                  step="0.5"
                  min="1"
                  max="15"
                  value={optRedundancyRadius}
                  onChange={(e) => setOptRedundancyRadius(parseFloat(e.target.value) || 4.0)}
                  className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-1.5 font-mono text-xs font-semibold text-slate-800 shadow-2xs"
                />
              </div>

              <div className="flex flex-col justify-center">
                <label className="flex items-center gap-2 cursor-pointer mt-3">
                  <input
                    type="checkbox"
                    checked={optUseQAOA}
                    onChange={(e) => setOptUseQAOA(e.target.checked)}
                    className="h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                  />
                  <span className="text-xs font-semibold text-slate-800">
                    Run Qiskit Aer QAOA Emulation
                  </span>
                </label>
              </div>

              <div className="flex items-end">
                <button
                  onClick={handleRunOptimization}
                  disabled={isOptimizing}
                  className="flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 px-4 py-2 text-xs font-bold text-white shadow-xs hover:bg-blue-700 disabled:opacity-50"
                >
                  {isOptimizing ? (
                    <>
                      <RefreshCw className="h-4 w-4 animate-spin" />
                      <span>Solving MILP &amp; QAOA...</span>
                    </>
                  ) : (
                    <>
                      <Sparkles className="h-4 w-4" />
                      <span>Optimize Facility Network</span>
                    </>
                  )}
                </button>
              </div>
            </div>

            {optError && (
              <div className="mt-3 text-xs text-rose-600 font-semibold">{optError}</div>
            )}
          </div>

          {/* Results Display */}
          {optResult && (
            <div className="space-y-4">
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-2xs">
                  <span className="text-[11px] font-semibold text-slate-400 uppercase">HiGHS MILP Solver</span>
                  <div className="mt-2 font-display text-2xl font-bold text-slate-900">
                    {optResult.classical_solution.status}
                  </div>
                  <div className="mt-1 text-xs text-slate-500">
                    Optimality: <b>100.0% Exact</b>
                  </div>
                </div>

                <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-2xs">
                  <span className="text-[11px] font-semibold text-slate-400 uppercase">Qiskit QAOA Emulation</span>
                  <div className="mt-2 font-display text-2xl font-bold text-purple-700">
                    {optResult.qaoa_solution ? optResult.qaoa_solution.status : "Bypassed"}
                  </div>
                  <div className="mt-1 text-xs text-slate-500">
                    Agreement:{" "}
                    <b>
                      {optResult.solution_agreement_pct != null
                        ? `${(optResult.solution_agreement_pct * 100).toFixed(1)}%`
                        : "N/A"}
                    </b>
                  </div>
                </div>

                <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-2xs">
                  <span className="text-[11px] font-semibold text-slate-400 uppercase">Demand-Weighted Distance</span>
                  <div className="mt-2 font-display text-2xl font-bold text-slate-900">
                    {optResult.total_demand_weighted_distance_km.toFixed(1)} km
                  </div>
                  <div className="mt-1 text-xs text-slate-500">Across regional vertices</div>
                </div>

                <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-2xs">
                  <span className="text-[11px] font-semibold text-slate-400 uppercase">Execution Time</span>
                  <div className="mt-2 font-display text-2xl font-bold text-slate-900">
                    {optResult.execution_duration_sec.toFixed(3)}s
                  </div>
                  <div className="mt-1 text-xs text-slate-500">Dual-engine elapsed</div>
                </div>
              </div>

              {/* Selected Facilities Cards */}
              <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
                <h4 className="font-display text-sm font-bold text-slate-900 mb-3">
                  Optimal Facility Placements Selected ($P={optResult.num_facilities_to_open}$)
                </h4>
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
                  {optResult.selected_facility_locations.map((fac, idx) => (
                    <div
                      key={idx}
                      className="rounded-xl border border-emerald-200 bg-emerald-50/40 p-3.5 text-xs"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-emerald-800">Hub Placement #{idx + 1}</span>
                        <span className="rounded-md bg-emerald-600 px-1.5 py-0.5 text-[10px] font-bold text-white">
                          Selected
                        </span>
                      </div>
                      <div className="mt-2 font-semibold text-slate-900">{fac.site_name || fac.site_id}</div>
                      <div className="mt-1 font-mono text-[11px] text-slate-600">
                        Lat: {fac.lat?.toFixed(4)}, Lng: {fac.lng?.toFixed(4)}
                      </div>
                      <div className="mt-2 text-slate-500 text-[11px]">
                        Demand served: <b>{fac.demand_served_pct?.toFixed(1) || "100"}%</b>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 11. TAB: MULTI-SITE COMPARISON */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      {activeTab === "comparison" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-display text-sm font-bold text-slate-900">
                Candidate Development Sites Comparison (2 to 10 Sites)
              </h3>
              <button
                onClick={handleRunComparison}
                disabled={isComparing}
                className="flex items-center gap-1.5 rounded-xl bg-blue-600 px-3 py-1.5 text-xs font-bold text-white shadow-xs hover:bg-blue-700 disabled:opacity-50"
              >
                {isComparing ? (
                  <>
                    <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                    <span>Evaluating Candidates...</span>
                  </>
                ) : (
                  <>
                    <Scale className="h-3.5 w-3.5" />
                    <span>Compare Sites</span>
                  </>
                )}
              </button>
            </div>

            {/* Candidate list */}
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-3 mb-4">
              {comparisonSites.map((site, idx) => (
                <div key={idx} className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-800">Site #{idx + 1}</span>
                    <button
                      onClick={() =>
                        setComparisonSites(comparisonSites.filter((_, i) => i !== idx))
                      }
                      className="text-slate-400 hover:text-rose-600 text-[11px]"
                    >
                      Remove
                    </button>
                  </div>
                  <div className="mt-1 font-semibold text-slate-900">{site.name}</div>
                  <div className="mt-1 font-mono text-[11px] text-slate-500">
                    {site.lat.toFixed(4)}, {site.lng.toFixed(4)}
                  </div>
                </div>
              ))}
            </div>

            {comparisonResult && (
              <div className="mt-6 space-y-4">
                <div className="overflow-x-auto rounded-xl border border-slate-200">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-slate-50 text-[11px] uppercase tracking-wider text-slate-500 border-b border-slate-200">
                      <tr>
                        <th className="px-4 py-2.5">Rank</th>
                        <th className="px-4 py-2.5">Candidate Site</th>
                        <th className="px-4 py-2.5">Composite Score</th>
                        <th className="px-4 py-2.5">Tier</th>
                        <th className="px-4 py-2.5">Peak Transit</th>
                        <th className="px-4 py-2.5">Substation</th>
                        <th className="px-4 py-2.5">Flood Hazard</th>
                        <th className="px-4 py-2.5">Pareto Frontier</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 font-sans">
                      {comparisonResult.ranking.map((row, i) => (
                        <tr key={i} className="hover:bg-slate-50/50">
                          <td className="px-4 py-2.5 font-bold text-slate-900">#{i + 1}</td>
                          <td className="px-4 py-2.5 font-medium text-slate-900">{row.site_name}</td>
                          <td className="px-4 py-2.5 font-mono font-bold text-blue-600">
                            {row.composite_suitability_score.toFixed(1)}
                          </td>
                          <td className="px-4 py-2.5">
                            <span className="rounded-md bg-slate-100 px-2 py-0.5 text-[10px] font-bold">
                              {row.suitability_tier}
                            </span>
                          </td>
                          <td className="px-4 py-2.5 font-mono">
                            {row.estimated_transit_time_peak_min.toFixed(0)}m
                          </td>
                          <td className="px-4 py-2.5 font-mono">
                            {row.nearest_substation_distance_m.toFixed(0)}m
                          </td>
                          <td className="px-4 py-2.5">
                            <span
                              className={cn(
                                "font-semibold text-[11px]",
                                row.flood_hazard_level === "CRITICAL"
                                  ? "text-rose-600"
                                  : row.flood_hazard_level === "HIGH"
                                  ? "text-rose-500"
                                  : "text-emerald-600"
                              )}
                            >
                              {row.flood_hazard_level}
                            </span>
                          </td>
                          <td className="px-4 py-2.5">
                            {comparisonResult.pareto_frontier_sites.includes(row.site_id) ? (
                              <span className="rounded-md bg-emerald-50 px-2 py-0.5 text-[10px] font-bold text-emerald-700">
                                PARETO OPTIMAL
                              </span>
                            ) : (
                              <span className="text-slate-400 text-[10px]">Dominated</span>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                  <h4 className="text-xs font-bold text-slate-900 mb-1">Trade-Off Analysis Synthesis</h4>
                  <p className="text-xs text-slate-600 leading-relaxed">
                    {comparisonResult.trade_off_analysis}
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 12. TAB: ASSET CATALOG EXPLORER */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      {activeTab === "assets" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
            <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between mb-4">
              {/* Category Pills */}
              <div className="flex flex-wrap items-center gap-1.5">
                {["ALL", "TRANSPORTATION", "INDUSTRIAL_LOGISTICS", "UTILITIES", "ENVIRONMENTAL"].map((cat) => (
                  <button
                    key={cat}
                    onClick={() => setAssetFilterCategory(cat)}
                    className={`rounded-xl px-2.5 py-1 text-xs font-medium transition-all ${
                      assetFilterCategory === cat
                        ? "bg-slate-900 text-white font-bold"
                        : "border border-slate-200 bg-slate-50 text-slate-600 hover:bg-slate-100"
                    }`}
                  >
                    {cat.replace("_", " ")}
                  </button>
                ))}
              </div>

              {/* Search */}
              <div className="relative w-full md:w-64">
                <Search className="absolute left-3 top-2.5 h-3.5 w-3.5 text-slate-400" />
                <input
                  type="text"
                  placeholder="Search 49 verified assets..."
                  value={assetSearchQuery}
                  onChange={(e) => setAssetSearchQuery(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 pl-8 pr-3 py-1.5 text-xs text-slate-800 focus:border-blue-500 focus:outline-none"
                />
              </div>
            </div>

            {/* Table */}
            <div className="overflow-x-auto rounded-xl border border-slate-200">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 text-[11px] uppercase tracking-wider text-slate-500 border-b border-slate-200">
                  <tr>
                    <th className="px-4 py-2.5">Asset ID</th>
                    <th className="px-4 py-2.5">Name</th>
                    <th className="px-4 py-2.5">Category</th>
                    <th className="px-4 py-2.5">Type</th>
                    <th className="px-4 py-2.5">Coordinates</th>
                    <th className="px-4 py-2.5">Capacity Status</th>
                    <th className="px-4 py-2.5">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {filteredAssets.map((asset) => (
                    <tr key={asset.asset_id} className="hover:bg-slate-50/50">
                      <td className="px-4 py-2.5 font-mono text-[11px] text-slate-600">
                        {asset.asset_id}
                      </td>
                      <td className="px-4 py-2.5 font-semibold text-slate-900">{asset.name}</td>
                      <td className="px-4 py-2.5">
                        <span
                          className={cn(
                            "rounded-md px-2 py-0.5 text-[10px] font-bold uppercase",
                            asset.category === "TRANSPORTATION"
                              ? "bg-blue-50 text-blue-700"
                              : asset.category === "INDUSTRIAL_LOGISTICS"
                              ? "bg-amber-50 text-amber-700"
                              : asset.category === "UTILITIES"
                              ? "bg-purple-50 text-purple-700"
                              : "bg-emerald-50 text-emerald-700"
                          )}
                        >
                          {asset.category.replace("_", " ")}
                        </span>
                      </td>
                      <td className="px-4 py-2.5 font-mono text-slate-600 text-[11px]">
                        {asset.asset_type}
                      </td>
                      <td className="px-4 py-2.5 font-mono text-slate-500 text-[11px]">
                        {asset.lat.toFixed(4)}, {asset.lng.toFixed(4)}
                      </td>
                      <td className="px-4 py-2.5">
                        <span
                          className={cn(
                            "rounded-md px-1.5 py-0.5 font-mono text-[10px] font-semibold",
                            asset.capacity_status === "VERIFIED_CAPACITY"
                              ? "bg-emerald-100 text-emerald-800 font-bold"
                              : "bg-slate-100 text-slate-600"
                          )}
                        >
                          {asset.capacity_status}
                        </span>
                      </td>
                      <td className="px-4 py-2.5">
                        <button
                          onClick={() => {
                            setSiteLat(asset.lat);
                            setSiteLng(asset.lng);
                            setSiteName(`Asset Centroid: ${asset.name}`);
                            setActiveTab("overview");
                            handleRunSiteEvaluation(asset.lat, asset.lng, `Asset Centroid: ${asset.name}`);
                          }}
                          className="rounded-lg bg-blue-50 px-2 py-1 text-[11px] font-semibold text-blue-700 hover:bg-blue-100"
                        >
                          Evaluate At
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* ─────────────────────────────────────────────────────────────────── */}
      {/* 13. TAB: REPORT DOSSIER & TRACE LOADER */}
      {/* ─────────────────────────────────────────────────────────────────── */}
      {activeTab === "report" && (
        <div className="space-y-6">
          {/* SQLite Trace Retrieval Card */}
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
            <h3 className="font-display text-sm font-bold text-slate-900 mb-2">
              SQLite WAL Historical Trace Retrieval
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Retrieve immutable evaluations previously committed to `infrastructure_evaluations` storage.
            </p>

            <div className="flex gap-2 max-w-md">
              <input
                type="text"
                placeholder="Enter Evaluation ID (e.g. INFRA_EVAL_...)"
                value={lookupId}
                onChange={(e) => setLookupId(e.target.value)}
                className="flex-1 rounded-xl border border-slate-200 px-3 py-1.5 font-mono text-xs text-slate-800 focus:border-blue-500 focus:outline-none"
              />
              <button
                onClick={handleTraceLookup}
                disabled={isLookingUp}
                className="rounded-xl bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-800 disabled:opacity-50"
              >
                {isLookingUp ? "Loading..." : "Load Trace"}
              </button>
            </div>
            {lookupError && (
              <div className="mt-2 text-xs text-rose-600 font-semibold">{lookupError}</div>
            )}
          </div>

          {/* Generate Report Button */}
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="font-display text-sm font-bold text-slate-900">
                  Publication-Grade Markdown Dossier Generator
                </h3>
                <p className="text-xs text-slate-500">
                  Compile complete statutory due-diligence checklist, methodology and provenance hash.
                </p>
              </div>
              <button
                onClick={handleGenerateReport}
                disabled={isGeneratingReport || !evaluation}
                className="flex items-center gap-1.5 rounded-xl bg-blue-600 px-4 py-2 text-xs font-bold text-white shadow-xs hover:bg-blue-700 disabled:opacity-50"
              >
                {isGeneratingReport ? (
                  <>
                    <RefreshCw className="h-4 w-4 animate-spin" />
                    <span>Generating Dossier...</span>
                  </>
                ) : (
                  <>
                    <FileText className="h-4 w-4" />
                    <span>Generate Dossier</span>
                  </>
                )}
              </button>
            </div>

            {report && (
              <div className="mt-4 space-y-3">
                <div className="flex items-center justify-between bg-slate-50 p-3 rounded-xl border border-slate-200">
                  <div className="text-xs">
                    <span className="font-bold text-slate-800">Report ID:</span>{" "}
                    <span className="font-mono text-slate-600">{report.report_id}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => {
                        navigator.clipboard.writeText(report.markdown_content);
                        setReportCopied(true);
                        setTimeout(() => setReportCopied(false), 2000);
                      }}
                      className="flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                    >
                      {reportCopied ? <Check className="h-3.5 w-3.5 text-emerald-600" /> : <Copy className="h-3.5 w-3.5" />}
                      <span>{reportCopied ? "Copied" : "Copy Markdown"}</span>
                    </button>

                    <button
                      onClick={() => {
                        const blob = new Blob([report.markdown_content], { type: "text/markdown" });
                        const url = URL.createObjectURL(blob);
                        const a = document.createElement("a");
                        a.href = url;
                        a.download = `${report.report_id}.md`;
                        a.click();
                        URL.revokeObjectURL(url);
                      }}
                      className="flex items-center gap-1 rounded-lg bg-blue-600 px-2.5 py-1 text-xs font-semibold text-white hover:bg-blue-700"
                    >
                      <Download className="h-3.5 w-3.5" />
                      <span>Download .md</span>
                    </button>
                  </div>
                </div>

                <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 font-mono text-xs text-slate-800 max-h-[500px] overflow-y-auto whitespace-pre-wrap">
                  {report.markdown_content}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
    </div>
  );
}

