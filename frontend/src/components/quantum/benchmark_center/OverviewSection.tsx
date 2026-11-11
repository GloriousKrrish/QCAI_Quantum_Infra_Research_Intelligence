import React, { useState, useEffect } from "react";
import {
  BarChart3,
  Cpu,
  Layers,
  Sparkles,
  Zap,
  Activity,
  CheckCircle2,
  ShieldCheck,
  Play,
  RotateCcw,
  BookOpen,
  ArrowRight,
  Database,
  Sliders,
} from "lucide-react";
import {
  fetchBenchmarkHealth,
  fetchBenchmarkProblemTypes,
  fetchBenchmarkExperiments,
  type BenchmarkProblemType,
  type BenchmarkExperimentRecord,
} from "../../../lib/api";

interface OverviewSectionProps {
  onSelectSection: (sectionId: string) => void;
  onLaunchQuickBenchmark: (problemType: string) => void;
}

export const OverviewSection: React.FC<OverviewSectionProps> = ({
  onSelectSection,
  onLaunchQuickBenchmark,
}) => {
  const [healthData, setHealthData] = useState<any>(null);
  const [problemTypes, setProblemTypes] = useState<BenchmarkProblemType[]>([]);
  const [recentExperiments, setRecentExperiments] = useState<BenchmarkExperimentRecord[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    let mounted = true;
    async function initOverview() {
      try {
        const [h, probs, exps] = await Promise.all([
          fetchBenchmarkHealth().catch(() => null),
          fetchBenchmarkProblemTypes().catch(() => []),
          fetchBenchmarkExperiments(5).catch(() => []),
        ]);
        if (mounted) {
          setHealthData(h);
          setProblemTypes(probs);
          setRecentExperiments(exps);
          setLoading(false);
        }
      } catch (err) {
        console.error("Overview load error:", err);
        if (mounted) setLoading(false);
      }
    }
    initOverview();
    return () => {
      mounted = false;
    };
  }, []);

  return (
    <div className="space-y-6">
      {/* ── Scientific Disclosure Banner ────────────────────────────────────────── */}
      <div className="rounded-2xl border border-blue-200 bg-blue-50/70 p-5 shadow-xs">
        <div className="flex items-start gap-3.5">
          <ShieldCheck className="h-6 w-6 text-blue-700 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <h3 className="text-sm font-bold text-blue-900 uppercase tracking-wide">
              Scientific Integrity & Local Classical Emulation Disclosure
            </h3>
            <p className="text-xs text-blue-800 leading-relaxed">
              All quantum circuits, QAOA and VQE optimizations, and statevector evaluations in this
              Benchmark Center are executed via <b>Qiskit Aer 0.18.2 (AVX2-accelerated C++)</b> on
              your local CPU. QUANTUM ESTATE X explicitly does not claim physical quantum hardware
              advantage or physical QPU execution. All comparisons use identical upper-triangular
              QUBO formulations and unbiased statistical testing.
            </p>
            <div className="flex flex-wrap gap-2 pt-1 font-mono text-[11px] text-blue-900 font-semibold">
              <span className="bg-white/80 px-2 py-0.5 rounded border border-blue-200">
                Qiskit {healthData?.runtime?.qiskit || "2.6.2"}
              </span>
              <span className="bg-white/80 px-2 py-0.5 rounded border border-blue-200">
                Aer {healthData?.runtime?.qiskit_aer || "0.18.2"}
              </span>
              <span className="bg-white/80 px-2 py-0.5 rounded border border-blue-200">
                SciPy {healthData?.runtime?.scipy || "1.18.1"}
              </span>
              <span className="bg-white/80 px-2 py-0.5 rounded border border-blue-200">
                NumPy {healthData?.runtime?.numpy || "2.3.5"}
              </span>
              <span className="bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded border border-emerald-300">
                Deterministic SHA-256 Ledger Active
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* ── Key Performance & Capability Telemetry Cards ─────────────────────── */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between text-slate-500 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Benchmark Modules</span>
            <Layers className="h-4 w-4 text-blue-600" />
          </div>
          <div className="text-2xl font-black text-slate-900">8 Labs</div>
          <p className="text-[11px] text-slate-500 mt-1">
            Optimization, VQE, QML, Scaling, Noise, Stats & Registry
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between text-slate-500 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Problem Categories</span>
            <Database className="h-4 w-4 text-purple-600" />
          </div>
          <div className="text-2xl font-black text-slate-900">{problemTypes.length || 6} Problems</div>
          <p className="text-[11px] text-slate-500 mt-1">
            Max-Cut, Portfolio, Facility, Knapsack, Logistics, Energy
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between text-slate-500 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Classical Baselines</span>
            <Cpu className="h-4 w-4 text-emerald-600" />
          </div>
          <div className="text-2xl font-black text-slate-900">4 Solvers</div>
          <p className="text-[11px] text-slate-500 mt-1">
            Exact Brute Force, HiGHS MILP, Simulated Annealing, Greedy
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between text-slate-500 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Persistent Runs</span>
            <Activity className="h-4 w-4 text-amber-600" />
          </div>
          <div className="text-2xl font-black text-slate-900">{recentExperiments.length} Saved</div>
          <p className="text-[11px] text-slate-500 mt-1">
            Disk-backed SHA-256 fingerprint ledger
          </p>
        </div>
      </div>

      {/* ── Interactive Quick-Launch Panel ──────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h3 className="text-base font-bold text-slate-900">
              Quick Launch Standard Benchmarks
            </h3>
            <p className="text-xs text-slate-500">
              Execute standardized multi-solver comparative evaluations on validated problem instances.
            </p>
          </div>
          <button
            onClick={() => onSelectSection("comparison")}
            className="inline-flex items-center gap-1.5 text-xs font-bold text-blue-600 hover:text-blue-700 self-start sm:self-auto"
          >
            Open Full Comparison Lab <ArrowRight className="h-3.5 w-3.5" />
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {problemTypes.map((pt) => (
            <div
              key={pt.type}
              className="rounded-xl border border-slate-200/80 bg-slate-50/50 p-4 hover:border-blue-300 hover:bg-blue-50/30 transition-all flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between mb-1.5">
                  <span className="text-xs font-bold text-slate-900">{pt.name}</span>
                  <span className="font-mono text-[10px] bg-slate-200 px-1.5 py-0.5 rounded text-slate-700">
                    {pt.default_variables} vars
                  </span>
                </div>
                <p className="text-[11px] text-slate-600 line-clamp-2 leading-relaxed mb-3">
                  {pt.description}
                </p>
              </div>
              <button
                onClick={() => onLaunchQuickBenchmark(pt.type)}
                className="w-full flex items-center justify-center gap-1.5 py-1.5 px-3 rounded-lg bg-white border border-slate-200 hover:border-blue-400 hover:bg-blue-600 hover:text-white text-xs font-bold text-slate-700 transition-all shadow-2xs"
              >
                <Play className="h-3 w-3 fill-current" />
                Run Benchmark
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* ── Laboratory Deep-Dive Directory ──────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
        <h3 className="text-base font-bold text-slate-900">
          Quantum Benchmark Research Laboratories
        </h3>
        <p className="text-xs text-slate-500">
          Navigate to dedicated scientific testing modules for algorithmic, scaling, and noise profiling.
        </p>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <div
            onClick={() => onSelectSection("comparison")}
            className="cursor-pointer group rounded-xl border border-slate-200 p-4 hover:border-blue-400 hover:shadow-xs transition-all"
          >
            <div className="flex items-center gap-2 mb-2">
              <span className="p-2 rounded-lg bg-blue-100 text-blue-700 group-hover:bg-blue-600 group-hover:text-white transition-colors">
                <BarChart3 className="h-4 w-4" />
              </span>
              <span className="text-xs font-bold text-slate-900">Algorithm Comparison</span>
            </div>
            <p className="text-[11px] text-slate-500 leading-relaxed">
              Simultaneous head-to-head evaluation of QAOA, VQE, Exact Brute Force, HiGHS MILP, and Annealing.
            </p>
          </div>

          <div
            onClick={() => onSelectSection("qaoa_optimization")}
            className="cursor-pointer group rounded-xl border border-slate-200 p-4 hover:border-blue-400 hover:shadow-xs transition-all"
          >
            <div className="flex items-center gap-2 mb-2">
              <span className="p-2 rounded-lg bg-purple-100 text-purple-700 group-hover:bg-purple-600 group-hover:text-white transition-colors">
                <Sliders className="h-4 w-4" />
              </span>
              <span className="text-xs font-bold text-slate-900">QAOA Depth Study</span>
            </div>
            <p className="text-[11px] text-slate-500 leading-relaxed">
              Explore parameter landscapes, approximation ratio $\alpha$ versus depth $p \in [1, 4]$, and convergence trajectories.
            </p>
          </div>

          <div
            onClick={() => onSelectSection("vqe_benchmark")}
            className="cursor-pointer group rounded-xl border border-slate-200 p-4 hover:border-blue-400 hover:shadow-xs transition-all"
          >
            <div className="flex items-center gap-2 mb-2">
              <span className="p-2 rounded-lg bg-emerald-100 text-emerald-700 group-hover:bg-emerald-600 group-hover:text-white transition-colors">
                <Sparkles className="h-4 w-4" />
              </span>
              <span className="text-xs font-bold text-slate-900">VQE vs Exact Eigensolvers</span>
            </div>
            <p className="text-[11px] text-slate-500 leading-relaxed">
              Compare VQE against exact numerical matrix diagonalization (scipy.linalg.eigh) with fidelity $|\langle\psi|v_0\rangle|^2$.
            </p>
          </div>

          <div
            onClick={() => onSelectSection("qml_benchmark")}
            className="cursor-pointer group rounded-xl border border-slate-200 p-4 hover:border-blue-400 hover:shadow-xs transition-all"
          >
            <div className="flex items-center gap-2 mb-2">
              <span className="p-2 rounded-lg bg-pink-100 text-pink-700 group-hover:bg-pink-600 group-hover:text-white transition-colors">
                <Activity className="h-4 w-4" />
              </span>
              <span className="text-xs font-bold text-slate-900">Quantum ML Benchmarks</span>
            </div>
            <p className="text-[11px] text-slate-500 leading-relaxed">
              VQC, QSVM, and QNN vs Classical Logistic Regression, SVM, and Random Forest with strict zero data leakage.
            </p>
          </div>

          <div
            onClick={() => onSelectSection("circuit_scaling")}
            className="cursor-pointer group rounded-xl border border-slate-200 p-4 hover:border-blue-400 hover:shadow-xs transition-all"
          >
            <div className="flex items-center gap-2 mb-2">
              <span className="p-2 rounded-lg bg-amber-100 text-amber-700 group-hover:bg-amber-600 group-hover:text-white transition-colors">
                <Layers className="h-4 w-4" />
              </span>
              <span className="text-xs font-bold text-slate-900">Circuit Scaling Lab</span>
            </div>
            <p className="text-[11px] text-slate-500 leading-relaxed">
              {"Profile qubit count n, depth p, two-qubit gates, and statevector memory limits (2^n × 16 B)."}
            </p>
          </div>

          <div
            onClick={() => onSelectSection("noise_benchmark")}
            className="cursor-pointer group rounded-xl border border-slate-200 p-4 hover:border-blue-400 hover:shadow-xs transition-all"
          >
            <div className="flex items-center gap-2 mb-2">
              <span className="p-2 rounded-lg bg-rose-100 text-rose-700 group-hover:bg-rose-600 group-hover:text-white transition-colors">
                <Zap className="h-4 w-4" />
              </span>
              <span className="text-xs font-bold text-slate-900">Noise Benchmark Lab</span>
            </div>
            <p className="text-[11px] text-slate-500 leading-relaxed">
              Quantify performance degradation under depolarizing, bit-flip, and readout noise using Total Variation Distance (TVD).
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
