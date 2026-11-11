import React, { useState, useEffect } from "react";
import {
  Sparkles,
  Layers,
  Play,
  RotateCcw,
  CheckCircle2,
  AlertCircle,
  Sliders,
  Scale,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import {
  prepareResearchState,
  type QuantumStateSchema,
  type DeconstructedCircuitSchema,
} from "../../../lib/api";
import BlochSphereView from "./BlochSphereView";

export default function StatePreparationSection() {
  const [prepType, setPrepType] = useState<string>("bell_state");
  const [bellType, setBellType] = useState<string>("phi_plus");
  const [blochTheta, setBlochTheta] = useState<number>(1.5708);
  const [blochPhi, setBlochPhi] = useState<number>(0.0);
  const [ghzQubits, setGhzQubits] = useState<number>(3);
  const [basisBitstring, setBasisBitstring] = useState<string>("010");
  const [customAmps, setCustomAmps] = useState<string>("0.7071, 0, 0, 0.7071");

  const [loading, setLoading] = useState<boolean>(false);
  const [prepResult, setPrepResult] = useState<{
    description: string;
    circuit: DeconstructedCircuitSchema;
    state_analysis: QuantumStateSchema;
  } | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handlePrepare = async () => {
    try {
      setLoading(true);
      setErrorMsg(null);

      const params: Record<string, any> = {};
      if (prepType === "computational_basis") {
        params.bitstring = basisBitstring;
      } else if (prepType === "bloch_sphere") {
        params.theta = blochTheta;
        params.phi = blochPhi;
      } else if (prepType === "bell_state") {
        params.bell_type = bellType;
      } else if (prepType === "ghz_state") {
        params.num_qubits = ghzQubits;
      } else if (prepType === "custom_amplitudes") {
        const parsed = customAmps
          .split(",")
          .map((s) => parseFloat(s.trim()))
          .filter((v) => !isNaN(v));
        params.amplitudes = parsed;
      }

      const res = await prepareResearchState({
        prep_type: prepType,
        params,
      });
      setPrepResult(res);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to prepare quantum state");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handlePrepare();
  }, [prepType, bellType, ghzQubits]);

  return (
    <div className="flex flex-col gap-6">
      {/* Top Controls: Mode Selection */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-sm backdrop-blur-md">
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-bold text-slate-400">Preparation Mode:</span>
            <select
              value={prepType}
              onChange={(e) => setPrepType(e.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-mono font-bold text-slate-100"
            >
              <option value="bell_state">Bell State (2 Qubits)</option>
              <option value="ghz_state">GHZ Maximally Entangled (N Qubits)</option>
              <option value="w_state">W-State (3 Qubits, Robust Entanglement)</option>
              <option value="bloch_sphere">Arbitrary Bloch State (1 Qubit)</option>
              <option value="computational_basis">Computational Basis (|x⟩)</option>
              <option value="custom_amplitudes">Custom Normalized Statevector</option>
            </select>
          </div>

          {prepType === "bell_state" && (
            <div className="flex items-center gap-2">
              <span className="font-mono text-xs text-slate-400">Bell Variant:</span>
              <select
                value={bellType}
                onChange={(e) => setBellType(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1 text-xs font-mono text-emerald-400 font-bold"
              >
                <option value="phi_plus">|Φ⁺⟩ = (|00⟩ + |11⟩) / √2</option>
                <option value="phi_minus">|Φ⁻⟩ = (|00⟩ - |11⟩) / √2</option>
                <option value="psi_plus">|Ψ⁺⟩ = (|01⟩ + |10⟩) / √2</option>
                <option value="psi_minus">|Ψ⁻⟩ = (|01⟩ - |10⟩) / √2 (Singlet)</option>
              </select>
            </div>
          )}

          {prepType === "ghz_state" && (
            <div className="flex items-center gap-2">
              <span className="font-mono text-xs text-slate-400">Qubits:</span>
              <select
                value={ghzQubits}
                onChange={(e) => setGhzQubits(parseInt(e.target.value, 10))}
                className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1 text-xs font-mono text-slate-200"
              >
                {[3, 4, 5, 6].map((n) => (
                  <option key={n} value={n}>
                    {n} Qubits
                  </option>
                ))}
              </select>
            </div>
          )}

          {prepType === "bloch_sphere" && (
            <div className="flex items-center gap-4 font-mono text-xs">
              <div className="flex items-center gap-1.5">
                <span className="text-slate-400">θ:</span>
                <input
                  type="range"
                  min="0"
                  max={Math.PI}
                  step="0.05"
                  value={blochTheta}
                  onChange={(e) => setBlochTheta(parseFloat(e.target.value))}
                  className="w-20"
                />
                <span className="text-blue-400 font-bold">{blochTheta.toFixed(2)}</span>
              </div>
              <div className="flex items-center gap-1.5">
                <span className="text-slate-400">φ:</span>
                <input
                  type="range"
                  min="0"
                  max={Math.PI * 2}
                  step="0.05"
                  value={blochPhi}
                  onChange={(e) => setBlochPhi(parseFloat(e.target.value))}
                  className="w-20"
                />
                <span className="text-purple-400 font-bold">{blochPhi.toFixed(2)}</span>
              </div>
            </div>
          )}

          {prepType === "computational_basis" && (
            <div className="flex items-center gap-2">
              <span className="font-mono text-xs text-slate-400">Bitstring:</span>
              <input
                type="text"
                value={basisBitstring}
                onChange={(e) => setBasisBitstring(e.target.value)}
                placeholder="e.g. 101"
                className="w-24 rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1 text-xs font-mono font-bold text-slate-100"
              />
            </div>
          )}

          {prepType === "custom_amplitudes" && (
            <div className="flex items-center gap-2">
              <span className="font-mono text-xs text-slate-400">Amplitudes (comma-sep):</span>
              <input
                type="text"
                value={customAmps}
                onChange={(e) => setCustomAmps(e.target.value)}
                placeholder="0.7071, 0, 0, 0.7071"
                className="w-48 rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1 text-xs font-mono text-slate-100"
              />
            </div>
          )}
        </div>

        <button
          onClick={handlePrepare}
          disabled={loading}
          className="flex items-center gap-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 font-display text-xs font-bold transition-all shadow-md cursor-pointer disabled:opacity-50"
        >
          <Play className="h-3.5 w-3.5 fill-current" />
          {loading ? "Preparing State..." : "Prepare & Synthesize"}
        </button>
      </div>

      {errorMsg && (
        <div className="p-4 rounded-xl border border-rose-800/40 bg-rose-950/20 text-xs font-mono text-rose-300">
          {errorMsg}
        </div>
      )}

      {/* State Synthesis Description Banner */}
      {prepResult && (
        <div className="flex items-center justify-between gap-4 p-4 rounded-xl border border-emerald-500/30 bg-emerald-950/20 text-xs font-mono">
          <div className="flex items-center gap-3">
            <Sparkles className="h-5 w-5 text-emerald-400 shrink-0" />
            <div>
              <span className="font-bold text-slate-200 font-display text-sm">
                Quantum State Synthesized Successfully
              </span>
              <p className="text-slate-400 text-[11px] mt-0.5">{prepResult.description}</p>
            </div>
          </div>
          <div className="flex items-center gap-4 text-slate-400 text-[11px]">
            <span>
              Hilbert Dimension: <strong className="text-blue-400">{prepResult.state_analysis.total_dimension}</strong>
            </span>
            <span>
              Normalization: <strong className="text-emerald-400">∑ |c_i|² = 1.0000</strong>
            </span>
          </div>
        </div>
      )}

      {/* Grid: Reduced Bloch Spheres & Amplitudes Table */}
      {prepResult && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Reduced Single-Qubit Bloch Spheres */}
          <div className="flex flex-col gap-4 rounded-2xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
            <h4 className="font-display text-sm font-bold text-slate-100 flex items-center justify-between">
              <span>Reduced Single-Qubit States</span>
              <span className="text-xs font-mono text-slate-500">
                {prepResult.state_analysis.reduced_states?.length} Qubits
              </span>
            </h4>
            <div className="space-y-3 overflow-y-auto max-h-[460px] pr-1">
              {prepResult.state_analysis.reduced_states?.map((rq) => (
                <BlochSphereView
                  key={rq.qubit_index}
                  qubitIndex={rq.qubit_index}
                  blochVector={rq.bloch_vector}
                  purity={rq.purity}
                  classification={rq.state_classification}
                  size={110}
                />
              ))}
            </div>
          </div>

          {/* Full Superposition Amplitudes Table */}
          <div className="lg:col-span-2 flex flex-col rounded-2xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
            <h4 className="font-display text-sm font-bold text-slate-100 mb-3 flex items-center justify-between">
              <span>Basis Statevector Superposition Amplitudes</span>
              <span className="text-xs font-mono text-slate-500">
                Entropy S = {prepResult.state_analysis.von_neumann_entropy}
              </span>
            </h4>

            <div className="overflow-y-auto max-h-[460px] rounded-xl border border-slate-800 bg-slate-950">
              <table className="w-full text-left font-mono text-xs">
                <thead className="sticky top-0 bg-slate-900 border-b border-slate-800 text-[11px] text-slate-400">
                  <tr>
                    <th className="p-3">Basis Ket |x⟩</th>
                    <th className="p-3">Real (Re)</th>
                    <th className="p-3">Imag (Im)</th>
                    <th className="p-3">Magnitude |α|</th>
                    <th className="p-3">Probability |α|²</th>
                    <th className="p-3">Phase (rad / °)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {prepResult.state_analysis.amplitudes?.map((amp) => (
                    <tr
                      key={amp.index}
                      className={cn(
                        "hover:bg-slate-900/50 transition-colors",
                        amp.probability > 0.001 ? "bg-blue-950/20 text-slate-100" : "text-slate-500"
                      )}
                    >
                      <td className="p-3 font-bold text-blue-400">{amp.ket}</td>
                      <td className="p-3">{amp.real.toFixed(4)}</td>
                      <td className="p-3">{amp.imag.toFixed(4)}</td>
                      <td className="p-3 font-semibold text-slate-200">{amp.magnitude.toFixed(4)}</td>
                      <td className="p-3">
                        <div className="flex items-center gap-2">
                          <span className="font-bold text-emerald-400 min-w-[50px]">
                            {(amp.probability * 100).toFixed(2)}%
                          </span>
                          <div className="w-16 h-1.5 rounded-full bg-slate-800 overflow-hidden">
                            <div
                              className="h-full bg-emerald-500 rounded-full"
                              style={{ width: `${amp.probability * 100}%` }}
                            />
                          </div>
                        </div>
                      </td>
                      <td className="p-3 text-slate-400">
                        {amp.phase_rad.toFixed(2)} rad ({amp.phase_deg}°)
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

