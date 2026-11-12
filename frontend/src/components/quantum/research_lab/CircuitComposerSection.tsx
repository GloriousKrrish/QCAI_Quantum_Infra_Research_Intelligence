import React, { useState, useEffect } from "react";
import {
  Cpu,
  Play,
  RotateCcw,
  Undo2,
  Redo2,
  Plus,
  Trash2,
  Copy,
  Check,
  Code,
  FileText,
  Sliders,
  Layers,
  Sparkles,
  ArrowRight,
  ShieldCheck,
  AlertCircle,
  Activity,
  BarChart3,
  Grid,
  RotateCw,
  X,
  CheckCircle2,
  SlidersHorizontal,
  Upload,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import {
  composeResearchCircuit,
  executeResearchCircuit,
  fetchStepByStepEvolution,
  sendCircuitToStudio,
  importResearchQasm,
  type ResearchCircuitOperation,
  type DeconstructedCircuitSchema,
  type QuantumStateSchema,
  type MeasurementAnalysisSchema,
  type StepByStepStateRecord,
} from "../../../lib/api";
import BlochSphereView from "./BlochSphereView";

interface CircuitComposerSectionProps {
  onSendToStudio?: (presetId: string, depthP: number, studioParams?: any) => void;
}

export default function CircuitComposerSection({ onSendToStudio }: CircuitComposerSectionProps) {
  const [numQubits, setNumQubits] = useState<number>(3);
  const [numClbits, setNumClbits] = useState<number>(3);
  const [operations, setOperations] = useState<ResearchCircuitOperation[]>([
    { gate: "H", targets: [0] },
    { gate: "CX", targets: [1], controls: [0] },
    { gate: "CX", targets: [2], controls: [1] },
  ]);

  // Undo / Redo history stack
  const [history, setHistory] = useState<ResearchCircuitOperation[][]>([]);
  const [future, setFuture] = useState<ResearchCircuitOperation[][]>([]);

  // Selected gate to add
  const [selectedGateType, setSelectedGateType] = useState<string>("H");
  const [selectedTarget, setSelectedTarget] = useState<number>(0);
  const [selectedControl, setSelectedControl] = useState<number>(0);
  const [gateParam, setGateParam] = useState<number>(1.5708);

  // Execution & Simulation results
  const [circuitData, setCircuitData] = useState<(DeconstructedCircuitSchema & { qasm2?: string; qasm3?: string }) | null>(null);
  const [stateAnalysis, setStateAnalysis] = useState<QuantumStateSchema | null>(null);
  const [measurements, setMeasurements] = useState<MeasurementAnalysisSchema | null>(null);
  const [stepEvolution, setStepEvolution] = useState<StepByStepStateRecord[]>([]);
  const [activeStepIndex, setActiveStepIndex] = useState<number>(0);

  const [loading, setLoading] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [qasmTab, setQasmTab] = useState<"qasm2" | "qasm3" | "ascii">("qasm2");
  const [copiedQasm, setCopiedQasm] = useState<boolean>(false);
  const [studioToast, setStudioToast] = useState<string | null>(null);
  const [matrixViewMode, setMatrixViewMode] = useState<"real" | "imag">("real");

  // QASM Import Modal State
  const [isImportModalOpen, setIsImportModalOpen] = useState<boolean>(false);
  const [qasmInputText, setQasmInputText] = useState<string>("");
  const [qasmFormatVersion, setQasmFormatVersion] = useState<string>("auto");
  const [importingQasm, setImportingQasm] = useState<boolean>(false);
  const [importError, setImportError] = useState<string | null>(null);

  // Wire-level gate parameter editor state
  const [selectedGateIndex, setSelectedGateIndex] = useState<number | null>(null);
  const [isDirtySinceExecution, setIsDirtySinceExecution] = useState<boolean>(false);

  // Helper to commit changes to history
  const commitOperations = (newOps: ResearchCircuitOperation[]) => {
    setHistory((prev) => [...prev, operations]);
    setFuture([]);
    setOperations(newOps);
    setIsDirtySinceExecution(true);
  };

  const handleUndo = () => {
    if (history.length === 0) return;
    const previous = history[history.length - 1];
    setFuture((prev) => [operations, ...prev]);
    setHistory((prev) => prev.slice(0, prev.length - 1));
    setOperations(previous);
    setIsDirtySinceExecution(true);
  };

  const handleRedo = () => {
    if (future.length === 0) return;
    const next = future[0];
    setHistory((prev) => [...prev, operations]);
    setFuture((prev) => prev.slice(1));
    setOperations(next);
    setIsDirtySinceExecution(true);
  };

  const handleUpdateGateParam = (index: number, newParamRad: number) => {
    const updated = operations.map((op, i) => {
      if (i === index) {
        return {
          ...op,
          params: [Number(newParamRad.toFixed(6))],
        };
      }
      return op;
    });
    setOperations(updated);
    setIsDirtySinceExecution(true);
  };

  const handleImportQasm = async () => {
    if (!qasmInputText.trim()) {
      setImportError("Please paste OpenQASM source code.");
      return;
    }
    try {
      setImportingQasm(true);
      setImportError(null);
      const res = await importResearchQasm({
        qasm_text: qasmInputText,
        format_version: qasmFormatVersion,
      });

      commitOperations(res.operations);
      setNumQubits(res.num_qubits);
      setNumClbits(res.num_clbits);
      setCircuitData(res.circuit);
      setIsImportModalOpen(false);
      setSelectedGateIndex(null);
      setIsDirtySinceExecution(true);
    } catch (err: any) {
      console.error("QASM import error:", err);
      setImportError(err.response?.data?.detail || err.message || "Failed to import QASM source.");
    } finally {
      setImportingQasm(false);
    }
  };

  // Re-compose circuit whenever operations or qubits change
  useEffect(() => {
    let isCurrent = true;
    composeResearchCircuit({
      num_qubits: numQubits,
      num_clbits: numClbits,
      operations,
    })
      .then((res) => {
        if (isCurrent) {
          setCircuitData(res);
          setErrorMsg(null);
        }
      })
      .catch((err) => {
        if (isCurrent) {
          setErrorMsg(err.response?.data?.detail || err.message || "Failed to compose circuit");
        }
      });

    return () => {
      isCurrent = false;
    };
  }, [numQubits, numClbits, operations]);

  // Execute full simulation on Qiskit Aer
  const handleExecute = async () => {
    try {
      setLoading(true);
      setErrorMsg(null);
      const res = await executeResearchCircuit({
        num_qubits: numQubits,
        num_clbits: numClbits,
        operations,
        shots: 2048,
        seed: 42,
      });
      setCircuitData(res.circuit);
      setStateAnalysis(res.state_analysis);
      setMeasurements(res.measurements);

      // Also compute step-by-step state evolution
      const steps = await fetchStepByStepEvolution({
        num_qubits: numQubits,
        num_clbits: numClbits,
        operations,
      });
      setStepEvolution(steps);
      setActiveStepIndex(steps.length > 0 ? steps.length - 1 : 0);
      setIsDirtySinceExecution(false);
    } catch (err: any) {
      console.error("Execution error:", err);
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to execute circuit on Qiskit Aer");
    } finally {
      setLoading(false);
    }
  };

  // Run on mount
  useEffect(() => {
    handleExecute();
  }, []);

  const handleAddGate = () => {
    const isMulti = ["CX", "CZ", "SWAP", "CP", "CCX"].includes(selectedGateType);
    const isParam = ["RX", "RY", "RZ", "P", "U", "CP"].includes(selectedGateType);

    const newOp: ResearchCircuitOperation = {
      gate: selectedGateType,
      targets: [selectedTarget],
      controls: isMulti ? [selectedControl] : undefined,
      params: isParam ? [gateParam] : undefined,
    };

    if (selectedGateType === "SWAP") {
      newOp.targets = [selectedTarget, selectedControl];
      newOp.controls = undefined;
    }

    commitOperations([...operations, newOp]);
  };

  const handleRemoveGate = (index: number) => {
    commitOperations(operations.filter((_, i) => i !== index));
  };

  const handleDuplicateGate = (index: number) => {
    const op = operations[index];
    commitOperations([...operations.slice(0, index + 1), { ...op }, ...operations.slice(index + 1)]);
  };

  const handleResetCircuit = () => {
    commitOperations([]);
  };

  const handleCopyQasm = () => {
    const text =
      qasmTab === "qasm2"
        ? circuitData?.qasm2 || ""
        : qasmTab === "qasm3"
        ? circuitData?.qasm3 || ""
        : circuitData?.ascii_diagram || "";
    navigator.clipboard.writeText(text);
    setCopiedQasm(true);
    setTimeout(() => setCopiedQasm(false), 2000);
  };

  const handleSendToStudio = async () => {
    try {
      const res = await sendCircuitToStudio({
        num_qubits: numQubits,
        num_clbits: numClbits,
        operations: operations,
        qaoa_depth_p: 2,
        preset_id: "custom_circuit",
      });
      setStudioToast(res.message);
      if (onSendToStudio) {
        onSendToStudio("custom_circuit", 2, res.studio_params);
      }
      setTimeout(() => setStudioToast(null), 4000);
    } catch (err: any) {
      setErrorMsg("Failed to bridge to studio: " + (err.response?.data?.detail || err.message));
    }
  };

  // Gate color mapping
  const getGateBadgeStyle = (gate: string) => {
    switch (gate.toUpperCase()) {
      case "H":
        return "bg-blue-600 border-blue-500 text-white";
      case "X":
      case "NOT":
        return "bg-emerald-600 border-emerald-500 text-white";
      case "Y":
        return "bg-teal-600 border-teal-500 text-white";
      case "Z":
        return "bg-indigo-600 border-indigo-500 text-white";
      case "S":
      case "SDG":
      case "T":
      case "TDG":
        return "bg-cyan-600 border-cyan-500 text-white";
      case "RX":
      case "RY":
      case "RZ":
      case "P":
      case "U":
        return "bg-amber-600 border-amber-500 text-white";
      case "CX":
      case "CZ":
      case "SWAP":
      case "CP":
      case "CCX":
        return "bg-purple-600 border-purple-500 text-white";
      case "MEASURE":
        return "bg-slate-700 border-slate-600 text-slate-200";
      default:
        return "bg-slate-800 border-slate-700 text-slate-300";
    }
  };

  // Group instructions by step for visual wire rendering
  const maxStep = operations.length;
  const activeScrubbedState =
    stepEvolution.length > 0 && activeStepIndex < stepEvolution.length
      ? stepEvolution[activeStepIndex].state_analysis
      : stateAnalysis;

  return (
    <div className="flex flex-col gap-6">
      {/* Toast Notification */}
      {studioToast && (
        <div className="flex items-center justify-between p-4 rounded-xl border border-emerald-500/40 bg-emerald-950/30 text-emerald-300 text-xs font-mono">
          <div className="flex items-center gap-2">
            <Check className="h-4 w-4 text-emerald-400" />
            <span>{studioToast}</span>
          </div>
          <span className="text-[11px] text-slate-400">Bridge transfer ready</span>
        </div>
      )}

      {/* Top Toolbar: Register sizing, Actions, & Stats */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900/90 p-4 shadow-sm backdrop-blur-md">
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2">
            <span className="font-mono text-xs text-slate-400">Qubits:</span>
            <select
              value={numQubits}
              onChange={(e) => setNumQubits(parseInt(e.target.value, 10))}
              className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1 text-xs font-mono font-bold text-slate-100"
            >
              {[1, 2, 3, 4, 5, 6, 7, 8].map((n) => (
                <option key={n} value={n}>
                  {n} Qubits
                </option>
              ))}
            </select>
          </div>

          <div className="flex items-center gap-2">
            <span className="font-mono text-xs text-slate-400">Classical Bits:</span>
            <select
              value={numClbits}
              onChange={(e) => setNumClbits(parseInt(e.target.value, 10))}
              className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1 text-xs font-mono font-bold text-slate-100"
            >
              {[0, 1, 2, 3, 4, 5, 6, 7, 8].map((n) => (
                <option key={n} value={n}>
                  {n} Bits
                </option>
              ))}
            </select>
          </div>

          <div className="h-4 w-px bg-slate-800" />

          {/* Undo / Redo */}
          <div className="flex items-center gap-1">
            <button
              onClick={handleUndo}
              disabled={history.length === 0}
              className="p-1.5 rounded-lg border border-slate-800 bg-slate-800/80 text-slate-400 hover:text-slate-200 disabled:opacity-30 cursor-pointer"
              title="Undo modification"
            >
              <Undo2 className="h-4 w-4" />
            </button>
            <button
              onClick={handleRedo}
              disabled={future.length === 0}
              className="p-1.5 rounded-lg border border-slate-800 bg-slate-800/80 text-slate-400 hover:text-slate-200 disabled:opacity-30 cursor-pointer"
              title="Redo modification"
            >
              <Redo2 className="h-4 w-4" />
            </button>
            <button
              onClick={handleResetCircuit}
              className="p-1.5 rounded-lg border border-slate-800 bg-slate-800/80 text-slate-400 hover:text-rose-400 cursor-pointer"
              title="Reset Circuit"
            >
              <RotateCcw className="h-4 w-4" />
            </button>
            <button
              onClick={() => {
                setImportError(null);
                setIsImportModalOpen(true);
              }}
              className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border border-blue-500/40 bg-blue-500/10 hover:bg-blue-500/20 text-blue-300 hover:text-white text-xs font-mono font-bold transition-all cursor-pointer ml-1"
              title="Import OpenQASM 2.0 or 3.0 source text"
            >
              <Code className="h-3.5 w-3.5 text-blue-400" />
              Import QASM
            </button>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex flex-wrap items-center gap-3">
          {circuitData && (
            <div className="flex items-center gap-3 font-mono text-xs text-slate-400 mr-2">
              <span>
                Depth: <strong className="text-blue-400">{circuitData.depth}</strong>
              </span>
              <span>
                Gates: <strong className="text-emerald-400">{circuitData.total_gates}</strong>
              </span>
              <span>
                2-Qubit: <strong className="text-purple-400">{circuitData.two_qubit_gates}</strong>
              </span>
            </div>
          )}

          {isDirtySinceExecution && (
            <span className="flex items-center gap-1 text-[11px] font-mono text-amber-400 bg-amber-950/40 border border-amber-800/40 px-2.5 py-1 rounded-lg">
              <span className="h-1.5 w-1.5 rounded-full bg-amber-400 animate-pulse" />
              Unexecuted edits
            </span>
          )}

          <button
            onClick={handleSendToStudio}
            className="flex items-center gap-1.5 rounded-xl border border-blue-500/30 bg-blue-500/10 hover:bg-blue-500/20 text-blue-300 px-3.5 py-1.5 text-xs font-semibold font-display transition-all cursor-pointer"
            title="Bridge this circuit configuration to Quantum Execution Studio"
          >
            <ArrowRight className="h-3.5 w-3.5" />
            Send to Execution Studio
          </button>

          <button
            onClick={handleExecute}
            disabled={loading}
            className="flex items-center gap-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 font-display text-xs font-bold transition-all shadow-md cursor-pointer disabled:opacity-50"
          >
            <Play className="h-3.5 w-3.5 fill-current" />
            {loading ? "Simulating on Aer..." : "Execute Circuit"}
          </button>
        </div>
      </div>

      {/* OpenQASM Import Modal */}
      {isImportModalOpen && (
        <div className="rounded-2xl border border-blue-500/40 bg-slate-900/95 p-5 shadow-xl flex flex-col gap-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <div className="flex items-center gap-2">
              <Code className="h-5 w-5 text-blue-400" />
              <div>
                <h4 className="font-display text-sm font-bold text-slate-100">
                  Import OpenQASM Circuit (2.0 & 3.0)
                </h4>
                <p className="text-xs text-slate-400">
                  Paste OpenQASM source code to parse, validate syntax, and reconstruct the interactive circuit.
                </p>
              </div>
            </div>
            <button
              onClick={() => setIsImportModalOpen(false)}
              className="text-slate-400 hover:text-slate-200 p-1 cursor-pointer"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          {importError && (
            <div className="flex items-start gap-2 rounded-xl border border-rose-800/40 bg-rose-950/20 p-3 text-xs text-rose-300 font-mono">
              <AlertCircle className="h-4 w-4 shrink-0 text-rose-400 mt-0.5" />
              <div className="whitespace-pre-wrap">{importError}</div>
            </div>
          )}

          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 text-xs font-mono">
              <span className="text-slate-400">QASM Version:</span>
              <select
                value={qasmFormatVersion}
                onChange={(e) => setQasmFormatVersion(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1 text-slate-200"
              >
                <option value="auto">Auto-Detect (2.0 / 3.0)</option>
                <option value="2.0">OpenQASM 2.0</option>
                <option value="3.0">OpenQASM 3.0</option>
              </select>
            </div>

            <div className="flex items-center gap-2 text-xs font-mono">
              <span className="text-slate-500 text-[11px]">Load Sample:</span>
              <button
                type="button"
                onClick={() => {
                  setQasmInputText(`OPENQASM 2.0;\ninclude "qelib1.inc";\nqreg q[2];\ncreg c[2];\nh q[0];\ncx q[0],q[1];\nmeasure q[0] -> c[0];\nmeasure q[1] -> c[1];`);
                  setQasmFormatVersion("2.0");
                }}
                className="rounded border border-slate-700 bg-slate-800/80 px-2 py-0.5 text-[11px] text-blue-300 hover:bg-slate-700 cursor-pointer"
              >
                Bell |Φ⁺⟩ (2.0)
              </button>
              <button
                type="button"
                onClick={() => {
                  setQasmInputText(`OPENQASM 3.0;\ninclude "stdgates.inc";\nqubit[3] q;\nbit[3] c;\nh q[0];\ncx q[0], q[1];\ncx q[1], q[2];\nc[0] = measure q[0];\nc[1] = measure q[1];\nc[2] = measure q[2];`);
                  setQasmFormatVersion("3.0");
                }}
                className="rounded border border-slate-700 bg-slate-800/80 px-2 py-0.5 text-[11px] text-purple-300 hover:bg-slate-700 cursor-pointer"
              >
                GHZ State (3.0)
              </button>
              <button
                type="button"
                onClick={() => {
                  setQasmInputText(`OPENQASM 2.0;\ninclude "qelib1.inc";\nqreg q[3];\ncreg c[3];\nrx(1.570796) q[0];\nry(0.785398) q[1];\nrz(3.141593) q[2];\ncx q[0],q[1];\ncx q[1],q[2];\nmeasure q -> c;`);
                  setQasmFormatVersion("2.0");
                }}
                className="rounded border border-slate-700 bg-slate-800/80 px-2 py-0.5 text-[11px] text-amber-300 hover:bg-slate-700 cursor-pointer"
              >
                Rotations Rx/Ry/Rz
              </button>
            </div>
          </div>

          <textarea
            rows={8}
            value={qasmInputText}
            onChange={(e) => setQasmInputText(e.target.value)}
            placeholder={`OPENQASM 2.0;\ninclude "qelib1.inc";\nqreg q[2];\ncreg c[2];\nh q[0];\ncx q[0],q[1];\nmeasure q -> c;`}
            className="w-full rounded-xl border border-slate-800 bg-slate-950 p-3 font-mono text-xs text-slate-100 placeholder:text-slate-600 focus:border-blue-500 focus:outline-none"
          />

          <div className="flex items-center justify-end gap-3">
            <button
              onClick={() => setIsImportModalOpen(false)}
              className="rounded-xl border border-slate-700 bg-slate-800 px-4 py-2 font-display text-xs font-semibold text-slate-300 hover:bg-slate-700 cursor-pointer"
            >
              Cancel
            </button>
            <button
              onClick={handleImportQasm}
              disabled={importingQasm || !qasmInputText.trim()}
              className="flex items-center gap-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white px-5 py-2 font-display text-xs font-bold shadow-md cursor-pointer disabled:opacity-50"
            >
              <Upload className="h-4 w-4" />
              {importingQasm ? "Validating & Importing..." : "Import & Reconstruct Circuit"}
            </button>
          </div>
        </div>
      )}

      {/* Error Banner */}
      {errorMsg && (
        <div className="flex items-center gap-2 rounded-xl border border-rose-800/40 bg-rose-950/20 p-4 text-xs text-rose-300 font-mono">
          <AlertCircle className="h-4 w-4 shrink-0 text-rose-400" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Quick Gate Palette Ribbon (Image 1 Style) */}
      <div className="flex flex-col gap-2 rounded-2xl border border-slate-800 bg-slate-900/80 p-4 shadow-xs">
        <div className="flex items-center justify-between">
          <span className="font-mono text-xs font-bold text-slate-300 flex items-center gap-1.5">
            <Sparkles className="h-3.5 w-3.5 text-blue-400" />
            Quick Gate Palette:
          </span>
          <span className="text-[11px] font-mono text-slate-500">
            Click gate to select & configure targets below
          </span>
        </div>
        <div className="flex items-center gap-2 overflow-x-auto pb-1 pt-1">
          {[
            { id: "H", label: "H", desc: "Hadamard" },
            { id: "X", label: "X", desc: "Pauli-X (NOT)" },
            { id: "Y", label: "Y", desc: "Pauli-Y" },
            { id: "Z", label: "Z", desc: "Pauli-Z" },
            { id: "S", label: "S", desc: "Phase π/2" },
            { id: "SDG", label: "S†", desc: "S-Dagger" },
            { id: "T", label: "T", desc: "π/8 Gate" },
            { id: "TDG", label: "T†", desc: "T-Dagger" },
            { id: "RX", label: "Rx", desc: "Rotation X" },
            { id: "RY", label: "Ry", desc: "Rotation Y" },
            { id: "RZ", label: "Rz", desc: "Rotation Z" },
            { id: "CX", label: "CNOT", desc: "Controlled-X" },
            { id: "CZ", label: "CZ", desc: "Controlled-Z" },
            { id: "SWAP", label: "SWAP", desc: "Swap Qubits" },
            { id: "BARRIER", label: "||", desc: "Barrier" },
            { id: "MEASURE", label: "Meas", desc: "Measurement" },
          ].map((g) => {
            const isSelected = selectedGateType === g.id;
            return (
              <button
                key={g.id}
                onClick={() => setSelectedGateType(g.id)}
                title={g.desc}
                className={cn(
                  "flex h-9 min-w-[42px] px-2.5 items-center justify-center rounded-lg border font-mono text-xs font-bold transition-all cursor-pointer shadow-xs",
                  isSelected
                    ? "bg-blue-600 border-blue-400 text-white shadow-blue-500/30 scale-105 ring-2 ring-blue-500/40"
                    : "bg-slate-800/90 border-slate-700/80 text-slate-300 hover:bg-slate-700 hover:text-white"
                )}
              >
                {g.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Gate Configuration & Insertion Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-800 bg-slate-900/60 p-4 shadow-xs">
        <div className="flex flex-wrap items-center gap-3">
          <span className="font-mono text-xs font-bold text-slate-300 flex items-center gap-1.5">
            <Plus className="h-3.5 w-3.5 text-blue-400" /> Active Gate:
          </span>

          <select
            value={selectedGateType}
            onChange={(e) => setSelectedGateType(e.target.value)}
            className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-xs font-mono font-bold text-slate-100"
          >
            <optgroup label="Single-Qubit Standard">
              <option value="H">H (Hadamard)</option>
              <option value="X">X (Pauli-X / NOT)</option>
              <option value="Y">Y (Pauli-Y)</option>
              <option value="Z">Z (Pauli-Z)</option>
              <option value="S">S (Phase π/2)</option>
              <option value="SDG">S† (S-Dagger)</option>
              <option value="T">T (π/8 Gate)</option>
              <option value="TDG">T† (T-Dagger)</option>
            </optgroup>
            <optgroup label="Single-Qubit Parameterized">
              <option value="RX">Rx(θ) Rotation</option>
              <option value="RY">Ry(θ) Rotation</option>
              <option value="RZ">Rz(φ) Rotation</option>
              <option value="P">P(λ) Phase Shift</option>
              <option value="U">U(θ, φ, λ) Universal</option>
            </optgroup>
            <optgroup label="Multi-Qubit Entangling">
              <option value="CX">CX / CNOT (Controlled-X)</option>
              <option value="CZ">CZ (Controlled-Z)</option>
              <option value="SWAP">SWAP</option>
              <option value="CP">CP(λ) Controlled-Phase</option>
              <option value="CCX">CCX / Toffoli</option>
            </optgroup>
            <optgroup label="Operations">
              <option value="BARRIER">Barrier</option>
              <option value="MEASURE">Measure</option>
            </optgroup>
          </select>

          {/* Control Qubit (for multi-qubit) */}
          {["CX", "CZ", "SWAP", "CP", "CCX"].includes(selectedGateType) && (
            <div className="flex items-center gap-1.5 font-mono text-xs">
              <span className="text-slate-500">Control:</span>
              <select
                value={selectedControl}
                onChange={(e) => setSelectedControl(parseInt(e.target.value, 10))}
                className="rounded-lg border border-slate-700 bg-slate-800 px-2 py-1 text-slate-200"
              >
                {Array.from({ length: numQubits }).map((_, i) => (
                  <option key={i} value={i}>
                    q_{i}
                  </option>
                ))}
              </select>
            </div>
          )}

          {/* Target Qubit */}
          {selectedGateType !== "BARRIER" && (
            <div className="flex items-center gap-1.5 font-mono text-xs">
              <span className="text-slate-500">Target:</span>
              <select
                value={selectedTarget}
                onChange={(e) => setSelectedTarget(parseInt(e.target.value, 10))}
                className="rounded-lg border border-slate-700 bg-slate-800 px-2 py-1 text-slate-200"
              >
                {Array.from({ length: numQubits }).map((_, i) => (
                  <option key={i} value={i}>
                    q_{i}
                  </option>
                ))}
              </select>
            </div>
          )}

          {/* Parameter Slider if rotation */}
          {["RX", "RY", "RZ", "P", "U", "CP"].includes(selectedGateType) && (
            <div className="flex items-center gap-2 font-mono text-xs">
              <span className="text-slate-500">Angle:</span>
              <input
                type="range"
                min="0"
                max={Math.PI * 2}
                step="0.05"
                value={gateParam}
                onChange={(e) => setGateParam(parseFloat(e.target.value))}
                className="w-20"
              />
              <span className="text-blue-400 font-bold">{gateParam.toFixed(2)} rad</span>
            </div>
          )}
        </div>

        <button
          onClick={handleAddGate}
          className="flex items-center gap-1.5 rounded-lg bg-blue-600/30 border border-blue-500/50 hover:bg-blue-600/50 text-blue-200 px-3 py-1.5 font-mono text-xs font-bold transition-all cursor-pointer"
        >
          <Plus className="h-3.5 w-3.5" />
          Insert Operation
        </button>
      </div>

      {/* Visual Circuit Grid */}
      <div className="flex flex-col rounded-2xl border border-slate-800 bg-slate-900/80 p-5 shadow-xs overflow-x-auto">
        <h4 className="font-display text-sm font-bold text-slate-100 mb-4 flex items-center justify-between">
          <span className="flex items-center gap-2">
            <Cpu className="h-4 w-4 text-blue-400" />
            Visual Quantum Circuit Topology
          </span>
          <span className="text-xs font-mono text-slate-500">
            {operations.length} gate operations configured
          </span>
        </h4>

        <div className="min-w-max space-y-4 py-2">
          {/* Qubit Wires */}
          {Array.from({ length: numQubits }).map((_, qIdx) => (
            <div key={qIdx} className="flex items-center gap-3">
              <div className="w-16 font-mono text-xs font-bold text-slate-300 flex items-center justify-between">
                <span>q_{qIdx}</span>
                <span className="text-slate-500 text-[10px]">|0⟩</span>
              </div>

              {/* Wire line & Gate Nodes */}
              <div className="relative flex-1 flex items-center gap-2.5 h-10 px-2 rounded-lg bg-slate-950/60 border border-slate-800/80">
                {/* Center horizontal wire line */}
                <div className="absolute left-0 right-0 top-1/2 h-0.5 bg-slate-700/80 -translate-y-1/2 pointer-events-none" />

                {/* Operations on this wire */}
                {operations.map((op, opIdx) => {
                  const isTarget = op.targets.includes(qIdx);
                  const isControl = op.controls && op.controls.includes(qIdx);
                  const isBarrier = op.gate.toUpperCase() === "BARRIER";

                  if (isTarget) {
                    const isSelected = selectedGateIndex === opIdx;
                    const isParam = ["RX", "RY", "RZ", "P", "U", "CP"].includes(op.gate.toUpperCase());
                    return (
                      <div
                        key={opIdx}
                        onClick={() => {
                          if (isParam) {
                            setSelectedGateIndex(isSelected ? null : opIdx);
                          }
                        }}
                        className={cn(
                          "relative z-10 flex h-8 min-w-[36px] px-1.5 items-center justify-center rounded border font-mono text-xs font-bold shadow-sm transition-all cursor-pointer",
                          getGateBadgeStyle(op.gate),
                          isSelected && "ring-2 ring-amber-400 scale-105 shadow-amber-500/40",
                          isParam && !isSelected && "hover:ring-1 hover:ring-amber-300/60"
                        )}
                        title={
                          isParam
                            ? `Operation #${opIdx}: ${op.gate} on q_${qIdx} (Click to edit rotation angle)`
                            : `Operation #${opIdx}: ${op.gate} on q_${qIdx}`
                        }
                      >
                        {op.gate}
                        {op.params && op.params.length > 0 && (
                          <span className="text-[9px] ml-0.5 opacity-90 font-mono">
                            ({op.params[0].toFixed(2)})
                          </span>
                        )}
                      </div>
                    );
                  }

                  if (isControl) {
                    return (
                      <div
                        key={opIdx}
                        className="relative z-10 flex h-8 min-w-[36px] items-center justify-center"
                        title={`Control qubit for operation #${opIdx}`}
                      >
                        <div className="h-3 w-3 rounded-full bg-purple-400 border border-purple-200" />
                      </div>
                    );
                  }

                  if (isBarrier) {
                    return (
                      <div
                        key={opIdx}
                        className="relative z-10 flex h-8 min-w-[36px] items-center justify-center"
                        title="Quantum Barrier"
                      >
                        <div className="h-8 w-0.5 border-r border-dashed border-slate-500" />
                      </div>
                    );
                  }

                  return (
                    <div
                      key={opIdx}
                      className="relative z-0 h-8 min-w-[36px] flex items-center justify-center pointer-events-none opacity-0"
                    >
                      -
                    </div>
                  );
                })}
              </div>
            </div>
          ))}

          {/* Classical Bit Wires */}
          {numClbits > 0 &&
            Array.from({ length: numClbits }).map((_, cIdx) => (
              <div key={`c-${cIdx}`} className="flex items-center gap-3 opacity-75">
                <div className="w-16 font-mono text-xs text-slate-500 flex items-center justify-between">
                  <span>c_{cIdx}</span>
                  <span className="text-slate-600 text-[10px]">0</span>
                </div>
                <div className="relative flex-1 flex items-center h-4 px-2">
                  <div className="absolute left-0 right-0 top-1/2 h-0.5 bg-slate-800 -translate-y-1/2" />
                  <div className="absolute left-0 right-0 top-1/2 h-0.5 bg-slate-800 translate-y-0.5" />
                </div>
              </div>
            ))}
        </div>

        {/* Wire-Level Interactive Rotation Controls Panel */}
        {selectedGateIndex !== null &&
          operations[selectedGateIndex] &&
          ["RX", "RY", "RZ", "P", "U", "CP"].includes(
            operations[selectedGateIndex].gate.toUpperCase()
          ) && (() => {
            const activeOp = operations[selectedGateIndex];
            const currentRad = activeOp.params?.[0] ?? 1.5708;
            const currentDeg = (currentRad * 180) / Math.PI;

            return (
              <div className="mt-4 pt-4 border-t border-amber-500/30 bg-amber-950/20 rounded-xl p-4 flex flex-col gap-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <SlidersHorizontal className="h-4 w-4 text-amber-400" />
                    <span className="font-display text-xs font-bold text-amber-200">
                      Wire-Level Rotation Control: Operation #{selectedGateIndex} ({activeOp.gate} on q_{activeOp.targets.join(",")})
                    </span>
                    <span className="text-[10px] font-mono text-amber-400/80 bg-amber-500/10 border border-amber-500/30 px-2 py-0.5 rounded">
                      Live Parameter Update
                    </span>
                  </div>
                  <button
                    onClick={() => setSelectedGateIndex(null)}
                    className="text-slate-400 hover:text-slate-200 p-1 cursor-pointer"
                    title="Close Rotation Controls"
                  >
                    <X className="h-4 w-4" />
                  </button>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-center">
                  {/* Radians Input */}
                  <div className="flex flex-col gap-1">
                    <label className="text-[11px] font-mono text-slate-400">
                      Angle in Radians:
                    </label>
                    <div className="flex items-center gap-2">
                      <input
                        type="number"
                        step="0.01"
                        value={Number(currentRad.toFixed(4))}
                        onChange={(e) => {
                          const val = parseFloat(e.target.value);
                          if (!isNaN(val)) handleUpdateGateParam(selectedGateIndex, val);
                        }}
                        className="w-full rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1 text-xs font-mono text-slate-100"
                      />
                      <span className="text-xs font-mono text-slate-400">rad</span>
                    </div>
                  </div>

                  {/* Degrees Input */}
                  <div className="flex flex-col gap-1">
                    <label className="text-[11px] font-mono text-slate-400">
                      Angle in Degrees:
                    </label>
                    <div className="flex items-center gap-2">
                      <input
                        type="number"
                        step="1"
                        value={Number(currentDeg.toFixed(1))}
                        onChange={(e) => {
                          const val = parseFloat(e.target.value);
                          if (!isNaN(val)) {
                            handleUpdateGateParam(selectedGateIndex, (val * Math.PI) / 180);
                          }
                        }}
                        className="w-full rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1 text-xs font-mono text-slate-100"
                      />
                      <span className="text-xs font-mono text-slate-400">deg (°)</span>
                    </div>
                  </div>

                  {/* Slider Control */}
                  <div className="flex flex-col gap-1">
                    <div className="flex justify-between text-[11px] font-mono text-slate-400">
                      <span>Continuous Scrub:</span>
                      <span className="text-amber-400 font-bold">{currentRad.toFixed(3)} rad ({currentDeg.toFixed(1)}°)</span>
                    </div>
                    <input
                      type="range"
                      min="0"
                      max={2 * Math.PI}
                      step="0.02"
                      value={currentRad}
                      onChange={(e) => {
                        handleUpdateGateParam(selectedGateIndex, parseFloat(e.target.value));
                      }}
                      className="w-full"
                    />
                  </div>
                </div>

                {/* Quick Angle Presets */}
                <div className="flex flex-wrap items-center gap-2 pt-1">
                  <span className="text-[11px] font-mono text-slate-400">Presets:</span>
                  {[
                    { label: "0° (0)", rad: 0 },
                    { label: "30° (π/6)", rad: Math.PI / 6 },
                    { label: "45° (π/4)", rad: Math.PI / 4 },
                    { label: "60° (π/3)", rad: Math.PI / 3 },
                    { label: "90° (π/2)", rad: Math.PI / 2 },
                    { label: "180° (π)", rad: Math.PI },
                    { label: "270° (3π/2)", rad: (3 * Math.PI) / 2 },
                    { label: "360° (2π)", rad: 2 * Math.PI },
                  ].map((preset) => (
                    <button
                      key={preset.label}
                      type="button"
                      onClick={() => handleUpdateGateParam(selectedGateIndex, preset.rad)}
                      className="rounded border border-slate-700 bg-slate-800 hover:bg-slate-700 px-2 py-0.5 text-[11px] font-mono text-slate-300 hover:text-white transition-all cursor-pointer"
                    >
                      {preset.label}
                    </button>
                  ))}
                </div>
              </div>
            );
          })()}

        {/* Gate Actions List */}
        {operations.length > 0 && (
          <div className="mt-4 pt-4 border-t border-slate-800/80 flex flex-wrap gap-2">
            {operations.map((op, idx) => {
              const isParam = ["RX", "RY", "RZ", "P", "U", "CP"].includes(op.gate.toUpperCase());
              const isSelected = selectedGateIndex === idx;

              return (
                <div
                  key={idx}
                  className={cn(
                    "flex items-center gap-1.5 rounded-lg border px-2.5 py-1 font-mono text-xs transition-all",
                    isSelected
                      ? "border-amber-500 bg-amber-950/40 text-amber-200 shadow-xs"
                      : "border-slate-800 bg-slate-950 text-slate-300"
                  )}
                >
                  <span className="text-slate-500">#{idx}</span>
                  <strong className="text-blue-400">{op.gate}</strong>
                  <span className="text-slate-500">q{op.targets.join(",")}</span>
                  {isParam && (
                    <button
                      onClick={() => setSelectedGateIndex(isSelected ? null : idx)}
                      className={cn(
                        "p-0.5 transition-colors cursor-pointer",
                        isSelected ? "text-amber-400" : "text-slate-400 hover:text-amber-300"
                      )}
                      title="Adjust rotation angle"
                    >
                      <SlidersHorizontal className="h-3 w-3" />
                    </button>
                  )}
                  <button
                    onClick={() => handleDuplicateGate(idx)}
                    className="text-slate-500 hover:text-slate-300 p-0.5 cursor-pointer"
                    title="Duplicate"
                  >
                    <Copy className="h-3 w-3" />
                  </button>
                  <button
                    onClick={() => handleRemoveGate(idx)}
                    className="text-slate-500 hover:text-rose-400 p-0.5 cursor-pointer"
                    title="Remove"
                  >
                    <Trash2 className="h-3 w-3" />
                  </button>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Step-by-Step State Evolution Timeline Slider */}
      {stepEvolution.length > 0 && (
        <div className="flex flex-col rounded-2xl border border-slate-800 bg-slate-900/70 p-5 shadow-xs">
          <div className="flex flex-wrap items-center justify-between gap-4 mb-3">
            <div>
              <h4 className="font-display text-sm font-bold text-slate-100 flex items-center gap-2">
                <Activity className="h-4 w-4 text-emerald-400" />
                State Evolution Across Circuit Steps ({stepEvolution.length} States)
              </h4>
              <p className="text-xs text-slate-400 mt-0.5">
                Scrub through the timeline to observe how intermediate statevectors evolve after each gate.
              </p>
            </div>
            <span className="font-mono text-xs text-blue-400 bg-blue-950/40 border border-blue-800/40 px-3 py-1 rounded-lg">
              Step {activeStepIndex} / {stepEvolution.length - 1}:{" "}
              {stepEvolution[activeStepIndex]?.description || "Initial Ground State"}
            </span>
          </div>

          <input
            type="range"
            min="0"
            max={stepEvolution.length - 1}
            value={activeStepIndex}
            onChange={(e) => setActiveStepIndex(parseInt(e.target.value, 10))}
            className="w-full my-2"
          />

          {/* Scrubbed Reduced Bloch Spheres */}
          {activeScrubbedState && activeScrubbedState.reduced_states && (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-3">
              {activeScrubbedState.reduced_states.map((rq) => (
                <BlochSphereView
                  key={rq.qubit_index}
                  qubitIndex={rq.qubit_index}
                  blochVector={rq.bloch_vector}
                  purity={rq.purity}
                  classification={rq.state_classification}
                  size={120}
                />
              ))}
            </div>
          )}
        </div>
      )}

      {/* Experimental Results: Density Matrix & State Amplitudes (Image 1 Style) */}
      {activeScrubbedState && activeScrubbedState.is_statevector_computed && (
        <div className="flex flex-col gap-5 rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-xs">
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800/80 pb-3">
            <div>
              <h4 className="font-display text-sm font-bold text-slate-100 flex items-center gap-2">
                <Grid className="h-4 w-4 text-purple-400" />
                Experimental Results & Density Matrix
              </h4>
              <p className="text-xs text-slate-400 mt-0.5">
                Exact quantum state representation, density operator ρ = |ψ⟩⟨ψ|, and state amplitudes.
              </p>
            </div>

            <div className="flex items-center gap-3 font-mono text-xs">
              <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800 border border-slate-700 text-slate-300">
                <span className="text-slate-500">Purity γ:</span>
                <strong className="text-emerald-400 font-bold">
                  {(activeScrubbedState.reduced_states?.[0]?.purity ?? 1.0).toFixed(3)}
                </strong>
              </span>
              <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800 border border-slate-700 text-slate-300">
                <span className="text-slate-500">S(ρ):</span>
                <strong className="text-purple-400 font-bold">
                  {(activeScrubbedState.von_neumann_entropy ?? 0.0).toFixed(3)}
                </strong>
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Density Matrix Visualizer */}
            <div className="flex flex-col rounded-xl border border-slate-800/80 bg-slate-950/80 p-4">
              <div className="flex items-center justify-between mb-3">
                <span className="font-mono text-xs font-bold text-slate-200">
                  Density Matrix ρ ({activeScrubbedState.total_dimension}×{activeScrubbedState.total_dimension})
                </span>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => setMatrixViewMode("real")}
                    className={cn(
                      "flex items-center gap-1.5 px-2.5 py-1 rounded-md font-mono text-xs font-semibold transition-all",
                      matrixViewMode === "real"
                        ? "bg-purple-600/40 text-purple-200 border border-purple-500/60"
                        : "text-slate-400 hover:text-slate-200"
                    )}
                  >
                    <span className="h-2 w-2 rounded-full bg-purple-400" />
                    Real Part
                  </button>
                  <button
                    onClick={() => setMatrixViewMode("imag")}
                    className={cn(
                      "flex items-center gap-1.5 px-2.5 py-1 rounded-md font-mono text-xs font-semibold transition-all",
                      matrixViewMode === "imag"
                        ? "bg-cyan-600/40 text-cyan-200 border border-cyan-500/60"
                        : "text-slate-400 hover:text-slate-200"
                    )}
                  >
                    <span className="h-2 w-2 rounded-full bg-cyan-400" />
                    Imag Part
                  </button>
                </div>
              </div>

              {/* Matrix Heatmap Table */}
              {activeScrubbedState.full_density_matrix_real &&
              activeScrubbedState.full_density_matrix_real.length <= 8 ? (
                <div className="overflow-x-auto">
                  <table className="w-full border-collapse font-mono text-[11px] text-center">
                    <thead>
                      <tr>
                        <th className="p-1 text-slate-500 text-[10px]"></th>
                        {activeScrubbedState.full_density_matrix_real.map((_, col) => (
                          <th key={col} className="p-1 text-slate-500 font-bold text-[10px]">
                            |{col.toString(2).padStart(activeScrubbedState.qubit_count, "0")}⟩
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {activeScrubbedState.full_density_matrix_real.map((rowVals, r) => (
                        <tr key={r}>
                          <td className="p-1 text-slate-500 font-bold text-[10px]">
                            |{r.toString(2).padStart(activeScrubbedState.qubit_count, "0")}⟩
                          </td>
                          {rowVals.map((val, c) => {
                            const imagVal = activeScrubbedState.full_density_matrix_imag?.[r]?.[c] ?? 0;
                            const displayVal = matrixViewMode === "real" ? val : imagVal;
                            const intensity = Math.min(1, Math.abs(displayVal));
                            return (
                              <td
                                key={c}
                                className="p-1.5 border border-slate-800/80 rounded"
                                style={{
                                  backgroundColor:
                                    matrixViewMode === "real"
                                      ? `rgba(168, 85, 247, ${intensity * 0.45})`
                                      : `rgba(6, 182, 212, ${intensity * 0.45})`,
                                }}
                                title={`ρ[${r},${c}] = ${val.toFixed(4)} + ${imagVal.toFixed(4)}i`}
                              >
                                <span className={cn("font-bold", Math.abs(displayVal) > 0.001 ? "text-slate-100" : "text-slate-600")}>
                                  {displayVal.toFixed(2)}
                                </span>
                              </td>
                            );
                          })}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <div className="p-4 text-center text-xs text-slate-400 font-mono">
                  Density matrix dimension is {activeScrubbedState.total_dimension}×{activeScrubbedState.total_dimension}.
                  Showing amplitude probabilities summary.
                </div>
              )}
            </div>

            {/* State Amplitudes Table */}
            <div className="flex flex-col rounded-xl border border-slate-800/80 bg-slate-950/80 p-4">
              <span className="font-mono text-xs font-bold text-slate-200 mb-3 flex items-center justify-between">
                <span>State Amplitudes (|x⟩)</span>
                <span className="text-slate-500 text-[11px] font-normal">
                  ∑ |α_i|² = 1.000
                </span>
              </span>

              <div className="max-h-56 overflow-y-auto space-y-1.5 pr-1 font-mono text-xs">
                {activeScrubbedState.amplitudes.slice(0, 16).map((amp) => (
                  <div
                    key={amp.index ?? amp.bitstring}
                    className="flex items-center justify-between p-1.5 rounded-lg bg-slate-900/60 border border-slate-800/60 text-[11px]"
                  >
                    <div className="flex items-center gap-2">
                      <span className="text-blue-400 font-bold">{amp.ket || `|${amp.bitstring}⟩`}</span>
                      <span className="text-slate-400">
                        {amp.real >= 0 ? "+" : ""}
                        {amp.real.toFixed(3)} {amp.imag >= 0 ? "+" : ""}
                        {amp.imag.toFixed(3)}i
                      </span>
                    </div>

                    <div className="flex items-center gap-3">
                      <div className="w-20 bg-slate-800 rounded-full h-1.5 overflow-hidden">
                        <div
                          className="bg-blue-500 h-full rounded-full"
                          style={{ width: `${Math.min(100, amp.probability * 100)}%` }}
                        />
                      </div>
                      <span className="text-slate-200 font-bold w-12 text-right">
                        {(amp.probability * 100).toFixed(1)}%
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Measurement Distribution Histogram (Image 3 Style) */}
      {measurements && measurements.distribution && measurements.distribution.length > 0 && (
        <div className="flex flex-col rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-xs">
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800/80 pb-3 mb-4">
            <div>
              <h4 className="font-display text-sm font-bold text-slate-100 flex items-center gap-2">
                <BarChart3 className="h-4 w-4 text-blue-400" />
                Measurement Outcome Probabilities (Aer Simulator — {measurements.total_shots} Shots)
              </h4>
              <p className="text-xs text-slate-400 mt-0.5">
                Exact simulated projective measurement collapse across computational basis states.
              </p>
            </div>

            <div className="font-mono text-xs text-slate-400">
              Unique Basis Outcomes: <strong className="text-blue-400">{measurements.distribution.length}</strong>
            </div>
          </div>

          {/* Matplotlib style bar chart container */}
          <div className="p-4 rounded-xl bg-slate-950 border border-slate-800/80">
            <div className="flex items-end justify-around gap-2 h-48 pt-6 pb-2 border-b border-slate-700/60">
              {measurements.distribution
                .slice()
                .sort((a, b) => a.bitstring.localeCompare(b.bitstring))
                .map((entry) => {
                  const prob = entry.probability;
                  const heightPercent = Math.max(6, Math.min(100, prob * 100));
                  const cnt = (entry as any).counts ?? entry.count ?? (measurements.raw_counts ? measurements.raw_counts[entry.bitstring] : 0);
                  return (
                    <div key={entry.bitstring} className="flex-1 flex flex-col items-center justify-end h-full max-w-[64px]">
                      {/* Probability value displayed atop the bar */}
                      <span className="font-mono text-[10px] font-bold text-blue-300 mb-1">
                        {prob.toFixed(3)}
                      </span>

                      {/* Bar */}
                      <div
                        className="w-full rounded-t-md bg-blue-500 hover:bg-blue-400 transition-all shadow-md cursor-pointer"
                        style={{ height: `${heightPercent}%` }}
                        title={`|${entry.bitstring}⟩: ${(prob * 100).toFixed(1)}% (${cnt} counts)`}
                      />
                    </div>
                  );
                })}
            </div>

            {/* X-axis Bitstring Labels */}
            <div className="flex items-center justify-around gap-2 pt-2">
              {measurements.distribution
                .slice()
                .sort((a, b) => a.bitstring.localeCompare(b.bitstring))
                .map((entry) => (
                  <div key={entry.bitstring} className="flex-1 text-center max-w-[64px]">
                    <span className="font-mono text-xs font-bold text-slate-300">
                      |{entry.bitstring}⟩
                    </span>
                  </div>
                ))}
            </div>
          </div>
        </div>
      )}

      {/* OpenQASM & ASCII Export */}
      <div className="flex flex-col rounded-2xl border border-slate-800 bg-slate-900/80 p-5 shadow-xs font-mono text-xs">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-3 mb-3">
          <div className="flex items-center gap-2">
            <button
              onClick={() => setQasmTab("qasm2")}
              className={cn(
                "px-3 py-1 rounded-lg font-bold transition-all",
                qasmTab === "qasm2"
                  ? "bg-blue-600 text-white"
                  : "text-slate-400 hover:text-slate-200"
              )}
            >
              OpenQASM 2.0
            </button>
            <button
              onClick={() => setQasmTab("qasm3")}
              className={cn(
                "px-3 py-1 rounded-lg font-bold transition-all",
                qasmTab === "qasm3"
                  ? "bg-purple-600 text-white"
                  : "text-slate-400 hover:text-slate-200"
              )}
            >
              OpenQASM 3.0
            </button>
            <button
              onClick={() => setQasmTab("ascii")}
              className={cn(
                "px-3 py-1 rounded-lg font-bold transition-all",
                qasmTab === "ascii"
                  ? "bg-emerald-600 text-white"
                  : "text-slate-400 hover:text-slate-200"
              )}
            >
              ASCII Diagram
            </button>
          </div>

          <button
            onClick={handleCopyQasm}
            className="flex items-center gap-1.5 px-3 py-1 rounded-lg border border-slate-700 bg-slate-800 text-slate-300 hover:bg-slate-700 hover:text-white transition-all cursor-pointer"
          >
            {copiedQasm ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
            {copiedQasm ? "Copied" : "Copy Source"}
          </button>
        </div>

        <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800/80 overflow-x-auto max-h-60 text-slate-300 text-[11px] leading-relaxed">
          {qasmTab === "qasm2"
            ? circuitData?.qasm2 || "// Generating OpenQASM 2.0..."
            : qasmTab === "qasm3"
            ? circuitData?.qasm3 || "// Generating OpenQASM 3.0..."
            : circuitData?.ascii_diagram || "-- Generating ASCII diagram --"}
        </pre>
      </div>
    </div>
  );
}
