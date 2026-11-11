import React, { useState, useEffect } from "react";
import {
  Play,
  RotateCcw,
  Sparkles,
  Activity,
  Layers,
  AlertCircle,
  FileText,
  Target,
  CheckCircle2,
  Cpu,
} from "lucide-react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import {
  runVQEExactBenchmark,
  fetchBenchmarkHamiltonians,
  type VQEBenchmarkResponse,
  type BenchmarkHamiltonian,
} from "../../../lib/api";

interface VQEBenchmarkSectionProps {
  onViewReport?: (experimentId: string) => void;
}

export const VQEBenchmarkSection: React.FC<VQEBenchmarkSectionProps> = ({
  onViewReport,
}) => {
  const [hamiltonians, setHamiltonians] = useState<BenchmarkHamiltonian[]>([]);
  const [selectedHam, setSelectedHam] = useState<string>("two_qubit_ising");
  const [ansatzType, setAnsatzType] = useState<string>("RealAmplitudes");
  const [reps, setReps] = useState<number>(1);
  const [optimizer, setOptimizer] = useState<string>("COBYLA");
  const [maxiter, setMaxiter] = useState<number>(50);

  const [isRunning, setIsRunning] = useState<boolean>(false);
  const [vqeResult, setVqeResult] = useState<VQEBenchmarkResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    fetchBenchmarkHamiltonians()
      .then(setHamiltonians)
      .catch(() => {});
  }, []);

  const handleExecute = async () => {
    setIsRunning(true);
    setErrorMsg(null);
    try {
      const res = await runVQEExactBenchmark({
        hamiltonian_id: selectedHam,
        ansatz_type: ansatzType,
        reps: reps,
        optimizer_name: optimizer,
        maxiter: maxiter,
        seed: 42,
      });
      setVqeResult(res);
    } catch (err: any) {
      console.error("VQE benchmark error:", err);
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to execute VQE benchmark.");
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* ── Configuration Card ────────────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-emerald-600" />
              VQE vs Classical Exact Numerical Diagonalization Laboratory
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Empirically evaluate the Variational Quantum Eigensolver against full LAPACK exact numerical diagonalization (scipy.linalg.eigh).
            </p>
          </div>
          <button
            onClick={handleExecute}
            disabled={isRunning}
            className="flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs shadow-xs transition-all disabled:opacity-50 self-start sm:self-auto cursor-pointer"
          >
            {isRunning ? (
              <>
                <RotateCcw className="h-4 w-4 animate-spin" />
                Executing VQE & Diagonalization...
              </>
            ) : (
              <>
                <Play className="h-4 w-4 fill-current" />
                Run VQE Benchmark
              </>
            )}
          </button>
        </div>

        {errorMsg && (
          <div className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-800">
            <AlertCircle className="h-4 w-4 shrink-0 text-rose-600" />
            <span>{errorMsg}</span>
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 text-xs">
          <div>
            <label className="block font-semibold text-slate-700 mb-1.5">Hamiltonian Model</label>
            <select
              value={selectedHam}
              onChange={(e) => setSelectedHam(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-slate-800 font-medium focus:outline-emerald-500"
            >
              <option value="single_qubit">Single-Qubit (Z + 0.5 X)</option>
              <option value="two_qubit_ising">Two-Qubit Ising Interaction</option>
              <option value="tfim_3qubit">3-Qubit Transverse-Field Ising (TFIM)</option>
              <option value="h2_molecular_2q">H2 Molecule (2-Qubit Parity)</option>
            </select>
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1.5">Variational Ansatz</label>
            <select
              value={ansatzType}
              onChange={(e) => setAnsatzType(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-slate-800 font-medium focus:outline-emerald-500"
            >
              <option value="RealAmplitudes">RealAmplitudes [Ry + CX]</option>
              <option value="EfficientSU2">EfficientSU2 [Ry + Rz + CX]</option>
            </select>
          </div>

          <div>
            <div className="flex justify-between font-semibold text-slate-700 mb-1.5">
              <span>Ansatz Repetitions</span>
              <span className="font-mono text-emerald-600">reps = {reps}</span>
            </div>
            <input
              type="range"
              min={1}
              max={3}
              value={reps}
              onChange={(e) => setReps(Number(e.target.value))}
              className="w-full accent-emerald-600 cursor-pointer"
            />
          </div>

          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="block font-semibold text-slate-700 mb-1.5">Optimizer</label>
              <select
                value={optimizer}
                onChange={(e) => setOptimizer(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-2 py-2 text-slate-800 font-medium focus:outline-emerald-500"
              >
                <option value="COBYLA">COBYLA</option>
                <option value="SLSQP">SLSQP</option>
              </select>
            </div>
            <div>
              <label className="block font-semibold text-slate-700 mb-1.5">Max Iterations</label>
              <input
                type="number"
                min={10}
                max={100}
                value={maxiter}
                onChange={(e) => setMaxiter(Number(e.target.value))}
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-2 py-2 text-slate-800 font-medium font-mono"
              />
            </div>
          </div>
        </div>
      </div>

      {/* ── Results View ──────────────────────────────────────────────────── */}
      {vqeResult && (
        <div className="space-y-6">
          {/* Key Metric Comparison Cards */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="rounded-2xl border border-blue-200 bg-blue-50/50 p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-blue-800 flex items-center gap-1">
                <Target className="h-3.5 w-3.5" /> Exact Ground Energy (E0)
              </span>
              <div className="text-xl font-black text-blue-950 mt-1 font-mono">
                {vqeResult.exact_classical_ground_truth.ground_energy.toFixed(6)}
              </div>
              <div className="text-[11px] text-blue-800 mt-0.5">
                Method: Full Exact Matrix Diagonalization
              </div>
            </div>

            <div className="rounded-2xl border border-emerald-200 bg-emerald-50/50 p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-800 flex items-center gap-1">
                <Sparkles className="h-3.5 w-3.5" /> VQE Minimized Energy
              </span>
              <div className="text-xl font-black text-emerald-950 mt-1 font-mono">
                {vqeResult.vqe_results.final_energy.toFixed(6)}
              </div>
              <div className="text-[11px] text-emerald-800 mt-0.5">
                Ansatz: {vqeResult.vqe_results.ansatz_type} (reps={vqeResult.vqe_results.reps})
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Absolute Error (ΔE)
              </span>
              <div className="text-xl font-black text-slate-900 mt-1 font-mono">
                {vqeResult.vqe_results.absolute_energy_error.toFixed(6)}
              </div>
              <div className="text-[11px] text-slate-500 mt-0.5">
                Relative Error: {vqeResult.vqe_results.relative_energy_error_pct.toFixed(3)}%
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Quantum State Fidelity
              </span>
              <div className="text-xl font-black text-purple-700 mt-1 font-mono">
                {(vqeResult.vqe_results.state_fidelity * 100).toFixed(3)}%
              </div>
              <div className="text-[11px] text-slate-500 mt-0.5 font-mono">
                {"|<ψ_vqe|ψ_exact>|² overlap"}
              </div>
            </div>
          </div>

          {/* Telemetry and Spectrum Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* VQE Convergence Trajectory */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <div className="flex items-center justify-between mb-2">
                <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                  VQE Energy Convergence Trajectory
                </h4>
                <span className="text-[10px] font-mono text-slate-500">
                  {vqeResult.vqe_results.evaluations_count} evaluations
                </span>
              </div>
              <p className="text-[11px] text-slate-500 mb-4">
                Optimization step history converging toward the theoretical ground state.
              </p>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={vqeResult.convergence_trajectory} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis dataKey="iteration" tick={{ fontSize: 11, fill: "#64748b" }} />
                    <YAxis tick={{ fontSize: 11, fill: "#64748b" }} />
                    <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8 }} />
                    <Line type="monotone" dataKey="energy" name="Energy" stroke="#10b981" dot={false} strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Hamiltonian Spectrum and Circuit Metrics */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-4">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                Circuit Architecture & Spectrum Properties
              </h4>

              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-100">
                  <div className="text-[10px] text-slate-500 uppercase font-semibold">Qubits</div>
                  <div className="text-lg font-bold text-slate-900 font-mono mt-0.5">
                    {vqeResult.hamiltonian.num_qubits}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-100">
                  <div className="text-[10px] text-slate-500 uppercase font-semibold">Circuit Depth</div>
                  <div className="text-lg font-bold text-slate-900 font-mono mt-0.5">
                    {vqeResult.vqe_results.circuit_depth}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-100">
                  <div className="text-[10px] text-slate-500 uppercase font-semibold">2-Qubit Gates</div>
                  <div className="text-lg font-bold text-slate-900 font-mono mt-0.5">
                    {vqeResult.vqe_results.two_qubit_gates}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-100">
                  <div className="text-[10px] text-slate-500 uppercase font-semibold">Parameters (θ)</div>
                  <div className="text-lg font-bold text-slate-900 font-mono mt-0.5">
                    {vqeResult.vqe_results.num_parameters}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-100">
                  <div className="text-[10px] text-slate-500 uppercase font-semibold">Elapsed Time</div>
                  <div className="text-lg font-bold text-slate-900 font-mono mt-0.5">
                    {vqeResult.elapsed_ms.toFixed(1)} ms
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-100">
                  <div className="text-[10px] text-slate-500 uppercase font-semibold">Converged</div>
                  <div className="text-lg font-bold text-emerald-600 font-mono mt-0.5">
                    {vqeResult.vqe_results.converged ? "True" : "False"}
                  </div>
                </div>
              </div>

              {/* Pauli Decomposition Terms */}
              <div className="pt-2 border-t border-slate-100">
                <span className="text-[11px] font-bold text-slate-700 block mb-1.5">
                  Hamiltonian Pauli Decomposition:
                </span>
                <div className="flex flex-wrap gap-1.5 font-mono text-[10px]">
                  {vqeResult.hamiltonian.pauli_terms.map((t, idx) => (
                    <span key={idx} className="bg-slate-100 px-2 py-0.5 rounded border border-slate-200 text-slate-800">
                      {t.weight >= 0 ? `+${t.weight}` : t.weight} · {t.pauli}
                    </span>
                  ))}
                </div>
              </div>

              {/* Exact Eigenvalues Preview */}
              <div className="pt-2 border-t border-slate-100">
                <span className="text-[11px] font-bold text-slate-700 block mb-1.5">
                  Exact Energy Eigenvalues (λ):
                </span>
                <div className="flex flex-wrap gap-1.5 font-mono text-[10px]">
                  {vqeResult.hamiltonian.all_eigenvalues.map((ev, idx) => (
                    <span
                      key={idx}
                      className={`px-2 py-0.5 rounded border ${
                        idx === 0
                          ? "bg-emerald-100 text-emerald-900 border-emerald-300 font-bold"
                          : "bg-slate-50 text-slate-600 border-slate-200"
                      }`}
                    >
                      λ_{idx} = {ev.toFixed(4)}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
