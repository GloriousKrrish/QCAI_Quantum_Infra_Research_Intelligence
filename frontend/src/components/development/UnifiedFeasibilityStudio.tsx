import React, { useState, useEffect, useMemo } from "react";
import {
  Award,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  ShieldAlert,
  ShieldCheck,
  Droplets,
  Sun,
  Leaf,
  Layers,
  Building2,
  DollarSign,
  Clock,
  Activity,
  Sliders,
  FileText,
  Copy,
  Download,
  RefreshCw,
  GitCompare,
  TrendingUp,
  Info,
  Check,
  Zap,
  Flame,
  Scale,
  Sparkles,
  Search,
  ExternalLink
} from "lucide-react";
import { cn } from "../../lib/utils";
import {
  fetchParcels,
  fetchParcelScenarios,
  analyzeUnifiedFeasibility,
  scoreUnifiedFeasibility,
  compareUnifiedFeasibility,
  fetchFeasibilityReport,
  fetchSustainabilityHealth,
  type LandParcel,
  type DevelopmentScenario,
  type UnifiedFeasibilityAssessment,
  type FeasibilityClassification,
  type FeasibilityDimensionResult,
  type SustainabilityScenarioVariant,
  type ParetoComparisonReport,
  type FeasibilityScoringConfig
} from "../../lib/api";

type FeasibilityWorkspaceTab =
  | "executive"
  | "scorecard"
  | "regulatory"
  | "capacity"
  | "infrastructure"
  | "engineering"
  | "capex"
  | "schedule"
  | "financial"
  | "water"
  | "energy"
  | "carbon"
  | "variants"
  | "weights"
  | "pareto"
  | "dossier";

