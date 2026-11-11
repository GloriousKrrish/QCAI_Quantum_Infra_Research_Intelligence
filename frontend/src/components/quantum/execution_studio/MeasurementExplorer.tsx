import React, { useState } from "react";
import {
  BarChart3,
  Download,
  Copy,
  Check,
  CheckCircle2,
  AlertCircle,
  HelpCircle,
  Layers,
  ArrowUpDown,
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
} from "recharts";
import { cn } from "../../../lib/utils";
import type { MeasurementAnalysisSchema, MeasurementOutcomeEntry } from "../../../lib/api";

interface MeasurementExplorerProps {
  measurementData: MeasurementAnalysisSchema;
}

export default function MeasurementExplorer({ measurementData }: MeasurementExplorerProps) {
  const [copiedRaw, setCopiedRaw] = useState<boolean>(false);
  const distribution = measurementData.distribution || [];
  const rawCounts = measurementData.raw_counts || {};

  const handleCopyRawJson = () => {
    navigator.clipboard.writeText(JSON.stringify(rawCounts, null, 2));
    setCopiedRaw(true);
    setTimeout(() => setCopiedRaw(false), 2000);
  };

  const handleDownloadCsv = () => {
    const csvRows = ["bitstring,count,probability,energy,is_feasible"];
    distribution.forEach((d) => {
      csvRows.push(`${d.bitstring},${d.count},${d.probability},${d.energy},${d.is_feasible}`);
    });
    const blob = new Blob([csvRows.join("\n")], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `measurement_counts_${measurementData.total_shots}_shots.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="flex flex-col gap-6">
      {/* Key Measurement Metrics Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3">
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-3.5 shadow-xs font-mono">
          <span className="text-[11px] text-slate-400">Total Projective Shots</span>
          <p className="text-lg font-bold text-slate-100 mt-0.5">{measurementData.total_shots}</p>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-3.5 shadow-xs font-mono">
          <span className="text-[11px] text-slate-400">Unique Bitstrings</span>
          <p className="text-lg font-bold text-blue-400 mt-0.5">{measurementData.unique_outcomes}</p>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-3.5 shadow-xs font-mono">
          <span className="text-[11px] text-slate-400">Most Frequent Outcome</span>
          <p className="text-lg font-bold text-emerald-400 mt-0.5 truncate">
            {measurementData.most_frequent_outcome}
          </p>
          <span className="text-[10px] text-slate-500">
            {(measurementData.most_frequent_probability * 100).toFixed(1)}% probability
          </span>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-3.5 shadow-xs font-mono">
          <span className="text-[11px] text-slate-400">Best Feasible Solution</span>
          <p className="text-lg font-bold text-purple-400 mt-0.5 truncate">
            {measurementData.best_feasible_outcome || measurementData.best_measured_outcome}
          </p>
          <span className="text-[10px] text-slate-500">
            Energy: {measurementData.best_feasible_energy ?? measurementData.best_measured_energy}
          </span>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-3.5 shadow-xs font-mono">
          <span className="text-[11px] text-slate-400">Feasibility Rate</span>
          <p className="text-lg font-bold text-emerald-400 mt-0.5">
            {measurementData.feasibility_percentage.toFixed(1)}%
          </p>
          <span className="text-[10px] text-slate-500">
            Infeasible: {measurementData.infeasible_percentage.toFixed(1)}%
          </span>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-3.5 shadow-xs font-mono">
          <span className="text-[11px] text-slate-400">Ground State Prob</span>
          <p className="text-lg font-bold text-blue-400 mt-0.5">
            {measurementData.ground_state_probability !== null && measurementData.ground_state_probability !== undefined
              ? `${(measurementData.ground_state_probability * 100).toFixed(1)}%`
              : "N/A"}
          </p>
          <span className="text-[10px] text-slate-500">Target optimum overlap</span>
        </div>
      </div>

      {/* Main Histogram Chart (matching Qiskit / scientific probabilities chart style) */}
      <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
        <div className="flex flex-wrap items-center justify-between gap-4 mb-4">
          <div>
            <h4 className="font-display text-sm font-bold text-slate-100 flex items-center gap-2">
              <BarChart3 className="h-4 w-4 text-blue-400" />
              Measurement Probability Distribution (Computational Basis Outcomes)
            </h4>
            <p className="text-xs text-slate-400 mt-0.5">
              Empirical probabilities from projective measurement shots on Qiskit Aer simulator.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handleCopyRawJson}
              className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs text-slate-300 hover:bg-slate-700 transition-colors"
            >
              {copiedRaw ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
              {copiedRaw ? "Copied" : "Copy Raw Counts"}
            </button>
            <button
              onClick={handleDownloadCsv}
              className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs text-slate-300 hover:bg-slate-700 transition-colors"
            >
              <Download className="h-3.5 w-3.5 text-blue-400" />
              Download CSV
            </button>
          </div>
        </div>

        {/* Bar Chart Container */}
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={distribution} margin={{ top: 20, right: 30, left: 10, bottom: 40 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis
                dataKey="bitstring"
                stroke="#64748b"
                interval={0}
                angle={-45}
                textAnchor="end"
                tick={{ fill: "#94a3b8", fontSize: 11, fontFamily: "monospace" }}
              />
              <YAxis
                stroke="#64748b"
                tick={{ fill: "#64748b", fontSize: 11 }}
                domain={[0, "auto"]}
                label={{ value: "Probabilities", angle: -90, position: "insideLeft", fill: "#64748b", fontSize: 12 }}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#0f172a",
                  borderColor: "#334155",
                  borderRadius: "0.5rem",
                  fontSize: "12px",
                  color: "#f8fafc",
                }}
                formatter={(val: any, name: any, item: any) => [
                  `${(Number(val) * 100).toFixed(2)}% (${item.payload.count} shots, E=${item.payload.energy})`,
                  "Probability",
                ]}
              />
              <Bar dataKey="probability" radius={[4, 4, 0, 0]}>
                {distribution.map((entry, index) => {
                  let fillColor = "#3b82f6"; // standard blue
                  if (entry.bitstring === measurementData.best_measured_outcome) {
                    fillColor = "#10b981"; // emerald for best
                  } else if (!entry.is_feasible) {
                    fillColor = "#f59e0b"; // amber for infeasible
                  }
                  return <Cell key={`cell-${index}`} fill={fillColor} />;
                })}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Outcome Analysis Table */}
      <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
        <h4 className="font-display text-sm font-bold text-slate-100 mb-3 flex items-center justify-between">
          <span>Measured Bitstrings & Solution Decoding Table</span>
          <span className="text-xs font-mono text-slate-400">
            Top {distribution.length} Outcomes
          </span>
        </h4>
        <div className="overflow-y-auto max-h-64 rounded-lg border border-slate-800 bg-slate-950">
          <table className="w-full text-left font-mono text-xs">
            <thead className="sticky top-0 bg-slate-900 border-b border-slate-800 text-[11px] text-slate-400">
              <tr>
                <th className="p-2.5">Rank</th>
                <th className="p-2.5">Bitstring</th>
                <th className="p-2.5">Measurement Count</th>
                <th className="p-2.5">Probability</th>
                <th className="p-2.5">QUBO Objective / Energy</th>
                <th className="p-2.5 text-right">Feasibility Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {distribution.map((d) => (
                <tr
                  key={d.bitstring}
                  className={cn(
                    "hover:bg-slate-900/50 transition-colors",
                    d.bitstring === measurementData.best_measured_outcome && "bg-emerald-950/20"
                  )}
                >
                  <td className="p-2.5 font-bold text-slate-500">#{d.rank}</td>
                  <td className="p-2.5 font-bold text-blue-400">{d.bitstring}</td>
                  <td className="p-2.5 text-slate-200">{d.count} shots</td>
                  <td className="p-2.5 text-emerald-400 font-semibold">
                    {(d.probability * 100).toFixed(2)}%
                  </td>
                  <td className="p-2.5 text-slate-300">{d.energy.toFixed(3)}</td>
                  <td className="p-2.5 text-right">
                    <span
                      className={cn(
                        "rounded px-2 py-0.5 text-[10px] font-bold border",
                        d.is_feasible
                          ? "bg-emerald-500/10 border-emerald-500/20 text-emerald-400"
                          : "bg-rose-500/10 border-rose-500/20 text-rose-400"
                      )}
                    >
                      {d.is_feasible ? "FEASIBLE" : "INFEASIBLE"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
