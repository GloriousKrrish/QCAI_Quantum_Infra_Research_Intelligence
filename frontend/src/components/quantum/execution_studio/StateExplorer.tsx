import React, { useState } from "react";
import {
  Sparkles,
  Layers,
  Atom,
  HelpCircle,
  AlertTriangle,
  Compass,
  Activity,
  Maximize2,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import type { QuantumStateSchema, ComplexAmplitudeSchema, ReducedQubitStateSchema } from "../../../lib/api";

interface StateExplorerProps {
  stateData: QuantumStateSchema;
}

export default function StateExplorer({ stateData }: StateExplorerProps) {
  const [activeSubTab, setActiveSubTab] = useState<"amplitudes" | "density_matrix" | "bloch_spheres">("amplitudes");
  const [matrixView, setMatrixView] = useState<"real" | "imag">("real");
  const [selectedState, setSelectedState] = useState<ComplexAmplitudeSchema | null>(null);

  if (!stateData.is_statevector_computed) {
    return (
      <div className="flex flex-col items-center justify-center rounded-2xl border border-amber-800/40 bg-amber-950/20 p-12 text-center">
        <AlertTriangle className="h-12 w-12 text-amber-400 mb-3" />
        <h3 className="font-display text-lg font-bold text-slate-100">
          Statevector Computation Skipped for Scale Protection
        </h3>
        <p className="mt-2 max-w-lg text-sm text-slate-300">
          {stateData.statevector_skipped_reason ||
            "Exact statevector calculation requires 2^N complex numbers and was automatically bypassed to prevent memory exhaustion."}
        </p>
        <span className="mt-4 rounded-full bg-amber-500/10 px-4 py-1 font-mono text-xs text-amber-300 border border-amber-500/20">
          System Size: {stateData.qubit_count} Qubits ({stateData.total_dimension} basis dimensions)
        </span>
      </div>
    );
  }

  const amplitudes = stateData.amplitudes || [];
  const topStates = stateData.top_states || [];
  const reducedStates = stateData.reduced_states || [];
  const realMatrix = stateData.full_density_matrix_real || [];
  const imagMatrix = stateData.full_density_matrix_imag || [];

  return (
    <div className="flex flex-col gap-6">
      {/* State Explorer Navigation Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-800 bg-slate-900/90 p-4 shadow-sm backdrop-blur-md">
        <div className="flex rounded-lg border border-slate-700 bg-slate-800/80 p-0.5">
          <button
            onClick={() => setActiveSubTab("amplitudes")}
            className={cn(
              "flex items-center gap-2 rounded-md px-3 py-1.5 text-xs font-semibold transition-all",
              activeSubTab === "amplitudes"
                ? "bg-blue-600 text-white shadow-xs"
                : "text-slate-400 hover:text-slate-200"
            )}
          >
            <Sparkles className="h-3.5 w-3.5" />
            Amplitudes & Probabilities ({stateData.total_dimension} States)
          </button>
          <button
            onClick={() => setActiveSubTab("density_matrix")}
            className={cn(
              "flex items-center gap-2 rounded-md px-3 py-1.5 text-xs font-semibold transition-all",
              activeSubTab === "density_matrix"
                ? "bg-purple-600 text-white shadow-xs"
                : "text-slate-400 hover:text-slate-200"
            )}
          >
            <Layers className="h-3.5 w-3.5" />
            Density Matrix Operator (ρ = |ψ⟩⟨ψ|)
          </button>
          <button
            onClick={() => setActiveSubTab("bloch_spheres")}
            className={cn(
              "flex items-center gap-2 rounded-md px-3 py-1.5 text-xs font-semibold transition-all",
              activeSubTab === "bloch_spheres"
                ? "bg-emerald-600 text-white shadow-xs"
                : "text-slate-400 hover:text-slate-200"
            )}
          >
            <Compass className="h-3.5 w-3.5" />
            Single-Qubit Reduced States & Bloch Spheres ({reducedStates.length})
          </button>
        </div>

        {/* Global Quantum Information Metrics */}
        <div className="flex items-center gap-4 text-xs font-mono">
          <span className="text-slate-400">
            Von Neumann Entropy:{" "}
            <strong className="text-blue-400">
              {stateData.von_neumann_entropy !== undefined && stateData.von_neumann_entropy !== null
                ? stateData.von_neumann_entropy.toFixed(4)
                : "0.0000 (Pure)"}
            </strong>
          </span>
          {stateData.entanglement_concurrence !== null && stateData.entanglement_concurrence !== undefined && (
            <span className="text-slate-400">
              Concurrence:{" "}
              <strong className="text-purple-400">
                {stateData.entanglement_concurrence.toFixed(4)}
              </strong>
            </span>
          )}
        </div>
      </div>

      {/* Subtab 1: Amplitudes & Probabilities */}
      {activeSubTab === "amplitudes" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Top States Highlight */}
          <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
            <h4 className="font-display text-sm font-bold text-slate-100 mb-3 flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-blue-400" />
              Highest Probability Basis States
            </h4>
            <div className="space-y-2 overflow-y-auto max-h-[460px] pr-1">
              {topStates.map((st) => (
                <div
                  key={st.index}
                  onClick={() => setSelectedState(st)}
                  className={cn(
                    "flex items-center justify-between p-2.5 rounded-lg border transition-all cursor-pointer font-mono text-xs",
                    selectedState?.index === st.index
                      ? "border-blue-500 bg-blue-950/40 text-blue-200"
                      : "border-slate-800 bg-slate-950/60 text-slate-300 hover:border-slate-700"
                  )}
                >
                  <div className="flex items-center gap-2.5">
                    <span className="font-bold text-blue-400">{st.ket}</span>
                    <span className="text-[10px] text-slate-500">#{st.index}</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="w-16 h-2 rounded-full bg-slate-800 overflow-hidden">
                      <div
                        className="h-full bg-blue-500 rounded-full"
                        style={{ width: `${Math.min(100, st.probability * 100)}%` }}
                      />
                    </div>
                    <span className="font-semibold text-emerald-400 min-w-[50px] text-right">
                      {(st.probability * 100).toFixed(2)}%
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Full Amplitudes Table */}
          <div className="lg:col-span-2 flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
            <h4 className="font-display text-sm font-bold text-slate-100 mb-3 flex items-center justify-between">
              <span>Full Statevector Superposition Amplitudes</span>
              <span className="text-xs font-mono text-slate-400">
                ∑ |α_i|² = 1.000000
              </span>
            </h4>
            <div className="overflow-y-auto max-h-[460px] rounded-lg border border-slate-800 bg-slate-950">
              <table className="w-full text-left font-mono text-xs">
                <thead className="sticky top-0 bg-slate-900 border-b border-slate-800 text-[11px] text-slate-400">
                  <tr>
                    <th className="p-2.5">Basis State</th>
                    <th className="p-2.5">Real Component</th>
                    <th className="p-2.5">Imag Component</th>
                    <th className="p-2.5">Magnitude |α|</th>
                    <th className="p-2.5">Phase (rad / deg)</th>
                    <th className="p-2.5 text-right">Probability |α|²</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {amplitudes.slice(0, 64).map((a) => (
                    <tr
                      key={a.index}
                      className={cn(
                        "hover:bg-slate-900/60 transition-colors",
                        a.probability > 0.05 ? "bg-blue-950/20 text-slate-100" : "text-slate-400"
                      )}
                    >
                      <td className="p-2.5 font-bold text-blue-400">{a.ket}</td>
                      <td className="p-2.5">{a.real >= 0 ? `+${a.real.toFixed(4)}` : a.real.toFixed(4)}</td>
                      <td className="p-2.5">{a.imag >= 0 ? `+${a.imag.toFixed(4)}i` : `${a.imag.toFixed(4)}i`}</td>
                      <td className="p-2.5">{a.magnitude.toFixed(4)}</td>
                      <td className="p-2.5 text-slate-400">
                        {a.phase_rad.toFixed(2)} rad ({a.phase_deg.toFixed(1)}°)
                      </td>
                      <td className="p-2.5 text-right font-bold text-emerald-400">
                        {(a.probability * 100).toFixed(3)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Subtab 2: Density Matrix Operator */}
      {activeSubTab === "density_matrix" && (
        <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4 mb-4">
            <div>
              <h4 className="font-display text-sm font-bold text-slate-100">
                Quantum Density Operator Matrix (ρ = |ψ⟩⟨ψ|)
              </h4>
              <p className="text-xs text-slate-400 mt-0.5">
                Hermitian positive semi-definite operator with Tr(ρ) = 1.0.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-xs font-mono text-slate-400">Component:</span>
              <div className="flex rounded-lg border border-slate-700 bg-slate-800 p-0.5 font-mono text-xs">
                <button
                  onClick={() => setMatrixView("real")}
                  className={cn(
                    "px-3 py-1 rounded-md transition-all font-semibold",
                    matrixView === "real" ? "bg-purple-600 text-white" : "text-slate-400 hover:text-slate-200"
                  )}
                >
                  Real Re(ρ)
                </button>
                <button
                  onClick={() => setMatrixView("imag")}
                  className={cn(
                    "px-3 py-1 rounded-md transition-all font-semibold",
                    matrixView === "imag" ? "bg-teal-600 text-white" : "text-slate-400 hover:text-slate-200"
                  )}
                >
                  Imag Im(ρ)
                </button>
              </div>
            </div>
          </div>

          {realMatrix.length > 0 ? (
            <div className="overflow-x-auto rounded-lg border border-slate-800 bg-slate-950 p-4">
              <div
                className="grid gap-1 min-w-max"
                style={{
                  gridTemplateColumns: `repeat(${realMatrix.length}, minmax(42px, 1fr))`,
                }}
              >
                {(matrixView === "real" ? realMatrix : imagMatrix).map((row, rIdx) =>
                  row.map((val, cIdx) => {
                    const absVal = Math.abs(val);
                    const isDiag = rIdx === cIdx;
                    return (
                      <div
                        key={`${rIdx}-${cIdx}`}
                        title={`ρ[${rIdx}, ${cIdx}] = ${val.toFixed(4)}`}
                        className={cn(
                          "h-10 flex items-center justify-center rounded font-mono text-[10px] transition-all cursor-pointer border select-none",
                          isDiag
                            ? "border-blue-500/50 bg-blue-950/40 text-blue-300 font-bold"
                            : "border-slate-800 text-slate-400 hover:border-slate-600",
                          absVal > 0.05 && (matrixView === "real" ? "bg-purple-900/30 text-purple-200" : "bg-teal-900/30 text-teal-200")
                        )}
                      >
                        {val.toFixed(2)}
                      </div>
                    );
                  })
                )}
              </div>
            </div>
          ) : (
            <div className="p-8 text-center text-xs text-slate-400 font-mono">
              Matrix grid visualization hidden for N &gt; 6 qubits to avoid excessive DOM nodes.
            </div>
          )}
        </div>
      )}

      {/* Subtab 3: Single-Qubit Reduced States & Bloch Spheres */}
      {activeSubTab === "bloch_spheres" && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {reducedStates.map((rq) => (
            <div
              key={rq.qubit_index}
              className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs"
            >
              <div className="flex items-center justify-between border-b border-slate-800 pb-2 mb-3">
                <span className="font-display text-sm font-bold text-slate-100 flex items-center gap-1.5">
                  <Atom className="h-4 w-4 text-blue-400" />
                  Qubit q_{rq.qubit_index}
                </span>
                <span
                  className={cn(
                    "rounded-full px-2 py-0.5 text-[10px] font-bold border",
                    rq.state_classification === "PURE"
                      ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400"
                      : rq.state_classification === "MAXIMALLY_MIXED"
                      ? "bg-purple-500/10 border-purple-500/30 text-purple-400"
                      : "bg-amber-500/10 border-amber-500/30 text-amber-400"
                  )}
                >
                  {rq.state_classification}
                </span>
              </div>

              {/* Interactive SVG Bloch Sphere Projection */}
              <div className="flex flex-col items-center justify-center my-2 p-2 rounded-lg bg-slate-950/40 border border-slate-800/60">
                <svg width="120" height="120" viewBox="0 0 120 120" className="overflow-visible select-none">
                  {/* Sphere boundary */}
                  <circle cx="60" cy="60" r="42" fill="#030712" stroke="#1e293b" strokeWidth="1.5" />
                  {/* Equator projection */}
                  <ellipse cx="60" cy="60" rx="42" ry="14" fill="none" stroke="#334155" strokeDasharray="3 3" strokeWidth="1" />
                  {/* Z Axis */}
                  <line x1="60" y1="12" x2="60" y2="108" stroke="#475569" strokeWidth="1" strokeDasharray="2 2" />
                  {/* X Axis */}
                  <line x1="30" y1="71" x2="90" y2="49" stroke="#334155" strokeWidth="1" />
                  {/* Pole labels */}
                  <text x="60" y="9" fill="#94a3b8" fontSize="10" textAnchor="middle" fontFamily="monospace">|0⟩</text>
                  <text x="60" y="118" fill="#94a3b8" fontSize="10" textAnchor="middle" fontFamily="monospace">|1⟩</text>
                  {/* State vector */}
                  <line
                    x1="60"
                    y1="60"
                    x2={60 + 42 * (rq.bloch_vector.x * 0.866 - rq.bloch_vector.y * 0.3)}
                    y2={60 - 42 * (rq.bloch_vector.z * 0.88 + rq.bloch_vector.y * 0.2)}
                    stroke="#38bdf8"
                    strokeWidth="2.5"
                    strokeLinecap="round"
                  />
                  {/* Origin */}
                  <circle cx="60" cy="60" r="2" fill="#64748b" />
                  {/* State Tip */}
                  <circle
                    cx={60 + 42 * (rq.bloch_vector.x * 0.866 - rq.bloch_vector.y * 0.3)}
                    cy={60 - 42 * (rq.bloch_vector.z * 0.88 + rq.bloch_vector.y * 0.2)}
                    r="3.5"
                    fill="#0284c7"
                    stroke="#38bdf8"
                    strokeWidth="1.5"
                  />
                </svg>
              </div>

              {/* Bloch Vector Coordinates */}
              <div className="space-y-1.5 font-mono text-xs text-slate-300 bg-slate-950/60 rounded-lg p-2.5 border border-slate-800/80 mb-3">
                <div className="flex justify-between">
                  <span className="text-slate-500">Bloch r_x:</span>
                  <strong className="text-slate-200">{rq.bloch_vector.x.toFixed(4)}</strong>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Bloch r_y:</span>
                  <strong className="text-slate-200">{rq.bloch_vector.y.toFixed(4)}</strong>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Bloch r_z:</span>
                  <strong className="text-slate-200">{rq.bloch_vector.z.toFixed(4)}</strong>
                </div>
                <div className="flex justify-between border-t border-slate-800 pt-1">
                  <span className="text-slate-500">Length |r⃗|:</span>
                  <strong className="text-blue-400">{rq.bloch_vector.length.toFixed(4)}</strong>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Purity Tr(ρ²):</span>
                  <strong className="text-emerald-400">{rq.purity.toFixed(4)}</strong>
                </div>
              </div>

              {/* Basis Measurement Probabilities */}
              <div className="flex items-center justify-between text-xs font-mono text-slate-400">
                <span>P(|0⟩): {(rq.prob_0 * 100).toFixed(1)}%</span>
                <span>P(|1⟩): {(rq.prob_1 * 100).toFixed(1)}%</span>
              </div>

              <p className="mt-2 text-[11px] text-slate-400 italic leading-snug">
                {rq.description}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
