import React, { useState, useEffect } from "react";
import {
  Sparkles,
  Layers,
  Play,
  RotateCcw,
  Activity,
  CheckCircle2,
  Info,
  Scale,
  TrendingDown,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { cn } from "../../../lib/utils";
import { runResearchSuperposition } from "../../../lib/api";

export default function SuperpositionExplorerSection() {
  const [qubitCount, setQubitCount] = useState<number>(3);
  const [shots, setShots] = useState<number>(4096);

  const [loading, setLoading] = useState<boolean>(false);
  const [studyResult, setStudyResult] = useState<any>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleRun = async () => {
    try {
      setLoading(true);
      setErrorMsg(null);
      const res = await runResearchSuperposition({
        qubit_count: qubitCount,
        shots,
      });
      setStudyResult(res);
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to execute superposition study");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleRun();
  }, [qubitCount]);

  // Format chart data: theoretical probability vs sampled frequency
  const chartData = studyResult?.comparison?.map((c: any) => ({
    bitstring: `|${c.bitstring}⟩`,
    theoretical: Math.round(c.theoretical_prob * 1000) / 10,
    sampled: Math.round(c.sampled_prob * 1000) / 10,
    deviation: Math.round(Math.abs(c.deviation) * 1000) / 10,
  }));

  return (
    <div className="flex flex-col gap-6">
      {/* Top Controls Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-sm backdrop-blur-md">
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2">
            <span className="font-mono text-xs font-bold text-slate-400">Register Size (N Qubits):</span>
            <select
              value={qubitCount}
              onChange={(e) => setQubitCount(parseInt(e.target.value, 10))}
              className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-mono font-bold text-blue-400"
            >
              {[1, 2, 3, 4, 5, 6].map((n) => (
                <option key={n} value={n}>
                  {n} Qubits ({Math.pow(2, n)} Basis States)
                </option>
              ))}
            </select>
          </div>

          <div className="flex items-center gap-2">
            <span className="font-mono text-xs text-slate-400">Measurement Shots:</span>
            <select
              value={shots}
              onChange={(e) => setShots(parseInt(e.target.value, 10))}
              className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-mono font-bold text-slate-200"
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
          {loading ? "Sampling Wavepacket Collapse..." : "Simulate Superposition"}
        </button>
      </div>

      {errorMsg && (
        <div className="p-4 rounded-xl border border-rose-800/40 bg-rose-950/20 text-xs font-mono text-rose-300">
          {errorMsg}
        </div>
      )}

      {/* Quantitative Convergence Metrics */}
      {studyResult && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
            <span className="text-xs text-slate-400">Hilbert Dimension (2^N)</span>
            <p className="text-lg font-bold text-slate-100 mt-0.5">{studyResult.total_states} States</p>
            <span className="text-[10px] text-slate-500">Uniform superposition basis</span>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
            <span className="text-xs text-slate-400">Theoretical Probability</span>
            <p className="text-lg font-bold text-blue-400 mt-0.5">
              {(studyResult.theoretical_probability_per_state * 100).toFixed(2)}%
            </p>
            <span className="text-[10px] text-slate-500">Exact 1 / 2^N amplitude</span>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
            <span className="text-xs text-slate-400">Total Variation Distance</span>
            <p className="text-lg font-bold text-amber-400 mt-0.5">
              {studyResult.total_variation_distance.toFixed(4)}
            </p>
            <span className="text-[10px] text-slate-500">Statistical shot deviation</span>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
            <span className="text-xs text-slate-400">Quantum State Purity</span>
            <p className="text-lg font-bold text-emerald-400 mt-0.5">1.0000</p>
            <span className="text-[10px] text-slate-500">Pure state prior to collapse</span>
          </div>
        </div>
      )}

      {/* Side-by-Side Comparison Chart */}
      {chartData && (
        <div className="flex flex-col rounded-2xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h4 className="font-display text-sm font-bold text-slate-100 flex items-center gap-2">
                <Activity className="h-4 w-4 text-blue-400" />
                Theoretical Uniform Statevector vs. Sampled Projective Measurement Collapse
              </h4>
              <p className="text-xs text-slate-400 mt-0.5">
                Notice how finite shot counts produce empirical fluctuations around the exact analytic probability 1/2^N.
              </p>
            </div>
            <div className="flex items-center gap-4 text-xs font-mono">
              <span className="flex items-center gap-1.5 text-blue-400">
                <span className="h-3 w-3 rounded bg-blue-500" /> Theoretical 1/2^N
              </span>
              <span className="flex items-center gap-1.5 text-emerald-400">
                <span className="h-3 w-3 rounded bg-emerald-500" /> Sampled Measurement
              </span>
            </div>
          </div>

          <div className="h-72 w-full">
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
                <Bar dataKey="theoretical" name="Theoretical 1/2^N (%)" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="sampled" name="Sampled Measurement (%)" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Scientific Explanation & Wavepacket Collapse Takeaway */}
      {studyResult && (
        <div className="p-5 rounded-2xl border border-slate-800 bg-slate-950 font-mono text-xs text-slate-300 leading-relaxed">
          <h5 className="font-bold text-slate-100 font-display text-sm mb-2 flex items-center gap-2">
            <Info className="h-4 w-4 text-blue-400" /> Scientific Principle: Superposition vs. State Collapse
          </h5>
          <p>{studyResult.scientific_takeaway}</p>
        </div>
      )}
    </div>
  );
}

