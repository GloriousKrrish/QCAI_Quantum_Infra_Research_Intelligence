import { useState, useEffect, useCallback } from "react";
import {
  Layers,
  Cpu,
  Sparkles,
  Play,
  RotateCcw,
  Sliders,
  Scale,
  Activity,
  FileCode,
  Building2,
  TrendingUp,
  AlertTriangle,
  CheckCircle2,
  ArrowRight,
  ShieldCheck,
  Zap,
  ListOrdered,
  Gauge,
  Box,
  Split,
  Binary,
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
  getHybridHealth,
  getHybridArchitectures,
  estimateHybridResources,
  trainHybridModel,
  predictHybridModel,
  runTransferLearning,
  runHybridBenchmark,
  getHybridExperiments,
  type HybridHealthResponse,
  type ArchitectureCatalogResponse,
  type ResourceEstimateResponse,
  type HybridTrainResponse,
  type HybridPredictResponse,
  type TransferLearningResponse,
  type HybridBenchmarkResponse,
  type HybridExperimentSummary,
} from "../../lib/api";

type HybridTabMode = "builder" | "training" | "transfer" | "benchmark" | "domain" | "ledger";

interface DomainScenarioMeta {
  id: string;
  name: string;
  task: string;
  provenance: string;
  features: number;
  description: string;
}

const DOMAIN_SCENARIOS: DomainScenarioMeta[] = [
  {
    id: "pune_land_suitability",
    name: "Pune Urban Land Suitability",
    task: "binary_classification",
    provenance: "SYNTHETIC",
    features: 4,
    description: "Evaluates urban parcel feasibility across FSI utilization, groundwater table depth, frontage, and metro transit proximity.",
  },
  {
    id: "infrastructure_risk",
    name: "Infrastructure Multi-Hazard Vulnerability",
    task: "multiclass_classification",
    provenance: "SYNTHETIC",
    features: 4,
    description: "Multi-hazard triage (Low, Moderate, High) across seismic ground acceleration, flood recurrence, and soil shear.",
  },
  {
    id: "property_investment",
    name: "Commercial Property ROI Opportunity",
    task: "binary_classification",
    provenance: "SYNTHETIC",
    features: 4,
    description: "Commercial asset acquisition opportunity model based on rental yields, 5-year growth rates, and occupancy levels.",
  },
];

