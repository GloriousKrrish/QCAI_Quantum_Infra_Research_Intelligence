import React, { useState } from "react";
import {
  Play,
  RotateCcw,
  Sliders,
  TrendingUp,
  Activity,
  Layers,
  Sparkles,
  AlertCircle,
  FileText,
  Target,
} from "lucide-react";
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import {
  runBenchmarkQAOADepthStudy,
  type QAOADepthStudyResponse,
} from "../../../lib/api";

interface QAOAOptimizationSectionProps {
  onViewReport?: (experimentId: string) => void;
}

export const QAOAOptimizationSection: React.FC<QAOAOptimizationSectionProps> = ({
  onViewReport,
}) => {
  const [problemType, setProblemType] = useState<string>("max_cut");
  const [nVariables, setNVariables] = useState<number>(6);
  const [depths, setDepths] = useState<number[]>([1, 2, 3]);
  const [shots, setShots] = useState<number>(2048);
  const [optimizer, setOptimizer] = useState<string>("COBYLA");
  const [maxiter, setMaxiter] = useState<number>(40);

  const [isRunning, setIsRunning] = useState<boolean>(false);
  const [studyResult, setStudyResult] = useState<QAOADepthStudyResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleExecute = async () => {
    setIsRunning(true);
    setErrorMsg(null);
    try {
      const res = await runBenchmarkQAOADepthStudy({
        problem_type: problemType,
        n_variables: nVariables,
        depths: depths,
        shots: shots,
        optimizer_name: optimizer,
        maxiter: maxiter,
        seeds: [42, 123],
      });
      setStudyResult(res);
    } catch (err: any) {
      console.error("QAOA depth study error:", err);
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to execute QAOA depth study.");
    } finally {
      setIsRunning(false);
    }
  };

  const toggleDepth = (p: number) => {
    if (depths.includes(p)) {
      if (depths.length > 1) {
        setDepths(depths.filter((d) => d !== p).sort());
      }
    } else {
      setDepths([...depths, p].sort());
    }
  };

  // Trajectory chart data flattening
  const trajectoryData: any[] = [];
  if (studyResult?.convergence_trajectories) {
    const p1Traj = studyResult.convergence_trajectories["p_1"]?.[0]?.trajectory || [];
    const p2Traj = studyResult.convergence_trajectories["p_2"]?.[0]?.trajectory || [];
    const p3Traj = studyResult.convergence_trajectories["p_3"]?.[0]?.trajectory || [];

    const maxIters = Math.max(p1Traj.length, p2Traj.length, p3Traj.length, 1);
    for (let i = 0; i < maxIters; i++) {
      trajectoryData.push({
        iteration: i + 1,
        p1: p1Traj[i]?.energy ?? null,
        p2: p2Traj[i]?.energy ?? null,
        p3: p3Traj[i]?.energy ?? null,
      });
    }
  }

  return (
    <div className="space-y-6">
      {/* ── Configuration Card ────────────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Sliders className="h-5 w-5 text-purple-600" />
              QAOA Parameter & Depth Study Laboratory
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Empirically analyze approximation ratio ($\alpha$), optimal solution probability, and convergence dynamics as a function of QAOA circuit depth $p \in [1, 4]$.
            </p>
          </div>
          <button
            onClick={handleExecute}
            disabled={isRunning}
            className="flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-700 text-white font-bold text-xs shadow-xs transition-all disabled:opacity-50 self-start sm:self-auto cursor-pointer"
          >
            {isRunning ? (
              <>
                <RotateCcw className="h-4 w-4 animate-spin" />
                Evaluating QAOA Depths...
              </>
            ) : (
              <>
                <Play className="h-4 w-4 fill-current" />
                Run Depth Study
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
            <label className="block font-semibold text-slate-700 mb-1.5">Problem Type</label>
            <select
              value={problemType}
              onChange={(e) => setProblemType(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-slate-800 font-medium focus:outline-blue-500"
            >
              <option value="max_cut">Max-Cut Graph Partitioning</option>
              <option value="portfolio">Pune Land Portfolio</option>
              <option value="facility_location">Facility Location (P-Median)</option>
              <option value="knapsack">0/1 Knapsack Infrastructure</option>
            </select>
          </div>

          <div>
            <div className="flex justify-between font-semibold text-slate-700 mb-1.5">
              <span>Variables (n)</span>
              <span className="font-mono text-purple-600">{nVariables} Qubits</span>
            </div>
            <input
              type="range"
              min={3}
              max={10}
              value={nVariables}
              onChange={(e) => setNVariables(Number(e.target.value))}
              className="w-full accent-purple-600 cursor-pointer"
            />
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1.5">Active Depths (p)</label>
            <div className="flex items-center gap-2">
              {[1, 2, 3, 4].map((p) => (
                <button
                  key={p}
                  type="button"
                  onClick={() => toggleDepth(p)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-bold font-mono transition-all ${
                    depths.includes(p)
                      ? "bg-purple-600 text-white shadow-2xs"
                      : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                  }`}
                >
                  p={p}
                </button>
              ))}
            </div>
          </div>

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
              <label className="block font-semibold text-slate-700 mb-1.5">Max Iterations</label>
              <input
                type="number"
                min={10}
                max={80}
                value={maxiter}
                onChange={(e) => setMaxiter(Number(e.target.value))}
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-2 py-2 text-slate-800 font-medium font-mono"
              />
            </div>
          </div>
        </div>
      </div>

      {/* ── Depth Study Results ───────────────────────────────────────────── */}
      {studyResult && (
        <div className="space-y-6">
          {/* Depth Summary Table */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
            <div className="flex items-center justify-between">
              <h4 className="text-sm font-bold text-slate-900">
                QAOA Scaling across Circuit Depths
              </h4>
              {onViewReport && studyResult.study_id && (
                <button
                  onClick={() => onViewReport(studyResult.study_id)}
                  className="inline-flex items-center gap-1.5 text-xs font-bold text-purple-600 hover:text-purple-700"
                >
                  <FileText className="h-3.5 w-3.5" /> View Scientific Report
                </button>
              )}
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-[11px] font-bold text-slate-600">
                    <th className="py-2.5 px-3">Depth (p)</th>
                    <th className="py-2.5 px-2 text-right">Circuit Depth</th>
                    <th className="py-2.5 px-2 text-right">Mean Energy</th>
                    <th className="py-2.5 px-2 text-right">Std Dev</th>
                    <th className="py-2.5 px-2 text-right">Best Energy</th>
                    <th className="py-2.5 px-2 text-right">Approx Ratio (α)</th>
                    <th className="py-2.5 px-2 text-right">P(Optimal)</th>
                    <th className="py-2.5 px-2 text-right">Feasibility</th>
                    <th className="py-2.5 px-2 text-right">Mean Time (ms)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {studyResult.depth_comparisons.map((row) => (
                    <tr key={row.depth_p} className="hover:bg-slate-50/50">
                      <td className="py-2.5 px-3 font-bold font-mono text-purple-700">
                        p = {row.depth_p}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {row.circuit_depth}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono font-bold text-slate-900">
                        {row.mean_energy.toFixed(4)}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-500">
                        ±{row.std_energy.toFixed(4)}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-emerald-600 font-bold">
                        {row.best_energy.toFixed(4)}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-800 font-bold">
                        {(row.mean_approximation_ratio * 100).toFixed(1)}%
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {(row.mean_optimal_solution_probability * 100).toFixed(1)}%
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {(row.feasibility_rate * 100).toFixed(0)}%
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {row.mean_runtime_ms.toFixed(1)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Depth Visualizations */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Approximation Ratio vs Depth */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-1">
                Approximation Ratio (α) vs Depth p
              </h4>
              <p className="text-[11px] text-slate-500 mb-4">
                Higher depths allow the variational ansatz to explore broader state subspaces.
              </p>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={studyResult.depth_comparisons} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis dataKey="depth_p" tick={{ fontSize: 11, fill: "#64748b" }} tickFormatter={(d) => `p=${d}`} />
                    <YAxis domain={[0, 1]} tick={{ fontSize: 11, fill: "#64748b" }} />
                    <Tooltip
                      formatter={(val: any) => [`${(Number(val) * 100).toFixed(1)}%`, "Approx Ratio"]}
                      contentStyle={{ fontSize: 12, borderRadius: 8 }}
                    />
                    <Bar dataKey="mean_approximation_ratio" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Convergence Trajectories */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-1">
                Optimizer Convergence Trajectories
              </h4>
              <p className="text-[11px] text-slate-500 mb-4">
                Classical optimizer step iteration vs energy expectation value.
              </p>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={trajectoryData} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis dataKey="iteration" tick={{ fontSize: 11, fill: "#64748b" }} />
                    <YAxis tick={{ fontSize: 11, fill: "#64748b" }} />
                    <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8 }} />
                    <Legend wrapperStyle={{ fontSize: 11 }} />
                    <Line type="monotone" dataKey="p1" name="p=1 Energy" stroke="#3b82f6" dot={false} strokeWidth={2} />
                    <Line type="monotone" dataKey="p2" name="p=2 Energy" stroke="#8b5cf6" dot={false} strokeWidth={2} />
                    <Line type="monotone" dataKey="p3" name="p=3 Energy" stroke="#10b981" dot={false} strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
