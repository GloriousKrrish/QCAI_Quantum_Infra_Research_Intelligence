import { useState } from "react";
import {
  Atom,
  Cpu,
  Play,
  RotateCcw,
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  Plus,
  Trash2,
  DollarSign,
  TrendingUp,
  Sliders,
  ShieldCheck,
  Ban,
  Clock,
  Layers,
  Scale,
  Hash,
  Info,
  ChevronRight,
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
import { cn } from "../../lib/utils";
import {
  optimizeLandPortfolio,
  type CandidateParcelInput,
  type IncompatibilityConstraintInput,
  type LandPortfolioOptimizationResponse,
} from "../../lib/api";

const DEFAULT_PARCELS: CandidateParcelInput[] = [
  {
    id: "P1",
    name: "Hinjawadi IT Park Phase 1",
    cost_crore: 12.0,
    expected_return_crore: 16.5,
    area_acres: 4.5,
    zone_type: "Commercial IT",
  },
  {
    id: "P2",
    name: "Kharadi EON Tech Corridor",
    cost_crore: 15.0,
    expected_return_crore: 21.0,
    area_acres: 6.0,
    zone_type: "Commercial IT",
  },
  {
    id: "P3",
    name: "Baner High Street Corner",
    cost_crore: 10.0,
    expected_return_crore: 13.0,
    area_acres: 3.2,
    zone_type: "Mixed-Use",
  },
  {
    id: "P4",
    name: "Wakad Commercial Gateway",
    cost_crore: 8.0,
    expected_return_crore: 11.2,
    area_acres: 2.8,
    zone_type: "Commercial",
  },
  {
    id: "P5",
    name: "Hadapsar Logistics Junction",
    cost_crore: 14.0,
    expected_return_crore: 18.0,
    area_acres: 7.5,
    zone_type: "Industrial Logistics",
  },
];

const DEFAULT_INCOMPATIBILITIES: IncompatibilityConstraintInput[] = [
  {
    parcel_a: "P1",
    parcel_b: "P4",
    reason: "Geographic proximity & traffic saturation competition",
  },
];

export default function QuantumLandPortfolioOptimizer({
  onOpenStudio,
}: {
  onOpenStudio?: () => void;
} = {}) {
  // Input state
  const [parcels, setParcels] = useState<CandidateParcelInput[]>(DEFAULT_PARCELS);
  const [budget, setBudget] = useState<number>(35.0);
  const [incompatibilities, setIncompatibilities] = useState<IncompatibilityConstraintInput[]>(
    DEFAULT_INCOMPATIBILITIES
  );

  // QAOA Solver settings
  const [depthP, setDepthP] = useState<number>(2);
  const [shots, setShots] = useState<number>(2048);
  const [optimizerName, setOptimizerName] = useState<string>("COBYLA");
  const [includeClassical, setIncludeClassical] = useState<boolean>(true);

  // Incompatibility creator
  const [newIncompatA, setNewIncompatA] = useState<string>("P2");
  const [newIncompatB, setNewIncompatB] = useState<string>("P3");

  // Execution state
  const [isExecuting, setIsExecuting] = useState<boolean>(false);
  const [result, setResult] = useState<LandPortfolioOptimizationResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Parcel modification helpers
  const handleUpdateParcel = (index: number, field: keyof CandidateParcelInput, value: any) => {
    setParcels((prev) => {
      const copy = [...prev];
      copy[index] = { ...copy[index], [field]: value };
      return copy;
    });
  };

  const handleAddParcel = () => {
    if (parcels.length >= 8) return;
    const nextId = `P${parcels.length + 1}`;
    setParcels((prev) => [
      ...prev,
      {
        id: nextId,
        name: `Pune Parcel ${nextId}`,
        cost_crore: 9.0,
        expected_return_crore: 12.0,
        area_acres: 3.0,
        zone_type: "Commercial",
      },
    ]);
  };

  const handleRemoveParcel = (index: number) => {
    if (parcels.length <= 2) return;
    const removedId = parcels[index].id;
    setParcels((prev) => prev.filter((_, i) => i !== index));
    // Clean up incompatibilities referencing this parcel
    setIncompatibilities((prev) =>
      prev.filter((inc) => inc.parcel_a !== removedId && inc.parcel_b !== removedId)
    );
  };

  const handleAddIncompatibility = () => {
    if (!newIncompatA || !newIncompatB || newIncompatA === newIncompatB) return;
    const exists = incompatibilities.some(
      (inc) =>
        (inc.parcel_a === newIncompatA && inc.parcel_b === newIncompatB) ||
        (inc.parcel_a === newIncompatB && inc.parcel_b === newIncompatA)
    );
    if (exists) return;
    setIncompatibilities((prev) => [
      ...prev,
      {
        parcel_a: newIncompatA,
        parcel_b: newIncompatB,
        reason: "User specified mutual exclusion constraint",
      },
    ]);
  };

  const handleRemoveIncompatibility = (idx: number) => {
    setIncompatibilities((prev) => prev.filter((_, i) => i !== idx));
  };

  const handleExecuteOptimization = async () => {
    setIsExecuting(true);
    setErrorMsg(null);
    try {
      const response = await optimizeLandPortfolio({
        candidate_parcels: parcels,
        budget_crore: budget,
        incompatibilities,
        qaoa_depth_p: depthP,
        qaoa_shots: shots,
        optimizer_name: optimizerName,
        include_classical: includeClassical,
        seed: 42,
      });
      setResult(response);
    } catch (err: any) {
      console.error("Optimization failed:", err);
      setErrorMsg(err.response?.data?.detail || err.message || "Failed to execute optimization");
    } finally {
      setIsExecuting(false);
    }
  };

  const handleResetDefaults = () => {
    setParcels(DEFAULT_PARCELS);
    setBudget(35.0);
    setIncompatibilities(DEFAULT_INCOMPATIBILITIES);
    setDepthP(2);
    setShots(2048);
    setResult(null);
    setErrorMsg(null);
  };

  return (
    <div className="space-y-8 max-w-7xl mx-auto pb-12">
      {/* ── HEADER ──────────────────────────────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200/90 bg-white p-6 shadow-xs">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="inline-flex items-center gap-1.5 rounded-full bg-blue-50 border border-blue-200 px-3 py-0.5 text-xs font-semibold text-blue-700">
                <Atom className="h-3.5 w-3.5 text-blue-600 animate-spin" style={{ animationDuration: "8s" }} />
                QUANTUM-FIRST OPTIMIZATION
              </span>
              <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 text-[11px] font-medium text-emerald-700">
                <ShieldCheck className="h-3 w-3" />
                Qiskit Aer Simulator
              </span>
              <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 border border-slate-200 px-2.5 py-0.5 text-[11px] font-mono text-slate-600">
                Zero Paid APIs
              </span>
            </div>
            <h1 className="font-display text-2xl font-bold text-slate-900 tracking-tight">
              Interactive Quantum Land Portfolio Optimizer
            </h1>
            <p className="text-xs text-slate-500 mt-1 max-w-3xl">
              Formulate real-world land acquisition portfolios with candidate parcels, acquisition costs,
              expected financial returns, capital budget limits, and zoning mutual exclusions. Solves via QAOA
              on local Qiskit Aer and compares directly with Exact Classical Ground Truth (Branch-and-Bound MILP).
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handleResetDefaults}
              className="flex items-center gap-1.5 rounded-xl border border-slate-200 px-3 py-2 text-xs font-medium text-slate-600 hover:bg-slate-50 transition-colors"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              Reset Inputs
            </button>
            <button
              onClick={handleExecuteOptimization}
              disabled={isExecuting}
              className="flex items-center gap-2 rounded-xl bg-blue-600 px-5 py-2.5 text-xs font-bold text-white shadow-sm hover:bg-blue-700 transition-all disabled:bg-slate-400"
            >
              {isExecuting ? (
                <>
                  <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
                  <span>Simulating on Qiskit Aer...</span>
                </>
              ) : (
                <>
                  <Play className="h-4 w-4 fill-white" />
                  <span>Execute Quantum Optimization</span>
                </>
              )}
            </button>
          </div>
        </div>

        {errorMsg && (
          <div className="mt-4 flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700">
            <AlertTriangle className="h-4 w-4 shrink-0 text-rose-600" />
            <span>{errorMsg}</span>
          </div>
        )}
      </div>

      {/* ── STEP 1: CANDIDATE PARCELS EDITOR ────────────────────────────── */}
      <div className="rounded-2xl border border-slate-200/90 bg-white p-6 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-3">
          <div>
            <h2 className="font-display text-base font-bold text-slate-900 flex items-center gap-2">
              <span className="flex h-5 w-5 items-center justify-center rounded-full bg-blue-100 text-blue-700 text-xs font-mono font-bold">
                1
              </span>
              Candidate Land Parcels ({parcels.length})
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Enter and modify candidate parcels. Each parcel is mapped to a binary decision qubit x_i ∈ {"{0, 1}"}.
            </p>
          </div>
          <button
            onClick={handleAddParcel}
            disabled={parcels.length >= 8}
            className="flex items-center gap-1.5 rounded-xl border border-blue-200 bg-blue-50/50 px-3 py-1.5 text-xs font-semibold text-blue-700 hover:bg-blue-100/60 transition-colors disabled:opacity-50"
          >
            <Plus className="h-3.5 w-3.5" />
            Add Parcel
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500 font-medium">
                <th className="py-2.5 px-3">ID</th>
                <th className="py-2.5 px-3">Parcel Label</th>
                <th className="py-2.5 px-3">Zoning Category</th>
                <th className="py-2.5 px-3">Acquisition Cost (₹ Cr)</th>
                <th className="py-2.5 px-3">Expected Return (₹ Cr)</th>
                <th className="py-2.5 px-3">Expected Net ROI</th>
                <th className="py-2.5 px-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {parcels.map((p, idx) => {
                const roi = p.cost_crore > 0 ? (((p.expected_return_crore - p.cost_crore) / p.cost_crore) * 100).toFixed(1) : "0.0";
                return (
                  <tr key={p.id} className="hover:bg-slate-50/70 transition-colors">
                    <td className="py-2.5 px-3 font-mono font-bold text-blue-600">
                      {p.id}
                    </td>
                    <td className="py-2.5 px-3">
                      <input
                        type="text"
                        value={p.name}
                        onChange={(e) => handleUpdateParcel(idx, "name", e.target.value)}
                        className="w-full rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-medium text-slate-900 focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
                      />
                    </td>
                    <td className="py-2.5 px-3">
                      <select
                        value={p.zone_type}
                        onChange={(e) => handleUpdateParcel(idx, "zone_type", e.target.value)}
                        className="rounded-lg border border-slate-200 px-2 py-1 text-xs text-slate-700 bg-white"
                      >
                        <option value="Commercial IT">Commercial IT</option>
                        <option value="Commercial">Commercial</option>
                        <option value="Mixed-Use">Mixed-Use</option>
                        <option value="Residential">Residential</option>
                        <option value="Industrial Logistics">Industrial Logistics</option>
                      </select>
                    </td>
                    <td className="py-2.5 px-3 font-mono">
                      <div className="flex items-center gap-1">
                        <span className="text-slate-400">₹</span>
                        <input
                          type="number"
                          step="0.5"
                          min="1"
                          value={p.cost_crore}
                          onChange={(e) => handleUpdateParcel(idx, "cost_crore", parseFloat(e.target.value) || 0)}
                          className="w-24 rounded-lg border border-slate-200 px-2 py-1 text-xs font-mono font-semibold text-slate-900"
                        />
                      </div>
                    </td>
                    <td className="py-2.5 px-3 font-mono">
                      <div className="flex items-center gap-1">
                        <span className="text-slate-400">₹</span>
                        <input
                          type="number"
                          step="0.5"
                          min="1"
                          value={p.expected_return_crore}
                          onChange={(e) => handleUpdateParcel(idx, "expected_return_crore", parseFloat(e.target.value) || 0)}
                          className="w-24 rounded-lg border border-slate-200 px-2 py-1 text-xs font-mono font-semibold text-emerald-700"
                        />
                      </div>
                    </td>
                    <td className="py-2.5 px-3">
                      <span className={cn(
                        "inline-flex items-center gap-0.5 font-mono text-xs font-bold px-2 py-0.5 rounded-md",
                        Number(roi) >= 30 ? "bg-emerald-50 text-emerald-700" : "bg-blue-50 text-blue-700"
                      )}>
                        <TrendingUp className="h-3 w-3" />
                        +{roi}%
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-right">
                      <button
                        onClick={() => handleRemoveParcel(idx)}
                        disabled={parcels.length <= 2}
                        className="text-slate-400 hover:text-rose-600 transition-colors disabled:opacity-20 p-1"
                        title="Remove parcel"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* ── STEP 2: CONSTRAINTS & ALGORITHM CONFIGURATION ───────────────── */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Budget & Incompatibility Exclusions */}
        <div className="rounded-2xl border border-slate-200/90 bg-white p-6 shadow-xs space-y-4">
          <h2 className="font-display text-base font-bold text-slate-900 flex items-center gap-2">
            <span className="flex h-5 w-5 items-center justify-center rounded-full bg-blue-100 text-blue-700 text-xs font-mono font-bold">
              2
            </span>
            Budget & Mutual Exclusion Constraints
          </h2>

          {/* Budget Limit Slider */}
          <div className="space-y-2 p-3.5 rounded-xl border border-slate-200/80 bg-slate-50/50">
            <div className="flex items-center justify-between text-xs">
              <span className="font-semibold text-slate-700">Total Investment Budget Cap</span>
              <span className="font-mono font-bold text-sm text-blue-700">₹{budget.toFixed(1)} Cr</span>
            </div>
            <input
              type="range"
              min="10"
              max="65"
              step="1"
              value={budget}
              onChange={(e) => setBudget(parseFloat(e.target.value))}
              className="w-full accent-blue-600 cursor-pointer"
            />
            <div className="flex justify-between text-[10px] font-mono text-slate-400">
              <span>₹10.0 Cr</span>
              <span>Inequality: Σ c_i x_i ≤ Budget</span>
              <span>₹65.0 Cr</span>
            </div>
          </div>

          {/* Incompatibility Constraints List */}
          <div className="space-y-2">
            <div className="flex items-center justify-between text-xs font-semibold text-slate-700">
              <span>Mutual Exclusion Constraints (x_a + x_b ≤ 1)</span>
              <span className="text-[11px] text-slate-500">{incompatibilities.length} active</span>
            </div>

            {incompatibilities.length === 0 ? (
              <p className="text-xs text-slate-400 italic">No exclusion rules active. Any combination within budget is allowed.</p>
            ) : (
              <div className="space-y-1.5">
                {incompatibilities.map((inc, i) => (
                  <div key={i} className="flex items-center justify-between rounded-lg border border-amber-200 bg-amber-50/60 px-3 py-1.5 text-xs">
                    <div className="flex items-center gap-2">
                      <Ban className="h-3.5 w-3.5 text-amber-600 shrink-0" />
                      <span className="font-mono font-bold text-amber-900">{inc.parcel_a}</span>
                      <span className="text-slate-400">cannot co-occur with</span>
                      <span className="font-mono font-bold text-amber-900">{inc.parcel_b}</span>
                    </div>
                    <button
                      onClick={() => handleRemoveIncompatibility(i)}
                      className="text-amber-800 hover:text-rose-600 font-bold px-1"
                    >
                      ×
                    </button>
                  </div>
                ))}
              </div>
            )}

            {/* Add Exclusion Pair */}
            <div className="flex items-center gap-2 pt-2 border-t border-slate-100">
              <select
                value={newIncompatA}
                onChange={(e) => setNewIncompatA(e.target.value)}
                className="rounded-lg border border-slate-200 px-2 py-1 text-xs bg-white flex-1"
              >
                {parcels.map((p) => (
                  <option key={p.id} value={p.id}>{p.id} ({p.name.slice(0, 18)}...)</option>
                ))}
              </select>
              <span className="text-xs text-slate-400 font-mono">≠</span>
              <select
                value={newIncompatB}
                onChange={(e) => setNewIncompatB(e.target.value)}
                className="rounded-lg border border-slate-200 px-2 py-1 text-xs bg-white flex-1"
              >
                {parcels.map((p) => (
                  <option key={p.id} value={p.id}>{p.id} ({p.name.slice(0, 18)}...)</option>
                ))}
              </select>
              <button
                onClick={handleAddIncompatibility}
                className="rounded-lg bg-slate-100 hover:bg-slate-200 border border-slate-300 px-3 py-1 text-xs font-semibold text-slate-700 transition-colors"
              >
                Add Rule
              </button>
            </div>
          </div>
        </div>

        {/* Algorithm & Solver Settings */}
        <div className="rounded-2xl border border-slate-200/90 bg-white p-6 shadow-xs space-y-4">
          <h2 className="font-display text-base font-bold text-slate-900 flex items-center gap-2">
            <span className="flex h-5 w-5 items-center justify-center rounded-full bg-blue-100 text-blue-700 text-xs font-mono font-bold">
              3
            </span>
            QAOA Quantum Simulation Parameters
          </h2>

          <div className="grid grid-cols-2 gap-3 text-xs">
            <div>
              <label className="block text-slate-600 font-medium mb-1">QAOA Depth p</label>
              <select
                value={depthP}
                onChange={(e) => setDepthP(parseInt(e.target.value))}
                className="w-full rounded-lg border border-slate-200 p-2 text-xs font-mono bg-white"
              >
                <option value={1}>p = 1 (Fastest, 2γ/2β)</option>
                <option value={2}>p = 2 (Recommended)</option>
                <option value={3}>p = 3 (Deeper ansatz)</option>
              </select>
            </div>

            <div>
              <label className="block text-slate-600 font-medium mb-1">Measurement Shots</label>
              <select
                value={shots}
                onChange={(e) => setShots(parseInt(e.target.value))}
                className="w-full rounded-lg border border-slate-200 p-2 text-xs font-mono bg-white"
              >
                <option value={1024}>1024 shots</option>
                <option value={2048}>2048 shots</option>
                <option value={4096}>4096 shots</option>
              </select>
            </div>

            <div>
              <label className="block text-slate-600 font-medium mb-1">Classical Optimizer</label>
              <select
                value={optimizerName}
                onChange={(e) => setOptimizerName(e.target.value)}
                className="w-full rounded-lg border border-slate-200 p-2 text-xs font-mono bg-white"
              >
                <option value="COBYLA">COBYLA (Constrained Optimization)</option>
                <option value="SLSQP">SLSQP (Sequential Least Squares)</option>
                <option value="Nelder-Mead">Nelder-Mead (Simplex)</option>
              </select>
            </div>

            <div className="flex items-center pt-5">
              <label className="flex items-center gap-2 cursor-pointer text-slate-700">
                <input
                  type="checkbox"
                  checked={includeClassical}
                  onChange={(e) => setIncludeClassical(e.target.checked)}
                  className="rounded border-slate-300 text-blue-600 accent-blue-600"
                />
                <span className="font-semibold text-xs">Run Classical Baselines</span>
              </label>
            </div>
          </div>

          <div className="p-3 rounded-xl bg-blue-50/50 border border-blue-100 text-[11px] text-blue-800 space-y-1">
            <div className="font-bold flex items-center gap-1">
              <Info className="h-3.5 w-3.5 text-blue-600" />
              Scientific Baseline Disclosure
            </div>
            <p>
              When enabled, the problem is simultaneously solved by Exact Branch-and-Bound MILP (global ground truth)
              and Metropolis Simulated Annealing. QAOA approximation ratio is evaluated directly against this exact baseline.
            </p>
          </div>
        </div>
      </div>

      {/* ── STEP 3: RESULTS PANEL (WHEN EXECUTED) ───────────────────────── */}
      {result && (
        <div className="space-y-6">
          {/* Winning Portfolio Card */}
          <div className="rounded-2xl border-2 border-emerald-500/40 bg-white p-6 shadow-md space-y-5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-4">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 text-emerald-800 font-bold px-3 py-0.5 text-xs">
                    <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" />
                    OPTIMAL QAOA PORTFOLIO SELECTED
                  </span>
                  <span className="font-mono text-xs text-slate-500">
                    Workflow: {result.workflow_id}
                  </span>
                </div>
                <h3 className="font-display text-xl font-bold text-slate-900">
                  {result.qaoa_solution.selected_parcels.length} Parcels Recommended
                </h3>
              </div>

              <div className="flex items-center gap-3">
                <span className={cn(
                  "font-mono text-xs px-3 py-1 rounded-full font-bold uppercase",
                  result.qaoa_solution.is_budget_feasible && result.qaoa_solution.is_incompatibility_feasible
                    ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                    : "bg-rose-50 text-rose-700 border border-rose-200"
                )}>
                  {result.qaoa_solution.is_budget_feasible && result.qaoa_solution.is_incompatibility_feasible
                    ? "✓ Feasible (All Constraints Satisfied)"
                    : "⚠ Infeasible Violation"}
                </span>
              </div>
            </div>

            {/* Financial KPI Grid */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              <div className="p-4 rounded-xl border border-slate-100 bg-slate-50">
                <span className="text-[11px] font-semibold text-slate-500 uppercase block">Total Acquisition Cost</span>
                <span className="font-mono text-2xl font-bold text-slate-900 mt-1 block">
                  ₹{result.qaoa_solution.total_cost_crore.toFixed(2)} Cr
                </span>
                <span className="text-[11px] text-slate-500 mt-1 block">
                  Budget: ₹{result.qaoa_solution.budget_crore.toFixed(1)} Cr ({result.qaoa_solution.budget_utilized_percent}% utilized)
                </span>
              </div>

              <div className="p-4 rounded-xl border border-slate-100 bg-emerald-50/50">
                <span className="text-[11px] font-semibold text-emerald-700 uppercase block">Total Expected Return</span>
                <span className="font-mono text-2xl font-bold text-emerald-800 mt-1 block">
                  ₹{result.qaoa_solution.total_expected_return_crore.toFixed(2)} Cr
                </span>
                <span className="text-[11px] text-emerald-600 mt-1 block">
                  ROI: +{result.qaoa_solution.roi_percent}%
                </span>
              </div>

              <div className="p-4 rounded-xl border border-slate-100 bg-blue-50/50">
                <span className="text-[11px] font-semibold text-blue-700 uppercase block">Net Projected Profit</span>
                <span className="font-mono text-2xl font-bold text-blue-800 mt-1 block">
                  ₹{result.qaoa_solution.net_profit_crore.toFixed(2)} Cr
                </span>
                <span className="text-[11px] text-blue-600 mt-1 block">
                  Return minus acquisition
                </span>
              </div>

              <div className="p-4 rounded-xl border border-slate-100 bg-purple-50/50">
                <span className="text-[11px] font-semibold text-purple-700 uppercase block">Aer Execution Time</span>
                <span className="font-mono text-2xl font-bold text-purple-800 mt-1 block">
                  {result.qaoa_circuit_metrics.qaoa_runtime_ms} ms
                </span>
                <span className="text-[11px] text-purple-600 mt-1 block">
                  {result.qaoa_circuit_metrics.num_qubits} Qubits ({result.qaoa_circuit_metrics.circuit_depth_p} layers)
                </span>
              </div>
            </div>

            {/* Winning Parcels List */}
            <div className="space-y-2">
              <span className="text-xs font-semibold text-slate-700 uppercase">Selected Land Holdings:</span>
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
                {result.qaoa_solution.selected_parcels.map((p) => (
                  <div key={p.id} className="rounded-xl border border-emerald-200 bg-emerald-50/30 p-3.5 space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="font-mono text-xs font-bold text-emerald-800 bg-emerald-100/80 px-2 py-0.5 rounded">
                        {p.id}
                      </span>
                      <span className="font-mono text-xs font-bold text-emerald-700">
                        +{p.roi_percent}% ROI
                      </span>
                    </div>
                    <h4 className="font-display text-sm font-bold text-slate-900">{p.name}</h4>
                    <div className="flex items-center justify-between text-xs text-slate-600 font-mono pt-1">
                      <span>Cost: ₹{p.cost_crore} Cr</span>
                      <span>Return: ₹{p.expected_return_crore} Cr</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {onOpenStudio && (
              <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-blue-500/30 bg-blue-50/60 p-4">
                <div className="flex items-center gap-3">
                  <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-600 text-white shadow-xs">
                    <Cpu className="h-5 w-5" />
                  </div>
                  <div>
                    <h4 className="text-sm font-bold text-slate-900 font-display">
                      Deep Scientific Quantum Circuit & State Inspection
                    </h4>
                    <p className="text-xs text-slate-600">
                      Inspect the exact QAOA circuit gates, statevector amplitudes, optimizer trajectory, and Qiskit Aer noise comparisons in Quantum Execution Studio.
                    </p>
                  </div>
                </div>
                <button
                  onClick={onOpenStudio}
                  className="rounded-lg bg-blue-600 px-4 py-2 text-xs font-bold text-white hover:bg-blue-700 shadow-xs transition-all active:scale-95"
                >
                  ⚡ Open in Execution Studio
                </button>
              </div>
            )}
          </div>

          {/* Head-to-Head Benchmark Table */}
          <div className="rounded-2xl border border-slate-200/90 bg-white p-6 shadow-xs space-y-4">
            <div>
              <h3 className="font-display text-base font-bold text-slate-900 flex items-center gap-2">
                <Scale className="h-4 w-4 text-blue-600" />
                Quantum vs Classical Head-to-Head Benchmark
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Simultaneous comparison across QAOA, Exact Classical Ground Truth (Branch-and-Bound MILP), and Simulated Annealing.
              </p>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500 font-medium">
                    <th className="py-2.5 px-3">Algorithm</th>
                    <th className="py-2.5 px-3">Type</th>
                    <th className="py-2.5 px-3">Selected Parcels</th>
                    <th className="py-2.5 px-3">Total Cost</th>
                    <th className="py-2.5 px-3">Total Return</th>
                    <th className="py-2.5 px-3">Runtime</th>
                    <th className="py-2.5 px-3">Feasibility</th>
                    <th className="py-2.5 px-3">Approximation Ratio α</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 font-mono">
                  {result.classical_comparisons.map((c, i) => (
                    <tr key={i} className={cn("hover:bg-slate-50 transition-colors", i === 0 && "bg-blue-50/20")}>
                      <td className="py-2.5 px-3 font-sans font-bold text-slate-900">{c.solver_name}</td>
                      <td className="py-2.5 px-3 text-slate-600">{c.solver_type}</td>
                      <td className="py-2.5 px-3 text-slate-700">
                        {c.selected_parcel_names.length > 0 ? c.selected_parcel_names.join(", ") : "None"}
                      </td>
                      <td className="py-2.5 px-3">₹{c.total_cost_crore.toFixed(1)} Cr</td>
                      <td className="py-2.5 px-3 font-semibold text-emerald-700">₹{c.total_return_crore.toFixed(1)} Cr</td>
                      <td className="py-2.5 px-3 text-slate-600">{c.runtime_ms.toFixed(1)} ms</td>
                      <td className="py-2.5 px-3">
                        {c.is_feasible ? (
                          <span className="text-emerald-700 font-bold">FEASIBLE</span>
                        ) : (
                          <span className="text-rose-600 font-bold">VIOLATION</span>
                        )}
                      </td>
                      <td className="py-2.5 px-3 font-bold text-blue-700">
                        {c.approximation_ratio.toFixed(4)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Aer Measurement Distribution & QUBO Surface */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Probability Distribution */}
            <div className="rounded-2xl border border-slate-200/90 bg-white p-6 shadow-xs space-y-4">
              <div>
                <h3 className="font-display text-base font-bold text-slate-900">
                  QAOA Computational Basis Distribution
                </h3>
                <p className="text-xs text-slate-500">
                  Sampled over {shots} measurement shots on Qiskit Aer. Optimal bitstring |{result.qaoa_solution.selected_indices.map(i => `x_${i}`).join(", ")}⟩ highlighted.
                </p>
              </div>

              <div className="h-56 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={result.measurement_distribution}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis dataKey="bitstring" stroke="#94a3b8" fontSize={10} fontFamily="monospace" />
                    <YAxis stroke="#94a3b8" fontSize={10} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
                    <Tooltip
                      formatter={(v: any) => [`${(Number(v) * 100).toFixed(2)}%`, "Probability"]}
                      contentStyle={{ borderRadius: "10px", fontSize: "11px" }}
                    />
                    <Bar dataKey="probability" radius={[4, 4, 0, 0]}>
                      {result.measurement_distribution.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.is_optimal ? "#10b981" : "#94a3b8"} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Mathematical Isomorphism & Audit Certificate */}
            <div className="rounded-2xl border border-slate-200/90 bg-white p-6 shadow-xs space-y-3">
              <div>
                <h3 className="font-display text-base font-bold text-slate-900 flex items-center gap-1.5">
                  <ShieldCheck className="h-4 w-4 text-emerald-600" />
                  Independent Validation & Provenance
                </h3>
                <p className="text-xs text-slate-500">
                  Verification of mathematical equivalence across Constrained, QUBO, and Ising representations.
                </p>
              </div>

              <div className="space-y-2 text-xs font-mono">
                <div className="flex justify-between p-2 rounded-lg bg-slate-50 border border-slate-100">
                  <span className="text-slate-600">QUBO Matrix Variables:</span>
                  <span className="font-bold text-slate-900">{result.qubo_formulation.num_variables} qubits ({result.input_summary.slack_variables_count} slacks)</span>
                </div>
                <div className="flex justify-between p-2 rounded-lg bg-slate-50 border border-slate-100">
                  <span className="text-slate-600">Ising Hamiltonian Spins:</span>
                  <span className="font-bold text-slate-900">{result.ising_formulation.num_spins} spins</span>
                </div>
                <div className="flex justify-between p-2 rounded-lg bg-slate-50 border border-slate-100">
                  <span className="text-slate-600">Algebraic Equivalence |E_qubo - E_ising|:</span>
                  <span className="font-bold text-emerald-700">
                    {result.validation_report.energy_difference.toFixed(10)} (≤ 10⁻¹⁰)
                  </span>
                </div>
                <div className="flex justify-between p-2 rounded-lg bg-slate-50 border border-slate-100">
                  <span className="text-slate-600">Constraint Satisfaction:</span>
                  <span className="font-bold text-emerald-700">
                    {result.validation_report.is_feasible ? "100% Satisfied" : "Violated"}
                  </span>
                </div>
                <div className="p-2.5 rounded-lg bg-slate-900 text-slate-200 text-[10px] break-all">
                  <span className="text-slate-400 block mb-0.5 font-sans font-bold">SHA-256 Reproducibility Ledger Hash:</span>
                  {result.reproducibility_hash}
                </div>
              </div>
            </div>

            {onOpenStudio && (
              <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-blue-500/30 bg-blue-50/60 p-4">
                <div className="flex items-center gap-3">
                  <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-600 text-white shadow-xs">
                    <Cpu className="h-5 w-5" />
                  </div>
                  <div>
                    <h4 className="text-sm font-bold text-slate-900 font-display">
                      Deep Scientific Quantum Circuit & State Inspection
                    </h4>
                    <p className="text-xs text-slate-600">
                      Inspect the exact QAOA circuit gates, statevector amplitudes, optimizer trajectory, and Qiskit Aer noise comparisons in Quantum Execution Studio.
                    </p>
                  </div>
                </div>
                <button
                  onClick={onOpenStudio}
                  className="rounded-lg bg-blue-600 px-4 py-2 text-xs font-bold text-white hover:bg-blue-700 shadow-xs transition-all active:scale-95"
                >
                  ⚡ Open in Execution Studio
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