export default function HybridQuantumLearningLab() {
  const [activeTab, setActiveTab] = useState<HybridTabMode>("builder");

  // Health & Catalog State
  const [health, setHealth] = useState<HybridHealthResponse | null>(null);
  const [catalog, setCatalog] = useState<ArchitectureCatalogResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Architecture Builder & Resource Estimator State
  const [selectedArch, setSelectedArch] = useState<string>("classical_to_quantum");
  const [builderQubits, setBuilderQubits] = useState<number>(4);
  const [builderLayers, setBuilderLayers] = useState<number>(1);
  const [builderSamples, setBuilderSamples] = useState<number>(60);
  const [builderIter, setBuilderIter] = useState<number>(30);
  const [resourceEstimate, setResourceEstimate] = useState<ResourceEstimateResponse | null>(null);
  const [isEstimating, setIsEstimating] = useState<boolean>(false);

  // Training Console State
  const [trainDataset, setTrainDataset] = useState<string>("moons");
  const [trainSamples, setTrainSamples] = useState<number>(50);
  const [trainOptimizer, setTrainOptimizer] = useState<string>("Adam");
  const [trainLR, setTrainLR] = useState<number>(0.03);
  const [trainMaxIter, setTrainMaxIter] = useState<number>(35);
  const [trainResult, setTrainResult] = useState<HybridTrainResponse | null>(null);
  const [isTraining, setIsTraining] = useState<boolean>(false);

  // Inference Sandbox State
  const [sandboxInput, setSandboxInput] = useState<string>("0.4, 0.6");
  const [sandboxResult, setSandboxResult] = useState<HybridPredictResponse | null>(null);
  const [isPredicting, setIsPredicting] = useState<boolean>(false);

  // Transfer Learning State
  const [transferSource, setTransferSource] = useState<string>("moons");
  const [transferTarget, setTransferTarget] = useState<string>("pune_land_suitability");
  const [transferClassifier, setTransferClassifier] = useState<string>("logistic_regression");
  const [transferResult, setTransferResult] = useState<TransferLearningResponse | null>(null);
  const [isTransferring, setIsTransferring] = useState<boolean>(false);

  // Benchmark Studio State
  const [benchmarkDataset, setBenchmarkDataset] = useState<string>("moons");
  const [benchmarkSamples, setBenchmarkSamples] = useState<number>(40);
  const [benchmarkResult, setBenchmarkResult] = useState<HybridBenchmarkResponse | null>(null);
  const [isBenchmarking, setIsBenchmarking] = useState<boolean>(false);

  // Experiment Ledger State
  const [experiments, setExperiments] = useState<HybridExperimentSummary[]>([]);
  const [loadingLedger, setLoadingLedger] = useState<boolean>(false);

  // Load initial health and catalog
  const loadInitialData = useCallback(async () => {
    setErrorMsg(null);
    try {
      const [hData, cData] = await Promise.all([getHybridHealth(), getHybridArchitectures()]);
      setHealth(hData);
      setCatalog(cData);
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "Failed to connect to Hybrid QML backend.");
    }
  }, []);

  useEffect(() => {
    loadInitialData();
  }, [loadInitialData]);

  // Handle Pre-Flight Resource Estimation
  const handleEstimateResources = async () => {
    setIsEstimating(true);
    setErrorMsg(null);
    try {
      const res = await estimateHybridResources({
        architecture_type: selectedArch,
        input_dim: builderQubits,
        output_dim: 2,
        sample_count: builderSamples,
        max_iter: builderIter,
      });
      setResourceEstimate(res);
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "Resource estimation failed.");
    } finally {
      setIsEstimating(false);
    }
  };

  // Handle Hybrid Training
  const handleTrainModel = async () => {
    setIsTraining(true);
    setErrorMsg(null);
    try {
      const res = await trainHybridModel({
        architecture_type: selectedArch,
        dataset_name: trainDataset,
        num_samples: trainSamples,
        optimizer: trainOptimizer,
        learning_rate: trainLR,
        max_iter: trainMaxIter,
        test_split: 0.25,
      });
      setTrainResult(res);
      fetchExperiments();
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "Hybrid training failed.");
    } finally {
      setIsTraining(false);
    }
  };

  // Handle Sandbox Predict
  const handlePredictSandbox = async () => {
    setIsPredicting(true);
    setErrorMsg(null);
    try {
      const coords = sandboxInput.split(",").map((v) => parseFloat(v.trim())).filter((v) => !isNaN(v));
      if (coords.length === 0) throw new Error("Please enter valid comma-separated coordinates.");

      const res = await predictHybridModel({
        features: [coords],
      });
      setSandboxResult(res);
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "Prediction failed.");
    } finally {
      setIsPredicting(false);
    }
  };

  // Handle Quantum Transfer Learning
  const handleRunTransfer = async () => {
    setIsTransferring(true);
    setErrorMsg(null);
    try {
      const res = await runTransferLearning({
        source_dataset: transferSource,
        target_dataset: transferTarget,
        downstream_classifier: transferClassifier,
        freeze_quantum_layers: true,
      });
      setTransferResult(res);
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "Transfer learning failed.");
    } finally {
      setIsTransferring(false);
    }
  };

  // Handle Benchmark Run
  const handleRunBenchmark = async () => {
    setIsBenchmarking(true);
    setErrorMsg(null);
    try {
      const res = await runHybridBenchmark({
        dataset_name: benchmarkDataset,
        task_type: "binary_classification",
        num_samples: benchmarkSamples,
      });
      setBenchmarkResult(res);
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "Benchmark failed.");
    } finally {
      setIsBenchmarking(false);
    }
  };

  // Fetch Experiment Ledger
  const fetchExperiments = async () => {
    setLoadingLedger(true);
    try {
      const list = await getHybridExperiments(20);
      setExperiments(list);
    } catch (err) {
      console.error("Failed to fetch experiments:", err);
    } finally {
      setLoadingLedger(false);
    }
  };

  useEffect(() => {
    if (activeTab === "ledger") {
      fetchExperiments();
    }
  }, [activeTab]);

  return (
    <div className="space-y-6">
      {/* ── Sub-Navigation Bar ─────────────────────────────────────────── */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200/80 pb-3">
        <div className="flex flex-wrap items-center gap-1.5 text-xs font-medium">
          <button
            onClick={() => setActiveTab("builder")}
            className={cn(
              "flex items-center gap-1.5 rounded-xl px-3 py-2 transition-all font-semibold",
              activeTab === "builder"
                ? "bg-slate-900 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
            )}
          >
            <Layers className="h-3.5 w-3.5 text-indigo-400" />
            Architecture Builder & Estimator
          </button>
          <button
            onClick={() => setActiveTab("training")}
            className={cn(
              "flex items-center gap-1.5 rounded-xl px-3 py-2 transition-all font-semibold",
              activeTab === "training"
                ? "bg-slate-900 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
            )}
          >
            <Sparkles className="h-3.5 w-3.5 text-amber-400" />
            Hybrid Training Console
          </button>
          <button
            onClick={() => setActiveTab("transfer")}
            className={cn(
              "flex items-center gap-1.5 rounded-xl px-3 py-2 transition-all font-semibold",
              activeTab === "transfer"
                ? "bg-slate-900 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
            )}
          >
            <Split className="h-3.5 w-3.5 text-purple-400" />
            Quantum Transfer Learning
          </button>
          <button
            onClick={() => setActiveTab("benchmark")}
            className={cn(
              "flex items-center gap-1.5 rounded-xl px-3 py-2 transition-all font-semibold",
              activeTab === "benchmark"
                ? "bg-slate-900 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
            )}
          >
            <Scale className="h-3.5 w-3.5 text-blue-400" />
            10-Model Comparative Benchmark
          </button>
          <button
            onClick={() => setActiveTab("domain")}
            className={cn(
              "flex items-center gap-1.5 rounded-xl px-3 py-2 transition-all font-semibold",
              activeTab === "domain"
                ? "bg-slate-900 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
            )}
          >
            <Building2 className="h-3.5 w-3.5 text-rose-400" />
            Real Estate Domain Showcase
          </button>
          <button
            onClick={() => setActiveTab("ledger")}
            className={cn(
              "flex items-center gap-1.5 rounded-xl px-3 py-2 transition-all font-semibold",
              activeTab === "ledger"
                ? "bg-slate-900 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
            )}
          >
            <ListOrdered className="h-3.5 w-3.5 text-emerald-400" />
            Experiment Ledger
          </button>
        </div>

        {/* Engine Status Badge */}
        <div className="flex items-center gap-2 text-xs">
          <div className="flex items-center gap-1.5 rounded-xl border border-indigo-200 bg-indigo-50/80 px-2.5 py-1 text-indigo-800 font-mono text-[11px] font-bold">
            <span className="h-2 w-2 rounded-full bg-indigo-500 animate-pulse" />
            Hybrid QML 05.5 • Qiskit {health?.qiskit_version || "2.6.2"}
          </div>
        </div>
      </div>

      {/* Global Error Banner */}
      {errorMsg && (
        <div className="rounded-xl border border-rose-200 bg-rose-50/80 p-3.5 text-xs text-rose-800 flex items-start gap-2.5 animate-fadeIn">
          <AlertTriangle className="h-4 w-4 shrink-0 text-rose-600 mt-0.5" />
          <div className="flex-1">
            <span className="font-bold">Execution Error: </span>
            {errorMsg}
          </div>
          <button onClick={() => setErrorMsg(null)} className="text-rose-500 hover:text-rose-800 font-bold">
            Dismiss
          </button>
        </div>
      )}

      {/* ── TAB 1: ARCHITECTURE BUILDER & RESOURCE ESTIMATOR ─────────── */}
      {activeTab === "builder" && (
        <div className="space-y-6">
          {/* Top Row: Architecture Catalog Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-3.5">
            {catalog?.available_architectures.map((arch) => (
              <div
                key={arch.architecture_id}
                onClick={() => setSelectedArch(arch.architecture_id)}
                className={cn(
                  "cursor-pointer rounded-2xl border p-4 transition-all flex flex-col justify-between space-y-3 relative",
                  selectedArch === arch.architecture_id
                    ? "border-indigo-500 bg-indigo-50/40 ring-2 ring-indigo-500/20 shadow-xs"
                    : "border-slate-200/80 bg-white hover:border-slate-300 hover:shadow-2xs"
                )}
              >
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-indigo-700 bg-indigo-100/70 px-1.5 py-0.5 rounded">
                      {arch.architecture_id.replace(/_/g, " ")}
                    </span>
                    {selectedArch === arch.architecture_id && (
                      <span className="h-2 w-2 rounded-full bg-indigo-600" />
                    )}
                  </div>
                  <h4 className="font-display text-xs font-bold text-slate-900 mt-1">{arch.name}</h4>
                  <p className="text-[11px] text-slate-500 mt-1 line-clamp-3 leading-relaxed">
                    {arch.description}
                  </p>
                </div>

                <div className="pt-2 border-t border-slate-100 font-mono text-[10px] text-slate-600 truncate">
                  <b>Params:</b> {arch.trainable_parameters}
                </div>
              </div>
            ))}
          </div>

          {/* Configuration & Pre-Flight Estimator */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Left Controls (5 cols) */}
            <div className="lg:col-span-5 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <div className="flex items-center gap-2">
                  <Sliders className="h-4 w-4 text-indigo-600" />
                  <h3 className="font-display text-sm font-bold text-slate-900">
                    Pre-Flight Pipeline Configuration
                  </h3>
                </div>
                <span className="font-mono text-[10px] font-bold text-indigo-700 uppercase">
                  {selectedArch.replace(/_/g, " ")}
                </span>
              </div>

              <div className="space-y-3.5 text-xs">
                {/* Qubits */}
                <div className="space-y-1">
                  <div className="flex justify-between font-medium text-slate-700">
                    <span>Qubits / Quantum Register:</span>
                    <span className="font-mono font-bold text-indigo-700">{builderQubits} Qubits</span>
                  </div>
                  <input
                    type="range"
                    min={2}
                    max={6}
                    value={builderQubits}
                    onChange={(e) => setBuilderQubits(parseInt(e.target.value))}
                    className="w-full accent-indigo-600 cursor-pointer"
                  />
                  <div className="flex justify-between text-[10px] text-slate-400 font-mono">
                    <span>2 Qubits</span>
                    <span>4 Qubits (Recommended)</span>
                    <span>6 Qubits (Max Interactive)</span>
                  </div>
                </div>

                {/* Circuit Layers */}
                <div className="space-y-1">
                  <div className="flex justify-between font-medium text-slate-700">
                    <span>Variational Repetitions:</span>
                    <span className="font-mono font-bold text-indigo-700">{builderLayers} Layer{builderLayers > 1 ? "s" : ""}</span>
                  </div>
                  <input
                    type="range"
                    min={1}
                    max={3}
                    value={builderLayers}
                    onChange={(e) => setBuilderLayers(parseInt(e.target.value))}
                    className="w-full accent-indigo-600 cursor-pointer"
                  />
                </div>

                {/* Planned Sample Count */}
                <div className="space-y-1">
                  <div className="flex justify-between font-medium text-slate-700">
                    <span>Planned Sample Size:</span>
                    <span className="font-mono font-bold text-indigo-700">{builderSamples} Samples</span>
                  </div>
                  <input
                    type="range"
                    min={20}
                    max={80}
                    step={10}
                    value={builderSamples}
                    onChange={(e) => setBuilderSamples(parseInt(e.target.value))}
                    className="w-full accent-indigo-600 cursor-pointer"
                  />
                </div>

                {/* Planned Iterations */}
                <div className="space-y-1">
                  <div className="flex justify-between font-medium text-slate-700">
                    <span>Planned Training Epochs:</span>
                    <span className="font-mono font-bold text-indigo-700">{builderIter} Iterations</span>
                  </div>
                  <input
                    type="range"
                    min={10}
                    max={60}
                    step={5}
                    value={builderIter}
                    onChange={(e) => setBuilderIter(parseInt(e.target.value))}
                    className="w-full accent-indigo-600 cursor-pointer"
                  />
                </div>

                <button
                  onClick={handleEstimateResources}
                  disabled={isEstimating}
                  className="w-full flex items-center justify-center gap-2 rounded-xl bg-indigo-600 px-4 py-2.5 font-bold text-white hover:bg-indigo-700 disabled:opacity-50 transition-all shadow-xs"
                >
                  {isEstimating ? (
                    <>
                      <RotateCcw className="h-4 w-4 animate-spin" />
                      Estimating Simulation Load...
                    </>
                  ) : (
                    <>
                      <Gauge className="h-4 w-4" />
                      Run Pre-Flight Resource Estimation
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* Right Output Dashboard (7 cols) */}
            <div className="lg:col-span-7 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between border-b border-slate-100 pb-3 mb-4">
                  <div className="flex items-center gap-2">
                    <Activity className="h-4 w-4 text-emerald-600" />
                    <h3 className="font-display text-sm font-bold text-slate-900">
                      Pre-Flight Quantum & Classical Resource Audit
                    </h3>
                  </div>
                  {resourceEstimate && (
                    <span
                      className={cn(
                        "px-2.5 py-0.5 rounded-full text-[11px] font-mono font-bold uppercase border",
                        resourceEstimate.simulation_complexity_level === "Light"
                          ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                          : resourceEstimate.simulation_complexity_level === "Moderate"
                          ? "bg-blue-50 text-blue-700 border-blue-200"
                          : "bg-amber-50 text-amber-700 border-amber-200"
                      )}
                    >
                      {resourceEstimate.simulation_complexity_level} Complexity
                    </span>
                  )}
                </div>

                {resourceEstimate ? (
                  <div className="space-y-4 animate-fadeIn">
                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
                      <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                        <div className="text-[10px] text-slate-500 font-sans">Circuit Depth</div>
                        <div className="text-base font-bold text-slate-900 mt-1">{resourceEstimate.circuit_depth}</div>
                        <div className="text-[10px] text-slate-400 mt-0.5">{resourceEstimate.total_quantum_gates} Gates</div>
                      </div>

                      <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                        <div className="text-[10px] text-slate-500 font-sans">2-Qubit Entanglers</div>
                        <div className="text-base font-bold text-indigo-700 mt-1">{resourceEstimate.two_qubit_gates}</div>
                        <div className="text-[10px] text-slate-400 mt-0.5">CNOT / RZZ</div>
                      </div>

                      <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                        <div className="text-[10px] text-slate-500 font-sans">Parameters (Q / C)</div>
                        <div className="text-base font-bold text-purple-700 mt-1">
                          {resourceEstimate.trainable_quantum_parameters} / {resourceEstimate.classical_parameters}
                        </div>
                        <div className="text-[10px] text-slate-400 mt-0.5">{resourceEstimate.total_trainable_parameters} Total</div>
                      </div>

                      <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                        <div className="text-[10px] text-slate-500 font-sans">Est. Memory</div>
                        <div className="text-base font-bold text-emerald-700 mt-1">{resourceEstimate.estimated_memory_mb} MB</div>
                        <div className="text-[10px] text-slate-400 mt-0.5">Local CPU RAM</div>
                      </div>
                    </div>

                    <div className="rounded-xl border border-blue-100 bg-blue-50/50 p-3.5 space-y-1.5 text-xs">
                      <div className="font-bold text-blue-900">Estimated Total Circuit Evaluations:</div>
                      <div className="font-mono text-sm font-bold text-blue-800">
                        {resourceEstimate.total_estimated_circuit_evaluations.toLocaleString()} Circuit Passes
                      </div>
                      <p className="text-[11px] text-blue-700 leading-relaxed">
                        Calculated using Parameter-Shift Rule: 1 forward pass + 2 shifted evaluations per quantum parameter across all samples.
                      </p>
                    </div>

                    {resourceEstimate.warnings.length > 0 && (
                      <div className="rounded-xl border border-amber-200 bg-amber-50/70 p-3 text-xs text-amber-900 space-y-1">
                        <div className="font-bold flex items-center gap-1.5">
                          <AlertTriangle className="h-3.5 w-3.5 text-amber-600" />
                          Pre-Flight Warnings:
                        </div>
                        <ul className="list-disc pl-5 text-[11px] space-y-0.5">
                          {resourceEstimate.warnings.map((w, idx) => (
                            <li key={idx}>{w}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                ) : (
                  <div className="flex flex-col items-center justify-center h-48 rounded-xl border border-dashed border-slate-200 bg-slate-50/50 p-6 text-center text-xs text-slate-400">
                    <Gauge className="h-8 w-8 text-slate-300 mb-2 stroke-1" />
                    <span>Click "Run Pre-Flight Resource Estimation" to audit circuit depth, parameters, and memory.</span>
                  </div>
                )}
              </div>

              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500">
                <span><b>Simulation Backend:</b> Qiskit Aer Classical C++ Emulator</span>
                <span><b>Hardware Claim:</b> Zero Quantum Advantage Claimed</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ── TAB 2: HYBRID TRAINING CONSOLE ───────────────────────────── */}
      {activeTab === "training" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Control Panel (4 cols) */}
            <div className="lg:col-span-4 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs space-y-4">
              <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                <Sparkles className="h-4 w-4 text-amber-500" />
                <h3 className="font-display text-sm font-bold text-slate-900">
                  Hybrid Training Hyperparameters
                </h3>
              </div>

              <div className="space-y-3.5 text-xs">
                {/* Dataset */}
                <div className="space-y-1">
                  <label className="font-medium text-slate-700">Dataset:</label>
                  <select
                    value={trainDataset}
                    onChange={(e) => setTrainDataset(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 bg-slate-50/50 p-2 text-xs font-medium text-slate-800"
                  >
                    <option value="moons">Interleaving Moons (SYNTHETIC)</option>
                    <option value="circles">Concentric Circles (SYNTHETIC)</option>
                    <option value="linear">Linearly Separable (SYNTHETIC)</option>
                    <option value="iris_binary">Fisher Iris Binary (VERIFIED_OPEN_DATA)</option>
                    <option value="pune_land_suitability">Pune Land Suitability (SYNTHETIC)</option>
                    <option value="infrastructure_risk">Infrastructure Multi-Hazard (SYNTHETIC)</option>
                    <option value="property_investment">Property ROI Opportunity (SYNTHETIC)</option>
                  </select>
                </div>

                {/* Optimizer */}
                <div className="space-y-1">
                  <label className="font-medium text-slate-700">Optimizer:</label>
                  <select
                    value={trainOptimizer}
                    onChange={(e) => setTrainOptimizer(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 bg-slate-50/50 p-2 text-xs font-medium text-slate-800"
                  >
                    <option value="Adam">Adam (Adaptive Moments + Shift Rule)</option>
                    <option value="COBYLA">COBYLA (Constrained Simplex)</option>
                    <option value="L-BFGS-B">L-BFGS-B (Quasi-Newton)</option>
                    <option value="SLSQP">SLSQP (Sequential Least Squares)</option>
                  </select>
                </div>

                {/* Samples */}
                <div className="space-y-1">
                  <div className="flex justify-between font-medium text-slate-700">
                    <span>Samples:</span>
                    <span className="font-mono font-bold text-indigo-700">{trainSamples} Samples</span>
                  </div>
                  <input
                    type="range"
                    min={20}
                    max={80}
                    step={10}
                    value={trainSamples}
                    onChange={(e) => setTrainSamples(parseInt(e.target.value))}
                    className="w-full accent-indigo-600 cursor-pointer"
                  />
                </div>

                {/* Learning Rate */}
                <div className="space-y-1">
                  <div className="flex justify-between font-medium text-slate-700">
                    <span>Learning Rate:</span>
                    <span className="font-mono font-bold text-indigo-700">{trainLR.toFixed(3)}</span>
                  </div>
                  <input
                    type="range"
                    min={0.005}
                    max={0.1}
                    step={0.005}
                    value={trainLR}
                    onChange={(e) => setTrainLR(parseFloat(e.target.value))}
                    className="w-full accent-indigo-600 cursor-pointer"
                  />
                </div>

                {/* Iterations */}
                <div className="space-y-1">
                  <div className="flex justify-between font-medium text-slate-700">
                    <span>Max Epochs:</span>
                    <span className="font-mono font-bold text-indigo-700">{trainMaxIter} Epochs</span>
                  </div>
                  <input
                    type="range"
                    min={5}
                    max={60}
                    step={5}
                    value={trainMaxIter}
                    onChange={(e) => setTrainMaxIter(parseInt(e.target.value))}
                    className="w-full accent-indigo-600 cursor-pointer"
                  />
                </div>

                <button
                  onClick={handleTrainModel}
                  disabled={isTraining}
                  className="w-full flex items-center justify-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 font-bold text-white hover:bg-slate-800 disabled:opacity-50 transition-all shadow-xs"
                >
                  {isTraining ? (
                    <>
                      <RotateCcw className="h-4 w-4 animate-spin text-amber-400" />
                      Optimizing Hybrid Pipeline...
                    </>
                  ) : (
                    <>
                      <Play className="h-4 w-4 text-emerald-400" />
                      Train Hybrid Quantum Model
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* Training Dashboard & Sandbox (8 cols) */}
            <div className="lg:col-span-8 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <div className="flex items-center gap-2">
                  <Activity className="h-4 w-4 text-emerald-600" />
                  <h3 className="font-display text-sm font-bold text-slate-900">
                    Training Convergence & Metrics
                  </h3>
                </div>
                {trainResult && (
                  <span className="font-mono text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                    ID: {trainResult.experiment_id}
                  </span>
                )}
              </div>

              {trainResult ? (
                <div className="space-y-5 animate-fadeIn">
                  {/* Top Metric Cards */}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
                    <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                      <div className="text-[10px] text-slate-500 font-sans">Train Metric</div>
                      <div className="text-lg font-bold text-slate-900 mt-1">
                        {(trainResult.final_train_metric * 100).toFixed(1)}%
                      </div>
                      <div className="text-[10px] text-slate-400 mt-0.5">{trainResult.train_samples} Samples</div>
                    </div>

                    <div className="rounded-xl border border-blue-200 bg-blue-50/40 p-3">
                      <div className="text-[10px] text-blue-700 font-sans font-semibold">Test Metric</div>
                      <div className="text-lg font-bold text-blue-900 mt-1">
                        {(trainResult.final_test_metric * 100).toFixed(1)}%
                      </div>
                      <div className="text-[10px] text-blue-600 mt-0.5">{trainResult.test_samples} Samples</div>
                    </div>

                    <div className="rounded-xl border border-purple-200 bg-purple-50/40 p-3">
                      <div className="text-[10px] text-purple-700 font-sans font-semibold">Circuit Evaluations</div>
                      <div className="text-lg font-bold text-purple-900 mt-1">
                        {trainResult.quantum_evaluations_count.toLocaleString()}
                      </div>
                      <div className="text-[10px] text-purple-600 mt-0.5">Qiskit Aer Passes</div>
                    </div>

                    <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                      <div className="text-[10px] text-slate-500 font-sans">Wall Time</div>
                      <div className="text-lg font-bold text-slate-900 mt-1">
                        {trainResult.total_training_time_ms.toFixed(0)} ms
                      </div>
                      <div className="text-[10px] text-slate-400 mt-0.5">{trainResult.total_iterations} Iterations</div>
                    </div>
                  </div>

                  {/* Recharts Loss Curve */}
                  {trainResult.history.length > 0 && (
                    <div className="rounded-xl border border-slate-200 p-3.5 space-y-2">
                      <div className="flex items-center justify-between text-xs font-bold text-slate-800">
                        <span>Optimization Loss Trajectory</span>
                        <span className="font-mono text-[10px] text-slate-400">Adam / Parameter-Shift</span>
                      </div>
                      <div className="h-44 w-full">
                        <ResponsiveContainer width="100%" height="100%">
                          <LineChart data={trainResult.history}>
                            <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                            <XAxis dataKey="iteration" stroke="#64748b" fontSize={10} />
                            <YAxis stroke="#64748b" fontSize={10} />
                            <Tooltip
                              contentStyle={{
                                backgroundColor: "#0f172a",
                                borderRadius: "0.5rem",
                                border: "none",
                                color: "#f8fafc",
                                fontSize: "11px",
                              }}
                            />
                            <Line type="monotone" dataKey="train_loss" stroke="#6366f1" strokeWidth={2} dot={false} name="Train Loss" />
                          </LineChart>
                        </ResponsiveContainer>
                      </div>
                    </div>
                  )}

                  {/* Live Sandbox */}
                  <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3.5 space-y-2">
                    <div className="flex items-center justify-between text-xs font-bold text-slate-800">
                      <span>Live Decision Inference Sandbox</span>
                      <span className="font-mono text-[10px] text-slate-500">Inference</span>
                    </div>
                    <div className="flex gap-2">
                      <input
                        type="text"
                        value={sandboxInput}
                        onChange={(e) => setSandboxInput(e.target.value)}
                        placeholder="0.4, 0.6"
                        className="flex-1 rounded-xl border border-slate-200 bg-white p-2 font-mono text-xs text-slate-800 focus:outline-none"
                      />
                      <button
                        onClick={handlePredictSandbox}
                        disabled={isPredicting}
                        className="rounded-xl bg-indigo-600 px-3.5 py-2 text-xs font-bold text-white hover:bg-indigo-700 disabled:opacity-50"
                      >
                        {isPredicting ? "..." : "Predict"}
                      </button>
                    </div>

                    {sandboxResult && (
                      <div className="mt-2 rounded-lg bg-white p-2.5 border border-slate-200 flex items-center justify-between text-xs font-mono">
                        <span>Prediction: <b>Class {sandboxResult.predictions[0]}</b></span>
                        <span className="text-slate-500">Latency: {sandboxResult.inference_time_ms} ms</span>
                      </div>
                    )}
                  </div>
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center h-48 rounded-xl border border-dashed border-slate-200 bg-slate-50/50 p-6 text-center text-xs text-slate-400">
                  <Sparkles className="h-8 w-8 text-slate-300 mb-2 stroke-1" />
                  <span>Configure hyperparameters and click "Train Hybrid Quantum Model" to begin.</span>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ── TAB 3: QUANTUM TRANSFER LEARNING ─────────────────────────── */}
      {activeTab === "transfer" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-xs space-y-5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
              <div>
                <h3 className="font-display text-base font-bold text-slate-900">
                  Quantum Transfer Learning & Representation Reusability
                </h3>
                <p className="text-xs text-slate-500">
                  Pre-trains a quantum feature extractor on a source domain, freezes quantum weights, and reuses representations on target real estate data.
                </p>
              </div>

              <div className="flex items-center gap-3">
                <select
                  value={transferTarget}
                  onChange={(e) => setTransferTarget(e.target.value)}
                  className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800"
                >
                  <option value="pune_land_suitability">Target: Pune Land Suitability</option>
                  <option value="infrastructure_risk">Target: Infrastructure Multi-Hazard</option>
                  <option value="property_investment">Target: Commercial Property ROI</option>
                </select>

                <button
                  onClick={handleRunTransfer}
                  disabled={isTransferring}
                  className="flex items-center gap-2 rounded-xl bg-purple-600 px-4 py-2 text-xs font-bold text-white hover:bg-purple-700 disabled:opacity-50 transition-all shadow-xs"
                >
                  {isTransferring ? (
                    <>
                      <RotateCcw className="h-3.5 w-3.5 animate-spin" />
                      Transferring Representations...
                    </>
                  ) : (
                    <>
                      <Split className="h-3.5 w-3.5" />
                      Run Transfer Experiment
                    </>
                  )}
                </button>
              </div>
            </div>

            {transferResult ? (
              <div className="space-y-5 animate-fadeIn">
                {/* Scientific Summary */}
                <div className="rounded-xl border border-purple-200 bg-purple-50/60 p-3.5 text-xs text-purple-950 flex items-center justify-between gap-3">
                  <div>
                    <span className="font-bold">Scientific Outcome: </span>
                    {transferResult.scientific_summary}
                  </div>
                  <div
                    className={cn(
                      "font-mono text-xs font-bold px-2.5 py-1 rounded",
                      transferResult.transfer_advantage_delta >= 0
                        ? "bg-emerald-100 text-emerald-800"
                        : "bg-rose-100 text-rose-800"
                    )}
                  >
                    Δ Advantage: {(transferResult.transfer_advantage_delta * 100).toFixed(1)}%
                  </div>
                </div>

                {/* Comparative 3-Bar Chart */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs font-mono">
                  <div className="rounded-xl border border-purple-200 bg-purple-50/30 p-4 space-y-2">
                    <div className="text-[10px] text-purple-700 font-sans font-bold uppercase">
                      Frozen Quantum Transfer
                    </div>
                    <div className="text-2xl font-bold text-purple-900">
                      {(transferResult.target_test_accuracy * 100).toFixed(1)}%
                    </div>
                    <p className="text-[11px] text-slate-500 font-sans leading-relaxed">
                      Source representations frozen ({transferResult.quantum_parameters_frozen} weights); target trained with {transferResult.downstream_classifier}.
                    </p>
                  </div>

                  <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-4 space-y-2">
                    <div className="text-[10px] text-slate-600 font-sans font-bold uppercase">
                      Trained From Scratch
                    </div>
                    <div className="text-2xl font-bold text-slate-800">
                      {(transferResult.baseline_scratch_accuracy * 100).toFixed(1)}%
                    </div>
                    <p className="text-[11px] text-slate-500 font-sans leading-relaxed">
                      Quantum feature extractor initialized with random weights and trained directly on target dataset.
                    </p>
                  </div>

                  <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-4 space-y-2">
                    <div className="text-[10px] text-slate-600 font-sans font-bold uppercase">
                      Pure Classical Baseline
                    </div>
                    <div className="text-2xl font-bold text-slate-800">
                      {(transferResult.pure_classical_accuracy * 100).toFixed(1)}%
                    </div>
                    <p className="text-[11px] text-slate-500 font-sans leading-relaxed">
                      Classical linear model trained on raw target features without any quantum representation mapping.
                    </p>
                  </div>
                </div>
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center h-48 rounded-xl border border-dashed border-slate-200 bg-slate-50/50 p-6 text-center text-xs text-slate-400">
                <Split className="h-8 w-8 text-slate-300 mb-2 stroke-1" />
                <span>Click "Run Transfer Experiment" to evaluate frozen quantum feature transfer across domains.</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── TAB 4: 10-MODEL COMPARATIVE BENCHMARK ─────────────────────── */}
      {activeTab === "benchmark" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-xs space-y-5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
              <div>
                <h3 className="font-display text-base font-bold text-slate-900">
                  Fair Multi-Model Benchmarking Matrix (Classical vs Quantum vs Hybrid)
                </h3>
                <p className="text-xs text-slate-500">
                  Evaluates 9–10 models on strictly identical train/test splits with zero data leakage.
                </p>
              </div>

              <div className="flex items-center gap-3">
                <select
                  value={benchmarkDataset}
                  onChange={(e) => setBenchmarkDataset(e.target.value)}
                  className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800"
                >
                  <option value="moons">Interleaving Moons (SYNTHETIC)</option>
                  <option value="circles">Concentric Circles (SYNTHETIC)</option>
                  <option value="linear">Linearly Separable (SYNTHETIC)</option>
                  <option value="pune_land_suitability">Pune Land Suitability (SYNTHETIC)</option>
                </select>

                <button
                  onClick={handleRunBenchmark}
                  disabled={isBenchmarking}
                  className="flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2 text-xs font-bold text-white hover:bg-blue-700 disabled:opacity-50 transition-all shadow-xs"
                >
                  {isBenchmarking ? (
                    <>
                      <RotateCcw className="h-3.5 w-3.5 animate-spin" />
                      Benchmarking Models...
                    </>
                  ) : (
                    <>
                      <Scale className="h-3.5 w-3.5" />
                      Run 10-Model Benchmark
                    </>
                  )}
                </button>
              </div>
            </div>

            {benchmarkResult ? (
              <div className="space-y-6 animate-fadeIn">
                <div className="rounded-xl border border-blue-200 bg-blue-50/60 p-3.5 text-xs text-blue-950 flex items-center justify-between">
                  <div>
                    <span className="font-bold">Comparative Outcome: </span>
                    {benchmarkResult.scientific_summary}
                  </div>
                </div>

                {/* Recharts Bar Chart */}
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={benchmarkResult.models} margin={{ top: 10, right: 10, left: -20, bottom: 25 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                      <XAxis dataKey="model_name" stroke="#64748b" fontSize={10} interval={0} angle={-15} textAnchor="end" />
                      <YAxis domain={[0, 1]} stroke="#64748b" fontSize={10} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#0f172a",
                          borderRadius: "0.5rem",
                          border: "none",
                          color: "#f8fafc",
                          fontSize: "11px",
                        }}
                        formatter={(val: any) => [`${(Number(val) * 100).toFixed(1)}%`, "Accuracy"]}
                      />
                      <Bar dataKey="primary_metric_value" radius={[6, 6, 0, 0]}>
                        {benchmarkResult.models.map((entry, index) => (
                          <Cell
                            key={`cell-${index}`}
                            fill={
                              entry.model_family.includes("Hybrid")
                                ? "#6366f1"
                                : entry.model_family.includes("Quantum")
                                ? "#8b5cf6"
                                : "#3b82f6"
                            }
                          />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                {/* Table */}
                <div className="rounded-xl border border-slate-200 overflow-hidden text-xs">
                  <table className="w-full text-left border-collapse">
                    <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-mono text-[10px] uppercase">
                      <tr>
                        <th className="py-2.5 px-3">Model</th>
                        <th className="py-2.5 px-3">Family</th>
                        <th className="py-2.5 px-3 text-right">Accuracy</th>
                        <th className="py-2.5 px-3 text-right">F1 Score</th>
                        <th className="py-2.5 px-3 text-right">Qubits</th>
                        <th className="py-2.5 px-3 text-right">Train Time</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 font-mono">
                      {benchmarkResult.models.map((m, idx) => (
                        <tr
                          key={idx}
                          className={cn(
                            "hover:bg-slate-50/80 transition-colors",
                            m.model_family.includes("Hybrid") ? "bg-indigo-50/30 font-bold" : ""
                          )}
                        >
                          <td className="py-2 px-3 font-sans text-slate-900">{m.model_name}</td>
                          <td className="py-2 px-3">
                            <span
                              className={cn(
                                "px-1.5 py-0.5 rounded text-[10px] font-bold uppercase",
                                m.model_family.includes("Hybrid")
                                  ? "bg-indigo-100 text-indigo-700"
                                  : m.model_family.includes("Quantum")
                                  ? "bg-purple-100 text-purple-700"
                                  : "bg-slate-100 text-slate-600"
                              )}
                            >
                              {m.model_family}
                            </span>
                          </td>
                          <td className="py-2 px-3 text-right text-slate-900">
                            {(m.primary_metric_value * 100).toFixed(1)}%
                          </td>
                          <td className="py-2 px-3 text-right text-slate-700">
                            {m.f1_score !== null && m.f1_score !== undefined ? `${(m.f1_score * 100).toFixed(1)}%` : "N/A"}
                          </td>
                          <td className="py-2 px-3 text-right text-slate-500">{m.qubits_used}</td>
                          <td className="py-2 px-3 text-right text-slate-500">{m.training_time_ms.toFixed(1)} ms</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center h-48 rounded-xl border border-dashed border-slate-200 bg-slate-50/50 p-6 text-center text-xs text-slate-400">
                <Scale className="h-8 w-8 text-slate-300 mb-2 stroke-1" />
                <span>Select dataset and click "Run 10-Model Benchmark" to execute fair comparative testing.</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── TAB 5: REAL ESTATE DOMAIN SHOWCASE ───────────────────────── */}
      {activeTab === "domain" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-xs space-y-5">
            <div>
              <h3 className="font-display text-base font-bold text-slate-900">
                Indian Infrastructure & Real Estate Intelligence Scenarios
              </h3>
              <p className="text-xs text-slate-500">
                Evaluating hybrid quantum-classical feature representations on spatial land suitability, multi-hazard infrastructure triage, and commercial acquisition ROI.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {DOMAIN_SCENARIOS.map((sc) => (
                <div
                  key={sc.id}
                  className="rounded-2xl border border-slate-200 bg-slate-50/50 p-4 space-y-3 flex flex-col justify-between"
                >
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-mono text-[10px] font-bold uppercase text-amber-700 bg-amber-100 px-1.5 py-0.5 rounded">
                        {sc.provenance}
                      </span>
                      <Building2 className="h-4 w-4 text-amber-600" />
                    </div>
                    <h4 className="font-display text-sm font-bold text-slate-900">{sc.name}</h4>
                    <p className="text-[11px] text-slate-500 mt-1 leading-relaxed">{sc.description}</p>
                  </div>
                  <button
                    onClick={() => {
                      setTrainDataset(sc.id);
                      setActiveTab("training");
                    }}
                    className="w-full flex items-center justify-center gap-1.5 rounded-xl bg-white border border-slate-200 p-2 text-xs font-bold text-slate-800 hover:bg-slate-100 transition-colors shadow-2xs"
                  >
                    <span>Load in Training Console</span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ── TAB 6: EXPERIMENT LEDGER ─────────────────────────────────── */}
      {activeTab === "ledger" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-xs space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <h3 className="font-display text-base font-bold text-slate-900">
                  Hybrid Learning Experiment Ledger
                </h3>
                <p className="text-xs text-slate-500">
                  Immutable record of executed training jobs, loss convergence, and evaluation metrics.
                </p>
              </div>
              <button
                onClick={fetchExperiments}
                disabled={loadingLedger}
                className="flex items-center gap-1.5 rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-bold text-slate-700 hover:bg-slate-100"
              >
                <RotateCcw className={cn("h-3.5 w-3.5", loadingLedger && "animate-spin")} />
                Refresh
              </button>
            </div>

            {experiments.length > 0 ? (
              <div className="rounded-xl border border-slate-200 overflow-hidden text-xs">
                <table className="w-full text-left border-collapse">
                  <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-mono text-[10px] uppercase">
                    <tr>
                      <th className="py-2 px-3">Experiment ID</th>
                      <th className="py-2 px-3">Architecture</th>
                      <th className="py-2 px-3">Dataset</th>
                      <th className="py-2 px-3">Provenance</th>
                      <th className="py-2 px-3 text-right">Metric</th>
                      <th className="py-2 px-3 text-right">Duration</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 font-mono">
                    {experiments.map((exp) => (
                      <tr key={exp.experiment_id} className="hover:bg-slate-50/80 transition-colors">
                        <td className="py-2 px-3 font-bold text-indigo-700">{exp.experiment_id}</td>
                        <td className="py-2 px-3 font-sans text-slate-900">{exp.architecture_type.replace(/_/g, " ")}</td>
                        <td className="py-2 px-3 text-slate-600">{exp.dataset_name}</td>
                        <td className="py-2 px-3">
                          <span className="px-1.5 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-600">
                            {exp.dataset_provenance}
                          </span>
                        </td>
                        <td className="py-2 px-3 text-right font-bold text-slate-900">
                          {(exp.test_metric * 100).toFixed(1)}% {exp.metric_name}
                        </td>
                        <td className="py-2 px-3 text-right text-slate-500">{exp.total_time_ms.toFixed(0)} ms</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center h-40 rounded-xl border border-dashed border-slate-200 bg-slate-50/50 p-6 text-center text-xs text-slate-400">
                <ListOrdered className="h-8 w-8 text-slate-300 mb-2 stroke-1" />
                <span>No hybrid experiments recorded in current session.</span>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

