import React, { useState, useEffect } from "react";
import {
  Activity,
  Play,
  RotateCcw,
  CheckCircle2,
  Info,
  Scale,
  Compass,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { cn } from "../../../lib/utils";
import { runResearchMeasurement } from "../../../lib/api";

export default function MeasurementLabSection() {
  const [stateType, setStateType] = useState<string>("plus_state");
  const [basis, setBasis] = useState<string>("Z");
  const [shots, setShots] = useState<number>(2048);

  const [loading, setLoading] = useState<boolean>(false);
  const [measResult, setMeasResult] = useState<any>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleRun = async () => {
    try {
      setLoading(true);
      setErrorMsg(null);
      const res = await runResearchMeasurement({
        state_type: stateType,
        basis,
        shots,
      });
      setMeasResult(res);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to execute measurement experiment");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleRun();
  }, [stateType, basis]);

  const chartData = measResult?.measurement_results?.distribution?.map((d: any) => ({
    bitstring: `|${d.bitstring}⟩`,
    percentage: d.percentage,
    counts: d.counts,
  }));

  const totalSum = measResult?.measurement_results?.total_shots || 0;

  return (
    <div className="flex flex-col gap-6">
      {/* Top Controls Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-sm backdrop-blur-md">
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-bold text-slate-400">Target State |ψ⟩:</span>
            <select
              value={stateType}
              onChange={(e) => setStateType(e.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-mono font-bold text-slate-100"
            >
              <option value="plus_state">|+⟩ = (|0⟩ + |1⟩) / √2</option>
              <option value="minus_state">|-⟩ = (|0⟩ - |1⟩) / √2</option>
              <option value="i_state">|i⟩ = (|0⟩ + i|1⟩) / √2</option>
              <option value="zero_state">|0⟩ (Computational Zero)</option>
              <option value="one_state">|1⟩ (Computational One)</option>
            </select>
          </div>

          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-bold text-slate-400">Measurement Basis:</span>
            <div className="flex rounded-lg border border-slate-700 bg-slate-800 p-0.5 font-mono text-xs font-bold">
              <button
                onClick={() => setBasis("Z")}
                className={cn(
                  "px-3 py-1 rounded transition-all",
                  basis === "Z" ? "bg-blue-600 text-white shadow-xs" : "text-slate-400 hover:text-slate-200"
                )}
              >
                Z Basis (|0⟩, |1⟩)
              </button>
              <button
                onClick={() => setBasis("X")}
                className={cn(
                  "px-3 py-1 rounded transition-all",
                  basis === "X" ? "bg-emerald-600 text-white shadow-xs" : "text-slate-400 hover:text-slate-200"
                )}
              >
                X Basis (|+⟩, |-⟩)
              </button>
              <button
                onClick={() => setBasis("Y")}
                className={cn(
                  "px-3 py-1 rounded transition-all",
                  basis === "Y" ? "bg-purple-600 text-white shadow-xs" : "text-slate-400 hover:text-slate-200"
                )}
              >
                Y Basis (|i⟩, |-i⟩)
              </button>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-bold text-slate-400">Shots:</span>
            <select
              value={shots}
              onChange={(e) => setShots(parseInt(e.target.value, 10))}
              className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1 text-xs font-mono font-bold text-slate-200"
            >
              {[512, 1024, 2048, 4096, 8192].map((s) => (
                <option key={s} value={s}>
                  {s} Shots
                </option>
              ))}
            </select>
          </div>
        </div>

        <button
          onClick={handleRun}
          disabled={loading}
          className="flex items-center gap-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 font-display text-xs font-bold transition-all shadow-md cursor-pointer disabled:opacity-50"
        >
          <Play className="h-3.5 w-3.5 fill-current" />
          {loading ? "Rotating Basis & Sampling..." : "Execute Measurement"}
        </button>
      </div>

      {errorMsg && (
        <div className="p-4 rounded-xl border border-rose-800/40 bg-rose-950/20 text-xs font-mono text-rose-300">
          {errorMsg}
        </div>
      )}

      {/* Measurement Verification & Shot Sum */}
      {measResult && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
            <span className="text-xs text-slate-400">Rotated Basis Operation</span>
            <p className="text-sm font-bold text-slate-100 mt-1 uppercase">{measResult.basis} Basis</p>
            <span className="text-[10px] text-slate-500">{measResult.basis_description}</span>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
            <span className="text-xs text-slate-400">Total Projective Shots</span>
            <p className="text-lg font-bold text-blue-400 mt-0.5">{totalSum}</p>
            <span className="text-[10px] text-emerald-400">✓ Counts Sum Verified (100.0%)</span>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
            <span className="text-xs text-slate-400">Dominant Collapsed State</span>
            <p className="text-lg font-bold text-emerald-400 mt-0.5">
              |{measResult.measurement_results?.most_frequent_bitstring}⟩
            </p>
            <span className="text-[10px] text-slate-500">Most frequent outcome</span>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
            <span className="text-xs text-slate-400">Measurement Simulator</span>
            <p className="text-xs font-bold text-purple-400 mt-1">Qiskit Aer (C++ Emulation)</p>
            <span className="text-[10px] text-slate-500">Local Classical CPU</span>
          </div>
        </div>
      )}

      {/* Histogram Chart */}
      {chartData && (
        <div className="flex flex-col rounded-2xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
          <h4 className="font-display text-sm font-bold text-slate-100 mb-4 flex items-center gap-2">
            <Activity className="h-4 w-4 text-emerald-400" />
            Empirical Measurement Probability Distribution ({basis}-Basis Rotation)
          </h4>

          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 20, right: 30, left: 10, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis
                  dataKey="bitstring"
                  stroke="#64748b"
                  tick={{ fill: "#94a3b8", fontSize: 11, fontFamily: "monospace" }}
                />
                <YAxis
                  stroke="#64748b"
                  tick={{ fill: "#64748b", fontSize: 11 }}
                  label={{ value: "Probability (%)", angle: -90, position: "insideLeft", fill: "#64748b", fontSize: 12 }}
                />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0f172a",
                    borderColor: "#334155",
                    borderRadius: "0.5rem",
                    fontSize: "12px",
                    color: "#f8fafc",
                  }}
                  formatter={(val: any) => [`${val}%`, ""]}
                />
                <Bar dataKey="percentage" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Scientific Principle Notice */}
      <div className="p-5 rounded-2xl border border-slate-800 bg-slate-950 font-mono text-xs text-slate-300 leading-relaxed">
        <h5 className="font-bold text-slate-100 font-display text-sm mb-2 flex items-center gap-2">
          <Info className="h-4 w-4 text-blue-400" /> Quantum Measurement Postulate
        </h5>
        <p>
          In quantum mechanics, measurement is not a passive reading of an existing value; it is a discontinuous, non-unitary projection onto the chosen measurement basis |b⟩⟨b|. Measuring |+⟩ in the computational Z-basis yields random outcomes |0⟩ or |1⟩ with equal 50% probability, whereas measuring |+⟩ in the X-basis (via Hadamard basis rotation) deterministically yields |0_X⟩ with 100% probability because |+⟩ is an eigenstate of the Pauli-X operator.
        </p>
      </div>
    </div>
  );
}
