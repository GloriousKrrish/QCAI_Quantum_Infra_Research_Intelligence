import { useState, useEffect, useCallback } from "react";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BarChart3,
  Binary,
  Box,
  CheckCircle2,
  Clock,
  Cpu,
  Database,
  Download,
  Eye,
  FileText,
  Gauge,
  HelpCircle,
  Info,
  Layers,
  ListOrdered,
  Maximize2,
  Play,
  RotateCcw,
  Scale,
  ShieldAlert,
  ShieldCheck,
  Sliders,
  Sparkles,
  Target,
  TrendingDown,
  TrendingUp,
  Zap,
} from "lucide-react";
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
  Legend,
  AreaChart,
  Area,
} from "recharts";
import { cn } from "../../lib/utils";
import {
  getOptimizationResearchHealth,
  runOptimizationResearchComprehensive,
  runOptimizationScalingStudy,
  runQAOADepthStudy,
  runShotAnalysisStudy,
  runPenaltyAnalysisStudy,
  runSolverComparisonStudy,
  runSolutionDistributionStudy,
  runOptimizationNoiseStudy,
  runOptimizationResourceProfiling,
  fetchOptimizationExperiments,
  fetchOptimizationReport,
  type OptimizationResearchHealth,
  type ScalingStudyResponse,
  type QAOADepthStudyResponse,
  type ShotAnalysisResponse,
  type PenaltyAnalysisResponse,
  type SolverComparisonResponse,
  type SolutionDistributionResponse,
  type OptimizationNoiseResponse,
  type OptimizationResourceResponse,
  type OptimizationResearchReport,
  type OptimizationExperimentSummary,
} from "../../lib/api";

type ActiveTab =
  | "builder"
  | "qaoa"
  | "comparison"
  | "sampling"
  | "penalties"
  | "noise"
  | "scalability"
  | "reports";

