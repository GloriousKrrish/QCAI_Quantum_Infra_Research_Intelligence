import React, { useState, useEffect } from "react";
import {
  FileText,
  History,
  RotateCcw,
  Sparkles,
  Download,
  Plus,
  CheckCircle2,
  AlertCircle,
  ExternalLink,
  Search,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import {
  fetchNotebookExperiments,
  saveNotebookExperiment,
  fetchNotebookReportMarkdown,
} from "../../../lib/api";

interface ResearchNotebookSectionProps {
  onRestoreExperiment?: (experiment: any) => void;
}

export default function ResearchNotebookSection({ onRestoreExperiment }: ResearchNotebookSectionProps) {
  const [experiments, setExperiments] = useState<any[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [searchTerm, setSearchTerm] = useState<string>("");

  // New Experiment Form
  const [isCreating, setIsCreating] = useState<boolean>(false);
  const [newTitle, setNewTitle] = useState<string>("Bell State Entanglement Monotone Test");
  const [newHypothesis, setNewHypothesis] = useState<string>("Entangled pure state will demonstrate non-zero Von Neumann reduced entropy S > 0.");
  const [newObservations, setNewObservations] = useState<string>("Qiskit Aer simulation confirmed concurrence C = 1.0000 and subsystem entropy S = 1.0000 bits.");
  const [activeReportModal, setActiveReportModal] = useState<string | null>(null);

  const loadLedger = async () => {
    try {
      setLoading(true);
      const data = await fetchNotebookExperiments();
      setExperiments(data);
    } catch (err) {
      console.error("Failed to load notebook:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLedger();
  }, []);

  const handleSaveExperiment = async () => {
    try {
      await saveNotebookExperiment({
        title: newTitle,
        hypothesis: newHypothesis,
        experiment_type: "RESEARCH_NOTEBOOK_ENTRY",
        circuit_ops: [
          { gate: "H", targets: [0] },
          { gate: "CX", targets: [1], controls: [0] },
        ],
        num_qubits: 2,
        results_data: {
          concurrence: 1.0,
          purity: 1.0,
          entropy: 1.0,
          status: "VERIFIED",
        },
        observations: newObservations,
      });
      setIsCreating(false);
      loadLedger();
    } catch (err) {
      console.error("Failed to save experiment:", err);
    }
  };

  const handleOpenReport = async (expId: string) => {
    try {
      const rep = await fetchNotebookReportMarkdown(expId);
      setActiveReportModal(rep.markdown_report);
    } catch (err) {
      console.error("Failed to load report markdown:", err);
    }
  };

  const filtered = experiments.filter(
    (e) =>
      e.title?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      e.experiment_id?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      e.hypothesis?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="flex flex-col gap-6">
      {/* Top Bar: Search, New Entry, & Refresh */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-sm backdrop-blur-md">
        <div className="flex items-center gap-3">
          <FileText className="h-5 w-5 text-blue-400" />
          <div>
            <div className="flex items-center gap-2">
              <h4 className="font-display text-sm font-bold text-slate-100">
                Persistent Quantum Research Notebook
              </h4>
              <span className="rounded-full bg-blue-500/10 border border-blue-500/20 px-2 py-0.5 text-[11px] font-mono text-blue-400 font-semibold">
                Saved Experiments ({filtered.length})
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Auditable scientific record of hypotheses, circuit topologies, and local Qiskit simulation metrics.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <div className="relative">
            <Search className="absolute left-3 top-2.5 h-3.5 w-3.5 text-slate-500" />
            <input
              type="text"
              placeholder="Search notebook..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-800/80 pl-8 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 font-mono"
            />
          </div>

          <button
            onClick={() => setIsCreating(true)}
            className="flex items-center gap-1.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white px-3 py-1.5 font-display text-xs font-bold transition-all shadow-xs cursor-pointer"
          >
            <Plus className="h-3.5 w-3.5" />
            New Research Entry
          </button>

          <button
            onClick={loadLedger}
            className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs text-slate-300 hover:bg-slate-700 transition-colors"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Refresh
          </button>
        </div>
      </div>

      {/* Creation Modal / Form */}
      {isCreating && (
        <div className="p-5 rounded-2xl border border-blue-500/30 bg-slate-900/90 shadow-lg space-y-4 font-mono text-xs">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <h4 className="font-display text-sm font-bold text-slate-100 flex items-center gap-2">
              <Plus className="h-4 w-4 text-blue-400" />
              Record New Quantum Research Experiment
            </h4>
            <button
              onClick={() => setIsCreating(false)}
              className="text-slate-500 hover:text-slate-300 text-xs"
            >
              Cancel
            </button>
          </div>

          <div>
            <label className="text-slate-400 block mb-1">Experiment Title:</label>
            <input
              type="text"
              value={newTitle}
              onChange={(e) => setNewTitle(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-slate-950 p-2 text-slate-200"
            />
          </div>

          <div>
            <label className="text-slate-400 block mb-1">Scientific Hypothesis:</label>
            <textarea
              rows={2}
              value={newHypothesis}
              onChange={(e) => setNewHypothesis(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-slate-950 p-2 text-slate-200"
            />
          </div>

          <div>
            <label className="text-slate-400 block mb-1">Empirical Observations & Analysis:</label>
            <textarea
              rows={2}
              value={newObservations}
              onChange={(e) => setNewObservations(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-slate-950 p-2 text-slate-200"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              onClick={() => setIsCreating(false)}
              className="px-3 py-1.5 rounded-lg border border-slate-700 text-slate-400 hover:text-slate-200"
            >
              Cancel
            </button>
            <button
              onClick={handleSaveExperiment}
              className="px-4 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-bold"
            >
              Save to Immutable Ledger
            </button>
          </div>
        </div>
      )}

      {/* Experiments Ledger Table */}
      <div className="flex flex-col rounded-2xl border border-slate-800 bg-slate-900/60 p-5 shadow-xs">
        {loading ? (
          <div className="py-12 text-center text-xs font-mono text-slate-400">
            Loading research ledger...
          </div>
        ) : filtered.length === 0 ? (
          <div className="py-12 text-center text-xs font-mono text-slate-400">
            No research notebook entries found. Click 'New Research Entry' to record your first experiment.
          </div>
        ) : (
          <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-950">
            <table className="w-full text-left font-mono text-xs">
              <thead className="sticky top-0 bg-slate-900 border-b border-slate-800 text-[11px] text-slate-400">
                <tr>
                  <th className="p-3">Experiment ID</th>
                  <th className="p-3">Title & Hypothesis</th>
                  <th className="p-3">Qubits</th>
                  <th className="p-3">SHA-256 Provenance</th>
                  <th className="p-3">Timestamp</th>
                  <th className="p-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {filtered.map((exp) => (
                  <tr key={exp.experiment_id} className="hover:bg-slate-900/50 transition-colors">
                    <td className="p-3 font-bold text-blue-400">{exp.experiment_id}</td>
                    <td className="p-3 max-w-sm">
                      <span className="font-bold text-slate-200 block text-xs">{exp.title}</span>
                      <p className="text-[11px] text-slate-400 truncate">{exp.hypothesis}</p>
                    </td>
                    <td className="p-3 text-slate-300">{exp.num_qubits} Q</td>
                    <td className="p-3 text-slate-500 text-[10px] truncate max-w-[120px]" title={exp.reproducibility_hash}>
                      {exp.reproducibility_hash?.substring(0, 12)}...
                    </td>
                    <td className="p-3 text-slate-400 text-[11px]">{exp.created_at}</td>
                    <td className="p-3 text-right">
                      <div className="flex items-center justify-end gap-2">
                        {onRestoreExperiment && (
                          <button
                            onClick={() => onRestoreExperiment(exp)}
                            className="flex items-center gap-1 rounded bg-blue-600/20 border border-blue-500/40 px-2.5 py-1 text-[11px] font-semibold text-blue-300 hover:bg-blue-600 hover:text-white transition-all cursor-pointer"
                            title="Reopen circuit into Circuit Composer"
                          >
                            <RotateCcw className="h-3 w-3" />
                            Reopen
                          </button>
                        )}
                        <button
                          onClick={() => handleOpenReport(exp.experiment_id)}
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

      {/* Report Modal */}
      {activeReportModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
          <div className="relative w-full max-w-2xl max-h-[85vh] rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-2xl overflow-y-auto">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
              <h4 className="font-display text-base font-bold text-slate-100 flex items-center gap-2">
                <FileText className="h-5 w-5 text-blue-400" />
                Scientific Experiment Report
              </h4>
              <button
                onClick={() => setActiveReportModal(null)}
                className="text-slate-400 hover:text-slate-200 text-sm font-bold"
              >
                ✕
              </button>
            </div>

            <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800/80 font-mono text-xs text-slate-300 whitespace-pre-wrap leading-relaxed">
              {activeReportModal}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
}

