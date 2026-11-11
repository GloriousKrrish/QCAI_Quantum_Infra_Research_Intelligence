import React from "react";
import {
  Activity,
  CheckCircle2,
  Clock,
  Cpu,
  TrendingDown,
  Layers,
  ArrowRight,
  Sparkles,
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
import { cn } from "../../../lib/utils";
import type { ExecutionMonitorSchema } from "../../../lib/api";

interface ExecutionMonitorProps {
  monitorData: ExecutionMonitorSchema;
}

export default function ExecutionMonitor({ monitorData }: ExecutionMonitorProps) {
  const stages = monitorData.stages || [];
  const history = monitorData.iterations_history || [];

  // Format data for Recharts convergence trajectory
  const trajectoryChartData = history.map((item) => ({
    iteration: item.iteration,
    energy: item.energy,
    bestSoFar: item.best_energy_so_far,
  }));

  return (
    <div className="flex flex-col gap-6">
      {/* Execution Status Banner */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-800 bg-slate-900/90 p-5 shadow-sm backdrop-blur-md">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-600/10 border border-blue-500/20 text-blue-400">
            <Activity className="h-6 w-6" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="font-display text-base font-bold text-slate-100">
                {monitorData.algorithm}
              </h3>
              <span className="rounded-full bg-emerald-500/10 px-2.5 py-0.5 font-mono text-[11px] font-bold text-emerald-400 border border-emerald-500/20">
                {monitorData.status}
              </span>
            </div>
            <p className="font-mono text-xs text-slate-400 mt-0.5">
              Execution ID: <strong className="text-slate-200">{monitorData.execution_id}</strong> •{" "}
              Backend: <span className="text-slate-300">{monitorData.backend}</span>
            </p>
          </div>
        </div>

        {/* Runtime & Resource Stats */}
        <div className="flex items-center gap-4 text-xs font-mono">
          <div className="rounded-lg border border-slate-800 bg-slate-950/60 px-3 py-1.5">
            <span className="text-slate-500">Circuit Depth:</span>{" "}
            <strong className="text-blue-400">{monitorData.circuit_depth} gates</strong>
          </div>
          <div className="rounded-lg border border-slate-800 bg-slate-950/60 px-3 py-1.5">
            <span className="text-slate-500">Total Runtime:</span>{" "}
            <strong className="text-emerald-400">{monitorData.total_runtime_ms.toFixed(1)} ms</strong>
          </div>
          <div className="rounded-lg border border-slate-800 bg-slate-950/60 px-3 py-1.5">
            <span className="text-slate-500">Optimal Bitstring:</span>{" "}
            <strong className="text-cyan-400">{monitorData.best_bitstring}</strong>
          </div>
          <div className="rounded-lg border border-slate-800 bg-slate-950/60 px-3 py-1.5">
            <span className="text-slate-500">Final Energy:</span>{" "}
            <strong className="text-purple-400">{monitorData.final_objective.toFixed(4)}</strong>
          </div>
        </div>
      </div>

      {/* Execution Stages Checklist */}
      <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
        <h4 className="font-display text-sm font-bold text-slate-100 mb-3 flex items-center gap-2">
          <CheckCircle2 className="h-4 w-4 text-emerald-400" />
          End-to-End Quantum Execution Pipeline Stages ({stages.length} Completed)
        </h4>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
          {stages.map((st) => (
            <div
              key={st.stage_id}
              className="flex flex-col justify-between rounded-lg border border-slate-800 bg-slate-950/70 p-3"
            >
              <div>
                <div className="flex items-center justify-between text-xs font-mono text-slate-400 mb-1">
                  <span className="text-blue-400 font-bold">Stage 0{st.stage_id}</span>
                  <span className="text-emerald-400 flex items-center gap-1 font-semibold">
                    <CheckCircle2 className="h-3 w-3" />
                    {st.elapsed_ms.toFixed(1)} ms
                  </span>
                </div>
                <h5 className="font-display text-xs font-bold text-slate-200 leading-tight">
                  {st.name}
                </h5>
                <p className="text-[11px] text-slate-400 mt-1 leading-snug line-clamp-2">
                  {st.description}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Optimizer Convergence Trajectory Chart */}
      {history.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h4 className="font-display text-sm font-bold text-slate-100 flex items-center gap-2">
                  <TrendingDown className="h-4 w-4 text-blue-400" />
                  Hybrid Classical-Quantum Energy Convergence Trajectory
                </h4>
                <p className="text-xs text-slate-400 mt-0.5">
                  Expectation value ⟨ψ(γ, β)| H |ψ(γ, β)⟩ evaluated at each classical optimizer iteration.
                </p>
              </div>
              <span className="text-xs font-mono text-slate-400">
                {history.length} Function Evaluations
              </span>
            </div>

            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trajectoryChartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis
                    dataKey="iteration"
                    stroke="#64748b"
                    tick={{ fill: "#64748b", fontSize: 11 }}
                    name="Iteration"
                  />
                  <YAxis
                    stroke="#64748b"
                    tick={{ fill: "#64748b", fontSize: 11 }}
                    domain={["auto", "auto"]}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#0f172a",
                      borderColor: "#334155",
                      borderRadius: "0.5rem",
                      fontSize: "12px",
                      color: "#f8fafc",
                    }}
                  />
                  <Line
                    type="monotone"
                    dataKey="energy"
                    stroke="#3b82f6"
                    strokeWidth={2}
                    dot={{ r: 3, fill: "#3b82f6" }}
                    name="Iteration Energy"
                  />
                  <Line
                    type="stepAfter"
                    dataKey="bestSoFar"
                    stroke="#10b981"
                    strokeWidth={2}
                    strokeDasharray="4 4"
                    dot={false}
                    name="Best Observed"
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Iteration Log Table */}
          <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
            <h4 className="font-display text-sm font-bold text-slate-100 mb-3 flex items-center justify-between">
              <span>Optimizer Evaluation Log</span>
              <span className="text-xs font-mono text-slate-400">Step Log</span>
            </h4>
            <div className="overflow-y-auto max-h-64 rounded-lg border border-slate-800 bg-slate-950">
              <table className="w-full text-left font-mono text-xs">
                <thead className="sticky top-0 bg-slate-900 border-b border-slate-800 text-[11px] text-slate-400">
                  <tr>
                    <th className="p-2">#</th>
                    <th className="p-2">Params (γ, β)</th>
                    <th className="p-2 text-right">⟨H⟩ Energy</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {history.map((it) => (
                    <tr key={it.iteration} className="hover:bg-slate-900/50">
                      <td className="p-2 text-blue-400 font-bold">{it.iteration}</td>
                      <td className="p-2 text-slate-300 truncate max-w-[120px]">
                        [{it.parameters.map((p) => p.toFixed(2)).join(", ")}]
                      </td>
                      <td className="p-2 text-right text-emerald-400 font-semibold">
                        {it.energy.toFixed(3)}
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
