import { useState, useEffect, useCallback } from "react";
import {
  Network,
  Cpu,
  Layers,
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  Play,
  RotateCcw,
  Sliders,
  Scale,
  Binary,
  ShieldCheck,
  TrendingDown,
  Info,
  Clock,
  Zap,
  BarChart3,
  Target,
  FlaskConical,
  Database,
  ArrowRight,
  Gauge,
  ListOrdered,
  Activity,
  FileCode,
  Building2,
  TrendingUp,
  Table,
  Check,
  Grid,
  ShieldAlert,
} from "lucide-react";
import {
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
  getKernelHealth,
  getFeatureMaps,
  buildFeatureMap,
  computePairwiseFidelity,
  computeKernelMatrix,
  trainQSVM,
  predictQSVM,
  runKernelBenchmark,
  getKernelExperiments,
  type KernelHealthResponse,
  type FeatureMapCatalogResponse,
  type FeatureMapBuildResponse,
  type PairwiseFidelityResponse,
  type KernelMatrixResponse,
  type QSVMTrainResponse,
  type QSVMPredictResponse,
  type KernelBenchmarkResponse,
  type KernelExperimentSummary,
} from "../../lib/api";

type KernelViewMode = "overview" | "gram_matrix" | "qsvm_train" | "benchmark" | "real_estate" | "experiments";

interface DatasetMeta {
  id: string;
  name: string;
  task: "binary_classification" | "multiclass_classification";
  features: number;
  classes: number;
  provenance: string;
  description: string;
}

const KERNEL_DATASETS: DatasetMeta[] = [
  {
    id: "moons",
    name: "Interleaving Moons",
    task: "binary_classification",
    features: 2,
    classes: 2,
    provenance: "SYNTHETIC",
    description: "Two interleaved non-linear crescent moons; benchmarks non-linear Hilbert boundary separation.",
  },
  {
    id: "circles",
    name: "Concentric Circles",
    task: "binary_classification",
    features: 2,
    classes: 2,
    provenance: "SYNTHETIC",
    description: "Concentric circles requiring radial quantum feature mapping for linear separability.",
  },
  {
    id: "linear",
    name: "Linearly Separable Blobs",
    task: "binary_classification",
    features: 2,
    classes: 2,
    provenance: "SYNTHETIC",
    description: "Linearly separable Gaussian clusters establishing baseline SVM linearity.",
  },
  {
    id: "iris_binary",
    name: "Iris Binary (Setosa vs Versicolor)",
    task: "binary_classification",
    features: 4,
    classes: 2,
    provenance: "VERIFIED_OPEN_DATA",
    description: "Fisher 1936 botanical benchmark; verified open scientific dataset.",
  },
  {
    id: "iris_multiclass",
    name: "Iris Multiclass (3 Classes)",
    task: "multiclass_classification",
    features: 4,
    classes: 3,
    provenance: "VERIFIED_OPEN_DATA",
    description: "Full 3-class Fisher Iris dataset evaluated with one-vs-rest / one-vs-one QSVM.",
  },
  {
    id: "pune_land_suitability",
    name: "Pune Land Suitability",
    task: "binary_classification",
    features: 4,
    classes: 2,
    provenance: "SYNTHETIC",
    description: "Synthetic real estate development suitability model across FSI, groundwater, frontage, and metro transit.",
  },
  {
    id: "infrastructure_risk",
    name: "Infrastructure Multi-Hazard Risk",
    task: "multiclass_classification",
    features: 4,
    classes: 3,
    provenance: "SYNTHETIC",
    description: "Synthetic infrastructure asset hazard vulnerability triage (Low, Moderate, Critical).",
  },
  {
    id: "property_investment",
    name: "Commercial Property Investment ROI",
    task: "binary_classification",
    features: 4,
    classes: 2,
    provenance: "SYNTHETIC",
    description: "Synthetic commercial asset acquisition opportunity classifier based on rental yield and capital growth.",
  },
];

