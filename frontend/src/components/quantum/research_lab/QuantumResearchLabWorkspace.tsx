import React, { useState } from "react";
import {
  Cpu,
  Layers,
  Sparkles,
  BarChart3,
  Activity,
  Calculator,
  Compass,
  FileText,
  Zap,
  ShieldCheck,
  ArrowRight,
  Info,
} from "lucide-react";
import { cn } from "../../../lib/utils";
import CircuitComposerSection from "./CircuitComposerSection";
import GateLaboratorySection from "./GateLaboratorySection";
import StatePreparationSection from "./StatePreparationSection";
import SuperpositionExplorerSection from "./SuperpositionExplorerSection";
import EntanglementLabSection from "./EntanglementLabSection";
import MeasurementLabSection from "./MeasurementLabSection";
import AlgorithmPlaygroundSection from "./AlgorithmPlaygroundSection";
import ResearchNotebookSection from "./ResearchNotebookSection";

export type ResearchLabSection =
  | "composer"
  | "gates"
  | "state_prep"
  | "superposition"
  | "entanglement"
  | "measurement"
  | "algorithms"
  | "notebook";

interface QuantumResearchLabWorkspaceProps {
  onNavigateToStudio?: (presetId?: string, depthP?: number, studioParams?: any) => void;
}

export default function QuantumResearchLabWorkspace({ onNavigateToStudio }: QuantumResearchLabWorkspaceProps) {
  const [activeSection, setActiveSection] = useState<ResearchLabSection>("composer");

  return (
    <div className="flex flex-col gap-6">
      {/* Workspace Header Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-3xl border border-slate-800 bg-slate-900/90 p-6 shadow-sm backdrop-blur-md">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="flex h-2 w-2 rounded-full bg-blue-500 animate-pulse" />
            <span className="font-mono text-[11px] font-bold uppercase tracking-wider text-blue-400">
              QX-03 • Dedicated Quantum Computing Research Environment
            </span>
          </div>
          <h2 className="font-display text-2xl font-bold tracking-tight text-slate-100 sm:text-3xl">
            Quantum Research Laboratory
          </h2>
          <p className="text-xs text-slate-400 mt-1 max-w-3xl leading-relaxed">
            Interactive circuit synthesis, unitary matrix exploration, exact statevector and density matrix analysis, genuine multi-particle entanglement, and landmark quantum algorithm verification powered by local IBM Qiskit Aer simulation.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3 text-xs font-mono">
          <div className="rounded-xl border border-slate-800 bg-slate-950/80 px-3.5 py-2 text-slate-300">
            Backend: <strong className="text-blue-400">Qiskit AerSimulator (CPU C++)</strong>
          </div>
          {onNavigateToStudio && (
            <button
              onClick={() => onNavigateToStudio("pune_land_portfolio", 2)}
              className="flex items-center gap-1.5 rounded-xl border border-blue-500/30 bg-blue-600/10 hover:bg-blue-600/20 text-blue-300 px-3.5 py-2 font-display text-xs font-bold transition-all cursor-pointer"
            >
              <Cpu className="h-4 w-4" />
              Quantum Execution Studio
              <ArrowRight className="h-3.5 w-3.5" />
            </button>
          )}
        </div>
      </div>

      {/* The 8 Dedicated Research Sections Navigation Bar */}
      <div className="flex border-b border-slate-800 overflow-x-auto gap-1.5 text-xs font-semibold font-display">
        <button
          onClick={() => setActiveSection("composer")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-3.5 py-2.5 transition-all whitespace-nowrap",
            activeSection === "composer"
              ? "border-blue-500 text-blue-400 bg-blue-500/5 font-bold"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <Cpu className="h-4 w-4" />
          1. Circuit Composer
        </button>

        <button
          onClick={() => setActiveSection("gates")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-3.5 py-2.5 transition-all whitespace-nowrap",
            activeSection === "gates"
              ? "border-emerald-500 text-emerald-400 bg-emerald-500/5 font-bold"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <Layers className="h-4 w-4" />
          2. Quantum Gate Laboratory
        </button>

        <button
          onClick={() => setActiveSection("state_prep")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-3.5 py-2.5 transition-all whitespace-nowrap",
            activeSection === "state_prep"
              ? "border-purple-500 text-purple-400 bg-purple-500/5 font-bold"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <Sparkles className="h-4 w-4" />
          3. State Preparation Lab
        </button>

        <button
          onClick={() => setActiveSection("superposition")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-3.5 py-2.5 transition-all whitespace-nowrap",
            activeSection === "superposition"
              ? "border-blue-500 text-blue-400 bg-blue-500/5 font-bold"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <Activity className="h-4 w-4" />
          4. Superposition Explorer
        </button>

        <button
          onClick={() => setActiveSection("entanglement")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-3.5 py-2.5 transition-all whitespace-nowrap",
            activeSection === "entanglement"
              ? "border-purple-500 text-purple-400 bg-purple-500/5 font-bold"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <Compass className="h-4 w-4" />
          5. Entanglement Laboratory
        </button>

        <button
          onClick={() => setActiveSection("measurement")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-3.5 py-2.5 transition-all whitespace-nowrap",
            activeSection === "measurement"
              ? "border-amber-500 text-amber-400 bg-amber-500/5 font-bold"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <BarChart3 className="h-4 w-4" />
          6. Measurement Laboratory
        </button>

        <button
          onClick={() => setActiveSection("algorithms")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-3.5 py-2.5 transition-all whitespace-nowrap",
            activeSection === "algorithms"
              ? "border-rose-500 text-rose-400 bg-rose-500/5 font-bold"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <Zap className="h-4 w-4" />
          7. Quantum Algorithm Playground
        </button>

        <button
          onClick={() => setActiveSection("notebook")}
          className={cn(
            "flex items-center gap-2 border-b-2 px-3.5 py-2.5 transition-all whitespace-nowrap",
            activeSection === "notebook"
              ? "border-cyan-500 text-cyan-400 bg-cyan-500/5 font-bold"
              : "border-transparent text-slate-400 hover:border-slate-700 hover:text-slate-200"
          )}
        >
          <FileText className="h-4 w-4" />
          8. Research Notebook
        </button>
      </div>

      {/* Active Section Content */}
      <div className="mt-2">
        {activeSection === "composer" && (
          <CircuitComposerSection onSendToStudio={onNavigateToStudio} />
        )}

        {activeSection === "gates" && (
          <GateLaboratorySection />
        )}

        {activeSection === "state_prep" && (
          <StatePreparationSection />
        )}

        {activeSection === "superposition" && (
          <SuperpositionExplorerSection />
        )}

        {activeSection === "entanglement" && (
          <EntanglementLabSection />
        )}

        {activeSection === "measurement" && (
          <MeasurementLabSection />
        )}

        {activeSection === "algorithms" && (
          <AlgorithmPlaygroundSection />
        )}

        {activeSection === "notebook" && (
          <ResearchNotebookSection
            onRestoreExperiment={(exp) => {
              setActiveSection("composer");
            }}
          />
        )}
      </div>
    </div>
  );
}

