import React from "react";
import {
  ShieldAlert,
  Sliders,
  Activity,
  Layers,
  AlertTriangle,
  Info,
  CheckCircle2,
  TrendingDown,
  Sparkles,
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
import type { NoiseLaboratorySchema } from "../../../lib/api";

interface NoiseLaboratoryProps {
  noiseData: NoiseLaboratorySchema;
}

export default function NoiseLaboratory({ noiseData }: NoiseLaboratoryProps) {
  const distribution = noiseData.side_by_side_distribution || [];
  const cfg = noiseData.noise_config;

  // Chart data for 3-way or 2-way comparison
  const chartData = distribution.slice(0, 10).map((d) => ({
    bitstring: d.bitstring,
    idealShot: Math.round(d.ideal_shot_prob * 1000) / 10,
    noisyShot: Math.round(d.noisy_shot_prob * 1000) / 10,
  }));

  return (
    <div className="flex flex-col gap-6">
      {/* Hardware Realism & Disclaimer Banner */}
      <div className="flex items-start gap-3 rounded-xl border border-amber-800/40 bg-amber-950/20 p-4 text-xs text-amber-200">
        <ShieldAlert className="h-5 w-5 text-amber-400 shrink-0 mt-0.5" />
        <div>
          <h4 className="font-bold text-amber-300 font-display text-sm">
            Qiskit Aer Noise Model — Classical CPU Realism Simulation
          </h4>
          <p className="mt-1 leading-relaxed text-amber-200/90">
            {noiseData.hardware_disclaimer}
          </p>
        </div>
      </div>

      {/* Noise Channel Configuration & Quantitative Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
          <span className="text-xs text-slate-400">Active Channel</span>
          <p className="text-base font-bold text-slate-100 mt-0.5 truncate uppercase">
            {cfg.noise_type.replace("_", " ")}
          </p>
          <span className="text-[10px] text-slate-500">
            Gate error p = {(cfg.error_probability * 100).toFixed(1)}%
          </span>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
          <span className="text-xs text-slate-400">Total Variation Distance (TVD)</span>
          <p className="text-lg font-bold text-amber-400 mt-0.5">
            {noiseData.total_variation_distance.toFixed(4)}
          </p>
          <span className="text-[10px] text-slate-500">Distance between ideal & noisy</span>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
          <span className="text-xs text-slate-400">Quantum Fidelity (F)</span>
          <p className="text-lg font-bold text-emerald-400 mt-0.5">
            {noiseData.quantum_fidelity.toFixed(4)}
          </p>
          <span className="text-[10px] text-slate-500">Bhattacharyya coefficient overlap</span>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 shadow-xs font-mono">
          <span className="text-xs text-slate-400">Purity Loss (1 - F)</span>
          <p className="text-lg font-bold text-rose-400 mt-0.5">
            {noiseData.purity_loss_percentage.toFixed(2)}%
          </p>
          <span className="text-[10px] text-slate-500">Coherence degradation</span>
        </div>
      </div>

      {/* Side-by-Side Probabilities Comparison Chart */}
      <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h4 className="font-display text-sm font-bold text-slate-100 flex items-center gap-2">
              <Activity className="h-4 w-4 text-amber-400" />
              Side-by-Side: Ideal Simulation vs. Noisy Channel Measurement Outcomes
            </h4>
            <p className="text-xs text-slate-400 mt-0.5">
              Notice how depolarizing and readout errors broaden the outcome distribution and degrade optimal solution probability.
            </p>
          </div>
          <div className="flex items-center gap-4 text-xs font-mono">
            <span className="flex items-center gap-1.5 text-blue-400">
              <span className="h-3 w-3 rounded bg-blue-500" /> Ideal Aer Simulation
            </span>
            <span className="flex items-center gap-1.5 text-amber-400">
              <span className="h-3 w-3 rounded bg-amber-500" /> Noisy Aer Channel
            </span>
          </div>
        </div>

        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ top: 20, right: 30, left: 10, bottom: 30 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis
                dataKey="bitstring"
                stroke="#64748b"
                tick={{ fill: "#94a3b8", fontSize: 11, fontFamily: "monospace" }}
              />
              <YAxis
                stroke="#64748b"
                tick={{ fill: "#64748b", fontSize: 11 }}
                domain={[0, "auto"]}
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
              <Legend verticalAlign="top" height={36} />
              <Bar dataKey="idealShot" name="Ideal Aer Simulation (%)" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="noisyShot" name="Noisy Aer Channel (%)" fill="#f59e0b" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Outcome Shift Comparison Table */}
      <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
        <h4 className="font-display text-sm font-bold text-slate-100 mb-3 flex items-center justify-between">
          <span>Bitstring Distribution Shift Table</span>
          <span className="text-xs font-mono text-slate-400">
            Model: {noiseData.noise_model_description}
          </span>
        </h4>
        <div className="overflow-y-auto max-h-60 rounded-lg border border-slate-800 bg-slate-950">
          <table className="w-full text-left font-mono text-xs">
            <thead className="sticky top-0 bg-slate-900 border-b border-slate-800 text-[11px] text-slate-400">
              <tr>
                <th className="p-2.5">Bitstring</th>
                <th className="p-2.5">Ideal Probability</th>
                <th className="p-2.5">Noisy Probability</th>
                <th className="p-2.5">Shift (ΔP)</th>
                <th className="p-2.5 text-right">Ideal vs Noisy Shots</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {distribution.map((d) => {
                const shift = d.noisy_shot_prob - d.ideal_shot_prob;
                return (
                  <tr key={d.bitstring} className="hover:bg-slate-900/50">
                    <td className="p-2.5 font-bold text-slate-200">{d.bitstring}</td>
                    <td className="p-2.5 text-blue-400 font-semibold">
                      {(d.ideal_shot_prob * 100).toFixed(2)}%
                    </td>
                    <td className="p-2.5 text-amber-400 font-semibold">
                      {(d.noisy_shot_prob * 100).toFixed(2)}%
                    </td>
                    <td className="p-2.5">
                      <span
                        className={cn(
                          "font-bold",
                          shift > 0 ? "text-emerald-400" : shift < 0 ? "text-rose-400" : "text-slate-500"
                        )}
                      >
                        {shift > 0 ? `+${(shift * 100).toFixed(2)}%` : `${(shift * 100).toFixed(2)}%`}
                      </span>
                    </td>
                    <td className="p-2.5 text-right text-slate-400">
                      {d.ideal_counts} vs {d.noisy_counts}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
