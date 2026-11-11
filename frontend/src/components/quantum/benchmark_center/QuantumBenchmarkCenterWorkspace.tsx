import React, { useState } from "react";
import {
  BarChart3,
  Sliders,
  Sparkles,
  BrainCircuit,
  Layers,
  Zap,
  Activity,
  Database,
  FileText,
  Cpu,
  ArrowRight,
  ShieldCheck,
  CheckCircle2,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import { OverviewSection } from "./OverviewSection";
import { AlgorithmComparisonSection } from "./AlgorithmComparisonSection";
import { QAOAOptimizationSection } from "./QAOAOptimizationSection";
import { VQEBenchmarkSection } from "./VQEBenchmarkSection";
import { QMLBenchmarkSection } from "./QMLBenchmarkSection";
import { CircuitScalingSection } from "./CircuitScalingSection";
import { NoiseBenchmarkSection } from "./NoiseBenchmarkSection";
import { StatisticalAnalysisSection } from "./StatisticalAnalysisSection";
import { ExperimentRegistrySection } from "./ExperimentRegistrySection";
import { BenchmarkReportsSection } from "./BenchmarkReportsSection";

export type BenchmarkSection =
  | "overview"
  | "comparison"
  | "qaoa_optimization"
  | "vqe_benchmark"
  | "qml_benchmark"
  | "circuit_scaling"
  | "noise_benchmark"
  | "statistical_analysis"
  | "experiment_registry"
  | "benchmark_reports";

interface QuantumBenchmarkCenterWorkspaceProps {
  onNavigateToStudio?: () => void;
  onNavigateToResearch?: () => void;
}

export const QuantumBenchmarkCenterWorkspace: React.FC<QuantumBenchmarkCenterWorkspaceProps> = ({
  onNavigateToStudio,
  onNavigateToResearch,
}) => {
  const [activeSection, setActiveSection] = useState<BenchmarkSection>("overview");
  const [quickProblemType, setQuickProblemType] = useState<string>("max_cut");
  const [activeReportExpId, setActiveReportExpId] = useState<string>("");

  const handleLaunchQuickBenchmark = (problemType: string) => {
    setQuickProblemType(problemType);
    setActiveSection("comparison");
  };

  const handleViewReport = (expId: string) => {
    setActiveReportExpId(expId);
    setActiveSection("benchmark_reports");
  };

  const navItems: Array<{ id: BenchmarkSection; label: string; icon: any; badge?: string }> = [
    { id: "overview", label: "Benchmark Overview", icon: BarChart3 },
    { id: "comparison", label: "Algorithm Comparison", icon: BarChart3, badge: "Flagship" },
    { id: "qaoa_optimization", label: "QAOA Depth Study", icon: Sliders },
    { id: "vqe_benchmark", label: "VQE vs Exact Eigensolvers", icon: Sparkles },
    { id: "qml_benchmark", label: "Quantum ML Benchmarks", icon: BrainCircuit },
    { id: "circuit_scaling", label: "Circuit Scaling Lab", icon: Layers },
    { id: "noise_benchmark", label: "Noise Benchmark Lab", icon: Zap },
    { id: "statistical_analysis", label: "Statistical Analysis", icon: Activity },
    { id: "experiment_registry", label: "Experiment Registry", icon: Database },
    { id: "benchmark_reports", label: "Benchmark Reports", icon: FileText },
  ];

  return (
    <div className="space-y-6">
      {/* ── Top Workspace Header ────────────────────────────────────────── */}
      <div className="rounded-3xl border border-slate-200/90 bg-white p-6 shadow-xs">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 mb-1.5">
              <span className="flex h-2.5 w-2.5 rounded-full bg-blue-600 animate-pulse" />
              <span className="font-mono text-[11px] font-bold uppercase tracking-wider text-blue-700 bg-blue-50 px-2 py-0.5 rounded-md border border-blue-200">
                Phase QX-04 • Quantum Benchmark Command Center
              </span>
            </div>
            <h2 className="text-xl sm:text-2xl font-black tracking-tight text-slate-900">
              Scientific Quantum & Classical Benchmark Center
            </h2>
            <p className="text-xs text-slate-500 mt-1 max-w-3xl leading-relaxed">
              Standardized, fair performance evaluations across QAOA, VQE, and QML vs exact classical baselines, MILP solvers, and heuristics on identical mathematical formulations with zero false quantum advantage claims.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2 text-xs">
            {onNavigateToStudio && (
              <button
                onClick={onNavigateToStudio}
                className="flex items-center gap-1.5 rounded-xl border border-slate-200 bg-slate-50 hover:bg-slate-100 px-3.5 py-2 font-bold text-slate-700 transition-colors shadow-2xs cursor-pointer"
              >
                <Cpu className="h-4 w-4 text-blue-600" />
                Execution Studio (QX-02)
              </button>
            )}
            {onNavigateToResearch && (
              <button
                onClick={onNavigateToResearch}
                className="flex items-center gap-1.5 rounded-xl border border-purple-200 bg-purple-50 hover:bg-purple-100 px-3.5 py-2 font-bold text-purple-700 transition-colors shadow-2xs cursor-pointer"
              >
                <Sparkles className="h-4 w-4 text-purple-600" />
                Research Lab (QX-03)
              </button>
            )}
          </div>
        </div>

        {/* ── Section Navigation Bar ──────────────────────────────────────── */}
        <div className="mt-6 flex flex-wrap gap-1.5 border-t border-slate-100 pt-4 overflow-x-auto text-xs font-bold">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeSection === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveSection(item.id)}
                className={cn(
                  "flex items-center gap-1.5 px-3.5 py-2 rounded-xl transition-all whitespace-nowrap cursor-pointer",
                  isActive
                    ? "bg-blue-600 text-white shadow-xs font-bold"
                    : "bg-slate-50/80 text-slate-700 hover:bg-slate-100 hover:text-slate-900"
                )}
              >
                <Icon className={cn("h-3.5 w-3.5", isActive ? "text-white" : "text-slate-500")} />
                <span>{item.label}</span>
                {item.badge && (
                  <span
                    className={cn(
                      "ml-1 text-[9px] px-1.5 py-0.2 rounded-full uppercase font-black",
                      isActive ? "bg-white/20 text-white" : "bg-blue-100 text-blue-700"
                    )}
                  >
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </div>

      {/* ── Active Section Content ────────────────────────────────────────── */}
      <div>
        {activeSection === "overview" && (
          <OverviewSection
            onSelectSection={(secId) => setActiveSection(secId as BenchmarkSection)}
            onLaunchQuickBenchmark={handleLaunchQuickBenchmark}
          />
        )}

        {activeSection === "comparison" && (
          <AlgorithmComparisonSection
            initialProblemType={quickProblemType}
            onViewReport={handleViewReport}
          />
        )}

        {activeSection === "qaoa_optimization" && (
          <QAOAOptimizationSection onViewReport={handleViewReport} />
        )}

        {activeSection === "vqe_benchmark" && (
          <VQEBenchmarkSection onViewReport={handleViewReport} />
        )}

        {activeSection === "qml_benchmark" && (
          <QMLBenchmarkSection onViewReport={handleViewReport} />
        )}

        {activeSection === "circuit_scaling" && <CircuitScalingSection />}

        {activeSection === "noise_benchmark" && <NoiseBenchmarkSection />}

        {activeSection === "statistical_analysis" && <StatisticalAnalysisSection />}

        {activeSection === "experiment_registry" && (
          <ExperimentRegistrySection onViewReport={handleViewReport} />
        )}

        {activeSection === "benchmark_reports" && (
          <BenchmarkReportsSection initialExperimentId={activeReportExpId} />
        )}
      </div>
    </div>
  );
};

export default QuantumBenchmarkCenterWorkspace;
