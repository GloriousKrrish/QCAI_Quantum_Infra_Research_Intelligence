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
  Legend,
  Cell,
} from "recharts";
import { cn } from "../../lib/utils";
import {
  getQNNHealth,
  getQNNArchitectures,
  getQNNObservables,
  buildQNNCircuit,
  trainQNNModel,
  runQNNBenchmark,
  getQNNExperiments,
  type QNNHealthResponse,
  type QNNArchitectureListResponse,
  type QNNObservableListResponse,
  type QNNCircuitBuildResponse,
  type QNNTrainResponse,
  type QNNBenchmarkResponse,
} from "../../lib/api";

type QNNViewMode = "architectures" | "train" | "benchmark" | "real_estate" | "experiments";

interface DatasetMeta {
  id: string;
  name: string;
  task: "binary_classification" | "multiclass_classification" | "regression";
  features: number;
  classes: number;
  provenance: string;
  description: string;
}

const QNN_DATASETS: DatasetMeta[] = [
  {
    id: "moons",
    name: "Interleaving Moons",
    task: "binary_classification",
    features: 2,
    classes: 2,
    provenance: "SYNTHETIC",
    description: "Two interleaving half-moons; validates non-linear decision boundary capabilities.",
  },
  {
    id: "circles",
    name: "Concentric Circles",
    task: "binary_classification",
    features: 2,
    classes: 2,
    provenance: "SYNTHETIC",
    description: "Concentric circles; tests radial feature mapping and non-linear quantum kernels.",
  },
  {
    id: "multiclass_blobs",
    name: "3-Class Clustered Blobs",
    task: "multiclass_classification",
    features: 3,
    classes: 3,
    provenance: "SYNTHETIC",
    description: "3-cluster Gaussian spatial partitions for multi-class classification and softmax testing.",
  },
  {
    id: "nonlinear_sine",
    name: "Non-linear Sine Function",
    task: "regression",
    features: 1,
    classes: 1,
    provenance: "SYNTHETIC",
    description: "Continuous 1D sinusoidal regression: y = sin(2πx) + ε; tests continuous output heads.",
  },
  {
    id: "pune_land_suitability",
    name: "Pune Land Suitability",
    task: "binary_classification",
    features: 4,
    classes: 2,
    provenance: "SYNTHETIC",
    description: "Parcel slope, metro distance, flood hazard index & road width suitability classification.",
  },
  {
    id: "infrastructure_risk_multiclass",
    name: "Infrastructure Vulnerability",
    task: "multiclass_classification",
    features: 4,
    classes: 3,
    provenance: "SYNTHETIC",
    description: "3-level hazard risk (Low, Moderate, Critical) based on seismic PGA and flood return period.",
  },
  {
    id: "commercial_property_valuation",
    name: "Commercial Property Valuation",
    task: "regression",
    features: 4,
    classes: 1,
    provenance: "SYNTHETIC",
    description: "Continuous real estate price per sq.ft regression based on FSI, transit distance & footfall.",
  },
];

