/**
 * QUANTUM ASSET INTELLIGENCE & DECISION CENTER
 *
 * Split-panel workspace combining:
 * LEFT  — Real Estate Intelligence (parcel, feasibility, financials, market)
 * RIGHT — Live Quantum Computing Engine (QAOA, circuit, solver comparison)
 *
 * All data comes from actual backend calculations — no mock results.
 */

import { useState, useCallback, useRef, useEffect } from "react";
import {
  Building2,
  Atom,
  RefreshCw,
  ChevronRight,
  ChevronLeft,
  Play,
  Loader2,
  CheckCircle2,
  AlertCircle,
  XCircle,
  Info,
  TrendingUp,
  TrendingDown,
  MapPin,
  Zap,
  Layers,
  BarChart3,
  Clock,
  Database,
  Shield,
  Activity,
  Target,
  Calculator,
  GitBranch,
  Cpu,
  Eye,
  EyeOff,
  Save,
  Download,
  ChevronDown,
  ChevronUp,
  Maximize2,
  Minimize2,
} from "lucide-react";
import { cn } from "../lib/utils";
import { QuantumAutomationBar } from "../components/common/QuantumAutomationBar";
import api from "../lib/api";
import MassingMap3D from "../components/development/MassingMap3D";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell, LineChart, Line } from "recharts";

// ═══════════════════════════════════════════════════════════════
// TYPES
// ═══════════════════════════════════════════════════════════════

interface WorkspaceParcel {
  id: string;
  name: string;
  price_crore: number;
  area_acres: number;
  zone_type: string;
  location_lat: number;
  location_lng: number;
  water_score: number;
  electricity_score: number;
  sewage_score: number;
  road_score: number;
  projected_return_pct: number;
  verification_status: string;
  surrounding_notes: string;
  price_per_acre_crore?: number;
  geometry_type?: string;
  geojson_geometry?: any;
  market_benchmark_2026?: {
    base_year: number;
    base_rate_per_acre_crore: number;
    base_rate_per_sqft_inr: number;
    market_rate_2026_per_acre_crore: number;
    market_rate_2026_per_sqft_inr: number;
    plotted_benchmark_2026: string;
    flat_rate_2026_per_sqft_inr?: string;
    commercial_rent_2026_sqft_month: string;
    capital_appreciation_pct: number;
    cagr_pct: number;
    key_growth_driver: string;
  };
}

interface ScenarioParams {
  development_type: string;
  custom_target_fsi: number | null;
  custom_construction_cost_sqft: number | null;
  projected_selling_price_sqft: number | null;
  investment_horizon_years: number;
  discount_rate_pct: number;
  target_occupancy_pct: number;
  rental_rate_sqft_per_month: number | null;
  exit_cap_rate_pct: number;
  contingency_pct: number;
}

interface QuantumParams {
  budget_crore: number;
  qaoa_depth_p: number;
  qaoa_shots: number;
  seed: number;
  include_classical: boolean;
}

interface FeasibilityResult {
  development_type: string;
  permissible_fsi: number;
  land_area_sqft: number;
  built_up_area_sqft: number;
  construction_cost_per_sqft: number;
  land_acquisition_cost_crore: number;
  construction_cost_crore: number;
  total_project_cost_crore: number;
  projected_selling_price_sqft: number;
  projected_gdv_crore: number;
  estimated_margin_crore: number;
  roi_pct: number;
  estimated_duration_months: number;
  infrastructure_requirements: string[];
  development_constraints: string[];
  capex_breakdown_structured?: Array<{
    code: string;
    category: string;
    amount_crore: number;
    cost_per_sqft_inr?: number | null;
    cost_per_acre_crore?: number | null;
    share_of_capex_pct: number;
    cost_source: string;
    source_date: string;
    verification_status: string;
    notes?: string;
  }>;
  capex_accounting_metadata?: Record<string, any>;
}

interface FinancialScenario {
  scenario_name: string;
  projected_gdv_crore: number;
  total_project_cost_crore: number;
  net_profit_crore: number;
  margin_pct: number;
  roi_pct: number;
}

interface CashFlowYear {
  year: number;
  milestone: string;
  outflow_crore: number;
  inflow_crore: number;
  net_cashflow_crore: number;
}

interface FinancialResult {
  parcel_id: string;
  land_cost_crore: number;
  scenarios: Record<string, FinancialScenario>;
  cashflow_timeline: CashFlowYear[];
  break_even_sales_pct: number;
}

interface WorkspaceData {
  workspace_id: string;
  parcel_id: string;
  elapsed_ms: number;
  parcel: WorkspaceParcel & { data_provenance: string };
  feasibility: FeasibilityResult;
  financials: FinancialResult;
  infrastructure: Record<string, any>;
  market_comparables: WorkspaceParcel[];
  quantum_result: QuantumResult | null;
  area_infrastructure_programmes?: Array<{
    programme_id: string;
    project_name: string;
    micro_market: string;
    reported_budget_crore: number;
    budget_spent_crore: number | null;
    budget_spent_status: string;
    approval_status: string;
    approval_status_label: string;
    is_individual_parcel_capex: boolean;
    source: string;
    announcement_date: string;
    accounting_rule: string;
  }>;
  all_area_infrastructure_programmes?: Array<any>;
}

interface QuantumResult {
  status: string;
  elapsed_ms: number;
  workflow_id: string;
  reproducibility_hash: string;
  timestamp: string;
  qaoa_solution: {
    selected_parcels: Array<{ id: string; name: string; cost_crore: number; roi_percent: number }>;
    total_cost_crore: number;
    total_expected_return_crore?: number;
    net_profit_crore?: number;
    roi_percent: number;
    is_budget_feasible: boolean;
    budget_utilized_percent: number;
  };
  qaoa_circuit_metrics: {
    circuit_depth_p: number;
    actual_circuit_depth?: number;
    num_qubits: number;
    num_parameters?: number;
    total_gates?: number;
    two_qubit_gates?: number;
    gate_counts?: Record<string, number>;
    optimizer: string;
    shots: number;
    optimal_energy: number;
    expected_energy?: number | null;
    ground_state_probability?: number | null;
    qaoa_runtime_ms: number;
    optimal_gammas?: number[];
    optimal_betas?: number[];
  };
  measurement_distribution: Array<{
    bitstring: string;
    counts?: number;
    count?: number;
    probability?: number;
    percentage?: number;
    energy?: number | null;
    is_optimal?: boolean;
  }>;
  classical_comparisons: Array<{
    solver_name: string;
    solver_type: string;
    optimal_bitstring: string;
    selected_parcel_names: string[];
    total_cost_crore: number;
    total_return_crore?: number;
    expected_net_return_crore?: number;
    objective_value: number;
    exact_classical_optimum?: number;
    energy: number;
    exact_qubo_minimum_energy?: number;
    qubo_energy_delta?: number;
    penalty_contribution?: number;
    is_feasible: boolean;
    runtime_ms: number;
    approximation_ratio: number | null;
    approximation_ratio_display?: string;
  }>;
  qubo_formulation: Record<string, any>;
  ising_formulation: Record<string, any>;
  validation_report?: {
    is_feasible: boolean;
    total_violation: number;
    original_objective: number;
    qubo_energy: number;
    ising_energy: number;
    energy_difference: number;
    energy_equivalence_valid: boolean;
    optimality_gap: number;
    constraints_evaluated: Array<any>;
  };
  hardware_disclosure: string;
}

// Calculation status type
type CalcStatus = "idle" | "pending" | "executing" | "completed" | "failed";

// ═══════════════════════════════════════════════════════════════
// DEFAULTS
// ═══════════════════════════════════════════════════════════════

const DEFAULT_SCENARIO: ScenarioParams = {
  development_type: "mixed",
  custom_target_fsi: null,
  custom_construction_cost_sqft: null,
  projected_selling_price_sqft: null,
  investment_horizon_years: 5,
  discount_rate_pct: 12.0,
  target_occupancy_pct: 85.0,
  rental_rate_sqft_per_month: null,
  exit_cap_rate_pct: 8.5,
  contingency_pct: 5.0,
};

const DEFAULT_QUANTUM: QuantumParams = {
  budget_crore: 40.0,
  qaoa_depth_p: 2,
  qaoa_shots: 2048,
  seed: 42,
  include_classical: true,
};

// ═══════════════════════════════════════════════════════════════
// UTILITY COMPONENTS
// ═══════════════════════════════════════════════════════════════

function StatusBadge({ status }: { status: CalcStatus }) {
  const map = {
    idle: { icon: Clock, color: "text-slate-400", label: "Idle" },
    pending: { icon: Clock, color: "text-amber-500", label: "Pending" },
    executing: { icon: Loader2, color: "text-blue-500", label: "Calculating…", spin: true },
    completed: { icon: CheckCircle2, color: "text-emerald-500", label: "Done" },
    failed: { icon: XCircle, color: "text-red-500", label: "Failed" },
  }[status];

  const Icon = map.icon;
  return (
    <span className={cn("flex items-center gap-1 text-[10px] font-medium", map.color)}>
      <Icon className={cn("h-3 w-3", (map as any).spin && "animate-spin")} />
      {map.label}
    </span>
  );
}