export default function QuantumKernelLab() {
  const [activeView, setActiveView] = useState<KernelViewMode>("overview");

  // Health & Catalog State
  const [health, setHealth] = useState<KernelHealthResponse | null>(null);
  const [catalog, setCatalog] = useState<FeatureMapCatalogResponse | null>(null);
  const [loadingHealth, setLoadingHealth] = useState<boolean>(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Feature Map Builder State
  const [selectedMapType, setSelectedMapType] = useState<string>("zz");
  const [numQubits, setNumQubits] = useState<number>(4);
  const [repetitions, setRepetitions] = useState<number>(1);
  const [entanglement, setEntanglement] = useState<string>("linear");
  const [alpha, setAlpha] = useState<number>(1.0);
  const [builtCircuit, setBuiltCircuit] = useState<FeatureMapBuildResponse | null>(null);
  const [isBuildingCircuit, setIsBuildingCircuit] = useState<boolean>(false);

  // Pairwise Fidelity Calculator State
  const [pairX1, setPairX1] = useState<string>("0.2, 0.4, 0.6, 0.8");
  const [pairX2, setPairX2] = useState<string>("0.3, 0.5, 0.7, 0.9");
  const [fidelityMode, setFidelityMode] = useState<string>("statevector");
  const [shotsCount, setShotsCount] = useState<number>(1024);
  const [fidelityResult, setFidelityResult] = useState<PairwiseFidelityResponse | null>(null);
  const [isComputingFidelity, setIsComputingFidelity] = useState<boolean>(false);

  // Gram Matrix State
  const [matrixDataset, setMatrixDataset] = useState<string>("moons");
  const [matrixSampleSize, setMatrixSampleSize] = useState<number>(20);
  const [matrixResult, setMatrixResult] = useState<KernelMatrixResponse | null>(null);
  const [isComputingMatrix, setIsComputingMatrix] = useState<boolean>(false);

  // QSVM Training State
  const [trainDataset, setTrainDataset] = useState<string>("moons");
  const [trainSamples, setTrainSamples] = useState<number>(40);
  const [trainNoise, setTrainNoise] = useState<number>(0.1);
  const [trainC, setTrainC] = useState<number>(1.0);
  const [trainMode, setTrainMode] = useState<string>("statevector");
  const [trainResult, setTrainResult] = useState<QSVMTrainResponse | null>(null);
  const [isTrainingQSVM, setIsTrainingQSVM] = useState<boolean>(false);

  // Inference Sandbox State
  const [sandboxInput, setSandboxInput] = useState<string>("0.5, 0.5");
  const [sandboxResult, setSandboxResult] = useState<QSVMPredictResponse | null>(null);
  const [isPredicting, setIsPredicting] = useState<boolean>(false);

  // Benchmark State
  const [benchmarkDataset, setBenchmarkDataset] = useState<string>("moons");
  const [benchmarkSamples, setBenchmarkSamples] = useState<number>(50);
  const [benchmarkResult, setBenchmarkResult] = useState<KernelBenchmarkResponse | null>(null);
  const [isRunningBenchmark, setIsRunningBenchmark] = useState<boolean>(false);

  // Experiments Ledger State
  const [experiments, setExperiments] = useState<KernelExperimentSummary[]>([]);
  const [loadingExperiments, setLoadingExperiments] = useState<boolean>(false);

  // Load initial health & catalog
  const loadInitialData = useCallback(async () => {
    setLoadingHealth(true);
    setErrorMsg(null);
    try {
      const [hData, cData] = await Promise.all([getKernelHealth(), getFeatureMaps()]);
      setHealth(hData);
      setCatalog(cData);
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "Failed to connect to Quantum Kernel backend.");
    } finally {
      setLoadingHealth(false);
    }
  }, []);

  useEffect(() => {
    loadInitialData();
  }, [loadInitialData]);

  // Handle Feature Map Build
  const handleBuildCircuit = async () => {
    setIsBuildingCircuit(true);
    setErrorMsg(null);
    try {
      const res = await buildFeatureMap({
        map_type: selectedMapType,
        num_qubits: numQubits,
        repetitions: repetitions,
        entanglement: entanglement,
        alpha: alpha,
      });
      setBuiltCircuit(res);
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "Feature map compile error.");
    } finally {
      setIsBuildingCircuit(false);
    }
  };

  // Handle Pairwise Fidelity Compute
  const handleComputeFidelity = async () => {
    setIsComputingFidelity(true);
    setErrorMsg(null);
    try {
      const parsedX1 = pairX1.split(",").map((v) => parseFloat(v.trim())).filter((v) => !isNaN(v));
      const parsedX2 = pairX2.split(",").map((v) => parseFloat(v.trim())).filter((v) => !isNaN(v));
      if (parsedX1.length === 0 || parsedX2.length === 0) {
        throw new Error("Please enter valid comma-separated numeric coordinates for x1 and x2.");
      }

      const res = await computePairwiseFidelity({
        x1: parsedX1,
        x2: parsedX2,
        map_type: selectedMapType,
        num_qubits: Math.max(parsedX1.length, parsedX2.length, numQubits),
        repetitions: repetitions,
        entanglement: entanglement,
        shots: fidelityMode === "shots" ? shotsCount : null,
      });
      setFidelityResult(res);
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "Fidelity evaluation failed.");
    } finally {
      setIsComputingFidelity(false);
    }
  };

  // Handle Gram Matrix Compute
  const handleComputeMatrix = async () => {
    setIsComputingMatrix(true);
    setErrorMsg(null);
    try {
      // Generate synthetic points locally for matrix visualization
      const samplePoints: number[][] = [];
      const n = matrixSampleSize;
      for (let i = 0; i < n; i++) {
        const angle = (2 * Math.PI * i) / n;
        samplePoints.push([Math.cos(angle) * 0.8, Math.sin(angle) * 0.8]);
      }

      const res = await computeKernelMatrix({
        features: samplePoints,
        map_type: selectedMapType,
        num_qubits: 2,
        repetitions: 1,
        entanglement: "linear",
        mode: fidelityMode,
        shots: fidelityMode === "shots" ? 1024 : null,
      });
      setMatrixResult(res);
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "Gram matrix computation failed.");
    } finally {
      setIsComputingMatrix(false);
    }
  };

  // Handle QSVM Train
  const handleTrainQSVM = async () => {
    setIsTrainingQSVM(true);
    setErrorMsg(null);
    try {
      const res = await trainQSVM({
        dataset_name: trainDataset,
        num_samples: trainSamples,
        noise: trainNoise,
        map_type: selectedMapType,
        num_qubits: numQubits,
        repetitions: repetitions,
        entanglement: entanglement,
        mode: trainMode,
        shots: trainMode === "shots" ? 1024 : null,
        C: trainC,
        test_split: 0.25,
      });
      setTrainResult(res);
      // Auto refresh experiments ledger
      fetchExperiments();
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "QSVM training failed.");
    } finally {
      setIsTrainingQSVM(false);
    }
  };

  // Handle Sandbox Predict
  const handlePredictSandbox = async () => {
    setIsPredicting(true);
    setErrorMsg(null);
    try {
      const coords = sandboxInput.split(",").map((v) => parseFloat(v.trim())).filter((v) => !isNaN(v));
      if (coords.length === 0) throw new Error("Please enter valid comma-separated sample coordinates.");

      const res = await predictQSVM({
        features: [coords],
        num_qubits: numQubits,
      });
      setSandboxResult(res);
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "Inference prediction failed.");
    } finally {
      setIsPredicting(false);
    }
  };

  // Handle Classical Benchmark Run
  const handleRunBenchmark = async () => {
    setIsRunningBenchmark(true);
    setErrorMsg(null);
    try {
      const res = await runKernelBenchmark({
        dataset_name: benchmarkDataset,
        num_samples: benchmarkSamples,
        noise: 0.1,
        map_type: selectedMapType,
        num_qubits: numQubits,
        repetitions: repetitions,
        entanglement: entanglement,
        mode: "statevector",
        C: 1.0,
      });
      setBenchmarkResult(res);
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "Benchmark failed.");
    } finally {
      setIsRunningBenchmark(false);
    }
  };

  // Fetch Historical Experiments
  const fetchExperiments = async () => {
    setLoadingExperiments(true);
    try {
      const list = await getKernelExperiments(20);
      setExperiments(list);
    } catch (err) {
      console.error("Failed to fetch experiments:", err);
    } finally {
      setLoadingExperiments(false);
    }
  };

  useEffect(() => {
    if (activeView === "experiments") {
      fetchExperiments();
    }
  }, [activeView]);

  return (
    <div className="space-y-6">
      {/* ── Sub-Navigation Bar ─────────────────────────────────────────── */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200/80 pb-3">
        <div className="flex flex-wrap items-center gap-1.5 text-xs font-medium">
          <button
            onClick={() => setActiveView("overview")}
            className={cn(
              "flex items-center gap-1.5 rounded-xl px-3 py-2 transition-all font-semibold",
              activeView === "overview"
                ? "bg-slate-900 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
            )}
          >
            <Layers className="h-3.5 w-3.5 text-indigo-400" />
            Feature Maps & Overlaps
          </button>
          <button
            onClick={() => setActiveView("gram_matrix")}
            className={cn(
              "flex items-center gap-1.5 rounded-xl px-3 py-2 transition-all font-semibold",
              activeView === "gram_matrix"
                ? "bg-slate-900 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
            )}
          >
            <Grid className="h-3.5 w-3.5 text-emerald-400" />
            Gram Matrix & Spectrum
          </button>
          <button
            onClick={() => setActiveView("qsvm_train")}
            className={cn(
              "flex items-center gap-1.5 rounded-xl px-3 py-2 transition-all font-semibold",
              activeView === "qsvm_train"
                ? "bg-slate-900 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
            )}
          >
            <Sparkles className="h-3.5 w-3.5 text-amber-400" />
            QSVM Training & Decision Margin
          </button>
          <button
            onClick={() => setActiveView("benchmark")}
            className={cn(
              "flex items-center gap-1.5 rounded-xl px-3 py-2 transition-all font-semibold",
              activeView === "benchmark"
                ? "bg-slate-900 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
            )}
          >
            <Scale className="h-3.5 w-3.5 text-blue-400" />
            7-Model Classical Benchmark
          </button>
          <button
            onClick={() => setActiveView("real_estate")}
            className={cn(
              "flex items-center gap-1.5 rounded-xl px-3 py-2 transition-all font-semibold",
              activeView === "real_estate"
                ? "bg-slate-900 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
            )}
          >
            <Building2 className="h-3.5 w-3.5 text-rose-400" />
            Domain Intelligence Showcase
          </button>
          <button
            onClick={() => setActiveView("experiments")}
            className={cn(
              "flex items-center gap-1.5 rounded-xl px-3 py-2 transition-all font-semibold",
              activeView === "experiments"
                ? "bg-slate-900 text-white shadow-xs"
                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
            )}
          >
            <ListOrdered className="h-3.5 w-3.5 text-purple-400" />
            Experiment Ledger
          </button>
        </div>

        {/* Engine Status Badge */}
        <div className="flex items-center gap-2 text-xs">
          <div className="flex items-center gap-1.5 rounded-xl border border-emerald-200 bg-emerald-50/80 px-2.5 py-1 text-emerald-800 font-mono text-[11px] font-bold">
            <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
            Qiskit {health?.qiskit_version || "2.6.2"} • Aer {health?.qiskit_aer_version || "0.18.2"}
          </div>
        </div>
      </div>

      {/* Error Banner */}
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

      {/* ── VIEW 1: FEATURE MAPS & PAIRWISE OVERLAPS ─────────────────── */}
      {activeView === "overview" && (
        <div className="space-y-6">
          {/* Top Row: Feature Map Catalog Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {catalog?.available_feature_maps.map((fmap) => (
              <div
                key={fmap.map_type}
                onClick={() => setSelectedMapType(fmap.map_type)}
                className={cn(
                  "cursor-pointer rounded-2xl border p-4 transition-all space-y-2.5 relative flex flex-col justify-between",
                  selectedMapType === fmap.map_type
                    ? "border-blue-500 bg-blue-50/40 ring-2 ring-blue-500/20 shadow-xs"
                    : "border-slate-200/80 bg-white hover:border-slate-300 hover:shadow-2xs"
                )}
              >
                <div>
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-blue-700 bg-blue-100/70 px-1.5 py-0.5 rounded">
                      {fmap.map_type.toUpperCase()}
                    </span>
                    {selectedMapType === fmap.map_type && (
                      <span className="flex h-2 w-2 rounded-full bg-blue-600" />
                    )}
                  </div>
                  <h4 className="font-display text-sm font-bold text-slate-900">{fmap.name}</h4>
                  <p className="text-[11px] text-slate-500 line-clamp-2 mt-1 leading-relaxed">
                    {fmap.description}
                  </p>
                </div>

                <div className="pt-2 border-t border-slate-100 space-y-1 text-[10px] font-mono text-slate-600">
                  <div className="truncate"><b>Scaling:</b> {fmap.depth_scaling}</div>
                  <div className="truncate"><b>Entanglers:</b> {fmap.entanglement_supported.join(", ")}</div>
                </div>
              </div>
            ))}
          </div>

          {/* Configuration & Circuit Builder */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Control Panel (5 cols) */}
            <div className="lg:col-span-5 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <div className="flex items-center gap-2">
                  <Sliders className="h-4 w-4 text-blue-600" />
                  <h3 className="font-display text-sm font-bold text-slate-900">
                    Feature Map Quantum Circuit Synthesis
                  </h3>
                </div>
                <span className="font-mono text-[10px] font-bold text-slate-500 uppercase">
                  Map: {selectedMapType.toUpperCase()}
                </span>
              </div>

              <div className="space-y-3.5 text-xs">
                {/* Qubits */}
                <div className="space-y-1">
                  <div className="flex justify-between font-medium text-slate-700">
                    <span>Qubits / Feature Dimension:</span>
                    <span className="font-mono font-bold text-blue-700">{numQubits} Qubits</span>
                  </div>
                  <input
                    type="range"
                    min={2}
                    max={6}
                    value={numQubits}
                    onChange={(e) => setNumQubits(parseInt(e.target.value))}
                    className="w-full accent-blue-600 cursor-pointer"
                  />
                  <div className="flex justify-between text-[10px] text-slate-400 font-mono">
                    <span>2 Qubits</span>
                    <span>4 Qubits (Default)</span>
                    <span>6 Qubits (Max Interactive)</span>
                  </div>
                </div>

                {/* Repetitions */}
                <div className="space-y-1">
                  <div className="flex justify-between font-medium text-slate-700">
                    <span>Circuit Repetitions (Depth):</span>
                    <span className="font-mono font-bold text-blue-700">{repetitions} Layer{repetitions > 1 ? "s" : ""}</span>
                  </div>
                  <input
                    type="range"
                    min={1}
                    max={3}
                    value={repetitions}
                    onChange={(e) => setRepetitions(parseInt(e.target.value))}
                    className="w-full accent-blue-600 cursor-pointer"
                  />
                </div>

                {/* Entanglement */}
                <div className="space-y-1">
                  <label className="font-medium text-slate-700">Entanglement Topology:</label>
                  <select
                    value={entanglement}
                    onChange={(e) => setEntanglement(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 bg-slate-50/50 p-2 text-xs font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
                  >
                    <option value="linear">Linear Nearest-Neighbor (1D Chain)</option>
                    <option value="circular">Circular Periodic Boundary</option>
                    <option value="full">All-to-All Full Entanglement</option>
                  </select>
                </div>

                {/* Alpha Scaling */}
                <div className="space-y-1">
                  <div className="flex justify-between font-medium text-slate-700">
                    <span>Non-Linear Phase Scaling (α):</span>
                    <span className="font-mono font-bold text-blue-700">{alpha.toFixed(2)}</span>
                  </div>
                  <input
                    type="range"
                    min={0.1}
                    max={2.0}
                    step={0.1}
                    value={alpha}
                    onChange={(e) => setAlpha(parseFloat(e.target.value))}
                    className="w-full accent-blue-600 cursor-pointer"
                  />
                </div>

                <button
                  onClick={handleBuildCircuit}
                  disabled={isBuildingCircuit}
                  className="w-full flex items-center justify-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 font-bold text-white hover:bg-blue-700 disabled:opacity-50 transition-all shadow-xs"
                >
                  {isBuildingCircuit ? (
                    <>
                      <RotateCcw className="h-4 w-4 animate-spin" />
                      Compiling Feature Circuit...
                    </>
                  ) : (
                    <>
                      <Zap className="h-4 w-4" />
                      Compile Quantum Feature Circuit
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* Circuit Inspector Output (7 cols) */}
            <div className="lg:col-span-7 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between border-b border-slate-100 pb-3 mb-4">
                  <div className="flex items-center gap-2">
                    <FileCode className="h-4 w-4 text-purple-600" />
                    <h3 className="font-display text-sm font-bold text-slate-900">
                      Circuit Topology & Quantum Assembly Diagram
                    </h3>
                  </div>
                  {builtCircuit && (
                    <div className="flex items-center gap-2 text-[11px] font-mono">
                      <span className="bg-purple-50 text-purple-700 font-bold px-2 py-0.5 rounded border border-purple-200">
                        Depth: {builtCircuit.circuit_depth}
                      </span>
                      <span className="bg-blue-50 text-blue-700 font-bold px-2 py-0.5 rounded border border-blue-200">
                        Total Gates: {builtCircuit.total_gates}
                      </span>
                      <span className="bg-amber-50 text-amber-700 font-bold px-2 py-0.5 rounded border border-amber-200">
                        2Q Gates: {builtCircuit.two_qubit_gates}
                      </span>
                    </div>
                  )}
                </div>

                {builtCircuit ? (
                  <div className="rounded-xl bg-slate-950 p-4 font-mono text-[11px] text-emerald-400 overflow-x-auto max-h-[300px] leading-snug">
                    <pre>{builtCircuit.circuit_text_diagram}</pre>
                  </div>
                ) : (
                  <div className="flex flex-col items-center justify-center h-48 rounded-xl border border-dashed border-slate-200 bg-slate-50/50 p-6 text-center text-xs text-slate-400">
                    <Network className="h-8 w-8 text-slate-300 mb-2 stroke-1" />
                    <span>Click "Compile Quantum Feature Circuit" to synthesize and inspect gate schedules.</span>
                  </div>
                )}
              </div>

              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500">
                <span><b>Feature State:</b> |ϕ(x)⟩ = U_ϕ(x)|0⟩^⊗n</span>
                <span><b>Encoding:</b> Non-linear Havlíček phase interactions</span>
              </div>
            </div>
          </div>

          {/* Interactive Pairwise Fidelity Calculator */}
          <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-xs space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <h3 className="font-display text-base font-bold text-slate-900">
                  Pairwise Quantum Transition Fidelity Calculator
                </h3>
                <p className="text-xs text-slate-500">
                  Evaluates kernel inner product K(x_1, x_2) = |⟨ϕ(x_1)|ϕ(x_2)⟩|² using exact Statevector vs AerSimulator finite shots.
                </p>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-xs font-medium text-slate-600">Mode:</span>
                <button
                  onClick={() => setFidelityMode("statevector")}
                  className={cn(
                    "px-2.5 py-1 rounded-lg text-xs font-bold transition-all",
                    fidelityMode === "statevector"
                      ? "bg-blue-600 text-white shadow-2xs"
                      : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                  )}
                >
                  Exact Statevector
                </button>
                <button
                  onClick={() => setFidelityMode("shots")}
                  className={cn(
                    "px-2.5 py-1 rounded-lg text-xs font-bold transition-all",
                    fidelityMode === "shots"
                      ? "bg-blue-600 text-white shadow-2xs"
                      : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                  )}
                >
                  Finite Shots (Aer)
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 text-xs">
              <div className="space-y-1">
                <label className="font-medium text-slate-700">Vector x₁ (comma-separated):</label>
                <input
                  type="text"
                  value={pairX1}
                  onChange={(e) => setPairX1(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50/50 p-2 font-mono text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
                />
              </div>

              <div className="space-y-1">
                <label className="font-medium text-slate-700">Vector x₂ (comma-separated):</label>
                <input
                  type="text"
                  value={pairX2}
                  onChange={(e) => setPairX2(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50/50 p-2 font-mono text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
                />
              </div>

              <div className="flex items-end">
                <button
                  onClick={handleComputeFidelity}
                  disabled={isComputingFidelity}
                  className="w-full flex items-center justify-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 font-bold text-white hover:bg-slate-800 disabled:opacity-50 transition-all shadow-xs"
                >
                  {isComputingFidelity ? (
                    <>
                      <RotateCcw className="h-4 w-4 animate-spin text-blue-400" />
                      Evaluating Overlap...
                    </>
                  ) : (
                    <>
                      <Play className="h-4 w-4 text-emerald-400" />
                      Compute Quantum Kernel Overlap
                    </>
                  )}
                </button>
              </div>
            </div>

            {fidelityResult && (
              <div className="rounded-xl border border-blue-200 bg-blue-50/50 p-4 space-y-3 animate-fadeIn">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-blue-100 pb-2">
                  <span className="font-mono text-xs font-bold text-blue-900 uppercase">
                    Kernel Fidelity: K(x₁, x₂) = {fidelityResult.fidelity.toFixed(6)}
                  </span>
                  <span className="text-[11px] font-mono text-blue-700">
                    Execution Time: {fidelityResult.computation_time_ms} ms • Mode: {fidelityResult.mode_used}
                  </span>
                </div>

                {fidelityResult.shots_discrepancy !== undefined && fidelityResult.shots_discrepancy !== null && (
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
                    <div className="rounded-lg bg-white p-2.5 border border-blue-100">
                      <div className="text-[10px] text-slate-500">Exact Statevector</div>
                      <div className="font-bold text-slate-800">{fidelityResult.statevector_fidelity?.toFixed(6)}</div>
                    </div>
                    <div className="rounded-lg bg-white p-2.5 border border-blue-100">
                      <div className="text-[10px] text-slate-500">Aer Simulator Shots</div>
                      <div className="font-bold text-slate-800">{fidelityResult.shots_fidelity?.toFixed(6)}</div>
                    </div>
                    <div className="rounded-lg bg-white p-2.5 border border-blue-100">
                      <div className="text-[10px] text-slate-500">Shot Noise Discrepancy</div>
                      <div className="font-bold text-amber-700">±{fidelityResult.shots_discrepancy?.toFixed(6)}</div>
                    </div>
                    <div className="rounded-lg bg-white p-2.5 border border-blue-100">
                      <div className="text-[10px] text-slate-500">P(00...0) Zero Counts</div>
                      <div className="font-bold text-emerald-700">
                        {fidelityResult.zero_state_counts} / {fidelityResult.total_shots}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── VIEW 2: INTERACTIVE GRAM MATRIX & SPECTRAL VALIDATION ──────── */}
      {activeView === "gram_matrix" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-xs space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
              <div>
                <h3 className="font-display text-base font-bold text-slate-900">
                  Full Quantum Gram Training Matrix K[i, j]
                </h3>
                <p className="text-xs text-slate-500">
                  Evaluates symmetric pairwise transition matrix K_ij = |⟨ϕ(x_i)|ϕ(x_j)⟩|² with unit diagonal and positive semi-definiteness.
                </p>
              </div>

              <div className="flex items-center gap-3">
                <div className="flex items-center gap-2 text-xs">
                  <span className="font-medium text-slate-600">Sample Size:</span>
                  <select
                    value={matrixSampleSize}
                    onChange={(e) => setMatrixSampleSize(parseInt(e.target.value))}
                    className="rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-mono font-bold text-slate-800"
                  >
                    <option value={10}>10 Samples (45 pairs)</option>
                    <option value={20}>20 Samples (190 pairs)</option>
                    <option value={30}>30 Samples (435 pairs)</option>
                  </select>
                </div>

                <button
                  onClick={handleComputeMatrix}
                  disabled={isComputingMatrix}
                  className="flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2 text-xs font-bold text-white hover:bg-blue-700 disabled:opacity-50 transition-all shadow-xs"
                >
                  {isComputingMatrix ? (
                    <>
                      <RotateCcw className="h-3.5 w-3.5 animate-spin" />
                      Computing Gram Matrix...
                    </>
                  ) : (
                    <>
                      <Grid className="h-3.5 w-3.5" />
                      Compute Gram Matrix
                    </>
                  )}
                </button>
              </div>
            </div>

            {matrixResult ? (
              <div className="space-y-6 animate-fadeIn">
                {/* Validation Metrics Grid */}
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
                  <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                    <div className="text-[10px] text-slate-500 font-sans">Symmetry (K = Kᵀ)</div>
                    <div className="flex items-center gap-1.5 mt-1 font-bold text-emerald-700">
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      {matrixResult.validation.is_symmetric ? "Strictly Symmetric" : "Asymmetric"}
                    </div>
                    <div className="text-[10px] text-slate-400 mt-0.5">
                      Max diff: {matrixResult.validation.symmetry_error.toExponential(2)}
                    </div>
                  </div>

                  <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                    <div className="text-[10px] text-slate-500 font-sans">Diagonal K[i, i] = 1.0</div>
                    <div className="flex items-center gap-1.5 mt-1 font-bold text-emerald-700">
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      {matrixResult.validation.diagonal_valid ? "Normalized 1.0" : "Invalid Diagonal"}
                    </div>
                    <div className="text-[10px] text-slate-400 mt-0.5">
                      Min: {matrixResult.validation.diagonal_min.toFixed(4)} • Max: {matrixResult.validation.diagonal_max.toFixed(4)}
                    </div>
                  </div>

                  <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                    <div className="text-[10px] text-slate-500 font-sans">Positive Semi-Definite (K ⪰ 0)</div>
                    <div className="flex items-center gap-1.5 mt-1 font-bold text-emerald-700">
                      <ShieldCheck className="h-3.5 w-3.5" />
                      {matrixResult.validation.is_psd ? "PSD Valid" : "Negative Eigenvalues"}
                    </div>
                    <div className="text-[10px] text-slate-400 mt-0.5">
                      λ_min: {matrixResult.validation.min_eigenvalue.toFixed(4)}
                    </div>
                  </div>

                  <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                    <div className="text-[10px] text-slate-500 font-sans">Circuit Optimization</div>
                    <div className="mt-1 font-bold text-blue-700">
                      {matrixResult.unique_pairs_computed} Unique Pairs
                    </div>
                    <div className="text-[10px] text-slate-400 mt-0.5">
                      Evaluated in {matrixResult.computation_time_ms} ms
                    </div>
                  </div>
                </div>

                {/* Heatmap Visual Grid */}
                <div className="rounded-xl border border-slate-200 bg-slate-900 p-4 space-y-2">
                  <div className="flex items-center justify-between text-xs text-slate-400 font-mono">
                    <span>Kernel Matrix Heatmap Preview ({matrixResult.matrix_preview.length} × {matrixResult.matrix_preview.length})</span>
                    <span>Range: [0.0 (Black/Blue) → 1.0 (Bright Amber)]</span>
                  </div>

                  <div
                    className="grid gap-1 overflow-x-auto p-2"
                    style={{
                      gridTemplateColumns: `repeat(${matrixResult.matrix_preview.length}, minmax(28px, 1fr))`,
                    }}
                  >
                    {matrixResult.matrix_preview.map((row, i) =>
                      row.map((val, j) => {
                        // Color interpolation from dark purple/blue to vibrant amber/yellow
                        const intensity = Math.max(0, Math.min(1, val));
                        const red = Math.round(intensity * 255);
                        const green = Math.round(intensity * 180);
                        const blue = Math.round((1 - intensity) * 120);
                        return (
                          <div
                            key={`${i}-${j}`}
                            title={`K[${i}, ${j}] = ${val.toFixed(4)}`}
                            className="aspect-square rounded flex items-center justify-center text-[9px] font-mono font-bold cursor-pointer transition-transform hover:scale-125 hover:z-10 shadow-2xs"
                            style={{
                              backgroundColor: `rgb(${red}, ${green}, ${blue})`,
                              color: intensity > 0.6 ? "#0f172a" : "#f8fafc",
                            }}
                          >
                            {val.toFixed(2)}
                          </div>
                        );
                      })
                    )}
                  </div>
                </div>
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center h-48 rounded-xl border border-dashed border-slate-200 bg-slate-50/50 p-6 text-center text-xs text-slate-400">
                <Grid className="h-8 w-8 text-slate-300 mb-2 stroke-1" />
                <span>Click "Compute Gram Matrix" to construct the full symmetric quantum feature kernel.</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── VIEW 3: QSVM MODEL TRAINING & DECISION BOUNDARY ─────────── */}
      {activeView === "qsvm_train" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Control Panel (4 cols) */}
            <div className="lg:col-span-4 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs space-y-4">
              <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                <Sparkles className="h-4 w-4 text-amber-500" />
                <h3 className="font-display text-sm font-bold text-slate-900">
                  QSVM Hyperparameters & Training Setup
                </h3>
              </div>

              <div className="space-y-3.5 text-xs">
                {/* Dataset Selector */}
                <div className="space-y-1">
                  <label className="font-medium text-slate-700">Target Dataset:</label>
                  <select
                    value={trainDataset}
                    onChange={(e) => setTrainDataset(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 bg-slate-50/50 p-2 text-xs font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
                  >
                    {KERNEL_DATASETS.map((d) => (
                      <option key={d.id} value={d.id}>
                        {d.name} ({d.provenance})
                      </option>
                    ))}
                  </select>
                </div>

                {/* Samples */}
                <div className="space-y-1">
                  <div className="flex justify-between font-medium text-slate-700">
                    <span>Sample Size:</span>
                    <span className="font-mono font-bold text-blue-700">{trainSamples} Samples</span>
                  </div>
                  <input
                    type="range"
                    min={20}
                    max={80}
                    step={10}
                    value={trainSamples}
                    onChange={(e) => setTrainSamples(parseInt(e.target.value))}
                    className="w-full accent-blue-600 cursor-pointer"
                  />
                </div>

                {/* SVM Penalty C */}
                <div className="space-y-1">
                  <div className="flex justify-between font-medium text-slate-700">
                    <span>Regularization C:</span>
                    <span className="font-mono font-bold text-blue-700">{trainC.toFixed(1)}</span>
                  </div>
                  <input
                    type="range"
                    min={0.1}
                    max={10.0}
                    step={0.5}
                    value={trainC}
                    onChange={(e) => setTrainC(parseFloat(e.target.value))}
                    className="w-full accent-blue-600 cursor-pointer"
                  />
                </div>

                {/* Mode */}
                <div className="space-y-1">
                  <label className="font-medium text-slate-700">Quantum Execution Engine:</label>
                  <select
                    value={trainMode}
                    onChange={(e) => setTrainMode(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 bg-slate-50/50 p-2 text-xs font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
                  >
                    <option value="statevector">Exact Statevector (Deterministic CPU)</option>
                    <option value="shots">Aer Simulator (1024 Shots w/ Noise)</option>
                  </select>
                </div>

                <button
                  onClick={handleTrainQSVM}
                  disabled={isTrainingQSVM}
                  className="w-full flex items-center justify-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 font-bold text-white hover:bg-slate-800 disabled:opacity-50 transition-all shadow-xs"
                >
                  {isTrainingQSVM ? (
                    <>
                      <RotateCcw className="h-4 w-4 animate-spin text-amber-400" />
                      Computing Quantum Kernel & Fitting SVC...
                    </>
                  ) : (
                    <>
                      <Play className="h-4 w-4 text-emerald-400" />
                      Train Quantum Support Vector Machine
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* Results & Support Vectors (8 cols) */}
            <div className="lg:col-span-8 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <div className="flex items-center gap-2">
                  <Activity className="h-4 w-4 text-emerald-600" />
                  <h3 className="font-display text-sm font-bold text-slate-900">
                    QSVM Training Metrics & Support Vector Margin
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
                  {/* Top Level Metric Cards */}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
                    <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                      <div className="text-[10px] text-slate-500 font-sans">Train Accuracy</div>
                      <div className="text-lg font-bold text-slate-900 mt-1">
                        {(trainResult.train_accuracy * 100).toFixed(1)}%
                      </div>
                      <div className="text-[10px] text-slate-400 mt-0.5">
                        {trainResult.train_samples} Train Samples
                      </div>
                    </div>

                    <div className="rounded-xl border border-blue-200 bg-blue-50/40 p-3">
                      <div className="text-[10px] text-blue-700 font-sans font-semibold">Test Accuracy</div>
                      <div className="text-lg font-bold text-blue-900 mt-1">
                        {(trainResult.test_accuracy * 100).toFixed(1)}%
                      </div>
                      <div className="text-[10px] text-blue-600 mt-0.5">
                        {trainResult.test_samples} Test Samples
                      </div>
                    </div>

                    <div className="rounded-xl border border-purple-200 bg-purple-50/40 p-3">
                      <div className="text-[10px] text-purple-700 font-sans font-semibold">Support Vectors</div>
                      <div className="text-lg font-bold text-purple-900 mt-1">
                        {trainResult.num_support_vectors}
                      </div>
                      <div className="text-[10px] text-purple-600 mt-0.5">
                        Ratio: {(trainResult.support_vector_ratio * 100).toFixed(1)}%
                      </div>
                    </div>

                    <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                      <div className="text-[10px] text-slate-500 font-sans">Total Pipeline Time</div>
                      <div className="text-lg font-bold text-slate-900 mt-1">
                        {trainResult.total_time_ms.toFixed(0)} ms
                      </div>
                      <div className="text-[10px] text-slate-400 mt-0.5">
                        Kernel: {trainResult.kernel_build_time_ms.toFixed(0)}ms
                      </div>
                    </div>
                  </div>

                  {/* Confusion Matrix & Classification Breakdown */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {/* Confusion Matrix */}
                    {trainResult.confusion_matrix && (
                      <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3.5 space-y-2">
                        <div className="flex items-center justify-between text-xs font-bold text-slate-800">
                          <span>Empirical Confusion Matrix</span>
                          <span className="font-mono text-[10px] text-slate-500">Test Split</span>
                        </div>
                        <div className="grid grid-cols-2 gap-2 text-center text-xs font-mono">
                          <div className="rounded-lg bg-emerald-100/70 p-2 border border-emerald-200 text-emerald-900">
                            <div className="text-[10px] text-emerald-700">True Negative</div>
                            <div className="font-bold text-sm">{trainResult.confusion_matrix[0]?.[0] ?? 0}</div>
                          </div>
                          <div className="rounded-lg bg-rose-100/70 p-2 border border-rose-200 text-rose-900">
                            <div className="text-[10px] text-rose-700">False Positive</div>
                            <div className="font-bold text-sm">{trainResult.confusion_matrix[0]?.[1] ?? 0}</div>
                          </div>
                          <div className="rounded-lg bg-rose-100/70 p-2 border border-rose-200 text-rose-900">
                            <div className="text-[10px] text-rose-700">False Negative</div>
                            <div className="font-bold text-sm">{trainResult.confusion_matrix[1]?.[0] ?? 0}</div>
                          </div>
                          <div className="rounded-lg bg-emerald-100/70 p-2 border border-emerald-200 text-emerald-900">
                            <div className="text-[10px] text-emerald-700">True Positive</div>
                            <div className="font-bold text-sm">{trainResult.confusion_matrix[1]?.[1] ?? 0}</div>
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Inference Sandbox */}
                    <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-3.5 space-y-2">
                      <div className="flex items-center justify-between text-xs font-bold text-slate-800">
                        <span>Live Quantum Decision Sandbox</span>
                        <span className="font-mono text-[10px] text-slate-500">Inference</span>
                      </div>
                      <div className="flex gap-2">
                        <input
                          type="text"
                          value={sandboxInput}
                          onChange={(e) => setSandboxInput(e.target.value)}
                          placeholder="0.5, 0.5"
                          className="flex-1 rounded-xl border border-slate-200 bg-white p-2 font-mono text-xs text-slate-800 focus:outline-none"
                        />
                        <button
                          onClick={handlePredictSandbox}
                          disabled={isPredicting}
                          className="rounded-xl bg-blue-600 px-3 py-2 text-xs font-bold text-white hover:bg-blue-700 disabled:opacity-50"
                        >
                          {isPredicting ? "..." : "Evaluate"}
                        </button>
                      </div>

                      {sandboxResult && (
                        <div className="mt-2 rounded-lg bg-white p-2.5 border border-slate-200 flex items-center justify-between text-xs font-mono">
                          <span>
                            Prediction: <b>Class {sandboxResult.predictions[0]}</b>
                          </span>
                          <span className="text-slate-500">
                            Score: {sandboxResult.decision_scores?.[0]?.[0] ?? "N/A"} ({sandboxResult.inference_time_ms}ms)
                          </span>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center h-48 rounded-xl border border-dashed border-slate-200 bg-slate-50/50 p-6 text-center text-xs text-slate-400">
                  <Sparkles className="h-8 w-8 text-slate-300 mb-2 stroke-1" />
                  <span>Configure hyperparameters and click "Train Quantum Support Vector Machine" to begin.</span>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ── VIEW 4: 7-MODEL FAIR CLASSICAL BENCHMARK ─────────────────── */}
      {activeView === "benchmark" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-xs space-y-5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
              <div>
                <h3 className="font-display text-base font-bold text-slate-900">
                  7-Model Fair Classical vs Quantum Benchmark Suite
                </h3>
                <p className="text-xs text-slate-500">
                  Evaluates QSVM against 6 classical models on strictly identical train/test splits with zero data leakage.
                </p>
              </div>

              <div className="flex items-center gap-3">
                <select
                  value={benchmarkDataset}
                  onChange={(e) => setBenchmarkDataset(e.target.value)}
                  className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800"
                >
                  {KERNEL_DATASETS.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.name} ({d.provenance})
                    </option>
                  ))}
                </select>

                <button
                  onClick={handleRunBenchmark}
                  disabled={isRunningBenchmark}
                  className="flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2 text-xs font-bold text-white hover:bg-blue-700 disabled:opacity-50 transition-all shadow-xs"
                >
                  {isRunningBenchmark ? (
                    <>
                      <RotateCcw className="h-3.5 w-3.5 animate-spin" />
                      Benchmarking 7 Models...
                    </>
                  ) : (
                    <>
                      <Scale className="h-3.5 w-3.5" />
                      Run Comparative Benchmark
                    </>
                  )}
                </button>
              </div>
            </div>

            {benchmarkResult ? (
              <div className="space-y-6 animate-fadeIn">
                {/* Summary Banner */}
                <div className="rounded-xl border border-blue-200 bg-blue-50/60 p-3.5 text-xs text-blue-950 flex items-center justify-between gap-3">
                  <div>
                    <span className="font-bold">Comparative Outcome: </span>
                    {benchmarkResult.comparison_summary}
                  </div>
                  {benchmarkResult.kernel_alignment !== null && benchmarkResult.kernel_alignment !== undefined && (
                    <div className="font-mono text-[11px] bg-blue-100/70 text-blue-800 font-bold px-2 py-1 rounded">
                      Kernel Alignment: {benchmarkResult.kernel_alignment.toFixed(4)}
                    </div>
                  )}
                </div>

                {/* Recharts Bar Comparison */}
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={benchmarkResult.models}
                      margin={{ top: 10, right: 10, left: -20, bottom: 20 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                      <XAxis
                        dataKey="model_name"
                        stroke="#64748b"
                        fontSize={11}
                        interval={0}
                        angle={-15}
                        textAnchor="end"
                      />
                      <YAxis domain={[0, 1]} stroke="#64748b" fontSize={11} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#0f172a",
                          borderRadius: "0.75rem",
                          border: "none",
                          color: "#f8fafc",
                          fontSize: "11px",
                        }}
                        formatter={(val: any) => [`${(Number(val) * 100).toFixed(1)}%`, "Test Accuracy"]}
                      />
                      <Bar dataKey="accuracy" radius={[6, 6, 0, 0]}>
                        {benchmarkResult.models.map((entry, index) => (
                          <Cell
                            key={`cell-${index}`}
                            fill={entry.model_family === "Quantum" ? "#8b5cf6" : "#3b82f6"}
                          />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                {/* Detailed Comparison Table */}
                <div className="rounded-xl border border-slate-200 overflow-hidden text-xs">
                  <table className="w-full text-left border-collapse">
                    <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-mono text-[10px] uppercase">
                      <tr>
                        <th className="py-2.5 px-3">Model</th>
                        <th className="py-2.5 px-3">Family</th>
                        <th className="py-2.5 px-3">Kernel / Solver</th>
                        <th className="py-2.5 px-3 text-right">Accuracy</th>
                        <th className="py-2.5 px-3 text-right">F1 Score</th>
                        <th className="py-2.5 px-3 text-right">Train Time</th>
                        <th className="py-2.5 px-3 text-right">Inference</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 font-mono">
                      {benchmarkResult.models.map((m, idx) => (
                        <tr
                          key={idx}
                          className={cn(
                            "hover:bg-slate-50/80 transition-colors",
                            m.model_family === "Quantum" ? "bg-purple-50/30 font-bold" : ""
                          )}
                        >
                          <td className="py-2.5 px-3 font-sans text-slate-900">{m.model_name}</td>
                          <td className="py-2.5 px-3">
                            <span
                              className={cn(
                                "px-2 py-0.5 rounded text-[10px] font-bold uppercase",
                                m.model_family === "Quantum"
                                  ? "bg-purple-100 text-purple-700"
                                  : "bg-slate-100 text-slate-600"
                              )}
                            >
                              {m.model_family}
                            </span>
                          </td>
                          <td className="py-2.5 px-3 text-slate-600">{m.kernel_type}</td>
                          <td className="py-2.5 px-3 text-right text-slate-900">{(m.accuracy * 100).toFixed(1)}%</td>
                          <td className="py-2.5 px-3 text-right text-slate-700">{(m.f1_score * 100).toFixed(1)}%</td>
                          <td className="py-2.5 px-3 text-right text-slate-500">{m.training_time_ms.toFixed(1)} ms</td>
                          <td className="py-2.5 px-3 text-right text-slate-500">{m.inference_time_ms.toFixed(1)} ms</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center h-48 rounded-xl border border-dashed border-slate-200 bg-slate-50/50 p-6 text-center text-xs text-slate-400">
                <Scale className="h-8 w-8 text-slate-300 mb-2 stroke-1" />
                <span>Select a benchmark dataset and click "Run Comparative Benchmark" to execute fair 7-model testing.</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── VIEW 5: REAL ESTATE & INFRASTRUCTURE DOMAIN SHOWCASE ────── */}
      {activeView === "real_estate" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-xs space-y-5">
            <div>
              <h3 className="font-display text-base font-bold text-slate-900">
                Domain Intelligence: Indian Real Estate & Critical Infrastructure
              </h3>
              <p className="text-xs text-slate-500">
                Evaluating quantum kernel feature mapping on spatial development suitability, multi-hazard vulnerability, and commercial investment opportunities.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {/* Scenario 1: Pune Land Suitability */}
              <div className="rounded-2xl border border-slate-200 bg-slate-50/50 p-4 space-y-3 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-mono text-[10px] font-bold uppercase text-amber-700 bg-amber-100 px-1.5 py-0.5 rounded">
                      SYNTHETIC DOMAIN
                    </span>
                    <Building2 className="h-4 w-4 text-amber-600" />
                  </div>
                  <h4 className="font-display text-sm font-bold text-slate-900">
                    Pune Land Suitability
                  </h4>
                  <p className="text-[11px] text-slate-500 mt-1 leading-relaxed">
                    Classifies parcel development feasibility based on FSI utilization potential, groundwater depth, arterial road frontage, and Pune Metro proximity.
                  </p>
                </div>
                <button
                  onClick={() => {
                    setTrainDataset("pune_land_suitability");
                    setActiveView("qsvm_train");
                  }}
                  className="w-full flex items-center justify-center gap-1.5 rounded-xl bg-white border border-slate-200 p-2 text-xs font-bold text-slate-800 hover:bg-slate-100 transition-colors shadow-2xs"
                >
                  <span>Launch in QSVM Trainer</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </button>
              </div>

              {/* Scenario 2: Infrastructure Risk */}
              <div className="rounded-2xl border border-slate-200 bg-slate-50/50 p-4 space-y-3 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-mono text-[10px] font-bold uppercase text-rose-700 bg-rose-100 px-1.5 py-0.5 rounded">
                      SYNTHETIC DOMAIN
                    </span>
                    <ShieldAlert className="h-4 w-4 text-rose-600" />
                  </div>
                  <h4 className="font-display text-sm font-bold text-slate-900">
                    Multi-Hazard Risk Triage
                  </h4>
                  <p className="text-[11px] text-slate-500 mt-1 leading-relaxed">
                    Triage classification (Low, Moderate, Critical) for civic infrastructure assets across peak ground acceleration, flood recurrence, and soil shear.
                  </p>
                </div>
                <button
                  onClick={() => {
                    setTrainDataset("infrastructure_risk");
                    setActiveView("qsvm_train");
                  }}
                  className="w-full flex items-center justify-center gap-1.5 rounded-xl bg-white border border-slate-200 p-2 text-xs font-bold text-slate-800 hover:bg-slate-100 transition-colors shadow-2xs"
                >
                  <span>Launch in QSVM Trainer</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </button>
              </div>

              {/* Scenario 3: Property Investment */}
              <div className="rounded-2xl border border-slate-200 bg-slate-50/50 p-4 space-y-3 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-mono text-[10px] font-bold uppercase text-emerald-700 bg-emerald-100 px-1.5 py-0.5 rounded">
                      SYNTHETIC DOMAIN
                    </span>
                    <TrendingUp className="h-4 w-4 text-emerald-600" />
                  </div>
                  <h4 className="font-display text-sm font-bold text-slate-900">
                    Commercial Property ROI
                  </h4>
                  <p className="text-[11px] text-slate-500 mt-1 leading-relaxed">
                    Predicts high-yield commercial real estate opportunities based on current rental yields, 5-year capital growth rates, and grade-A occupancy rates.
                  </p>
                </div>
                <button
                  onClick={() => {
                    setTrainDataset("property_investment");
                    setActiveView("qsvm_train");
                  }}
                  className="w-full flex items-center justify-center gap-1.5 rounded-xl bg-white border border-slate-200 p-2 text-xs font-bold text-slate-800 hover:bg-slate-100 transition-colors shadow-2xs"
                >
                  <span>Launch in QSVM Trainer</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ── VIEW 6: HISTORICAL EXPERIMENT LEDGER ──────────────────────── */}
      {activeView === "experiments" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-xs space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <h3 className="font-display text-base font-bold text-slate-900">
                  QSVM Training Experiment Ledger
                </h3>
                <p className="text-xs text-slate-500">
                  Immutable record of executed quantum kernel runs, support vector counts, and test accuracies.
                </p>
              </div>
              <button
                onClick={fetchExperiments}
                disabled={loadingExperiments}
                className="flex items-center gap-1.5 rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-bold text-slate-700 hover:bg-slate-100"
              >
                <RotateCcw className={cn("h-3.5 w-3.5", loadingExperiments && "animate-spin")} />
                Refresh
              </button>
            </div>

            {experiments.length > 0 ? (
              <div className="rounded-xl border border-slate-200 overflow-hidden text-xs">
                <table className="w-full text-left border-collapse">
                  <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-mono text-[10px] uppercase">
                    <tr>
                      <th className="py-2.5 px-3">Experiment ID</th>
                      <th className="py-2.5 px-3">Dataset</th>
                      <th className="py-2.5 px-3">Provenance</th>
                      <th className="py-2.5 px-3">Feature Map</th>
                      <th className="py-2.5 px-3 text-right">Support Vectors</th>
                      <th className="py-2.5 px-3 text-right">Test Accuracy</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 font-mono">
                    {experiments.map((exp) => (
                      <tr key={exp.experiment_id} className="hover:bg-slate-50/80 transition-colors">
                        <td className="py-2.5 px-3 font-bold text-blue-700">{exp.experiment_id}</td>
                        <td className="py-2.5 px-3 font-sans text-slate-900">{exp.dataset_name}</td>
                        <td className="py-2.5 px-3">
                          <span className="px-1.5 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-600">
                            {exp.dataset_provenance}
                          </span>
                        </td>
                        <td className="py-2.5 px-3 text-slate-600 uppercase">{exp.feature_map_type}</td>
                        <td className="py-2.5 px-3 text-right text-purple-700 font-bold">{exp.num_support_vectors}</td>
                        <td className="py-2.5 px-3 text-right font-bold text-slate-900">
                          {(exp.test_accuracy * 100).toFixed(1)}%
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center h-40 rounded-xl border border-dashed border-slate-200 bg-slate-50/50 p-6 text-center text-xs text-slate-400">
                <ListOrdered className="h-8 w-8 text-slate-300 mb-2 stroke-1" />
                <span>No historical experiments recorded in current session.</span>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

