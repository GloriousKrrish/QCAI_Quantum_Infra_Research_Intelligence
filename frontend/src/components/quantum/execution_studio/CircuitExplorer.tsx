import React, { useState } from "react";
import {
  Cpu,
  Layers,
  ZoomIn,
  ZoomOut,
  RotateCcw,
  Code,
  FileText,
  Info,
  CheckCircle2,
  Copy,
  Check,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import type { DeconstructedCircuitSchema, CircuitGateInstruction } from "../../../lib/api";

interface CircuitExplorerProps {
  circuitData: DeconstructedCircuitSchema;
}

export default function CircuitExplorer({ circuitData }: CircuitExplorerProps) {
  const [viewMode, setViewMode] = useState<"logical" | "transpiled">("logical");
  const [selectedGate, setSelectedGate] = useState<CircuitGateInstruction | null>(null);
  const [showQasmModal, setShowQasmModal] = useState<boolean>(false);
  const [showAsciiModal, setShowAsciiModal] = useState<boolean>(false);
  const [zoomLevel, setZoomLevel] = useState<number>(1.0);
  const [copiedQasm, setCopiedQasm] = useState<boolean>(false);

  const activeCircuit =
    viewMode === "transpiled" && circuitData.transpiled
      ? circuitData.transpiled
      : circuitData;

  const instructions = activeCircuit.instructions || [];
  const numQubits = circuitData.num_qubits || 2;
  const numClbits = circuitData.num_clbits || numQubits;

  // Group instructions into step columns for wire layout
  const maxStep = instructions.length > 0 ? Math.max(...instructions.map((i) => i.step)) + 1 : 1;
  const stepColumns: CircuitGateInstruction[][] = Array.from({ length: maxStep }, () => []);
  instructions.forEach((inst) => {
    if (inst.step < maxStep) {
      stepColumns[inst.step].push(inst);
    }
  });

  const getGateColor = (gate: string) => {
    switch (gate.toUpperCase()) {
      case "H":
        return "bg-blue-600 border-blue-500 text-white shadow-blue-900/30";
      case "X":
      case "NOT":
        return "bg-emerald-600 border-emerald-500 text-white shadow-emerald-900/30";
      case "Y":
        return "bg-teal-600 border-teal-500 text-white shadow-teal-900/30";
      case "Z":
        return "bg-indigo-600 border-indigo-500 text-white shadow-indigo-900/30";
      case "S":
      case "T":
        return "bg-cyan-600 border-cyan-500 text-white shadow-cyan-900/30";
      case "RX":
      case "RY":
      case "RZ":
        return "bg-amber-600 border-amber-500 text-white shadow-amber-900/30";
      case "RZZ":
        return "bg-purple-600 border-purple-500 text-white shadow-purple-900/30";
      case "CX":
      case "CNOT":
        return "bg-purple-700 border-purple-600 text-white shadow-purple-900/30";
      case "MEASURE":
        return "bg-slate-800 border-slate-700 text-slate-200 shadow-slate-900/30";
      case "BARRIER":
        return "bg-slate-700/50 border-dashed border-slate-500 text-slate-400";
      default:
        return "bg-blue-700 border-blue-600 text-white shadow-blue-900/30";
    }
  };

  const handleCopyQasm = () => {
    const textToCopy =
      viewMode === "transpiled" && circuitData.transpiled
        ? circuitData.transpiled.qasm
        : circuitData.qasm;
    navigator.clipboard.writeText(textToCopy);
    setCopiedQasm(true);
    setTimeout(() => setCopiedQasm(false), 2000);
  };

  return (
    <div className="flex flex-col gap-5">
      {/* Circuit Header Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-800 bg-slate-900/90 p-4 shadow-sm backdrop-blur-md">
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex rounded-lg border border-slate-700 bg-slate-800/80 p-0.5">
            <button
              onClick={() => setViewMode("logical")}
              className={cn(
                "flex items-center gap-2 rounded-md px-3 py-1.5 text-xs font-semibold transition-all",
                viewMode === "logical"
                  ? "bg-blue-600 text-white shadow-xs"
                  : "text-slate-400 hover:text-slate-200"
              )}
            >
              <Cpu className="h-3.5 w-3.5" />
              Logical Circuit (Ansatz)
            </button>
            <button
              onClick={() => setViewMode("transpiled")}
              disabled={!circuitData.transpiled}
              className={cn(
                "flex items-center gap-2 rounded-md px-3 py-1.5 text-xs font-semibold transition-all",
                viewMode === "transpiled"
                  ? "bg-purple-600 text-white shadow-xs"
                  : "text-slate-400 hover:text-slate-200 disabled:opacity-40"
              )}
            >
              <Layers className="h-3.5 w-3.5" />
              Transpiled Hardware Basis ({circuitData.transpiled?.basis_gates.join(", ") || "u, cx"})
            </button>
          </div>

          <div className="h-5 w-px bg-slate-800" />

          {/* Quick Metrics */}
          <div className="flex items-center gap-4 text-xs font-mono">
            <span className="text-slate-400">
              Qubits: <strong className="text-slate-200">{numQubits}</strong>
            </span>
            <span className="text-slate-400">
              Depth: <strong className="text-blue-400">{activeCircuit.depth}</strong>
            </span>
            <span className="text-slate-400">
              Total Gates: <strong className="text-emerald-400">{activeCircuit.total_gates}</strong>
            </span>
            <span className="text-slate-400">
              2-Qubit Entanglers:{" "}
              <strong className="text-purple-400">{activeCircuit.two_qubit_gates}</strong>
            </span>
          </div>
        </div>

        {/* Toolbar Actions */}
        <div className="flex items-center gap-2">
          <div className="flex items-center rounded-lg border border-slate-700 bg-slate-800 p-0.5">
            <button
              onClick={() => setZoomLevel((z) => Math.max(0.6, z - 0.1))}
              className="p-1.5 text-slate-400 hover:text-slate-200"
              title="Zoom Out"
            >
              <ZoomOut className="h-3.5 w-3.5" />
            </button>
            <span className="px-2 font-mono text-[11px] text-slate-300">
              {Math.round(zoomLevel * 100)}%
            </span>
            <button
              onClick={() => setZoomLevel((z) => Math.min(1.6, z + 0.1))}
              className="p-1.5 text-slate-400 hover:text-slate-200"
              title="Zoom In"
            >
              <ZoomIn className="h-3.5 w-3.5" />
            </button>
            <button
              onClick={() => setZoomLevel(1.0)}
              className="p-1.5 text-slate-400 hover:text-slate-200"
              title="Reset Zoom"
            >
              <RotateCcw className="h-3.5 w-3.5" />
            </button>
          </div>

          <button
            onClick={() => setShowQasmModal(true)}
            className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-semibold text-slate-300 hover:bg-slate-700 transition-colors"
          >
            <Code className="h-3.5 w-3.5 text-blue-400" />
            QASM 2.0
          </button>

          <button
            onClick={() => setShowAsciiModal(true)}
            className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-semibold text-slate-300 hover:bg-slate-700 transition-colors"
          >
            <FileText className="h-3.5 w-3.5 text-emerald-400" />
            Text Diagram
          </button>
        </div>
      </div>

      {/* Main Interactive Circuit Canvas */}
      <div className="relative overflow-x-auto rounded-xl border border-slate-800 bg-slate-950 p-6 shadow-inner min-h-[380px]">
        <div
          style={{ transform: `scale(${zoomLevel})`, transformOrigin: "top left" }}
          className="min-w-max transition-transform duration-150"
        >
          {/* Qubit Wires */}
          <div className="flex flex-col gap-6 py-2">
            {Array.from({ length: numQubits }).map((_, qIdx) => {
              const wireLabel = circuitData.qubit_wires?.[qIdx]?.label || `q_${qIdx}`;
              return (
                <div key={qIdx} className="relative flex items-center h-12">
                  {/* Qubit Wire Head */}
                  <div className="z-10 flex w-28 shrink-0 items-center justify-between pr-3 font-mono text-xs text-slate-300 select-none">
                    <span className="font-bold text-blue-400">{wireLabel}</span>
                    <span className="rounded bg-slate-800/90 px-1.5 py-0.5 text-[10px] text-slate-400 border border-slate-700">
                      |0⟩
                    </span>
                  </div>

                  {/* Horizontal Wire Line */}
                  <div className="absolute left-28 right-0 h-[2px] bg-slate-700/80 pointer-events-none" />

                  {/* Gate Slots along the wire */}
                  <div className="relative z-10 flex items-center gap-3 pl-4">
                    {stepColumns.map((colGates, stepIdx) => {
                      const gateOnThisWire = colGates.find(
                        (g) => g.qubits.includes(qIdx) || g.controls.includes(qIdx) || g.targets.includes(qIdx)
                      );

                      if (!gateOnThisWire) {
                        return (
                          <div
                            key={stepIdx}
                            className="w-12 h-10 flex items-center justify-center opacity-0 pointer-events-none"
                          />
                        );
                      }

                      const isControl = gateOnThisWire.controls.includes(qIdx);
                      const isTarget = gateOnThisWire.targets.includes(qIdx);
                      const isMultiQubit = gateOnThisWire.qubits.length > 1;

                      // Controlled node: black dot
                      if (isControl) {
                        return (
                          <div
                            key={stepIdx}
                            onClick={() => setSelectedGate(gateOnThisWire)}
                            className="w-12 h-10 flex items-center justify-center cursor-pointer group"
                            title={`Control Qubit on Step ${gateOnThisWire.step} for ${gateOnThisWire.gate}`}
                          >
                            <div className="h-3.5 w-3.5 rounded-full bg-blue-400 border-2 border-slate-950 shadow-md group-hover:scale-125 transition-transform" />
                          </div>
                        );
                      }

                      // Target gate or single-qubit gate
                      return (
                        <div
                          key={stepIdx}
                          onClick={() => setSelectedGate(gateOnThisWire)}
                          className={cn(
                            "w-12 h-10 flex flex-col items-center justify-center rounded-lg border text-xs font-bold cursor-pointer transition-all hover:scale-110 select-none shadow-md",
                            getGateColor(gateOnThisWire.gate),
                            selectedGate?.step === gateOnThisWire.step && "ring-2 ring-white ring-offset-2 ring-offset-slate-950"
                          )}
                          title={`${gateOnThisWire.gate} gate (qubits: ${gateOnThisWire.qubits.join(", ")})`}
                        >
                          <span className="font-mono text-[11px] leading-tight">
                            {gateOnThisWire.gate}
                          </span>
                          {gateOnThisWire.params.length > 0 && (
                            <span className="text-[9px] opacity-80 font-mono scale-90">
                              {gateOnThisWire.params[0].toFixed(2)}
                            </span>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}

            {/* Classical Register Wire */}
            <div className="relative flex items-center h-10 mt-2 pt-2 border-t border-slate-800">
              <div className="z-10 flex w-28 shrink-0 items-center justify-between pr-3 font-mono text-xs text-slate-400 select-none">
                <span className="font-bold text-slate-500">meas</span>
                <span className="text-[10px] text-slate-500">/{numClbits}</span>
              </div>
              <div className="absolute left-28 right-0 h-[3px] border-b-2 border-double border-slate-700/80 pointer-events-none" />
            </div>
          </div>
        </div>
      </div>

      {/* Selected Gate Inspection Drawer */}
      {selectedGate && (
        <div className="rounded-xl border border-blue-500/30 bg-blue-950/30 p-4 backdrop-blur-md animate-in fade-in slide-in-from-top-2 duration-200">
          <div className="flex items-start justify-between gap-4">
            <div className="flex items-center gap-3">
              <div
                className={cn(
                  "flex h-10 w-10 items-center justify-center rounded-lg border text-sm font-bold shadow-sm",
                  getGateColor(selectedGate.gate)
                )}
              >
                {selectedGate.gate}
              </div>
              <div>
                <h4 className="text-sm font-bold text-slate-100 font-display">
                  {selectedGate.display_name} Gate (Step #{selectedGate.step})
                </h4>
                <p className="text-xs text-slate-300 mt-0.5">{selectedGate.description}</p>
              </div>
            </div>

            <button
              onClick={() => setSelectedGate(null)}
              className="text-xs text-slate-400 hover:text-slate-200 px-2 py-1 rounded bg-slate-800/60"
            >
              Dismiss
            </button>
          </div>

          <div className="mt-3 grid grid-cols-2 md:grid-cols-4 gap-2 text-xs font-mono bg-slate-900/80 rounded-lg p-2.5 border border-slate-800">
            <div>
              <span className="text-slate-500">Target Qubits:</span>{" "}
              <strong className="text-slate-200">
                {selectedGate.targets.length > 0 ? selectedGate.targets.map((q) => `q_${q}`).join(", ") : "None"}
              </strong>
            </div>
            <div>
              <span className="text-slate-500">Control Qubits:</span>{" "}
              <strong className="text-blue-400">
                {selectedGate.controls.length > 0 ? selectedGate.controls.map((q) => `q_${q}`).join(", ") : "None"}
              </strong>
            </div>
            <div>
              <span className="text-slate-500">Parameter Angles:</span>{" "}
              <strong className="text-amber-400">
                {selectedGate.params.length > 0 ? selectedGate.params.join(", ") : "None"}
              </strong>
            </div>
            <div>
              <span className="text-slate-500">Is Controlled:</span>{" "}
              <strong className="text-purple-400">{selectedGate.is_controlled ? "Yes (Entangling)" : "No"}</strong>
            </div>
          </div>
        </div>
      )}

      {/* QASM Modal */}
      {showQasmModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-xs">
          <div className="flex max-h-[85vh] w-full max-w-2xl flex-col rounded-2xl border border-slate-700 bg-slate-900 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-800 px-6 py-4">
              <div className="flex items-center gap-2">
                <Code className="h-5 w-5 text-blue-400" />
                <h3 className="font-display font-bold text-slate-100">
                  OpenQASM 2.0 Circuit Specification
                </h3>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={handleCopyQasm}
                  className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs text-slate-300 hover:bg-slate-700 transition-colors"
                >
                  {copiedQasm ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
                  {copiedQasm ? "Copied" : "Copy QASM"}
                </button>
                <button
                  onClick={() => setShowQasmModal(false)}
                  className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-slate-200"
                >
                  ✕
                </button>
              </div>
            </div>
            <div className="overflow-y-auto p-6 font-mono text-xs text-slate-300 bg-slate-950/60">
              <pre className="whitespace-pre-wrap leading-relaxed">
                {viewMode === "transpiled" && circuitData.transpiled
                  ? circuitData.transpiled.qasm
                  : circuitData.qasm}
              </pre>
            </div>
          </div>
        </div>
      )}

      {/* ASCII Text Diagram Modal */}
      {showAsciiModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-xs">
          <div className="flex max-h-[85vh] w-full max-w-4xl flex-col rounded-2xl border border-slate-700 bg-slate-900 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-800 px-6 py-4">
              <div className="flex items-center gap-2">
                <FileText className="h-5 w-5 text-emerald-400" />
                <h3 className="font-display font-bold text-slate-100">
                  Qiskit Native Text ASCII Circuit Diagram
                </h3>
              </div>
              <button
                onClick={() => setShowAsciiModal(false)}
                className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-slate-200"
              >
                ✕
              </button>
            </div>
            <div className="overflow-auto p-6 font-mono text-xs text-emerald-400 bg-slate-950">
              <pre className="whitespace-pre leading-snug">
                {viewMode === "transpiled" && circuitData.transpiled
                  ? circuitData.transpiled.ascii_diagram
                  : circuitData.ascii_diagram}
              </pre>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