function MetricCard({
  label,
  value,
  unit,
  sub,
  color = "slate",
  trend,
}: {
  label: string;
  value: string | number;
  unit?: string;
  sub?: string;
  color?: "blue" | "emerald" | "amber" | "red" | "slate" | "purple";
  trend?: "up" | "down" | "neutral";
}) {
  const colors = {
    blue: "bg-blue-50 border-blue-200 text-blue-700",
    emerald: "bg-emerald-50 border-emerald-200 text-emerald-700",
    amber: "bg-amber-50 border-amber-200 text-amber-700",
    red: "bg-red-50 border-red-200 text-red-700",
    slate: "bg-slate-50 border-slate-200 text-slate-700",
    purple: "bg-purple-50 border-purple-200 text-purple-700",
  }[color];

  return (
    <div className={cn("rounded-xl border p-3", colors)}>
      <div className="text-[10px] font-semibold uppercase tracking-wider opacity-70">{label}</div>
      <div className="mt-1 flex items-baseline gap-1">
        <span className="text-lg font-bold">{value}</span>
        {unit && <span className="text-xs opacity-70">{unit}</span>}
        {trend === "up" && <TrendingUp className="ml-1 h-3 w-3 text-emerald-500" />}
        {trend === "down" && <TrendingDown className="ml-1 h-3 w-3 text-red-500" />}
      </div>
      {sub && <div className="mt-0.5 text-[10px] opacity-60">{sub}</div>}
    </div>
  );
}

function SectionHeader({ icon: Icon, title, right }: { icon: any; title: string; right?: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between border-b border-slate-100 pb-2 mb-3">
      <div className="flex items-center gap-2">
        <Icon className="h-4 w-4 text-blue-600" />
        <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider">{title}</h3>
      </div>
      {right}
    </div>
  );
}

function ProvBadge({ status }: { status: string }) {
  const colors: Record<string, string> = {
    VERIFIED_OFFICIAL: "bg-emerald-100 text-emerald-700",
    VERIFIED_OPEN_DATA: "bg-blue-100 text-blue-700",
    ESTIMATED: "bg-amber-100 text-amber-700",
    SYNTHETIC: "bg-orange-100 text-orange-700",
    UNAVAILABLE: "bg-slate-100 text-slate-500",
  };
  return (
    <span className={cn("rounded-full px-2 py-0.5 text-[9px] font-semibold uppercase tracking-wider", colors[status] ?? "bg-slate-100 text-slate-500")}>
      {status?.replace(/_/g, " ")}
    </span>
  );
}

// ═══════════════════════════════════════════════════════════════
// CIRCUIT VISUALIZER
// ═══════════════════════════════════════════════════════════════

