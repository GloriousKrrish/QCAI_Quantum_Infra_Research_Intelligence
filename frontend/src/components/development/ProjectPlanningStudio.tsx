import React, { useState, useEffect, useMemo } from "react";
import {
  Calendar,
  Clock,
  AlertTriangle,
  CheckCircle2,
  TrendingUp,
  FileText,
  Copy,
  Download,
  RefreshCw,
  Search,
  Filter,
  HardHat,
  Truck,
  Users,
  Layers,
  Building2,
  DollarSign,
  ShieldCheck,
  Activity,
  Sliders,
  ChevronRight,
  Sparkles,
  GitCommit,
  GitBranch,
  BarChart3,
  Flame,
  Info,
  Maximize2,
  Check,
} from "lucide-react";
import { cn } from "../../lib/utils";
import {
  fetchParcels,
  fetchParcelScenarios,
  fetchProjectPlanningHealth,
  generateProjectSchedule,
  runDelaySimulation,
  fetchProjectRisks,
  compareProjectScenarios,
  fetchProjectReport,
  type LandParcel,
  type DevelopmentScenario,
  type ComprehensiveProjectPlanResponse,
  type ScheduleTask,
  type MilestoneRecord,
  type ResourceUtilizationSnapshot,
  type MonthlyCashFlowItem,
  type ConstructionCashFlowPlan,
  type MonteCarloDelaySimulationResult,
  type EngineeringRiskRecord,
  type EngineeringRiskRegister,
  type ProjectStage,
} from "../../lib/api";