export function QuantumOptimizationResearchLab() {
  const [activeTab, setActiveTab] = useState<ActiveTab>("builder");
  const [health, setHealth] = useState<OptimizationResearchHealth | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Common configuration state
  const [problemType, setProblemType] = useState<string>("portfolio");
  const [nVariables, setNVariables] = useState<number>(6);
  const [qaoaDepth, setQaoaDepth] = useState<number>(1);
  const [shotCount, setShotCount] = useState<number>(1024);
  const [selectedSolvers, setSelectedSolvers] = useState<string[]>([
    "exact_brute_force",
    "highs_milp",
    "greedy",
    "simulated_annealing",
    "qaoa",
  ]);

  // Workspace Results State
  const [currentReport, setCurrentReport] = useState<OptimizationResearchReport | null>(null);
  const [qaoaDepthResult, setQaoaDepthResult] = useState<QAOADepthStudyResponse | null>(null);
  const [solverComparisonResult, setSolverComparisonResult] = useState<SolverComparisonResponse | null>(null);
  const [shotResult, setShotResult] = useState<ShotAnalysisResponse | null>(null);
  const [penaltyResult, setPenaltyResult] = useState<PenaltyAnalysisResponse | null>(null);
  const [distributionResult, setDistributionResult] = useState<SolutionDistributionResponse | null>(null);
  const [noiseResult, setNoiseResult] = useState<OptimizationNoiseResponse | null>(null);
  const [scalingResult, setScalingResult] = useState<ScalingStudyResponse | null>(null);
  const [resourceResult, setResourceResult] = useState<OptimizationResourceResponse | null>(null);
  const [experiments, setExperiments] = useState<OptimizationExperimentSummary[]>([]);

  // Load health & experiments on mount
  useEffect(() => {
    getOptimizationResearchHealth()
      .then(setHealth)
      .catch((err) => setError(`Failed to fetch optimization research health: ${err.message}`));

    loadExperimentList();
  }, []);

  const loadExperimentList = () => {
    fetchOptimizationExperiments(30)
      .then(setExperiments)
      .catch(() => {});
  };

  const handleSolverToggle = (solver: string) => {
    if (selectedSolvers.includes(solver)) {
      if (selectedSolvers.length > 1) {
        setSelectedSolvers(selectedSolvers.filter((s) => s !== solver));
      }
    } else {
      setSelectedSolvers([...selectedSolvers, solver]);
    }
  };

  // 1. Comprehensive Audit Run
  const handleRunComprehensive = async () => {
    setLoading(true);
    setError(null);
    try {
      const rep = await runOptimizationResearchComprehensive({
        problem_type: problemType,
        n_variables: nVariables,
        qaoa_depth: qaoaDepth,
        shots: shotCount,
        solvers: selectedSolvers,
      });
      setCurrentReport(rep);
      setActiveTab("reports");
      loadExperimentList();
    } catch (err: any) {
      setError(err?.response?.data?.detail || err.message || "Execution error");
    } finally {
      setLoading(false);
    }
  };

  // 2. QAOA Depth Run
  const handleRunDepthStudy = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await runQAOADepthStudy({
        problem_type: problemType,
        n_variables: nVariables,
        depth_range: [1, 2, 3],
        strategies: ["linear_ramp", "random", "fourier"],
        shots: shotCount,
      });
      setQaoaDepthResult(res);
    } catch (err: any) {
      setError(err?.response?.data?.detail || err.message || "Depth study failed");
    } finally {
      setLoading(false);
    }
  };

  // 3. Solver Comparison Run
  const handleRunComparison = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await runSolverComparisonStudy({
        problem_type: problemType,
        n_variables: nVariables,
        solvers: selectedSolvers,
        qaoa_depth: qaoaDepth,
        shots: shotCount,
      });
      setSolverComparisonResult(res);
    } catch (err: any) {
      setError(err?.response?.data?.detail || err.message || "Comparison failed");
    } finally {
      setLoading(false);
    }
  };

  // 4. Sampling / Shot Study Run
  const handleRunSampling = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await runShotAnalysisStudy({
        problem_type: problemType,
        n_variables: nVariables,
        depth_p: qaoaDepth,
        shot_counts: [128, 256, 512, 1024, 2048, 4096],
      });
      setShotResult(res);
    } catch (err: any) {
      setError(err?.response?.data?.detail || err.message || "Sampling study failed");
    } finally {
      setLoading(false);
    }
  };

  // 5. Solution Distribution Run
  const handleRunDistribution = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await runSolutionDistributionStudy({
        problem_type: problemType,
        n_variables: nVariables,
        qaoa_depth: qaoaDepth,
        shots: shotCount,
        top_k: 12,
      });
      setDistributionResult(res);
    } catch (err: any) {
      setError(err?.response?.data?.detail || err.message || "Distribution profiling failed");
    } finally {
      setLoading(false);
    }
  };

  // 6. Penalty Sweep Run
  const handleRunPenaltySweep = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await runPenaltyAnalysisStudy({
        problem_type: problemType,
        n_variables: nVariables,
        penalty_factors: [0.5, 1.0, 2.0, 5.0, 10.0, 20.0],
        solver: "qaoa",
        qaoa_depth: qaoaDepth,
        shots: shotCount,
      });
      setPenaltyResult(res);
    } catch (err: any) {
      setError(err?.response?.data?.detail || err.message || "Penalty sweep failed");
    } finally {
      setLoading(false);
    }
  };

  // 7. Noise Robustness Run
  const handleRunNoiseStudy = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await runOptimizationNoiseStudy({
        problem_type: problemType,
        n_variables: nVariables,
        qaoa_depth: qaoaDepth,
        noise_types: ["depolarizing", "bit_flip", "readout_error"],
        noise_strengths: [0.0, 0.01, 0.03, 0.05],
        shots: shotCount,
      });
      setNoiseResult(res);
    } catch (err: any) {
      setError(err?.response?.data?.detail || err.message || "Noise analysis failed");
    } finally {
      setLoading(false);
    }
  };

  // 8. Problem Scaling Run
  const handleRunScaling = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await runOptimizationScalingStudy({
        problem_type: problemType,
        variable_counts: [4, 6, 8, 10],
        solvers: ["exact_brute_force", "highs_milp", "qaoa"],
        qaoa_depth: qaoaDepth,
        shots: shotCount,
      });
      setScalingResult(res);

      const resProf = await runOptimizationResourceProfiling({
        variable_counts: [4, 6, 8, 10, 12, 14],
        depth_range: [1, 2, 3],
      });
      setResourceResult(resProf);
    } catch (err: any) {
      setError(err?.response?.data?.detail || err.message || "Scaling study failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* ── Header Banner ─────────────────────────────────────────────────── */}
      <div className="rounded-xl border border-border/60 bg-gradient-to-r from-card/80 via-card to-card/90 p-6 shadow-sm backdrop-blur-sm">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="inline-flex items-center gap-1.5 rounded-full border border-primary/20 bg-primary/10 px-2.5 py-0.5 text-xs font-semibold text-primary">
                <Sparkles className="h-3 w-3" />
                Phase 05.7 Scientific Research
              </span>
              <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-2.5 py-0.5 text-xs font-semibold text-emerald-600 dark:text-emerald-400">
                <CheckCircle2 className="h-3 w-3" />
                {health?.status || "OPERATIONAL"}
              </span>
            </div>
            <h1 className="mt-2 text-2xl font-bold tracking-tight text-foreground">
              Quantum Optimization Scientific Research & Benchmarking
            </h1>
            <p className="mt-1 text-sm text-muted-foreground">
              Independent empirical audits of QAOA depth, finite-shot sampling, penalty dynamics, and classical baselines under local Qiskit Aer CPU simulation.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={() => setActiveTab("builder")}
              className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground shadow transition hover:bg-primary/90"
            >
              <Play className="h-4 w-4" />
              New Experiment
            </button>
            <button
              onClick={() => setActiveTab("reports")}
              className="inline-flex items-center gap-2 rounded-lg border border-border bg-card px-4 py-2 text-sm font-medium text-foreground transition hover:bg-muted"
            >
              <FileText className="h-4 w-4" />
              Audit Reports
            </button>
          </div>
        </div>

        {/* Local CPU Simulation Disclosure Bar */}
        <div className="mt-4 flex items-start gap-2.5 rounded-lg border border-amber-500/30 bg-amber-500/5 p-3 text-xs text-amber-900 dark:text-amber-200">
          <Info className="h-4 w-4 shrink-0 text-amber-600 dark:text-amber-400" />
          <div>
            <span className="font-semibold">Rigorous Scientific Standard:</span> All quantum optimization experiments run via classical CPU statevector simulation (Qiskit Aer {health?.qiskit_aer_version || "0.18.2"}). No quantum supremacy or advantage is claimed. Classical MILP baselines (SciPy HiGHS) are evaluated under identical QUBO formulations and objective offsets.
          </div>
        </div>
      </div>

      {/* ── Error Banner ─────────────────────────────────────────────────── */}
      {error && (
        <div className="flex items-center justify-between rounded-lg border border-destructive/40 bg-destructive/10 p-4 text-sm text-destructive">
          <div className="flex items-center gap-2">
            <AlertTriangle className="h-5 w-5" />
            <span>{error}</span>
          </div>
          <button
            onClick={() => setError(null)}
            className="rounded p-1 hover:bg-destructive/20 text-xs font-semibold"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* ── Navigation Tabs ───────────────────────────────────────────────── */}
      <div className="border-b border-border/80">
        <nav className="-mb-px flex space-x-2 overflow-x-auto pb-1">
          {[
            { id: "builder", label: "Experiment Builder", icon: Sliders },
            { id: "qaoa", label: "QAOA Research", icon: Layers },
            { id: "comparison", label: "Solver Comparison", icon: Scale },
            { id: "sampling", label: "Sampling Research", icon: Activity },
            { id: "penalties", label: "Constraint Studio", icon: Target },
            { id: "noise", label: "Noise Research", icon: ShieldAlert },
            { id: "scalability", label: "Scalability", icon: TrendingUp },
            { id: "reports", label: "Audit Reports", icon: FileText },
          ].map((tab) => {
            const Icon = tab.icon;
            const active = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as ActiveTab)}
                className={cn(
                  "flex items-center gap-2 whitespace-nowrap border-b-2 px-3.5 py-2.5 text-xs font-medium transition",
                  active
                    ? "border-primary text-primary font-semibold"
                    : "border-transparent text-muted-foreground hover:border-border hover:text-foreground"
                )}
              >
                <Icon className={cn("h-4 w-4", active ? "text-primary" : "text-muted-foreground")} />
                {tab.label}
              </button>
            );
          })}
        </nav>
      </div>

      {/* ── Tab 1: Experiment Builder ─────────────────────────────────────── */}
      {activeTab === "builder" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-6">
            <div className="rounded-xl border border-border bg-card p-6 shadow-sm">
              <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
                <Sliders className="h-4 w-4 text-primary" />
                Problem Instance Configuration
              </h2>
              <p className="mt-1 text-xs text-muted-foreground">
                Select problem domain and control combinatorial dimensions with reproducible pseudo-random seeds.
              </p>

              <div className="mt-5 grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="text-xs font-semibold text-foreground">Problem Type</label>
                  <select
                    value={problemType}
                    onChange={(e) => setProblemType(e.target.value)}
                    className="mt-1.5 w-full rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground focus:outline-none focus:ring-2 focus:ring-primary"
                  >
                    <option value="portfolio">Real Estate Parcel Portfolio (ROI vs Risk)</option>
                    <option value="knapsack">0/1 Infrastructure Knapsack (Capacity)</option>
                    <option value="facility_location">Spatial Facility Location (P-Median)</option>
                    <option value="resource_allocation">Construction Equipment Allocation</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-foreground">
                    Decision Variables / Assets (N = {nVariables})
                  </label>
                  <input
                    type="range"
                    min="4"
                    max="14"
                    value={nVariables}
                    onChange={(e) => setNVariables(parseInt(e.target.value))}
                    className="mt-3 w-full cursor-pointer accent-primary"
                  />
                  <div className="flex justify-between text-[10px] text-muted-foreground">
                    <span>N=4 (16 states)</span>
                    <span>N=8 (256)</span>
                    <span>N=14 (16,384)</span>
                  </div>
                </div>

                <div>
                  <label className="text-xs font-semibold text-foreground">
                    QAOA Circuit Depth (p = {qaoaDepth})
                  </label>
                  <input
                    type="range"
                    min="1"
                    max="5"
                    value={qaoaDepth}
                    onChange={(e) => setQaoaDepth(parseInt(e.target.value))}
                    className="mt-3 w-full cursor-pointer accent-primary"
                  />
                  <div className="flex justify-between text-[10px] text-muted-foreground">
                    <span>p=1 (shallow)</span>
                    <span>p=3</span>
                    <span>p=5 (deep)</span>
                  </div>
                </div>

                <div>
                  <label className="text-xs font-semibold text-foreground">Finite Shot Budget</label>
                  <select
                    value={shotCount}
                    onChange={(e) => setShotCount(parseInt(e.target.value))}
                    className="mt-1.5 w-full rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground focus:outline-none focus:ring-2 focus:ring-primary"
                  >
                    <option value={256}>256 Shots (Low sampling budget)</option>
                    <option value={512}>512 Shots</option>
                    <option value={1024}>1024 Shots (Standard benchmark)</option>
                    <option value={2048}>2048 Shots (High precision)</option>
                    <option value={4096}>4096 Shots (Exhaustive sampling)</option>
                  </select>
                </div>
              </div>

              <div className="mt-6 border-t border-border/60 pt-5">
                <label className="text-xs font-semibold text-foreground">Solvers for Comparative Audit</label>
                <div className="mt-2 grid grid-cols-2 sm:grid-cols-3 gap-2.5">
                  {[
                    { id: "exact_brute_force", label: "Exact Brute Force", tag: "Ground Truth" },
                    { id: "highs_milp", label: "SciPy HiGHS MILP", tag: "McCormick Linear" },
                    { id: "greedy", label: "Greedy Descent", tag: "Local Search" },
                    { id: "simulated_annealing", label: "Simulated Annealing", tag: "Metropolis" },
                    { id: "qaoa", label: "QAOA (Aer CPU)", tag: "Quantum Variational" },
                  ].map((s) => {
                    const selected = selectedSolvers.includes(s.id);
                    return (
                      <button
                        key={s.id}
                        type="button"
                        onClick={() => handleSolverToggle(s.id)}
                        className={cn(
                          "flex flex-col items-start rounded-lg border p-3 text-left transition",
                          selected
                            ? "border-primary/60 bg-primary/5 text-foreground ring-1 ring-primary/40"
                            : "border-border/80 bg-background/50 text-muted-foreground hover:bg-muted/40"
                        )}
                      >
                        <div className="flex items-center justify-between w-full">
                          <span className="text-xs font-semibold">{s.label}</span>
                          <span className="text-[10px] text-muted-foreground">{s.tag}</span>
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="mt-6 flex flex-wrap gap-3">
                <button
                  onClick={handleRunComprehensive}
                  disabled={loading}
                  className="inline-flex items-center gap-2 rounded-lg bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground shadow hover:bg-primary/90 disabled:opacity-50"
                >
                  {loading ? <Activity className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
                  Execute Optimization Research Audit
                </button>
                <button
                  onClick={() => {
                    setProblemType("portfolio");
                    setNVariables(6);
                    setQaoaDepth(1);
                    setShotCount(1024);
                  }}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-border px-4 py-2.5 text-xs font-medium text-muted-foreground hover:text-foreground hover:bg-muted"
                >
                  <RotateCcw className="h-3.5 w-3.5" />
                  Reset Defaults
                </button>
              </div>
            </div>

            {/* Quick Action Cards */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
                <div className="flex items-center gap-2 text-primary font-semibold text-sm">
                  <Layers className="h-4 w-4" />
                  QAOA Depth Analysis
                </div>
                <p className="mt-1 text-xs text-muted-foreground">
                  Test depth scaling across p=1 to 3 with linear ramp, random, and Fourier initializations.
                </p>
                <button
                  onClick={() => {
                    setActiveTab("qaoa");
                    handleRunDepthStudy();
                  }}
                  className="mt-3 text-xs font-semibold text-primary hover:underline flex items-center gap-1"
                >
                  Launch Depth Study <ArrowRight className="h-3 w-3" />
                </button>
              </div>

              <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
                <div className="flex items-center gap-2 text-primary font-semibold text-sm">
                  <Scale className="h-4 w-4" />
                  Multi-Solver Benchmark
                </div>
                <p className="mt-1 text-xs text-muted-foreground">
                  Execute head-to-head evaluation against exact HiGHS MILP and classical heuristics.
                </p>
                <button
                  onClick={() => {
                    setActiveTab("comparison");
                    handleRunComparison();
                  }}
                  className="mt-3 text-xs font-semibold text-primary hover:underline flex items-center gap-1"
                >
                  Launch Comparison <ArrowRight className="h-3 w-3" />
                </button>
              </div>
            </div>
          </div>

          {/* Right Sidebar: Active Problem Specs & Recent Experiments */}
          <div className="space-y-6">
            <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
              <h3 className="text-sm font-semibold text-foreground flex items-center gap-2">
                <Info className="h-4 w-4 text-primary" />
                Mathematical Specifications
              </h3>
              <dl className="mt-3 divide-y divide-border text-xs">
                <div className="flex justify-between py-2">
                  <dt className="text-muted-foreground">Formulation</dt>
                  <dd className="font-semibold text-foreground uppercase">{problemType}</dd>
                </div>
                <div className="flex justify-between py-2">
                  <dt className="text-muted-foreground">Variables (N)</dt>
                  <dd className="font-semibold text-foreground">{nVariables}</dd>
                </div>
                <div className="flex justify-between py-2">
                  <dt className="text-muted-foreground">Hilbert Space Dimension</dt>
                  <dd className="font-semibold text-foreground">{Math.pow(2, nVariables).toLocaleString()} States</dd>
                </div>
                <div className="flex justify-between py-2">
                  <dt className="text-muted-foreground">Statevector Memory</dt>
                  <dd className="font-semibold text-foreground">
                    {((Math.pow(2, nVariables) * 16) / 1024).toFixed(1)} KB
                  </dd>
                </div>
                <div className="flex justify-between py-2">
                  <dt className="text-muted-foreground">Variational Angles (2p)</dt>
                  <dd className="font-semibold text-foreground">{2 * qaoaDepth} Parameters</dd>
                </div>
                <div className="flex justify-between py-2">
                  <dt className="text-muted-foreground">Simulation Engine</dt>
                  <dd className="font-semibold text-emerald-600 dark:text-emerald-400">Qiskit Aer (CPU)</dd>
                </div>
              </dl>
            </div>

            <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
              <h3 className="text-sm font-semibold text-foreground flex items-center gap-2">
                <Database className="h-4 w-4 text-primary" />
                Recent Audit Ledger ({experiments.length})
              </h3>
              <div className="mt-3 space-y-2 max-h-60 overflow-y-auto">
                {experiments.length === 0 ? (
                  <p className="text-xs text-muted-foreground">No experiments registered yet.</p>
                ) : (
                  experiments.slice(0, 5).map((exp) => (
                    <div
                      key={exp.experiment_id}
                      onClick={() => {
                        fetchOptimizationReport(exp.experiment_id)
                          .then((rep) => {
                            setCurrentReport(rep);
                            setActiveTab("reports");
                          })
                          .catch(() => {});
                      }}
                      className="cursor-pointer rounded-lg border border-border/70 p-2.5 text-xs transition hover:border-primary/40 hover:bg-muted/30"
                    >
                      <div className="flex items-center justify-between font-semibold">
                        <span className="capitalize">{exp.problem_type}</span>
                        <span className="text-[10px] text-muted-foreground">N={exp.n_variables}</span>
                      </div>
                      <div className="mt-1 flex items-center justify-between text-[11px] text-muted-foreground">
                        <span>Best: {exp.best_solver}</span>
                        <span className="font-mono text-emerald-600 dark:text-emerald-400">
                          {exp.best_objective.toFixed(2)}
                        </span>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ── Tab 2: QAOA Depth Research ────────────────────────────────────── */}
      {activeTab === "qaoa" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 rounded-xl border border-border bg-card p-5 shadow-sm">
            <div>
              <h2 className="text-base font-semibold text-foreground">QAOA Circuit Depth & Parameter Scaling</h2>
              <p className="text-xs text-muted-foreground">
                Evaluates empirical approximation ratio α ∈ [0, 1] across depth p ∈ [1..3] and initialization schedules.
              </p>
            </div>
            <button
              onClick={handleRunDepthStudy}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground shadow hover:bg-primary/90 disabled:opacity-50"
            >
              {loading ? <Activity className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
              Execute Depth Study
            </button>
          </div>

          {qaoaDepthResult && (
            <div className="space-y-6">
              {/* Summary Stats */}
              <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Optimal Depth Recommendation</div>
                  <div className="mt-1 text-2xl font-bold text-primary">
                    p = {qaoaDepthResult.optimal_depth_recommendation}
                  </div>
                  <div className="mt-1 text-[11px] text-muted-foreground">Highest approximation ratio</div>
                </div>
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Evaluated Problem Scale</div>
                  <div className="mt-1 text-2xl font-bold text-foreground">
                    N = {qaoaDepthResult.n_variables}
                  </div>
                  <div className="mt-1 text-[11px] text-muted-foreground">
                    {qaoaDepthResult.problem_type.toUpperCase()}
                  </div>
                </div>
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Max Approximation Ratio</div>
                  <div className="mt-1 text-2xl font-bold text-emerald-600 dark:text-emerald-400">
                    {(
                      Math.max(...qaoaDepthResult.points.map((p) => p.approximation_ratio)) * 100
                    ).toFixed(1)}%
                  </div>
                  <div className="mt-1 text-[11px] text-muted-foreground">Normalized shift-invariant ratio</div>
                </div>
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Configurations Evaluated</div>
                  <div className="mt-1 text-2xl font-bold text-foreground">
                    {qaoaDepthResult.points.length} Points
                  </div>
                  <div className="mt-1 text-[11px] text-muted-foreground">Depth × Strategies</div>
                </div>
              </div>

              {/* Chart */}
              <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
                <h3 className="text-sm font-semibold text-foreground mb-4">
                  Approximation Ratio vs Circuit Depth p
                </h3>
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={qaoaDepthResult.points}>
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(150,150,150,0.15)" />
                      <XAxis dataKey="depth_p" stroke="#888888" fontSize={11} label={{ value: "Depth p", position: "insideBottom", offset: -5 }} />
                      <YAxis stroke="#888888" fontSize={11} domain={[0, 1]} label={{ value: "Approx Ratio α", angle: -90, position: "insideLeft" }} />
                      <Tooltip
                        contentStyle={{ backgroundColor: "#1e293b", borderColor: "#334155", color: "#f8fafc", fontSize: 12 }}
                      />
                      <Legend verticalAlign="top" height={36} />
                      <Line type="monotone" dataKey="approximation_ratio" stroke="#3b82f6" strokeWidth={2} name="Approx Ratio" dot={{ r: 4 }} />
                      <Line type="monotone" dataKey="feasibility_probability" stroke="#10b981" strokeWidth={2} name="Feasible Mass" dot={{ r: 4 }} />
                      <Line type="monotone" dataKey="ground_state_probability" stroke="#f59e0b" strokeWidth={2} name="Ground State Prob" dot={{ r: 4 }} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Data Table */}
              <div className="rounded-xl border border-border bg-card overflow-hidden shadow-sm">
                <div className="p-4 border-b border-border bg-muted/20 font-semibold text-xs">
                  Depth & Strategy Trajectory Points
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-border bg-muted/10 text-muted-foreground text-left">
                        <th className="p-3">Depth p</th>
                        <th className="p-3">Strategy</th>
                        <th className="p-3">Best Sampled Energy</th>
                        <th className="p-3">Expected Energy</th>
                        <th className="p-3">Approx Ratio</th>
                        <th className="p-3">Feasible Prob</th>
                        <th className="p-3">Circuit Depth</th>
                        <th className="p-3">2-Qubit Gates</th>
                        <th className="p-3">Solve Time</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {qaoaDepthResult.points.map((pt, idx) => (
                        <tr key={idx} className="hover:bg-muted/20">
                          <td className="p-3 font-semibold">p = {pt.depth_p}</td>
                          <td className="p-3 capitalize">{pt.strategy}</td>
                          <td className="p-3 font-mono">{pt.best_sampled_energy.toFixed(4)}</td>
                          <td className="p-3 font-mono text-muted-foreground">{pt.expected_energy.toFixed(4)}</td>
                          <td className="p-3 font-semibold text-primary">{(pt.approximation_ratio * 100).toFixed(1)}%</td>
                          <td className="p-3 text-emerald-600 dark:text-emerald-400">{(pt.feasibility_probability * 100).toFixed(1)}%</td>
                          <td className="p-3">{pt.circuit_depth}</td>
                          <td className="p-3">{pt.two_qubit_gates}</td>
                          <td className="p-3 text-muted-foreground">{pt.solve_time_ms.toFixed(1)} ms</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Scientific Synthesis */}
              <div className="rounded-xl border border-border bg-card p-5">
                <h4 className="text-xs font-semibold text-foreground uppercase tracking-wider text-muted-foreground">
                  Scientific Interpretation
                </h4>
                <p className="mt-2 text-xs text-foreground leading-relaxed">
                  {qaoaDepthResult.depth_scaling_analysis}
                </p>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ── Tab 3: Multi-Solver Comparison ────────────────────────────────── */}
      {activeTab === "comparison" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 rounded-xl border border-border bg-card p-5 shadow-sm">
            <div>
              <h2 className="text-base font-semibold text-foreground">Multi-Solver Head-to-Head Benchmark</h2>
              <p className="text-xs text-muted-foreground">
                Evaluates exact solvers (Brute Force, HiGHS MILP) against heuristics and QAOA on identical instances.
              </p>
            </div>
            <button
              onClick={handleRunComparison}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground shadow hover:bg-primary/90 disabled:opacity-50"
            >
              {loading ? <Activity className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
              Run Multi-Solver Comparison
            </button>
          </div>

          {solverComparisonResult && (
            <div className="space-y-6">
              {/* Ground Truth Banner */}
              <div className="flex items-center justify-between rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-4">
                <div className="flex items-center gap-3">
                  <ShieldCheck className="h-6 w-6 text-emerald-600 dark:text-emerald-400" />
                  <div>
                    <div className="text-xs font-semibold text-foreground">Verified Combinatorial Ground Truth</div>
                    <div className="text-sm font-bold text-emerald-700 dark:text-emerald-300">
                      Optimal Energy: {solverComparisonResult.ground_truth_energy?.toFixed(4)} (Solver: {solverComparisonResult.ground_truth_solver})
                    </div>
                  </div>
                </div>
              </div>

              {/* Comparison Chart */}
              <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
                <h3 className="text-sm font-semibold text-foreground mb-4">Normalized Approximation Ratio by Solver</h3>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={solverComparisonResult.results}>
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(150,150,150,0.15)" />
                      <XAxis dataKey="solver_name" stroke="#888888" fontSize={11} />
                      <YAxis stroke="#888888" fontSize={11} domain={[0, 1]} />
                      <Tooltip contentStyle={{ backgroundColor: "#1e293b", borderColor: "#334155", color: "#f8fafc", fontSize: 12 }} />
                      <Bar dataKey="approximation_ratio" name="Approx Ratio α">
                        {solverComparisonResult.results.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.is_quantum ? "#3b82f6" : "#10b981"} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Detailed Results Table */}
              <div className="rounded-xl border border-border bg-card overflow-hidden shadow-sm">
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-border bg-muted/20 text-muted-foreground text-left">
                        <th className="p-3">Solver</th>
                        <th className="p-3">Type</th>
                        <th className="p-3">Best Objective</th>
                        <th className="p-3">Optimality Gap</th>
                        <th className="p-3">Approx Ratio</th>
                        <th className="p-3">Feasible</th>
                        <th className="p-3">Solution Bitstring</th>
                        <th className="p-3">Runtime (ms)</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {solverComparisonResult.results.map((r, i) => (
                        <tr key={i} className="hover:bg-muted/20">
                          <td className="p-3 font-semibold">{r.solver_name}</td>
                          <td className="p-3">
                            <span
                              className={cn(
                                "inline-flex rounded-full px-2 py-0.5 text-[10px] font-semibold",
                                r.is_quantum ? "bg-blue-500/10 text-blue-600 dark:text-blue-400" : "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                              )}
                            >
                              {r.is_quantum ? "Quantum (Aer)" : "Classical"}
                            </span>
                          </td>
                          <td className="p-3 font-mono">{r.best_objective.toFixed(4)}</td>
                          <td className="p-3 font-mono text-muted-foreground">{r.optimality_gap.toFixed(4)}</td>
                          <td className="p-3 font-semibold text-primary">{(r.approximation_ratio * 100).toFixed(1)}%</td>
                          <td className="p-3">
                            {r.is_feasible ? (
                              <span className="text-emerald-600 dark:text-emerald-400 font-semibold">Yes</span>
                            ) : (
                              <span className="text-rose-600 font-semibold">No</span>
                            )}
                          </td>
                          <td className="p-3 font-mono text-[11px] text-muted-foreground">{r.best_bitstring}</td>
                          <td className="p-3 text-muted-foreground">{r.mean_solve_time_ms.toFixed(1)} ms</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Scientific Interpretation */}
              <div className="rounded-xl border border-border bg-card p-5">
                <h4 className="text-xs font-semibold text-foreground uppercase tracking-wider text-muted-foreground">
                  Benchmarking Findings
                </h4>
                <p className="mt-2 text-xs text-foreground leading-relaxed">
                  {solverComparisonResult.scientific_interpretation}
                </p>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ── Tab 4: Sampling & Statistical Research ────────────────────────── */}
      {activeTab === "sampling" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 rounded-xl border border-border bg-card p-5 shadow-sm">
            <div>
              <h2 className="text-base font-semibold text-foreground">Finite-Shot Measurement & Sampling Adequacy</h2>
              <p className="text-xs text-muted-foreground">
                Profiles shot sensitivity S ∈ [128, 4096], variance, and 95% confidence intervals on ground state capture.
              </p>
            </div>
            <div className="flex gap-2">
              <button
                onClick={handleRunSampling}
                disabled={loading}
                className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground shadow hover:bg-primary/90 disabled:opacity-50"
              >
                {loading ? <Activity className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
                Run Shot Analysis
              </button>
              <button
                onClick={handleRunDistribution}
                disabled={loading}
                className="inline-flex items-center gap-2 rounded-lg border border-border bg-card px-4 py-2 text-xs font-semibold text-foreground hover:bg-muted disabled:opacity-50"
              >
                <Activity className="h-4 w-4" />
                Profile Distribution
              </button>
            </div>
          </div>

          {shotResult && (
            <div className="space-y-6">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Sampling Adequacy Threshold</div>
                  <div className="mt-1 text-2xl font-bold text-primary">S ≥ {shotResult.sampling_adequacy_threshold}</div>
                  <div className="mt-1 text-[11px] text-muted-foreground">Minimum shots for reliable ground state capture</div>
                </div>
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Theoretical Exact Statevector Prob</div>
                  <div className="mt-1 text-2xl font-bold text-emerald-600 dark:text-emerald-400">
                    {(shotResult.evaluations[0]?.exact_ground_prob * 100).toFixed(1)}%
                  </div>
                  <div className="mt-1 text-[11px] text-muted-foreground">Ideal statevector overlap |⟨ψ|g⟩|²</div>
                </div>
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Sampling Error Reduction</div>
                  <div className="mt-1 text-2xl font-bold text-foreground">
                    {(
                      (1.0 -
                        shotResult.evaluations[shotResult.evaluations.length - 1].std_best_energy /
                          Math.max(1e-4, shotResult.evaluations[0].std_best_energy)) *
                      100
                    ).toFixed(1)}%
                  </div>
                  <div className="mt-1 text-[11px] text-muted-foreground">Variance drop from min to max shots</div>
                </div>
              </div>

              {/* Chart */}
              <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
                <h3 className="text-sm font-semibold text-foreground mb-4">
                  Ground State Observation Probability vs Shot Budget
                </h3>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={shotResult.evaluations}>
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(150,150,150,0.15)" />
                      <XAxis dataKey="shot_count" stroke="#888888" fontSize={11} label={{ value: "Shots S", position: "insideBottom", offset: -5 }} />
                      <YAxis stroke="#888888" fontSize={11} domain={[0, 1]} />
                      <Tooltip contentStyle={{ backgroundColor: "#1e293b", borderColor: "#334155", color: "#f8fafc", fontSize: 12 }} />
                      <Legend verticalAlign="top" height={36} />
                      <Line type="monotone" dataKey="ground_state_obs_prob" stroke="#3b82f6" strokeWidth={2} name="Observed GS Prob" dot={{ r: 4 }} />
                      <Line type="monotone" dataKey="exact_ground_prob" stroke="#10b981" strokeWidth={2} strokeDasharray="5 5" name="Theoretical Statevector Prob" />
                      <Line type="monotone" dataKey="feasible_prob" stroke="#f59e0b" strokeWidth={2} name="Feasible Mass" dot={{ r: 4 }} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Table */}
              <div className="rounded-xl border border-border bg-card overflow-hidden shadow-sm">
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-border bg-muted/20 text-muted-foreground text-left">
                        <th className="p-3">Shot Count</th>
                        <th className="p-3">Mean Best Energy</th>
                        <th className="p-3">Std Dev</th>
                        <th className="p-3">95% CI (Bootstrap)</th>
                        <th className="p-3">GS Obs Prob</th>
                        <th className="p-3">Feasible Mass</th>
                        <th className="p-3">Runtime (ms)</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {shotResult.evaluations.map((ev, i) => (
                        <tr key={i} className="hover:bg-muted/20">
                          <td className="p-3 font-semibold">{ev.shot_count} shots</td>
                          <td className="p-3 font-mono">{ev.mean_best_energy.toFixed(4)}</td>
                          <td className="p-3 font-mono text-muted-foreground">±{ev.std_best_energy.toFixed(4)}</td>
                          <td className="p-3 font-mono text-xs text-primary">
                            [{ev.ci_lower_95.toFixed(3)}, {ev.ci_upper_95.toFixed(3)}]
                          </td>
                          <td className="p-3 font-semibold text-emerald-600 dark:text-emerald-400">
                            {(ev.ground_state_obs_prob * 100).toFixed(1)}%
                          </td>
                          <td className="p-3">{(ev.feasible_prob * 100).toFixed(1)}%</td>
                          <td className="p-3 text-muted-foreground">{ev.runtime_ms.toFixed(1)} ms</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="rounded-xl border border-border bg-card p-5">
                <h4 className="text-xs font-semibold text-foreground uppercase tracking-wider text-muted-foreground">
                  Sampling Adequacy Summary
                </h4>
                <p className="mt-2 text-xs text-foreground leading-relaxed">
                  {shotResult.scientific_summary}
                </p>
              </div>
            </div>
          )}

          {/* Distribution Profile Result */}
          {distributionResult && (
            <div className="rounded-xl border border-border bg-card p-5 space-y-4 shadow-sm">
              <h3 className="text-sm font-semibold text-foreground">
                Quantum Measurement Distribution & Four-Way Energy Distinction
              </h3>
              <p className="text-xs text-muted-foreground">
                Explicit separation of Best Sampled Energy, Most Frequent Energy, Expected Energy ⟨ψ|H|ψ⟩, and Exact Ground Truth.
              </p>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="rounded-lg border border-border/80 bg-muted/20 p-3">
                  <div className="text-[11px] text-muted-foreground">Best Sampled Energy</div>
                  <div className="text-sm font-bold font-mono text-emerald-600 dark:text-emerald-400">
                    {distributionResult.best_measured_energy.toFixed(4)}
                  </div>
                  <div className="text-[10px] font-mono text-muted-foreground">{distributionResult.best_measured_bitstring}</div>
                </div>
                <div className="rounded-lg border border-border/80 bg-muted/20 p-3">
                  <div className="text-[11px] text-muted-foreground">Most Frequent Energy</div>
                  <div className="text-sm font-bold font-mono text-foreground">
                    {(distributionResult.most_frequent_probability * 100).toFixed(1)}% Mass
                  </div>
                  <div className="text-[10px] font-mono text-muted-foreground">{distributionResult.most_frequent_bitstring}</div>
                </div>
                <div className="rounded-lg border border-border/80 bg-muted/20 p-3">
                  <div className="text-[11px] text-muted-foreground">Expected Energy ⟨ψ|H|ψ⟩</div>
                  <div className="text-sm font-bold font-mono text-primary">
                    {distributionResult.expected_circuit_energy.toFixed(4)}
                  </div>
                  <div className="text-[10px] text-muted-foreground">Full superposition expectation</div>
                </div>
                <div className="rounded-lg border border-border/80 bg-muted/20 p-3">
                  <div className="text-[11px] text-muted-foreground">Exact Ground Energy</div>
                  <div className="text-sm font-bold font-mono text-foreground">
                    {distributionResult.exact_ground_energy?.toFixed(4) ?? "N/A"}
                  </div>
                  <div className="text-[10px] text-muted-foreground">Combinatorial minimum</div>
                </div>
              </div>

              {/* States Table */}
              <div className="overflow-x-auto max-h-60 overflow-y-auto">
                <table className="w-full text-xs">
                  <thead>
                    <tr className="border-b border-border bg-muted/20 text-muted-foreground text-left">
                      <th className="p-2.5">Bitstring</th>
                      <th className="p-2.5">Counts</th>
                      <th className="p-2.5">Probability</th>
                      <th className="p-2.5">Penalized Energy</th>
                      <th className="p-2.5">Business Objective</th>
                      <th className="p-2.5">Feasible</th>
                      <th className="p-2.5">Ground State</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border font-mono">
                    {distributionResult.states.map((st, i) => (
                      <tr key={i} className="hover:bg-muted/20">
                        <td className="p-2.5 font-bold">{st.bitstring}</td>
                        <td className="p-2.5">{st.counts}</td>
                        <td className="p-2.5">{(st.probability * 100).toFixed(2)}%</td>
                        <td className="p-2.5">{st.penalized_energy.toFixed(4)}</td>
                        <td className="p-2.5 text-muted-foreground">{st.unpenalized_objective.toFixed(4)}</td>
                        <td className="p-2.5 font-sans font-semibold">
                          {st.is_feasible ? (
                            <span className="text-emerald-600 dark:text-emerald-400">Yes</span>
                          ) : (
                            <span className="text-rose-500">No</span>
                          )}
                        </td>
                        <td className="p-2.5 font-sans font-semibold">
                          {st.is_exact_ground_state ? (
                            <span className="text-emerald-600 dark:text-emerald-400">TRUE</span>
                          ) : (
                            <span className="text-muted-foreground">FALSE</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ── Tab 5: Constraint & Penalty Sensitivity Studio ─────────────────── */}
      {activeTab === "penalties" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 rounded-xl border border-border bg-card p-5 shadow-sm">
            <div>
              <h2 className="text-base font-semibold text-foreground">Constraint & Penalty Sensitivity Studio</h2>
              <p className="text-xs text-muted-foreground">
                Sweeps penalty multiplier λ ∈ [0.5, 20.0], evaluates matrix condition number κ(Q), and uncovers the Pareto frontier.
              </p>
            </div>
            <button
              onClick={handleRunPenaltySweep}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground shadow hover:bg-primary/90 disabled:opacity-50"
            >
              {loading ? <Activity className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
              Run Penalty Sweep
            </button>
          </div>

          {penaltyResult && (
            <div className="space-y-6">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Recommended Penalty Regime</div>
                  <div className="mt-1 text-xl font-bold font-mono text-primary">
                    λ ∈ {penaltyResult.recommended_penalty_range}
                  </div>
                  <div className="mt-1 text-[11px] text-muted-foreground">Feasible enforcement without ill-conditioning</div>
                </div>
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Condition Number Range</div>
                  <div className="mt-1 text-xl font-bold font-mono text-foreground">
                    κ ≈ {penaltyResult.points[0]?.condition_number.toFixed(1)} → {penaltyResult.points[penaltyResult.points.length - 1]?.condition_number.toFixed(1)}
                  </div>
                  <div className="mt-1 text-[11px] text-muted-foreground">QUBO matrix stiffness growth</div>
                </div>
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Evaluated Solver</div>
                  <div className="mt-1 text-xl font-bold text-foreground uppercase">{penaltyResult.solver}</div>
                  <div className="mt-1 text-[11px] text-muted-foreground">N={penaltyResult.n_variables} variables</div>
                </div>
              </div>

              {/* Chart */}
              <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
                <h3 className="text-sm font-semibold text-foreground mb-4">
                  Unpenalized Business Objective vs Matrix Condition Number
                </h3>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={penaltyResult.points}>
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(150,150,150,0.15)" />
                      <XAxis dataKey="penalty_factor" stroke="#888888" fontSize={11} label={{ value: "Penalty Factor λ", position: "insideBottom", offset: -5 }} />
                      <YAxis yAxisId="left" stroke="#3b82f6" fontSize={11} />
                      <YAxis yAxisId="right" orientation="right" stroke="#f59e0b" fontSize={11} />
                      <Tooltip contentStyle={{ backgroundColor: "#1e293b", borderColor: "#334155", color: "#f8fafc", fontSize: 12 }} />
                      <Legend verticalAlign="top" height={36} />
                      <Line yAxisId="left" type="monotone" dataKey="unpenalized_business_objective" stroke="#3b82f6" strokeWidth={2} name="Business Objective" dot={{ r: 4 }} />
                      <Line yAxisId="left" type="monotone" dataKey="constraint_violation" stroke="#ef4444" strokeWidth={2} name="Constraint Violation" dot={{ r: 4 }} />
                      <Line yAxisId="right" type="monotone" dataKey="condition_number" stroke="#f59e0b" strokeWidth={2} name="Condition Number κ" dot={{ r: 4 }} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Table */}
              <div className="rounded-xl border border-border bg-card overflow-hidden shadow-sm">
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-border bg-muted/20 text-muted-foreground text-left">
                        <th className="p-3">Penalty Factor λ</th>
                        <th className="p-3">Penalized Energy</th>
                        <th className="p-3">Business Objective</th>
                        <th className="p-3">Feasible</th>
                        <th className="p-3">Violation</th>
                        <th className="p-3">Feasible Prob Mass</th>
                        <th className="p-3">Condition Number κ(Q)</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {penaltyResult.points.map((pt, i) => (
                        <tr key={i} className="hover:bg-muted/20">
                          <td className="p-3 font-semibold font-mono">λ = {pt.penalty_factor.toFixed(1)}</td>
                          <td className="p-3 font-mono">{pt.penalized_energy.toFixed(4)}</td>
                          <td className="p-3 font-mono text-primary">{pt.unpenalized_business_objective.toFixed(4)}</td>
                          <td className="p-3 font-semibold">
                            {pt.is_feasible ? (
                              <span className="text-emerald-600 dark:text-emerald-400">Yes</span>
                            ) : (
                              <span className="text-rose-500">No</span>
                            )}
                          </td>
                          <td className="p-3 font-mono text-rose-500">{pt.constraint_violation.toFixed(4)}</td>
                          <td className="p-3">{(pt.feasible_probability * 100).toFixed(1)}%</td>
                          <td className="p-3 font-mono text-muted-foreground">{pt.condition_number.toFixed(1)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="rounded-xl border border-border bg-card p-5">
                <h4 className="text-xs font-semibold text-foreground uppercase tracking-wider text-muted-foreground">
                  Penalty Sensitivity Analysis
                </h4>
                <p className="mt-2 text-xs text-foreground leading-relaxed">
                  {penaltyResult.penalty_tradeoff_analysis}
                </p>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ── Tab 6: Quantum Noise Research ─────────────────────────────────── */}
      {activeTab === "noise" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 rounded-xl border border-border bg-card p-5 shadow-sm">
            <div>
              <h2 className="text-base font-semibold text-foreground">Quantum Noise Channel Susceptibility</h2>
              <p className="text-xs text-muted-foreground">
                Evaluates circuit degradation under Qiskit Aer depolarizing, bit-flip, and readout noise models.
              </p>
            </div>
            <button
              onClick={handleRunNoiseStudy}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground shadow hover:bg-primary/90 disabled:opacity-50"
            >
              {loading ? <Activity className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
              Run Noise Robustness Study
            </button>
          </div>

          {noiseResult && (
            <div className="space-y-6">
              <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Noise Robustness Rating</div>
                  <div className="mt-1 text-xl font-bold">
                    <span
                      className={cn(
                        "inline-flex rounded-full px-2.5 py-0.5 text-xs font-bold",
                        noiseResult.robustness_rating === "ROBUST"
                          ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                          : noiseResult.robustness_rating === "MODERATELY_ROBUST"
                          ? "bg-amber-500/10 text-amber-600 dark:text-amber-400"
                          : "bg-rose-500/10 text-rose-600"
                      )}
                    >
                      {noiseResult.robustness_rating}
                    </span>
                  </div>
                  <div className="mt-1 text-[11px] text-muted-foreground">Overall physical resilience</div>
                </div>
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Critical Noise Threshold</div>
                  <div className="mt-1 text-2xl font-bold font-mono text-primary">
                    ε ≈ {noiseResult.critical_noise_threshold.toFixed(3)}
                  </div>
                  <div className="mt-1 text-[11px] text-muted-foreground">50% ground state attenuation limit</div>
                </div>
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Ideal Ground State Prob</div>
                  <div className="mt-1 text-2xl font-bold text-emerald-600 dark:text-emerald-400">
                    {(noiseResult.ideal_ground_probability * 100).toFixed(1)}%
                  </div>
                  <div className="mt-1 text-[11px] text-muted-foreground">Noiseless statevector baseline</div>
                </div>
                <div className="rounded-xl border border-border bg-card p-4">
                  <div className="text-xs text-muted-foreground">Ideal Expected Energy</div>
                  <div className="mt-1 text-2xl font-bold font-mono text-foreground">
                    {noiseResult.ideal_expected_energy.toFixed(4)}
                  </div>
                  <div className="mt-1 text-[11px] text-muted-foreground">Noiseless circuit expectation</div>
                </div>
              </div>

              {/* Chart */}
              <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
                <h3 className="text-sm font-semibold text-foreground mb-4">
                  Ground State Population Decay vs Noise Strength
                </h3>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={noiseResult.evaluations}>
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(150,150,150,0.15)" />
                      <XAxis dataKey="noise_strength" stroke="#888888" fontSize={11} label={{ value: "Error Rate ε", position: "insideBottom", offset: -5 }} />
                      <YAxis stroke="#888888" fontSize={11} domain={[0, 1]} />
                      <Tooltip contentStyle={{ backgroundColor: "#1e293b", borderColor: "#334155", color: "#f8fafc", fontSize: 12 }} />
                      <Legend verticalAlign="top" height={36} />
                      <Line type="monotone" dataKey="ground_state_probability" stroke="#3b82f6" strokeWidth={2} name="GS Retention Prob" dot={{ r: 4 }} />
                      <Line type="monotone" dataKey="feasible_probability" stroke="#10b981" strokeWidth={2} name="Feasible Mass" dot={{ r: 4 }} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Table */}
              <div className="rounded-xl border border-border bg-card overflow-hidden shadow-sm">
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-border bg-muted/20 text-muted-foreground text-left">
                        <th className="p-3">Noise Channel</th>
                        <th className="p-3">Error Rate ε</th>
                        <th className="p-3">GS Prob</th>
                        <th className="p-3">Prob Degradation</th>
                        <th className="p-3">Expected Energy</th>
                        <th className="p-3">Energy Degradation Δ</th>
                        <th className="p-3">Feasible Mass</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {noiseResult.evaluations.map((ev, i) => (
                        <tr key={i} className="hover:bg-muted/20">
                          <td className="p-3 font-semibold capitalize">{ev.noise_type.replace("_", " ")}</td>
                          <td className="p-3 font-mono">ε = {ev.noise_strength.toFixed(3)}</td>
                          <td className="p-3 font-semibold text-primary">{(ev.ground_state_probability * 100).toFixed(1)}%</td>
                          <td className="p-3 font-mono text-rose-500">{(ev.ground_state_probability_degradation * 100).toFixed(1)}%</td>
                          <td className="p-3 font-mono">{ev.expected_energy.toFixed(4)}</td>
                          <td className="p-3 font-mono text-amber-500">+{ev.energy_degradation.toFixed(4)}</td>
                          <td className="p-3 text-emerald-600 dark:text-emerald-400">{(ev.feasible_probability * 100).toFixed(1)}%</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="rounded-xl border border-border bg-card p-5">
                <h4 className="text-xs font-semibold text-foreground uppercase tracking-wider text-muted-foreground">
                  Noise Analysis Summary
                </h4>
                <p className="mt-2 text-xs text-foreground leading-relaxed">
                  {noiseResult.scientific_summary}
                </p>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ── Tab 7: Problem Scaling & Complexity Dashboard ──────────────────── */}
      {activeTab === "scalability" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 rounded-xl border border-border bg-card p-5 shadow-sm">
            <div>
              <h2 className="text-base font-semibold text-foreground">Problem Scalability & Complexity Dashboard</h2>
              <p className="text-xs text-muted-foreground">
                Examines O(2ᴺ) statevector memory footprints and 2-qubit gate growth across decision variables N ∈ [4..16].
              </p>
            </div>
            <button
              onClick={handleRunScaling}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground shadow hover:bg-primary/90 disabled:opacity-50"
            >
              {loading ? <Activity className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
              Profile Problem Scaling
            </button>
          </div>

          {resourceResult && (
            <div className="space-y-6">
              {/* Asymptotic Circuit Scaling Chart */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
                  <h3 className="text-sm font-semibold text-foreground mb-4">
                    2-Qubit Entanglement Gates vs Dimension N
                  </h3>
                  <div className="h-64 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={resourceResult.records.filter((r) => r.depth_p === 1)}>
                        <CartesianGrid strokeDasharray="3 3" stroke="rgba(150,150,150,0.15)" />
                        <XAxis dataKey="n_variables" stroke="#888888" fontSize={11} label={{ value: "Variables N", position: "insideBottom", offset: -5 }} />
                        <YAxis stroke="#888888" fontSize={11} label={{ value: "Gates", angle: -90, position: "insideLeft" }} />
                        <Tooltip contentStyle={{ backgroundColor: "#1e293b", borderColor: "#334155", color: "#f8fafc", fontSize: 12 }} />
                        <Line type="monotone" dataKey="two_qubit_gates" stroke="#3b82f6" strokeWidth={2} name="2-Qubit Gates (p=1)" dot={{ r: 4 }} />
                        <Line type="monotone" dataKey="total_gates" stroke="#10b981" strokeWidth={2} name="Total Gates" dot={{ r: 4 }} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
                  <h3 className="text-sm font-semibold text-foreground mb-4">
                    Statevector RAM Footprint (O(2ᴺ × 16 Bytes))
                  </h3>
                  <div className="h-64 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart
                        data={resourceResult.records
                          .filter((r) => r.depth_p === 1)
                          .map((r) => ({
                            n_variables: r.n_variables,
                            memory_kb: r.statevector_memory_bytes / 1024,
                          }))}
                      >
                        <CartesianGrid strokeDasharray="3 3" stroke="rgba(150,150,150,0.15)" />
                        <XAxis dataKey="n_variables" stroke="#888888" fontSize={11} label={{ value: "Variables N", position: "insideBottom", offset: -5 }} />
                        <YAxis stroke="#888888" fontSize={11} label={{ value: "RAM (KB)", angle: -90, position: "insideLeft" }} />
                        <Tooltip contentStyle={{ backgroundColor: "#1e293b", borderColor: "#334155", color: "#f8fafc", fontSize: 12 }} />
                        <Area type="monotone" dataKey="memory_kb" stroke="#8b5cf6" fill="#8b5cf6" fillOpacity={0.2} name="Statevector RAM (KB)" />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              </div>

              {/* Resource Table */}
              <div className="rounded-xl border border-border bg-card overflow-hidden shadow-sm">
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-border bg-muted/20 text-muted-foreground text-left">
                        <th className="p-3">Variables (N)</th>
                        <th className="p-3">Depth p</th>
                        <th className="p-3">Qubits</th>
                        <th className="p-3">QUBO Density</th>
                        <th className="p-3">Circuit Depth</th>
                        <th className="p-3">2-Qubit Gates</th>
                        <th className="p-3">Total Gates</th>
                        <th className="p-3">Parameters</th>
                        <th className="p-3">Statevector RAM</th>
                        <th className="p-3">Complexity Warning</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {resourceResult.records.map((rec, i) => (
                        <tr key={i} className="hover:bg-muted/20">
                          <td className="p-3 font-semibold">N = {rec.n_variables}</td>
                          <td className="p-3">p = {rec.depth_p}</td>
                          <td className="p-3">{rec.qubits_allocated}</td>
                          <td className="p-3 font-mono">{(rec.qubo_density * 100).toFixed(0)}%</td>
                          <td className="p-3">{rec.circuit_depth}</td>
                          <td className="p-3 font-semibold text-primary">{rec.two_qubit_gates}</td>
                          <td className="p-3">{rec.total_gates}</td>
                          <td className="p-3 font-mono">{rec.parameter_count}</td>
                          <td className="p-3 font-mono">
                            {rec.statevector_memory_bytes >= 1024 * 1024
                              ? `${(rec.statevector_memory_bytes / (1024 * 1024)).toFixed(2)} MB`
                              : `${(rec.statevector_memory_bytes / 1024).toFixed(1)} KB`}
                          </td>
                          <td className="p-3 text-[11px] text-amber-600 dark:text-amber-400">
                            {rec.theoretical_complexity_warning || "Optimal for local CPU"}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="rounded-xl border border-border bg-card p-5">
                <h4 className="text-xs font-semibold text-foreground uppercase tracking-wider text-muted-foreground">
                  Scalability Findings
                </h4>
                <p className="mt-2 text-xs text-foreground leading-relaxed">
                  {resourceResult.scalability_summary}
                </p>
                <p className="mt-2 text-[11px] text-muted-foreground italic">
                  {resourceResult.disclaimer}
                </p>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ── Tab 8: Publication-Grade 19-Section Research Reports ──────────── */}
      {activeTab === "reports" && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 rounded-xl border border-border bg-card p-5 shadow-sm">
            <div>
              <h2 className="text-base font-semibold text-foreground">Publication-Ready Optimization Audit Reports</h2>
              <p className="text-xs text-muted-foreground">
                Rigorous 19-section audit reports featuring independent unpenalized evaluations, SHA-256 hashes, and empirical verdicts.
              </p>
            </div>
            {currentReport && (
              <button
                onClick={() => {
                  const blob = new Blob([JSON.stringify(currentReport, null, 2)], { type: "application/json" });
                  const url = URL.createObjectURL(blob);
                  const a = document.createElement("a");
                  a.href = url;
                  a.download = `${currentReport.report_id}.json`;
                  a.click();
                  URL.revokeObjectURL(url);
                }}
                className="inline-flex items-center gap-2 rounded-lg border border-border bg-card px-4 py-2 text-xs font-semibold text-foreground hover:bg-muted shadow-sm"
              >
                <Download className="h-3.5 w-3.5" />
                Export Audit JSON
              </button>
            )}
          </div>

          {!currentReport ? (
            <div className="rounded-xl border border-dashed border-border p-12 text-center">
              <FileText className="mx-auto h-10 w-10 text-muted-foreground/60" />
              <h3 className="mt-3 text-sm font-semibold text-foreground">No Report Currently Selected</h3>
              <p className="mt-1 text-xs text-muted-foreground max-w-sm mx-auto">
                Execute an audit from the Experiment Builder or select a completed experiment from the ledger.
              </p>
              <button
                onClick={() => setActiveTab("builder")}
                className="mt-4 inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground shadow hover:bg-primary/90"
              >
                Go to Experiment Builder
              </button>
            </div>
          ) : (
            <div className="space-y-6 rounded-xl border border-border bg-card p-6 shadow-sm">
              {/* Report Header */}
              <div className="border-b border-border pb-5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-mono text-xs text-muted-foreground">{currentReport.report_id}</span>
                  <span className="text-xs text-muted-foreground">{currentReport.created_at}</span>
                </div>
                <h2 className="mt-2 text-xl font-bold text-foreground">{currentReport.title}</h2>
                <p className="mt-1 text-xs text-muted-foreground italic">{currentReport.research_question}</p>
              </div>

              {/* 19-Section Layout */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="rounded-lg border border-border/80 bg-muted/10 p-3.5">
                  <div className="text-[11px] text-muted-foreground font-semibold">1. Problem Domain</div>
                  <div className="mt-1 text-sm font-bold text-foreground uppercase">{currentReport.problem_type}</div>
                  <div className="text-xs text-muted-foreground">Dimensions: N = {currentReport.problem_dimensions} variables</div>
                </div>

                <div className="rounded-lg border border-border/80 bg-muted/10 p-3.5">
                  <div className="text-[11px] text-muted-foreground font-semibold">2. Reference Solver</div>
                  <div className="mt-1 text-sm font-bold text-emerald-600 dark:text-emerald-400">{currentReport.reference_solver}</div>
                  <div className="text-xs font-mono text-muted-foreground">E_ref = {currentReport.reference_energy.toFixed(4)}</div>
                </div>

                <div className="rounded-lg border border-border/80 bg-muted/10 p-3.5">
                  <div className="text-[11px] text-muted-foreground font-semibold">3. Empirical Outcome Verdict</div>
                  <div className="mt-1 text-sm font-bold text-primary">{currentReport.outcome_verdict}</div>
                  <div className="text-xs text-muted-foreground">Zero advantage claimed</div>
                </div>
              </div>

              {/* Energy & Solution Table */}
              <div className="rounded-lg border border-border overflow-hidden">
                <table className="w-full text-xs">
                  <thead>
                    <tr className="border-b border-border bg-muted/20 text-muted-foreground text-left">
                      <th className="p-3">Solution Type</th>
                      <th className="p-3">Bitstring</th>
                      <th className="p-3">Energy</th>
                      <th className="p-3">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    <tr>
                      <td className="p-3 font-semibold">Best Sampled QAOA</td>
                      <td className="p-3 font-mono">{currentReport.best_sampled_solution}</td>
                      <td className="p-3 font-mono text-primary font-bold">{currentReport.best_sampled_energy.toFixed(4)}</td>
                      <td className="p-3 text-emerald-600 dark:text-emerald-400 font-semibold">Feasible</td>
                    </tr>
                    <tr>
                      <td className="p-3 font-semibold">Expected Circuit Energy ⟨ψ|H|ψ⟩</td>
                      <td className="p-3 font-mono text-muted-foreground">-</td>
                      <td className="p-3 font-mono">{currentReport.expected_energy.toFixed(4)}</td>
                      <td className="p-3 text-muted-foreground">Quantum Superposition</td>
                    </tr>
                    <tr>
                      <td className="p-3 font-semibold">Classical Ground Truth (HiGHS)</td>
                      <td className="p-3 font-mono text-muted-foreground">-</td>
                      <td className="p-3 font-mono text-emerald-600 dark:text-emerald-400 font-bold">
                        {currentReport.reference_energy.toFixed(4)}
                      </td>
                      <td className="p-3 text-emerald-600 dark:text-emerald-400 font-semibold">Global Optimum</td>
                    </tr>
                  </tbody>
                </table>
              </div>

              {/* Limitations Section */}
              <div className="rounded-lg border border-amber-500/30 bg-amber-500/5 p-4 space-y-2">
                <h4 className="text-xs font-semibold text-amber-800 dark:text-amber-300 flex items-center gap-1.5">
                  <AlertTriangle className="h-4 w-4" />
                  Threats to Scientific Validity & Limitations
                </h4>
                <ul className="space-y-1 text-xs text-amber-900/80 dark:text-amber-200/80 list-disc list-inside">
                  {currentReport.limitations.map((lim, i) => (
                    <li key={i}>{lim}</li>
                  ))}
                </ul>
              </div>

              {/* Conclusion & Reproducibility */}
              <div className="border-t border-border pt-4 space-y-2">
                <h4 className="text-xs font-semibold text-foreground uppercase tracking-wider text-muted-foreground">
                  Executive Conclusion
                </h4>
                <p className="text-xs text-foreground leading-relaxed">
                  {currentReport.conclusion}
                </p>

                <div className="mt-4 flex items-center justify-between rounded-lg border border-border/80 bg-muted/20 px-3 py-2 text-[11px]">
                  <span className="text-muted-foreground">SHA-256 Reproducibility Fingerprint:</span>
                  <span className="font-mono text-foreground font-semibold">{currentReport.reproducibility_hash}</span>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
export default QuantumOptimizationResearchLab;

