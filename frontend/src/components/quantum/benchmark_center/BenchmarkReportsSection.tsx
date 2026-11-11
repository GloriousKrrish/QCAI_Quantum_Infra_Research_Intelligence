import React, { useState, useEffect } from "react";
import {
  FileText,
  Download,
  Copy,
  CheckCircle2,
  Printer,
  RotateCcw,
  ShieldCheck,
  Database,
} from "lucide-react";
import {
  fetchBenchmarkExperiments,
  fetchBenchmarkReportMarkdown,
  type BenchmarkExperimentRecord,
} from "../../../lib/api";

interface BenchmarkReportsSectionProps {
  initialExperimentId?: string;
}

export const BenchmarkReportsSection: React.FC<BenchmarkReportsSectionProps> = ({
  initialExperimentId,
}) => {
  const [experiments, setExperiments] = useState<BenchmarkExperimentRecord[]>([]);
  const [selectedExpId, setSelectedExpId] = useState<string>(initialExperimentId || "");
  const [reportMarkdown, setReportMarkdown] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [copied, setCopied] = useState<boolean>(false);

  useEffect(() => {
    fetchBenchmarkExperiments(50).then((list) => {
      setExperiments(list);
      if (!selectedExpId && list.length > 0) {
        setSelectedExpId(list[0].experiment_id);
      }
    });
  }, []);

  useEffect(() => {
    if (!selectedExpId) return;
    setLoading(true);
    fetchBenchmarkReportMarkdown(selectedExpId)
      .then((res) => {
        setReportMarkdown(res.markdown);
      })
      .catch((err) => {
        console.error("Report fetch error:", err);
        setReportMarkdown(`# Error\nFailed to load report for experiment \`${selectedExpId}\`.`);
      })
      .finally(() => setLoading(false));
  }, [selectedExpId]);

  const handleCopy = () => {
    navigator.clipboard.writeText(reportMarkdown);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    const blob = new Blob([reportMarkdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `BENCHMARK_REPORT_${selectedExpId || "EXPERIMENT"}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      {/* ── Report Selector Header ────────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <FileText className="h-5 w-5 text-blue-600" />
              Scientific Benchmark Publication Reports
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Exportable, peer-review-grade scientific reports with execution telemetry, solver comparative matrices, and SHA-256 reproducibility hashes.
            </p>
          </div>

          <div className="flex items-center gap-2 self-start sm:self-auto">
            <button
              onClick={handleCopy}
              className="flex items-center gap-1.5 px-3 py-2 rounded-xl border border-slate-200 bg-white hover:bg-slate-50 text-xs font-bold text-slate-700 transition-colors shadow-2xs"
            >
              {copied ? (
                <>
                  <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" /> Copied!
                </>
              ) : (
                <>
                  <Copy className="h-3.5 w-3.5" /> Copy Markdown
                </>
              )}
            </button>
            <button
              onClick={handleDownload}
              className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-xs font-bold text-white transition-colors shadow-2xs"
            >
              <Download className="h-3.5 w-3.5" /> Download .md
            </button>
          </div>
        </div>

        {/* Experiment Selector Dropdown */}
        <div className="flex flex-wrap items-center gap-3 text-xs pt-1 border-t border-slate-100">
          <span className="font-semibold text-slate-600">Select Experiment to Report:</span>
          <select
            value={selectedExpId}
            onChange={(e) => setSelectedExpId(e.target.value)}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-slate-800 font-mono text-xs font-medium focus:outline-blue-500"
          >
            {experiments.map((exp) => (
              <option key={exp.experiment_id} value={exp.experiment_id}>
                {exp.experiment_id} — {exp.problem_type} ({exp.num_variables} vars, Best: {exp.best_solver})
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* ── Rendered Markdown Document ─────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-xs">
        {loading ? (
          <div className="py-12 flex flex-col items-center justify-center text-slate-400 gap-2">
            <RotateCcw className="h-6 w-6 animate-spin text-blue-600" />
            <span className="text-xs">Generating Scientific Report...</span>
          </div>
        ) : (
          <div className="prose prose-slate max-w-none text-xs font-sans leading-relaxed">
            <pre className="whitespace-pre-wrap font-sans bg-transparent p-0 text-slate-800 border-none">
              {reportMarkdown}
            </pre>
          </div>
        )}
      </div>
    </div>
  );
};
