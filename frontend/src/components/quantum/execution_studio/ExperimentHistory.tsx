import React, { useState, useEffect } from "react";
import {
  History,
  FileText,
  Download,
  RotateCcw,
  Sparkles,
  CheckCircle2,
  Cpu,
  Search,
  ExternalLink,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import { fetchStudioExperiments, fetchStudioExperimentMarkdownReport } from "../../../lib/api";

interface ExperimentHistoryProps {
  onReloadExperiment?: (experimentId: string) => void;
}

export default function ExperimentHistory({ onReloadExperiment }: ExperimentHistoryProps) {
  const [experiments, setExperiments] = useState<any[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [searchTerm, setSearchTerm] = useState<string>("");
  const [reportModalContent, setReportModalContent] = useState<string | null>(null);

  const loadLedger = async () => {
    try {
      setLoading(true);
      const data = await fetchStudioExperiments();
      setExperiments(data);
    } catch (err) {
      console.error("Failed to load experiment history:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLedger();
  }, []);

  const handleViewReport = async (executionId: string) => {
    try {
      const rep = await fetchStudioExperimentMarkdownReport(executionId);
      setReportModalContent(rep.markdown_report);
    } catch (err) {
      console.error("Failed to load report:", err);
    }
  };

  const filtered = experiments.filter((e) =>
    e.problem_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    e.experiment_id.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="flex flex-col gap-6">
      {/* Top Header & Search */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-800 bg-slate-900/90 p-4 shadow-sm backdrop-blur-md">
        <div className="flex items-center gap-3">
          <History className="h-5 w-5 text-blue-400" />
          <div>
            <div className="flex items-center gap-2">
              <h4 className="font-display text-sm font-bold text-slate-100">
                Immutable Quantum Experiment Reproducibility Ledger
              </h4>
              <span className="rounded-full bg-blue-500/10 border border-blue-500/20 px-2 py-0.5 text-[11px] font-mono text-blue-400 font-semibold">
                Saved Experiments ({filtered.length})
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Audit trail of all executed quantum circuits, mathematical formulations, and parameters.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <div className="relative">
            <Search className="absolute left-3 top-2.5 h-3.5 w-3.5 text-slate-500" />
            <input
              type="text"
              placeholder="Search experiments..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-800/80 pl-8 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-hidden focus:border-blue-500 font-mono"
            />
          </div>

          <button
            onClick={loadLedger}
            className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs text-slate-300 hover:bg-slate-700 transition-colors"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Refresh
          </button>
        </div>
      </div>

      {/* Ledger Table */}
      <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
        {loading ? (
          <div className="py-12 text-center text-xs font-mono text-slate-400">
            Loading reproducibility ledger...
          </div>
        ) : filtered.length === 0 ? (
          <div className="py-12 text-center text-xs font-mono text-slate-400">
            No experiment records found in session ledger.
          </div>
        ) : (
          <div className="overflow-x-auto rounded-lg border border-slate-800 bg-slate-950">
            <table className="w-full text-left font-mono text-xs">
              <thead className="sticky top-0 bg-slate-900 border-b border-slate-800 text-[11px] text-slate-400">
                <tr>
                  <th className="p-3">Execution ID</th>
                  <th className="p-3">Problem / Domain</th>
                  <th className="p-3">Best Objective</th>
                  <th className="p-3">Runtime</th>
                  <th className="p-3">Feasible</th>
                  <th className="p-3">SHA-256 Hash</th>
                  <th className="p-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {filtered.map((exp) => (
                  <tr key={exp.experiment_id} className="hover:bg-slate-900/50 transition-colors">
                    <td className="p-3 font-bold text-blue-400">{exp.experiment_id}</td>
                    <td className="p-3 text-slate-200">{exp.problem_name}</td>
                    <td className="p-3 text-emerald-400 font-semibold">{exp.best_objective.toFixed(4)}</td>
                    <td className="p-3 text-slate-400">{exp.runtime_total_ms.toFixed(1)} ms</td>
                    <td className="p-3">
                      <span
                        className={cn(
                          "rounded px-2 py-0.5 text-[10px] font-bold border",
                          exp.is_feasible
                            ? "bg-emerald-500/10 border-emerald-500/20 text-emerald-400"
                            : "bg-rose-500/10 border-rose-500/20 text-rose-400"
                        )}
                      >
                        {exp.is_feasible ? "FEASIBLE" : "UNCONFIRMED"}
                      </span>
                    </td>
                    <td className="p-3 text-slate-500 text-[10px] truncate max-w-[120px]" title={exp.reproducibility_hash}>
                      {exp.reproducibility_hash.substring(0, 12)}...
                    </td>
                    <td className="p-3 text-right">
                      <div className="flex items-center justify-end gap-2">
                        {onReloadExperiment && (
                          <button
                            onClick={() => onReloadExperiment(exp.experiment_id)}
                            className="flex items-center gap-1 rounded bg-blue-600/20 border border-blue-500/40 px-2.5 py-1 text-[11px] font-semibold text-blue-300 hover:bg-blue-600 hover:text-white transition-all shadow-xs cursor-pointer"
                            title="Restore full circuit, measurements, and state into the Studio"
                          >
                            <RotateCcw className="h-3 w-3" />
                            Reopen
                          </button>
                        )}
                        <button
                          onClick={() => handleViewReport(exp.experiment_id)}
                          className="rounded bg-slate-800 border border-slate-700 px-2.5 py-1 text-[11px] text-slate-300 hover:bg-slate-700 hover:text-white transition-colors cursor-pointer"
                        >
                          Report
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Markdown Report Modal */}
      {reportModalContent && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-xs">
          <div className="flex max-h-[85vh] w-full max-w-3xl flex-col rounded-2xl border border-slate-700 bg-slate-900 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-800 px-6 py-4">
              <div className="flex items-center gap-2">
                <FileText className="h-5 w-5 text-blue-400" />
                <h3 className="font-display font-bold text-slate-100">
                  Scientific Experiment Reproducibility Audit Report
                </h3>
              </div>
              <button
                onClick={() => setReportModalContent(null)}
                className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-slate-200"
              >
                ✕
              </button>
            </div>
            <div className="overflow-y-auto p-6 font-mono text-xs text-slate-300 bg-slate-950/60 leading-relaxed">
              <pre className="whitespace-pre-wrap">{reportModalContent}</pre>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
