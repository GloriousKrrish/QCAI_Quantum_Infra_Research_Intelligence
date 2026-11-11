import React, { useState, useEffect } from "react";
import {
  Database,
  Search,
  Filter,
  Trash2,
  FileText,
  RotateCcw,
  CheckCircle2,
  AlertCircle,
  ExternalLink,
  ShieldCheck,
  Eye,
} from "lucide-react";
import {
  fetchBenchmarkExperiments,
  fetchBenchmarkExperiment,
  deleteBenchmarkExperiment,
  type BenchmarkExperimentRecord,
} from "../../../lib/api";

interface ExperimentRegistrySectionProps {
  onViewReport: (experimentId: string) => void;
}

export const ExperimentRegistrySection: React.FC<ExperimentRegistrySectionProps> = ({
  onViewReport,
}) => {
  const [experiments, setExperiments] = useState<BenchmarkExperimentRecord[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [filterType, setFilterType] = useState<string>("");
  const [selectedExperiment, setSelectedExperiment] = useState<any | null>(null);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const loadList = async () => {
    setLoading(true);
    try {
      const data = await fetchBenchmarkExperiments(50, filterType || undefined);
      setExperiments(data);
    } catch (err) {
      console.error("Failed to load experiments:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadList();
  }, [filterType]);

  const handleDelete = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!window.confirm(`Delete experiment ${id}?`)) return;
    try {
      await deleteBenchmarkExperiment(id);
      setStatusMsg(`Experiment ${id} deleted.`);
      loadList();
    } catch (err) {
      console.error("Delete failed:", err);
    }
  };

  const handleInspect = async (id: string) => {
    try {
      const full = await fetchBenchmarkExperiment(id);
      setSelectedExperiment(full);
    } catch (err) {
      console.error("Failed to inspect experiment:", err);
    }
  };

  return (
    <div className="space-y-6">
      {/* ── Registry Header ──────────────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Database className="h-5 w-5 text-blue-600" />
              Persistent Benchmark Experiment Registry
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Disk-backed experiment ledger preserved across backend restarts with deterministic 64-character SHA-256 reproducibility hashes.
            </p>
          </div>
          <button
            onClick={loadList}
            disabled={loading}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs transition-colors self-start sm:self-auto cursor-pointer"
          >
            <RotateCcw className={`h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`} />
            Refresh Ledger
          </button>
        </div>

        {statusMsg && (
          <div className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-800">
            <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-600" />
            <span>{statusMsg}</span>
          </div>
        )}

        {/* Filter Controls */}
        <div className="flex flex-wrap items-center gap-3 text-xs">
          <div className="flex items-center gap-1.5">
            <Filter className="h-3.5 w-3.5 text-slate-400" />
            <span className="font-semibold text-slate-600">Filter by Problem:</span>
          </div>
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value)}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-slate-700 font-medium"
          >
            <option value="">All Problem Types</option>
            <option value="max_cut">Max-Cut</option>
            <option value="portfolio">Pune Land Portfolio</option>
            <option value="facility_location">Facility Location</option>
            <option value="knapsack">Knapsack</option>
          </select>
          <span className="text-[11px] text-slate-400 ml-auto font-mono">
            {experiments.length} Records in Ledger
          </span>
        </div>
      </div>

      {/* ── Experiment Ledger Table ───────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-[11px] font-bold text-slate-600">
                <th className="py-2.5 px-3">Experiment ID</th>
                <th className="py-2.5 px-2">Type</th>
                <th className="py-2.5 px-2">Problem</th>
                <th className="py-2.5 px-2 text-right">Variables</th>
                <th className="py-2.5 px-2">Best Solver</th>
                <th className="py-2.5 px-2 font-mono">SHA-256 Fingerprint</th>
                <th className="py-2.5 px-2">Saved At</th>
                <th className="py-2.5 px-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {experiments.length === 0 ? (
                <tr>
                  <td colSpan={8} className="py-8 text-center text-slate-400">
                    No benchmark experiments recorded in ledger yet. Run a comparison to persist.
                  </td>
                </tr>
              ) : (
                experiments.map((exp) => (
                  <tr key={exp.experiment_id} className="hover:bg-slate-50/80">
                    <td className="py-2.5 px-3 font-mono font-bold text-blue-600">
                      {exp.experiment_id}
                    </td>
                    <td className="py-2.5 px-2 capitalize text-slate-700">
                      {exp.benchmark_type.replace(/_/g, " ")}
                    </td>
                    <td className="py-2.5 px-2 font-medium text-slate-800">
                      {exp.problem_type}
                    </td>
                    <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                      {exp.num_variables ?? "—"}
                    </td>
                    <td className="py-2.5 px-2 font-medium text-slate-900 truncate max-w-[120px]">
                      {exp.best_solver}
                    </td>
                    <td className="py-2.5 px-2 font-mono text-[10px] text-slate-500">
                      {exp.reproducibility_hash ? `${exp.reproducibility_hash.substring(0, 16)}...` : "—"}
                    </td>
                    <td className="py-2.5 px-2 text-[11px] text-slate-500 font-mono">
                      {exp.saved_at ? exp.saved_at.replace("T", " ").replace("Z", "") : "—"}
                    </td>
                    <td className="py-2.5 px-3 text-right">
                      <div className="flex items-center justify-end gap-1.5">
                        <button
                          onClick={() => handleInspect(exp.experiment_id)}
                          title="Inspect JSON Data"
                          className="p-1 rounded hover:bg-slate-100 text-slate-600 hover:text-blue-600 transition-colors"
                        >
                          <Eye className="h-3.5 w-3.5" />
                        </button>
                        <button
                          onClick={() => onViewReport(exp.experiment_id)}
                          title="Generate Markdown Report"
                          className="p-1 rounded hover:bg-blue-50 text-blue-600 transition-colors"
                        >
                          <FileText className="h-3.5 w-3.5" />
                        </button>
                        <button
                          onClick={(e) => handleDelete(exp.experiment_id, e)}
                          title="Delete Record"
                          className="p-1 rounded hover:bg-rose-50 text-rose-500 transition-colors"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* ── Inspect JSON Slide-Over / Modal ───────────────────────────────── */}
      {selectedExperiment && (
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between border-b border-slate-100 pb-3">
            <div>
              <h4 className="text-sm font-bold text-slate-900 font-mono">
                Experiment Payload: {selectedExperiment.experiment_id}
              </h4>
              <p className="text-[11px] text-slate-500 font-mono">
                SHA-256: {selectedExperiment.reproducibility_hash}
              </p>
            </div>
            <button
              onClick={() => setSelectedExperiment(null)}
              className="text-xs text-slate-500 hover:text-slate-800 font-bold"
            >
              Close
            </button>
          </div>
          <pre className="max-h-96 overflow-auto rounded-xl bg-slate-900 p-4 font-mono text-xs text-slate-100">
            {JSON.stringify(selectedExperiment, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
};
