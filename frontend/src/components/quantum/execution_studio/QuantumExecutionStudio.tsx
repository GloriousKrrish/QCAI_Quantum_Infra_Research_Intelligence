import React, { useState, useEffect } from "react";
import {
  Cpu,
  Layers,
  Sparkles,
  BarChart3,
  Activity,
  Calculator,
  ShieldAlert,
  History,
  Play,
  RotateCcw,
  Sliders,
  CheckCircle2,
  AlertCircle,
  Building,
  Target,
  FileText,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import { QuantumAutomationBar } from "../../common/QuantumAutomationBar";
import {
  runQuantumStudioExecution,
  fetchIndustryPresets,
  restoreStudioExperiment,
  type QuantumStudioExecutionResponse,
  type IndustryProblemPresetSchema,
  type QuantumStudioExecutionRequest,
} from "../../../lib/api";
import CircuitExplorer from "./CircuitExplorer";
import StateExplorer from "./StateExplorer";
import ExecutionMonitor from "./ExecutionMonitor";
import MeasurementExplorer from "./MeasurementExplorer";
import HamiltonianExplorer from "./HamiltonianExplorer";
import NoiseLaboratory from "./NoiseLaboratory";
import ExperimentHistory from "./ExperimentHistory";

type StudioTab =
  | "circuit"
  | "state"
  | "monitor"
  | "measurements"
  | "hamiltonian"
  | "noise"
  | "history";

interface QuantumExecutionStudioProps {
  bridgedParams?: any;
  onClearBridge?: () => void;
}

export default function QuantumExecutionStudio({ bridgedParams, onClearBridge }: QuantumExecutionStudioProps = {}) {
  const [activeTab, setActiveTab] = useState<StudioTab>("circuit");
  const [presets, setPresets] = useState<IndustryProblemPresetSchema[]>([]);
  const [selectedPresetId, setSelectedPresetId] = useState<string>("pune_land_portfolio");
  const [depthP, setDepthP] = useState<number>(2);
  const [shots, setShots] = useState<number>(2048);
  const [optimizer, setOptimizer] = useState<string>("COBYLA");
  const [enableNoise, setEnableNoise] = useState<boolean>(true);
  const [noiseChannel, setNoiseChannel] = useState<string>("depolarizing");
  const [errorRate, setErrorRate] = useState<number>(0.03);

  const [loading, setLoading] = useState<boolean>(false);
  const [executionResult, setExecutionResult] = useState<QuantumStudioExecutionResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Load industry presets
  useEffect(() => {
    fetchIndustryPresets()
      .then((data) => setPresets(data))
      .catch((err) => console.error("Failed to load presets:", err));
  }, []);

  // Execute Quantum Algorithm
  const handleExecute = async () => {
    try {
      setLoading(true);
      setErrorMsg(null);
      const req: QuantumStudioExecutionRequest = bridgedParams
        ? {
            problem_type: "circuit_experiment",
            algorithm: "CIRCUIT",
            custom_circuit_ops: bridgedParams.custom_circuit_ops,
            num_qubits: bridgedParams.num_qubits,
            num_clbits: bridgedParams.num_clbits,
            shots: shots,
            seed: 42,
            enable_noise_comparison: enableNoise,
            noise_config: enableNoise
              ? {
                  noise_type: noiseChannel,
                  error_probability: errorRate,
                  readout_error_rate: 0.02,
                  t1_ns: 50000.0,
                  t2_ns: 30000.0,
                  gate_time_ns: 50.0,
                }
              : undefined,
          }
        : {
            problem_type: "industry_preset",
            preset_id: selectedPresetId,
            algorithm: "QAOA",
            qaoa_depth_p: depthP,
            shots: shots,
            optimizer: optimizer,
            maxiter: 40,
            seed: 42,
            enable_noise_comparison: enableNoise,
            noise_config: enableNoise
              ? {
                  noise_type: noiseChannel,
                  error_probability: errorRate,
                  readout_error_rate: 0.02,
                  t1_ns: 50000.0,
                  t2_ns: 30000.0,
                  gate_time_ns: 50.0,
                }
              : undefined,
          };

      const result = await runQuantumStudioExecution(req);
      setExecutionResult(result);
    } catch (err: any) {
      console.error("Execution failed:", err);
      const detail = err?.response?.data?.detail;
      const message =
        typeof detail === "string"
          ? detail
          : Array.isArray(detail)
          ? detail.map((d: any) => `${d.loc ? d.loc.join('.') + ': ' : ''}${d.msg || JSON.stringify(d)}`).join("; ")
          : typeof detail === "object" && detail !== null
          ? JSON.stringify(detail)
          : err?.message || "Execution failed";
      setErrorMsg(message);
    } finally {
      setLoading(false);
    }
  };

  // Auto-run default experiment on initial render or when bridgedParams changes
  useEffect(() => {
    handleExecute();
  }, [bridgedParams]);

  // Restore previous experiment from history
  const handleRestoreExperiment = async (executionId: string) => {
    try {
      setLoading(true);
      setErrorMsg(null);
      const restored = await restoreStudioExperiment(executionId);
      setExecutionResult(restored);
      if (restored.business_solution?.problem_type) {
        setSelectedPresetId(restored.business_solution.problem_type);
      }
      if (restored.measurement_explorer?.total_shots) {
        setShots(restored.measurement_explorer.total_shots);
      }
      setEnableNoise(restored.noise_laboratory !== null);
      setActiveTab("circuit");
    } catch (err: any) {
      console.error("Failed to restore experiment:", err);
      const detail = err?.response?.data?.detail;
      setErrorMsg(typeof detail === "string" ? detail : err?.message || "Failed to restore experiment");
    } finally {
      setLoading(false);
    }
  };

  const activePreset = presets.find((p) => p.preset_id === selectedPresetId);
  const biz = executionResult?.business_solution;

  return (
    <div className="flex flex-col gap-6">
      <QuantumAutomationBar currentModule="quantum_lab" />
      {/* Flagship Header Banner */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-800 bg-gradient-to-r from-slate-900 via-blue-950/40 to-slate-900 p-6 shadow-xl backdrop-blur-md">
        <div>
          <div className="flex items-center gap-2">
            <span className="flex h-6 items-center rounded-full bg-blue-500/10 px-2.5 font-mono text-[11px] font-bold text-blue-400 border border-blue-500/20">
              QX-02 EXECUTION STUDIO
            </span>
            <span className="text-xs text-slate-400 font-mono">Qiskit Aer (C++ Local Simulator)</span>
          </div>
          <h2 className="font-display text-2xl font-bold text-slate-100 tracking-tight mt-1">
            Quantum Circuit Simulation & Scientific Visualization Studio
          </h2>
          <p className="text-xs text-slate-400 max-w-2xl mt-1">
            Directly inspect parameterized quantum circuits, evaluate statevectors, track classical-quantum optimizer convergence, analyse projective measurements, and test realistic hardware noise.
          </p>
        </div>

        {/* Execute Button */}
        <button
          onClick={handleExecute}
          disabled={loading}
          className={cn(
            "flex items-center gap-2 rounded-xl px-5 py-3 font-display text-sm font-bold shadow-lg transition-all",
            loading
              ? "bg-slate-800 text-slate-400 cursor-not-allowed border border-slate-700"
              : "bg-gradient-to-r from-blue-600 to-indigo-600 text-white hover:from-blue-500 hover:to-indigo-500 shadow-blue-500/20 active:scale-95 border border-blue-400/30"
          )}
        >
          {loading ? (
            <>
              <div className="h-4 w-4 animate-spin rounded-full border-2 border-slate-400 border-t-transparent" />
              Simulating On Aer...
            </>
          ) : (
            <>
              <Play className="h-4 w-4 fill-white" />
              Execute Quantum Circuit
            </>
          )}
        </button>
      </div>

      {/* Bridged Circuit Notice Banner */}
      {bridgedParams && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-blue-500/40 bg-blue-950/40 p-4 shadow-sm animate-fadeIn">
          <div className="flex items-center gap-3">
            <div className="h-9 w-9 rounded-xl bg-blue-500/20 flex items-center justify-center text-blue-400">
              <Sparkles className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h4 className="font-display text-sm font-bold text-blue-200">
                  Active Circuit Bridged from Quantum Research Laboratory
                </h4>
                <span className="text-[10px] font-mono bg-blue-500/20 text-blue-300 border border-blue-500/40 px-2 py-0.5 rounded-full font-bold">
                  {bridgedParams.num_qubits} Qubits • {bridgedParams.custom_circuit_ops?.length} Operations
                </span>
              </div>
              <p className="text-xs text-slate-300 mt-0.5">
                Executing concrete research circuit with native transpilation, noise modeling, and projective measurement on Qiskit Aer.
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={handleExecute}
              disabled={loading}
              className="flex items-center gap-1.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white px-3.5 py-1.5 font-display text-xs font-bold transition-all shadow-md cursor-pointer disabled:opacity-50"
            >
              <Play className="h-3.5 w-3.5 fill-current" />
              Rerun Simulation
            </button>
            {onClearBridge && (
              <button
                onClick={onClearBridge}
                className="rounded-xl border border-slate-700 bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white px-3 py-1.5 font-display text-xs font-semibold cursor-pointer"
              >
                Clear Bridge
              </button>
            )}
          </div>
        </div>
      )}

      {/* Control Panel Bar */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-3 rounded-xl border border-slate-800 bg-slate-900/80 p-4 shadow-sm backdrop-blur-md text-xs font-mono">
        {/* Industry Problem Preset Selector */}
        <div className="flex flex-col gap-1">
          <label className="text-slate-400">Industry Problem</label>
          <select
            value={selectedPresetId}
            onChange={(e) => setSelectedPresetId(e.target.value)}
            className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-slate-200 focus:outline-hidden focus:border-blue-500"
          >
            {presets.map((p) => (
              <option key={p.preset_id} value={p.preset_id}>
                {p.title} ({p.num_variables} qubits)
              </option>
            ))}
          </select>
        </div>

        {/* QAOA Depth p */}
        <div className="flex flex-col gap-1">
          <label className="text-slate-400">QAOA Layers (depth p = {depthP})</label>
          <input
            type="range"
            min="1"
            max="4"
            value={depthP}
            onChange={(e) => setDepthP(Number(e.target.value))}
            className="h-2 rounded-lg bg-slate-800 accent-blue-500 cursor-pointer mt-1"
          />
        </div>

        {/* Shots */}
        <div className="flex flex-col gap-1">
          <label className="text-slate-400">Projective Shots</label>
          <select
            value={shots}
            onChange={(e) => setShots(Number(e.target.value))}
            className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-slate-200 focus:outline-hidden focus:border-blue-500"
          >
            <option value={512}>512 shots (Fast)</option>
            <option value={1024}>1,024 shots</option>
            <option value={2048}>2,048 shots (Balanced)</option>
            <option value={4096}>4,096 shots (High Precision)</option>
          </select>
        </div>

        {/* Classical Optimizer */}
        <div className="flex flex-col gap-1">
          <label className="text-slate-400">Classical Optimizer</label>
          <select
            value={optimizer}
            onChange={(e) => setOptimizer(e.target.value)}
            className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-slate-200 focus:outline-hidden focus:border-blue-500"
          >
            <option value="COBYLA">COBYLA (Derivative-free)</option>
            <option value="SLSQP">SLSQP (Constrained)</option>
            <option value="Nelder-Mead">Nelder-Mead (Simplex)</option>
          </select>
        </div>

        {/* Noise Channel Configuration */}
        <div className="flex flex-col gap-1">
          <div className="flex items-center justify-between">
            <label className="text-slate-400">Noise Channel</label>
            <label className="flex items-center gap-1.5 cursor-pointer text-[10px] text-blue-400">
              <input
                type="checkbox"
                checked={enableNoise}
                onChange={(e) => setEnableNoise(e.target.checked)}
                className="rounded accent-blue-500"
              />
              Compare
            </label>
          </div>
          <select
            value={noiseChannel}
            disabled={!enableNoise}
            onChange={(e) => setNoiseChannel(e.target.value)}
            className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-slate-200 focus:outline-hidden focus:border-blue-500 disabled:opacity-40"
          >
            <option value="depolarizing">Depolarizing (p=3%)</option>
            <option value="bit_flip">Bit-Flip Pauli X</option>
            <option value="phase_flip">Phase-Flip Pauli Z</option>
            <option value="thermal_relaxation">Thermal Relaxation</option>
          </select>
        </div>
      </div>

      {/* Error Banner */}
      {errorMsg && (
        <div className="flex items-center justify-between gap-3 rounded-xl border border-rose-800/40 bg-rose-950/20 p-4 text-xs text-rose-300">
          <div className="flex items-center gap-3">
            <AlertCircle className="h-5 w-5 text-rose-400 shrink-0" />
            <span>{errorMsg}</span>
          </div>
          <button
            onClick={handleExecute}
            disabled={loading}
            className="px-3 py-1 rounded-lg bg-rose-800/50 hover:bg-rose-700/60 text-white font-mono text-[11px] font-semibold transition-colors shrink-0"
          >
            Retry
          </button>
        </div>
      )}

      {/* Decoded Business Domain Solution Summary */}
      {biz && (
        <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-emerald-500/30 bg-emerald-950/20 p-4 text-xs font-mono shadow-xs backdrop-blur-md">
          <div className="flex items-center gap-3">
            <Building className="h-5 w-5 text-emerald-400 shrink-0" />
            <div>
              <span className="font-bold text-slate-200 font-display text-sm">
                {biz.title || "Decoded Business Solution"}
              </span>
              <p className="text-slate-400 text-[11px]">
                {biz.outcome_summary || `Winning bitstring translated back to candidate domain configuration.`}
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-4">
            <div>
              <span className="text-slate-500">Selected:</span>{" "}
              <strong className="text-slate-100">
                {biz.selected_count} / {biz.total_count || 8} items
              </strong>
            </div>
            {biz.primary_metric_label && (
              <div>
                <span className="text-slate-500">{biz.primary_metric_label}:</span>{" "}
                <strong className="text-blue-400">{biz.primary_metric_value}</strong>
              </div>
            )}
            {biz.secondary_metric_label && (
              <div>
                <span className="text-slate-500">{biz.secondary_metric_label}:</span>{" "}
                <strong className="text-emerald-400">{biz.secondary_metric_value}</strong>
              </div>
            )}
            {biz.is_budget_compliant !== undefined && (
              <div>
                <span
                  className={cn(
                    "px-2 py-0.5 rounded text-[10px] font-bold border",
                    biz.is_budget_compliant
                      ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400"
                      : "bg-rose-500/10 border-rose-500/30 text-rose-400"
                  )}
                >
                  {biz.is_budget_compliant ? "Feasible" : "Constraint Exceeded"}
                </span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* The 7 Studio Tabs Bar */}
      <div className="flex border-b border-slate-800 overflow-x-auto gap-2">
        <button
          onClick={() => setActiveTab("circuit")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-4 py-3 text-xs font-semibold font-display transition-all whitespace-nowrap",
            activeTab === "circuit"
              ? "border-blue-500 text-blue-400 bg-blue-500/5"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <Cpu className="h-4 w-4" />
          1. Circuit Explorer
        </button>

        <button
          onClick={() => setActiveTab("state")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-4 py-3 text-xs font-semibold font-display transition-all whitespace-nowrap",
            activeTab === "state"
              ? "border-purple-500 text-purple-400 bg-purple-500/5"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <Sparkles className="h-4 w-4" />
          2. State Explorer
        </button>

        <button
          onClick={() => setActiveTab("monitor")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-4 py-3 text-xs font-semibold font-display transition-all whitespace-nowrap",
            activeTab === "monitor"
              ? "border-emerald-500 text-emerald-400 bg-emerald-500/5"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <Activity className="h-4 w-4" />
          3. Execution Monitor
        </button>

        <button
          onClick={() => setActiveTab("measurements")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-4 py-3 text-xs font-semibold font-display transition-all whitespace-nowrap",
            activeTab === "measurements"
              ? "border-amber-500 text-amber-400 bg-amber-500/5"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <BarChart3 className="h-4 w-4" />
          4. Measurement Explorer
        </button>

        <button
          onClick={() => setActiveTab("hamiltonian")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-4 py-3 text-xs font-semibold font-display transition-all whitespace-nowrap",
            activeTab === "hamiltonian"
              ? "border-indigo-500 text-indigo-400 bg-indigo-500/5"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <Calculator className="h-4 w-4" />
          5. Hamiltonian & QUBO
        </button>

        <button
          onClick={() => setActiveTab("noise")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-4 py-3 text-xs font-semibold font-display transition-all whitespace-nowrap",
            activeTab === "noise"
              ? "border-rose-500 text-rose-400 bg-rose-500/5"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <ShieldAlert className="h-4 w-4" />
          6. Noise Laboratory
        </button>

        <button
          onClick={() => setActiveTab("history")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-4 py-3 text-xs font-semibold font-display transition-all whitespace-nowrap",
            activeTab === "history"
              ? "border-cyan-500 text-cyan-400 bg-cyan-500/5"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <History className="h-4 w-4" />
          7. Experiment History
        </button>
      </div>

      {/* Tab Contents */}
      {executionResult ? (
        <div>
          {activeTab === "circuit" && (
            <CircuitExplorer circuitData={executionResult.circuit_explorer} />
          )}

          {activeTab === "state" && (
            <StateExplorer stateData={executionResult.state_explorer} />
          )}

          {activeTab === "monitor" && (
            <ExecutionMonitor monitorData={executionResult.execution_monitor} />
          )}

          {activeTab === "measurements" && (
            <MeasurementExplorer measurementData={executionResult.measurement_explorer} />
          )}

          {activeTab === "hamiltonian" && (
            <HamiltonianExplorer hamiltonianData={executionResult.hamiltonian_explorer} />
          )}

          {activeTab === "noise" && executionResult.noise_laboratory && (
            <NoiseLaboratory noiseData={executionResult.noise_laboratory} />
          )}

          {activeTab === "history" && (
            <ExperimentHistory onReloadExperiment={handleRestoreExperiment} />
          )}
        </div>
      ) : loading ? (
        <div className="flex flex-col items-center justify-center p-16 rounded-xl border border-slate-800 bg-slate-900/40 text-center font-mono text-xs text-slate-400">
          <Cpu className="h-10 w-10 text-blue-400 animate-pulse mb-3" />
          <span>Executing quantum simulation on Qiskit Aer...</span>
        </div>
      ) : (
        <div className="flex flex-col items-center justify-center p-16 rounded-xl border border-rose-900/30 bg-rose-950/10 text-center font-mono text-xs text-slate-300">
          <AlertCircle className="h-10 w-10 text-rose-400 mb-3" />
          <span className="font-bold text-sm text-rose-300 mb-1">Execution Interrupted</span>
          <p className="max-w-md text-slate-400 text-xs mb-4">
            {errorMsg || "No active simulation results. Click 'Execute Quantum Circuit' to run the quantum simulation pipeline."}
          </p>
          <button
            onClick={handleExecute}
            className="flex items-center gap-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 font-display text-xs font-bold transition-all shadow-md cursor-pointer"
          >
            <Play className="h-3.5 w-3.5 fill-current" />
            Retry Quantum Simulation
          </button>
        </div>
      )}
    </div>
  );
}