export default function ProjectPlanningStudio() {
  // Parcels & Scenarios
  const [parcels, setParcels] = useState<LandParcel[]>([]);
  const [selectedParcelId, setSelectedParcelId] = useState<string>("pune-kharadi-01");
  const [selectedParcel, setSelectedParcel] = useState<LandParcel | null>(null);
  const [scenarios, setScenarios] = useState<DevelopmentScenario[]>([]);
  const [selectedScenarioId, setSelectedScenarioId] = useState<string>("");
  const [selectedScenario, setSelectedScenario] = useState<DevelopmentScenario | null>(null);

  // Scheduling Configuration
  const [startDate, setStartDate] = useState<string>("2026-06-01");
  const [workingDaysPerWeek, setWorkingDaysPerWeek] = useState<number>(6);
  const [monsoonBuffer, setMonsoonBuffer] = useState<boolean>(true);
  const [qualityTier, setQualityTier] = useState<string>("STANDARD");

  // Monte Carlo Simulation Config
  const [simulationRuns, setSimulationRuns] = useState<number>(500);
  const [randomSeed, setRandomSeed] = useState<number>(42);
  const [targetDateInput, setTargetDateInput] = useState<string>("");

  // Risk Register Config
  const [soilBoreholeSurveyAvailable, setSoilBoreholeSurveyAvailable] = useState<boolean>(false);

  // Engine Data & Results
  const [engineHealth, setEngineHealth] = useState<any>(null);
  const [projectPlan, setProjectPlan] = useState<ComprehensiveProjectPlanResponse | null>(null);
  const [comparisonData, setComparisonData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [reportLoading, setReportLoading] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [copiedReport, setCopiedReport] = useState<boolean>(false);
  const [reportMarkdown, setReportMarkdown] = useState<string>("");

  // Active Workspace Tab (1 to 12)
  const [activeTab, setActiveTab] = useState<
    | "overview"
    | "schedule"
    | "gantt"
    | "critical-path"
    | "milestones"
    | "resources"
    | "cashflow"
    | "simulation"
    | "risks"
    | "matrix"
    | "comparison"
    | "dossier"
  >("overview");

  // Filters
  const [taskSearch, setTaskSearch] = useState<string>("");
  const [taskStageFilter, setTaskStageFilter] = useState<string>("ALL");
  const [criticalOnlyFilter, setCriticalOnlyFilter] = useState<boolean>(false);
  const [riskCategoryFilter, setRiskCategoryFilter] = useState<string>("ALL");
  const [selectedRiskTier, setSelectedRiskTier] = useState<string>("ALL");

  // Load Parcels and Engine Health on Mount
  useEffect(() => {
    async function loadInitialData() {
      try {
        setLoading(true);
        const [parcelsData, healthData] = await Promise.allSettled([
          fetchParcels(),
          fetchProjectPlanningHealth(),
        ]);

        if (healthData.status === "fulfilled") {
          setEngineHealth(healthData.value);
        }

        if (parcelsData.status === "fulfilled" && parcelsData.value.length > 0) {
          setParcels(parcelsData.value);
          const defaultP = parcelsData.value[0];
          setSelectedParcelId(defaultP.id);
          setSelectedParcel(defaultP);
        }
      } catch (err: any) {
        console.error("Failed to load initial project planning data:", err);
        setErrorMsg("Failed to connect to Phase 07.5 project planning service.");
      } finally {
        setLoading(false);
      }
    }
    loadInitialData();
  }, []);

  // Load Scenarios when Parcel changes
  useEffect(() => {
    if (!selectedParcelId) return;
    const parcelObj = parcels.find((p) => p.id === selectedParcelId) || null;
    setSelectedParcel(parcelObj);

    async function loadScenarios() {
      try {
        const scenData = await fetchParcelScenarios(selectedParcelId);
        if (scenData && scenData.length > 0) {
          setScenarios(scenData);
          setSelectedScenarioId(scenData[0].scenario_id);
          setSelectedScenario(scenData[0]);
        } else {
          setScenarios([]);
          setSelectedScenarioId("");
          setSelectedScenario(null);
        }
      } catch (err) {
        console.error("Failed to fetch scenarios for parcel:", err);
      }
    }
    loadScenarios();
  }, [selectedParcelId, parcels]);

  // Execute Project Schedule Synthesis
  const handleGenerateSchedule = async () => {
    if (!selectedScenarioId) {
      setErrorMsg("Please select or generate a development scenario first.");
      return;
    }
    try {
      setLoading(true);
      setErrorMsg(null);
      const plan = await generateProjectSchedule({
        scenario_id: selectedScenarioId,
        start_date: startDate,
        working_days_per_week: workingDaysPerWeek,
        monsoon_buffer: monsoonBuffer,
        quality_tier: qualityTier,
        soil_borehole_report_available: soilBoreholeSurveyAvailable,
      });
      setProjectPlan(plan);

      // Auto-fetch comparison if multiple scenarios exist
      if (scenarios.length >= 2) {
        try {
          const comp = await compareProjectScenarios({
            scenario_ids: scenarios.slice(0, 3).map((s) => s.scenario_id),
            start_date: startDate,
          });
          setComparisonData(comp);
        } catch (e) {
          console.warn("Comparative analysis fallback:", e);
        }
      }
    } catch (err: any) {
      console.error("Error generating project schedule:", err);
      setErrorMsg(err.response?.data?.detail || "Failed to generate project plan.");
    } finally {
      setLoading(false);
    }
  };

  // Re-run Monte Carlo Simulation with custom inputs
  const handleRunSimulation = async () => {
    if (!projectPlan) return;
    try {
      setLoading(true);
      const simRes = await runDelaySimulation({
        scenario_id: projectPlan.scenario_id,
        simulation_runs: simulationRuns,
        random_seed: randomSeed,
        target_completion_date: targetDateInput || undefined,
      });
      setProjectPlan({
        ...projectPlan,
        delay_simulation: simRes,
      });
    } catch (err: any) {
      console.error("Error running Monte Carlo simulation:", err);
      setErrorMsg(err.response?.data?.detail || "Simulation run failed.");
    } finally {
      setLoading(false);
    }
  };

  // Generate Markdown Planning Dossier
  const handleGenerateReport = async () => {
    if (!projectPlan) return;
    try {
      setReportLoading(true);
      const rep = await fetchProjectReport({
        execution_id: projectPlan.execution_id,
        scenario_id: projectPlan.scenario_id,
      });
      setReportMarkdown(rep.report_markdown);
    } catch (err) {
      console.error("Error generating report:", err);
    } finally {
      setReportLoading(false);
    }
  };

  const copyToClipboard = () => {
    if (!reportMarkdown) return;
    navigator.clipboard.writeText(reportMarkdown);
    setCopiedReport(true);
    setTimeout(() => setCopiedReport(false), 2500);
  };

  // Filtered Tasks
  const filteredTasks = useMemo(() => {
    if (!projectPlan) return [];
    return projectPlan.tasks.filter((t) => {
      const matchSearch =
        t.task_name.toLowerCase().includes(taskSearch.toLowerCase()) ||
        t.task_id.toLowerCase().includes(taskSearch.toLowerCase()) ||
        t.work_package.toLowerCase().includes(taskSearch.toLowerCase());
      const matchStage = taskStageFilter === "ALL" || t.stage === taskStageFilter;
      const matchCritical = !criticalOnlyFilter || t.is_critical;
      return matchSearch && matchStage && matchCritical;
    });
  }, [projectPlan, taskSearch, taskStageFilter, criticalOnlyFilter]);

  // Filtered Risks
  const filteredRisks = useMemo(() => {
    if (!projectPlan) return [];
    return projectPlan.risk_register.risks.filter((r) => {
      const matchCat =
        riskCategoryFilter === "ALL" ||
        r.category.toLowerCase().includes(riskCategoryFilter.toLowerCase());
      const matchTier = selectedRiskTier === "ALL" || r.severity_tier === selectedRiskTier;
      return matchCat && matchTier;
    });
  }, [projectPlan, riskCategoryFilter, selectedRiskTier]);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
      {/* ── TOP HEADER / ENGINE STATUS ── */}
      <header className="bg-white border-b border-slate-200 px-6 py-4 sticky top-0 z-30 shadow-xs">
        <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-indigo-600 text-white flex items-center justify-center shadow-md">
              <Calendar className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h1 className="text-xl font-bold tracking-tight text-slate-900">
                  Project Scheduling & Engineering Risk Intelligence
                </h1>
                <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-50 text-indigo-700 border border-indigo-200">
                  Phase 07.5
                </span>
                <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
                  Active CPM Engine
                </span>
              </div>
              <p className="text-xs text-slate-500">
                18-Stage WBS Construction Schedules • Kahn DAG Critical Path • Resource Leveling • S-Curve Cash Flows • Monte Carlo Risk
              </p>
            </div>
          </div>

          {/* Action Toolbar */}
          <div className="flex items-center space-x-2">
            <button
              onClick={handleGenerateSchedule}
              disabled={loading || !selectedScenarioId}
              className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white rounded-lg text-sm font-semibold shadow-xs flex items-center space-x-2 transition-all cursor-pointer"
            >
              <RefreshCw className={cn("w-4 h-4", loading && "animate-spin")} />
              <span>{projectPlan ? "Recalculate Schedule" : "Synthesize Project Plan"}</span>
            </button>
          </div>
        </div>
      </header>

      {/* ── STATUTORY ADVISORY STRIP ── */}
      <div className="bg-amber-50 border-b border-amber-200 px-6 py-2 text-xs text-amber-900 flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" />
          <span>
            <strong>STATUTORY ENGINEERING DISCLAIMER:</strong> This platform is an executive planning and decision-support simulation. Explicitly NOT a certified Project Management commitment, licensed structural engineering approval, or statutory PMRDA/PMC building sanction. Subsurface geotechnical conditions remain <strong>UNKNOWN</strong> until certified borehole core testing is completed.
          </span>
        </div>
        <span className="font-mono text-[11px] text-amber-700 shrink-0">CPWD / PWD Empirical Norms</span>
      </div>

      {/* ── MAIN WORKSPACE CONTAINER ── */}
      <div className="max-w-7xl mx-auto w-full px-6 py-6 flex-1 flex flex-col space-y-6">
        {/* PARCEL & SCENARIO CONTROLS STRIP */}
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="text-xs font-semibold text-slate-500 uppercase tracking-wider block mb-1">
              Select Land Parcel
            </label>
            <select
              value={selectedParcelId}
              onChange={(e) => setSelectedParcelId(e.target.value)}
              className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-900 font-medium focus:ring-2 focus:ring-indigo-500 focus:outline-hidden"
            >
              {parcels.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name || p.id} ({p.area_acres} Acres)
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-xs font-semibold text-slate-500 uppercase tracking-wider block mb-1">
              Development Scenario
            </label>
            <select
              value={selectedScenarioId}
              onChange={(e) => {
                setSelectedScenarioId(e.target.value);
                setSelectedScenario(scenarios.find((s) => s.scenario_id === e.target.value) || null);
              }}
              disabled={scenarios.length === 0}
              className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-900 font-medium focus:ring-2 focus:ring-indigo-500 focus:outline-hidden disabled:bg-slate-100"
            >
              {scenarios.length === 0 ? (
                <option value="">No scenarios available for parcel</option>
              ) : (
                scenarios.map((s) => (
                  <option key={s.scenario_id} value={s.scenario_id}>
                    {s.scenario_name || s.typology} ({Math.round(s.total_bua_sqm).toLocaleString()} sqm BUA)
                  </option>
                ))
              )}
            </select>
          </div>

          <div>
            <label className="text-xs font-semibold text-slate-500 uppercase tracking-wider block mb-1">
              Project Start Date
            </label>
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-900 font-medium focus:ring-2 focus:ring-indigo-500 focus:outline-hidden"
            />
          </div>

          <div className="flex flex-wrap items-center gap-3 pt-5">
            <label className="flex items-center space-x-2 text-sm text-slate-700 cursor-pointer select-none">
              <input
                type="checkbox"
                checked={monsoonBuffer}
                onChange={(e) => setMonsoonBuffer(e.target.checked)}
                className="w-4 h-4 rounded text-indigo-600 focus:ring-indigo-500 border-slate-300"
              />
              <span className="font-medium text-xs">Monsoon Dampening (0.70x Jun-Sep)</span>
            </label>

            <label className="flex items-center space-x-2 text-sm text-slate-700 cursor-pointer select-none">
              <input
                type="checkbox"
                checked={soilBoreholeSurveyAvailable}
                onChange={(e) => setSoilBoreholeSurveyAvailable(e.target.checked)}
                className="w-4 h-4 rounded text-blue-600 focus:ring-blue-500 border-slate-300"
              />
              <span className="font-medium text-xs">Geotechnical Borehole Survey (Verified)</span>
            </label>

            <select
              value={workingDaysPerWeek}
              onChange={(e) => setWorkingDaysPerWeek(Number(e.target.value))}
              className="bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1.5 text-xs text-slate-800 font-medium"
            >
              <option value={5}>5-Day Work Week</option>
              <option value={6}>6-Day Work Week (Standard)</option>
              <option value={7}>7-Day 24/7 Shifts</option>
            </select>
          </div>
        </div>

        {/* ERROR NOTIFICATION */}
        {errorMsg && (
          <div className="bg-rose-50 border border-rose-200 text-rose-800 px-4 py-3 rounded-xl text-sm flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <AlertTriangle className="w-5 h-5 text-rose-600 shrink-0" />
              <span>{errorMsg}</span>
            </div>
            <button
              onClick={() => setErrorMsg(null)}
              className="text-xs font-semibold text-rose-600 hover:text-rose-800 cursor-pointer"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* WORKSPACE NAVIGATION TABS (12 WORKSPACES) */}
        <div className="flex items-center space-x-1 border-b border-slate-200 overflow-x-auto pb-px">
          {[
            { id: "overview", label: "Executive Overview", icon: Activity },
            { id: "schedule", label: "WBS Schedule Table", icon: Calendar },
            { id: "gantt", label: "Gantt Timeline", icon: TrendingUp },
            { id: "critical-path", label: "Critical Path (CPM)", icon: GitBranch },
            { id: "milestones", label: "Milestones", icon: GitCommit },
            { id: "resources", label: "Manpower & Equipment", icon: Users },
            { id: "cashflow", label: "Cash Flow S-Curve", icon: DollarSign },
            { id: "simulation", label: "Delay Simulation", icon: Flame },
            { id: "risks", label: "Engineering Risks", icon: ShieldCheck },
            { id: "matrix", label: "5x5 Risk Matrix", icon: BarChart3 },
            { id: "comparison", label: "Scenario Comparator", icon: Sliders },
            { id: "dossier", label: "Planning Dossier", icon: FileText },
          ].map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => {
                  setActiveTab(tab.id as any);
                  if (tab.id === "dossier" && !reportMarkdown) {
                    handleGenerateReport();
                  }
                }}
                className={cn(
                  "px-3.5 py-2.5 rounded-t-lg text-xs font-semibold flex items-center space-x-1.5 transition-all whitespace-nowrap cursor-pointer",
                  isActive
                    ? "bg-white text-indigo-700 border-t-2 border-indigo-600 border-x border-slate-200 shadow-2xs font-bold"
                    : "text-slate-500 hover:text-slate-800 hover:bg-slate-100"
                )}
              >
                <Icon className={cn("w-4 h-4", isActive ? "text-indigo-600" : "text-slate-400")} />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>

        {/* ── WORKSPACE CONTENT REGION ── */}
        {!projectPlan ? (
          <div className="bg-white rounded-xl border border-slate-200 p-12 text-center flex flex-col items-center justify-center space-y-4 shadow-xs">
            <div className="w-16 h-16 rounded-2xl bg-indigo-50 text-indigo-600 flex items-center justify-center">
              <Calendar className="w-8 h-8" />
            </div>
            <div className="max-w-md">
              <h3 className="text-lg font-bold text-slate-900">No Active Project Plan</h3>
              <p className="text-sm text-slate-500 mt-1">
                Select a parcel and development scenario above, then click <strong>"Synthesize Project Plan"</strong> to generate the complete 18-stage schedule, Critical Path, cash flow, and risk register.
              </p>
            </div>
            <button
              onClick={handleGenerateSchedule}
              disabled={loading || !selectedScenarioId}
              className="mt-2 px-5 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-sm font-semibold shadow-xs flex items-center space-x-2 cursor-pointer"
            >
              <RefreshCw className={cn("w-4 h-4", loading && "animate-spin")} />
              <span>Initialize Construction Schedule</span>
            </button>
          </div>
        ) : (
          <div className="flex flex-col space-y-6">
            {/* ═══════════════════════════════════════════════════════════════ */}
            {/* 1. EXECUTIVE OVERVIEW WORKSPACE */}
            {/* ═══════════════════════════════════════════════════════════════ */}
            {activeTab === "overview" && (
              <div className="space-y-6">
                {/* 6 Top Metric Cards */}
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Duration</span>
                    <div className="mt-1 flex items-baseline space-x-1">
                      <span className="text-2xl font-bold text-slate-900">{projectPlan.total_duration_working_days}</span>
                      <span className="text-xs text-slate-500">working days</span>
                    </div>
                    <span className="text-[11px] text-slate-400 mt-0.5 block">{projectPlan.total_duration_calendar_days} calendar days</span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Deterministic Target</span>
                    <div className="mt-1 flex items-baseline space-x-1">
                      <span className="text-lg font-bold text-slate-900">{projectPlan.deterministic_completion_date}</span>
                    </div>
                    <span className="text-[11px] text-emerald-600 font-medium mt-0.5 block">Start: {projectPlan.start_date}</span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Critical Path</span>
                    <div className="mt-1 flex items-baseline space-x-1">
                      <span className="text-2xl font-bold text-rose-600">{projectPlan.critical_path_task_ids.length}</span>
                      <span className="text-xs text-slate-500">/ {projectPlan.tasks.length} tasks</span>
                    </div>
                    <span className="text-[11px] text-rose-700 font-medium mt-0.5 block">Zero Total Float</span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">P80 Stochastic Date</span>
                    <div className="mt-1 flex items-baseline space-x-1">
                      <span className="text-lg font-bold text-indigo-700">{projectPlan.delay_simulation.p80_completion_date}</span>
                    </div>
                    <span className="text-[11px] text-indigo-600 font-medium mt-0.5 block">
                      +{projectPlan.delay_simulation.p80_duration_days - projectPlan.total_duration_working_days}d delay buffer
                    </span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Total Construction Capex</span>
                    <div className="mt-1 flex items-baseline space-x-1">
                      <span className="text-2xl font-bold text-slate-900">₹{projectPlan.cashflow_plan.total_budget_crore.toFixed(2)}</span>
                      <span className="text-xs text-slate-500">Cr</span>
                    </div>
                    <span className="text-[11px] text-slate-400 mt-0.5 block">
                      Peak: ₹{projectPlan.cashflow_plan.peak_monthly_funding_crore.toFixed(2)} Cr (Mo {projectPlan.cashflow_plan.peak_month_index})
                    </span>
                  </div>

                  <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
                    <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Engineering Risk Index</span>
                    <div className="mt-1 flex items-baseline space-x-1">
                      <span className={cn(
                        "text-2xl font-bold",
                        projectPlan.risk_register.overall_risk_index > 50 ? "text-rose-600" : "text-amber-600"
                      )}>
                        {projectPlan.risk_register.overall_risk_index.toFixed(1)}
                      </span>
                      <span className="text-xs text-slate-500">/ 100</span>
                    </div>
                    <span className="text-[11px] text-amber-700 font-medium mt-0.5 block">
                      {projectPlan.risk_register.critical_count} Critical • {projectPlan.risk_register.high_count} High
                    </span>
                  </div>
                </div>

                {/* Subsurface Soil Alert Banner */}
                <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs flex items-center justify-between">
                  <div className="flex items-center space-x-4">
                    <div className="w-12 h-12 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center shrink-0">
                      <HardHat className="w-6 h-6" />
                    </div>
                    <div>
                      <h4 className="text-sm font-bold text-slate-900">Geotechnical Subsurface Status: {projectPlan.risk_register.soil_data_status}</h4>
                      <p className="text-xs text-slate-500 mt-0.5">
                        In accordance with National Building Code (NBC) 2016 and PMRDA development control rules, borehole investigations must confirm safe bearing capacity (SBC) prior to raft or pile foundation casting.
                      </p>
                    </div>
                  </div>
                  <div className="shrink-0 text-right">
                    <span className="px-3 py-1 rounded-full text-xs font-bold bg-amber-100 text-amber-800 border border-amber-300">
                      BOREHOLE SURVEY REQUIRED
                    </span>
                  </div>
                </div>

                {/* Summary Grid: Milestones Preview & Uncertainty Breakdown */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  {/* Milestones Preview */}
                  <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
                    <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center space-x-2">
                      <GitCommit className="w-4 h-4 text-indigo-600" />
                      <span>Key Construction Milestones</span>
                    </h3>
                    <div className="space-y-3">
                      {projectPlan.milestones.slice(0, 5).map((m) => (
                        <div key={m.milestone_id} className="flex items-center justify-between p-2.5 bg-slate-50 rounded-lg border border-slate-100 text-xs">
                          <div className="flex items-center space-x-2.5">
                            <span className="font-mono font-bold text-indigo-600">{m.milestone_id}</span>
                            <span className="font-medium text-slate-800">{m.name}</span>
                          </div>
                          <div className="flex items-center space-x-2">
                            <span className="font-mono text-slate-600 font-semibold">{m.target_date}</span>
                            {m.is_critical && (
                              <span className="px-1.5 py-0.5 rounded text-[10px] font-bold bg-rose-50 text-rose-600 border border-rose-200">
                                CRITICAL
                              </span>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Delay Distribution Quantiles */}
                  <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
                    <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center space-x-2">
                      <Flame className="w-4 h-4 text-rose-600" />
                      <span>Monte Carlo Quantile Confidence</span>
                    </h3>
                    <div className="space-y-3 text-xs">
                      <div className="flex justify-between items-center p-2.5 bg-slate-50 rounded-lg border border-slate-100">
                        <span className="font-medium text-slate-700">P50 (Median Most Probable)</span>
                        <span className="font-mono font-bold text-slate-900">{projectPlan.delay_simulation.p50_completion_date} ({Math.round(projectPlan.delay_simulation.median_duration_days)} days)</span>
                      </div>
                      <div className="flex justify-between items-center p-2.5 bg-indigo-50/70 rounded-lg border border-indigo-200">
                        <span className="font-bold text-indigo-900">P80 (Recommended Investor Commitment)</span>
                        <span className="font-mono font-bold text-indigo-700">{projectPlan.delay_simulation.p80_completion_date} ({projectPlan.delay_simulation.p80_duration_days} days)</span>
                      </div>
                      <div className="flex justify-between items-center p-2.5 bg-slate-50 rounded-lg border border-slate-100">
                        <span className="font-medium text-slate-700">P90 (Worst-case Monsoon Buffer)</span>
                        <span className="font-mono font-bold text-slate-900">{projectPlan.delay_simulation.p90_completion_date} ({projectPlan.delay_simulation.p90_duration_days} days)</span>
                      </div>
                      <p className="text-[11px] text-slate-500 italic mt-2">
                        {projectPlan.delay_simulation.risk_simulation_notes}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* ═══════════════════════════════════════════════════════════════ */}
            {/* 2. 18-STAGE WBS CONSTRUCTION SCHEDULE TABLE */}
            {/* ═══════════════════════════════════════════════════════════════ */}
            {activeTab === "schedule" && (
              <div className="bg-white rounded-xl border border-slate-200 shadow-xs overflow-hidden">
                {/* Search & Filter Bar */}
                <div className="p-4 border-b border-slate-200 bg-slate-50/50 flex flex-wrap items-center justify-between gap-4">
                  <div className="flex items-center space-x-3 flex-1 min-w-[280px]">
                    <div className="relative w-full max-w-sm">
                      <Search className="w-4 h-4 absolute left-3 top-2.5 text-slate-400" />
                      <input
                        type="text"
                        placeholder="Search tasks, IDs, work packages..."
                        value={taskSearch}
                        onChange={(e) => setTaskSearch(e.target.value)}
                        className="w-full pl-9 pr-3 py-1.5 bg-white border border-slate-200 rounded-lg text-xs text-slate-800 focus:outline-hidden focus:ring-2 focus:ring-indigo-500"
                      />
                    </div>
                    <label className="flex items-center space-x-1.5 text-xs text-slate-700 cursor-pointer select-none">
                      <input
                        type="checkbox"
                        checked={criticalOnlyFilter}
                        onChange={(e) => setCriticalOnlyFilter(e.target.checked)}
                        className="w-3.5 h-3.5 rounded text-rose-600 focus:ring-rose-500 border-slate-300"
                      />
                      <span className="font-semibold text-rose-600">Critical Only</span>
                    </label>
                  </div>
                  <div className="text-xs text-slate-500 font-medium">
                    Showing {filteredTasks.length} of {projectPlan.tasks.length} tasks
                  </div>
                </div>

                {/* Table */}
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr className="bg-slate-100/75 border-b border-slate-200 text-slate-600 font-semibold uppercase tracking-wider">
                        <th className="py-3 px-4">Task ID</th>
                        <th className="py-3 px-4">Task Name & Scope</th>
                        <th className="py-3 px-4">Work Package</th>
                        <th className="py-3 px-3 text-right">Dur (Days)</th>
                        <th className="py-3 px-3">Start Date</th>
                        <th className="py-3 px-3">End Date</th>
                        <th className="py-3 px-3 text-right">Total Float</th>
                        <th className="py-3 px-3 text-right">Cost (₹ Cr)</th>
                        <th className="py-3 px-3 text-center">Critical</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {filteredTasks.map((t) => (
                        <tr
                          key={t.task_id}
                          className={cn(
                            "hover:bg-slate-50 transition-colors",
                            t.is_critical && "bg-rose-50/20"
                          )}
                        >
                          <td className="py-3 px-4 font-mono font-bold text-slate-700">
                            {t.task_id}
                          </td>
                          <td className="py-3 px-4">
                            <span className="font-semibold text-slate-900 block">{t.task_name}</span>
                            <span className="text-[11px] text-slate-500 line-clamp-1">{t.description}</span>
                          </td>
                          <td className="py-3 px-4 text-slate-600">{t.work_package}</td>
                          <td className="py-3 px-3 text-right font-mono font-semibold text-slate-800">
                            {t.duration_days}
                          </td>
                          <td className="py-3 px-3 font-mono text-slate-600">{t.start_date}</td>
                          <td className="py-3 px-3 font-mono text-slate-600">{t.end_date}</td>
                          <td className="py-3 px-3 text-right font-mono">
                            <span
                              className={cn(
                                "px-1.5 py-0.5 rounded text-[11px] font-semibold",
                                t.total_float_days === 0
                                  ? "bg-rose-100 text-rose-800 font-bold"
                                  : "text-slate-600"
                              )}
                            >
                              {t.total_float_days}d
                            </span>
                          </td>
                          <td className="py-3 px-3 text-right font-mono font-medium text-slate-800">
                            ₹{t.cost_allocation_crore.toFixed(2)}
                          </td>
                          <td className="py-3 px-3 text-center">
                            {t.is_critical ? (
                              <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-600 text-white shadow-2xs">
                                YES
                              </span>
                            ) : (
                              <span className="text-slate-400 text-[11px]">No</span>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* ═══════════════════════════════════════════════════════════════ */}
            {/* 3. INTERACTIVE GANTT TIMELINE */}
            {/* ═══════════════════════════════════════════════════════════════ */}
            {activeTab === "gantt" && (
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-4">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">Project Gantt Schedule</h3>
                    <p className="text-xs text-slate-500">
                      Visual calendar timeline spanning {projectPlan.total_duration_working_days} working days ({projectPlan.total_duration_calendar_days} calendar days). Critical Path activities highlighted in crimson.
                    </p>
                  </div>
                  <div className="flex items-center space-x-3 text-xs">
                    <span className="flex items-center space-x-1.5">
                      <span className="w-3 h-3 rounded bg-rose-500"></span>
                      <span className="text-slate-700 font-medium">Critical Path</span>
                    </span>
                    <span className="flex items-center space-x-1.5">
                      <span className="w-3 h-3 rounded bg-indigo-400"></span>
                      <span className="text-slate-700 font-medium">Standard Task</span>
                    </span>
                  </div>
                </div>

                {/* Timeline Visualizer */}
                <div className="space-y-2.5 pt-2">
                  {projectPlan.tasks.map((t) => {
                    const totalDays = projectPlan.total_duration_working_days || 1;
                    const leftPct = Math.min(100, (t.early_start_day / totalDays) * 100);
                    const widthPct = Math.max(3, (t.duration_days / totalDays) * 100);

                    return (
                      <div key={t.task_id} className="grid grid-cols-12 items-center gap-2 text-xs">
                        <div className="col-span-3 truncate pr-2" title={t.task_name}>
                          <span className="font-mono font-bold text-slate-500 mr-1.5">{t.task_id}</span>
                          <span className="font-medium text-slate-800">{t.task_name}</span>
                        </div>
                        <div className="col-span-9 bg-slate-100 h-6 rounded-md relative overflow-hidden">
                          <div
                            className={cn(
                              "h-full rounded-md flex items-center px-2 text-[10px] text-white font-medium shadow-xs transition-all",
                              t.is_critical ? "bg-rose-500" : "bg-indigo-500"
                            )}
                            style={{
                              marginLeft: `${leftPct}%`,
                              width: `${widthPct}%`,
                            }}
                          >
                            <span className="truncate">{t.duration_days}d</span>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* ═══════════════════════════════════════════════════════════════ */}
            {/* 4. CRITICAL PATH METHOD (CPM) ANALYSIS */}
            {/* ═══════════════════════════════════════════════════════════════ */}
            {activeTab === "critical-path" && (
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-6">
                <div>
                  <h3 className="text-base font-bold text-slate-900">Critical Path Sequence & DAG Flow</h3>
                  <p className="text-xs text-slate-500">
                    Solved using Kahn's topological sort and forward/backward CPM sweeps. The following {projectPlan.critical_path_task_ids.length} tasks have exactly zero total float ($TF = LS - ES = 0$). Any delay in these tasks directly extends the project completion date.
                  </p>
                </div>

                {/* Critical Path Flow Chain */}
                <div className="flex flex-wrap items-center gap-2 p-4 bg-slate-50 rounded-xl border border-slate-200">
                  {projectPlan.critical_path_task_ids.map((tid, idx) => {
                    const task = projectPlan.tasks.find((t) => t.task_id === tid);
                    return (
                      <React.Fragment key={tid}>
                        <div className="bg-rose-600 text-white px-3 py-2 rounded-lg text-xs font-semibold shadow-xs flex flex-col items-start min-w-[130px]">
                          <span className="font-mono text-[10px] text-rose-200">{tid}</span>
                          <span className="font-bold truncate max-w-[150px]">{task?.task_name || tid}</span>
                          <span className="text-[10px] text-rose-100 mt-0.5">{task?.duration_days} working days</span>
                        </div>
                        {idx < projectPlan.critical_path_task_ids.length - 1 && (
                          <ChevronRight className="w-4 h-4 text-slate-400 shrink-0" />
                        )}
                      </React.Fragment>
                    );
                  })}
                </div>

                {/* Mathematical CPM Principles Box */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
                  <div className="p-4 bg-slate-50 rounded-xl border border-slate-200">
                    <h4 className="font-bold text-slate-900 mb-1">1. Forward Pass (ES & EF)</h4>
                    <p className="text-slate-600">
                      Calculates the earliest date each activity can initiate and finish based on predecessor constraints:
                      <code className="block mt-1 font-mono text-slate-800 font-semibold bg-white p-1 rounded">
                        EF = ES + Duration
                      </code>
                    </p>
                  </div>

                  <div className="p-4 bg-slate-50 rounded-xl border border-slate-200">
                    <h4 className="font-bold text-slate-900 mb-1">2. Backward Pass (LS & LF)</h4>
                    <p className="text-slate-600">
                      Calculates the latest acceptable finish date without jeopardizing the target delivery date:
                      <code className="block mt-1 font-mono text-slate-800 font-semibold bg-white p-1 rounded">
                        LS = LF - Duration
                      </code>
                    </p>
                  </div>

                  <div className="p-4 bg-slate-50 rounded-xl border border-slate-200">
                    <h4 className="font-bold text-slate-900 mb-1">3. Float Equations</h4>
                    <p className="text-slate-600">
                      Total Float (TF = LS - ES) and Free Float (FF = min(ES_succ) - EF).
                      <code className="block mt-1 font-mono text-slate-800 font-semibold bg-white p-1 rounded">
                        Critical: TF == 0
                      </code>
                    </p>
                  </div>
                </div>
              </div>
            )}

            {/* ═══════════════════════════════════════════════════════════════ */}
            {/* 5. MILESTONE CHECKPOINTS TRACKER */}
            {/* ═══════════════════════════════════════════════════════════════ */}
            {activeTab === "milestones" && (
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-4">
                <div>
                  <h3 className="text-base font-bold text-slate-900">Contractual & Technical Milestones</h3>
                  <p className="text-xs text-slate-500">
                    Formal milestone markers aligned with statutory approvals, foundation casting, superstructure topping out, and municipal Part-2 Occupancy Certificate (OC) sanction.
                  </p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 pt-2">
                  {projectPlan.milestones.map((m) => (
                    <div
                      key={m.milestone_id}
                      className={cn(
                        "p-4 rounded-xl border shadow-2xs flex flex-col justify-between space-y-3",
                        m.is_critical ? "border-rose-200 bg-rose-50/30" : "border-slate-200 bg-white"
                      )}
                    >
                      <div className="flex items-start justify-between">
                        <div>
                          <span className="font-mono text-xs font-bold text-indigo-600">{m.milestone_id}</span>
                          <h4 className="text-sm font-bold text-slate-900 mt-0.5">{m.name}</h4>
                        </div>
                        {m.is_critical && (
                          <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-100 text-rose-800">
                            CRITICAL
                          </span>
                        )}
                      </div>

                      <div className="space-y-1 text-xs">
                        <div className="flex justify-between text-slate-600">
                          <span>Target Date:</span>
                          <span className="font-mono font-bold text-slate-900">{m.target_date}</span>
                        </div>
                        <div className="flex justify-between text-slate-600">
                          <span>Linked Task:</span>
                          <span className="font-mono text-slate-700">{m.linked_task_id}</span>
                        </div>
                        <div className="flex justify-between text-slate-600">
                          <span>Status:</span>
                          <span className="font-semibold text-emerald-700 flex items-center gap-1">
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                            {m.status}
                          </span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* ═══════════════════════════════════════════════════════════════ */}
            {/* 6. MANPOWER & EQUIPMENT RESOURCE PLANNING */}
            {/* ═══════════════════════════════════════════════════════════════ */}
            {activeTab === "resources" && (
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-6">
                <div>
                  <h3 className="text-base font-bold text-slate-900">Time-Phased Resource Mobilization</h3>
                  <p className="text-xs text-slate-500">
                    Monthly skilled and unskilled labour headcounts, resident site engineering supervision, and heavy machinery utilization (tower cranes, stationary concrete boom pumps, passenger hoists).
                  </p>
                </div>

                {/* Resource Table */}
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr className="bg-slate-100 border-b border-slate-200 text-slate-600 font-semibold uppercase tracking-wider">
                        <th className="py-2.5 px-4">Period</th>
                        <th className="py-2.5 px-3">Date</th>
                        <th className="py-2.5 px-3 text-right">Skilled</th>
                        <th className="py-2.5 px-3 text-right">Unskilled</th>
                        <th className="py-2.5 px-3 text-right">Engineers</th>
                        <th className="py-2.5 px-3 text-right">Total Workforce</th>
                        <th className="py-2.5 px-4">Plant & Equipment</th>
                        <th className="py-2.5 px-3 text-center">Conflict Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {projectPlan.resource_timeline.map((r) => (
                        <tr key={r.period_index} className="hover:bg-slate-50">
                          <td className="py-2.5 px-4 font-semibold text-slate-800">{r.period_label}</td>
                          <td className="py-2.5 px-3 font-mono text-slate-600">{r.date}</td>
                          <td className="py-2.5 px-3 text-right font-mono">{r.skilled_labour_count}</td>
                          <td className="py-2.5 px-3 text-right font-mono">{r.unskilled_labour_count}</td>
                          <td className="py-2.5 px-3 text-right font-mono">{r.engineers_count}</td>
                          <td className="py-2.5 px-3 text-right font-mono font-bold text-indigo-700">
                            {r.skilled_labour_count + r.unskilled_labour_count + r.engineers_count + r.supervisors_count}
                          </td>
                          <td className="py-2.5 px-4 text-slate-700">
                            {Object.entries(r.equipment_deployed)
                              .map(([k, v]) => `${k.replace("_", " ")}: ${v}`)
                              .join(", ") || "Hand tools only"}
                          </td>
                          <td className="py-2.5 px-3 text-center">
                            {r.has_resource_conflict ? (
                              <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-100 text-rose-800">
                                CONFLICT
                              </span>
                            ) : (
                              <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-50 text-emerald-700">
                                BALANCED
                              </span>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* ═══════════════════════════════════════════════════════════════ */}
            {/* 7. CONSTRUCTION CASH FLOW & S-CURVE */}
            {/* ═══════════════════════════════════════════════════════════════ */}
            {activeTab === "cashflow" && (
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-6">
                <div className="flex flex-wrap items-center justify-between gap-4">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">Capital Expenditure S-Curve & Outflow</h3>
                    <p className="text-xs text-slate-500">
                      Distribution of ₹{projectPlan.cashflow_plan.total_budget_crore.toFixed(2)} Crore construction Capex across project months. Incorporates 10% mobilization advance and 5% contractor retention withholding.
                    </p>
                  </div>
                  <div className="flex items-center space-x-4 text-xs font-semibold">
                    <span className="p-2 bg-indigo-50 text-indigo-700 rounded-lg border border-indigo-200">
                      10% Mobilization Advance: ₹{(projectPlan.cashflow_plan.total_budget_crore * 0.1).toFixed(2)} Cr
                    </span>
                    <span className="p-2 bg-slate-100 text-slate-700 rounded-lg border border-slate-200">
                      5% Retention: ₹{projectPlan.cashflow_plan.retention_total_crore.toFixed(2)} Cr
                    </span>
                  </div>
                </div>

                {/* S-Curve Bars */}
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr className="bg-slate-100 border-b border-slate-200 text-slate-600 font-semibold uppercase tracking-wider">
                        <th className="py-2.5 px-3">Month</th>
                        <th className="py-2.5 px-3">Period</th>
                        <th className="py-2.5 px-3 text-right">Planned Capex (₹ Cr)</th>
                        <th className="py-2.5 px-3 text-right">Cumulative (₹ Cr)</th>
                        <th className="py-2.5 px-4">Cumulative S-Curve</th>
                        <th className="py-2.5 px-3 text-right">Retention (5%)</th>
                        <th className="py-2.5 px-3 text-right">Net Billing</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {projectPlan.cashflow_plan.monthly_flows.map((m) => (
                        <tr key={m.month_index} className="hover:bg-slate-50">
                          <td className="py-2 px-3 font-mono font-bold text-slate-500">Mo {m.month_index}</td>
                          <td className="py-2 px-3 font-mono text-slate-700">{m.year_month}</td>
                          <td className="py-2 px-3 text-right font-mono font-semibold text-slate-800">
                            ₹{m.planned_expenditure_crore.toFixed(2)}
                          </td>
                          <td className="py-2 px-3 text-right font-mono font-bold text-indigo-700">
                            ₹{m.cumulative_expenditure_crore.toFixed(2)}
                          </td>
                          <td className="py-2 px-4 w-1/3">
                            <div className="w-full bg-slate-100 h-3 rounded-full overflow-hidden">
                              <div
                                className="bg-indigo-600 h-full rounded-full transition-all"
                                style={{ width: `${Math.min(100, m.budget_utilization_pct)}%` }}
                              />
                            </div>
                            <span className="text-[10px] text-slate-500 font-mono mt-0.5 block text-right">
                              {m.budget_utilization_pct.toFixed(1)}%
                            </span>
                          </td>
                          <td className="py-2 px-3 text-right font-mono text-slate-500">
                            ₹{m.retention_held_crore.toFixed(2)}
                          </td>
                          <td className="py-2 px-3 text-right font-mono font-semibold text-slate-900">
                            ₹{m.net_payment_milestone_crore.toFixed(2)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* ═══════════════════════════════════════════════════════════════ */}
            {/* 8. MONTE CARLO STOCHASTIC DELAY SIMULATION */}
            {/* ═══════════════════════════════════════════════════════════════ */}
            {activeTab === "simulation" && (
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-6">
                <div className="flex flex-wrap items-center justify-between gap-4">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">Monte Carlo Delay Analysis</h3>
                    <p className="text-xs text-slate-500">
                      Simulates schedule risk across {projectPlan.delay_simulation.simulation_runs} iterations (seed {projectPlan.delay_simulation.random_seed}) modeling weather dampening, approval variance, and material supply bottlenecks.
                    </p>
                  </div>
                  <div className="flex items-center space-x-2">
                    <input
                      type="number"
                      min={100}
                      max={2000}
                      step={100}
                      value={simulationRuns}
                      onChange={(e) => setSimulationRuns(Number(e.target.value))}
                      className="w-24 px-2 py-1.5 bg-slate-50 border border-slate-200 rounded-lg text-xs font-mono"
                    />
                    <button
                      onClick={handleRunSimulation}
                      className="px-3 py-1.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-xs font-semibold cursor-pointer"
                    >
                      Re-run Simulation
                    </button>
                  </div>
                </div>

                {/* Quantile Stats Strip */}
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div className="p-4 bg-slate-50 rounded-xl border border-slate-200">
                    <span className="text-xs font-semibold text-slate-500 uppercase">Deterministic Baseline</span>
                    <span className="text-lg font-bold text-slate-900 block mt-1">
                      {projectPlan.delay_simulation.deterministic_duration_days} days
                    </span>
                    <span className="text-[11px] text-slate-500">{projectPlan.delay_simulation.deterministic_completion_date}</span>
                  </div>

                  <div className="p-4 bg-slate-50 rounded-xl border border-slate-200">
                    <span className="text-xs font-semibold text-slate-500 uppercase">P50 (Median Duration)</span>
                    <span className="text-lg font-bold text-slate-900 block mt-1">
                      {Math.round(projectPlan.delay_simulation.median_duration_days)} days
                    </span>
                    <span className="text-[11px] text-slate-500">{projectPlan.delay_simulation.p50_completion_date}</span>
                  </div>

                  <div className="p-4 bg-indigo-50 rounded-xl border border-indigo-200">
                    <span className="text-xs font-semibold text-indigo-700 uppercase">P80 (Recommended Target)</span>
                    <span className="text-lg font-bold text-indigo-900 block mt-1">
                      {projectPlan.delay_simulation.p80_duration_days} days
                    </span>
                    <span className="text-[11px] text-indigo-700">{projectPlan.delay_simulation.p80_completion_date}</span>
                  </div>

                  <div className="p-4 bg-rose-50 rounded-xl border border-rose-200">
                    <span className="text-xs font-semibold text-rose-700 uppercase">P90 (Worst Case)</span>
                    <span className="text-lg font-bold text-rose-900 block mt-1">
                      {projectPlan.delay_simulation.p90_duration_days} days
                    </span>
                    <span className="text-[11px] text-rose-700">{projectPlan.delay_simulation.p90_completion_date}</span>
                  </div>
                </div>

                {/* Histogram Visualizer */}
                {projectPlan.delay_simulation.histogram_bins && projectPlan.delay_simulation.histogram_bins.length > 0 && (
                  <div className="bg-slate-50 p-5 rounded-xl border border-slate-200">
                    <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-3">
                      Simulated Duration Distribution (Days)
                    </h4>
                    <div className="flex items-end space-x-2 h-36 pt-4">
                      {projectPlan.delay_simulation.histogram_bins.map((bin) => {
                        const maxCount = Math.max(...projectPlan.delay_simulation.histogram_bins!.map((b) => b.count), 1);
                        const heightPct = (bin.count / maxCount) * 100;
                        return (
                          <div key={bin.bin_index} className="flex-1 flex flex-col items-center h-full justify-end group">
                            <span className="text-[9px] font-mono text-slate-400 opacity-0 group-hover:opacity-100 transition-opacity mb-1">
                              {bin.count}
                            </span>
                            <div
                              className="w-full bg-indigo-500 hover:bg-indigo-600 rounded-t transition-all"
                              style={{ height: `${heightPct}%` }}
                            />
                            <span className="text-[9px] font-mono text-slate-500 mt-1 truncate">
                              {bin.range_start}d
                            </span>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}

                {/* Top Uncertainty Drivers */}
                <div>
                  <h4 className="text-xs font-bold text-slate-800 uppercase tracking-wider mb-2">
                    Top Critical Uncertainty Contributors
                  </h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {projectPlan.delay_simulation.top_uncertainty_contributors.map((c) => (
                      <div key={c.task_id} className="p-3 bg-slate-50 rounded-lg border border-slate-200 flex justify-between items-center text-xs">
                        <div>
                          <span className="font-mono font-bold text-slate-500 mr-1.5">{c.task_id}</span>
                          <span className="font-semibold text-slate-900">{c.task_name}</span>
                        </div>
                        <div className="text-right">
                          <span className="font-mono font-bold text-rose-600 block">+{c.average_simulated_delay_days}d avg delay</span>
                          <span className="text-[10px] text-slate-400">Sensitivity: {c.delay_sensitivity_index}x</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* ═══════════════════════════════════════════════════════════════ */}
            {/* 9. ENGINEERING RISK REGISTER */}
            {/* ═══════════════════════════════════════════════════════════════ */}
            {activeTab === "risks" && (
              <div className="bg-white rounded-xl border border-slate-200 shadow-xs overflow-hidden">
                <div className="p-5 border-b border-slate-200 bg-slate-50/50 flex flex-wrap items-center justify-between gap-4">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">Consolidated Engineering Risk Register</h3>
                    <p className="text-xs text-slate-500">
                      Evaluates 6 dimensions: Site/Geotechnical, Environmental, Structural, Infrastructure, Regulatory, and Financial.
                    </p>
                  </div>
                  <div className="flex items-center space-x-2">
                    <select
                      value={riskCategoryFilter}
                      onChange={(e) => setRiskCategoryFilter(e.target.value)}
                      className="px-2.5 py-1.5 bg-white border border-slate-200 rounded-lg text-xs font-medium text-slate-800"
                    >
                      <option value="ALL">All Risk Categories</option>
                      <option value="Site">Site & Geotechnical</option>
                      <option value="Environmental">Environmental</option>
                      <option value="Structural">Structural</option>
                      <option value="Infrastructure">Infrastructure</option>
                      <option value="Regulatory">Regulatory</option>
                      <option value="Financial">Financial</option>
                    </select>

                    <select
                      value={selectedRiskTier}
                      onChange={(e) => setSelectedRiskTier(e.target.value)}
                      className="px-2.5 py-1.5 bg-white border border-slate-200 rounded-lg text-xs font-medium text-slate-800"
                    >
                      <option value="ALL">All Tiers</option>
                      <option value="CRITICAL">Critical</option>
                      <option value="HIGH">High</option>
                      <option value="MODERATE">Moderate</option>
                      <option value="LOW">Low</option>
                    </select>
                  </div>
                </div>

                {/* Geotechnical Borehole Status Banner */}
                <div className={`mx-5 mt-4 p-3.5 rounded-xl border flex items-start gap-3 ${
                  soilBoreholeSurveyAvailable
                    ? "bg-emerald-50 border-emerald-200 text-emerald-900"
                    : "bg-amber-50 border-amber-200 text-amber-900"
                }`}>
                  <ShieldCheck className={`h-5 w-5 shrink-0 mt-0.5 ${soilBoreholeSurveyAvailable ? "text-emerald-600" : "text-amber-600"}`} />
                  <div className="text-xs">
                    <span className="font-bold block">
                      {soilBoreholeSurveyAvailable
                        ? "Geotechnical Borehole Investigation: Verified On-Site Survey"
                        : "Geotechnical Borehole Investigation: Empirical Soil Baseline (Survey Pending)"}
                    </span>
                    <p className="mt-0.5 opacity-90 leading-relaxed">
                      {soilBoreholeSurveyAvailable
                        ? "Site-specific standard penetration test (SPT) N-values and sub-surface stratigraphy incorporated into foundation matrices per NBC 2016 Part 6. Empirical foundation contingency buffer removed."
                        : "Empirical N-value baseline applied. Foundation settlement and bearing capacity are model estimates. Physical geotechnical borehole exploration (minimum 3 boreholes to refusal) is mandatory prior to structural freezing under Maharashtra UDCPR 2020."}
                    </p>
                  </div>
                </div>

                {/* Risk Items Table */}
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr className="bg-slate-100 border-b border-slate-200 text-slate-600 font-semibold uppercase tracking-wider">
                        <th className="py-3 px-4">Risk ID</th>
                        <th className="py-3 px-3">Category</th>
                        <th className="py-3 px-4">Risk Title & Description</th>
                        <th className="py-3 px-2 text-center">L (1-5)</th>
                        <th className="py-3 px-2 text-center">I (1-5)</th>
                        <th className="py-3 px-3 text-center">Score</th>
                        <th className="py-3 px-3">Severity</th>
                        <th className="py-3 px-4">Recommended Mitigation</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {filteredRisks.map((r) => (
                        <tr key={r.risk_id} className="hover:bg-slate-50">
                          <td className="py-3 px-4 font-mono font-bold text-slate-700">{r.risk_id}</td>
                          <td className="py-3 px-3 text-slate-600 font-medium">{r.category}</td>
                          <td className="py-3 px-4">
                            <span className="font-bold text-slate-900 block">{r.title}</span>
                            <span className="text-[11px] text-slate-500 line-clamp-2">{r.description}</span>
                          </td>
                          <td className="py-3 px-2 text-center font-mono">{r.likelihood}</td>
                          <td className="py-3 px-2 text-center font-mono">{r.impact}</td>
                          <td className="py-3 px-3 text-center font-mono font-bold text-slate-900">
                            {r.severity_score}/25
                          </td>
                          <td className="py-3 px-3">
                            <span
                              className={cn(
                                "px-2 py-0.5 rounded text-[10px] font-bold",
                                r.severity_tier === "CRITICAL"
                                  ? "bg-rose-100 text-rose-800"
                                  : r.severity_tier === "HIGH"
                                  ? "bg-orange-100 text-orange-800"
                                  : r.severity_tier === "MODERATE"
                                  ? "bg-amber-100 text-amber-800"
                                  : "bg-emerald-100 text-emerald-800"
                              )}
                            >
                              {r.severity_tier}
                            </span>
                          </td>
                          <td className="py-3 px-4 text-slate-700 font-medium text-[11px]">
                            {r.mitigation_recommendation}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* ═══════════════════════════════════════════════════════════════ */}
            {/* 10. 5x5 RISK MATRIX GRID */}
            {/* ═══════════════════════════════════════════════════════════════ */}
            {activeTab === "matrix" && (
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-6">
                <div>
                  <h3 className="text-base font-bold text-slate-900">5x5 Likelihood vs Impact Matrix</h3>
                  <p className="text-xs text-slate-500">
                    Heatmap distribution of project risks across Likelihood ($1-5$) and Impact ($1-5$).
                  </p>
                </div>

                {/* 5x5 Grid */}
                <div className="max-w-xl mx-auto p-4 bg-slate-50 rounded-xl border border-slate-200">
                  <div className="grid grid-cols-6 gap-2 text-center text-xs">
                    {/* Header Row */}
                    <div className="font-bold text-slate-400 p-2">L \ I</div>
                    <div className="font-bold text-slate-600 p-2">1 (Negl)</div>
                    <div className="font-bold text-slate-600 p-2">2 (Minor)</div>
                    <div className="font-bold text-slate-600 p-2">3 (Mod)</div>
                    <div className="font-bold text-slate-600 p-2">4 (Major)</div>
                    <div className="font-bold text-slate-600 p-2">5 (Cat)</div>

                    {/* Rows 5 down to 1 */}
                    {[5, 4, 3, 2, 1].map((l) => (
                      <React.Fragment key={l}>
                        <div className="font-bold text-slate-700 self-center">{l}</div>
                        {[1, 2, 3, 4, 5].map((i) => {
                          const score = l * i;
                          const count = projectPlan.risk_register.risks.filter(
                            (r) => r.likelihood === l && r.impact === i
                          ).length;

                          let bgColor = "bg-emerald-100 text-emerald-800";
                          if (score >= 15) bgColor = "bg-rose-500 text-white font-bold";
                          else if (score >= 10) bgColor = "bg-orange-400 text-white font-semibold";
                          else if (score >= 5) bgColor = "bg-amber-200 text-amber-900";

                          return (
                            <div
                              key={i}
                              className={cn(
                                "h-14 rounded-lg flex flex-col items-center justify-center transition-all p-1 shadow-2xs",
                                bgColor
                              )}
                            >
                              <span className="text-[10px] opacity-75">{score}</span>
                              <span className="text-sm font-bold">{count > 0 ? `${count} risks` : "—"}</span>
                            </div>
                          );
                        })}
                      </React.Fragment>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* ═══════════════════════════════════════════════════════════════ */}
            {/* 11. MULTI-SCENARIO COMPARATOR */}
            {/* ═══════════════════════════════════════════════════════════════ */}
            {activeTab === "comparison" && (
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-6">
                <div>
                  <h3 className="text-base font-bold text-slate-900">Multi-Scenario Engineering Trade-Off Analysis</h3>
                  <p className="text-xs text-slate-500">
                    Comparative execution evaluation across duration, Critical Path velocity, peak workforce mobilization, and composite engineering risk index.
                  </p>
                </div>

                {comparisonData?.comparison_matrix ? (
                  <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse text-xs">
                      <thead>
                        <tr className="bg-slate-100 border-b border-slate-200 text-slate-600 font-semibold uppercase tracking-wider">
                          <th className="py-3 px-4">Scenario</th>
                          <th className="py-3 px-3 text-right">Duration (Days)</th>
                          <th className="py-3 px-3 text-right">Calendar Span</th>
                          <th className="py-3 px-3 text-right">Capex (₹ Cr)</th>
                          <th className="py-3 px-3 text-right">Peak Workforce</th>
                          <th className="py-3 px-3 text-center">Risk Index</th>
                          <th className="py-3 px-3 text-center">Composite Score</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {comparisonData.comparison_matrix.map((row: any) => (
                          <tr key={row.scenario_id} className="hover:bg-slate-50">
                            <td className="py-3 px-4 font-bold text-slate-900">{row.scenario_name || row.scenario_id}</td>
                            <td className="py-3 px-3 text-right font-mono font-semibold">{row.duration_working_days}d</td>
                            <td className="py-3 px-3 text-right font-mono text-slate-500">{row.duration_calendar_days}d</td>
                            <td className="py-3 px-3 text-right font-mono font-bold text-slate-900">₹{row.total_capex_crore} Cr</td>
                            <td className="py-3 px-3 text-right font-mono text-indigo-700">{row.peak_workforce}</td>
                            <td className="py-3 px-3 text-center">
                              <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-100 text-amber-800">
                                {row.overall_risk_index}
                              </span>
                            </td>
                            <td className="py-3 px-3 text-center font-mono font-bold text-indigo-600">
                              {row.composite_execution_score}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div className="p-8 text-center text-slate-500 text-xs">
                    Generate at least 2 scenarios on this parcel to unlock automated comparative ranking.
                  </div>
                )}
              </div>
            )}

            {/* ═══════════════════════════════════════════════════════════════ */}
            {/* 12. EXECUTIVE PLANNING DOSSIER */}
            {/* ═══════════════════════════════════════════════════════════════ */}
            {activeTab === "dossier" && (
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-4">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">Executive Planning Dossier</h3>
                    <p className="text-xs text-slate-500">
                      Standardized Markdown dossier ready for municipal filings, contractor tenders, or investment committee briefing.
                    </p>
                  </div>
                  <div className="flex items-center space-x-2">
                    <button
                      onClick={copyToClipboard}
                      disabled={!reportMarkdown}
                      className="px-3 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-800 rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition-all cursor-pointer"
                    >
                      {copiedReport ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
                      <span>{copiedReport ? "Copied!" : "Copy Markdown"}</span>
                    </button>
                    <button
                      onClick={handleGenerateReport}
                      disabled={reportLoading}
                      className="px-3 py-1.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-xs font-semibold flex items-center space-x-1.5 cursor-pointer"
                    >
                      <RefreshCw className={cn("w-3.5 h-3.5", reportLoading && "animate-spin")} />
                      <span>Regenerate</span>
                    </button>
                  </div>
                </div>

                {reportLoading ? (
                  <div className="p-12 text-center text-slate-400 text-xs">
                    <RefreshCw className="w-6 h-6 animate-spin mx-auto mb-2 text-indigo-600" />
                    Generating comprehensive project planning dossier...
                  </div>
                ) : (
                  <pre className="p-4 bg-slate-50 rounded-xl border border-slate-200 text-xs font-mono text-slate-800 whitespace-pre-wrap overflow-x-auto max-h-[600px]">
                    {reportMarkdown || "Click Regenerate to compile the Markdown dossier."}
                  </pre>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
