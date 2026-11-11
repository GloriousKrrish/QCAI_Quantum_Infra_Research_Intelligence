import React, { useState, useEffect } from "react";
import {
  Layers,
  Sparkles,
  Play,
  RotateCcw,
  Activity,
  CheckCircle2,
  Info,
  ArrowRight,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import {
  fetchResearchGateCatalog,
  applyResearchGate,
  type ResearchGateSpec,
} from "../../../lib/api";
import BlochSphereView from "./BlochSphereView";

export default function GateLaboratorySection() {
  const [gates, setGates] = useState<ResearchGateSpec[]>([]);
  const [selectedGateId, setSelectedGateId] = useState<string>("H");
  const [initialBasis, setInitialBasis] = useState<string>("|0⟩");
  const [paramValue, setParamValue] = useState<number>(1.5708);

  const [loading, setLoading] = useState<boolean>(false);
  const [experimentResult, setExperimentResult] = useState<any>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Load gate catalog
  useEffect(() => {
    fetchResearchGateCatalog()
      .then((data) => setGates(data))
      .catch((err) => console.error("Failed to load gate catalog:", err));
  }, []);

  const handleApplyGate = async () => {
    try {
      setLoading(true);
      setErrorMsg(null);
      const res = await applyResearchGate({
        gate_id: selectedGateId,
        initial_basis: initialBasis,
        param: paramValue,
      });
      setExperimentResult(res);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to apply quantum gate");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleApplyGate();
  }, [selectedGateId, initialBasis]);

  const activeGate = gates.find((g) => g.id === selectedGateId) || gates[0];

  return (
    <div className="flex flex-col gap-6">
      {/* Top Banner: Gate Selection & Interactive Controls */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-sm backdrop-blur-md">
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-bold text-slate-400">Select Gate:</span>
            <select
              value={selectedGateId}
              onChange={(e) => setSelectedGateId(e.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-mono font-bold text-slate-100"
            >
              <optgroup label="Single-Qubit Standard">
                <option value="H">H (Hadamard Superposition)</option>
                <option value="X">X (Pauli-X Bit-Flip)</option>
                <option value="Y">Y (Pauli-Y)</option>
                <option value="Z">Z (Pauli-Z Phase-Flip)</option>
                <option value="S">S (Phase π/2 = √Z)</option>
                <option value="SDG">S† (S-Dagger)</option>
                <option value="T">T (π/8 Gate = √S)</option>
                <option value="TDG">T† (T-Dagger)</option>
                <option value="I">I (Identity)</option>
              </optgroup>
              <optgroup label="Continuous Rotations">
                <option value="RX">Rx(θ) Rotation</option>
                <option value="RY">Ry(θ) Rotation</option>
                <option value="RZ">Rz(φ) Rotation</option>
                <option value="P">P(λ) Phase Shift</option>
                <option value="U">U(θ, φ, λ) Universal Unitary</option>
              </optgroup>
              <optgroup label="Multi-Qubit Entangling">
                <option value="CX">CX / CNOT (Controlled-X)</option>
                <option value="CZ">CZ (Controlled-Z)</option>
                <option value="SWAP">SWAP</option>
                <option value="CP">CP(λ) Controlled Phase</option>
                <option value="CCX">CCX / Toffoli</option>
              </optgroup>
            </select>
          </div>

          <div className="flex items-center gap-2">
            <span className="font-mono text-xs text-slate-400">Initial State |ψ_in⟩:</span>
            <select
              value={initialBasis}
              onChange={(e) => setInitialBasis(e.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-mono font-bold text-blue-400"
            >
              <option value="|0⟩">|0⟩ (Ground State)</option>
              <option value="|1⟩">|1⟩ (Excited State)</option>
              <option value="|+⟩">|+⟩ = (|0⟩+|1⟩)/√2</option>
              <option value="|-⟩">|-⟩ = (|0⟩-|1⟩)/√2</option>
              <option value="|i⟩">|i⟩ = (|0⟩+i|1⟩)/√2</option>
              <option value="|-i⟩">|-i⟩ = (|0⟩-i|1⟩)/√2</option>
            </select>
          </div>

          {activeGate?.is_parameterized && (
            <div className="flex items-center gap-2 font-mono text-xs">
              <span className="text-slate-400">Angle:</span>
              <input
                type="range"
                min="0"
                max={Math.PI * 2}
                step="0.05"
                value={paramValue}
                onChange={(e) => setParamValue(parseFloat(e.target.value))}
                className="w-24"
              />
              <span className="text-amber-400 font-bold">{paramValue.toFixed(2)} rad</span>
            </div>
          )}
        </div>

        <button
          onClick={handleApplyGate}
          disabled={loading}
          className="flex items-center gap-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 font-display text-xs font-bold transition-all shadow-md cursor-pointer disabled:opacity-50"
        >
          <Play className="h-3.5 w-3.5 fill-current" />
          {loading ? "Simulating..." : "Apply Gate & Compare"}
        </button>
      </div>

      {errorMsg && (
        <div className="p-4 rounded-xl border border-rose-800/40 bg-rose-950/20 text-xs font-mono text-rose-300">
          {errorMsg}
        </div>
      )}

      {/* Main Grid: Mathematical Definition & Matrix | State Evolution Before & After */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left: Mathematical Formulation & Unitary Matrix */}
        <div className="flex flex-col gap-4 rounded-2xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs font-mono">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <div>
              <h3 className="font-display text-base font-bold text-slate-100">
                {activeGate?.name} ({activeGate?.symbol})
              </h3>
              <p className="text-xs text-slate-400 mt-0.5">
                {activeGate?.category === "single_qubit" ? "1-Qubit Unitary Operator" : `${activeGate?.num_qubits}-Qubit Multi-Register Operator`}
              </p>
            </div>
            <span className="px-2.5 py-1 rounded bg-blue-500/10 border border-blue-500/30 text-blue-400 text-xs font-bold">
              U ∈ SU({Math.pow(2, activeGate?.num_qubits || 1)})
            </span>
          </div>

          <div>
            <span className="text-xs text-slate-500">Mathematical Definition & Action:</span>
            <p className="text-xs text-slate-300 mt-1 leading-relaxed bg-slate-950 p-3 rounded-lg border border-slate-800/80">
              {activeGate?.description}
            </p>
          </div>

          <div>
            <span className="text-xs text-slate-500">Basis State Transformation:</span>
            <p className="text-xs font-bold text-emerald-400 mt-1 bg-slate-950 p-2.5 rounded-lg border border-slate-800/80">
              {activeGate?.effect}
            </p>
          </div>

          <div>
            <span className="text-xs text-slate-500">Unitary Matrix Representation:</span>
            <div className="mt-1 p-3 rounded-xl bg-slate-950 border border-slate-800/80 overflow-x-auto">
              <table className="text-center text-xs">
                <tbody>
                  {activeGate?.matrix?.map((row, rIdx) => (
                    <tr key={rIdx}>
                      {row.map((val, cIdx) => (
                        <td
                          key={cIdx}
                          className="px-3 py-2 border border-slate-800 font-bold text-slate-200"
                        >
                          {val.real !== 0 && val.imag !== 0
                            ? `${val.real > 0 ? "" : "-"}${Math.abs(val.real).toFixed(2)} ${val.imag > 0 ? "+" : "-"} ${Math.abs(val.imag).toFixed(2)}i`
                            : val.real !== 0
                            ? val.real.toFixed(2)
                            : val.imag !== 0
                            ? `${val.imag.toFixed(2)}i`
                            : "0"}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        {/* Right: State Before & After Execution (Bloch Spheres & Amplitudes) */}
        <div className="flex flex-col gap-4 rounded-2xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
          <h4 className="font-display text-sm font-bold text-slate-100 flex items-center gap-2">
            <Activity className="h-4 w-4 text-emerald-400" />
            Before vs. After Quantum State Comparison
          </h4>

          {experimentResult ? (
            <div className="space-y-4">
              {/* Dual Bloch Spheres */}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <span className="font-mono text-xs text-slate-400 mb-1.5 block text-center">
                    Initial State: <strong className="text-blue-400">{initialBasis}</strong>
                  </span>
                  {experimentResult.before_state?.reduced_states?.[0] && (
                    <BlochSphereView
                      blochVector={experimentResult.before_state.reduced_states[0].bloch_vector}
                      purity={experimentResult.before_state.reduced_states[0].purity}
                      classification={experimentResult.before_state.reduced_states[0].state_classification}
                      size={120}
                    />
                  )}
                </div>

                <div>
                  <span className="font-mono text-xs text-slate-400 mb-1.5 block text-center">
                    Transformed State: <strong className="text-emerald-400">{selectedGateId}{initialBasis}</strong>
                  </span>
                  {experimentResult.after_state?.reduced_states?.[0] && (
                    <BlochSphereView
                      blochVector={experimentResult.after_state.reduced_states[0].bloch_vector}
                      purity={experimentResult.after_state.reduced_states[0].purity}
                      classification={experimentResult.after_state.reduced_states[0].state_classification}
                      size={120}
                    />
                  )}
                </div>
              </div>

              {/* Measurement Probabilities Histogram After Gate */}
              <div className="mt-2 p-3 rounded-xl border border-slate-800 bg-slate-950 font-mono text-xs">
                <span className="text-slate-400 text-[11px] block mb-2">
                  Projective Measurement Probabilities After Gate (1,024 Shots):
                </span>
                <div className="space-y-2">
                  {experimentResult.measurement_results?.distribution?.map((d: any) => (
                    <div key={d.bitstring} className="flex items-center justify-between">
                      <span className="font-bold text-slate-200">|{d.bitstring}⟩</span>
                      <div className="w-36 h-2 rounded-full bg-slate-800 overflow-hidden mx-2">
                        <div
                          className="h-full bg-emerald-500 rounded-full"
                          style={{ width: `${d.percentage}%` }}
                        />
                      </div>
                      <span className="text-emerald-400 font-semibold">{d.percentage}%</span>
                      <span className="text-slate-500 text-[10px]">({d.counts} shots)</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="py-12 text-center text-xs font-mono text-slate-400">
              Click 'Apply Gate & Compare' to simulate transition.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

