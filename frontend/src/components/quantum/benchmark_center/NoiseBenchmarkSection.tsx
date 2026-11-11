import React, { useState } from "react";
import {
  Play,
  RotateCcw,
  Zap,
  Activity,
  AlertCircle,
  FileText,
  ShieldCheck,
  TrendingDown,
} from "lucide-react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import {
  runNoiseBenchmark,
  type NoiseBenchmarkResponse,
} from "../../../lib/api";

export const NoiseBenchmarkSection: React.FC = () => {
  const [problemType, setProblemType] = useState<string>("max_cut");
  const [nVariables, setNVariables] = useState<number>(4);
  const [readoutError, setReadoutError] = useState<number>(0.03);
  const [shots, setShots] = useState<number>(4096);

  const [isRunning, setIsRunning] = useState<boolean>(false);
  const [noiseResult, setNoiseResult] = useState<NoiseBenchmarkResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleExecute = async () => {
    setIsRunning(true);
    setErrorMsg(null);
    try {
      const res = await runNoiseBenchmark({
        problem_type: problemType,
        n_variables: nVariables,
        qaoa_depth: 1,
        depolarizing_rates: [0.001, 0.01, 0.03, 0.05, 0.10],
        readout_error_rate: readoutError,
        shots: shots,
        seed: 42,
      });
      setNoiseResult(res);
    } catch (err: any) {
      console.error("Noise benchmark error:", err);
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to execute noise benchmark.");
    } finally {
      setIsRunning(false);
    }
  };

  const chartData = (noiseResult?.noise_levels || []).map((l) => ({
    rate: `${(l.depolarizing_error_rate * 100).toFixed(1)}%`,
    tvd: l.total_variation_distance,
    fidelity: l.distribution_fidelity,
    shift: l.energy_shift,
  }));

  return (
    <div className="space-y-6">
      {/* ── Configuration Card ────────────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Zap className="h-5 w-5 text-rose-600" />
              Noise Channel Sensitivity & Fidelity Laboratory
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Quantify how physical depolarizing noise and bit-reversal measurement readout errors degrade quantum output distributions using Total Variation Distance (TVD).
            </p>
          </div>
          <button
            onClick={handleExecute}
            disabled={isRunning}
            className="flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-700 text-white font-bold text-xs shadow-xs transition-all disabled:opacity-50 self-start sm:self-auto cursor-pointer"
          >
            {isRunning ? (
              <>
                <RotateCcw className="h-4 w-4 animate-spin" />
                Simulating Noisy Circuits...
              </>
            ) : (
              <>
                <Play className="h-4 w-4 fill-current" />
                Run Noise Benchmark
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

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
          <div>
            <label className="block font-semibold text-slate-700 mb-1.5">Problem Instance</label>
            <select
              value={problemType}
              onChange={(e) => setProblemType(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-slate-800 font-medium focus:outline-rose-500"
            >
              <option value="max_cut">Max-Cut Graph Partitioning (4Q)</option>
              <option value="portfolio">Real Estate Portfolio (4Q)</option>
            </select>
          </div>

          <div>
            <div className="flex justify-between font-semibold text-slate-700 mb-1.5">
              <span>Readout Error Rate (pro)</span>
              <span className="font-mono text-rose-600">{(readoutError * 100).toFixed(1)}%</span>
            </div>
            <input
              type="range"
              min={0.0}
              max={0.08}
              step={0.01}
              value={readoutError}
              onChange={(e) => setReadoutError(Number(e.target.value))}
              className="w-full accent-rose-600 cursor-pointer"
            />
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1.5">Measurement Shots</label>
            <select
              value={shots}
              onChange={(e) => setShots(Number(e.target.value))}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-slate-800 font-medium font-mono"
            >
              <option value={2048}>2048 shots</option>
              <option value={4096}>4096 shots</option>
              <option value={8192}>8192 shots</option>
            </select>
          </div>
        </div>
      </div>

      {/* ── Results View ──────────────────────────────────────────────────── */}
      {noiseResult && (
        <div className="space-y-6">
          {/* Key Ideal Baseline Card */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Ideal (Noiseless) Energy
              </span>
              <div className="text-xl font-black text-slate-900 mt-1 font-mono">
                {noiseResult.ideal_noiseless_energy.toFixed(4)}
              </div>
              <div className="text-[11px] text-slate-500 mt-0.5">
                Exact unitary expectation baseline
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Max Total Variation Distance
              </span>
              <div className="text-xl font-black text-rose-600 mt-1 font-mono">
                {noiseResult.noise_levels[noiseResult.noise_levels.length - 1]?.total_variation_distance.toFixed(4)}
              </div>
              <div className="text-[11px] text-slate-500 mt-0.5">
                At 10% depolarizing rate
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Noise Channels Tested
              </span>
              <div className="text-xl font-black text-slate-900 mt-1 font-mono">
                {noiseResult.noise_levels.length} Levels
              </div>
              <div className="text-[11px] text-slate-500 mt-0.5">
                Depolarizing + {(readoutError * 100).toFixed(1)}% Readout Error
              </div>
            </div>
          </div>

          {/* Results Table */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
            <h4 className="text-sm font-bold text-slate-900">
              Noise Channel Impact Matrix
            </h4>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-[11px] font-bold text-slate-600">
                    <th className="py-2.5 px-3">Depolarizing Rate</th>
                    <th className="py-2.5 px-2 text-right">Readout Rate</th>
                    <th className="py-2.5 px-2 text-right">TVD Distance</th>
                    <th className="py-2.5 px-2 text-right">Fidelity Overlap</th>
                    <th className="py-2.5 px-2 text-right">Ideal Energy</th>
                    <th className="py-2.5 px-2 text-right">Noisy Energy</th>
                    <th className="py-2.5 px-2 text-right">Energy Shift (ΔE)</th>
                    <th className="py-2.5 px-2 text-right">Relative Shift (%)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {noiseResult.noise_levels.map((lvl, idx) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      <td className="py-2.5 px-3 font-bold font-mono text-rose-700">
                        {(lvl.depolarizing_error_rate * 100).toFixed(1)}%
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {(lvl.readout_error_rate * 100).toFixed(1)}%
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono font-bold text-slate-900">
                        {lvl.total_variation_distance.toFixed(4)}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-emerald-600 font-bold">
                        {(lvl.distribution_fidelity * 100).toFixed(2)}%
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {lvl.ideal_energy.toFixed(4)}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-900 font-bold">
                        {lvl.noisy_energy.toFixed(4)}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-rose-600 font-bold">
                        {lvl.energy_shift >= 0 ? `+${lvl.energy_shift.toFixed(4)}` : lvl.energy_shift.toFixed(4)}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {lvl.relative_energy_degradation_pct.toFixed(1)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* TVD and Fidelity Curves */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-1">
                Total Variation Distance (TVD) vs Noise Rate
              </h4>
              <p className="text-[11px] text-slate-500 mb-4">
                TVD = ½ ∑ |P_noisy(x) - P_ideal(x)| measuring statistical divergence.
              </p>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis dataKey="rate" tick={{ fontSize: 11, fill: "#64748b" }} />
                    <YAxis domain={[0, 1]} tick={{ fontSize: 11, fill: "#64748b" }} />
                    <Tooltip formatter={(val: any) => [val, "TVD"]} contentStyle={{ fontSize: 12, borderRadius: 8 }} />
                    <Line type="monotone" dataKey="tvd" stroke="#e11d48" dot={true} strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-1">
                State Distribution Fidelity Overlap vs Noise Rate
              </h4>
              <p className="text-[11px] text-slate-500 mb-4">
                Bhattacharyya coefficient ∑ √(P_noisy(x) · P_ideal(x)) over bitstring distribution.
              </p>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis dataKey="rate" tick={{ fontSize: 11, fill: "#64748b" }} />
                    <YAxis domain={[0.5, 1]} tick={{ fontSize: 11, fill: "#64748b" }} />
                    <Tooltip formatter={(val: any) => [Number(val).toFixed(4), "Fidelity"]} contentStyle={{ fontSize: 12, borderRadius: 8 }} />
                    <Line type="monotone" dataKey="fidelity" stroke="#10b981" dot={true} strokeWidth={2} />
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
