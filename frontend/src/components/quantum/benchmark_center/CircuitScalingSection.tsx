import React, { useState } from "react";
import {
  Play,
  RotateCcw,
  Layers,
  Activity,
  AlertTriangle,
  Info,
  ShieldAlert,
  HardDrive,
  Cpu,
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
  runCircuitScalingBenchmark,
  type CircuitScalingResponse,
} from "../../../lib/api";

export const CircuitScalingSection: React.FC = () => {
  const [isRunning, setIsRunning] = useState<boolean>(false);
  const [scalingResult, setScalingResult] = useState<CircuitScalingResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleExecute = async () => {
    setIsRunning(true);
    setErrorMsg(null);
    try {
      const res = await runCircuitScalingBenchmark({
        qubits: [2, 4, 6, 8, 10, 12],
        depths: [1, 2, 3, 4],
        shots: [256, 1024, 4096],
      });
      setScalingResult(res);
    } catch (err: any) {
      console.error("Scaling benchmark error:", err);
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to execute scaling benchmark.");
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* ── Control Header ────────────────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Layers className="h-5 w-5 text-amber-600" />
              Quantum Circuit Scaling & Classical Simulation Limits Laboratory
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Profile how qubit counts, circuit depth, and shot statistics scale in runtime and RAM under local classical statevector emulation.
            </p>
          </div>
          <button
            onClick={handleExecute}
            disabled={isRunning}
            className="flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs shadow-xs transition-all disabled:opacity-50 self-start sm:self-auto cursor-pointer"
          >
            {isRunning ? (
              <>
                <RotateCcw className="h-4 w-4 animate-spin" />
                Measuring Simulation Scaling...
              </>
            ) : (
              <>
                <Play className="h-4 w-4 fill-current" />
                Run Scaling Benchmark
              </>
            )}
          </button>
        </div>

        {errorMsg && (
          <div className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-800">
            <ShieldAlert className="h-4 w-4 shrink-0 text-rose-600" />
            <span>{errorMsg}</span>
          </div>
        )}
      </div>

      {/* ── Scaling Visualizations & Telemetry ─────────────────────────────── */}
      {scalingResult && (
        <div className="space-y-6">
          {/* Classical Simulation Limit Banner */}
          <div className="rounded-2xl border border-amber-200 bg-amber-50/70 p-5 shadow-xs">
            <div className="flex items-start gap-3">
              <AlertTriangle className="h-5 w-5 text-amber-700 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <h4 className="text-xs font-bold text-amber-900 uppercase tracking-wider">
                  Exponential Classical Simulation Complexity Limit (O(2ⁿ))
                </h4>
                <p className="text-xs text-amber-800 leading-relaxed">
                  Classical statevector simulation requires storing $2^n$ complex numbers (16 bytes each). At 24 qubits, memory is 268 MB. At 30 qubits, RAM requirement jumps to 17.1 GB; at 50 qubits, it exceeds 16 Petabytes. This mathematical barrier represents the fundamental boundary where physical quantum hardware is theorized to diverge from classical simulation.
                </p>
                <div className="flex gap-4 font-mono text-[11px] text-amber-900 pt-1">
                  <span>Local Max Feasible: <b>24 Qubits</b></span>
                  <span>RAM at 24Q: <b>268.4 MB</b></span>
                  <span>RAM at 30Q: <b>17.1 GB (Memory Wall)</b></span>
                </div>
              </div>
            </div>
          </div>

          {/* Qubit Scaling Table & Chart */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Qubit Runtime Scaling Chart */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-1">
                Statevector Simulation Runtime vs Qubit Count (n)
              </h4>
              <p className="text-[11px] text-slate-500 mb-4">
                Elapsed CPU time for exact statevector computation on local CPU.
              </p>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={scalingResult.qubit_scaling} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis dataKey="qubit_count" tick={{ fontSize: 11, fill: "#64748b" }} tickFormatter={(n) => `${n}Q`} />
                    <YAxis tick={{ fontSize: 11, fill: "#64748b" }} />
                    <Tooltip formatter={(val: any) => [`${val} ms`, "Runtime"]} contentStyle={{ fontSize: 12, borderRadius: 8 }} />
                    <Line type="monotone" dataKey="statevector_sim_ms" stroke="#d97706" dot={true} strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Statevector RAM Footprint Chart */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-1">
                Statevector Memory Footprint (KB)
              </h4>
              <p className="text-[11px] text-slate-500 mb-4">
                Exact theoretical memory: 2ⁿ × 16 bytes for double-precision amplitudes.
              </p>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={scalingResult.qubit_scaling} margin={{ top: 10, right: 10, left: -10, bottom: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis dataKey="qubit_count" tick={{ fontSize: 11, fill: "#64748b" }} tickFormatter={(n) => `${n}Q`} />
                    <YAxis tick={{ fontSize: 11, fill: "#64748b" }} />
                    <Tooltip formatter={(val: any) => [`${val} KB`, "RAM"]} contentStyle={{ fontSize: 12, borderRadius: 8 }} />
                    <Bar dataKey="statevector_memory_kb" fill="#f59e0b" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Depth and Shot Statistics Tables */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Depth Scaling Matrix */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                Circuit Depth (p) Gate & Runtime Scaling (Fixed n=6)
              </h4>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="border-b border-slate-200 bg-slate-50 text-[11px] font-bold text-slate-600">
                      <th className="py-2 px-3">Layers (p)</th>
                      <th className="py-2 px-2 text-right">Circuit Depth</th>
                      <th className="py-2 px-2 text-right">Total Gates</th>
                      <th className="py-2 px-2 text-right">2Q Gates</th>
                      <th className="py-2 px-2 text-right">Time (ms)</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {scalingResult.depth_scaling.map((row) => (
                      <tr key={row.layers_p} className="hover:bg-slate-50">
                        <td className="py-2 px-3 font-bold font-mono text-amber-700">p = {row.layers_p}</td>
                        <td className="py-2 px-2 text-right font-mono text-slate-600">{row.circuit_depth}</td>
                        <td className="py-2 px-2 text-right font-mono text-slate-600">{row.total_gates}</td>
                        <td className="py-2 px-2 text-right font-mono text-slate-600">{row.two_qubit_gates}</td>
                        <td className="py-2 px-2 text-right font-mono text-slate-900 font-bold">{row.simulation_time_ms.toFixed(2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Shot Sampling Scaling Matrix */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                Shot Sampling Variance vs Theoretical 1/√N Limit
              </h4>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="border-b border-slate-200 bg-slate-50 text-[11px] font-bold text-slate-600">
                      <th className="py-2 px-3">Shots (N)</th>
                      <th className="py-2 px-2 text-right">Theoretical Std (1/√N)</th>
                      <th className="py-2 px-2 text-right">Empirical Std</th>
                      <th className="py-2 px-2 text-right">Ratio</th>
                      <th className="py-2 px-2 text-right">Time (ms)</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {scalingResult.shot_scaling.map((row) => (
                      <tr key={row.shots} className="hover:bg-slate-50">
                        <td className="py-2 px-3 font-bold font-mono text-blue-700">{row.shots} shots</td>
                        <td className="py-2 px-2 text-right font-mono text-slate-600">{row.theoretical_sampling_std.toFixed(5)}</td>
                        <td className="py-2 px-2 text-right font-mono text-slate-600">{row.empirical_sampling_std.toFixed(5)}</td>
                        <td className="py-2 px-2 text-right font-mono text-slate-900 font-bold">{row.variance_ratio.toFixed(2)}x</td>
                        <td className="py-2 px-2 text-right font-mono text-slate-600">{row.simulation_time_ms.toFixed(1)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
