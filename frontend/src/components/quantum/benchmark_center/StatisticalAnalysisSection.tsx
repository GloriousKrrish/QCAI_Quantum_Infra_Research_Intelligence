import React, { useState } from "react";
import {
  Play,
  RotateCcw,
  Activity,
  CheckCircle2,
  AlertCircle,
  FileText,
  ShieldCheck,
  TrendingUp,
} from "lucide-react";
import {
  runStatisticalAnalysis,
  type StatisticalAnalysisResponse,
} from "../../../lib/api";

export const StatisticalAnalysisSection: React.FC = () => {
  const [problemType, setProblemType] = useState<string>("max_cut");
  const [nVariables, setNVariables] = useState<number>(6);
  const [shots, setShots] = useState<number>(2048);

  const [isRunning, setIsRunning] = useState<boolean>(false);
  const [statResult, setStatResult] = useState<StatisticalAnalysisResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleExecute = async () => {
    setIsRunning(true);
    setErrorMsg(null);
    try {
      const res = await runStatisticalAnalysis({
        problem_type: problemType,
        n_variables: nVariables,
        seeds: [42, 123, 456, 789, 999],
        shots: shots,
        optimizer_name: "COBYLA",
      });
      setStatResult(res);
    } catch (err: any) {
      console.error("Statistical analysis error:", err);
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to execute statistical analysis.");
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* ── Configuration Card ────────────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Activity className="h-5 w-5 text-indigo-600" />
              Multi-Seed Statistical Significance & Hypothesis Testing
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Evaluate multi-run distributions across independent random seeds with Student's t 95% Confidence Intervals and paired Wilcoxon signed-rank tests.
            </p>
          </div>
          <button
            onClick={handleExecute}
            disabled={isRunning}
            className="flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs shadow-xs transition-all disabled:opacity-50 self-start sm:self-auto cursor-pointer"
          >
            {isRunning ? (
              <>
                <RotateCcw className="h-4 w-4 animate-spin" />
                Computing Multi-Seed Runs...
              </>
            ) : (
              <>
                <Play className="h-4 w-4 fill-current" />
                Run Statistical Evaluation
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
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-slate-800 font-medium focus:outline-indigo-500"
            >
              <option value="max_cut">Max-Cut Graph Partitioning</option>
              <option value="portfolio">Pune Real Estate Land Portfolio</option>
              <option value="facility_location">Facility Location (P-Median)</option>
            </select>
          </div>

          <div>
            <div className="flex justify-between font-semibold text-slate-700 mb-1.5">
              <span>Decision Variables (n)</span>
              <span className="font-mono text-indigo-600">{nVariables} Qubits</span>
            </div>
            <input
              type="range"
              min={3}
              max={8}
              value={nVariables}
              onChange={(e) => setNVariables(Number(e.target.value))}
              className="w-full accent-indigo-600 cursor-pointer"
            />
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1.5">Seeds Evaluated</label>
            <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-slate-700 font-mono text-xs">
              [42, 123, 456, 789, 999] (5 Seeds)
            </div>
          </div>
        </div>
      </div>

      {/* ── Statistical Results ───────────────────────────────────────────── */}
      {statResult && (
        <div className="space-y-6">
          {/* Summary Table */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
            <h4 className="text-sm font-bold text-slate-900">
              Parametric & Non-Parametric Summary Metrics (N=5 Seeds)
            </h4>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-[11px] font-bold text-slate-600">
                    <th className="py-2.5 px-3">Solver</th>
                    <th className="py-2.5 px-2 text-right">Runs</th>
                    <th className="py-2.5 px-2 text-right">Mean Energy</th>
                    <th className="py-2.5 px-2 text-right">Median</th>
                    <th className="py-2.5 px-2 text-right">Std Dev</th>
                    <th className="py-2.5 px-2 text-right">Min (Best)</th>
                    <th className="py-2.5 px-2 text-right">Max</th>
                    <th className="py-2.5 px-3 text-right">95% Confidence Interval</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {statResult.summaries.map((s, idx) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      <td className="py-2.5 px-3 font-medium text-slate-900">{s.solver_name}</td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">{s.count}</td>
                      <td className="py-2.5 px-2 text-right font-mono font-bold text-slate-900">
                        {s.mean !== undefined ? s.mean.toFixed(4) : "—"}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-700">
                        {s.median !== undefined ? s.median.toFixed(4) : "—"}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-500">
                        {s.std !== undefined ? `±${s.std.toFixed(4)}` : "—"}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-emerald-600 font-bold">
                        {s.min !== undefined ? s.min.toFixed(4) : "—"}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {s.max !== undefined ? s.max.toFixed(4) : "—"}
                      </td>
                      <td className="py-2.5 px-3 text-right font-mono text-indigo-700 font-bold">
                        {s.ci_95_low !== undefined && s.ci_95_high !== undefined
                          ? `[${s.ci_95_low.toFixed(4)}, ${s.ci_95_high.toFixed(4)}]`
                          : "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Paired Hypothesis Testing Card */}
          <div className="rounded-2xl border border-indigo-200 bg-indigo-50/50 p-6 shadow-xs space-y-4">
            <h4 className="text-sm font-bold text-indigo-950 uppercase tracking-wide">
              Paired Statistical Hypothesis Testing (QAOA vs Classical Solvers)
            </h4>
            <p className="text-xs text-indigo-800 leading-relaxed">
              Null Hypothesis (H₀): There is no statistically significant difference in expected energy between QAOA and classical heuristics. Significance threshold $\alpha = 0.05$.
            </p>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="p-4 rounded-xl bg-white border border-indigo-100 shadow-2xs space-y-1">
                <span className="text-[10px] font-bold uppercase text-slate-500">Paired Student's t-Test</span>
                <div className="text-base font-bold text-slate-900">
                  t = {statResult.paired_hypothesis_tests.paired_t_test?.t_statistic ?? "N/A"}, p = {statResult.paired_hypothesis_tests.paired_t_test?.p_value ?? "N/A"}
                </div>
                <div className="text-[11px] font-medium text-slate-600">
                  {statResult.paired_hypothesis_tests.paired_t_test?.is_statistically_significant ? (
                    <span className="text-emerald-600 font-bold">Statistically Significant (p &lt; 0.05)</span>
                  ) : (
                    <span className="text-slate-500">Not Statistically Significant (p ≥ 0.05)</span>
                  )}
                </div>
              </div>

              <div className="p-4 rounded-xl bg-white border border-indigo-100 shadow-2xs space-y-1">
                <span className="text-[10px] font-bold uppercase text-slate-500">Wilcoxon Signed-Rank Test</span>
                <div className="text-base font-bold text-slate-900">
                  W = {statResult.paired_hypothesis_tests.wilcoxon_signed_rank?.statistic ?? "N/A"}, p = {statResult.paired_hypothesis_tests.wilcoxon_signed_rank?.p_value ?? "N/A"}
                </div>
                <div className="text-[11px] font-medium text-slate-600">
                  {statResult.paired_hypothesis_tests.wilcoxon_signed_rank?.is_statistically_significant ? (
                    <span className="text-emerald-600 font-bold">Statistically Significant (p &lt; 0.05)</span>
                  ) : (
                    <span className="text-slate-500">Not Statistically Significant (p ≥ 0.05)</span>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
