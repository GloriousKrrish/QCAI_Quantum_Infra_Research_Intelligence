import { useState, useEffect, useCallback } from "react";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BarChart3,
  Binary,
  Box,
  CheckCircle2,
  Cpu,
  Download,
  Eye,
  FileText,
  Gauge,
  Info,
  Layers,
  ListOrdered,
  Play,
  RotateCcw,
  Scale,
  ShieldCheck,
  Sliders,
  Sparkles,
  Split,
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
} from "recharts";
import { cn } from "../../lib/utils";
import {
  fetchResearchHealth,
  runMultiSeedStudy,
  runCrossValidationStudy,
  runStatisticalComparison,
  runKernelConcentrationAnalysis,
  runBarrenPlateauDiagnostics,
  runNoiseAnalysis,
  runAblationStudy,
  runLearningCurves,
  runResourceAnalysis,
  fetchResearchExperiments,
  fetchResearchReport,
  type ResearchHealthResponse,
  type MultiSeedResponse,
  type CrossValidationResponse,
  type StatisticalComparisonResponse,
  type KernelConcentrationResponse,
  type BarrenPlateauResponse,
  type NoiseAnalysisResponse,
  type AblationResponse,
  type LearningCurveResponse,
  type ResourceAnalysisResponse,
  type ResearchReport,
  type ResearchExperimentSummary,
} from "../../lib/api";

type ResearchTabMode =
  | "variance"
  | "crossval"
  | "hypo_test"
  | "kernel_conc"
  | "barren_plateau"
  | "noise"
  | "ablation"
  | "learning_curves"
  | "resources"
  | "registry";

