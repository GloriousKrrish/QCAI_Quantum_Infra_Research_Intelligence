import React, { useState } from "react";
import {
  useQuantumSync,
  PUNE_CORRIDORS_CATALOG,
} from "../../lib/quantumSync";
import {
  Zap,
  RefreshCw,
  Cpu,
  CheckCircle2,
  MapPin,
  Coins,
  ChevronDown,
  Layers,
  ArrowRight,
  Sparkles,
} from "lucide-react";

export function QuantumAutomationBar({
  currentModule,
  onPipelineCompleted,
}: {
  currentModule: "decision_center" | "infrastructure" | "intelligence" | "quantum_lab";
  onPipelineCompleted?: (data: any) => void;
}) {
  const { syncState, selectParcel, updateSync, runUnifiedQuantumPipeline } = useQuantumSync();
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [customBudget, setCustomBudget] = useState<string>(syncState.budgetCrore.toString());
  const [successToast, setSuccessToast] = useState<string | null>(null);

  const handleSelectCorridor = (corridorId: string) => {
    selectParcel(corridorId);
    setIsMenuOpen(false);
  };

  const handleBudgetChange = (val: string) => {
    setCustomBudget(val);
    const num = parseFloat(val);
    if (!isNaN(num) && num > 0) {
      updateSync({ budgetCrore: num });
    }
  };

  const handleRunPipeline = async () => {
    try {
      const res = await runUnifiedQuantumPipeline();
      setSuccessToast(`✓ Auto-Pipeline executed across all 4 modules in ${res.elapsedMs} ms!`);
      setTimeout(() => setSuccessToast(null), 5000);
      if (onPipelineCompleted) {
        onPipelineCompleted(res);
      }
    } catch (err: any) {
      console.error(err);
    }
  };

  return (
    <div className="border-b border-blue-900/30 bg-gradient-to-r from-slate-950 via-slate-900 to-indigo-950 px-4 py-2 text-white shadow-md">
      <div className="flex flex-wrap items-center justify-between gap-3 text-xs">
        {/* Left: Active Corridor & Sync Status */}
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1.5 rounded-lg bg-blue-500/10 border border-blue-500/30 px-2.5 py-1 text-blue-400 font-semibold">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
            </span>
            <span className="font-mono text-[11px] tracking-wide">AUTO-SYNC ACTIVE</span>
          </div>

          {/* Corridor Dropdown */}
          <div className="relative">
            <button
              onClick={() => setIsMenuOpen(!isMenuOpen)}
              className="flex items-center gap-1.5 rounded-lg bg-slate-800/80 hover:bg-slate-700/80 border border-slate-700 px-3 py-1 font-bold text-slate-100 transition-all cursor-pointer"
            >
              <MapPin className="h-3.5 w-3.5 text-blue-400" />
              <span>{syncState.activeParcelName}</span>
              <span className="font-mono text-[10px] text-blue-400 font-normal">({syncState.activeParcelId})</span>
              <ChevronDown className="h-3 w-3 text-slate-400" />
            </button>

            {isMenuOpen && (
              <div className="absolute left-0 mt-1.5 w-72 z-50 rounded-xl border border-slate-700 bg-slate-900 shadow-2xl p-1.5 backdrop-blur-xl">
                <div className="px-2 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-400">
                  Select Synced Corridor (PMRDA Region)
                </div>
                <div className="mt-1 space-y-1">
                  {Object.values(PUNE_CORRIDORS_CATALOG).map((c) => {
                    const isSelected = c.id === syncState.activeParcelId;
                    return (
                      <button
                        key={c.id}
                        onClick={() => handleSelectCorridor(c.id)}
                        className={`w-full text-left px-2.5 py-1.5 rounded-lg text-xs flex items-center justify-between transition-all ${
                          isSelected
                            ? "bg-blue-600 text-white font-bold"
                            : "hover:bg-slate-800 text-slate-300"
                        }`}
                      >
                        <div className="flex items-center gap-2">
                          <span>{c.name}</span>
                          <span className="font-mono text-[10px] opacity-70">({c.id})</span>
                        </div>
                        <span className="font-mono text-[10px] opacity-80">{c.areaAcres} Ac</span>
                      </button>
                    );
                  })}
                </div>
              </div>
            )}
          </div>

          {/* Quick Budget Modifier */}
          <div className="hidden sm:flex items-center gap-1.5 rounded-lg bg-slate-800/60 border border-slate-700/80 px-2.5 py-1">
            <Coins className="h-3.5 w-3.5 text-amber-400" />
            <span className="text-[11px] text-slate-400">Budget:</span>
            <span className="font-bold text-slate-200">₹</span>
            <input
              type="number"
              value={customBudget}
              onChange={(e) => handleBudgetChange(e.target.value)}
              className="w-16 bg-transparent font-mono text-xs font-bold text-amber-300 focus:outline-none"
              placeholder="50"
            />
            <span className="text-[11px] text-slate-400">Cr</span>
          </div>

          <div className="hidden lg:flex items-center gap-1.5 text-[11px] text-slate-400 font-mono">
            <span>Lat: {syncState.activeLat.toFixed(4)}°N</span>
            <span>•</span>
            <span>Lng: {syncState.activeLng.toFixed(4)}°E</span>
          </div>
        </div>

        {/* Right: Automation Action Button & Status */}
        <div className="flex items-center gap-3">
          {successToast ? (
            <div className="flex items-center gap-1.5 rounded-lg bg-emerald-950/80 border border-emerald-600/50 px-3 py-1 text-emerald-300 text-xs font-medium animate-fadeIn">
              <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
              <span>{successToast}</span>
            </div>
          ) : syncState.lastPipelineTimeMs ? (
            <span className="hidden xl:inline text-[11px] text-slate-400 font-mono">
              Last Run: <span className="text-emerald-400 font-bold">{syncState.lastPipelineTimeMs} ms</span>
            </span>
          ) : null}

          {/* 1-Click Unified Automation Button */}
          <button
            onClick={handleRunPipeline}
            disabled={syncState.pipelineRunning}
            className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 px-4 py-1.5 text-xs font-bold text-white shadow-lg shadow-indigo-600/30 hover:from-blue-500 hover:to-purple-500 active:scale-95 transition-all disabled:opacity-50 cursor-pointer border border-blue-400/30"
          >
            {syncState.pipelineRunning ? (
              <>
                <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                <span>Running Auto-Pipeline...</span>
              </>
            ) : (
              <>
                <Zap className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                <span>⚡ Auto-Run Quantum Pipeline</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

