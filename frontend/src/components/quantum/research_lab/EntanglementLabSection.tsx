import React, { useState, useEffect } from "react";
import {
  Sparkles,
  Layers,
  Play,
  RotateCcw,
  Activity,
  CheckCircle2,
  Info,
  Scale,
  ShieldCheck,
  ShieldAlert,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import { runResearchEntanglement } from "../../../lib/api";
import BlochSphereView from "./BlochSphereView";

export default function EntanglementLabSection() {
  const [systemType, setSystemType] = useState<string>("bell_phi_plus");
  const [loading, setLoading] = useState<boolean>(false);
  const [entanglementResult, setEntanglementResult] = useState<any>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleRun = async () => {
    try {
      setLoading(true);
      setErrorMsg(null);
      const res = await runResearchEntanglement({ system_type: systemType });
      setEntanglementResult(res);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to execute entanglement experiment");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleRun();
  }, [systemType]);

  return (
    <div className="flex flex-col gap-6">
      {/* Top Selector Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-sm backdrop-blur-md">
        <div className="flex items-center gap-3">
          <span className="font-mono text-xs font-bold text-slate-400">Quantum System:</span>
          <select
            value={systemType}
            onChange={(e) => setSystemType(e.target.value)}
            className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-mono font-bold text-slate-100"
          >
            <option value="bell_phi_plus">Bell State |Φ⁺⟩ = (|00⟩ + |11⟩) / √2 (Maximally Entangled)</option>
            <option value="bell_psi_minus">Singlet State |Ψ⁻⟩ = (|01⟩ - |10⟩) / √2 (Antisymmetric)</option>
            <option value="separable_product">Separable Product State |++⟩ (Zero Entanglement)</option>
            <option value="ghz_3">3-Qubit GHZ State (|000⟩ + |111⟩) / √2</option>
            <option value="w_state_3">3-Qubit W State (|001⟩ + |010⟩ + |100⟩) / √3</option>
          </select>
        </div>

        <button
          onClick={handleRun}
          disabled={loading}
          className="flex items-center gap-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 font-display text-xs font-bold transition-all shadow-md cursor-pointer disabled:opacity-50"
        >
          <Play className="h-3.5 w-3.5 fill-current" />
          {loading ? "Evaluating Partial Traces..." : "Analyze Entanglement"}
        </button>
      </div>

      {errorMsg && (
        <div className="p-4 rounded-xl border border-rose-800/40 bg-rose-950/20 text-xs font-mono text-rose-300">
          {errorMsg}
        </div>
      )}

      {/* Entanglement Status & Metrics */}
      {entanglementResult && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
            <span className="text-xs text-slate-400">Physical Classification</span>
            <div className="flex items-center gap-2 mt-1">
              <span
                className={cn(
                  "rounded-full px-2.5 py-0.5 text-xs font-bold border",
                  entanglementResult.is_entangled
                    ? "bg-purple-500/10 border-purple-500/30 text-purple-400"
                    : "bg-blue-500/10 border-blue-500/30 text-blue-400"
                )}
              >
                {entanglementResult.is_entangled ? "GENUINE ENTANGLED" : "SEPARABLE PRODUCT"}
              </span>
            </div>
            <span className="text-[10px] text-slate-500 mt-1 block">Reduced density matrix verified</span>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
            <span className="text-xs text-slate-400">Global System Purity</span>
            <p className="text-lg font-bold text-emerald-400 mt-0.5">1.0000</p>
            <span className="text-[10px] text-slate-500">Pure quantum state |ψ⟩</span>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
            <span className="text-xs text-slate-400">Concurrence C(|ψ⟩)</span>
            <p className="text-lg font-bold text-purple-400 mt-0.5">
              {entanglementResult.concurrence.toFixed(4)}
            </p>
            <span className="text-[10px] text-slate-500">Wootters entanglement monotone</span>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
            <span className="text-xs text-slate-400">Subsystem Entropy S(ρ_A)</span>
            <p className="text-lg font-bold text-amber-400 mt-0.5">
              {entanglementResult.subsystem_entropies?.[0]?.reduced_entropy || 0} bits
            </p>
            <span className="text-[10px] text-slate-500">Von Neumann partial trace entropy</span>
          </div>
        </div>
      )}

      {/* Reduced Single-Qubit Bloch Spheres */}
      {entanglementResult && (
        <div className="flex flex-col rounded-2xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h4 className="font-display text-sm font-bold text-slate-100 flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-purple-400" />
                Subsystem Reduced States & Bloch Spheres via Partial Trace Tr_B(|ψ⟩⟨ψ|)
              </h4>
              <p className="text-xs text-slate-400 mt-0.5">
                Notice that for entangled states, the reduced subsystem vector has length &lt; 1 and collapses to the center of the sphere (Maximally Mixed)!
              </p>
            </div>
            <span className="font-mono text-xs text-slate-500">
              {entanglementResult.subsystem_entropies?.length} Subsystems Traced
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
            {entanglementResult.state_analysis?.reduced_states?.map((rq: any, idx: number) => {
              const subEnt = entanglementResult.subsystem_entropies?.find((s: any) => s.qubit === rq.qubit_index);
              return (
                <div key={rq.qubit_index} className="flex flex-col gap-2">
                  <BlochSphereView
                    qubitIndex={rq.qubit_index}
                    blochVector={rq.bloch_vector}
                    purity={rq.purity}
                    classification={rq.state_classification}
                    size={130}
                  />
                  <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800/80 font-mono text-[11px] text-slate-400 space-y-1">
                    <div className="flex justify-between">
                      <span>Entropy S(ρ_{rq.qubit_index}):</span>
                      <strong className={subEnt?.reduced_entropy > 0 ? "text-amber-400" : "text-slate-200"}>
                        {subEnt?.reduced_entropy || 0} bits
                      </strong>
                    </div>
                    <div className="flex justify-between">
                      <span>Reduced Purity:</span>
                      <strong className={rq.purity < 0.95 ? "text-purple-400" : "text-emerald-400"}>
                        {rq.purity.toFixed(4)}
                      </strong>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Scientific Analysis Callout */}
      {entanglementResult && (
        <div className="p-5 rounded-2xl border border-slate-800 bg-slate-950 font-mono text-xs text-slate-300 leading-relaxed">
          <h5 className="font-bold text-slate-100 font-display text-sm mb-2 flex items-center gap-2">
            <Info className="h-4 w-4 text-purple-400" /> Mathematical Entanglement Proof
          </h5>
          <p>{entanglementResult.scientific_takeaway}</p>
        </div>
      )}
    </div>
  );
}