function CircuitViz({ metrics }: { metrics: QuantumResult["qaoa_circuit_metrics"] }) {
  const qubits = Math.min(metrics.num_qubits, 8); // Render max 8 for readability
  const depth = metrics.circuit_depth_p;
  const gammas = metrics.optimal_gammas ?? [];
  const betas = metrics.optimal_betas ?? [];

  return (
    <div className="rounded-xl border border-slate-700 bg-slate-950 p-4 font-mono">
      <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
        <span className="text-[10px] font-bold text-slate-300 uppercase">
          Executed QAOA Ansatz (p={depth})
        </span>
        <span className="text-[10px] text-slate-400">
          {metrics.num_qubits} qubits · Depth {metrics.actual_circuit_depth ?? "—"} · {metrics.total_gates ?? "—"} gates ({metrics.two_qubit_gates ?? "—"} RZZ)
        </span>
      </div>
      <div className="space-y-1.5">
        {Array.from({ length: qubits }, (_, i) => (
          <div key={i} className="flex items-center gap-1 overflow-x-auto">
            <span className="w-10 shrink-0 text-right text-[9px] text-blue-400">q[{i}]─</span>
            <div className="flex items-center gap-0.5">
              <div className="rounded bg-slate-800 px-1.5 py-0.5 text-[9px] text-slate-300">|0⟩</div>
              <div className="h-px w-2 bg-slate-600"></div>
              <div className="rounded border border-blue-500 bg-blue-950 px-1.5 py-0.5 text-[9px] text-blue-300 font-bold">H</div>
              <div className="h-px w-2 bg-slate-600"></div>
              {Array.from({ length: depth }, (_, p) => (
                <span key={p} className="flex items-center gap-0.5">
                  {i < qubits - 1 && (
                    <>
                      <div className="rounded border border-cyan-600 bg-cyan-950 px-1 py-0.5 text-[9px] text-cyan-300">
                        Rzz({gammas[p] !== undefined ? gammas[p].toFixed(2) : `γ${p + 1}`})
                      </div>
                      <div className="h-px w-1 bg-slate-600"></div>
                    </>
                  )}
                  <div className="rounded border border-amber-500 bg-amber-950 px-1.5 py-0.5 text-[9px] text-amber-300">
                    Rz({gammas[p] !== undefined ? gammas[p].toFixed(2) : `γ${p + 1}`})
                  </div>
                  <div className="h-px w-1 bg-slate-600"></div>
                  <div className="rounded border border-purple-500 bg-purple-950 px-1.5 py-0.5 text-[9px] text-purple-300">
                    Rx({betas[p] !== undefined ? betas[p].toFixed(2) : `β${p + 1}`})
                  </div>
                  <div className="h-px w-1 bg-slate-600"></div>
                </span>
              ))}
              <div className="h-px w-2 bg-slate-600"></div>
              <div className="rounded border border-slate-500 bg-slate-800 px-1.5 py-0.5 text-[9px] text-slate-300">M</div>
            </div>
          </div>
        ))}
        {metrics.num_qubits > qubits && (
          <div className="text-[9px] text-slate-500 ml-10">
            ... +{metrics.num_qubits - qubits} more qubits (incl. budget slack bits)
          </div>
        )}
      </div>
      <div className="mt-2 flex flex-wrap gap-3 text-[9px] text-slate-500">
        <span>■ H: Hadamard</span>
        <span>■ Rzz: 2-Qubit Coupling</span>
        <span>■ Rz: Linear Field (γ)</span>
        <span>■ Rx: Mixer (β)</span>
        <span>■ M: Measure</span>
      </div>
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════
// LEFT PANEL — REAL ESTATE INTELLIGENCE
// ═══════════════════════════════════════════════════════════════

function LeftPanel({
  parcels,
  selectedId,
  onSelect,
  workspaceData,
  scenario,
  onScenarioChange,
  calcStatus,
}: {
  parcels: WorkspaceParcel[];
  selectedId: string | null;
  onSelect: (id: string) => void;
  workspaceData: WorkspaceData | null;
  scenario: ScenarioParams;
  onScenarioChange: (key: keyof ScenarioParams, value: any) => void;
  calcStatus: CalcStatus;
}) {
  const [expandedSection, setExpandedSection] = useState<string>("parcel");
  const [isMapExpanded, setIsMapExpanded] = useState(false);

  const toggleSection = (s: string) =>
    setExpandedSection((prev) => (prev === s ? "" : s));

  const feas = workspaceData?.feasibility;
  const fin = workspaceData?.financials;
  const parcel = workspaceData?.parcel;
  const baseline = fin?.scenarios?.baseline;

  return (
    <div className="flex h-full flex-col overflow-hidden bg-white">
      {/* Panel Header */}
      <div className="flex items-center gap-2 border-b border-slate-200 bg-slate-50 px-4 py-3">
        <Building2 className="h-4 w-4 text-blue-600" />
        <span className="text-xs font-bold text-slate-800 uppercase tracking-wider">Real Estate Intelligence</span>
        <div className="ml-auto">
          <StatusBadge status={calcStatus} />
        </div>
      </div>

      <div className="flex-1 overflow-y-auto space-y-0 divide-y divide-slate-100">

        {/* ── PARCEL SELECTOR ── */}
        <div className="p-4">
          <SectionHeader icon={MapPin} title="Parcel Selector" />
          <div className="space-y-1.5 max-h-44 overflow-y-auto pr-1">
            {parcels.map((p) => (
              <button
                key={p.id}
                onClick={() => onSelect(p.id)}
                className={cn(
                  "w-full rounded-xl border px-3 py-2.5 text-left transition-all",
                  selectedId === p.id
                    ? "border-blue-400 bg-blue-50 shadow-sm"
                    : "border-slate-200 hover:border-slate-300 hover:bg-slate-50"
                )}
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-slate-900">{p.name}</span>
                  <span className="text-[10px] font-mono text-slate-500">{p.id}</span>
                </div>
                <div className="mt-0.5 flex items-center gap-2 text-[10px] text-slate-500">
                  <span>₹{p.price_crore} Cr</span>
                  <span>·</span>
                  <span>{p.area_acres} Acres</span>
                  <span>·</span>
                  <span className="capitalize">{p.zone_type}</span>
                  <ProvBadge status={p.verification_status} />
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* ── PARCEL DETAILS ── */}
        {parcel && (
          <div className="p-4">
            <SectionHeader
              icon={Database}
              title="Parcel Profile"
              right={
                <button onClick={() => toggleSection("parcel")} className="text-slate-400 hover:text-slate-600">
                  {expandedSection === "parcel" ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />}
                </button>
              }
            />
            <div className="grid grid-cols-2 gap-2">
              <MetricCard label="Land Cost" value={`₹${parcel.price_crore}`} unit="Cr" color="slate" />
              <MetricCard label="Area" value={parcel.area_acres} unit="Acres" color="slate" />
              <MetricCard label="Price / Acre" value={`₹${parcel.price_per_acre_crore?.toFixed(2) ?? "—"}`} unit="Cr" color="slate" />
              <MetricCard label="Projected Return" value={`${parcel.projected_return_pct}%`} color="emerald" trend="up" />
            </div>
            {expandedSection === "parcel" && (
              <div className="mt-3 space-y-2">
                <div className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">Infrastructure Scores</div>
                <div className="space-y-1">
                  {[
                    { label: "Water", score: parcel.water_score },
                    { label: "Electricity", score: parcel.electricity_score },
                    { label: "Sewage", score: parcel.sewage_score },
                    { label: "Road", score: parcel.road_score },
                  ].map(({ label, score }) => {
                    const pct = score <= 1 ? Math.round(score * 100) : Math.round(score);
                    return (
                      <div key={label} className="flex items-center gap-2">
                        <span className="w-20 text-[10px] text-slate-500">{label}</span>
                        <div className="flex-1 rounded-full bg-slate-100 h-1.5">
                          <div
                            className={cn("h-1.5 rounded-full", pct >= 75 ? "bg-emerald-400" : pct >= 50 ? "bg-amber-400" : "bg-red-400")}
                            style={{ width: `${Math.min(100, Math.max(0, pct))}%` }}
                          />
                        </div>
                        <span className="text-[10px] font-mono text-slate-600">{pct}%</span>
                      </div>
                    );
                  })}
                </div>
                {parcel.surrounding_notes && (
                  <div className="rounded-lg bg-slate-50 p-2 text-[10px] text-slate-600">{parcel.surrounding_notes}</div>
                )}
              </div>
            )}

            {/* 2020 Baseline vs 2026 Ground Market Reality & Appreciation */}
            {parcel.market_benchmark_2026 && (
              <div className="mt-3 rounded-xl border border-blue-200/90 bg-gradient-to-br from-blue-50/70 via-indigo-50/40 to-white p-3 shadow-xs">
                <div className="flex items-center justify-between pb-2 border-b border-blue-100">
                  <div className="flex items-center gap-1.5">
                    <TrendingUp className="h-3.5 w-3.5 text-blue-600" />
                    <span className="text-[10px] font-bold text-slate-800 uppercase tracking-wider">
                      2020 Base vs 2026 Ground Reality
                    </span>
                  </div>
                  <span className="text-[9px] font-mono px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 font-bold border border-emerald-200">
                    +{parcel.market_benchmark_2026.capital_appreciation_pct}% Gain
                  </span>
                </div>

                <div className="mt-2.5 grid grid-cols-2 gap-2 text-[10px]">
                  <div className="rounded-lg bg-white/95 p-2 border border-slate-200/80 shadow-2xs">
                    <div className="text-[9px] text-slate-500 font-medium">2020 Base (Ready Reckoner)</div>
                    <div className="font-mono font-bold text-slate-800 text-xs mt-0.5">
                      ₹{parcel.market_benchmark_2026.base_rate_per_acre_crore} Cr / Acre
                    </div>
                    <div className="text-[9px] text-slate-400 font-mono">
                      (₹{parcel.market_benchmark_2026.base_rate_per_sqft_inr.toLocaleString()} / sq.ft)
                    </div>
                  </div>

                  <div className="rounded-lg bg-white/95 p-2 border border-blue-200 shadow-2xs">
                    <div className="text-[9px] text-blue-700 font-semibold flex items-center justify-between">
                      <span>2026 Ground Market</span>
                      <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />
                    </div>
                    <div className="font-mono font-bold text-blue-700 text-xs mt-0.5">
                      ₹{parcel.market_benchmark_2026.market_rate_2026_per_acre_crore} Cr / Acre
                    </div>
                    <div className="text-[9px] text-blue-500 font-mono">
                      (₹{parcel.market_benchmark_2026.market_rate_2026_per_sqft_inr.toLocaleString()} / sq.ft)
                    </div>
                  </div>
                </div>

                <div className="mt-2 space-y-1.5 bg-white/85 rounded-lg p-2.5 border border-slate-200/60 text-[10px]">
                  <div className="flex justify-between items-center">
                    <span className="text-slate-500">Retail Plotted Rate:</span>
                    <span className="font-semibold text-slate-800 text-right">{parcel.market_benchmark_2026.plotted_benchmark_2026}</span>
                  </div>
                  {parcel.market_benchmark_2026.flat_rate_2026_per_sqft_inr && (
                    <div className="flex justify-between items-center">
                      <span className="text-slate-500">Apartment / Built Rate:</span>
                      <span className="font-mono font-medium text-slate-700">{parcel.market_benchmark_2026.flat_rate_2026_per_sqft_inr}</span>
                    </div>
                  )}
                  <div className="flex justify-between items-center">
                    <span className="text-slate-500">Commercial / Shed Rent:</span>
                    <span className="font-mono font-medium text-slate-700">{parcel.market_benchmark_2026.commercial_rent_2026_sqft_month}</span>
                  </div>
                  <div className="flex justify-between items-center pt-1 border-t border-slate-100">
                    <span className="text-slate-500 font-medium">5-Yr Annualized CAGR:</span>
                    <span className="font-mono font-bold text-emerald-700">+{parcel.market_benchmark_2026.cagr_pct}% p.a.</span>
                  </div>
                </div>

                <div className="mt-1.5 text-[9px] text-slate-500 leading-tight">
                  <span className="font-semibold text-slate-700">Growth Catalyst: </span>
                  {parcel.market_benchmark_2026.key_growth_driver}
                </div>
              </div>
            )}

            {/* Embedded GIS Parcel Map */}
            <div className="mt-3">
              <div className="flex items-center justify-between text-[10px] font-semibold text-slate-500 uppercase tracking-wider mb-1.5">
                <span>GIS Parcel Boundary & Location</span>
                <button
                  type="button"
                  onClick={() => setIsMapExpanded(!isMapExpanded)}
                  className="flex items-center gap-1 text-[10px] font-medium text-blue-600 hover:text-blue-700 transition-colors normal-case"
                  title={isMapExpanded ? "Collapse map height" : "Expand map height"}
                >
                  {isMapExpanded ? (
                    <>
                      <Minimize2 className="h-3 w-3" />
                      <span>Compact</span>
                    </>
                  ) : (
                    <>
                      <Maximize2 className="h-3 w-3" />
                      <span>Expand</span>
                    </>
                  )}
                </button>
              </div>
              <div className={cn("w-full rounded-xl overflow-hidden border border-slate-200 transition-all duration-200", isMapExpanded ? "h-80" : "h-64")}>
                <MassingMap3D
                  compact={true}
                  massingData={null}
                  activeCoords={[parcel.location_lat, parcel.location_lng]}
                  parcelGeojson={parcel.geojson_geometry}
                  parcelName={parcel.name}
                  verificationStatus={parcel.verification_status}
                  selectedBlockId={null}
                />
              </div>
            </div>
          </div>
        )}

        {/* ── SCENARIO INPUTS ── */}
        {parcel && (
          <div className="p-4">
            <SectionHeader icon={Calculator} title="Scenario Inputs" />
            <div className="space-y-3">
              <div>
                <label className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">Development Typology</label>
                <select
                  value={scenario.development_type}
                  onChange={(e) => onScenarioChange("development_type", e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-200 bg-white px-2 py-1.5 text-xs text-slate-800 focus:border-blue-400 focus:outline-none"
                >
                  <option value="mixed">Mixed Use</option>
                  <option value="residential">Residential</option>
                  <option value="commercial">Commercial</option>
                  <option value="industrial">Industrial</option>
                </select>
              </div>

              {[
                { key: "custom_target_fsi", label: "Custom FSI Override", placeholder: "Default from regulations", step: 0.1 },
                { key: "custom_construction_cost_sqft", label: "Construction Cost (₹/sqft)", placeholder: "Default from typology", step: 100 },
                { key: "projected_selling_price_sqft", label: "Selling Price (₹/sqft)", placeholder: "Default market rate", step: 100 },
              ].map(({ key, label, placeholder, step }) => (
                <div key={key}>
                  <label className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">{label}</label>
                  <input
                    type="number"
                    value={(scenario as any)[key] ?? ""}
                    onChange={(e) =>
                      onScenarioChange(
                        key as keyof ScenarioParams,
                        e.target.value === "" ? null : parseFloat(e.target.value)
                      )
                    }
                    placeholder={placeholder}
                    step={step}
                    className="mt-1 w-full rounded-lg border border-slate-200 bg-white px-2 py-1.5 text-xs text-slate-800 placeholder:text-slate-400 focus:border-blue-400 focus:outline-none"
                  />
                </div>
              ))}

              <div className="grid grid-cols-2 gap-2">
                {[
                  { key: "discount_rate_pct", label: "Discount Rate %", step: 0.5 },
                  { key: "exit_cap_rate_pct", label: "Exit Cap Rate %", step: 0.5 },
                  { key: "target_occupancy_pct", label: "Occupancy %", step: 5 },
                  { key: "investment_horizon_years", label: "Horizon (yrs)", step: 1 },
                ].map(({ key, label, step }) => (
                  <div key={key}>
                    <label className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">{label}</label>
                    <input
                      type="number"
                      value={(scenario as any)[key]}
                      onChange={(e) =>
                        onScenarioChange(key as keyof ScenarioParams, parseFloat(e.target.value))
                      }
                      step={step}
                      className="mt-1 w-full rounded-lg border border-slate-200 bg-white px-2 py-1.5 text-xs text-slate-800 focus:border-blue-400 focus:outline-none"
                    />
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* ── FEASIBILITY ── */}
        {feas && (
          <div className="p-4">
            <SectionHeader icon={Shield} title="Development Feasibility (All-In Baseline)" />
            <div className="grid grid-cols-2 gap-2 mb-3">
              <MetricCard label="Permissible FSI" value={feas.permissible_fsi.toFixed(2)} color="blue" />
              <MetricCard label="Built-Up Area" value={(feas.built_up_area_sqft / 1000).toFixed(0)} unit="K sqft" color="blue" />
              <MetricCard label="All-In CAPEX (A–H)" value={`₹${feas.total_project_cost_crore.toFixed(2)}`} unit="Cr" color="amber" />
              <MetricCard label="Est. GDV (Heuristic)" value={`₹${feas.projected_gdv_crore.toFixed(1)}`} unit="Cr" color="emerald" />
              <MetricCard label="Est. Margin" value={`₹${feas.estimated_margin_crore.toFixed(1)}`} unit="Cr" color="emerald" trend="up" />
              <MetricCard label="Dev. Margin ROI (Unann.)" value={`${feas.roi_pct.toFixed(1)}%`} color="emerald" trend="up" />
            </div>
            <div className="rounded-lg border border-slate-200 bg-slate-50 p-2.5 mb-2 text-[10px] text-slate-600 space-y-1">
              <div className="font-semibold text-slate-700 uppercase tracking-wider text-[9px]">
                Active Development Assumptions
              </div>
              <div className="font-mono text-[9.5px] leading-relaxed">
                Typology: <span className="font-semibold text-slate-800 capitalize">{feas.development_type}</span> ·{" "}
                Land: <span className="font-semibold text-slate-800">{Math.round(feas.land_area_sqft).toLocaleString()} sq.ft</span> ·{" "}
                Const. Rate: <span className="font-semibold text-slate-800">₹{feas.construction_cost_per_sqft.toLocaleString()}/sqft</span> ·{" "}
                Est. Sell Price: <span className="font-semibold text-slate-800">₹{feas.projected_selling_price_sqft.toLocaleString()}/sqft</span> ·{" "}
                Horizon: <span className="font-semibold text-slate-800">{scenario.investment_horizon_years} yrs</span> ·{" "}
                Disc. Rate: <span className="font-semibold text-slate-800">{scenario.discount_rate_pct}%</span> ·{" "}
                Exit Cap: <span className="font-semibold text-slate-800">{scenario.exit_cap_rate_pct}%</span> ·{" "}
                Occupancy: <span className="font-semibold text-slate-800">{scenario.target_occupancy_pct}%</span>
              </div>
            </div>
            <div className="rounded-lg border border-blue-100 bg-blue-50 p-2 mb-3">
              <div className="text-[10px] font-semibold text-blue-700 uppercase tracking-wider mb-1">Feasibility Note</div>
              <div className="text-[10px] text-blue-600">
                All-in CAPEX (A–H) includes Land, Site Prep, Construction, Internal/External Infra, IDC Financing (60% LTV @ 10.5% p.a.), Approvals &amp; 5% Contingency. GDV &amp; ROI are indicative unannualized estimates (≠ annualized IRR), not verified market returns. {feas.development_constraints?.[0] ?? ""}
              </div>
            </div>

            {/* Restructured A-H CAPEX Breakdown */}
            {feas.capex_breakdown_structured && feas.capex_breakdown_structured.length > 0 && (
              <div className="mt-3">
                <div className="flex items-center justify-between mb-1.5">
                  <span className="text-[10px] font-semibold text-slate-600 uppercase tracking-wider">
                    Structured CAPEX Breakdown (A–H)
                  </span>
                  <span className="text-[9px] font-mono text-emerald-700 bg-emerald-50 border border-emerald-200 px-1.5 py-0.5 rounded">
                    Zero Double-Counting
                  </span>
                </div>
                <div className="rounded-xl border border-slate-200 overflow-hidden">
                  <table className="w-full text-[10px]">
                    <thead className="bg-slate-50 text-slate-500 border-b border-slate-200">
                      <tr>
                        <th className="text-left px-2 py-1.5 font-semibold">Category</th>
                        <th className="text-right px-2 py-1.5 font-semibold">₹ Cr</th>
                        <th className="text-right px-2 py-1.5 font-semibold">₹/sqft</th>
                        <th className="text-right px-2 py-1.5 font-semibold">Share</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {feas.capex_breakdown_structured.map((item) => (
                        <tr key={item.code} className="hover:bg-slate-50/70">
                          <td className="px-2 py-1.5">
                            <div className="font-medium text-slate-800">{item.code}. {item.category}</div>
                            <div className="text-[9px] text-slate-400">
                              {item.cost_source} ({item.source_date}) · {item.verification_status}
                            </div>
                          </td>
                          <td className="px-2 py-1.5 text-right font-mono font-semibold text-slate-800">
                            {Number(item.amount_crore).toFixed(2)}
                          </td>
                          <td className="px-2 py-1.5 text-right font-mono text-slate-600">
                            {item.cost_per_sqft_inr ? `₹${Math.round(item.cost_per_sqft_inr).toLocaleString()}` : "—"}
                          </td>
                          <td className="px-2 py-1.5 text-right font-mono text-slate-500">
                            {item.share_of_capex_pct.toFixed(1)}%
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* Area-Level Public Infrastructure Programmes (Excluded from Parcel CAPEX) */}
            {workspaceData?.area_infrastructure_programmes && workspaceData.area_infrastructure_programmes.length > 0 && (
              <div className="mt-3 rounded-xl border border-amber-200 bg-amber-50/70 p-2.5">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-[10px] font-bold text-amber-900 uppercase tracking-wider">
                    Area-Level Public Infrastructure Context
                  </span>
                  <span className="text-[9px] font-mono font-semibold bg-white text-amber-800 border border-amber-300 px-1.5 py-0.5 rounded">
                    EXCLUDED FROM PARCEL CAPEX
                  </span>
                </div>
                <div className="space-y-1.5">
                  {workspaceData.area_infrastructure_programmes.map((prog) => (
                    <div key={prog.programme_id} className="rounded-lg bg-white/80 border border-amber-200/80 p-2 text-[10px]">
                      <div className="flex justify-between font-semibold text-slate-800">
                        <span>{prog.project_name}</span>
                        <span className="font-mono text-amber-800">₹{Number(prog.reported_budget_crore).toLocaleString()} Cr</span>
                      </div>
                      <div className="text-[9px] text-slate-600 mt-0.5">
                        {prog.approval_status_label} · Spent: {prog.budget_spent_crore === null ? "Unknown / Unconfirmed" : `₹${prog.budget_spent_crore} Cr`}
                      </div>
                      <div className="text-[9px] text-amber-800 mt-0.5">{prog.accounting_rule}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* ── FINANCIAL ANALYSIS ── */}
        {fin && baseline && (
          <div className="p-4">
            <SectionHeader icon={TrendingUp} title="Financial Analysis" />

            {/* 3-scenario comparison */}
            <div className="mb-3 space-y-1.5">
              {Object.entries(fin.scenarios).map(([key, s]) => (
                <div key={key} className={cn(
                  "flex items-center justify-between rounded-lg px-3 py-2 text-[11px]",
                  key === "baseline" ? "bg-blue-50 border border-blue-200" : "bg-slate-50 border border-slate-200"
                )}>
                  <span className="font-semibold capitalize text-slate-700">{s.scenario_name}</span>
                  <div className="flex gap-3 text-slate-600">
                    <span>GDV: ₹{s.projected_gdv_crore.toFixed(1)} Cr</span>
                    <span className={s.roi_pct > 0 ? "text-emerald-600 font-semibold" : "text-red-600 font-semibold"}>
                      ROI: {s.roi_pct.toFixed(1)}%
                    </span>
                  </div>
                </div>
              ))}
            </div>

            {/* Cash flow chart */}
            {fin.cashflow_timeline?.length > 0 && (
              <div>
                <div className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider mb-2">Cash Flow Timeline</div>
                <ResponsiveContainer width="100%" height={120}>
                  <BarChart data={fin.cashflow_timeline} margin={{ top: 2, right: 2, bottom: 2, left: 2 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                    <XAxis dataKey="year" tick={{ fontSize: 9 }} />
                    <YAxis tick={{ fontSize: 9 }} />
                    <Tooltip
                      formatter={(v: any) => [`₹${Number(v).toFixed(1)} Cr`]}
                      contentStyle={{ fontSize: 10 }}
                    />
                    <Bar dataKey="outflow_crore" fill="#f87171" name="Outflow" />
                    <Bar dataKey="inflow_crore" fill="#34d399" name="Inflow" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}

            <div className="mt-2 rounded-lg bg-slate-50 px-3 py-2 text-[10px] text-slate-500">
              Break-even at {fin.break_even_sales_pct?.toFixed(1)}% sales absorption
            </div>
          </div>
        )}

        {/* ── MARKET COMPARABLES ── */}
        {workspaceData?.market_comparables && workspaceData.market_comparables.length > 0 && (
          <div className="p-4">
            <SectionHeader icon={BarChart3} title="Market Comparables" />
            <div className="space-y-1.5">
              {workspaceData.market_comparables.slice(0, 5).map((c) => (
                <div key={c.id} className="flex items-center justify-between rounded-lg border border-slate-200 px-3 py-2 text-[10px]">
                  <div>
                    <div className="font-semibold text-slate-800">{c.name}</div>
                    <div className="text-slate-500 capitalize">{c.zone_type} · {c.area_acres} Ac</div>
                  </div>
                  <div className="text-right">
                    <div className="font-mono font-semibold text-slate-700">₹{c.price_crore} Cr</div>
                    <div className="text-slate-500">
                      {c.price_per_acre_crore ? `₹${Number(c.price_per_acre_crore).toFixed(2)}/Ac` : "—"}
                    </div>
                  </div>
                </div>
              ))}
            </div>
            <div className="mt-2 rounded-lg bg-amber-50 border border-amber-200 p-2 text-[10px] text-amber-700">
              <Info className="inline h-3 w-3 mr-1" />
              Market data sourced from PMRDA registration records and open datasets. Status: ESTIMATED.
              Not verified individual sale transactions.
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════
// RIGHT PANEL — QUANTUM ENGINE
// ═══════════════════════════════════════════════════════════════

function RightPanel({
  quantumParams,
  onQuantumParamChange,
  onRunQuantum,
  quantumStatus,
  quantumResult,
  quantumError,
  quantumStale,
}: {
  quantumParams: QuantumParams;
  onQuantumParamChange: (key: keyof QuantumParams, value: any) => void;
  onRunQuantum: () => void;
  quantumStatus: CalcStatus;
  quantumResult: QuantumResult | null;
  quantumError: string | null;
  quantumStale: boolean;
}) {
  const [showQUBO, setShowQUBO] = useState(false);
  const [showIsing, setShowIsing] = useState(false);

  const topMeasurements = [...(quantumResult?.measurement_distribution ?? [])]
    .map((m) => ({
      ...m,
      counts: m.counts ?? m.count ?? 0,
      percentage: m.percentage ?? ((m.probability ?? 0) * 100),
    }))
    .sort((a, b) => b.counts - a.counts)
    .slice(0, 10);

  const classicalOnly = (quantumResult?.classical_comparisons ?? []).filter(
    (c) => c.solver_type !== "QUANTUM_APPROXIMATE"
  );
  const qaoaCompEntry = (quantumResult?.classical_comparisons ?? []).find(
    (c) => c.solver_type === "QUANTUM_APPROXIMATE"
  );

  return (
    <div className="flex h-full flex-col overflow-hidden bg-slate-900">
      {/* Panel Header */}
      <div className="flex items-center gap-2 border-b border-slate-700 bg-slate-800 px-4 py-3">
        <Atom className="h-4 w-4 text-blue-400" />
        <span className="text-xs font-bold text-slate-200 uppercase tracking-wider">Live Quantum Engine</span>
        <div className="ml-auto flex items-center gap-2">
          <span className="rounded-full bg-amber-900 px-2 py-0.5 text-[9px] font-semibold text-amber-300 uppercase">
            Qiskit Aer CPU Sim
          </span>
          <StatusBadge status={quantumStatus} />
        </div>
      </div>

      <div className="flex-1 overflow-y-auto space-y-0 divide-y divide-slate-700/50">

        {/* ── QUANTUM PARAMETERS ── */}
        <div className="p-4">
          <div className="flex items-center gap-2 mb-3">
            <Target className="h-3.5 w-3.5 text-blue-400" />
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Optimization Parameters</span>
          </div>
          <div className="grid grid-cols-2 gap-3">
            {[
              { key: "budget_crore", label: "Portfolio Budget (₹ Cr)", step: 5, min: 1 },
              { key: "qaoa_depth_p", label: "QAOA Depth p", step: 1, min: 1, max: 5 },
              { key: "qaoa_shots", label: "Measurement Shots", step: 512, min: 100, max: 10000 },
              { key: "seed", label: "Reproducibility Seed", step: 1, min: 0 },
            ].map(({ key, label, step, min, max }) => (
              <div key={key}>
                <label className="text-[9px] font-semibold text-slate-500 uppercase tracking-wider">{label}</label>
                <input
                  type="number"
                  value={(quantumParams as any)[key]}
                  onChange={(e) => onQuantumParamChange(key as keyof QuantumParams, parseFloat(e.target.value))}
                  step={step}
                  min={min}
                  max={max}
                  className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-800 px-2 py-1.5 text-xs text-slate-200 focus:border-blue-500 focus:outline-none"
                />
              </div>
            ))}
          </div>
          <div className="mt-3 flex items-center gap-3">
            <label className="flex items-center gap-2 text-[10px] text-slate-400">
              <input
                type="checkbox"
                checked={quantumParams.include_classical}
                onChange={(e) => onQuantumParamChange("include_classical", e.target.checked)}
                className="rounded"
              />
              Run classical solver comparison
            </label>
          </div>

          <button
            onClick={onRunQuantum}
            disabled={quantumStatus === "executing"}
            className={cn(
              "mt-3 w-full flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold transition-all",
              quantumStatus === "executing"
                ? "bg-slate-700 text-slate-400 cursor-not-allowed"
                : "bg-blue-600 hover:bg-blue-500 text-white shadow-lg"
            )}
          >
            {quantumStatus === "executing" ? (
              <>
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
                Executing QAOA…
              </>
            ) : (
              <>
                <Play className="h-3.5 w-3.5" />
                Run Quantum Optimization
              </>
            )}
          </button>

          {/* Hardware disclosure — always visible */}
          <div className="mt-2 rounded-lg border border-amber-800 bg-amber-950 p-2 text-[9px] text-amber-400">
            ⚠ Qiskit Aer Classical CPU Simulation. No physical quantum hardware. No quantum advantage claimed.
          </div>
        </div>

        {/* ── QUANTUM EXECUTION STATUS ── */}
        {quantumError && (
          <div className="p-4">
            <div className="rounded-lg border border-red-800 bg-red-950 p-3 text-[10px] text-red-400">
              <div className="font-bold mb-1">Execution Failed</div>
              {quantumError}
            </div>
          </div>
        )}

        {quantumResult && (
          <>
            {quantumStale && (
              <div className="p-3 bg-amber-950/90 border-b border-amber-700 text-[10px] text-amber-300 flex items-center gap-2">
                <AlertCircle className="h-3.5 w-3.5 text-amber-400 shrink-0" />
                <span>
                  Inputs changed since last quantum run. Click <strong>Run Quantum Optimization</strong> to compute fresh QAOA & classical metrics.
                </span>
              </div>
            )}

            {/* Circuit metrics */}
            <div className="p-4">
              <div className="flex items-center gap-2 mb-3">
                <GitBranch className="h-3.5 w-3.5 text-purple-400" />
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Circuit Metrics</span>
              </div>
              <div className="grid grid-cols-3 gap-2">
                {[
                  { label: "Qubits", value: quantumResult.qaoa_circuit_metrics.num_qubits },
                  { label: "Layers / Depth", value: `p=${quantumResult.qaoa_circuit_metrics.circuit_depth_p} / ${quantumResult.qaoa_circuit_metrics.actual_circuit_depth ?? "—"}` },
                  { label: "Gates (2Q)", value: `${quantumResult.qaoa_circuit_metrics.total_gates ?? "—"} (${quantumResult.qaoa_circuit_metrics.two_qubit_gates ?? "—"})` },
                  { label: "Shots", value: quantumResult.qaoa_circuit_metrics.shots.toLocaleString() },
                  { label: "Optimizer", value: quantumResult.qaoa_circuit_metrics.optimizer },
                  { label: "Energy / Time", value: `${quantumResult.qaoa_circuit_metrics.optimal_energy.toFixed(2)} (${quantumResult.qaoa_circuit_metrics.qaoa_runtime_ms.toFixed(0)}ms)` },
                ].map(({ label, value }) => (
                  <div key={label} className="rounded-lg border border-slate-700 bg-slate-800 p-2 text-center">
                    <div className="text-[8px] text-slate-500 uppercase tracking-wider">{label}</div>
                    <div className="text-xs font-bold text-slate-200 mt-0.5">{value}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* Circuit visualization */}
            <div className="p-4">
              <div className="flex items-center gap-2 mb-2">
                <Layers className="h-3.5 w-3.5 text-blue-400" />
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Circuit Diagram</span>
              </div>
              <CircuitViz metrics={quantumResult.qaoa_circuit_metrics} />
            </div>

            {/* Measurement distribution */}
            {topMeasurements.length > 0 && (
              <div className="p-4">
                <div className="flex items-center gap-2 mb-3">
                  <BarChart3 className="h-3.5 w-3.5 text-green-400" />
                  <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                    Measurement Histogram (Top {topMeasurements.length} by Shot Count)
                  </span>
                </div>
                <ResponsiveContainer width="100%" height={130}>
                  <BarChart data={topMeasurements} margin={{ top: 2, right: 2, bottom: 20, left: 2 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis dataKey="bitstring" tick={{ fontSize: 8, fill: "#94a3b8" }} angle={-45} textAnchor="end" />
                    <YAxis tick={{ fontSize: 8, fill: "#94a3b8" }} />
                    <Tooltip
                      formatter={(v: any, name: any) => [
                        name === "percentage" ? `${Number(v).toFixed(1)}%` : v,
                        name === "percentage" ? "Probability" : String(name ?? ""),
                      ]}
                      contentStyle={{ fontSize: 10, background: "#1e293b", border: "1px solid #334155" }}
                      labelStyle={{ color: "#94a3b8" }}
                    />
                    <Bar dataKey="percentage" name="percentage" fill="#3b82f6" radius={[2, 2, 0, 0]}>
                      {topMeasurements.map((_, idx) => (
                        <Cell key={idx} fill={idx === 0 ? "#22c55e" : "#3b82f6"} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
                <div className="mt-1 text-[9px] text-slate-400 text-center">
                  Highest-count bitstring: <span className="font-mono text-green-400">{topMeasurements[0]?.bitstring}</span>
                  {" "}({topMeasurements[0]?.counts} shots · {topMeasurements[0]?.percentage?.toFixed(1)}%)
                </div>
                <div className="mt-0.5 text-[8.5px] text-slate-500 text-center">
                  Histogram ranks by raw shot count across 2^18 states; the QAOA selection below is the lowest-energy feasible sample across all shots.
                </div>
              </div>
            )}

            {/* QAOA Approximate Solution vs Exact Optimum */}
            <div className="p-4">
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                  <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                    Portfolio Solver Results
                  </span>
                </div>
                {qaoaCompEntry && (
                  <span className="text-[9px] font-mono rounded bg-slate-800 border border-slate-700 px-1.5 py-0.5 text-amber-300">
                    {qaoaCompEntry.approximation_ratio !== null && qaoaCompEntry.approximation_ratio !== undefined
                      ? `α_bus = ${qaoaCompEntry.approximation_ratio.toFixed(3)} vs Exact`
                      : (qaoaCompEntry as any).approximation_ratio_display ?? "Approximation ratio: Not defined for this objective"}
                  </span>
                )}
              </div>
              <div className="rounded-xl border border-emerald-800 bg-emerald-950 p-3">
                <div className="flex items-center justify-between mb-2 gap-2">
                  <span className="text-[10px] text-emerald-400 font-semibold uppercase">
                    QAOA Approximate Solution (Aer CPU Sim)
                  </span>
                  <span className={cn(
                    "text-[9px] font-bold rounded-full px-2 py-0.5 shrink-0",
                    quantumResult.qaoa_solution.is_budget_feasible
                      ? "bg-emerald-900 text-emerald-300"
                      : "bg-red-900 text-red-300"
                  )}>
                    {quantumResult.qaoa_solution.is_budget_feasible
                      ? "FEASIBLE APPROXIMATE"
                      : "BUDGET EXCEEDED"}
                  </span>
                </div>
                <div className="text-[9px] text-amber-300/90 mb-2">
                  Note: Feasible sample from Qiskit Aer CPU simulation — not guaranteed global optimum (compare Exact Classical Optimum below).
                </div>
                <div className="space-y-1.5 mb-2">
                  {quantumResult.qaoa_solution.selected_parcels.map((p) => (
                    <div key={p.id} className="flex items-center justify-between text-[10px]">
                      <span className="text-emerald-200 font-medium">{p.name}</span>
                      <div className="flex gap-2 text-emerald-400">
                        <span>₹{p.cost_crore} Cr</span>
                        <span>Hold ROI: {p.roi_percent.toFixed(1)}%</span>
                      </div>
                    </div>
                  ))}
                </div>
                <div className="pt-2 border-t border-emerald-800 flex flex-wrap justify-between gap-1 text-[10px]">
                  <span className="text-emerald-400">Total: ₹{quantumResult.qaoa_solution.total_cost_crore.toFixed(2)} Cr</span>
                  <span className="text-emerald-300 font-semibold">Holding-Period ROI: {quantumResult.qaoa_solution.roi_percent.toFixed(2)}%</span>
                  <span className="text-emerald-400">Budget Used: {quantumResult.qaoa_solution.budget_utilized_percent.toFixed(1)}%</span>
                </div>
                <div className="mt-1 text-[8.5px] text-emerald-400/75">
                  Holding-period simple ROI = (Gross Return − Cost) ÷ Cost (unannualized; distinct from annualized IRR % p.a.).
                </div>
              </div>
            </div>

            {/* Independent Validation Report */}
            {quantumResult.validation_report && (
              <div className="p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Independent Constraint Validation</span>
                  <span className={cn(
                    "text-[9px] font-bold rounded px-2 py-0.5",
                    quantumResult.validation_report.is_feasible ? "bg-emerald-900 text-emerald-300" : "bg-red-900 text-red-300"
                  )}>
                    {quantumResult.validation_report.is_feasible ? "CONSTRAINTS SATISFIED" : "VIOLATION DETECTED"}
                  </span>
                </div>
                <div className="rounded-lg border border-slate-700 bg-slate-800 p-2.5 text-[10px] text-slate-300 grid grid-cols-2 gap-2">
                  <div>QUBO/Ising ΔE: <span className="font-mono text-emerald-400">{quantumResult.validation_report.energy_difference.toExponential(2)}</span></div>
                  <div>Total Violation: <span className="font-mono">{quantumResult.validation_report.total_violation.toFixed(4)}</span></div>
                  <div>Original Obj: <span className="font-mono">₹{quantumResult.validation_report.original_objective.toFixed(2)} Cr</span></div>
                  <div>Opt. Gap: <span className="font-mono">{(quantumResult.validation_report.optimality_gap * 100).toFixed(2)}%</span></div>
                </div>
              </div>
            )}

            {/* Classical Solver Comparison */}
            {quantumResult.classical_comparisons?.length > 0 && (
              <div className="p-4">
                <div className="flex items-center gap-2 mb-3">
                  <Cpu className="h-3.5 w-3.5 text-amber-400" />
                  <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Solver Comparison</span>
                </div>
                <div className="space-y-1.5">
                  {/* QAOA row */}
                  <div className="rounded-lg border border-blue-800 bg-blue-950 px-3 py-2 text-[10px]">
                    <div className="flex justify-between items-center">
                      <span className="font-bold text-blue-300">
                        {qaoaCompEntry?.solver_name ?? "QAOA (Qiskit Aer Simulator)"}
                      </span>
                      <span className="rounded bg-blue-900 text-blue-300 px-1.5 py-0.5 text-[8px] font-semibold">QUANTUM SIM (CPU)</span>
                    </div>
                    {/* A. Business Objective Metrics */}
                    <div className="mt-1 flex flex-wrap gap-3 text-blue-300 font-mono text-[9.5px]">
                      <span>Cost: ₹{qaoaCompEntry?.total_cost_crore?.toFixed(2) ?? quantumResult.qaoa_solution.total_cost_crore.toFixed(2)} Cr</span>
                      <span>Gross Return: ₹{qaoaCompEntry?.total_return_crore?.toFixed(2) ?? quantumResult.qaoa_solution.total_expected_return_crore?.toFixed(2) ?? "—"} Cr</span>
                      <span>Net: ₹{qaoaCompEntry?.expected_net_return_crore?.toFixed(2) ?? quantumResult.qaoa_solution.net_profit_crore?.toFixed(2) ?? "—"} Cr</span>
                      <span>
                        α_bus = {qaoaCompEntry?.approximation_ratio !== null && qaoaCompEntry?.approximation_ratio !== undefined
                          ? qaoaCompEntry.approximation_ratio.toFixed(3)
                          : "Not defined"}
                      </span>
                      <span>{quantumResult.qaoa_circuit_metrics.qaoa_runtime_ms.toFixed(0)}ms</span>
                      <span className={quantumResult.qaoa_solution.is_budget_feasible ? "text-emerald-400 font-bold" : "text-red-400 font-bold"}>
                        {quantumResult.qaoa_solution.is_budget_feasible ? "✓ Feasible" : "✗ Infeasible"}
                      </span>
                    </div>
                    {/* B. QUBO Mathematical Energy Metrics */}
                    <div className="mt-1 pt-1 border-t border-blue-900/60 flex flex-wrap gap-3 text-[9px] text-blue-400/80">
                      <span>QUBO Energy: {quantumResult.qaoa_circuit_metrics.optimal_energy.toFixed(3)} Ha</span>
                      {(qaoaCompEntry as any)?.qubo_energy_delta !== undefined && (
                        <span>ΔE: {(qaoaCompEntry as any).qubo_energy_delta?.toFixed(3)} Ha</span>
                      )}
                      {(qaoaCompEntry as any)?.penalty_contribution !== undefined && (
                        <span>Penalty: {(qaoaCompEntry as any).penalty_contribution?.toFixed(3)} Ha</span>
                      )}
                    </div>
                  </div>

                  {/* Classical solver rows */}
                  {classicalOnly.map((c) => {
                    const isExact = c.solver_type === "EXACT";
                    const grossRet = (c as any).total_return_crore ?? c.objective_value;
                    const simpleRoi = (
                      (c as any).roi_percent ??
                      (c.total_cost_crore > 0 ? ((grossRet - c.total_cost_crore) / c.total_cost_crore) * 100 : 0)
                    ).toFixed(2);
                    const netRet = (c as any).expected_net_return_crore ?? (grossRet - c.total_cost_crore);
                    return (
                      <div
                        key={c.solver_name}
                        className={cn(
                          "rounded-lg border px-3 py-2 text-[10px]",
                          isExact
                            ? "border-emerald-700 bg-emerald-950/60"
                            : "border-slate-700 bg-slate-800"
                        )}
                      >
                        <div className="flex justify-between items-center gap-2">
                          <span className={cn("font-semibold", isExact ? "text-emerald-300" : "text-slate-300")}>
                            {isExact ? "Exact Classical Optimum (MILP / Brute Force)" : "Simulated Annealing (Heuristic)"}
                          </span>
                          <span className={cn(
                            "rounded px-1.5 py-0.5 text-[8px] font-semibold shrink-0",
                            isExact ? "bg-emerald-900 text-emerald-300" : "bg-slate-700 text-slate-400"
                          )}>
                            {isExact ? "GLOBAL OPTIMUM" : "HEURISTIC"}
                          </span>
                        </div>
                        {/* A. Business Objective Metrics */}
                        <div className="mt-1 flex flex-wrap gap-3 text-slate-300 font-mono text-[9.5px]">
                          <span>Cost: ₹{c.total_cost_crore?.toFixed(2) ?? "—"} Cr</span>
                          <span>Gross Return: ₹{grossRet?.toFixed(2) ?? "—"} Cr</span>
                          <span>Net: ₹{netRet?.toFixed(2) ?? "—"} Cr</span>
                          <span>Hold ROI: +{simpleRoi}%</span>
                          <span>
                            α_bus = {c.approximation_ratio !== null && c.approximation_ratio !== undefined
                              ? c.approximation_ratio.toFixed(3)
                              : "Not defined"}
                          </span>
                          <span>{c.runtime_ms?.toFixed(0) ?? "—"}ms</span>
                          <span className={c.is_feasible ? "text-emerald-400 font-bold" : "text-red-400 font-bold"}>
                            {c.is_feasible ? "✓ Feasible" : "✗ Infeasible"}
                          </span>
                        </div>
                        {/* B. QUBO Mathematical Energy Metrics */}
                        <div className="mt-1 pt-1 border-t border-slate-700/60 flex flex-wrap gap-3 text-[9px] text-slate-400">
                          <span>QUBO Energy: {c.energy?.toFixed(3) ?? "—"} Ha</span>
                          {(c as any).qubo_energy_delta !== undefined && (
                            <span>ΔE: {(c as any).qubo_energy_delta?.toFixed(3)} Ha</span>
                          )}
                          {(c as any).penalty_contribution !== undefined && (
                            <span>Penalty: {(c as any).penalty_contribution?.toFixed(3)} Ha</span>
                          )}
                        </div>
                        <div className="mt-1 text-[9px] text-slate-400">
                          Selected: {c.selected_parcel_names.length > 0 ? c.selected_parcel_names.join(", ") : "0 parcels (None)"}
                        </div>
                      </div>
                    );
                  })}
                </div>

                <div className="mt-2 text-[9px] text-slate-400 text-center">
                  α_bus = Business Return Ratio relative to Exact Classical Optimum (α=1.000). Qiskit Aer statevector execution is classical CPU simulation.
                </div>
              </div>
            )}

            {/* Experiment metadata & Reproducibility Record */}
            <div className="p-4">
              <div className="flex items-center gap-2 mb-2">
                <Activity className="h-3.5 w-3.5 text-slate-400" />
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Reproducibility Record</span>
              </div>
              <div className="rounded-lg border border-slate-700 bg-slate-800 p-3 space-y-1 text-[9px]">
                <div className="flex justify-between">
                  <span className="text-slate-500">Execution Backend</span>
                  <span className="font-mono text-amber-300">Qiskit Aer CPU Simulator</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Budget / Seed</span>
                  <span className="font-mono text-slate-300">₹{quantumParams.budget_crore} Cr · seed={quantumParams.seed}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Ansatz / Shots / Optimizer</span>
                  <span className="font-mono text-slate-300">
                    p={quantumResult.qaoa_circuit_metrics.circuit_depth_p} · {quantumResult.qaoa_circuit_metrics.shots} shots · {quantumResult.qaoa_circuit_metrics.optimizer}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Optimal γ / β</span>
                  <span className="font-mono text-slate-300">
                    γ=[{(quantumResult.qaoa_circuit_metrics.optimal_gammas ?? []).map((v: number) => v.toFixed(3)).join(", ")}] · β=[{(quantumResult.qaoa_circuit_metrics.optimal_betas ?? []).map((v: number) => v.toFixed(3)).join(", ")}]
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Workflow ID</span>
                  <span className="font-mono text-slate-300">{quantumResult.workflow_id}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Reproducibility Hash</span>
                  <span className="font-mono text-slate-300">{quantumResult.reproducibility_hash?.slice(0, 16)}…</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Timestamp / Runtime</span>
                  <span className="font-mono text-slate-300">{quantumResult.timestamp} ({quantumResult.elapsed_ms?.toFixed(0) ?? "—"} ms)</span>
                </div>
              </div>
            </div>

            {/* QUBO / Ising toggles */}
            <div className="p-4">
              <div className="flex items-center gap-2 mb-2">
                <Database className="h-3.5 w-3.5 text-slate-400" />
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Mathematical Formulations</span>
              </div>
              <div className="space-y-2">
                <button
                  onClick={() => setShowQUBO(!showQUBO)}
                  className="w-full flex items-center justify-between rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-[10px] text-slate-300 hover:bg-slate-700"
                >
                  <span>QUBO Formulation</span>
                  {showQUBO ? <EyeOff className="h-3 w-3" /> : <Eye className="h-3 w-3" />}
                </button>
                {showQUBO && (
                  <pre className="rounded-lg border border-slate-700 bg-slate-950 p-3 text-[8px] text-slate-400 overflow-auto max-h-40">
                    {JSON.stringify(quantumResult.qubo_formulation, null, 2)}
                  </pre>
                )}

                <button
                  onClick={() => setShowIsing(!showIsing)}
                  className="w-full flex items-center justify-between rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-[10px] text-slate-300 hover:bg-slate-700"
                >
                  <span>Ising Hamiltonian</span>
                  {showIsing ? <EyeOff className="h-3 w-3" /> : <Eye className="h-3 w-3" />}
                </button>
                {showIsing && (
                  <pre className="rounded-lg border border-slate-700 bg-slate-950 p-3 text-[8px] text-slate-400 overflow-auto max-h-40">
                    {JSON.stringify(quantumResult.ising_formulation, null, 2)}
                  </pre>
                )}
              </div>
            </div>
          </>
        )}

        {quantumStatus === "idle" && !quantumResult && (
          <div className="p-8 text-center">
            <Atom className="h-10 w-10 text-slate-600 mx-auto mb-3" />
            <div className="text-sm text-slate-500 font-medium">Quantum Engine Ready</div>
            <div className="text-[11px] text-slate-600 mt-1 max-w-xs mx-auto">
              Configure parameters and select a parcel, then click "Run Quantum Optimization"
              to execute QAOA via Qiskit Aer CPU simulation.
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════
// MAIN PAGE COMPONENT
// ═══════════════════════════════════════════════════════════════

export default function QuantumAssetDecisionCenter() {
  // State
  const [parcels, setParcels] = useState<WorkspaceParcel[]>([]);
  const [selectedParcelId, setSelectedParcelId] = useState<string | null>(null);
  const [workspaceData, setWorkspaceData] = useState<WorkspaceData | null>(null);
  const [scenario, setScenario] = useState<ScenarioParams>(DEFAULT_SCENARIO);
  const [quantumParams, setQuantumParams] = useState<QuantumParams>(DEFAULT_QUANTUM);

  const [calcStatus, setCalcStatus] = useState<CalcStatus>("idle");
  const [quantumStatus, setQuantumStatus] = useState<CalcStatus>("idle");
  const [quantumResult, setQuantumResult] = useState<QuantumResult | null>(null);
  const [quantumError, setQuantumError] = useState<string | null>(null);
  const [quantumStale, setQuantumStale] = useState<boolean>(false);

  const [panelRatio, setPanelRatio] = useState(55); // left panel width %
  const [isDragging, setIsDragging] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // Initialize workspace when parcel is selected
  const initializeWorkspace = useCallback(async (parcelId: string, scen: ScenarioParams) => {
    setCalcStatus("executing");
    setWorkspaceData(null);
    try {
      const { data } = await api.post("/workspace/initialize", {
        parcel_id: parcelId,
        scenario: scen,
        quantum: quantumParams,
        run_quantum: false,
      });
      setWorkspaceData(data);
      setCalcStatus("completed");
    } catch (e: any) {
      console.error("Workspace init failed:", e);
      setCalcStatus("failed");
    }
  }, [quantumParams]);

  // Load parcel list on mount and auto-select first parcel
  useEffect(() => {
    api.get("/workspace/parcels").then((r) => {
      setParcels(r.data);
      if (Array.isArray(r.data) && r.data.length > 0) {
        const firstId = r.data[0].id;
        setSelectedParcelId(firstId);
        initializeWorkspace(firstId, DEFAULT_SCENARIO);
      }
    }).catch(console.error);
  }, []);

  // Recalculate on scenario change (debounced)
  const triggerRecalculate = useCallback((parcelId: string, scen: ScenarioParams) => {
    if (!parcelId) return;
    setCalcStatus("pending");

    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(async () => {
      setCalcStatus("executing");
      try {
        const { data } = await api.post("/workspace/recalculate", {
          parcel_id: parcelId,
          scenario: scen,
          quantum: quantumParams,
        });
        setWorkspaceData((prev) =>
          prev
            ? { ...prev, feasibility: data.feasibility, financials: data.financials }
            : prev
        );
        setCalcStatus("completed");
      } catch (e) {
        setCalcStatus("failed");
      }
    }, 700); // 700ms debounce
  }, [quantumParams]);

  const handleParcelSelect = (id: string) => {
    setSelectedParcelId(id);
    setQuantumResult(null);
    setQuantumError(null);
    setQuantumStale(false);
    setQuantumStatus("idle");
    initializeWorkspace(id, scenario);
  };

  const handleScenarioChange = (key: keyof ScenarioParams, value: any) => {
    const updated = { ...scenario, [key]: value };
    setScenario(updated);
    if (selectedParcelId) triggerRecalculate(selectedParcelId, updated);
  };

  const handleQuantumParamChange = (key: keyof QuantumParams, value: any) => {
    setQuantumParams((prev) => ({ ...prev, [key]: value }));
    // Clear previous quantum output immediately so stale results are never displayed
    setQuantumResult(null);
    setQuantumError(null);
    setQuantumStale(false);
    setQuantumStatus("idle");
  };

  const handleRunQuantum = async () => {
    if (!selectedParcelId) return;
    setQuantumStatus("executing");
    setQuantumResult(null);
    setQuantumError(null);
    try {
      const { data } = await api.post("/workspace/quantum/run", {
        parcel_id: selectedParcelId,
        scenario,
        quantum: quantumParams,
        run_quantum: true,
      });
      setQuantumResult(data);
      setQuantumStatus("completed");
    } catch (e: any) {
      setQuantumError(e?.response?.data?.detail?.error ?? e?.message ?? "Unknown error");
      setQuantumStatus("failed");
    }
  };

  // Panel resize drag
  const handleMouseDown = () => setIsDragging(true);
  useEffect(() => {
    const onMove = (e: MouseEvent) => {
      if (!isDragging || !containerRef.current) return;
      const rect = containerRef.current.getBoundingClientRect();
      const pct = ((e.clientX - rect.left) / rect.width) * 100;
      setPanelRatio(Math.max(30, Math.min(70, pct)));
    };
    const onUp = () => setIsDragging(false);
    window.addEventListener("mousemove", onMove);
    window.addEventListener("mouseup", onUp);
    return () => {
      window.removeEventListener("mousemove", onMove);
      window.removeEventListener("mouseup", onUp);
    };
  }, [isDragging]);

  return (
    <div className="flex h-screen flex-col bg-slate-50">
      <QuantumAutomationBar
        currentModule="decision_center"
        onPipelineCompleted={(res) => {
          if (res.optimization) {
            setQuantumResult(res.optimization);
            setQuantumStatus("completed");
          }
        }}
      />
      {/* ── TOP BAR ── */}
      <div className="flex h-14 shrink-0 items-center justify-between border-b border-slate-200 bg-white px-6 shadow-xs">
        <div className="flex items-center gap-3">
          <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-gradient-to-br from-blue-600 to-purple-600 text-white">
            <Zap className="h-4 w-4" />
          </div>
          <div>
            <h1 className="text-sm font-bold text-slate-900 leading-tight">
              QUANTUM ASSET INTELLIGENCE & DECISION CENTER
            </h1>
            <p className="text-[10px] text-slate-500">
              Integrated Real Estate · Quantum Computing · Financial Modelling
              {selectedParcelId && (
                <span className="ml-2 font-semibold text-blue-600">{selectedParcelId}</span>
              )}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {calcStatus !== "idle" && (
            <div className="flex items-center gap-2 rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-[10px]">
              <span className="text-slate-500">Real Estate Engine:</span>
              <StatusBadge status={calcStatus} />
            </div>
          )}
          {quantumStatus !== "idle" && (
            <div className="flex items-center gap-2 rounded-full border border-slate-700 bg-slate-800 px-3 py-1 text-[10px]">
              <Atom className="h-3 w-3 text-blue-400" />
              <span className="text-slate-400">Quantum Engine:</span>
              <StatusBadge status={quantumStatus} />
            </div>
          )}
        </div>
      </div>

      {/* ── SPLIT PANELS ── */}
      <div ref={containerRef} className="flex flex-1 overflow-hidden" style={{ userSelect: isDragging ? "none" : undefined }}>
        {/* LEFT PANEL */}
        <div style={{ width: `${panelRatio}%` }} className="flex h-full flex-col overflow-hidden border-r border-slate-200">
          <LeftPanel
            parcels={parcels}
            selectedId={selectedParcelId}
            onSelect={handleParcelSelect}
            workspaceData={workspaceData}
            scenario={scenario}
            onScenarioChange={handleScenarioChange}
            calcStatus={calcStatus}
          />
        </div>

        {/* DRAG HANDLE */}
        <div
          onMouseDown={handleMouseDown}
          className={cn(
            "flex w-1.5 shrink-0 cursor-col-resize flex-col items-center justify-center bg-slate-200 hover:bg-blue-400 transition-colors",
            isDragging && "bg-blue-400"
          )}
        >
          <div className="h-8 w-0.5 rounded-full bg-current opacity-50" />
        </div>

        {/* RIGHT PANEL */}
        <div style={{ width: `${100 - panelRatio}%` }} className="flex h-full flex-col overflow-hidden">
          <RightPanel
            quantumParams={quantumParams}
            onQuantumParamChange={handleQuantumParamChange}
            onRunQuantum={handleRunQuantum}
            quantumStatus={quantumStatus}
            quantumResult={quantumResult}
            quantumError={quantumError}
            quantumStale={quantumStale}
          />
        </div>
      </div>

      {/* ── BOTTOM STATUS BAR ── */}
      <div className="flex h-6 shrink-0 items-center gap-4 border-t border-slate-200 bg-slate-50 px-4">
        <span className="text-[9px] text-slate-400">
          Backend: FastAPI · Port 8000
        </span>
        <span className="text-[9px] text-slate-400">
          Quantum: Qiskit Aer CPU Simulation · NOT Physical Hardware
        </span>
        {workspaceData && (
          <span className="text-[9px] text-slate-400">
            Loaded in {workspaceData.elapsed_ms.toFixed(0)}ms · Workspace: {workspaceData.workspace_id}
          </span>
        )}
        <span className="ml-auto text-[9px] text-slate-400">
          QUANTUM ESTATE X · PMRDA Pune · UDCPR 2020
        </span>
      </div>
    </div>
  );
}
