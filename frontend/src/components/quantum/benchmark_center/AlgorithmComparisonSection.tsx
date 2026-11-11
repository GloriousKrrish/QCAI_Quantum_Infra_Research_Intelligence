import React, { useState, useEffect } from "react";
import {
  Play,
  RotateCcw,
  BarChart3,
  Cpu,
  Layers,
  Sparkles,
  ShieldCheck,
  CheckCircle2,
  AlertCircle,
  FileText,
  Clock,
  Target,
  Database,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
  Legend,
} from "recharts";
import {
  runAlgorithmComparison,
  fetchBenchmarkProblemTypes,
  type AlgorithmComparisonResponse,
  type BenchmarkProblemType,
  type SolverResult,
} from "../../../lib/api";

interface AlgorithmComparisonSectionProps {
  initialProblemType?: string;
  onViewReport?: (experimentId: string) => void;
}

export const AlgorithmComparisonSection: React.FC<AlgorithmComparisonSectionProps> = ({
  initialProblemType = "max_cut",
  onViewReport,
}) => {
  const [problemTypes, setProblemTypes] = useState<BenchmarkProblemType[]>([]);
  const [selectedProblem, setSelectedProblem] = useState<string>(initialProblemType);
  const [nVariables, setNVariables] = useState<number>(6);
  const [qaoaDepth, setQaoaDepth] = useState<number>(1);
  const [shots, setShots] = useState<number>(2048);
  const [optimizer, setOptimizer] = useState<string>("COBYLA");
  const [maxiter, setMaxiter] = useState<number>(40);
  const [seed, setSeed] = useState<number>(42);

  const [isRunning, setIsRunning] = useState<boolean>(false);
  const [comparisonResult, setComparisonResult] = useState<AlgorithmComparisonResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    fetchBenchmarkProblemTypes()
      .then(setProblemTypes)
      .catch(() => {});
  }, []);

  const handleExecute = async () => {
    setIsRunning(true);
    setErrorMsg(null);
    try {
      const res = await runAlgorithmComparison({
        problem_type: selectedProblem,
        n_variables: nVariables,
        qaoa_depth: qaoaDepth,
        shots: shots,
        seed: seed,
        optimizer_name: optimizer,
        maxiter: maxiter,
      });
      setComparisonResult(res);
    } catch (err: any) {
      console.error("Comparison execution error:", err);
      setErrorMsg(err.response?.data?.detail || err.message || "Benchmark execution failed.");
    } finally {
      setIsRunning(false);
    }
  };

  // Prepare chart data
  const chartData = (comparisonResult?.results || []).map((r) => ({
    name: r.solver_name.replace(" (p=1, COBYLA)", "").replace(" (RealAmplitudes, COBYLA)", ""),
    energy: r.energy ?? 0,
    runtime: r.runtime_ms ?? 0,
    approxRatio: r.approximation_ratio ? Math.round(r.approximation_ratio * 100) : 0,
    category: r.category,
    color: r.category.includes("Quantum") ? "#7c3aed" : "#2563eb",
  }));

  return (
    <div className="space-y-6">
      {/* ── Control Configuration Card ────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <BarChart3 className="h-5 w-5 text-blue-600" />
              Multi-Solver Algorithm Comparison Laboratory
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Benchmark QAOA and VQE against Exact Brute Force, SciPy HiGHS MILP, Simulated Annealing, and Greedy search on identical QUBO formulations.
            </p>
          </div>
          <button
            onClick={handleExecute}
            disabled={isRunning}
            className="flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow-xs transition-all disabled:opacity-50 self-start sm:self-auto cursor-pointer"
          >
            {isRunning ? (
              <>
                <RotateCcw className="h-4 w-4 animate-spin" />
                Executing Solvers...
              </>
            ) : (
              <>
                <Play className="h-4 w-4 fill-current" />
                Run Multi-Solver Benchmark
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
          {/* Problem Selector */}
          <div>
            <label className="block font-semibold text-slate-700 mb-1.5">
              Optimization Problem Instance
            </label>
            <select
              value={selectedProblem}
              onChange={(e) => setSelectedProblem(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-slate-800 font-medium focus:outline-blue-500"
            >
              <option value="max_cut">Max-Cut Graph Partitioning</option>
              <option value="portfolio">Pune Real Estate Land Portfolio</option>
              <option value="facility_location">Urban Facility Location (P-Median)</option>
              <option value="knapsack">0/1 Knapsack Infrastructure</option>
              <option value="logistics">Logistics Dispatch Allocation</option>
              <option value="energy">Microgrid Energy Dispatch</option>
            </select>
          </div>

          {/* Decision Variables Count */}
          <div>
            <div className="flex justify-between font-semibold text-slate-700 mb-1.5">
              <span>Decision Variables (n)</span>
              <span className="font-mono text-blue-600">{nVariables} Qubits</span>
            </div>
            <input
              type="range"
              min={3}
              max={12}
              value={nVariables}
              onChange={(e) => setNVariables(Number(e.target.value))}
              className="w-full accent-blue-600 cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-slate-400 mt-1 font-mono">
              <span>3</span>
              <span>6</span>
              <span>9</span>
              <span>12</span>
            </div>
          </div>

          {/* QAOA Depth p */}
          <div>
            <div className="flex justify-between font-semibold text-slate-700 mb-1.5">
              <span>QAOA Depth (p)</span>
              <span className="font-mono text-purple-600">p = {qaoaDepth}</span>
            </div>
            <input
              type="range"
              min={1}
              max={4}
              value={qaoaDepth}
              onChange={(e) => setQaoaDepth(Number(e.target.value))}
              className="w-full accent-purple-600 cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-slate-400 mt-1 font-mono">
              <span>p=1</span>
              <span>p=2</span>
              <span>p=3</span>
              <span>p=4</span>
            </div>
          </div>

          {/* Optimizer & Shots */}
          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="block font-semibold text-slate-700 mb-1.5">Optimizer</label>
              <select
                value={optimizer}
                onChange={(e) => setOptimizer(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-2 py-2 text-slate-800 font-medium focus:outline-blue-500"
              >
                <option value="COBYLA">COBYLA</option>
                <option value="SLSQP">SLSQP</option>
                <option value="Nelder-Mead">Nelder-Mead</option>
              </select>
            </div>
            <div>
              <label className="block font-semibold text-slate-700 mb-1.5">Shots</label>
              <select
                value={shots}
                onChange={(e) => setShots(Number(e.target.value))}
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-2 py-2 text-slate-800 font-medium focus:outline-blue-500 font-mono"
              >
                <option value={1024}>1024</option>
                <option value={2048}>2048</option>
                <option value={4096}>4096</option>
              </select>
            </div>
          </div>
        </div>
      </div>

      {/* ── Benchmark Results View ─────────────────────────────────────────── */}
      {comparisonResult && (
        <div className="space-y-6">
          {/* Ground Truth & Highlight KPI Header */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="rounded-2xl border border-emerald-200 bg-emerald-50/50 p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-800 flex items-center gap-1">
                <Target className="h-3.5 w-3.5" /> Reference Ground Truth
              </span>
              <div className="text-xl font-black text-emerald-950 mt-1 font-mono">
                {comparisonResult.ground_truth_reference.ground_energy ?? "N/A"}
              </div>
              <div className="text-[11px] text-emerald-800 mt-0.5">
                Solver: {comparisonResult.ground_truth_reference.solver}
              </div>
              <div className="text-[10px] font-mono text-emerald-700 mt-0.5">
                Opt Bitstring: {comparisonResult.ground_truth_reference.ground_bitstring || "N/A"}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Best Performing Solver
              </span>
              <div className="text-base font-bold text-slate-900 mt-1 truncate">
                {comparisonResult.best_solver}
              </div>
              <div className="text-[11px] text-slate-500 mt-0.5">
                Lowest objective energy achieved
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Fastest Execution
              </span>
              <div className="text-base font-bold text-slate-900 mt-1 truncate">
                {comparisonResult.fastest_solver}
              </div>
              <div className="text-[11px] text-slate-500 mt-0.5">
                Minimal CPU computation time
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs flex flex-col justify-between">
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                  Total Benchmark Runtime
                </span>
                <div className="text-xl font-black text-slate-900 mt-1 font-mono">
                  {comparisonResult.total_benchmark_time_ms} ms
                </div>
              </div>
              {comparisonResult.reproducibility_hash && (
                <div className="text-[10px] font-mono text-slate-400 truncate">
                  SHA: {comparisonResult.reproducibility_hash.substring(0, 16)}...
                </div>
              )}
            </div>
          </div>

          {/* Solver Comparison Results Table */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <h4 className="text-sm font-bold text-slate-900">
                Direct Comparative Evaluation Matrix
              </h4>
              {onViewReport && comparisonResult.benchmark_id && (
                <button
                  onClick={() => onViewReport(comparisonResult.benchmark_id)}
                  className="inline-flex items-center gap-1.5 text-xs font-bold text-blue-600 hover:text-blue-700"
                >
                  <FileText className="h-3.5 w-3.5" /> View Scientific Markdown Report
                </button>
              )}
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-[11px] font-bold text-slate-600">
                    <th className="py-2.5 px-3">Solver</th>
                    <th className="py-2.5 px-2">Category</th>
                    <th className="py-2.5 px-2 font-mono">Bitstring</th>
                    <th className="py-2.5 px-2 text-right">Energy</th>
                    <th className="py-2.5 px-2 text-right">Opt Gap</th>
                    <th className="py-2.5 px-2 text-right">Approx (α)</th>
                    <th className="py-2.5 px-2 text-right">Time (ms)</th>
                    <th className="py-2.5 px-2 text-center">Feasible</th>
                    <th className="py-2.5 px-2 text-right">Qubits</th>
                    <th className="py-2.5 px-2 text-right">Depth</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {comparisonResult.results.map((sol, idx) => (
                    <tr
                      key={idx}
                      className={
                        sol.solver_name === comparisonResult.best_solver
                          ? "bg-blue-50/40 font-semibold"
                          : "hover:bg-slate-50/50"
                      }
                    >
                      <td className="py-2.5 px-3 font-medium text-slate-900">
                        {sol.solver_name}
                      </td>
                      <td className="py-2.5 px-2 text-slate-500">
                        <span
                          className={`px-1.5 py-0.5 rounded text-[10px] font-bold ${
                            sol.category.includes("Quantum")
                              ? "bg-purple-100 text-purple-800"
                              : "bg-blue-100 text-blue-800"
                          }`}
                        >
                          {sol.category.includes("Quantum") ? "Quantum (Aer)" : "Classical"}
                        </span>
                      </td>
                      <td className="py-2.5 px-2 font-mono text-[11px] text-slate-700">
                        {sol.optimal_bitstring || "—"}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono font-bold text-slate-900">
                        {sol.energy !== undefined ? sol.energy.toFixed(4) : "—"}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {sol.optimality_gap !== undefined && sol.optimality_gap !== null
                          ? sol.optimality_gap.toFixed(4)
                          : "—"}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-700">
                        {sol.approximation_ratio !== undefined && sol.approximation_ratio !== null
                          ? `${(sol.approximation_ratio * 100).toFixed(1)}%`
                          : "—"}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {sol.runtime_ms.toFixed(1)}
                      </td>
                      <td className="py-2.5 px-2 text-center">
                        {sol.is_feasible ? (
                          <span className="text-emerald-600 font-bold">✓</span>
                        ) : (
                          <span className="text-rose-500 font-bold">✗</span>
                        )}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {sol.qubit_count || "—"}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {sol.circuit_depth || "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Comparative Visualizations */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Energy Comparison Chart */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-1">
                Objective Energy Comparison (Lower is Better)
              </h4>
              <p className="text-[11px] text-slate-500 mb-4">
                Comparison of ground energy discovered by each solver on identical QUBO.
              </p>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 40 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis
                      dataKey="name"
                      angle={-25}
                      textAnchor="end"
                      interval={0}
                      tick={{ fontSize: 10, fill: "#64748b" }}
                    />
                    <YAxis tick={{ fontSize: 10, fill: "#64748b" }} />
                    <Tooltip
                      formatter={(val: any) => [Number(val).toFixed(4), "Energy"]}
                      contentStyle={{ fontSize: 12, borderRadius: 8, border: "1px solid #e2e8f0" }}
                    />
                    <Bar dataKey="energy" radius={[4, 4, 0, 0]}>
                      {chartData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Runtime Comparison Chart */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-1">
                Computation Latency Comparison (ms)
              </h4>
              <p className="text-[11px] text-slate-500 mb-4">
                CPU execution latency across classical routines and Aer quantum emulation.
              </p>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData} margin={{ top: 10, right: 10, left: -10, bottom: 40 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis
                      dataKey="name"
                      angle={-25}
                      textAnchor="end"
                      interval={0}
                      tick={{ fontSize: 10, fill: "#64748b" }}
                    />
                    <YAxis tick={{ fontSize: 10, fill: "#64748b" }} />
                    <Tooltip
                      formatter={(val: any) => [`${Number(val).toFixed(2)} ms`, "Runtime"]}
                      contentStyle={{ fontSize: 12, borderRadius: 8, border: "1px solid #e2e8f0" }}
                    />
                    <Bar dataKey="runtime" fill="#0284c7" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