export default function QuantumResearchLab() {
  const [activeTab, setActiveTab] = useState<ResearchTabMode>("variance");

  // Health and System Meta
  const [health, setHealth] = useState<ResearchHealthResponse | null>(null);
  const [loadingHealth, setLoadingHealth] = useState<boolean>(true);

  // Common UI State
  const [executing, setExecuting] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // 1. Multi-Seed State
  const [multiSeedDataset, setMultiSeedDataset] = useState<string>("moons");
  const [multiSeedModel, setMultiSeedModel] = useState<string>("hybrid_arch_a");
  const [multiSeedSamples, setMultiSeedSamples] = useState<number>(50);
  const [multiSeedMaxIter, setMultiSeedMaxIter] = useState<number>(15);
  const [multiSeedResult, setMultiSeedResult] = useState<MultiSeedResponse | null>(null);

  // 2. Cross-Validation State
  const [cvSplits, setCvSplits] = useState<number>(5);
  const [cvStratified, setCvStratified] = useState<boolean>(true);
  const [cvDataset, setCvDataset] = useState<string>("moons");
  const [cvModel, setCvModel] = useState<string>("hybrid_arch_a");
  const [cvResult, setCvResult] = useState<CrossValidationResponse | null>(null);

  // 3. Statistical Comparison State
  const [compModelA, setCompModelA] = useState<string>("hybrid_arch_a");
  const [compModelB, setCompModelB] = useState<string>("classical_logistic");
  const [compDataset, setCompDataset] = useState<string>("moons");
  const [compTestType, setCompTestType] = useState<string>("wilcoxon");
  const [compCorrection, setCompCorrection] = useState<string>("holm");
  const [compEvaluations, setCompEvaluations] = useState<number>(10);
  const [compResult, setCompResult] = useState<StatisticalComparisonResponse | null>(null);

  // 4. Hilbert Kernel Concentration State
  const [kernelDataset, setKernelDataset] = useState<string>("moons");
  const [kernelSamples, setKernelSamples] = useState<number>(20);
  const [kernelResult, setKernelResult] = useState<KernelConcentrationResponse | null>(null);

  // 5. Barren Plateau State
  const [bpSamples, setBpSamples] = useState<number>(15);
  const [bpResult, setBpResult] = useState<BarrenPlateauResponse | null>(null);

  // 6. Noise Sensitivity State
  const [noiseDataset, setNoiseDataset] = useState<string>("moons");
  const [noiseResult, setNoiseResult] = useState<NoiseAnalysisResponse | null>(null);

  // 7. Ablation State
  const [ablationArchitecture, setAblationArchitecture] = useState<string>("classical_to_quantum");
  const [ablationFactor, setAblationFactor] = useState<string>("quantum_layer");
  const [ablationResult, setAblationResult] = useState<AblationResponse | null>(null);

  // 8. Learning Curves State
  const [lcDataset, setLcDataset] = useState<string>("moons");
  const [lcMaxSamples, setLcMaxSamples] = useState<number>(40);
  const [lcResult, setLcResult] = useState<LearningCurveResponse | null>(null);

  // 9. Resource Analysis State
  const [resQubits, setResQubits] = useState<number>(4);
  const [resLayers, setResLayers] = useState<number>(2);
  const [resourceResult, setResourceResult] = useState<ResourceAnalysisResponse | null>(null);

  // 10. Registry & Reports State
  const [experiments, setExperiments] = useState<ResearchExperimentSummary[]>([]);
  const [selectedReport, setSelectedReport] = useState<ResearchReport | null>(null);
  const [loadingReport, setLoadingReport] = useState<boolean>(false);

  // Initial Data Fetch
  const loadInitialData = useCallback(async () => {
    try {
      setLoadingHealth(true);
      const h = await fetchResearchHealth();
      setHealth(h);
      const exps = await fetchResearchExperiments(30);
      setExperiments(exps);
    } catch (e: any) {
      console.warn("Could not load research health or experiments:", e);
    } finally {
      setLoadingHealth(false);
    }
  }, []);

  useEffect(() => {
    loadInitialData();
  }, [loadInitialData]);

  // Handler: Run Multi-Seed Study
  const handleRunMultiSeed = async () => {
    setExecuting(true);
    setErrorMsg(null);
    try {
      const res = await runMultiSeedStudy({
        dataset_name: multiSeedDataset,
        model_family: multiSeedModel,
        sample_count: multiSeedSamples,
        max_iter: multiSeedMaxIter,
        seeds: [42, 100, 2026, 777, 999],
      });
      setMultiSeedResult(res);
      const exps = await fetchResearchExperiments(30);
      setExperiments(exps);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Multi-seed study execution failed.");
    } finally {
      setExecuting(false);
    }
  };

  // Handler: Run Cross-Validation
  const handleRunCrossValidation = async () => {
    setExecuting(true);
    setErrorMsg(null);
    try {
      const res = await runCrossValidationStudy({
        n_splits: cvSplits,
        stratified: cvStratified,
        dataset_name: cvDataset,
        model_family: cvModel,
        sample_count: 50,
        max_iter: 15,
      });
      setCvResult(res);
      const exps = await fetchResearchExperiments(30);
      setExperiments(exps);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Cross-validation failed.");
    } finally {
      setExecuting(false);
    }
  };

  // Handler: Run Statistical Comparison
  const handleRunComparison = async () => {
    setExecuting(true);
    setErrorMsg(null);
    try {
      const res = await runStatisticalComparison({
        model_a: compModelA,
        model_b: compModelB,
        dataset_name: compDataset,
        sample_count: 50,
        n_evaluations: compEvaluations,
        test_type: compTestType,
        correction: compCorrection,
      });
      setCompResult(res);
      const exps = await fetchResearchExperiments(30);
      setExperiments(exps);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Statistical comparison failed.");
    } finally {
      setExecuting(false);
    }
  };

  // Handler: Run Kernel Concentration
  const handleRunKernelAnalysis = async () => {
    setExecuting(true);
    setErrorMsg(null);
    try {
      const res = await runKernelConcentrationAnalysis({
        qubit_range: [2, 3, 4],
        feature_maps: ["zz", "iqp", "pauli"],
        reps_range: [1, 2],
        dataset_name: kernelDataset,
        sample_count: kernelSamples,
      });
      setKernelResult(res);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Kernel concentration analysis failed.");
    } finally {
      setExecuting(false);
    }
  };

  // Handler: Run Barren Plateau Diagnostics
  const handleRunBarrenPlateau = async () => {
    setExecuting(true);
    setErrorMsg(null);
    try {
      const res = await runBarrenPlateauDiagnostics({
        qubit_range: [2, 3, 4],
        depth_range: [1, 2],
        ansatz_types: ["hardware_efficient", "strongly_entangling"],
        num_parameter_samples: bpSamples,
        num_data_samples: 4,
      });
      setBpResult(res);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Barren plateau diagnostics failed.");
    } finally {
      setExecuting(false);
    }
  };

  // Handler: Run Noise Analysis
  const handleRunNoiseAnalysis = async () => {
    setExecuting(true);
    setErrorMsg(null);
    try {
      const res = await runNoiseAnalysis({
        noise_types: ["depolarizing", "bit_flip", "readout_error"],
        noise_strengths: [0.0, 0.02, 0.05],
        shot_counts: [512, 1024],
        dataset_name: noiseDataset,
        sample_count: 20,
      });
      setNoiseResult(res);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Noise analysis failed.");
    } finally {
      setExecuting(false);
    }
  };

  // Handler: Run Ablation
  const handleRunAblation = async () => {
    setExecuting(true);
    setErrorMsg(null);
    try {
      const res = await runAblationStudy({
        base_architecture: ablationArchitecture,
        ablation_factor: ablationFactor,
        dataset_name: "moons",
        sample_count: 30,
        max_iter: 12,
      });
      setAblationResult(res);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Ablation study failed.");
    } finally {
      setExecuting(false);
    }
  };

  // Handler: Run Learning Curves
  const handleRunLearningCurves = async () => {
    setExecuting(true);
    setErrorMsg(null);
    try {
      const res = await runLearningCurves({
        dataset_fractions: [0.25, 0.5, 0.75, 1.0],
        model_families: ["hybrid_arch_a", "classical_logistic", "classical_random_forest"],
        dataset_name: lcDataset,
        max_samples: lcMaxSamples,
        n_seeds: 2,
      });
      setLcResult(res);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Learning curve generation failed.");
    } finally {
      setExecuting(false);
    }
  };

  // Handler: Run Resource Analysis
  const handleRunResourceAnalysis = async () => {
    setExecuting(true);
    setErrorMsg(null);
    try {
      const res = await runResourceAnalysis({
        model_families: ["hybrid_arch_a", "quantum_qsvm", "classical_random_forest", "classical_mlp"],
        sample_counts: [20, 40],
        num_qubits: resQubits,
        num_layers: resLayers,
      });
      setResourceResult(res);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Resource profiling failed.");
    } finally {
      setExecuting(false);
    }
  };

  // Handler: Fetch Report
  const handleInspectReport = async (expId: string) => {
    setLoadingReport(true);
    try {
      const rep = await fetchResearchReport(expId);
      setSelectedReport(rep);
    } catch (e: any) {
      setErrorMsg(`Failed to retrieve report for ${expId}: ${e.message}`);
    } finally {
      setLoadingReport(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* ── Sub-Navigation Bar ─────────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-xs">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-100">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-blue-50 text-blue-700">
              <Scale className="h-4 w-4" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h2 className="font-display text-base font-bold text-slate-900">
                  Phase 05.6 Scientific Research & Statistical Validation Engine
                </h2>
                <span className="rounded-md bg-blue-100 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-blue-800">
                  Audit Grade
                </span>
              </div>
              <p className="text-xs text-slate-500">
                Peer-reviewed statistical methodology, variance profiling, and trainability diagnostics.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 text-xs">
            <span className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-slate-600 font-mono text-[11px]">
              Qiskit {health?.qiskit_version || "2.6"} • Aer {health?.qiskit_aer_version || "0.18"} • Scipy {health?.scipy_version || "1.18"}
            </span>
          </div>
        </div>

        {/* Global Scientific Disclaimer Notice */}
        <div className="mt-3 flex items-start gap-2.5 rounded-xl border border-blue-200/80 bg-blue-50/50 p-2.5 text-xs text-blue-900 leading-relaxed">
          <Info className="h-4 w-4 shrink-0 text-blue-600 mt-0.5" />
          <div className="space-y-0.5">
            <span className="font-bold text-[11px] uppercase tracking-wider text-blue-800">
              Scientific Integrity Principle
            </span>
            <p className="text-[11px] text-blue-800/90">
              Never assume quantum superiority. Statistical significance does not establish quantum advantage. All quantum circuits are simulated via Qiskit Aer statevector & density matrix kernels on local CPU. Zero hardware quantum supremacy is claimed.
            </p>
          </div>
        </div>

        {/* Workspace Navigation Tabs */}
        <div className="mt-4 flex flex-wrap gap-1.5 overflow-x-auto text-xs font-semibold">
          <button
            onClick={() => setActiveTab("variance")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
              activeTab === "variance"
                ? "bg-blue-600 text-white shadow-2xs"
                : "bg-slate-50 text-slate-600 hover:bg-slate-100 hover:text-slate-900"
            )}
          >
            <Activity className="h-3.5 w-3.5" />
            Multi-Seed Variance
          </button>
          <button
            onClick={() => setActiveTab("crossval")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
              activeTab === "crossval"
                ? "bg-blue-600 text-white shadow-2xs"
                : "bg-slate-50 text-slate-600 hover:bg-slate-100 hover:text-slate-900"
            )}
          >
            <Split className="h-3.5 w-3.5" />
            Cross-Validation
          </button>
          <button
            onClick={() => setActiveTab("hypo_test")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
              activeTab === "hypo_test"
                ? "bg-blue-600 text-white shadow-2xs"
                : "bg-slate-50 text-slate-600 hover:bg-slate-100 hover:text-slate-900"
            )}
          >
            <Scale className="h-3.5 w-3.5" />
            Hypothesis Testing
          </button>
          <button
            onClick={() => setActiveTab("kernel_conc")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
              activeTab === "kernel_conc"
                ? "bg-blue-600 text-white shadow-2xs"
                : "bg-slate-50 text-slate-600 hover:bg-slate-100 hover:text-slate-900"
            )}
          >
            <Sparkles className="h-3.5 w-3.5" />
            Kernel Concentration
          </button>
          <button
            onClick={() => setActiveTab("barren_plateau")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
              activeTab === "barren_plateau"
                ? "bg-blue-600 text-white shadow-2xs"
                : "bg-slate-50 text-slate-600 hover:bg-slate-100 hover:text-slate-900"
            )}
          >
            <Gauge className="h-3.5 w-3.5" />
            Barren Plateaus
          </button>
          <button
            onClick={() => setActiveTab("noise")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
              activeTab === "noise"
                ? "bg-blue-600 text-white shadow-2xs"
                : "bg-slate-50 text-slate-600 hover:bg-slate-100 hover:text-slate-900"
            )}
          >
            <Zap className="h-3.5 w-3.5" />
            Noise Sensitivity
          </button>
          <button
            onClick={() => setActiveTab("ablation")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
              activeTab === "ablation"
                ? "bg-blue-600 text-white shadow-2xs"
                : "bg-slate-50 text-slate-600 hover:bg-slate-100 hover:text-slate-900"
            )}
          >
            <Sliders className="h-3.5 w-3.5" />
            Ablation Studies
          </button>
          <button
            onClick={() => setActiveTab("learning_curves")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
              activeTab === "learning_curves"
                ? "bg-blue-600 text-white shadow-2xs"
                : "bg-slate-50 text-slate-600 hover:bg-slate-100 hover:text-slate-900"
            )}
          >
            <TrendingUp className="h-3.5 w-3.5" />
            Learning Curves
          </button>
          <button
            onClick={() => setActiveTab("resources")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
              activeTab === "resources"
                ? "bg-blue-600 text-white shadow-2xs"
                : "bg-slate-50 text-slate-600 hover:bg-slate-100 hover:text-slate-900"
            )}
          >
            <Cpu className="h-3.5 w-3.5" />
            Resource Profiling
          </button>
          <button
            onClick={() => setActiveTab("registry")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
              activeTab === "registry"
                ? "bg-blue-600 text-white shadow-2xs"
                : "bg-slate-50 text-slate-600 hover:bg-slate-100 hover:text-slate-900"
            )}
          >
            <FileText className="h-3.5 w-3.5" />
            Audit Reports ({experiments.length})
          </button>
        </div>
      </div>

      {/* Error Alert Banner */}
      {errorMsg && (
        <div className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-800">
          <AlertTriangle className="h-4 w-4 shrink-0 text-rose-600" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* ── WORKSPACE 1: MULTI-SEED VARIANCE ───────────────────────────── */}
      {activeTab === "variance" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
              <Activity className="h-4 w-4 text-blue-600" />
              Multi-Seed Variance Runner
            </h3>
            <p className="text-xs text-slate-500">
              Evaluates parameter initialization sensitivity and stochastic variance across 5 deterministic seeds (42, 100, 2026, 777, 999).
            </p>

            <div className="space-y-3 text-xs">
              <div>
                <label className="text-[11px] font-semibold text-slate-700 block mb-1">Target Model Family</label>
                <select
                  value={multiSeedModel}
                  onChange={(e) => setMultiSeedModel(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs focus:outline-hidden focus:border-blue-500"
                >
                  <option value="hybrid_arch_a">Architecture A (Quantum Feature Extraction)</option>
                  <option value="hybrid_arch_b">Architecture B (Classical-to-Quantum Bottleneck)</option>
                  <option value="quantum_qsvm">Quantum Kernel SVM (Phase 05.4)</option>
                  <option value="classical_logistic">Classical Logistic Baseline</option>
                  <option value="classical_random_forest">Classical Random Forest (15 Trees)</option>
                </select>
              </div>

              <div>
                <label className="text-[11px] font-semibold text-slate-700 block mb-1">Dataset</label>
                <select
                  value={multiSeedDataset}
                  onChange={(e) => setMultiSeedDataset(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs focus:outline-hidden focus:border-blue-500"
                >
                  <option value="moons">Two Moons (Synthetic Benchmark)</option>
                  <option value="circles">Concentric Circles (Non-Linear)</option>
                  <option value="pune_land_suitability">Pune Land Suitability (Real Estate Domain)</option>
                  <option value="infrastructure_risk">Infrastructure Risk (Hazard Triage)</option>
                </select>
              </div>

              <div>
                <div className="flex justify-between text-[11px] font-semibold text-slate-700 mb-1">
                  <span>Sample Count</span>
                  <span className="font-mono text-blue-600">{multiSeedSamples}</span>
                </div>
                <input
                  type="range"
                  min="20"
                  max="80"
                  step="5"
                  value={multiSeedSamples}
                  onChange={(e) => setMultiSeedSamples(parseInt(e.target.value))}
                  className="w-full accent-blue-600"
                />
              </div>

              <div>
                <div className="flex justify-between text-[11px] font-semibold text-slate-700 mb-1">
                  <span>Training Iterations / Epochs</span>
                  <span className="font-mono text-blue-600">{multiSeedMaxIter}</span>
                </div>
                <input
                  type="range"
                  min="5"
                  max="30"
                  step="5"
                  value={multiSeedMaxIter}
                  onChange={(e) => setMultiSeedMaxIter(parseInt(e.target.value))}
                  className="w-full accent-blue-600"
                />
              </div>

              <button
                onClick={handleRunMultiSeed}
                disabled={executing}
                className="w-full mt-2 flex items-center justify-center gap-2 rounded-xl bg-blue-600 py-2.5 font-bold text-white shadow-2xs hover:bg-blue-700 disabled:bg-slate-300 transition-all text-xs"
              >
                {executing ? (
                  <>
                    <div className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-white border-t-transparent" />
                    <span>Executing 5 Seed Trials...</span>
                  </>
                ) : (
                  <>
                    <Play className="h-3.5 w-3.5 fill-white" />
                    <span>Run Multi-Seed Study</span>
                  </>
                )}
              </button>
            </div>
          </div>

          <div className="lg:col-span-2 rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-sm font-bold text-slate-900">
                Stochastic Stability & Seed Trajectory
              </h3>
              {multiSeedResult && (
                <span className="text-[11px] font-mono text-slate-500">
                  Total Time: {multiSeedResult.execution_time_ms.toFixed(0)} ms
                </span>
              )}
            </div>

            {multiSeedResult ? (
              <div className="space-y-4">
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">Mean Test Score</span>
                    <span className="font-display text-lg font-bold text-slate-900">
                      {(multiSeedResult.test_summary.mean * 100).toFixed(1)}%
                    </span>
                    <span className="text-[10px] text-slate-500 block">±{(multiSeedResult.test_summary.std * 100).toFixed(1)}% σ</span>
                  </div>

                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">Median & IQR</span>
                    <span className="font-display text-lg font-bold text-slate-900">
                      {(multiSeedResult.test_summary.median * 100).toFixed(1)}%
                    </span>
                    <span className="text-[10px] text-slate-500 block">IQR: {(multiSeedResult.test_summary.iqr * 100).toFixed(1)}%</span>
                  </div>

                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">95% Bootstrap CI</span>
                    <span className="font-mono text-xs font-bold text-blue-700">
                      [{(multiSeedResult.test_summary.ci_lower_95 * 100).toFixed(1)}%, {(multiSeedResult.test_summary.ci_upper_95 * 100).toFixed(1)}%]
                    </span>
                    <span className="text-[10px] text-slate-500 block">N=1000 resamples</span>
                  </div>

                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">Failure Rate</span>
                    <span className="font-display text-lg font-bold text-emerald-700">
                      {(multiSeedResult.test_summary.failure_rate * 100).toFixed(0)}%
                    </span>
                    <span className="text-[10px] text-slate-500 block">Score &lt; 50%</span>
                  </div>
                </div>

                <div className="h-56 w-full pt-2">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={multiSeedResult.runs.map((r) => ({
                        seed: `Seed ${r.seed}`,
                        test: Number((r.test_metric * 100).toFixed(1)),
                        train: Number((r.train_metric * 100).toFixed(1)),
                        time: r.fit_time_ms,
                      }))}
                    >
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                      <XAxis dataKey="seed" stroke="#94a3b8" fontSize={11} />
                      <YAxis stroke="#94a3b8" fontSize={11} domain={[0, 100]} />
                      <Tooltip
                        contentStyle={{ backgroundColor: "#ffffff", borderColor: "#e2e8f0", borderRadius: "12px", fontSize: "12px" }}
                        formatter={(val: any) => [`${val}%`, "Metric"]}
                      />
                      <Legend />
                      <Bar dataKey="train" name="Train Accuracy" fill="#93c5fd" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="test" name="Test Accuracy" fill="#2563eb" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 font-mono">
                  <b>Scientific Summary:</b> {multiSeedResult.scientific_summary}
                </div>
              </div>
            ) : (
              <div className="h-64 flex flex-col items-center justify-center text-slate-400 text-xs border border-dashed border-slate-200 rounded-xl">
                <Activity className="h-8 w-8 mb-2 stroke-1 text-slate-300" />
                <span>Configure parameters and click "Run Multi-Seed Study" to measure variance</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── WORKSPACE 2: LEAKAGE-FREE CROSS-VALIDATION ─────────────────── */}
      {activeTab === "crossval" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
              <Split className="h-4 w-4 text-blue-600" />
              K-Fold Cross-Validation Setup
            </h3>
            <p className="text-xs text-slate-500">
              Evaluates generalization across non-overlapping partitions. Guarantees zero data leakage: preprocessors fit strictly on training partitions.
            </p>

            <div className="space-y-3 text-xs">
              <div>
                <label className="text-[11px] font-semibold text-slate-700 block mb-1">Model Family</label>
                <select
                  value={cvModel}
                  onChange={(e) => setCvModel(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs focus:outline-hidden"
                >
                  <option value="hybrid_arch_a">Architecture A (Quantum Feature Extraction)</option>
                  <option value="quantum_qsvm">Quantum Kernel SVM (Phase 05.4)</option>
                  <option value="classical_logistic">Classical Logistic Baseline</option>
                  <option value="classical_random_forest">Classical Random Forest</option>
                </select>
              </div>

              <div>
                <label className="text-[11px] font-semibold text-slate-700 block mb-1">Dataset</label>
                <select
                  value={cvDataset}
                  onChange={(e) => setCvDataset(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs focus:outline-hidden"
                >
                  <option value="moons">Two Moons (Synthetic Benchmark)</option>
                  <option value="pune_land_suitability">Pune Land Suitability (Real Estate Domain)</option>
                  <option value="infrastructure_risk">Infrastructure Risk</option>
                </select>
              </div>

              <div>
                <div className="flex justify-between text-[11px] font-semibold text-slate-700 mb-1">
                  <span>Number of Folds (K)</span>
                  <span className="font-mono text-blue-600">{cvSplits}-Fold</span>
                </div>
                <input
                  type="range"
                  min="3"
                  max="10"
                  step="1"
                  value={cvSplits}
                  onChange={(e) => setCvSplits(parseInt(e.target.value))}
                  className="w-full accent-blue-600"
                />
              </div>

              <div className="flex items-center gap-2 pt-1">
                <input
                  type="checkbox"
                  id="stratified"
                  checked={cvStratified}
                  onChange={(e) => setCvStratified(e.target.checked)}
                  className="accent-blue-600"
                />
                <label htmlFor="stratified" className="text-xs text-slate-700 font-medium cursor-pointer">
                  Stratified Sampling (Preserve class balance)
                </label>
              </div>

              <button
                onClick={handleRunCrossValidation}
                disabled={executing}
                className="w-full mt-2 flex items-center justify-center gap-2 rounded-xl bg-blue-600 py-2.5 font-bold text-white shadow-2xs hover:bg-blue-700 disabled:bg-slate-300 transition-all text-xs"
              >
                {executing ? (
                  <>
                    <div className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-white border-t-transparent" />
                    <span>Evaluating {cvSplits} Folds...</span>
                  </>
                ) : (
                  <>
                    <Play className="h-3.5 w-3.5 fill-white" />
                    <span>Run {cvSplits}-Fold Cross-Validation</span>
                  </>
                )}
              </button>
            </div>
          </div>

          <div className="lg:col-span-2 rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-sm font-bold text-slate-900">
                Fold-by-Fold Generalization Spectrum
              </h3>
              {cvResult && (
                <span className="flex items-center gap-1.5 text-xs text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-lg border border-emerald-200 font-medium">
                  <ShieldCheck className="h-3.5 w-3.5" />
                  Zero Leakage Verified
                </span>
              )}
            </div>

            {cvResult ? (
              <div className="space-y-4">
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">CV Mean Accuracy</span>
                    <span className="font-display text-lg font-bold text-slate-900">
                      {(cvResult.val_distribution.mean * 100).toFixed(1)}%
                    </span>
                    <span className="text-[10px] text-slate-500 block">±{(cvResult.val_distribution.std * 100).toFixed(1)}% σ</span>
                  </div>

                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">Train Mean</span>
                    <span className="font-display text-lg font-bold text-slate-900">
                      {(cvResult.train_distribution.mean * 100).toFixed(1)}%
                    </span>
                    <span className="text-[10px] text-slate-500 block">In-sample fit</span>
                  </div>

                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">Generalization Gap</span>
                    <span className="font-display text-lg font-bold text-amber-700">
                      {((cvResult.train_distribution.mean - cvResult.val_distribution.mean) * 100).toFixed(1)}%
                    </span>
                    <span className="text-[10px] text-slate-500 block">Train - Val gap</span>
                  </div>

                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">Folds Evaluated</span>
                    <span className="font-display text-lg font-bold text-blue-700">
                      {cvResult.n_splits}
                    </span>
                    <span className="text-[10px] text-slate-500 block">Partitions</span>
                  </div>
                </div>

                <div className="h-56 w-full pt-2">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={cvResult.folds.map((f) => ({
                        fold: `Fold ${f.fold}`,
                        val: Number((f.val_metric * 100).toFixed(1)),
                        train: Number((f.train_metric * 100).toFixed(1)),
                      }))}
                    >
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                      <XAxis dataKey="fold" stroke="#94a3b8" fontSize={11} />
                      <YAxis stroke="#94a3b8" fontSize={11} domain={[0, 100]} />
                      <Tooltip contentStyle={{ backgroundColor: "#ffffff", borderColor: "#e2e8f0", borderRadius: "12px", fontSize: "12px" }} />
                      <Legend />
                      <Bar dataKey="train" name="Training Fold Metric" fill="#93c5fd" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="val" name="Validation Fold Metric" fill="#10b981" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 font-mono">
                  <b>Methodology:</b> {cvResult.scientific_summary}
                </div>
              </div>
            ) : (
              <div className="h-64 flex flex-col items-center justify-center text-slate-400 text-xs border border-dashed border-slate-200 rounded-xl">
                <Split className="h-8 w-8 mb-2 stroke-1 text-slate-300" />
                <span>Configure folds and click "Run Cross-Validation"</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── WORKSPACE 3: HEAD-TO-HEAD HYPOTHESIS TESTING ──────────────── */}
      {activeTab === "hypo_test" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
              <Scale className="h-4 w-4 text-blue-600" />
              Hypothesis Test Configuration
            </h3>
            <p className="text-xs text-slate-500">
              Rigorous paired statistical comparison evaluating whether observed performance differences between models are statistically significant at α = 0.05.
            </p>

            <div className="space-y-3 text-xs">
              <div>
                <label className="text-[11px] font-semibold text-slate-700 block mb-1">Model A (Candidate)</label>
                <select
                  value={compModelA}
                  onChange={(e) => setCompModelA(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs focus:outline-hidden"
                >
                  <option value="hybrid_arch_a">Architecture A (Quantum Feature Extraction)</option>
                  <option value="hybrid_arch_b">Architecture B (Classical-to-Quantum Bottleneck)</option>
                  <option value="quantum_qsvm">Quantum Kernel SVM (Phase 05.4)</option>
                </select>
              </div>

              <div>
                <label className="text-[11px] font-semibold text-slate-700 block mb-1">Model B (Baseline)</label>
                <select
                  value={compModelB}
                  onChange={(e) => setCompModelB(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs focus:outline-hidden"
                >
                  <option value="classical_logistic">Classical Logistic Regression</option>
                  <option value="classical_svm_rbf">Classical SVM (RBF Kernel)</option>
                  <option value="classical_random_forest">Classical Random Forest (15 Trees)</option>
                </select>
              </div>

              <div>
                <label className="text-[11px] font-semibold text-slate-700 block mb-1">Statistical Test</label>
                <select
                  value={compTestType}
                  onChange={(e) => setCompTestType(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs focus:outline-hidden"
                >
                  <option value="wilcoxon">Wilcoxon Signed-Rank Test (Non-parametric paired)</option>
                  <option value="paired_ttest">Paired Student's t-test (Parametric)</option>
                  <option value="mcnemar">McNemar's Test (Discordance matrix)</option>
                </select>
              </div>

              <div>
                <label className="text-[11px] font-semibold text-slate-700 block mb-1">Multiple Testing Correction</label>
                <select
                  value={compCorrection}
                  onChange={(e) => setCompCorrection(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs focus:outline-hidden"
                >
                  <option value="holm">Holm-Bonferroni (Step-down FWER)</option>
                  <option value="fdr_bh">Benjamini-Hochberg (FDR Control)</option>
                  <option value="bonferroni">Standard Bonferroni (Conservative)</option>
                </select>
              </div>

              <div>
                <div className="flex justify-between text-[11px] font-semibold text-slate-700 mb-1">
                  <span>Number of Paired Evaluations</span>
                  <span className="font-mono text-blue-600">{compEvaluations}</span>
                </div>
                <input
                  type="range"
                  min="5"
                  max="20"
                  step="1"
                  value={compEvaluations}
                  onChange={(e) => setCompEvaluations(parseInt(e.target.value))}
                  className="w-full accent-blue-600"
                />
              </div>

              <button
                onClick={handleRunComparison}
                disabled={executing}
                className="w-full mt-2 flex items-center justify-center gap-2 rounded-xl bg-blue-600 py-2.5 font-bold text-white shadow-2xs hover:bg-blue-700 disabled:bg-slate-300 transition-all text-xs"
              >
                {executing ? (
                  <>
                    <div className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-white border-t-transparent" />
                    <span>Testing Hypothesis...</span>
                  </>
                ) : (
                  <>
                    <Scale className="h-3.5 w-3.5" />
                    <span>Run Statistical Test</span>
                  </>
                )}
              </button>
            </div>
          </div>

          <div className="lg:col-span-2 rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900">
              Hypothesis Test Decision & Effect Size
            </h3>

            {compResult ? (
              <div className="space-y-4">
                {compResult.results.map((res, idx) => (
                  <div key={idx} className="p-4 rounded-xl border border-slate-200 bg-slate-50/50 space-y-3">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="font-mono font-bold text-xs uppercase text-slate-700">
                          {res.test_type.toUpperCase()} TEST
                        </span>
                        <span
                          className={cn(
                            "rounded-md px-2 py-0.5 text-[10px] font-bold uppercase",
                            res.significant_at_alpha
                              ? "bg-emerald-100 text-emerald-800 border border-emerald-200"
                              : "bg-slate-200 text-slate-700"
                          )}
                        >
                          {res.significant_at_alpha ? "Statistically Significant (p < 0.05)" : "No Significant Difference (p ≥ 0.05)"}
                        </span>
                      </div>
                      <span className="font-mono text-xs font-bold text-blue-700">
                        p = {res.p_value.toFixed(4)}
                      </span>
                    </div>

                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                      <div>
                        <span className="text-[10px] text-slate-500 block">{compResult.model_a} Mean</span>
                        <span className="font-display text-base font-bold text-slate-900">
                          {(res.model_a_mean * 100).toFixed(1)}%
                        </span>
                      </div>
                      <div>
                        <span className="text-[10px] text-slate-500 block">{compResult.model_b} Mean</span>
                        <span className="font-display text-base font-bold text-slate-900">
                          {(res.model_b_mean * 100).toFixed(1)}%
                        </span>
                      </div>
                      <div>
                        <span className="text-[10px] text-slate-500 block">Mean Difference</span>
                        <span className="font-display text-base font-bold text-slate-900">
                          {(res.mean_difference * 100).toFixed(2)}%
                        </span>
                      </div>
                      <div>
                        <span className="text-[10px] text-slate-500 block">Effect Size ({res.effect_size_name})</span>
                        <span className="font-display text-base font-bold text-indigo-700">
                          {res.effect_size_value.toFixed(3)}
                        </span>
                      </div>
                    </div>

                    {res.sample_size_warning && (
                      <div className="p-2 rounded-lg bg-amber-50 border border-amber-200 text-[11px] text-amber-800">
                        {res.sample_size_warning}
                      </div>
                    )}
                  </div>
                ))}

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 font-mono">
                  <b>Scientific Interpretation:</b> {compResult.scientific_interpretation}
                </div>
              </div>
            ) : (
              <div className="h-64 flex flex-col items-center justify-center text-slate-400 text-xs border border-dashed border-slate-200 rounded-xl">
                <Scale className="h-8 w-8 mb-2 stroke-1 text-slate-300" />
                <span>Select models and run hypothesis test to view p-values and effect sizes</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── WORKSPACE 4: HILBERT SPACE KERNEL CONCENTRATION ────────────── */}
      {activeTab === "kernel_conc" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-amber-600" />
              Exponential Concentration Diagnostics
            </h3>
            <p className="text-xs text-slate-500">
              Evaluates whether quantum kernel matrices concentrate exponentially toward identity as qubit count grows ($n \in [2, 3, 4]$), causing vanishing generalization.
            </p>

            <div className="space-y-3 text-xs">
              <div>
                <label className="text-[11px] font-semibold text-slate-700 block mb-1">Dataset</label>
                <select
                  value={kernelDataset}
                  onChange={(e) => setKernelDataset(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs focus:outline-hidden"
                >
                  <option value="moons">Two Moons (Benchmark)</option>
                  <option value="pune_land_suitability">Pune Land Suitability (Real Estate)</option>
                </select>
              </div>

              <div>
                <div className="flex justify-between text-[11px] font-semibold text-slate-700 mb-1">
                  <span>Sample Size</span>
                  <span className="font-mono text-amber-600">{kernelSamples}</span>
                </div>
                <input
                  type="range"
                  min="10"
                  max="40"
                  step="5"
                  value={kernelSamples}
                  onChange={(e) => setKernelSamples(parseInt(e.target.value))}
                  className="w-full accent-amber-600"
                />
              </div>

              <button
                onClick={handleRunKernelAnalysis}
                disabled={executing}
                className="w-full mt-2 flex items-center justify-center gap-2 rounded-xl bg-amber-600 py-2.5 font-bold text-white shadow-2xs hover:bg-amber-700 disabled:bg-slate-300 transition-all text-xs"
              >
                {executing ? (
                  <>
                    <div className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-white border-t-transparent" />
                    <span>Evaluating Kernel Matrices...</span>
                  </>
                ) : (
                  <>
                    <Play className="h-3.5 w-3.5 fill-white" />
                    <span>Analyze Kernel Scaling</span>
                  </>
                )}
              </button>
            </div>
          </div>

          <div className="lg:col-span-2 rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-sm font-bold text-slate-900">
                Off-Diagonal Variance & Effective Rank
              </h3>
              {kernelResult && (
                <span
                  className={cn(
                    "text-xs px-2.5 py-1 rounded-lg border font-bold uppercase",
                    kernelResult.risk_level === "Low"
                      ? "bg-emerald-50 text-emerald-800 border-emerald-200"
                      : "bg-amber-50 text-amber-800 border-amber-200"
                  )}
                >
                  Risk: {kernelResult.risk_level}
                </span>
              )}
            </div>

            {kernelResult ? (
              <div className="space-y-4">
                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={kernelResult.measurements.map((m) => ({
                        config: `${m.feature_map.toUpperCase()} (${m.qubits}Q, D${m.depth})`,
                        variance: Number((m.off_diagonal_variance * 1000).toFixed(2)),
                        rank: Number(m.effective_rank.toFixed(2)),
                      }))}
                    >
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                      <XAxis dataKey="config" stroke="#94a3b8" fontSize={10} />
                      <YAxis stroke="#94a3b8" fontSize={11} />
                      <Tooltip contentStyle={{ backgroundColor: "#ffffff", borderColor: "#e2e8f0", borderRadius: "12px", fontSize: "12px" }} />
                      <Legend />
                      <Bar dataKey="variance" name="Off-Diagonal Var (×10⁻³)" fill="#f59e0b" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="rank" name="Effective Rank" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 font-mono">
                  <b>Concentration Scaling Analysis:</b> {kernelResult.concentration_scaling_analysis}
                </div>
              </div>
            ) : (
              <div className="h-64 flex flex-col items-center justify-center text-slate-400 text-xs border border-dashed border-slate-200 rounded-xl">
                <Sparkles className="h-8 w-8 mb-2 stroke-1 text-slate-300" />
                <span>Execute kernel scaling analysis to inspect Hilbert space concentration</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── WORKSPACE 5: BARREN PLATEAU TRAINABILITY ───────────────────── */}
      {activeTab === "barren_plateau" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
              <Gauge className="h-4 w-4 text-violet-600" />
              Barren Plateau Diagnostics
            </h3>
            <p className="text-xs text-slate-500">
              Measures gradient variance decay Var[∂θ⟨O⟩] across Haar-random parameter samplings to assess circuit trainability.
            </p>

            <div className="space-y-3 text-xs">
              <div>
                <div className="flex justify-between text-[11px] font-semibold text-slate-700 mb-1">
                  <span>Parameter Samplings</span>
                  <span className="font-mono text-violet-600">{bpSamples}</span>
                </div>
                <input
                  type="range"
                  min="5"
                  max="30"
                  step="5"
                  value={bpSamples}
                  onChange={(e) => setBpSamples(parseInt(e.target.value))}
                  className="w-full accent-violet-600"
                />
              </div>

              <button
                onClick={handleRunBarrenPlateau}
                disabled={executing}
                className="w-full mt-2 flex items-center justify-center gap-2 rounded-xl bg-violet-600 py-2.5 font-bold text-white shadow-2xs hover:bg-violet-700 disabled:bg-slate-300 transition-all text-xs"
              >
                {executing ? (
                  <>
                    <div className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-white border-t-transparent" />
                    <span>Sampling Gradients...</span>
                  </>
                ) : (
                  <>
                    <Play className="h-3.5 w-3.5 fill-white" />
                    <span>Run Trainability Diagnostics</span>
                  </>
                )}
              </button>
            </div>
          </div>

          <div className="lg:col-span-2 rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-sm font-bold text-slate-900">
                Observed Gradient Variance Scaling
              </h3>
              {bpResult && (
                <span className="text-xs px-2.5 py-1 rounded-lg border font-bold uppercase bg-violet-50 text-violet-800 border-violet-200">
                  Risk: {bpResult.barren_plateau_risk}
                </span>
              )}
            </div>

            {bpResult ? (
              <div className="space-y-4">
                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">Theoretical Slope</span>
                    <span className="font-mono text-sm font-bold text-slate-700">
                      {bpResult.theoretical_slope.toFixed(4)} (-ln 2)
                    </span>
                  </div>
                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">Observed Slope</span>
                    <span className="font-mono text-sm font-bold text-violet-700">
                      {bpResult.observed_slope.toFixed(4)}
                    </span>
                  </div>
                </div>

                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart
                      data={bpResult.data_points.map((pt) => ({
                        name: `${pt.ansatz.substring(0, 4)} ${pt.qubits}Q-D${pt.depth}`,
                        logVar: Number(pt.log_variance.toFixed(2)),
                        var: Number((pt.gradient_variance * 1000).toFixed(3)),
                      }))}
                    >
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                      <XAxis dataKey="name" stroke="#94a3b8" fontSize={10} />
                      <YAxis stroke="#94a3b8" fontSize={11} />
                      <Tooltip contentStyle={{ backgroundColor: "#ffffff", borderColor: "#e2e8f0", borderRadius: "12px", fontSize: "12px" }} />
                      <Legend />
                      <Line type="monotone" dataKey="logVar" name="Log Variance ln(Var)" stroke="#8b5cf6" strokeWidth={2} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 font-mono">
                  <b>Trainability Assessment:</b> {bpResult.trainability_assessment}
                </div>
              </div>
            ) : (
              <div className="h-64 flex flex-col items-center justify-center text-slate-400 text-xs border border-dashed border-slate-200 rounded-xl">
                <Gauge className="h-8 w-8 mb-2 stroke-1 text-slate-300" />
                <span>Run barren plateau diagnostics to observe gradient scaling</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── WORKSPACE 6: NOISE & FINITE SHOTS ──────────────────────────── */}
      {activeTab === "noise" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
              <Zap className="h-4 w-4 text-emerald-600" />
              Noise Channel Profiler
            </h3>
            <p className="text-xs text-slate-500">
              Evaluates model degradation under Qiskit Aer noise models (depolarizing, bit-flip, and readout errors) across variable shot budgets.
            </p>

            <div className="space-y-3 text-xs">
              <div>
                <label className="text-[11px] font-semibold text-slate-700 block mb-1">Dataset</label>
                <select
                  value={noiseDataset}
                  onChange={(e) => setNoiseDataset(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs focus:outline-hidden"
                >
                  <option value="moons">Two Moons (Benchmark)</option>
                  <option value="pune_land_suitability">Pune Land Suitability</option>
                </select>
              </div>

              <button
                onClick={handleRunNoiseAnalysis}
                disabled={executing}
                className="w-full mt-2 flex items-center justify-center gap-2 rounded-xl bg-emerald-600 py-2.5 font-bold text-white shadow-2xs hover:bg-emerald-700 disabled:bg-slate-300 transition-all text-xs"
              >
                {executing ? (
                  <>
                    <div className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-white border-t-transparent" />
                    <span>Simulating Aer Noise...</span>
                  </>
                ) : (
                  <>
                    <Play className="h-3.5 w-3.5 fill-white" />
                    <span>Run Noise Robustness Study</span>
                  </>
                )}
              </button>
            </div>
          </div>

          <div className="lg:col-span-2 rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-sm font-bold text-slate-900">
                Accuracy Degradation Under Simulated Error
              </h3>
              {noiseResult && (
                <span className="text-xs px-2.5 py-1 rounded-lg border font-bold uppercase bg-emerald-50 text-emerald-800 border-emerald-200">
                  Rating: {noiseResult.robustness_rating}
                </span>
              )}
            </div>

            {noiseResult ? (
              <div className="space-y-4">
                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={noiseResult.evaluations.map((ev) => ({
                        channel: `${ev.noise_type.replace("_", " ")} (${(ev.noise_strength * 100).toFixed(0)}%)`,
                        acc: Number((ev.test_accuracy * 100).toFixed(1)),
                        deg: Number((ev.accuracy_degradation * 100).toFixed(1)),
                      }))}
                    >
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                      <XAxis dataKey="channel" stroke="#94a3b8" fontSize={10} />
                      <YAxis stroke="#94a3b8" fontSize={11} domain={[0, 100]} />
                      <Tooltip contentStyle={{ backgroundColor: "#ffffff", borderColor: "#e2e8f0", borderRadius: "12px", fontSize: "12px" }} />
                      <Legend />
                      <Bar dataKey="acc" name="Noisy Accuracy (%)" fill="#10b981" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 font-mono">
                  <b>Robustness Summary:</b> {noiseResult.scientific_summary}
                </div>
              </div>
            ) : (
              <div className="h-64 flex flex-col items-center justify-center text-slate-400 text-xs border border-dashed border-slate-200 rounded-xl">
                <Zap className="h-8 w-8 mb-2 stroke-1 text-slate-300" />
                <span>Simulate Aer noise channels to observe physical degradation</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── WORKSPACE 7: ABLATION STUDIES ──────────────────────────────── */}
      {activeTab === "ablation" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
              <Sliders className="h-4 w-4 text-blue-600" />
              Controlled Factor Ablation
            </h3>
            <p className="text-xs text-slate-500">
              One-factor-at-a-time (OFAT) isolation to verify whether the quantum component genuinely contributes to predictive performance or is redundant.
            </p>

            <div className="space-y-3 text-xs">
              <div>
                <label className="text-[11px] font-semibold text-slate-700 block mb-1">Ablation Factor</label>
                <select
                  value={ablationFactor}
                  onChange={(e) => setAblationFactor(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs focus:outline-hidden"
                >
                  <option value="quantum_layer">Quantum vs Classical Replacement</option>
                  <option value="circuit_depth">Circuit Depth (Layers 1 vs 2)</option>
                  <option value="feature_map">Feature Map (ZZ vs Angle)</option>
                </select>
              </div>

              <button
                onClick={handleRunAblation}
                disabled={executing}
                className="w-full mt-2 flex items-center justify-center gap-2 rounded-xl bg-blue-600 py-2.5 font-bold text-white shadow-2xs hover:bg-blue-700 disabled:bg-slate-300 transition-all text-xs"
              >
                {executing ? (
                  <>
                    <div className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-white border-t-transparent" />
                    <span>Evaluating Variants...</span>
                  </>
                ) : (
                  <>
                    <Play className="h-3.5 w-3.5 fill-white" />
                    <span>Run Ablation Study</span>
                  </>
                )}
              </button>
            </div>
          </div>

          <div className="lg:col-span-2 rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900">
              Component Contribution vs Baseline
            </h3>

            {ablationResult ? (
              <div className="space-y-4">
                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={ablationResult.variants.map((v) => ({
                        name: v.variant_name,
                        test: Number((v.test_metric * 100).toFixed(1)),
                        delta: Number((v.delta_from_baseline * 100).toFixed(2)),
                      }))}
                    >
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                      <XAxis dataKey="name" stroke="#94a3b8" fontSize={10} />
                      <YAxis stroke="#94a3b8" fontSize={11} domain={[0, 100]} />
                      <Tooltip contentStyle={{ backgroundColor: "#ffffff", borderColor: "#e2e8f0", borderRadius: "12px", fontSize: "12px" }} />
                      <Legend />
                      <Bar dataKey="test" name="Accuracy (%)" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 font-mono">
                  <b>Component Importance Verdict:</b> {ablationResult.component_importance_verdict}
                </div>
              </div>
            ) : (
              <div className="h-64 flex flex-col items-center justify-center text-slate-400 text-xs border border-dashed border-slate-200 rounded-xl">
                <Sliders className="h-8 w-8 mb-2 stroke-1 text-slate-300" />
                <span>Run ablation to isolate individual component contributions</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── WORKSPACE 8: LEARNING CURVES & SAMPLE COMPLEXITY ───────────── */}
      {activeTab === "learning_curves" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
              <TrendingUp className="h-4 w-4 text-blue-600" />
              Sample Complexity Profiler
            </h3>
            <p className="text-xs text-slate-500">
              Profiles generalization trajectories across variable training set fractions (25% to 100%) to test sample efficiency.
            </p>

            <div className="space-y-3 text-xs">
              <div>
                <label className="text-[11px] font-semibold text-slate-700 block mb-1">Dataset</label>
                <select
                  value={lcDataset}
                  onChange={(e) => setLcDataset(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs focus:outline-hidden"
                >
                  <option value="moons">Two Moons (Benchmark)</option>
                  <option value="pune_land_suitability">Pune Land Suitability</option>
                </select>
              </div>

              <div>
                <div className="flex justify-between text-[11px] font-semibold text-slate-700 mb-1">
                  <span>Max Samples</span>
                  <span className="font-mono text-blue-600">{lcMaxSamples}</span>
                </div>
                <input
                  type="range"
                  min="20"
                  max="60"
                  step="5"
                  value={lcMaxSamples}
                  onChange={(e) => setLcMaxSamples(parseInt(e.target.value))}
                  className="w-full accent-blue-600"
                />
              </div>

              <button
                onClick={handleRunLearningCurves}
                disabled={executing}
                className="w-full mt-2 flex items-center justify-center gap-2 rounded-xl bg-blue-600 py-2.5 font-bold text-white shadow-2xs hover:bg-blue-700 disabled:bg-slate-300 transition-all text-xs"
              >
                {executing ? (
                  <>
                    <div className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-white border-t-transparent" />
                    <span>Evaluating Trajectories...</span>
                  </>
                ) : (
                  <>
                    <Play className="h-3.5 w-3.5 fill-white" />
                    <span>Generate Learning Curves</span>
                  </>
                )}
              </button>
            </div>
          </div>

          <div className="lg:col-span-2 rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900">
              Sample Efficiency Trajectory
            </h3>

            {lcResult ? (
              <div className="space-y-4">
                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart
                      data={[0.25, 0.5, 0.75, 1.0].map((frac) => {
                        const ptQ = lcResult.points.find((p) => p.model_family === "hybrid_arch_a" && p.fraction === frac);
                        const ptC = lcResult.points.find((p) => p.model_family === "classical_logistic" && p.fraction === frac);
                        return {
                          fraction: `${(frac * 100).toFixed(0)}%`,
                          quantum: ptQ ? Number((ptQ.val_score_mean * 100).toFixed(1)) : 0,
                          classical: ptC ? Number((ptC.val_score_mean * 100).toFixed(1)) : 0,
                        };
                      })}
                    >
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                      <XAxis dataKey="fraction" stroke="#94a3b8" fontSize={11} />
                      <YAxis stroke="#94a3b8" fontSize={11} domain={[40, 100]} />
                      <Tooltip contentStyle={{ backgroundColor: "#ffffff", borderColor: "#e2e8f0", borderRadius: "12px", fontSize: "12px" }} />
                      <Legend />
                      <Line type="monotone" dataKey="quantum" name="Hybrid Architecture A" stroke="#2563eb" strokeWidth={2} />
                      <Line type="monotone" dataKey="classical" name="Classical Logistic" stroke="#64748b" strokeWidth={2} strokeDasharray="4 4" />
                    </LineChart>
                  </ResponsiveContainer>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 font-mono">
                  <b>Generalization Gap Analysis:</b> {lcResult.generalization_gap_analysis}
                </div>
              </div>
            ) : (
              <div className="h-64 flex flex-col items-center justify-center text-slate-400 text-xs border border-dashed border-slate-200 rounded-xl">
                <TrendingUp className="h-8 w-8 mb-2 stroke-1 text-slate-300" />
                <span>Generate learning curves to compare sample efficiency trajectories</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── WORKSPACE 9: RESOURCE PROFILING ────────────────────────────── */}
      {activeTab === "resources" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
              <Cpu className="h-4 w-4 text-blue-600" />
              Resource Profiling Parameters
            </h3>
            <p className="text-xs text-slate-500">
              Profiles classical simulation runtime (ms), quantum circuit gate counts, and statevector memory footprints (2ⁿ × 16 bytes).
            </p>

            <div className="space-y-3 text-xs">
              <div>
                <div className="flex justify-between text-[11px] font-semibold text-slate-700 mb-1">
                  <span>Qubit Count (n)</span>
                  <span className="font-mono text-blue-600">{resQubits} Qubits</span>
                </div>
                <input
                  type="range"
                  min="2"
                  max="6"
                  step="1"
                  value={resQubits}
                  onChange={(e) => setResQubits(parseInt(e.target.value))}
                  className="w-full accent-blue-600"
                />
              </div>

              <div>
                <div className="flex justify-between text-[11px] font-semibold text-slate-700 mb-1">
                  <span>Circuit Depth (L)</span>
                  <span className="font-mono text-blue-600">{resLayers} Layers</span>
                </div>
                <input
                  type="range"
                  min="1"
                  max="4"
                  step="1"
                  value={resLayers}
                  onChange={(e) => setResLayers(parseInt(e.target.value))}
                  className="w-full accent-blue-600"
                />
              </div>

              <button
                onClick={handleRunResourceAnalysis}
                disabled={executing}
                className="w-full mt-2 flex items-center justify-center gap-2 rounded-xl bg-blue-600 py-2.5 font-bold text-white shadow-2xs hover:bg-blue-700 disabled:bg-slate-300 transition-all text-xs"
              >
                {executing ? (
                  <>
                    <div className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-white border-t-transparent" />
                    <span>Benchmarking Resources...</span>
                  </>
                ) : (
                  <>
                    <Play className="h-3.5 w-3.5 fill-white" />
                    <span>Profile Computational Resources</span>
                  </>
                )}
              </button>
            </div>
          </div>

          <div className="lg:col-span-2 rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900">
              Measured Runtime & Circuit Complexity
            </h3>

            {resourceResult ? (
              <div className="space-y-4">
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs border border-slate-200 rounded-xl overflow-hidden">
                    <thead className="bg-slate-50 text-slate-600 border-b border-slate-200 text-[10px] uppercase font-bold">
                      <tr>
                        <th className="p-2.5">Model</th>
                        <th className="p-2.5">Samples</th>
                        <th className="p-2.5">Fit Time (ms)</th>
                        <th className="p-2.5">Qubits</th>
                        <th className="p-2.5">Circuit Depth</th>
                        <th className="p-2.5">Gate Count</th>
                        <th className="p-2.5">Memory (Bytes)</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 font-mono">
                      {resourceResult.points.map((pt, idx) => (
                        <tr key={idx} className="hover:bg-slate-50/50">
                          <td className="p-2.5 font-bold text-slate-900">{pt.model_family}</td>
                          <td className="p-2.5">{pt.sample_count}</td>
                          <td className="p-2.5 text-blue-600">{pt.measured_fit_time_ms.toFixed(1)}</td>
                          <td className="p-2.5">{pt.qubits_allocated}</td>
                          <td className="p-2.5">{pt.circuit_depth}</td>
                          <td className="p-2.5">{pt.total_gates}</td>
                          <td className="p-2.5 text-slate-500">{pt.estimated_statevector_bytes}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 font-mono">
                  <b>Complexity Summary:</b> {resourceResult.computational_complexity_summary}
                </div>
              </div>
            ) : (
              <div className="h-64 flex flex-col items-center justify-center text-slate-400 text-xs border border-dashed border-slate-200 rounded-xl">
                <Cpu className="h-8 w-8 mb-2 stroke-1 text-slate-300" />
                <span>Profile resources to measure statevector memory and runtime</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── WORKSPACE 10: EXPERIMENT REGISTRY & SCIENTIFIC AUDIT REPORTS ─ */}
      {activeTab === "registry" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
                <FileText className="h-4 w-4 text-blue-600" />
                Audit Registry ({experiments.length})
              </h3>
              <button
                onClick={loadInitialData}
                className="text-xs text-blue-600 hover:text-blue-700 font-medium"
              >
                Refresh
              </button>
            </div>
            <p className="text-xs text-slate-500">
              Deterministic, cryptographically hashed (SHA-256) research records and publication-ready audit reports.
            </p>

            <div className="space-y-2 max-h-96 overflow-y-auto pr-1">
              {experiments.map((exp) => (
                <div
                  key={exp.experiment_id}
                  onClick={() => handleInspectReport(exp.experiment_id)}
                  className="p-3 rounded-xl border border-slate-200 hover:border-blue-300 bg-slate-50/50 hover:bg-blue-50/30 cursor-pointer transition-all text-xs space-y-1"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono font-bold text-blue-700 text-[11px]">
                      {exp.experiment_type.toUpperCase()}
                    </span>
                    <span className="text-[10px] text-slate-400 font-mono">
                      {new Date(exp.timestamp * 1000).toLocaleTimeString()}
                    </span>
                  </div>
                  <div className="text-slate-800 font-medium truncate">
                    {exp.dataset_name} ({exp.sample_count} samples)
                  </div>
                  <div className="text-[10px] font-mono text-slate-500 truncate">
                    Hash: {exp.reproducibility_hash ? exp.reproducibility_hash.substring(0, 16) : exp.experiment_id}...
                  </div>
                </div>
              ))}

              {experiments.length === 0 && (
                <div className="text-center py-8 text-slate-400 text-xs">
                  No experiments recorded yet. Execute any study above to generate audit logs.
                </div>
              )}
            </div>
          </div>

          <div className="lg:col-span-2 rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900">
              Publication-Grade Scientific Report (15 Sections)
            </h3>

            {loadingReport ? (
              <div className="h-64 flex flex-col items-center justify-center text-slate-400 text-xs">
                <div className="h-6 w-6 animate-spin rounded-full border-2 border-blue-600 border-t-transparent mb-2" />
                <span>Loading formatted scientific report...</span>
              </div>
            ) : selectedReport ? (
              <div className="space-y-4 text-xs max-h-[600px] overflow-y-auto pr-2">
                <div className="border-b border-slate-200 pb-3">
                  <h4 className="font-display text-base font-bold text-slate-900">{selectedReport.title}</h4>
                  <div className="mt-1 flex flex-wrap gap-2 text-[11px] font-mono text-slate-500">
                    <span>ID: {selectedReport.experiment_id}</span>
                    <span>•</span>
                    <span>Created: {selectedReport.created_at}</span>
                    <span>•</span>
                    <span className="text-blue-700">SHA-256: {selectedReport.reproducibility_hash.substring(0, 24)}...</span>
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50 space-y-1">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">1. Research Question</span>
                    <p className="text-slate-800">{selectedReport.research_question}</p>
                  </div>
                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50 space-y-1">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">2. Hypothesis</span>
                    <p className="text-slate-800">{selectedReport.hypothesis}</p>
                  </div>
                </div>

                <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50 space-y-1">
                  <span className="text-[10px] uppercase font-bold text-slate-500 block">3. Experimental Methodology</span>
                  <p className="text-slate-800">{selectedReport.experimental_methodology}</p>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50 space-y-1">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">Dataset Provenance</span>
                    <span className="font-mono text-slate-800">{selectedReport.dataset_provenance}</span>
                  </div>
                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50 space-y-1">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">Simulation Backend</span>
                    <span className="font-mono text-slate-800">{selectedReport.simulation_backend}</span>
                  </div>
                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50 space-y-1">
                    <span className="text-[10px] uppercase font-bold text-slate-500 block">Seeds Used</span>
                    <span className="font-mono text-slate-800">{selectedReport.seeds_used.join(", ")}</span>
                  </div>
                </div>

                <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/50 space-y-2">
                  <span className="text-[10px] uppercase font-bold text-slate-500 block">Documented Limitations & Scope</span>
                  <ul className="list-disc pl-4 space-y-0.5 text-slate-700">
                    {selectedReport.limitations.map((lim, i) => (
                      <li key={i}>{lim}</li>
                    ))}
                  </ul>
                </div>

                <div className="p-3 rounded-xl bg-blue-50/50 border border-blue-200 text-blue-900 space-y-1">
                  <span className="text-[10px] uppercase font-bold text-blue-800 block">Scientific Conclusion</span>
                  <p className="leading-relaxed">{selectedReport.conclusion}</p>
                </div>
              </div>
            ) : (
              <div className="h-64 flex flex-col items-center justify-center text-slate-400 text-xs border border-dashed border-slate-200 rounded-xl">
                <FileText className="h-8 w-8 mb-2 stroke-1 text-slate-300" />
                <span>Select an experiment from the registry to inspect its 15-section scientific report</span>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