export default function UnifiedFeasibilityStudio() {
  // Navigation & Parcels
  const [parcels, setParcels] = useState<LandParcel[]>([]);
  const [selectedParcelId, setSelectedParcelId] = useState<string>("pune-kharadi-01");
  const [scenarios, setScenarios] = useState<DevelopmentScenario[]>([]);
  const [selectedScenarioId, setSelectedScenarioId] = useState<string>("SCEN-RES-STANDARD");
  const [activeTab, setActiveTab] = useState<FeasibilityWorkspaceTab>("executive");

  // Feasibility State
  const [assessment, setAssessment] = useState<UnifiedFeasibilityAssessment | null>(null);
  const [paretoReport, setParetoReport] = useState<ParetoComparisonReport | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [hasBoreholeReport, setHasBoreholeReport] = useState<boolean>(true);
  const [copied, setCopied] = useState<boolean>(false);
  const [engineHealth, setEngineHealth] = useState<any>(null);

  // Scoring Weights State
  const [customWeights, setCustomWeights] = useState<Record<string, number>>({
    regulatory_compliance: 0.15,
    development_capacity: 0.10,
    infrastructure_connectivity: 0.10,
    engineering_risk: 0.10,
    construction_cost: 0.10,
    financial_viability: 0.15,
    schedule_velocity: 0.10,
    water_sustainability: 0.05,
    energy_carbon: 0.05,
    greenspace_environmental: 0.10,
  });

  // Load Parcels on Mount
  useEffect(() => {
    async function initData() {
      try {
        const pList = await fetchParcels();
        setParcels(pList || []);
        if (pList && pList.length > 0) {
          setSelectedParcelId(pList[0].id);
        }
        const health = await fetchSustainabilityHealth();
        setEngineHealth(health);
      } catch (err) {
        console.warn("Could not load initial parcels or health", err);
      }
    }
    initData();
  }, []);

  // Load Scenarios when Parcel changes
  useEffect(() => {
    async function loadScenarios() {
      if (!selectedParcelId) return;
      try {
        const sList = await fetchParcelScenarios(selectedParcelId);
        setScenarios(sList || []);
        if (sList && sList.length > 0) {
          setSelectedScenarioId(sList[0].scenario_id);
        } else {
          setSelectedScenarioId(`SCEN-${selectedParcelId}-STD`);
        }
      } catch (err) {
        setScenarios([]);
        setSelectedScenarioId(`SCEN-${selectedParcelId}-STD`);
      }
    }
    loadScenarios();
  }, [selectedParcelId]);

  // Execute Feasibility Analysis
  const handleAnalyze = async () => {
    setLoading(true);
    try {
      const result = await analyzeUnifiedFeasibility({
        scenario_id: selectedScenarioId,
        parcel_id: selectedParcelId,
        has_geotechnical_borehole_report: hasBoreholeReport,
        custom_weights: customWeights,
      });
      setAssessment(result);

      // Trigger multi-scenario Pareto comparison
      const compareIds = [
        selectedScenarioId,
        "SCEN-COMM-OFFICE",
        "SCEN-PREMIUM-HIGHRISE",
      ];
      try {
        const pareto = await compareUnifiedFeasibility({ scenario_ids: compareIds });
        setParetoReport(pareto);
      } catch (pErr) {
        console.warn("Pareto comparison error", pErr);
      }
    } catch (err) {
      console.error("Feasibility analysis failed", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedScenarioId) {
      handleAnalyze();
    }
  }, [selectedScenarioId, hasBoreholeReport]);

  // Recalculate weights
  const handleWeightChange = async (dimKey: string, val: number) => {
    const updated = { ...customWeights, [dimKey]: val };
    setCustomWeights(updated);
    if (!assessment) return;

    try {
      const res = await scoreUnifiedFeasibility({
        scenario_id: assessment.scenario_id,
        parcel_id: assessment.parcel_id,
        has_geotechnical_borehole_report: hasBoreholeReport,
        custom_weights: updated,
      });
      setAssessment((prev) =>
        prev
          ? {
              ...prev,
              overall_feasibility_score: res.overall_feasibility_score,
              dimensions: res.dimensions,
            }
          : null
      );
    } catch (err) {
      console.error("Weight scoring failed", err);
    }
  };

  // Copy Dossier Markdown
  const handleCopyMarkdown = () => {
    if (!assessment) return;
    const reportText = JSON.stringify(assessment, null, 2);
    navigator.clipboard.writeText(reportText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2500);
  };

  // Download Dossier
  const handleDownloadDossier = async () => {
    if (!assessment) return;
    try {
      const rep = await fetchFeasibilityReport({ execution_id: assessment.execution_id });
      const blob = new Blob([rep.report_markdown], { type: "text/markdown;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `FEASIBILITY_DOSSIER_${assessment.scenario_id}.md`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      console.error("Download failed", err);
    }
  };

  // Classification Styling Helper
  const getClassificationMeta = (cls?: FeasibilityClassification) => {
    switch (cls) {
      case "FEASIBLE_WITH_VERIFIED_INPUTS":
        return {
          label: "FEASIBLE WITH VERIFIED INPUTS",
          color: "bg-emerald-50 text-emerald-800 border-emerald-300",
          icon: <CheckCircle2 className="w-5 h-5 text-emerald-600" />,
          desc: "Full statutory compliance, positive financial return, verified infrastructure and access.",
        };
      case "CONDITIONALLY_FEASIBLE":
        return {
          label: "CONDITIONALLY FEASIBLE",
          color: "bg-amber-50 text-amber-800 border-amber-300",
          icon: <AlertTriangle className="w-5 h-5 text-amber-600" />,
          desc: "Feasible subject to statutory clearances (Environmental Clearance, Fire NOC, or TDR purchase).",
        };
      case "INDICATIVE_FEASIBILITY_ONLY":
        return {
          label: "INDICATIVE FEASIBILITY ONLY",
          color: "bg-sky-50 text-sky-800 border-sky-300",
          icon: <Info className="w-5 h-5 text-sky-600" />,
          desc: "Preliminary feasibility derived from baseline engineering and planning assumptions.",
        };
      case "REQUIRES_FURTHER_INVESTIGATION":
        return {
          label: "REQUIRES FURTHER INVESTIGATION",
          color: "bg-orange-50 text-orange-800 border-orange-300",
          icon: <AlertTriangle className="w-5 h-5 text-orange-600" />,
          desc: "Critical subsoil geotechnical bearing capacity or boundary survey unverified.",
        };
      case "BLOCKED_BY_VERIFIED_CONSTRAINTS":
        return {
          label: "BLOCKED BY VERIFIED CONSTRAINTS",
          color: "bg-rose-50 text-rose-800 border-rose-300",
          icon: <ShieldAlert className="w-5 h-5 text-rose-600" />,
          desc: "Statutory prohibition (Zoning violation, sub-standard road width, Blue Floodline, or BDP hill slope).",
        };
      case "INSUFFICIENT_DATA":
      default:
        return {
          label: "INSUFFICIENT DATA",
          color: "bg-slate-50 text-slate-800 border-slate-300",
          icon: <XCircle className="w-5 h-5 text-slate-600" />,
          desc: "Required land parcel geometry or building typology data missing.",
        };
    }
  };

  const meta = getClassificationMeta(assessment?.overall_classification);

  return (
    <div className="flex flex-col min-h-screen bg-slate-50 text-slate-900">
      {/* ── TOP HEADER ──────────────────────────────────────────────── */}
      <header className="sticky top-0 z-30 bg-white border-b border-slate-200 px-6 py-4 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2 py-0.5 rounded text-xs font-semibold bg-emerald-100 text-emerald-800 uppercase tracking-wider">
              Phase 07.6
            </span>
            <h1 className="text-xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
              <Award className="w-5 h-5 text-emerald-600" />
              Unified Development Feasibility & Sustainability Intelligence Studio
            </h1>
          </div>
          <p className="text-xs text-slate-500 mt-0.5">
            10-Dimension Decision Engine | Carbon CEA v19 | GRIHA Indicative Rating | Multi-Objective Pareto Frontier
          </p>
        </div>

        {/* Global Action Bar */}
        <div className="flex items-center flex-wrap gap-2">
          {/* Parcel Selector */}
          <div className="flex items-center gap-1.5 bg-slate-100 px-3 py-1.5 rounded-lg border border-slate-200">
            <Building2 className="w-4 h-4 text-slate-500" />
            <select
              value={selectedParcelId}
              onChange={(e) => setSelectedParcelId(e.target.value)}
              className="bg-transparent text-xs font-medium text-slate-800 focus:outline-none"
            >
              {parcels.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name || p.id}
                </option>
              ))}
              {parcels.length === 0 && (
                <option value="pune-kharadi-01">Kharadi IT Parcel (PMRDA)</option>
              )}
            </select>
          </div>

          {/* Scenario Selector */}
          <div className="flex items-center gap-1.5 bg-slate-100 px-3 py-1.5 rounded-lg border border-slate-200">
            <Layers className="w-4 h-4 text-slate-500" />
            <select
              value={selectedScenarioId}
              onChange={(e) => setSelectedScenarioId(e.target.value)}
              className="bg-transparent text-xs font-medium text-slate-800 focus:outline-none"
            >
              {scenarios.map((s) => (
                <option key={s.scenario_id} value={s.scenario_id}>
                  {s.scenario_name || s.scenario_id}
                </option>
              ))}
              {scenarios.length === 0 && (
                <>
                  <option value="SCEN-RES-STANDARD">Residential Standard (FSI 2.2)</option>
                  <option value="SCEN-COMM-OFFICE">Commercial Grade-A Office (FSI 2.8)</option>
                  <option value="SCEN-PREMIUM-HIGHRISE">High-End Residential Towers (FSI 3.2)</option>
                </>
              )}
            </select>
          </div>

          {/* Borehole Soil Toggle */}
          <button
            onClick={() => setHasBoreholeReport(!hasBoreholeReport)}
            className={cn(
              "px-3 py-1.5 rounded-lg border text-xs font-medium flex items-center gap-1.5 transition-colors",
              hasBoreholeReport
                ? "bg-emerald-50 text-emerald-800 border-emerald-200 hover:bg-emerald-100"
                : "bg-orange-50 text-orange-800 border-orange-200 hover:bg-orange-100"
            )}
            title="Toggle presence of certified geotechnical borehole soil investigation"
          >
            {hasBoreholeReport ? (
              <>
                <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
                Soil Verified (SBC)
              </>
            ) : (
              <>
                <AlertTriangle className="w-3.5 h-3.5 text-orange-600" />
                Soil Unverified
              </>
            )}
          </button>

          {/* Refresh Analysis */}
          <button
            onClick={handleAnalyze}
            disabled={loading}
            className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-medium flex items-center gap-1.5 shadow-sm transition-colors disabled:opacity-50"
          >
            <RefreshCw className={cn("w-3.5 h-3.5", loading && "animate-spin")} />
            Evaluate Feasibility
          </button>

          {/* Dossier Download */}
          <button
            onClick={handleDownloadDossier}
            disabled={!assessment}
            className="px-3 py-1.5 rounded-lg bg-white border border-slate-300 hover:bg-slate-50 text-slate-700 text-xs font-medium flex items-center gap-1.5 shadow-sm transition-colors"
          >
            <Download className="w-3.5 h-3.5 text-slate-500" />
            Export Dossier
          </button>
        </div>
      </header>

      {/* ── WORKSPACE TABS ─────────────────────────────────────────── */}
      <nav className="bg-white border-b border-slate-200 px-6 py-2 flex items-center gap-1.5 overflow-x-auto shadow-xs text-xs">
        {[
          { id: "executive", label: "Executive Overview", icon: <Award className="w-3.5 h-3.5" /> },
          { id: "scorecard", label: "10-Dimension Scorecard", icon: <Scale className="w-3.5 h-3.5" /> },
          { id: "water", label: "Water Sustainability", icon: <Droplets className="w-3.5 h-3.5" /> },
          { id: "energy", label: "Energy & Solar PV", icon: <Sun className="w-3.5 h-3.5" /> },
          { id: "carbon", label: "Carbon Accounting", icon: <Flame className="w-3.5 h-3.5" /> },
          { id: "variants", label: "Strategic Variants", icon: <Sparkles className="w-3.5 h-3.5" /> },
          { id: "pareto", label: "Pareto Frontier", icon: <GitCompare className="w-3.5 h-3.5" /> },
          { id: "weights", label: "Scoring Workbench", icon: <Sliders className="w-3.5 h-3.5" /> },
          { id: "dossier", label: "Decision Dossier", icon: <FileText className="w-3.5 h-3.5" /> },
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as FeasibilityWorkspaceTab)}
            className={cn(
              "px-3 py-1.5 rounded-md font-medium flex items-center gap-1.5 transition-all whitespace-nowrap",
              activeTab === tab.id
                ? "bg-emerald-600 text-white shadow-xs"
                : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
            )}
          >
            {tab.icon}
            {tab.label}
          </button>
        ))}
      </nav>

      {/* ── MAIN STUDIO CONTENT ────────────────────────────────────── */}
      <main className="flex-1 p-6 max-w-7xl mx-auto w-full space-y-6">
        {loading && (
          <div className="bg-white p-8 rounded-xl border border-slate-200 shadow-sm flex flex-col items-center justify-center text-center space-y-3">
            <RefreshCw className="w-8 h-8 text-emerald-600 animate-spin" />
            <div className="font-semibold text-slate-800 text-sm">
              Synthesizing Multi-Disciplinary Feasibility Intelligence...
            </div>
            <div className="text-xs text-slate-500 max-w-md">
              Evaluating UDCPR zoning tables, 20-component Capex, CPM schedule floats, CEA grid carbon baseline v19, and fatal blocker constraints.
            </div>
          </div>
        )}

        {!loading && assessment && (
          <>
            {/* ── FATAL BLOCKER ALERT (IF ACTIVE) ─────────────────── */}
            {assessment.has_fatal_blockers && (
              <div className="bg-rose-50 border-2 border-rose-400 rounded-xl p-5 shadow-sm flex items-start gap-4 animate-in fade-in">
                <div className="p-2.5 bg-rose-100 rounded-lg text-rose-700">
                  <ShieldAlert className="w-7 h-7" />
                </div>
                <div className="flex-1 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <h3 className="font-bold text-rose-900 text-base flex items-center gap-2">
                      DETERMINISTIC FATAL BLOCKERS ACTIVE — DEVELOPMENT PROHIBITED
                    </h3>
                    <span className="text-xs px-2.5 py-0.5 rounded-full bg-rose-200 text-rose-900 font-bold uppercase">
                      Score Capped at {assessment.overall_feasibility_score.toFixed(1)}
                    </span>
                  </div>
                  <p className="text-xs text-rose-800">
                    The platform identified verified statutory or physical constraints that deterministically block positive feasibility. Under statutory decision governance, high financial yields or sustainability scores CANNOT average away these blockers.
                  </p>
                  <ul className="mt-2 space-y-1">
                    {assessment.fatal_blockers.map((blocker, i) => (
                      <li key={i} className="text-xs font-semibold text-rose-950 flex items-center gap-1.5">
                        <span className="w-1.5 h-1.5 rounded-full bg-rose-600"></span>
                        {blocker}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            )}

            {/* ── WORKSPACE: EXECUTIVE OVERVIEW ──────────────────── */}
            {activeTab === "executive" && (
              <div className="space-y-6">
                {/* Master Metric Cards */}
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  {/* Classification Card */}
                  <div className={cn("p-5 rounded-xl border shadow-xs flex flex-col justify-between", meta.color)}>
                    <div>
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-semibold uppercase tracking-wider">Classification</span>
                        {meta.icon}
                      </div>
                      <div className="text-base font-extrabold mt-2 leading-tight">
                        {meta.label}
                      </div>
                    </div>
                    <p className="text-xs mt-3 opacity-90">{meta.desc}</p>
                  </div>

                  {/* Feasibility Score Card */}
                  <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs flex flex-col justify-between">
                    <div>
                      <div className="flex items-center justify-between text-slate-500 text-xs font-medium">
                        <span>Overall Feasibility Score</span>
                        <Scale className="w-4 h-4 text-emerald-600" />
                      </div>
                      <div className="flex items-baseline gap-2 mt-2">
                        <span className="text-3xl font-extrabold text-slate-900">
                          {assessment.overall_feasibility_score.toFixed(1)}
                        </span>
                        <span className="text-xs text-slate-500">/ 100.0</span>
                      </div>
                    </div>
                    <div className="w-full bg-slate-100 rounded-full h-2 mt-3">
                      <div
                        className={cn(
                          "h-2 rounded-full",
                          assessment.overall_feasibility_score >= 70
                            ? "bg-emerald-500"
                            : assessment.overall_feasibility_score >= 50
                            ? "bg-amber-500"
                            : "bg-rose-500"
                        )}
                        style={{ width: `${Math.min(100, assessment.overall_feasibility_score)}%` }}
                      ></div>
                    </div>
                  </div>

                  {/* Data Completeness Index */}
                  <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs flex flex-col justify-between">
                    <div>
                      <div className="flex items-center justify-between text-slate-500 text-xs font-medium">
                        <span>Data Completeness Index</span>
                        <ShieldCheck className="w-4 h-4 text-sky-600" />
                      </div>
                      <div className="flex items-baseline gap-2 mt-2">
                        <span className="text-3xl font-extrabold text-slate-900">
                          {assessment.data_completeness.completeness_index_pct.toFixed(1)}%
                        </span>
                        <span className="text-xs text-slate-500">verified inputs</span>
                      </div>
                    </div>
                    <div className="text-xs text-slate-500 mt-3 flex items-center justify-between">
                      <span>{assessment.data_completeness.verified_official_count} official records</span>
                      <span>{assessment.data_completeness.missing_unverified_count} missing</span>
                    </div>
                  </div>

                  {/* GRIHA Sustainability Rating */}
                  <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs flex flex-col justify-between">
                    <div>
                      <div className="flex items-center justify-between text-slate-500 text-xs font-medium">
                        <span>GRIHA Rating (Indicative)</span>
                        <Leaf className="w-4 h-4 text-emerald-600" />
                      </div>
                      <div className="text-lg font-bold text-emerald-700 mt-2">
                        {assessment.sustainability_profile.griha_indicative_rating}
                      </div>
                    </div>
                    <div className="text-xs text-slate-500 mt-3 flex items-center justify-between">
                      <span>Score: {assessment.sustainability_profile.composite_sustainability_score.toFixed(1)}/100</span>
                      <span className="text-emerald-600 font-semibold">GRIHA v2019</span>
                    </div>
                  </div>
                </div>

                {/* 10-Dimension Snapshot Grid */}
                <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-xs">
                  <h3 className="font-bold text-slate-900 text-sm mb-4 flex items-center gap-2">
                    <Scale className="w-4 h-4 text-emerald-600" />
                    Multi-Dimensional Feasibility Health Matrix
                  </h3>
                  <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
                    {Object.entries(assessment.dimensions).map(([key, dim]) => (
                      <div
                        key={key}
                        className={cn(
                          "p-3 rounded-lg border text-xs flex flex-col justify-between space-y-1.5",
                          dim.is_blocked
                            ? "bg-rose-50 border-rose-200 text-rose-900"
                            : "bg-slate-50 border-slate-200 text-slate-800"
                        )}
                      >
                        <div className="font-semibold truncate" title={dim.dimension_name}>
                          {dim.dimension_name}
                        </div>
                        <div className="flex items-baseline justify-between">
                          <span className="text-lg font-bold">{dim.normalized_score.toFixed(1)}</span>
                          <span className="text-[10px] text-slate-500">wt: {dim.weight.toFixed(2)}</span>
                        </div>
                        <div className="text-[11px] text-slate-600 truncate" title={dim.raw_metric}>
                          {dim.raw_metric}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Statutory Clearances & Investigations */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {/* Conditional Clearances */}
                  <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs space-y-3">
                    <h4 className="font-bold text-slate-900 text-xs flex items-center gap-1.5 text-amber-700">
                      <AlertTriangle className="w-4 h-4" />
                      Mandatory Conditional Statutory Clearances
                    </h4>
                    {assessment.conditional_requirements.length > 0 ? (
                      <ul className="space-y-2">
                        {assessment.conditional_requirements.map((req, i) => (
                          <li key={i} className="text-xs text-slate-700 flex items-start gap-2 bg-amber-50/50 p-2 rounded border border-amber-100">
                            <span className="w-1.5 h-1.5 rounded-full bg-amber-500 mt-1.5 shrink-0"></span>
                            <span>{req}</span>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-xs text-slate-500">No special conditional clearances required for this scale.</p>
                    )}
                  </div>

                  {/* Recommended Site Investigations */}
                  <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs space-y-3">
                    <h4 className="font-bold text-slate-900 text-xs flex items-center gap-1.5 text-sky-700">
                      <Info className="w-4 h-4" />
                      Required On-Site Technical Investigations
                    </h4>
                    {assessment.recommended_investigations.length > 0 ? (
                      <ul className="space-y-2">
                        {assessment.recommended_investigations.map((inv, i) => (
                          <li key={i} className="text-xs text-slate-700 flex items-start gap-2 bg-sky-50/50 p-2 rounded border border-sky-100">
                            <span className="w-1.5 h-1.5 rounded-full bg-sky-500 mt-1.5 shrink-0"></span>
                            <span>{inv}</span>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-xs text-slate-500">All standard geotechnical and infrastructure verifications complete.</p>
                    )}
                  </div>
                </div>

                {/* Key Financial & Schedule Indicators */}
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Gross Development Value</span>
                    <div className="text-xl font-bold text-slate-900 mt-1">
                      ₹{assessment.financial_summary.gross_development_value_crore?.toFixed(2)} Cr
                    </div>
                    <span className="text-[11px] text-slate-500">Sales realization</span>
                  </div>
                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Net Developer Profit</span>
                    <div className="text-xl font-bold text-emerald-700 mt-1">
                      ₹{assessment.financial_summary.net_developer_profit_crore?.toFixed(2)} Cr
                    </div>
                    <span className="text-[11px] text-emerald-600 font-semibold">
                      {assessment.financial_summary.developer_margin_pct?.toFixed(1)}% margin
                    </span>
                  </div>
                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Projected IRR</span>
                    <div className="text-xl font-bold text-slate-900 mt-1">
                      {assessment.financial_summary.projected_irr_pct?.toFixed(1)}%
                    </div>
                    <span className="text-[11px] text-slate-500">ROI: {assessment.financial_summary.developer_roi_pct?.toFixed(1)}%</span>
                  </div>
                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Schedule Duration</span>
                    <div className="text-xl font-bold text-slate-900 mt-1">
                      {assessment.schedule_summary.total_duration_working_days} days
                    </div>
                    <span className="text-[11px] text-slate-500">P80: {assessment.schedule_summary.p80_completion_date}</span>
                  </div>
                </div>
              </div>
            )}

            {/* ── WORKSPACE: 10-DIMENSION SCORECARD ──────────────── */}
            {activeTab === "scorecard" && (
              <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-xs space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-bold text-slate-900 text-sm">Detailed 10-Dimension Scorecard</h3>
                    <p className="text-xs text-slate-500">
                      Standardized normalized ratings (0 to 100) with statutory blocker isolation.
                    </p>
                  </div>
                  <div className="text-xs font-semibold text-slate-700 bg-slate-100 px-3 py-1.5 rounded-lg border">
                    Aggregate Feasibility Score: {assessment.overall_feasibility_score.toFixed(1)} / 100
                  </div>
                </div>

                <div className="overflow-x-auto">
                  <table className="w-full text-xs text-left">
                    <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider border-b">
                      <tr>
                        <th className="py-2.5 px-3">Dimension</th>
                        <th className="py-2.5 px-3">Raw Metric & Evaluation</th>
                        <th className="py-2.5 px-3 text-center">Score (0-100)</th>
                        <th className="py-2.5 px-3 text-center">Weight</th>
                        <th className="py-2.5 px-3 text-center">Weighted Score</th>
                        <th className="py-2.5 px-3 text-center">Status</th>
                        <th className="py-2.5 px-3">Provenance / Source</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {Object.entries(assessment.dimensions).map(([key, dim]) => (
                        <tr key={key} className={cn("hover:bg-slate-50/80 transition-colors", dim.is_blocked && "bg-rose-50/50")}>
                          <td className="py-3 px-3 font-semibold text-slate-900">{dim.dimension_name}</td>
                          <td className="py-3 px-3 text-slate-700">
                            <div>{dim.raw_metric}</div>
                            {dim.blocker_reason && (
                              <div className="text-rose-600 font-semibold text-[11px] mt-0.5">
                                🛑 {dim.blocker_reason}
                              </div>
                            )}
                          </td>
                          <td className="py-3 px-3 text-center font-bold text-slate-900">
                            {dim.normalized_score.toFixed(1)}
                          </td>
                          <td className="py-3 px-3 text-center text-slate-600">{dim.weight.toFixed(2)}</td>
                          <td className="py-3 px-3 text-center font-bold text-emerald-700">
                            {dim.weighted_score.toFixed(2)}
                          </td>
                          <td className="py-3 px-3 text-center">
                            {dim.is_blocked ? (
                              <span className="px-2 py-0.5 rounded text-[11px] font-bold bg-rose-100 text-rose-800">
                                BLOCKED
                              </span>
                            ) : (
                              <span className="px-2 py-0.5 rounded text-[11px] font-bold bg-emerald-100 text-emerald-800">
                                COMPLIANT
                              </span>
                            )}
                          </td>
                          <td className="py-3 px-3 text-slate-500 text-[11px]">{dim.provenance_status}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* ── WORKSPACE: WATER SUSTAINABILITY ─────────────────── */}
            {activeTab === "water" && (
              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Daily Water Demand</span>
                    <div className="text-2xl font-bold text-slate-900 mt-1">
                      {assessment.sustainability_profile.water_profile.daily_water_demand_liters?.toLocaleString()} L/day
                    </div>
                    <span className="text-[11px] text-slate-500">
                      Domestic: {assessment.sustainability_profile.water_profile.domestic_water_demand_lpcd} LPCD | Flushing: {assessment.sustainability_profile.water_profile.flushing_water_demand_lpcd} LPCD
                    </span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Annual Water Demand</span>
                    <div className="text-2xl font-bold text-slate-900 mt-1">
                      {assessment.sustainability_profile.water_profile.annual_water_demand_kiloliters?.toLocaleString()} kL/yr
                    </div>
                    <span className="text-[11px] text-slate-500">~{assessment.sustainability_profile.water_profile.estimated_occupancy} occupants</span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Rainwater Harvesting Potential</span>
                    <div className="text-2xl font-bold text-emerald-700 mt-1">
                      {assessment.sustainability_profile.water_profile.annual_rainwater_harvesting_kl?.toLocaleString()} kL/yr
                    </div>
                    <span className="text-[11px] text-emerald-600 font-semibold">
                      Offset: {assessment.sustainability_profile.water_profile.rwh_offset_percentage?.toFixed(1)}% of demand
                    </span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">STP Treatment Capacity</span>
                    <div className="text-2xl font-bold text-sky-700 mt-1">
                      {assessment.sustainability_profile.water_profile.stp_capacity_kld} kLD
                    </div>
                    <span className="text-[11px] text-slate-500">
                      Dual-plumbing reuse: {assessment.sustainability_profile.water_profile.treated_water_reuse_liters_day?.toLocaleString()} L/day
                    </span>
                  </div>
                </div>

                <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-xs space-y-3">
                  <h3 className="font-bold text-slate-900 text-sm">Water Balance & Engineering Assumptions</h3>
                  <ul className="space-y-1.5">
                    {assessment.sustainability_profile.water_profile.assumptions?.map((asm, i) => (
                      <li key={i} className="text-xs text-slate-600 flex items-center gap-2">
                        <Check className="w-3.5 h-3.5 text-emerald-600" />
                        {asm}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            )}

            {/* ── WORKSPACE: ENERGY & SOLAR PV ───────────────────── */}
            {activeTab === "energy" && (
              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Energy Performance Index (EPI)</span>
                    <div className="text-2xl font-bold text-slate-900 mt-1">
                      {assessment.sustainability_profile.energy_profile.energy_performance_index_kwh_sqm_year}
                    </div>
                    <span className="text-[11px] text-slate-500">kWh / m² / year</span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Annual Building Energy</span>
                    <div className="text-2xl font-bold text-slate-900 mt-1">
                      {assessment.sustainability_profile.energy_profile.annual_building_energy_demand_kwh?.toLocaleString()} kWh
                    </div>
                    <span className="text-[11px] text-slate-500">Monthly: ~{assessment.sustainability_profile.energy_profile.monthly_energy_demand_kwh?.toLocaleString()} kWh</span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Rooftop Solar PV Installed</span>
                    <div className="text-2xl font-bold text-amber-600 mt-1">
                      {assessment.sustainability_profile.energy_profile.installed_solar_pv_capacity_kwp} kWp
                    </div>
                    <span className="text-[11px] text-amber-700 font-semibold">
                      Yield: {assessment.sustainability_profile.energy_profile.annual_solar_pv_generation_kwh?.toLocaleString()} kWh/yr
                    </span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Clean Energy Offset</span>
                    <div className="text-2xl font-bold text-emerald-700 mt-1">
                      {assessment.sustainability_profile.energy_profile.renewable_energy_offset_pct?.toFixed(1)}%
                    </div>
                    <span className="text-[11px] text-slate-500">
                      Grid reliance: {assessment.sustainability_profile.energy_profile.grid_energy_dependency_pct?.toFixed(1)}%
                    </span>
                  </div>
                </div>

                <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-xs space-y-3">
                  <h3 className="font-bold text-slate-900 text-sm">Solar Insolation & Array Assumptions</h3>
                  <ul className="space-y-1.5">
                    {assessment.sustainability_profile.energy_profile.assumptions?.map((asm, i) => (
                      <li key={i} className="text-xs text-slate-600 flex items-center gap-2">
                        <Check className="w-3.5 h-3.5 text-amber-600" />
                        {asm}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            )}

            {/* ── WORKSPACE: CARBON ACCOUNTING ───────────────────── */}
            {activeTab === "carbon" && (
              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Embodied Carbon</span>
                    <div className="text-2xl font-bold text-slate-900 mt-1">
                      {assessment.environmental_impact.embodied_carbon_tonnes_co2e?.toLocaleString()}
                    </div>
                    <span className="text-[11px] text-slate-500">tonnes CO₂e (Cradle-to-Gate)</span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Net Operational Carbon</span>
                    <div className="text-2xl font-bold text-slate-900 mt-1">
                      {assessment.environmental_impact.net_annual_operational_carbon_tonnes_co2e?.toLocaleString()}
                    </div>
                    <span className="text-[11px] text-slate-500">tonnes CO₂e / year</span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">50-Year Lifecycle Carbon</span>
                    <div className="text-2xl font-bold text-slate-900 mt-1">
                      {assessment.environmental_impact.lifecycle_50yr_carbon_tonnes_co2e?.toLocaleString()}
                    </div>
                    <span className="text-[11px] text-slate-500">tonnes CO₂e structural life</span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs text-slate-500 font-medium">Carbon Intensity</span>
                    <div className="text-2xl font-bold text-emerald-700 mt-1">
                      {assessment.environmental_impact.carbon_intensity_kg_co2e_per_sqm_bua?.toFixed(1)}
                    </div>
                    <span className="text-[11px] text-slate-500">kg CO₂e / m² BUA</span>
                  </div>
                </div>

                {/* Emission Factors Registry */}
                <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-xs space-y-4">
                  <h3 className="font-bold text-slate-900 text-sm">Verified Emission Factor Traceability</h3>
                  <div className="overflow-x-auto">
                    <table className="w-full text-xs text-left">
                      <thead className="bg-slate-50 text-slate-600 uppercase border-b">
                        <tr>
                          <th className="py-2 px-3">Material / Energy Source</th>
                          <th className="py-2 px-3">Emission Factor</th>
                          <th className="py-2 px-3">Source Organization</th>
                          <th className="py-2 px-3">Document Reference</th>
                          <th className="py-2 px-3 text-center">Confidence</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {assessment.environmental_impact.emission_factors_applied?.map((f) => (
                          <tr key={f.factor_id} className="hover:bg-slate-50">
                            <td className="py-2.5 px-3 font-semibold text-slate-800">{f.material_or_fuel}</td>
                            <td className="py-2.5 px-3 font-bold text-slate-900">{f.emission_factor_value} {f.unit}</td>
                            <td className="py-2.5 px-3 text-slate-600">{f.source_organization}</td>
                            <td className="py-2.5 px-3 text-slate-500 text-[11px]">{f.source_document}</td>
                            <td className="py-2.5 px-3 text-center font-semibold text-emerald-700">
                              {(f.confidence * 100).toFixed(0)}%
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            )}

            {/* ── WORKSPACE: STRATEGIC VARIANTS ──────────────────── */}
            {activeTab === "variants" && (
              <div className="space-y-6">
                <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-xs space-y-4">
                  <div>
                    <h3 className="font-bold text-slate-900 text-sm">6 Strategic Sustainability Scenarios</h3>
                    <p className="text-xs text-slate-500">
                      Evaluated intervention packages with Capex premiums, annual OpEx operational savings, and simple payback.
                    </p>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    {assessment.sustainability_scenarios?.map((v) => (
                      <div key={v.variant_id} className="p-4 rounded-xl border border-slate-200 bg-slate-50/50 hover:bg-slate-50 transition-colors flex flex-col justify-between space-y-3">
                        <div>
                          <div className="flex items-center justify-between">
                            <span className="text-[10px] font-bold text-slate-500 uppercase">{v.variant_id}</span>
                            <span className="px-2 py-0.5 rounded text-[11px] font-bold bg-emerald-100 text-emerald-800">
                              Score: {v.composite_sustainability_score.toFixed(1)}
                            </span>
                          </div>
                          <h4 className="font-bold text-slate-900 text-sm mt-1">{v.name}</h4>
                          <p className="text-xs text-slate-600 mt-1 line-clamp-3">{v.description}</p>
                        </div>

                        <div className="pt-3 border-t border-slate-200 text-xs space-y-1.5">
                          <div className="flex justify-between">
                            <span className="text-slate-500">Capex Delta:</span>
                            <span className="font-semibold text-slate-900">+₹{v.additional_capex_crore.toFixed(2)} Cr</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-slate-500">Annual OpEx Savings:</span>
                            <span className="font-semibold text-emerald-700">₹{v.annual_opex_savings_crore.toFixed(2)} Cr/yr</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-slate-500">Simple Payback:</span>
                            <span className="font-semibold text-slate-900">{v.simple_payback_years > 0 ? `${v.simple_payback_years.toFixed(1)} years` : "Immediate"}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-slate-500">Carbon Reduction:</span>
                            <span className="font-semibold text-emerald-600">{v.carbon_reduction_pct.toFixed(1)}%</span>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* ── WORKSPACE: PARETO FRONTIER ─────────────────────── */}
            {activeTab === "pareto" && paretoReport && (
              <div className="space-y-6">
                <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-xs space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="font-bold text-slate-900 text-sm">Multi-Objective Pareto Trade-Off Frontier</h3>
                      <p className="text-xs text-slate-500">
                        Non-dominated trade-off extraction balancing IRR, Capex, Duration, Carbon, and Sustainability.
                      </p>
                    </div>
                    <span className="px-3 py-1 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">
                      {paretoReport.pareto_efficient_count} Efficient Scenarios Identified
                    </span>
                  </div>

                  <div className="overflow-x-auto">
                    <table className="w-full text-xs text-left">
                      <thead className="bg-slate-50 text-slate-600 uppercase border-b">
                        <tr>
                          <th className="py-2.5 px-3">Scenario</th>
                          <th className="py-2.5 px-3 text-center">Projected IRR</th>
                          <th className="py-2.5 px-3 text-center">Total Capex</th>
                          <th className="py-2.5 px-3 text-center">Duration</th>
                          <th className="py-2.5 px-3 text-center">Carbon Intensity</th>
                          <th className="py-2.5 px-3 text-center">Sustainability Score</th>
                          <th className="py-2.5 px-3 text-center">Pareto Status</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {paretoReport.tradeoff_items?.map((item) => (
                          <tr key={item.scenario_id} className={cn("hover:bg-slate-50", item.is_pareto_efficient && "bg-emerald-50/40")}>
                            <td className="py-3 px-3 font-semibold text-slate-900">{item.scenario_name}</td>
                            <td className="py-3 px-3 text-center font-bold text-emerald-700">{item.projected_irr_pct.toFixed(1)}%</td>
                            <td className="py-3 px-3 text-center text-slate-800">₹{item.total_investment_crore.toFixed(2)} Cr</td>
                            <td className="py-3 px-3 text-center text-slate-800">{item.duration_working_days} days</td>
                            <td className="py-3 px-3 text-center text-slate-800">{item.carbon_intensity_kg_sqm.toFixed(0)} kg/m²</td>
                            <td className="py-3 px-3 text-center font-semibold text-slate-900">{item.sustainability_score.toFixed(1)}</td>
                            <td className="py-3 px-3 text-center">
                              {item.is_pareto_efficient ? (
                                <span className="px-2 py-0.5 rounded text-[11px] font-bold bg-emerald-100 text-emerald-800">
                                  NON-DOMINATED
                                </span>
                              ) : (
                                <span className="px-2 py-0.5 rounded text-[11px] font-bold bg-slate-100 text-slate-600">
                                  DOMINATED
                                </span>
                              )}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  <div className="p-4 bg-slate-50 rounded-lg border border-slate-200 text-xs space-y-1">
                    <span className="font-bold text-slate-800">Strategic Insights:</span>
                    {paretoReport.tradeoff_insights?.map((ins, i) => (
                      <p key={i} className="text-slate-600">• {ins}</p>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* ── WORKSPACE: SCORING WORKBENCH ───────────────────── */}
            {activeTab === "weights" && (
              <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-xs space-y-6">
                <div>
                  <h3 className="font-bold text-slate-900 text-sm">Interactive Multi-Criteria Scoring Workbench</h3>
                  <p className="text-xs text-slate-500">
                    Adjust dimension weights to model developer priorities (Financial Yield vs Carbon Stewardship vs Schedule Speed).
                    Fatal constraints strictly remain isolated from weighting.
                  </p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {Object.entries(assessment.dimensions).map(([key, dim]) => (
                    <div key={key} className="space-y-2 p-3 bg-slate-50 rounded-lg border border-slate-200">
                      <div className="flex justify-between items-center text-xs">
                        <span className="font-bold text-slate-800">{dim.dimension_name}</span>
                        <span className="font-mono text-emerald-700 font-semibold">
                          {(customWeights[key] || dim.weight).toFixed(2)} ({((customWeights[key] || dim.weight) * 100).toFixed(0)}%)
                        </span>
                      </div>
                      <input
                        type="range"
                        min="0.0"
                        max="0.40"
                        step="0.01"
                        value={customWeights[key] || dim.weight}
                        onChange={(e) => handleWeightChange(key, parseFloat(e.target.value))}
                        className="w-full accent-emerald-600 cursor-pointer"
                      />
                      <div className="flex justify-between text-[11px] text-slate-500">
                        <span>Score: {dim.normalized_score.toFixed(1)}</span>
                        <span>Weighted: {dim.weighted_score.toFixed(2)}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* ── WORKSPACE: DECISION DOSSIER ────────────────────── */}
            {activeTab === "dossier" && (
              <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-xs space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-bold text-slate-900 text-sm">Executive Development Feasibility Dossier</h3>
                    <p className="text-xs text-slate-500">
                      Official exportable assessment document for investment committees and planning authorities.
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={handleCopyMarkdown}
                      className="px-3 py-1.5 rounded-lg border border-slate-300 hover:bg-slate-50 text-slate-700 text-xs font-medium flex items-center gap-1.5"
                    >
                      {copied ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
                      {copied ? "Copied" : "Copy JSON"}
                    </button>
                    <button
                      onClick={handleDownloadDossier}
                      className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-medium flex items-center gap-1.5 shadow-xs"
                    >
                      <Download className="w-3.5 h-3.5" />
                      Download Markdown
                    </button>
                  </div>
                </div>

                <div className="bg-slate-900 text-slate-100 p-4 rounded-lg font-mono text-xs overflow-x-auto max-h-[500px]">
                  <pre>{JSON.stringify(assessment, null, 2)}</pre>
                </div>
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}