export default function QNNLab() {
  const [viewMode, setViewMode] = useState<QNNViewMode>("train");

  // Health and capabilities
  const [health, setHealth] = useState<QNNHealthResponse | null>(null);
  const [archCatalog, setArchCatalog] = useState<QNNArchitectureListResponse | null>(null);
  const [obsCatalog, setObsCatalog] = useState<QNNObservableListResponse | null>(null);

  // Configuration State
  const [selectedDatasetId, setSelectedDatasetId] = useState<string>("moons");
  const [numQubits, setNumQubits] = useState<number>(2);
  const [quantumLayerType, setQuantumLayerType] = useState<string>("hardware_efficient");
  const [numLayers, setNumLayers] = useState<number>(1);
  const [selectedObservables, setSelectedObservables] = useState<string[]>(["Z0", "Z1"]);
  const [optimizer, setOptimizer] = useState<string>("Adam");
  const [learningRate, setLearningRate] = useState<number>(0.08);
  const [maxIter, setMaxIter] = useState<number>(20);
  const [sampleCount, setSampleCount] = useState<number>(80);

  // Circuit inspector state
  const [circuitData, setCircuitData] = useState<QNNCircuitBuildResponse | null>(null);
  const [isBuildingCircuit, setIsBuildingCircuit] = useState<boolean>(false);

  // Training state
  const [isTraining, setIsTraining] = useState<boolean>(false);
  const [trainingResult, setTrainingResult] = useState<QNNTrainResponse | null>(null);
  const [trainError, setTrainError] = useState<string | null>(null);

  // Benchmark state
  const [isBenchmarking, setIsBenchmarking] = useState<boolean>(false);
  const [benchmarkResult, setBenchmarkResult] = useState<QNNBenchmarkResponse | null>(null);
  const [benchmarkError, setBenchmarkError] = useState<string | null>(null);

  // Experiments state
  const [experiments, setExperiments] = useState<any[]>([]);

  const selectedDataset = QNN_DATASETS.find((d) => d.id === selectedDatasetId) || QNN_DATASETS[0];

  // Load health & capabilities on mount
  useEffect(() => {
    async function init() {
      try {
        const [h, a, o] = await Promise.all([
          getQNNHealth(),
          getQNNArchitectures(),
          getQNNObservables(),
        ]);
        setHealth(h);
        setArchCatalog(a);
        setObsCatalog(o);
      } catch (e) {
        console.warn("QNN API health check unreachable:", e);
      }
    }
    init();
  }, []);

  // Re-build circuit preview
  const handleInspectCircuit = useCallback(async () => {
    setIsBuildingCircuit(true);
    try {
      const res = await buildQNNCircuit({
        num_qubits: numQubits,
        input_dim: selectedDataset.features,
        quantum_layers: [
          {
            layer_type: quantumLayerType,
            num_layers: numLayers,
            rotation_gates: ["ry", "rz"],
            entanglement: "linear",
          },
        ],
        observables: selectedObservables,
      });
      setCircuitData(res);
    } catch (e: any) {
      console.error("Circuit build failed:", e);
    } finally {
      setIsBuildingCircuit(false);
    }
  }, [numQubits, selectedDataset.features, quantumLayerType, numLayers, selectedObservables]);

  useEffect(() => {
    handleInspectCircuit();
  }, [handleInspectCircuit]);

  // Execute Training
  const handleTrain = async () => {
    setIsTraining(true);
    setTrainError(null);
    try {
      const res = await trainQNNModel({
        task_type: selectedDataset.task,
        dataset_name: selectedDataset.id,
        num_samples: sampleCount,
        num_qubits: numQubits,
        quantum_layer_type: quantumLayerType,
        num_layers: numLayers,
        observables: selectedObservables,
        optimizer,
        max_iter: maxIter,
        learning_rate: learningRate,
      });
      setTrainingResult(res);
    } catch (e: any) {
      console.error("Training error:", e);
      setTrainError(e.response?.data?.detail || e.message || "Training failed.");
    } finally {
      setIsTraining(false);
    }
  };

  // Execute Classical Benchmark
  const handleBenchmark = async () => {
    setIsBenchmarking(true);
    setBenchmarkError(null);
    try {
      const res = await runQNNBenchmark({
        task_type: selectedDataset.task,
        dataset_name: selectedDataset.id,
        num_samples: sampleCount,
        num_qubits: numQubits,
        num_layers: numLayers,
        quantum_layer_type: quantumLayerType,
        observables: selectedObservables,
        qnn_max_iter: Math.min(25, maxIter),
      });
      setBenchmarkResult(res);
    } catch (e: any) {
      console.error("Benchmark error:", e);
      setBenchmarkError(e.response?.data?.detail || e.message || "Benchmark failed.");
    } finally {
      setIsBenchmarking(false);
    }
  };

  // Load Experiments
  const handleLoadExperiments = async () => {
    try {
      const res = await getQNNExperiments();
      setExperiments(res.experiments || []);
    } catch (e) {
      console.error("Failed to load experiments:", e);
    }
  };

  return (
    <div className="space-y-6">
      {/* ── TOP BANNER ─────────────────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <span className="inline-flex items-center gap-1.5 rounded-md bg-emerald-50 px-2.5 py-0.5 text-xs font-bold text-emerald-700 border border-emerald-200">
                <Sparkles className="h-3 w-3" />
                PHASE 05.3
              </span>
              <span className="inline-flex items-center gap-1.5 rounded-md bg-slate-100 px-2.5 py-0.5 text-xs font-semibold text-slate-700">
                <Cpu className="h-3 w-3 text-slate-500" />
                Qiskit 2.6.2 · Aer 0.18.2
              </span>
              <span className="inline-flex items-center gap-1.5 rounded-md bg-blue-50 px-2.5 py-0.5 text-xs font-semibold text-blue-700 border border-blue-200">
                <ShieldCheck className="h-3 w-3 text-blue-600" />
                Classical CPU Simulation
              </span>
            </div>
            <h2 className="font-display text-xl font-bold text-slate-900 flex items-center gap-2">
              <Network className="h-6 w-6 text-emerald-600" />
              Quantum Neural Network (QNN) Engine
            </h2>
            <p className="text-xs text-slate-500 max-w-3xl">
              Modular hybrid quantum-classical neural networks combining parameter-shift quantum layers, multi-observable Hermitian measurement, and classical post-processing heads across classification and regression tasks.
            </p>
          </div>

          {/* View Mode Tabs */}
          <div className="flex items-center rounded-xl bg-slate-100 p-1 border border-slate-200 text-xs font-medium">
            <button
              onClick={() => setViewMode("train")}
              className={cn(
                "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
                viewMode === "train"
                  ? "bg-white text-slate-900 font-bold shadow-2xs"
                  : "text-slate-600 hover:text-slate-900"
              )}
            >
              <Play className="h-3.5 w-3.5 text-emerald-600" />
              Training Lab
            </button>
            <button
              onClick={() => setViewMode("architectures")}
              className={cn(
                "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
                viewMode === "architectures"
                  ? "bg-white text-slate-900 font-bold shadow-2xs"
                  : "text-slate-600 hover:text-slate-900"
              )}
            >
              <Cpu className="h-3.5 w-3.5 text-blue-600" />
              Circuit Inspector
            </button>
            <button
              onClick={() => setViewMode("benchmark")}
              className={cn(
                "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
                viewMode === "benchmark"
                  ? "bg-white text-slate-900 font-bold shadow-2xs"
                  : "text-slate-600 hover:text-slate-900"
              )}
            >
              <Scale className="h-3.5 w-3.5 text-purple-600" />
              Classical Baselines
            </button>
            <button
              onClick={() => setViewMode("real_estate")}
              className={cn(
                "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
                viewMode === "real_estate"
                  ? "bg-white text-slate-900 font-bold shadow-2xs"
                  : "text-slate-600 hover:text-slate-900"
              )}
            >
              <Building2 className="h-3.5 w-3.5 text-amber-600" />
              Real Estate Suite
            </button>
            <button
              onClick={() => {
                setViewMode("experiments");
                handleLoadExperiments();
              }}
              className={cn(
                "flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all",
                viewMode === "experiments"
                  ? "bg-white text-slate-900 font-bold shadow-2xs"
                  : "text-slate-600 hover:text-slate-900"
              )}
            >
              <ListOrdered className="h-3.5 w-3.5 text-slate-600" />
              Experiments
            </button>
          </div>
        </div>
      </div>

      {/* ── VIEW 1: TRAINING LAB ────────────────────────────────────────── */}
      {viewMode === "train" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Controls Column */}
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-4">
            <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
              <Sliders className="h-4 w-4 text-emerald-600" />
              QNN Hyperparameter Configuration
            </h3>

            {/* Dataset Picker */}
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-700 flex items-center justify-between">
                <span>Target Dataset & Task</span>
                <span className="text-[10px] text-emerald-700 font-bold uppercase tracking-wider bg-emerald-50 px-1.5 py-0.5 rounded border border-emerald-200">
                  {selectedDataset.provenance}
                </span>
              </label>
              <select
                value={selectedDatasetId}
                onChange={(e) => setSelectedDatasetId(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 focus:border-emerald-500 focus:outline-hidden"
              >
                {QNN_DATASETS.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name} ({d.task.replace("_", " ")})
                  </option>
                ))}
              </select>
              <p className="text-[11px] text-slate-500">{selectedDataset.description}</p>
            </div>

            {/* Quantum Layer Architecture */}
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-700">Quantum Neural Layer</label>
              <select
                value={quantumLayerType}
                onChange={(e) => setQuantumLayerType(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 focus:border-emerald-500 focus:outline-hidden"
              >
                <option value="hardware_efficient">Hardware-Efficient Layer (HEA: Ry, Rz + CNOT)</option>
                <option value="strongly_entangling">Strongly Entangling Layer (SEA: 3-Euler + Shifted CNOT)</option>
                <option value="single_qubit_neuron">Single-Qubit Quantum Neuron Bank (Autonomous SU(2))</option>
                <option value="multi_qubit_neuron">Multi-Qubit Quantum Neuron (Entangled Readout)</option>
              </select>
            </div>

            {/* Qubit & Layer Sliders */}
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1">
                <div className="flex justify-between text-xs font-medium text-slate-600">
                  <span>Qubits:</span>
                  <span className="font-bold text-slate-900">{numQubits}</span>
                </div>
                <input
                  type="range"
                  min="2"
                  max="6"
                  value={numQubits}
                  onChange={(e) => setNumQubits(parseInt(e.target.value))}
                  className="w-full accent-emerald-600"
                />
              </div>

              <div className="space-y-1">
                <div className="flex justify-between text-xs font-medium text-slate-600">
                  <span>Layers (L):</span>
                  <span className="font-bold text-slate-900">{numLayers}</span>
                </div>
                <input
                  type="range"
                  min="1"
                  max="3"
                  value={numLayers}
                  onChange={(e) => setNumLayers(parseInt(e.target.value))}
                  className="w-full accent-emerald-600"
                />
              </div>
            </div>

            {/* Observables Checklist */}
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-700">Multi-Observable Readout Vector</label>
              <div className="flex flex-wrap gap-1.5">
                {["Z0", "Z1", "X0", "Y0", "Z0Z1", "Z0X1"].map((obs) => {
                  const isChecked = selectedObservables.includes(obs);
                  return (
                    <button
                      key={obs}
                      type="button"
                      onClick={() => {
                        if (isChecked) {
                          if (selectedObservables.length > 1) {
                            setSelectedObservables(selectedObservables.filter((o) => o !== obs));
                          }
                        } else {
                          setSelectedObservables([...selectedObservables, obs]);
                        }
                      }}
                      className={cn(
                        "rounded-lg px-2.5 py-1 text-xs font-mono font-bold transition-all border",
                        isChecked
                          ? "bg-emerald-50 border-emerald-300 text-emerald-800"
                          : "bg-slate-50 border-slate-200 text-slate-500 hover:bg-slate-100"
                      )}
                    >
                      ⟨{obs}⟩
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Optimizer & Training Params */}
            <div className="grid grid-cols-2 gap-3 pt-1 border-t border-slate-100">
              <div className="space-y-1">
                <label className="text-xs font-semibold text-slate-700">Optimizer</label>
                <select
                  value={optimizer}
                  onChange={(e) => setOptimizer(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs text-slate-800"
                >
                  <option value="Adam">Adam (Adaptive)</option>
                  <option value="COBYLA">COBYLA (Direct)</option>
                  <option value="L-BFGS-B">L-BFGS-B (Quasi-Newton)</option>
                </select>
              </div>

              <div className="space-y-1">
                <label className="text-xs font-semibold text-slate-700">Learning Rate</label>
                <input
                  type="number"
                  step="0.01"
                  min="0.01"
                  max="0.5"
                  value={learningRate}
                  onChange={(e) => setLearningRate(parseFloat(e.target.value))}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs text-slate-800 font-mono"
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1">
                <div className="flex justify-between text-xs text-slate-600">
                  <span>Epochs:</span>
                  <span className="font-bold text-slate-900">{maxIter}</span>
                </div>
                <input
                  type="range"
                  min="5"
                  max="50"
                  step="5"
                  value={maxIter}
                  onChange={(e) => setMaxIter(parseInt(e.target.value))}
                  className="w-full accent-emerald-600"
                />
              </div>

              <div className="space-y-1">
                <div className="flex justify-between text-xs text-slate-600">
                  <span>Samples:</span>
                  <span className="font-bold text-slate-900">{sampleCount}</span>
                </div>
                <input
                  type="range"
                  min="40"
                  max="160"
                  step="20"
                  value={sampleCount}
                  onChange={(e) => setSampleCount(parseInt(e.target.value))}
                  className="w-full accent-emerald-600"
                />
              </div>
            </div>

            {/* Launch Training Button */}
            <button
              onClick={handleTrain}
              disabled={isTraining}
              className="w-full flex items-center justify-center gap-2 rounded-xl bg-emerald-600 py-2.5 px-4 text-xs font-bold text-white shadow-xs hover:bg-emerald-700 disabled:opacity-50 transition-all cursor-pointer"
            >
              {isTraining ? (
                <>
                  <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
                  <span>Computing Parameter-Shift Gradients...</span>
                </>
              ) : (
                <>
                  <Play className="h-4 w-4" />
                  <span>Train Quantum Neural Network</span>
                </>
              )}
            </button>

            {trainError && (
              <div className="rounded-xl border border-red-200 bg-red-50 p-3 text-xs text-red-700 flex items-start gap-2">
                <AlertTriangle className="h-4 w-4 shrink-0 text-red-500 mt-0.5" />
                <span>{trainError}</span>
              </div>
            )}
          </div>

          {/* Results / Telemetry Column */}
          <div className="lg:col-span-2 space-y-4">
            {trainingResult ? (
              <>
                {/* Metrics Summary Strip */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  <div className="rounded-xl border border-slate-200 bg-white p-3.5 shadow-xs">
                    <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Final Train Loss</p>
                    <p className="text-xl font-bold font-mono text-slate-900 mt-0.5">
                      {trainingResult.final_train_loss.toFixed(4)}
                    </p>
                    <p className="text-[10px] text-emerald-600 mt-1">Status: {trainingResult.status}</p>
                  </div>

                  <div className="rounded-xl border border-slate-200 bg-white p-3.5 shadow-xs">
                    <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                      Validation {trainingResult.metric_name.toUpperCase()}
                    </p>
                    <p className="text-xl font-bold font-mono text-emerald-600 mt-0.5">
                      {trainingResult.final_val_metric != null
                        ? `${(trainingResult.final_val_metric * 100).toFixed(1)}%`
                        : `${(trainingResult.final_train_metric * 100).toFixed(1)}% (Train)`}
                    </p>
                    <p className="text-[10px] text-slate-500 mt-1">{trainingResult.metric_name} score</p>
                  </div>

                  <div className="rounded-xl border border-slate-200 bg-white p-3.5 shadow-xs">
                    <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Circuit Evaluations</p>
                    <p className="text-xl font-bold font-mono text-slate-900 mt-0.5">
                      {trainingResult.quantum_evaluations.toLocaleString()}
                    </p>
                    <p className="text-[10px] text-slate-500 mt-1">2·P_q·N shifted executions</p>
                  </div>

                  <div className="rounded-xl border border-slate-200 bg-white p-3.5 shadow-xs">
                    <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Training Time</p>
                    <p className="text-xl font-bold font-mono text-slate-900 mt-0.5">
                      {(trainingResult.total_training_time_ms / 1000).toFixed(2)}s
                    </p>
                    <p className="text-[10px] text-slate-500 mt-1">{trainingResult.total_iterations} iterations</p>
                  </div>
                </div>

                {/* Convergence Curves */}
                <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-display text-sm font-bold text-slate-900">
                        Convergence History (Loss & Metric per Iteration)
                      </h4>
                      <p className="text-xs text-slate-500">
                        Evolution of hybrid objective function via {optimizer} optimization
                      </p>
                    </div>
                  </div>

                  <div className="h-64 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={trainingResult.history}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                        <XAxis dataKey="iteration" tick={{ fontSize: 11 }} />
                        <YAxis yAxisId="left" tick={{ fontSize: 11 }} domain={["auto", "auto"]} />
                        <YAxis yAxisId="right" orientation="right" tick={{ fontSize: 11 }} domain={[0, 1]} />
                        <Tooltip />
                        <Legend wrapperStyle={{ fontSize: "11px" }} />
                        <Line
                          yAxisId="left"
                          type="monotone"
                          dataKey="train_loss"
                          name="Train Loss"
                          stroke="#ef4444"
                          strokeWidth={2}
                          dot={false}
                        />
                        {trainingResult.history[0]?.val_loss !== null && (
                          <Line
                            yAxisId="left"
                            type="monotone"
                            dataKey="val_loss"
                            name="Val Loss"
                            stroke="#f97316"
                            strokeWidth={2}
                            strokeDasharray="4 4"
                            dot={false}
                          />
                        )}
                        <Line
                          yAxisId="right"
                          type="monotone"
                          dataKey="train_metric"
                          name={`Train ${trainingResult.metric_name}`}
                          stroke="#10b981"
                          strokeWidth={2}
                          dot={false}
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                {/* Confusion Matrix or Regression Analysis */}
                {trainingResult.confusion_matrix && (
                  <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
                    <h4 className="font-display text-sm font-bold text-slate-900">
                      Test Confusion Matrix (Classification Readout)
                    </h4>
                    <div className="inline-block rounded-xl border border-slate-200 overflow-hidden">
                      <table className="text-xs text-center border-collapse">
                        <thead>
                          <tr className="bg-slate-50 font-bold text-slate-700">
                            <th className="p-2 border border-slate-200">True \ Pred</th>
                            {trainingResult.confusion_matrix[0].map((_, cIdx) => (
                              <th key={cIdx} className="p-2 border border-slate-200">
                                Class {cIdx}
                              </th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {trainingResult.confusion_matrix.map((row, rIdx) => (
                            <tr key={rIdx}>
                              <td className="p-2 border border-slate-200 font-bold bg-slate-50">Class {rIdx}</td>
                              {row.map((val, cIdx) => (
                                <td
                                  key={cIdx}
                                  className={cn(
                                    "p-2 border border-slate-200 font-mono font-bold",
                                    rIdx === cIdx ? "bg-emerald-50 text-emerald-800" : "text-slate-600"
                                  )}
                                >
                                  {val}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}
              </>
            ) : (
              <div className="rounded-2xl border border-dashed border-slate-300 bg-slate-50/50 p-12 text-center space-y-3">
                <Network className="h-10 w-10 text-slate-400 mx-auto" />
                <h4 className="font-display text-sm font-bold text-slate-700">No Training Job Executed Yet</h4>
                <p className="text-xs text-slate-500 max-w-sm mx-auto">
                  Select your dataset and layer hyperparameters on the left, then click "Train Quantum Neural Network" to begin the hybrid parameter-shift optimization loop.
                </p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── VIEW 2: ARCHITECTURE & CIRCUIT INSPECTOR ────────────────────── */}
      {viewMode === "architectures" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <p className="text-xs text-slate-500">Circuit Depth</p>
              <p className="text-2xl font-bold font-mono text-slate-900 mt-1">{circuitData?.circuit_depth ?? "—"}</p>
              <p className="text-[10px] text-slate-400 mt-0.5">Parameterized layers</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <p className="text-xs text-slate-500">Total Quantum Gates</p>
              <p className="text-2xl font-bold font-mono text-slate-900 mt-1">{circuitData?.gate_count ?? "—"}</p>
              <p className="text-[10px] text-slate-400 mt-0.5">{circuitData?.two_qubit_gates ?? 0} two-qubit CNOTs</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <p className="text-xs text-slate-500">Quantum Parameters (θ)</p>
              <p className="text-2xl font-bold font-mono text-emerald-600 mt-1">
                {circuitData?.trainable_quantum_parameters ?? "—"}
              </p>
              <p className="text-[10px] text-slate-400 mt-0.5">ParameterVector θ[0..P]</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <p className="text-xs text-slate-500">Total Hybrid Parameters</p>
              <p className="text-2xl font-bold font-mono text-blue-600 mt-1">
                {circuitData?.total_trainable_parameters ?? "—"}
              </p>
              <p className="text-[10px] text-slate-400 mt-0.5">Including W_post + b_post</p>
            </div>
          </div>

          {/* ASCII Circuit Diagram Viewer */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
                  <FileCode className="h-4 w-4 text-blue-600" />
                  Qiskit Quantum Circuit Diagram (Bound State)
                </h3>
                <p className="text-xs text-slate-500">
                  Data Encoding (Angle Ry) followed by {quantumLayerType} with {numQubits} qubits and {numLayers} layers
                </p>
              </div>
              <button
                onClick={handleInspectCircuit}
                disabled={isBuildingCircuit}
                className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-100 cursor-pointer"
              >
                Refresh Diagram
              </button>
            </div>

            <div className="rounded-xl bg-slate-900 p-4 overflow-x-auto text-emerald-400 font-mono text-xs leading-relaxed border border-slate-800">
              <pre>{circuitData?.circuit_text_diagram || "Building circuit representation..."}</pre>
            </div>
          </div>
        </div>
      )}

      {/* ── VIEW 3: CLASSICAL BASELINES BENCHMARK ──────────────────────── */}
      {viewMode === "benchmark" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
                  <Scale className="h-4 w-4 text-purple-600" />
                  Fair Multi-Model Scientific Benchmark Suite
                </h3>
                <p className="text-xs text-slate-500">
                  Evaluates Hybrid QNN against standard classical models on identical train/test splits.
                </p>
              </div>

              <button
                onClick={handleBenchmark}
                disabled={isBenchmarking}
                className="flex items-center gap-2 rounded-xl bg-purple-600 py-2.5 px-4 text-xs font-bold text-white shadow-xs hover:bg-purple-700 disabled:opacity-50 transition-all cursor-pointer"
              >
                {isBenchmarking ? (
                  <>
                    <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
                    <span>Executing Benchmark Across 6 Models...</span>
                  </>
                ) : (
                  <>
                    <Play className="h-4 w-4" />
                    <span>Run Multi-Model Scientific Benchmark</span>
                  </>
                )}
              </button>
            </div>

            {benchmarkError && (
              <div className="rounded-xl border border-red-200 bg-red-50 p-3 text-xs text-red-700">
                {benchmarkError}
              </div>
            )}

            {benchmarkResult ? (
              <div className="space-y-6">
                {/* Findings Callout */}
                <div className="rounded-xl border border-purple-200 bg-purple-50/50 p-4 text-xs text-purple-900 space-y-1">
                  <p className="font-bold flex items-center gap-1.5">
                    <Info className="h-4 w-4 text-purple-600" />
                    Benchmark Summary
                  </p>
                  <p>{benchmarkResult.comparison_summary}</p>
                  <p className="text-[11px] text-purple-700 italic">{benchmarkResult.hardware_disclaimer}</p>
                </div>

                {/* Benchmark Comparison Table */}
                <div className="rounded-xl border border-slate-200 overflow-hidden">
                  <table className="w-full text-xs text-left border-collapse">
                    <thead className="bg-slate-50 border-b border-slate-200 font-bold text-slate-700">
                      <tr>
                        <th className="p-3">Model</th>
                        <th className="p-3">Family</th>
                        <th className="p-3">Primary Metric ({benchmarkResult.models[0]?.primary_metric_name})</th>
                        <th className="p-3">Loss / MSE</th>
                        <th className="p-3">Training Time</th>
                        <th className="p-3">Inference Time</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200">
                      {benchmarkResult.models.map((m, idx) => (
                        <tr
                          key={idx}
                          className={m.model_family === "Quantum" ? "bg-emerald-50/40 font-semibold" : "hover:bg-slate-50"}
                        >
                          <td className="p-3 flex items-center gap-2">
                            {m.model_family === "Quantum" && <Sparkles className="h-3.5 w-3.5 text-emerald-600" />}
                            {m.model_name}
                          </td>
                          <td className="p-3">
                            <span
                              className={cn(
                                "rounded px-2 py-0.5 text-[10px] font-bold",
                                m.model_family === "Quantum"
                                  ? "bg-emerald-100 text-emerald-800"
                                  : "bg-slate-100 text-slate-700"
                              )}
                            >
                              {m.model_family}
                            </span>
                          </td>
                          <td className="p-3 font-mono font-bold text-slate-900">
                            {(m.primary_metric * (benchmarkResult.task_type === "regression" ? 1 : 100)).toFixed(2)}
                            {benchmarkResult.task_type !== "regression" ? "%" : ""}
                          </td>
                          <td className="p-3 font-mono text-slate-600">{m.loss.toFixed(4)}</td>
                          <td className="p-3 font-mono text-slate-600">{m.training_time_ms.toFixed(1)} ms</td>
                          <td className="p-3 font-mono text-slate-600">{m.inference_time_ms.toFixed(1)} ms</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {/* Bar Chart Visualization */}
                <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
                  <h4 className="font-display text-sm font-bold text-slate-900">
                    Comparative Performance ({benchmarkResult.models[0]?.primary_metric_name.toUpperCase()})
                  </h4>
                  <div className="h-64 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={benchmarkResult.models}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                        <XAxis dataKey="model_name" tick={{ fontSize: 10 }} interval={0} angle={-15} textAnchor="end" height={60} />
                        <YAxis tick={{ fontSize: 11 }} />
                        <Tooltip />
                        <Bar dataKey="primary_metric" name="Score">
                          {benchmarkResult.models.map((entry, index) => (
                            <Cell
                              key={`cell-${index}`}
                              fill={entry.model_family === "Quantum" ? "#10b981" : "#64748b"}
                            />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              </div>
            ) : (
              <div className="rounded-2xl border border-dashed border-slate-300 bg-slate-50/50 p-12 text-center space-y-2">
                <Scale className="h-10 w-10 text-slate-400 mx-auto" />
                <h4 className="font-display text-sm font-bold text-slate-700">Ready to Benchmark</h4>
                <p className="text-xs text-slate-500 max-w-sm mx-auto">
                  Click the button above to run an automated scientific benchmark across Logistic/Ridge, SVM (Linear & RBF), Random Forest, and MLP against the Quantum Neural Network.
                </p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── VIEW 4: REAL ESTATE & INFRASTRUCTURE APPLICATIONS ───────────── */}
      {viewMode === "real_estate" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Card 1: Pune Land Suitability */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3 flex flex-col justify-between">
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="rounded bg-emerald-50 px-2 py-0.5 text-[10px] font-bold text-emerald-700 border border-emerald-200">
                    BINARY CLASSIFICATION
                  </span>
                  <span className="text-[10px] text-slate-400">4 Features</span>
                </div>
                <h4 className="font-display text-sm font-bold text-slate-900">Pune Land Suitability Scoring</h4>
                <p className="text-xs text-slate-500">
                  Evaluates urban parcel suitability based on topography slope, metro transit distance, drainage basin flood hazard, and frontage road width.
                </p>
              </div>
              <button
                onClick={() => {
                  setSelectedDatasetId("pune_land_suitability");
                  setNumQubits(4);
                  setViewMode("train");
                }}
                className="w-full flex items-center justify-center gap-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 py-2 text-xs font-bold text-slate-700 transition-all cursor-pointer"
              >
                <span>Load & Configure in Lab</span>
                <ArrowRight className="h-3.5 w-3.5" />
              </button>
            </div>

            {/* Card 2: Infrastructure Hazard Classification */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3 flex flex-col justify-between">
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="rounded bg-purple-50 px-2 py-0.5 text-[10px] font-bold text-purple-700 border border-purple-200">
                    MULTICLASS (3 CLASSES)
                  </span>
                  <span className="text-[10px] text-slate-400">4 Features</span>
                </div>
                <h4 className="font-display text-sm font-bold text-slate-900">Infrastructure Multi-Hazard Risk</h4>
                <p className="text-xs text-slate-500">
                  Categorizes civic infrastructure into Low, Moderate, or Critical risk tiers by coupling 100-year monsoon floods, seismic soil acceleration, and asset age.
                </p>
              </div>
              <button
                onClick={() => {
                  setSelectedDatasetId("infrastructure_risk_multiclass");
                  setNumQubits(4);
                  setViewMode("train");
                }}
                className="w-full flex items-center justify-center gap-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 py-2 text-xs font-bold text-slate-700 transition-all cursor-pointer"
              >
                <span>Load & Configure in Lab</span>
                <ArrowRight className="h-3.5 w-3.5" />
              </button>
            </div>

            {/* Card 3: Continuous Valuation Regression */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3 flex flex-col justify-between">
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="rounded bg-blue-50 px-2 py-0.5 text-[10px] font-bold text-blue-700 border border-blue-200">
                    CONTINUOUS REGRESSION
                  </span>
                  <span className="text-[10px] text-slate-400">Continuous Output</span>
                </div>
                <h4 className="font-display text-sm font-bold text-slate-900">Commercial Property Valuation</h4>
                <p className="text-xs text-slate-500">
                  Continuous price index estimation (₹k/sq.ft) using linear hybrid output heads predicting commercial yields from FSI and pedestrian footfall indices.
                </p>
              </div>
              <button
                onClick={() => {
                  setSelectedDatasetId("commercial_property_valuation");
                  setNumQubits(4);
                  setViewMode("train");
                }}
                className="w-full flex items-center justify-center gap-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 py-2 text-xs font-bold text-slate-700 transition-all cursor-pointer"
              >
                <span>Load & Configure in Lab</span>
                <ArrowRight className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ── VIEW 5: EXPERIMENTS CATALOG ─────────────────────────────────── */}
      {viewMode === "experiments" && (
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-display text-sm font-bold text-slate-900 flex items-center gap-2">
                <ListOrdered className="h-4 w-4 text-slate-600" />
                Historical QNN Experiment Registry
              </h3>
              <p className="text-xs text-slate-500">Past training and benchmark records persisted in backend memory.</p>
            </div>
            <button
              onClick={handleLoadExperiments}
              className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-100 cursor-pointer"
            >
              Refresh Experiments
            </button>
          </div>

          {experiments.length > 0 ? (
            <div className="rounded-xl border border-slate-200 overflow-hidden">
              <table className="w-full text-xs text-left border-collapse">
                <thead className="bg-slate-50 border-b border-slate-200 font-bold text-slate-700">
                  <tr>
                    <th className="p-3">Experiment ID</th>
                    <th className="p-3">Dataset</th>
                    <th className="p-3">Task Type</th>
                    <th className="p-3">Provenance</th>
                    <th className="p-3">Primary Metric</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {experiments.map((exp, idx) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      <td className="p-3 font-mono font-bold text-emerald-700">{exp.experiment_id}</td>
                      <td className="p-3">{exp.dataset_name}</td>
                      <td className="p-3 capitalize">{exp.task_type.replace("_", " ")}</td>
                      <td className="p-3">
                        <span className="rounded bg-slate-100 px-2 py-0.5 text-[10px] font-bold text-slate-700">
                          {exp.dataset_provenance}
                        </span>
                      </td>
                      <td className="p-3 font-mono font-bold text-slate-900">
                        {exp.metrics?.primary_metric !== undefined
                          ? (exp.metrics.primary_metric * (exp.task_type === "regression" ? 1 : 100)).toFixed(2)
                          : "—"}
                        {exp.task_type !== "regression" ? "%" : ""}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="rounded-xl border border-dashed border-slate-200 p-8 text-center text-xs text-slate-500">
              No historical experiments recorded yet. Train a model to populate the registry.
            </div>
          )}
        </div>
      )}
    </div>
  );
}
