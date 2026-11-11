import React, { useState } from "react";
import {
  Calculator,
  Activity,
  Layers,
  HelpCircle,
  Copy,
  Check,
  TrendingDown,
  Info,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import type { HamiltonianExplorerSchema } from "../../../lib/api";

interface HamiltonianExplorerProps {
  hamiltonianData: HamiltonianExplorerSchema;
}

export default function HamiltonianExplorer({ hamiltonianData }: HamiltonianExplorerProps) {
  const [copiedPauli, setCopiedPauli] = useState<boolean>(false);
  const n = hamiltonianData.num_variables;
  const varNames = hamiltonianData.variable_names || [];
  const quboMap = hamiltonianData.qubo_matrix || {};
  const isingLinear = hamiltonianData.ising_linear_terms || {};
  const isingQuad = hamiltonianData.ising_quadratic_terms || {};

  const handleCopyPauli = () => {
    navigator.clipboard.writeText(hamiltonianData.pauli_string);
    setCopiedPauli(true);
    setTimeout(() => setCopiedPauli(false), 2000);
  };

  return (
    <div className="flex flex-col gap-6">
      {/* Top Hamiltonian Diagnostics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
          <span className="text-xs text-slate-400">System Variables</span>
          <p className="text-lg font-bold text-slate-100 mt-0.5">{n} Binary Spins</p>
          <span className="text-[10px] text-slate-500">2^{n} = {2 ** n} state Hilbert space</span>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
          <span className="text-xs text-slate-400">QAOA Expected Energy ⟨H⟩</span>
          <p className="text-lg font-bold text-blue-400 mt-0.5">
            {hamiltonianData.expected_energy.toFixed(4)}
          </p>
          <span className="text-[10px] text-slate-500">Ansatz expectation value</span>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
          <span className="text-xs text-slate-400">Exact Ground State Energy</span>
          <p className="text-lg font-bold text-emerald-400 mt-0.5">
            {hamiltonianData.ground_state_energy_exact !== null && hamiltonianData.ground_state_energy_exact !== undefined
              ? hamiltonianData.ground_state_energy_exact.toFixed(4)
              : "N/A"}
          </p>
          <span className="text-[10px] text-slate-500">Global minimum eigenvalue</span>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
          <span className="text-xs text-slate-400">Optimality Gap (Δ)</span>
          <p className="text-lg font-bold text-purple-400 mt-0.5">
            {hamiltonianData.optimality_gap !== null && hamiltonianData.optimality_gap !== undefined
              ? `${(hamiltonianData.optimality_gap * 100).toFixed(2)}%`
              : "N/A"}
          </p>
          <span className="text-[10px] text-slate-500">Relative approximation ratio gap</span>
        </div>
      </div>

      {/* Pauli Operator String Banner */}
      <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
        <div className="flex items-center justify-between mb-2">
          <h4 className="font-display text-sm font-bold text-slate-100 flex items-center gap-2">
            <Calculator className="h-4 w-4 text-purple-400" />
            Ising Spin Hamiltonian Pauli Operator String H_C
          </h4>
          <button
            onClick={handleCopyPauli}
            className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1 text-xs text-slate-300 hover:bg-slate-700 transition-colors"
          >
            {copiedPauli ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
            {copiedPauli ? "Copied" : "Copy Pauli String"}
          </button>
        </div>
        <p className="text-xs text-slate-400 mb-3">
          H_C = ∑ h_i Z_i + ∑ J_ij Z_i Z_j + C_0 I, where Z_i is the Pauli-Z operator on qubit i.
        </p>
        <div className="overflow-x-auto rounded-lg border border-slate-800 bg-slate-950 p-4 font-mono text-xs text-purple-300 select-all leading-relaxed">
          {hamiltonianData.pauli_string}
        </div>
      </div>

      {/* 2-Column: QUBO Matrix Heatmap & Ising Coefficients */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* QUBO Matrix Heatmap */}
        <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
          <h4 className="font-display text-sm font-bold text-slate-100 mb-2 flex items-center gap-2">
            <Layers className="h-4 w-4 text-blue-400" />
            QUBO Matrix Q_ij (min x^T Q x)
          </h4>
          <p className="text-xs text-slate-400 mb-3">
            Diagonal entries Q_ii encode linear objective weights & self-penalties; off-diagonals Q_ij encode pairwise interactions.
          </p>
          <div className="overflow-x-auto rounded-lg border border-slate-800 bg-slate-950 p-3">
            <div
              className="grid gap-1 min-w-max"
              style={{ gridTemplateColumns: `repeat(${n}, minmax(44px, 1fr))` }}
            >
              {Array.from({ length: n }).map((_, rIdx) =>
                Array.from({ length: n }).map((_, cIdx) => {
                  const key = `${rIdx},${cIdx}`;
                  const val = quboMap[key] || 0.0;
                  const isDiag = rIdx === cIdx;
                  return (
                    <div
                      key={key}
                      title={`Q[${varNames[rIdx] || rIdx}, ${varNames[cIdx] || cIdx}] = ${val.toFixed(2)}`}
                      className={cn(
                        "h-10 flex items-center justify-center rounded font-mono text-[10px] border select-none transition-all cursor-pointer",
                        isDiag
                          ? "border-blue-500/40 bg-blue-950/40 text-blue-300 font-bold"
                          : val !== 0
                          ? "border-purple-500/30 bg-purple-950/30 text-purple-300"
                          : "border-slate-800/80 text-slate-600 bg-slate-950"
                      )}
                    >
                      {val !== 0 ? val.toFixed(1) : "·"}
                    </div>
                  );
                })
              )}
            </div>
          </div>
        </div>

        {/* Ising Linear & Quadratic Terms Table */}
        <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
          <h4 className="font-display text-sm font-bold text-slate-100 mb-2 flex items-center gap-2">
            <Activity className="h-4 w-4 text-emerald-400" />
            Ising Spin Parameters (h_i, J_ij, C_0)
          </h4>
          <p className="text-xs text-slate-400 mb-3">
            Offset C_0 = <strong className="text-slate-200">{hamiltonianData.ising_offset.toFixed(4)}</strong>
          </p>
          <div className="overflow-y-auto max-h-64 rounded-lg border border-slate-800 bg-slate-950">
            <table className="w-full text-left font-mono text-xs">
              <thead className="sticky top-0 bg-slate-900 border-b border-slate-800 text-[11px] text-slate-400">
                <tr>
                  <th className="p-2.5">Term Type</th>
                  <th className="p-2.5">Interaction / Qubits</th>
                  <th className="p-2.5 text-right">Coefficient (h_i or J_ij)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {Object.entries(isingLinear).map(([q, h]) => (
                  <tr key={`linear-${q}`} className="hover:bg-slate-900/40">
                    <td className="p-2.5 text-blue-400 font-bold">Linear Field Z_{q}</td>
                    <td className="p-2.5 text-slate-300">{varNames[Number(q)] || `q_${q}`}</td>
                    <td className="p-2.5 text-right text-emerald-400 font-semibold">{h.toFixed(4)}</td>
                  </tr>
                ))}
                {Object.entries(isingQuad).map(([edge, J]) => (
                  <tr key={`quad-${edge}`} className="hover:bg-slate-900/40">
                    <td className="p-2.5 text-purple-400 font-bold">Coupling ZZ ({edge})</td>
                    <td className="p-2.5 text-slate-300">
                      q_{edge.split(",")[0]} ↔ q_{edge.split(",")[1]}
                    </td>
                    <td className="p-2.5 text-right text-emerald-400 font-semibold">{J.toFixed(4)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
