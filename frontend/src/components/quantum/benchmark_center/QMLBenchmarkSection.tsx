import React, { useState, useEffect } from "react";
import {
  Play,
  RotateCcw,
  Activity,
  BrainCircuit,
  Cpu,
  ShieldCheck,
  AlertCircle,
  FileText,
  Target,
  Zap,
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
import {
  runQMLComparison,
  fetchBenchmarkQMLDatasets,
  type QMLBenchmarkResponse,
  type BenchmarkQMLDataset,
} from "../../../lib/api";

interface QMLBenchmarkSectionProps {
  onViewReport?: (experimentId: string) => void;
}

export const QMLBenchmarkSection: React.FC<QMLBenchmarkSectionProps> = ({
  onViewReport,
}) => {
  const [datasets, setDatasets] = useState<BenchmarkQMLDataset[]>([]);
  const [selectedDataset, setSelectedDataset] = useState<string>("iris_binary");
  const [testSplit, setTestSplit] = useState<number>(0.25);
  const [seed, setSeed] = useState<number>(42);

  const [isRunning, setIsRunning] = useState<boolean>(false);
  const [qmlResult, setQmlResult] = useState<QMLBenchmarkResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    fetchBenchmarkQMLDatasets()
      .then(setDatasets)
      .catch(() => {});
  }, []);

  const handleExecute = async () => {
    setIsRunning(true);
    setErrorMsg(null);
    try {
      const res = await runQMLComparison({
        dataset_id: selectedDataset,
        test_size: testSplit,
        seed: seed,
      });
      setQmlResult(res);
    } catch (err: any) {
      console.error("QML benchmark error:", err);
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to execute QML benchmark.");
    } finally {
      setIsRunning(false);
    }
  };

  const chartData = (qmlResult?.models || []).map((m) => ({
    name: m.model_name.replace("Variational Quantum Classifier", "VQC").replace("Quantum Kernel SVM", "QSVM").replace("Classical SVM (RBF)", "SVM (RBF)"),
    accuracy: Math.round(m.test_accuracy * 100),
    trainLatency: Math.round(m.train_latency_ms),
    category: m.category,
    color: m.category.includes("Quantum") ? "#ec4899" : "#3b82f6",
  }));

  return (
    <div className="space-y-6">
      {/* ── Configuration Card ────────────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <BrainCircuit className="h-5 w-5 text-pink-600" />
              Quantum Machine Learning vs Classical ML Laboratory
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Empirically evaluate Variational Quantum Classifiers (VQC) and Quantum Kernel SVMs (QSVM) against Logistic Regression, Classical SVM, and Random Forest with strict zero data leakage.
            </p>
          </div>
          <button
            onClick={handleExecute}
            disabled={isRunning}
            className="flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-pink-600 hover:bg-pink-700 text-white font-bold text-xs shadow-xs transition-all disabled:opacity-50 self-start sm:self-auto cursor-pointer"
          >
            {isRunning ? (
              <>
                <RotateCcw className="h-4 w-4 animate-spin" />
                Training & Evaluating Models...
              </>
            ) : (
              <>
                <Play className="h-4 w-4 fill-current" />
                Run QML Benchmark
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
            <label className="block font-semibold text-slate-700 mb-1.5">Benchmark Dataset</label>
            <select
              value={selectedDataset}
              onChange={(e) => setSelectedDataset(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-slate-800 font-medium focus:outline-pink-500"
            >
              <option value="iris_binary">Iris Binary (Setosa vs Versicolor, 4Q)</option>
              <option value="two_moons">Two-Moons Non-Linear (2Q)</option>
              <option value="breast_cancer">Breast Cancer Diagnostic (4Q)</option>
              <option value="pune_land">Pune Land Development Suitability (4Q)</option>
            </select>
          </div>

          <div>
            <div className="flex justify-between font-semibold text-slate-700 mb-1.5">
              <span>Test Set Fraction</span>
              <span className="font-mono text-pink-600">{(testSplit * 100).toFixed(0)}% Test</span>
            </div>
            <input
              type="range"
              min={0.15}
              max={0.4}
              step={0.05}
              value={testSplit}
              onChange={(e) => setTestSplit(Number(e.target.value))}
              className="w-full accent-pink-600 cursor-pointer"
            />
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1.5">Reproducibility Seed</label>
            <input
              type="number"
              value={seed}
              onChange={(e) => setSeed(Number(e.target.value))}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-slate-800 font-medium font-mono"
            />
          </div>
        </div>
      </div>

      {/* ── Results View ──────────────────────────────────────────────────── */}
      {qmlResult && (
        <div className="space-y-6">
          {/* Integrity and Highlight Cards */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="rounded-2xl border border-emerald-200 bg-emerald-50/50 p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-800 flex items-center gap-1">
                <ShieldCheck className="h-3.5 w-3.5" /> Zero Data Leakage
              </span>
              <div className="text-base font-bold text-emerald-950 mt-1">
                Verified Independent Pipeline
              </div>
              <div className="text-[11px] text-emerald-800 mt-0.5">
                Train: {qmlResult.split_info.train_samples} | Test: {qmlResult.split_info.test_samples}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Highest Accuracy Model
              </span>
              <div className="text-base font-bold text-slate-900 mt-1 truncate">
                {qmlResult.best_accuracy_model}
              </div>
              <div className="text-[11px] text-slate-500 mt-0.5">
                Best generalization score
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Fastest Training
              </span>
              <div className="text-base font-bold text-slate-900 mt-1 truncate">
                {qmlResult.fastest_training_model}
              </div>
              <div className="text-[11px] text-slate-500 mt-0.5">
                Lowest fit wall-clock time
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Features / Quantum Qubits
              </span>
              <div className="text-xl font-black text-slate-900 mt-1 font-mono">
                {qmlResult.split_info.num_features} Qubits
              </div>
              <div className="text-[11px] text-slate-500 mt-0.5">
                Angle & ZZFeatureMap Encoding
              </div>
            </div>
          </div>

          {/* Model Performance Comparison Table */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
            <h4 className="text-sm font-bold text-slate-900">
              Machine Learning Benchmarking Table
            </h4>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-[11px] font-bold text-slate-600">
                    <th className="py-2.5 px-3">Model Architecture</th>
                    <th className="py-2.5 px-2">Category</th>
                    <th className="py-2.5 px-2 text-right">Test Accuracy</th>
                    <th className="py-2.5 px-2 text-right">Macro F1</th>
                    <th className="py-2.5 px-2 text-right">Train Latency (ms)</th>
                    <th className="py-2.5 px-2 text-right">Inference Latency (ms)</th>
                    <th className="py-2.5 px-2 text-right">Circuit Evals</th>
                    <th className="py-2.5 px-2 text-right">Qubits</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {qmlResult.models.map((m, idx) => (
                    <tr
                      key={idx}
                      className={
                        m.model_name === qmlResult.best_accuracy_model
                          ? "bg-pink-50/40 font-semibold"
                          : "hover:bg-slate-50/50"
                      }
                    >
                      <td className="py-2.5 px-3 font-medium text-slate-900">
                        {m.model_name}
                      </td>
                      <td className="py-2.5 px-2 text-slate-500">
                        <span
                          className={`px-1.5 py-0.5 rounded text-[10px] font-bold ${
                            m.category.includes("Quantum")
                              ? "bg-pink-100 text-pink-800"
                              : "bg-blue-100 text-blue-800"
                          }`}
                        >
                          {m.category.includes("Quantum") ? "Quantum (Aer)" : "Classical"}
                        </span>
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono font-bold text-slate-900">
                        {(m.test_accuracy * 100).toFixed(1)}%
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-700">
                        {(m.test_f1_macro * 100).toFixed(1)}%
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {m.train_latency_ms.toFixed(1)}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {m.inference_latency_ms.toFixed(2)}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {m.circuit_evaluations}
                      </td>
                      <td className="py-2.5 px-2 text-right font-mono text-slate-600">
                        {m.qubit_count || "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Comparative Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-1">
                Test Generalization Accuracy (%)
              </h4>
              <p className="text-[11px] text-slate-500 mb-4">
                Classification accuracy evaluated on isolated test folds.
              </p>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 40 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis dataKey="name" angle={-25} textAnchor="end" interval={0} tick={{ fontSize: 10, fill: "#64748b" }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 10, fill: "#64748b" }} />
                    <Tooltip formatter={(val: any) => [`${val}%`, "Test Accuracy"]} contentStyle={{ fontSize: 12, borderRadius: 8 }} />
                    <Bar dataKey="accuracy" radius={[4, 4, 0, 0]}>
                      {chartData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-1">
                Training Latency (ms)
              </h4>
              <p className="text-[11px] text-slate-500 mb-4">
                Total model fitting elapsed wall-clock time in milliseconds.
              </p>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData} margin={{ top: 10, right: 10, left: -10, bottom: 40 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis dataKey="name" angle={-25} textAnchor="end" interval={0} tick={{ fontSize: 10, fill: "#64748b" }} />
                    <YAxis tick={{ fontSize: 10, fill: "#64748b" }} />
                    <Tooltip formatter={(val: any) => [`${val} ms`, "Train Latency"]} contentStyle={{ fontSize: 12, borderRadius: 8 }} />
                    <Bar dataKey="trainLatency" fill="#ec4899" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
