import { useState, useEffect } from "react";
import {
  Atom,
  Cpu,
  BarChart3,
  Layers,
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  Play,
  RotateCcw,
  Sliders,
  Scale, 
  Binary,
  ShieldCheck,
  TrendingDown,
  Info,
  Clock,
  Zap,
} from "lucide-react";
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";
import { cn } from "../../lib/utils";
import {
  getOptimizationHealth,
  buildOptimizationProblem,
  validateQUBO,
  convertQUBOToIsing,
  solveClassicalOptimization,
  solveQAOAOptimization,
  runOptimizationBenchmark,
  optimizeQuantumFacilityLocation,
  optimizeQuantumResourceAllocation,
  fetchQuantumOptimizationExperiments,
  type OptimizationHealthResponse,
  type ProblemBuildResponse,
  type QUBOValidateResponse,
  type IsingConvertResponse,
  type ClassicalSolutionResponse,
  type QAOASolutionResponse,
  type BenchmarkResponse,
  type QUBOPayload,
  type QuantumFacilityLocationResponse,
  type QuantumResourceAllocationResponse,
} from "../../lib/api";

type ProblemPresetKey = "portfolio" | "knapsack" | "facility_location" | "resource_allocation";

export default function QuantumOptimizationLab() {
  // Engine health and software metadata
  const [health, setHealth] = useState<OptimizationHealthResponse | null>(null);

  // Active Problem Formulation
  const [selectedProblem, setSelectedProblem] = useState<ProblemPresetKey>("portfolio");
  const [problemData, setProblemData] = useState<ProblemBuildResponse | null>(null);
  const [quboValidation, setQuboValidation] = useState<QUBOValidateResponse | null>(null);
  const [isingData, setIsingData] = useState<IsingConvertResponse | null>(null);
  const [isBuildingProblem, setIsBuildingProblem] = useState<boolean>(false);

  // Problem-specific configuration
  const [portfolioBudget, setPortfolioBudget] = useState<number>(10.0);
  const [portfolioRiskAversion, setPortfolioRiskAversion] = useState<number>(0.4);
  const [knapsackCapacity, setKnapsackCapacity] = useState<number>(15.0);

  // QAOA Parameters
  const [depthP, setDepthP] = useState<number>(1);
  const [shots, setShots] = useState<number>(2048);
  const [optimizerName, setOptimizerName] = useState<string>("COBYLA");
  const [strategy, setStrategy] = useState<string>("linear_ramp");
  const [maxiter, setMaxiter] = useState<number>(35);

  // Facility Location state
  const [facilityK, setFacilityK] = useState<number>(2);
  const [facilityRedundancyKm, setFacilityRedundancyKm] = useState<number>(3.0);
  const [facilityFormulation, setFacilityFormulation] = useState<"full_p_median" | "spatial_surrogate">("full_p_median");
  const [facilityCapacityEnabled, setFacilityCapacityEnabled] = useState<boolean>(true);
  const [isRunningFacility, setIsRunningFacility] = useState<boolean>(false);
  const [facilityResult, setFacilityResult] = useState<QuantumFacilityLocationResponse | null>(null);

  // Resource Allocation state
  const [resourcePenalty, setResourcePenalty] = useState<number>(150.0);
  const [isRunningResource, setIsRunningResource] = useState<boolean>(false);
  const [resourceResult, setResourceResult] = useState<QuantumResourceAllocationResponse | null>(null);

  // Historical experiments ledger
  const [persistedExperiments, setPersistedExperiments] = useState<any[]>([]);

  // Solvers execution state
  const [isRunningQAOA, setIsRunningQAOA] = useState<boolean>(false);
  const [qaoaResult, setQaoaResult] = useState<QAOASolutionResponse | null>(null);

  const [isRunningClassical, setIsRunningClassical] = useState<boolean>(false);
  const [classicalResult, setClassicalResult] = useState<ClassicalSolutionResponse | null>(null);

  const [isRunningBenchmark, setIsRunningBenchmark] = useState<boolean>(false);
  const [benchmarkResult, setBenchmarkResult] = useState<BenchmarkResponse | null>(null);

  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Load engine health & experiments on mount
  useEffect(() => {
    let mounted = true;
    async function init() {
      try {
        const [h, exps] = await Promise.all([
          getOptimizationHealth().catch(() => null),
          fetchQuantumOptimizationExperiments(10).catch(() => []),
        ]);
        if (mounted) {
          if (h) setHealth(h);
          if (exps) setPersistedExperiments(exps);
        }
      } catch (e) {
        console.warn("Could not reach optimization health endpoint:", e);
      }
    }
    init();
    return () => {
      mounted = false;
    };
  }, []);

  // Formulate problem whenever preset or core inputs change
  useEffect(() => {
    let mounted = true;
    async function loadProblem() {
      setIsBuildingProblem(true);
      setErrorMsg(null);
      try {
        let params: Record<string, any> = {};
        if (selectedProblem === "portfolio") {
          params = { budget_cr: portfolioBudget, risk_aversion: portfolioRiskAversion };
        } else if (selectedProblem === "knapsack") {
          params = { capacity: knapsackCapacity };
        }

        const buildRes = await buildOptimizationProblem({
          problem_type: selectedProblem,
          parameters: params,
        });

        if (mounted) {
          setProblemData(buildRes);
          // Auto validate and convert to Ising
          const [val, ising] = await Promise.all([
            validateQUBO(buildRes.qubo),
            convertQUBOToIsing(buildRes.qubo),
          ]);
          setQuboValidation(val);
          setIsingData(ising);
        }
      } catch (err: any) {
        if (mounted) setErrorMsg(err.message || "Failed to formulate problem");
      } finally {
        if (mounted) setIsBuildingProblem(false);
      }
    }
    loadProblem();
    return () => {
      mounted = false;
    };
  }, [selectedProblem, portfolioBudget, portfolioRiskAversion, knapsackCapacity]);

  // Execute QAOA
  const handleRunQAOA = async () => {
    if (!problemData) return;
    setIsRunningQAOA(true);
    setErrorMsg(null);
    try {
      const res = await solveQAOAOptimization({
        qubo: problemData.qubo,
        depth_p: depthP,
        shots: shots,
        optimizer_name: optimizerName,
        strategy: strategy,
        maxiter: maxiter,
        seed: 42,
      });
      setQaoaResult(res);
    } catch (err: any) {
      setErrorMsg(err.message || "QAOA execution failed");
    } finally {
      setIsRunningQAOA(false);
    }
  };

  // Execute Classical HiGHS MILP
  const handleRunMILP = async () => {
    if (!problemData) return;
    setIsRunningClassical(true);
    setErrorMsg(null);
    try {
      const res = await solveClassicalOptimization({
        qubo: problemData.qubo,
        solver: "milp",
      });
      setClassicalResult(res);
    } catch (err: any) {
      setErrorMsg(err.message || "Classical MILP solve failed");
    } finally {
      setIsRunningClassical(false);
    }
  };

  // Execute Comprehensive 5-Way Benchmark
  const handleRunBenchmark = async () => {
    if (!problemData) return;
    setIsRunningBenchmark(true);
    setErrorMsg(null);
    try {
      const res = await runOptimizationBenchmark({
        qubo: problemData.qubo,
        run_qaoa_p2: true,
        shots: Math.min(shots, 2048),
        maxiter: Math.min(maxiter, 40),
        seed: 42,
      });
      setBenchmarkResult(res);
    } catch (err: any) {
      setErrorMsg(err.message || "Benchmark failed");
    } finally {
      setIsRunningBenchmark(false);
    }
  };

  // Execute 4-Way Facility Location Optimization
  const handleRunFacilityLocation = async () => {
    setIsRunningFacility(true);
    setErrorMsg(null);
    try {
      const res = await optimizeQuantumFacilityLocation({
        problem_name: "PMRDA Regional EV Hub Location",
        formulation: facilityFormulation,
        capacity_enabled: facilityCapacityEnabled,
        candidate_facilities: [
          { id: "c1", name: "Baner Depot", lat: 18.5590, lng: 73.7868, opening_cost: 15.0, capacity: 6.0 },
          { id: "c2", name: "Wakad Supercenter", lat: 18.5987, lng: 73.7634, opening_cost: 12.0, capacity: 6.0 },
          { id: "c3", name: "Hinjewadi Tech Hub", lat: 18.5913, lng: 73.7389, opening_cost: 18.0, capacity: 8.0 },
          { id: "c4", name: "PCMC Industrial Center", lat: 18.6275, lng: 73.8131, opening_cost: 14.0, capacity: 6.0 },
        ],
        demand_points: [
          { id: "d1", name: "Aundh Commercial", lat: 18.5626, lng: 73.8087, demand: 2.5 },
          { id: "d2", name: "Balewadi High Street", lat: 18.5756, lng: 73.7712, demand: 3.0 },
          { id: "d3", name: "Pimple Saudagar", lat: 18.5987, lng: 73.7997, demand: 1.8 },
          { id: "d4", name: "Tathawade IT Zone", lat: 18.6186, lng: 73.7538, demand: 2.2 },
        ],
        max_facilities_to_open: facilityK,
        redundancy_radius_km: facilityRedundancyKm,
        qaoa_depth_p: depthP,
        shots: shots,
        seed: 42,
      });
      setFacilityResult(res);
      fetchQuantumOptimizationExperiments(10).then(setPersistedExperiments).catch(() => {});
    } catch (err: any) {
      setErrorMsg(err.message || "Facility location optimization failed");
    } finally {
      setIsRunningFacility(false);
    }
  };

  // Execute 4-Way Construction Resource Allocation
  const handleRunResourceAllocation = async () => {
    setIsRunningResource(true);
    setErrorMsg(null);
    try {
      const res = await optimizeQuantumResourceAllocation({
        problem_name: "Construction Heavy Machinery Scheduling",
        tasks: [
          { id: "t1", name: "Tower Foundation Piling", required_skill: "piling", duration_hours: 6.0, priority_weight: 2.5 },
          { id: "t2", name: "Core Wall Concrete Pour", required_skill: "crane", duration_hours: 4.0, priority_weight: 2.0 },
          { id: "t3", name: "Sub-basement Earthwork", required_skill: "excavator", duration_hours: 5.0, priority_weight: 1.2 },
        ],
        resources: [
          { id: "r1", name: "Piling Rig BG-28", skill: "piling", hourly_rate: 3500.0, capacity_hours: 8.0 },
          { id: "r2", name: "Tower Crane TC-500", skill: "crane", hourly_rate: 4200.0, capacity_hours: 8.0 },
          { id: "r3", name: "Excavator CAT-320", skill: "excavator", hourly_rate: 2200.0, capacity_hours: 8.0 },
        ],
        collision_penalty: resourcePenalty,
        qaoa_depth_p: depthP,
        shots: shots,
        seed: 42,
      });
      setResourceResult(res);
      fetchQuantumOptimizationExperiments(10).then(setPersistedExperiments).catch(() => {});
    } catch (err: any) {
      setErrorMsg(err.message || "Resource allocation optimization failed");
    } finally {
      setIsRunningResource(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* ── TOP BANNER: SCIENTIFIC DISCLOSURE & ENGINE HEALTH ─────────── */}
      <div className={cn('rounded-2xl', 'border', 'border-blue-200/80', 'bg-gradient-to-r', 'from-blue-50/80', 'via-slate-50', 'to-indigo-50/60', 'p-5', 'shadow-xs')}>
        <div className={cn('flex', 'flex-col', 'md:flex-row', 'md:items-center', 'justify-between', 'gap-4')}>
          <div className={cn('flex', 'items-start', 'gap-3')}>
            <div className={cn('rounded-xl', 'bg-blue-600', 'p-2.5', 'text-white', 'shadow-sm', 'mt-0.5')}>
              <Atom className={cn('h-5', 'w-5', 'animate-spin-slow')} />
            </div>
            <div>
              <div className={cn('flex', 'items-center', 'gap-2')}>
                <h2 className={cn('font-display', 'text-base', 'font-bold', 'text-slate-900')}>
                  Quantum-Classical Optimization Research Engine
                </h2>
                <span className={cn('rounded-full', 'bg-blue-100', 'px-2', 'py-0.5', 'text-[10px]', 'font-semibold', 'text-blue-700')}>
                  Phase 04 Verified
                </span>
              </div>
              <p className={cn('mt-1', 'text-xs', 'text-slate-600', 'max-w-2xl', 'leading-relaxed')}>
                Mathematical QUBO formulation, bidirectional Ising mapping, exact SciPy HiGHS MILP,
                and parameterized QAOA quantum approximate optimization on classical CPU simulator.
              </p>
              <div className={cn('mt-2', 'flex', 'items-center', 'gap-1.5', 'text-[11px]', 'font-medium', 'text-amber-700', 'bg-amber-50/80', 'border', 'border-amber-200/60', 'rounded-md', 'px-2.5', 'py-1', 'w-fit')}>
                <Info className={cn('h-3.5', 'w-3.5', 'shrink-0', 'text-amber-600')} />
                <span>
                  Scientific Disclosure: Executed via local CPU classical simulation with Qiskit Aer 0.18.2. No physical quantum device accessed.
                </span>
              </div>
            </div>
          </div>

          {/* Software environment versions badge */}
          {health && (
            <div className={cn('flex', 'flex-col', 'sm:flex-row', 'md:flex-col', 'gap-1.5', 'shrink-0', 'text-[11px]', 'font-mono', 'bg-white/80', 'border', 'border-slate-200/80', 'rounded-xl', 'p-3', 'shadow-2xs')}>
              <div className={cn('flex', 'items-center', 'justify-between', 'gap-4')}>
                <span className="text-slate-500">Qiskit:</span>
                <span className={cn('font-semibold', 'text-slate-800')}>v{health.qiskit_version}</span>
              </div>
              <div className={cn('flex', 'items-center', 'justify-between', 'gap-4')}>
                <span className="text-slate-500">Qiskit Aer:</span>
                <span className={cn('font-semibold', 'text-slate-800')}>v{health.qiskit_aer_version}</span>
              </div>
              <div className={cn('flex', 'items-center', 'justify-between', 'gap-4')}>
                <span className="text-slate-500">SciPy HiGHS:</span>
                <span className={cn('font-semibold', 'text-slate-800')}>v{health.scipy_version}</span>
              </div>
            </div>
          )}
        </div>
      </div>

      {errorMsg && (
        <div className={cn('flex', 'items-center', 'gap-2', 'rounded-xl', 'border', 'border-red-200', 'bg-red-50', 'p-4', 'text-xs', 'text-red-700')}>
          <AlertTriangle className={cn('h-4', 'w-4', 'shrink-0')} />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* ── 1. DOMAIN PROBLEM FORMULATION ─────────────────────────────── */}
      <div className={cn('rounded-2xl', 'border', 'border-slate-200/80', 'bg-white', 'p-6', 'shadow-xs')}>
        <div className={cn('flex', 'flex-col', 'md:flex-row', 'md:items-center', 'justify-between', 'gap-4', 'mb-5', 'pb-4', 'border-b', 'border-slate-100')}>
          <div>
            <h3 className={cn('font-display', 'text-sm', 'font-bold', 'text-slate-900', 'flex', 'items-center', 'gap-2')}>
              <Sliders className={cn('h-4', 'w-4', 'text-blue-600')} />
              Domain Problem Selection & Mathematical Modeling
            </h3>
            <p className={cn('text-xs', 'text-slate-500', 'mt-0.5')}>
              Select a practical real estate or spatial infrastructure optimization scenario
            </p>
          </div>

          {/* Preset Buttons */}
          <div className={cn('flex', 'flex-wrap', 'items-center', 'gap-1.5', 'bg-slate-100/80', 'p-1', 'rounded-xl')}>
            {(
              [
                ["portfolio", "Real Estate Portfolio"],
                ["knapsack", "Capital Knapsack"],
                ["facility_location", "Facility Location (P-Median)"],
                ["resource_allocation", "Resource Scheduling"],
              ] as const
            ).map(([key, label]) => (
              <button
                key={key}
                onClick={() => setSelectedProblem(key)}
                className={cn(
                  "rounded-lg px-3 py-1.5 text-xs font-semibold transition-all",
                  selectedProblem === key
                    ? "bg-white text-blue-600 shadow-xs"
                    : "text-slate-600 hover:text-slate-900"
                )}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        {/* Dynamic Controls based on Problem Preset */}
        <div className={cn('grid', 'grid-cols-1', 'md:grid-cols-3', 'gap-4')}>
          {selectedProblem === "portfolio" && (
            <>
              <div className={cn('md:col-span-3', 'mb-1')}>
                <div className={cn('flex', 'items-center', 'gap-2', 'rounded-lg', 'bg-amber-50/90', 'border', 'border-amber-200/80', 'px-3', 'py-1.5', 'text-[11px]', 'text-amber-800', 'font-medium')}>
                  <span className={cn('rounded', 'bg-amber-200/70', 'px-1.5', 'py-0.5', 'text-[9px]', 'font-bold', 'uppercase', 'tracking-wider', 'text-amber-900', 'shrink-0')}>
                    Provenance: SYNTHETIC_BENCHMARK
                  </span>
                  <span>
                    Simulated indicative values for algorithmic research and benchmarking (not actual transactional land registry data).
                  </span>
                </div>
              </div>

              <div className="space-y-1.5">
                <div className={cn('flex', 'justify-between', 'text-xs')}>
                  <span className={cn('font-medium', 'text-slate-700')}>Total Investment Budget:</span>
                  <span className={cn('font-mono', 'font-bold', 'text-blue-600')}>₹{portfolioBudget.toFixed(1)} Cr</span>
                </div>
                <input
                  type="range"
                  min={6}
                  max={20}
                  step={0.5}
                  value={portfolioBudget}
                  onChange={(e) => setPortfolioBudget(parseFloat(e.target.value))}
                  className={cn('w-full', 'accent-blue-600')}
                />
                <p className={cn('text-[10px]', 'text-slate-500')}>
                  Allocates across Hinjewadi, Wakad, Baner, PCMC, and Kharadi parcels.
                </p>
              </div>

              <div className="space-y-1.5">
                <div className={cn('flex', 'justify-between', 'text-xs')}>
                  <span className={cn('font-medium', 'text-slate-700')}>Risk Aversion Factor (λ):</span>
                  <span className={cn('font-mono', 'font-bold', 'text-blue-600')}>{portfolioRiskAversion.toFixed(2)}</span>
                </div>
                <input
                  type="range"
                  min={0.1}
                  max={1.0}
                  step={0.05}
                  value={portfolioRiskAversion}
                  onChange={(e) => setPortfolioRiskAversion(parseFloat(e.target.value))}
                  className={cn('w-full', 'accent-blue-600')}
                />
                <p className={cn('text-[10px]', 'text-slate-500')}>
                  Higher values penalize volatile parcel micro-markets.
                </p>
              </div>

              <div className={cn('rounded-xl', 'bg-slate-50', 'border', 'border-slate-200/60', 'p-3', 'text-[11px]', 'text-slate-600', 'space-y-1')}>
                <div className={cn('font-semibold', 'text-slate-800')}>Micro-Market Diversification:</div>
                <div>Enforces spatial anti-clustering penalty to avoid single-zone concentration.</div>
              </div>
            </>
          )}

          {selectedProblem === "knapsack" && (
            <>
              <div className="space-y-1.5">
                <div className={cn('flex', 'justify-between', 'text-xs')}>
                  <span className={cn('font-medium', 'text-slate-700')}>Substation / Hub Capacity:</span>
                  <span className={cn('font-mono', 'font-bold', 'text-blue-600')}>{knapsackCapacity.toFixed(0)} Units</span>
                </div>
                <input
                  type="range"
                  min={8}
                  max={25}
                  step={1}
                  value={knapsackCapacity}
                  onChange={(e) => setKnapsackCapacity(parseFloat(e.target.value))}
                  className={cn('w-full', 'accent-blue-600')}
                />
                <p className={cn('text-[10px]', 'text-slate-500')}>
                  Selects optimal combination of power transformers, EV clusters, and storage.
                </p>
              </div>
              <div className={cn('rounded-xl', 'bg-slate-50', 'border', 'border-slate-200/60', 'p-3', 'text-[11px]', 'text-slate-600', 'space-y-1', 'md:col-span-2')}>
                <div className={cn('font-semibold', 'text-slate-800')}>Binary Slack Expansion:</div>
                <div>Capacity constraint is converted into exact QUBO via powers-of-two slack bits.</div>
              </div>
            </>
          )}

          {selectedProblem === "facility_location" && (
            <>
              <div className={cn('rounded-xl', 'bg-slate-50', 'border', 'border-slate-200/60', 'p-3', 'text-[11px]', 'text-slate-600', 'space-y-1', 'md:col-span-3')}>
                <div className={cn('font-semibold', 'text-slate-800')}>PMRDA Regional Infrastructure EV Hubs & Depots:</div>
                <div>
                  Selects optimal regional logistics/medical hubs among Baner, Wakad, Hinjewadi, and PCMC
                  to minimize aggregate travel distance to demand centers.
                </div>
              </div>

              <div className="space-y-1.5">
                <div className={cn('flex', 'justify-between', 'text-xs')}>
                  <span className={cn('font-medium', 'text-slate-700')}>Formulation Model:</span>
                  <span className={cn('font-mono', 'text-[10px]', 'font-bold', 'text-indigo-600')}>
                    {facilityFormulation === "full_p_median" ? "N = 20 Qubits (Joint y_i & x_ij)" : "N = 4 Qubits (M-Variable)"}
                  </span>
                </div>
                <select
                  value={facilityFormulation}
                  onChange={(e) => setFacilityFormulation(e.target.value as any)}
                  className={cn('w-full', 'rounded-lg', 'border', 'border-slate-200', 'bg-white', 'p-1.5', 'text-xs', 'font-semibold')}
                >
                  <option value="full_p_median">Complete Joint P-Median (N = M + M*D variables)</option>
                  <option value="spatial_surrogate">Spatial Surrogate Heuristic (N = M variables)</option>
                </select>
                <p className={cn('text-[10px]', 'text-slate-500')}>
                  {facilityFormulation === "full_p_median"
                    ? "Jointly optimizes facility openings and exact demand assignments (max 20 qubits on CPU)."
                    : "Fast surrogate clustering for large candidate topologies."}
                </p>
              </div>

              <div className="space-y-1.5">
                <div className={cn('flex', 'justify-between', 'text-xs')}>
                  <span className={cn('font-medium', 'text-slate-700')}>Facilities to Open (k):</span>
                  <span className={cn('font-mono', 'font-bold', 'text-blue-600')}>{facilityK} Hubs</span>
                </div>
                <input
                  type="range"
                  min={1}
                  max={3}
                  step={1}
                  value={facilityK}
                  onChange={(e) => setFacilityK(parseInt(e.target.value))}
                  className={cn('w-full', 'accent-blue-600')}
                />
                <p className={cn('text-[10px]', 'text-slate-500')}>
                  Target facility cardinality enforced via quadratic QUBO penalty.
                </p>
              </div>

              <div className="space-y-1.5">
                <div className={cn('flex', 'justify-between', 'text-xs')}>
                  <span className={cn('font-medium', 'text-slate-700')}>Anti-Clustering Radius (R):</span>
                  <span className={cn('font-mono', 'font-bold', 'text-blue-600')}>{facilityRedundancyKm.toFixed(1)} km</span>
                </div>
                <input
                  type="range"
                  min={1.0}
                  max={8.0}
                  step={0.5}
                  value={facilityRedundancyKm}
                  onChange={(e) => setFacilityRedundancyKm(parseFloat(e.target.value))}
                  className={cn('w-full', 'accent-blue-600')}
                />
                <p className={cn('text-[10px]', 'text-slate-500')}>
                  Penalizes co-location of hubs within spatial proximity threshold.
                </p>
              </div>

              <div className="space-y-1.5">
                <div className={cn('flex', 'justify-between', 'text-xs')}>
                  <span className={cn('font-medium', 'text-slate-700')}>Capacity Limits:</span>
                  <span className={cn('font-mono', 'font-bold', 'text-emerald-600')}>{facilityCapacityEnabled ? "Enforced" : "Unbounded"}</span>
                </div>
                <label className={cn('flex', 'items-center', 'gap-2', 'text-xs', 'text-slate-700', 'cursor-pointer', 'pt-1.5')}>
                  <input
                    type="checkbox"
                    checked={facilityCapacityEnabled}
                    onChange={(e) => setFacilityCapacityEnabled(e.target.checked)}
                    className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                  />
                  <span>Enforce Hub Capacities (5.0 - 8.0 Cr units)</span>
                </label>
              </div>

              <div className={cn('flex', 'items-end', 'md:col-span-2')}>
                <button
                  onClick={handleRunFacilityLocation}
                  disabled={isRunningFacility}
                  className={cn('w-full', 'flex', 'items-center', 'justify-center', 'gap-1.5', 'rounded-xl', 'bg-blue-600', 'px-4', 'py-2.5', 'text-xs', 'font-semibold', 'text-white', 'shadow-xs', 'hover:bg-blue-700', 'disabled:opacity-50')}
                >
                  <Play className={cn('h-3.5', 'w-3.5')} />
                  {isRunningFacility ? "Solving Facility Location..." : "Run 4-Way Facility Benchmark"}
                </button>
              </div>
            </>
          )}

          {selectedProblem === "resource_allocation" && (
            <>
              <div className={cn('rounded-xl', 'bg-slate-50', 'border', 'border-slate-200/60', 'p-3', 'text-[11px]', 'text-slate-600', 'space-y-1', 'md:col-span-3')}>
                <div className={cn('font-semibold', 'text-slate-800')}>Bipartite Heavy Machinery Scheduling:</div>
                <div>
                  Matches specialized piling rigs, tower cranes, and excavators to active project foundation jobs under capacity constraints.
                </div>
              </div>

              <div className="space-y-1.5">
                <div className={cn('flex', 'justify-between', 'text-xs')}>
                  <span className={cn('font-medium', 'text-slate-700')}>Over-allocation Collision Penalty (P):</span>
                  <span className={cn('font-mono', 'font-bold', 'text-blue-600')}>{resourcePenalty.toFixed(0)}</span>
                </div>
                <input
                  type="range"
                  min={50}
                  max={500}
                  step={25}
                  value={resourcePenalty}
                  onChange={(e) => setResourcePenalty(parseFloat(e.target.value))}
                  className={cn('w-full', 'accent-blue-600')}
                />
                <p className={cn('text-[10px]', 'text-slate-500')}>
                  Multiplier penalizing task collision or unassigned requirements.
                </p>
              </div>

              <div className={cn('rounded-xl', 'bg-slate-50', 'border', 'border-slate-200/60', 'p-3', 'text-[11px]', 'text-slate-600', 'space-y-1')}>
                <div className={cn('font-semibold', 'text-slate-800')}>Skill Compatibility:</div>
                <div>Piling, Crane, and Excavator skill requirements are strictly mapped.</div>
              </div>

              <div className={cn('flex', 'items-end')}>
                <button
                  onClick={handleRunResourceAllocation}
                  disabled={isRunningResource}
                  className={cn('w-full', 'flex', 'items-center', 'justify-center', 'gap-1.5', 'rounded-xl', 'bg-blue-600', 'px-4', 'py-2.5', 'text-xs', 'font-semibold', 'text-white', 'shadow-xs', 'hover:bg-blue-700', 'disabled:opacity-50')}
                >
                  <Play className={cn('h-3.5', 'w-3.5')} />
                  {isRunningResource ? "Scheduling Resources..." : "Run 4-Way Resource Benchmark"}
                </button>
              </div>
            </>
          )}
        </div>
      </div>

      {/* ── 2. MATHEMATICAL QUBO & ISING MATRIX VISUALIZATION ─────────── */}
      {problemData && (
        <div className={cn('grid', 'grid-cols-1', 'lg:grid-cols-3', 'gap-6')}>
          {/* QUBO Matrix Heatmap Card */}
          <div className={cn('rounded-2xl', 'border', 'border-slate-200/80', 'bg-white', 'p-6', 'shadow-xs', 'lg:col-span-2')}>
            <div className={cn('flex', 'items-center', 'justify-between', 'mb-4')}>
              <div>
                <h3 className={cn('font-display', 'text-sm', 'font-bold', 'text-slate-900', 'flex', 'items-center', 'gap-2')}>
                  <Binary className={cn('h-4', 'w-4', 'text-indigo-600')} />
                  QUBO Matrix Q ({problemData.num_variables} × {problemData.num_variables})
                </h3>
                <p className={cn('text-[11px]', 'text-slate-500')}>
                  Energy = x^T Q x + {problemData.qubo.offset.toFixed(2)} (Diagonal: Linear weights, Off-diagonal: Couplings)
                </p>
              </div>

              {quboValidation && (
                <div className={cn('flex', 'items-center', 'gap-1.5', 'text-[11px]', 'text-emerald-700', 'bg-emerald-50', 'border', 'border-emerald-200', 'px-2.5', 'py-1', 'rounded-md', 'font-medium')}>
                  <CheckCircle2 className={cn('h-3.5', 'w-3.5', 'text-emerald-600')} />
                  <span>Algebraically Validated</span>
                </div>
              )}
            </div>

            {/* Matrix Heatmap Table */}
            <div className={cn('overflow-x-auto', 'border', 'border-slate-100', 'rounded-xl', 'p-2', 'bg-slate-50/50', 'max-h-72', 'overflow-y-auto', 'font-mono', 'text-[11px]')}>
              <table className={cn('w-full', 'border-collapse', 'text-center')}>
                <thead>
                  <tr>
                    <th className={cn('p-1', 'text-slate-400', 'font-normal', 'text-[10px]')}></th>
                    {problemData.variable_names.map((name, idx) => (
                      <th
                        key={idx}
                        className={cn('p-1', 'font-medium', 'text-slate-600', 'max-w-[60px]', 'truncate')}
                        title={name}
                      >
                        v{idx}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {problemData.qubo.matrix.map((row, rIdx) => (
                    <tr key={rIdx}>
                      <td className={cn('p-1', 'font-medium', 'text-slate-600', 'text-left', 'text-[10px]', 'max-w-[70px]', 'truncate')} title={problemData.variable_names[rIdx]}>
                        v{rIdx}
                      </td>
                      {row.map((val, cIdx) => {
                        const isDiag = rIdx === cIdx;
                        const isZero = Math.abs(val) < 1e-6;
                        let bg = "bg-white text-slate-400";
                        if (!isZero) {
                          if (val < 0) bg = "bg-emerald-100 text-emerald-800 font-semibold";
                          else if (isDiag) bg = "bg-blue-100 text-blue-900 font-bold";
                          else bg = "bg-amber-100 text-amber-900 font-medium";
                        }
                        return (
                          <td
                            key={cIdx}
                            className={cn(
                              "p-1.5 border border-slate-200/50 rounded-sm text-[10px] transition-colors",
                              bg
                            )}
                            title={`${problemData.variable_names[rIdx]} - ${problemData.variable_names[cIdx]}: ${val.toFixed(2)}`}
                          >
                            {val.toFixed(1)}
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Variable Legend */}
            <div className={cn('mt-3', 'flex', 'flex-wrap', 'gap-2', 'text-[10px]', 'text-slate-600', 'font-mono')}>
              {problemData.variable_names.map((v, i) => (
                <span key={i} className={cn('bg-slate-100', 'px-2', 'py-0.5', 'rounded', 'border', 'border-slate-200')}>
                  v{i}: {v}
                </span>
              ))}
            </div>
          </div>

          {/* Spectral Diagnostics & Ising Hamiltonian */}
          <div className="space-y-4">
            <div className={cn('rounded-2xl', 'border', 'border-slate-200/80', 'bg-white', 'p-5', 'shadow-xs')}>
              <h4 className={cn('font-display', 'text-xs', 'font-bold', 'text-slate-900', 'mb-3', 'flex', 'items-center', 'gap-1.5')}>
                <Scale className={cn('h-3.5', 'w-3.5', 'text-blue-600')} />
                Spectral & Algebraic Diagnostics
              </h4>

              {quboValidation && (
                <div className={cn('space-y-2', 'text-xs', 'font-mono')}>
                  <div className={cn('flex', 'justify-between', 'py-1', 'border-b', 'border-slate-100')}>
                    <span className="text-slate-500">Variables (n):</span>
                    <span className={cn('font-bold', 'text-slate-800')}>{quboValidation.num_variables}</span>
                  </div>
                  <div className={cn('flex', 'justify-between', 'py-1', 'border-b', 'border-slate-100')}>
                    <span className="text-slate-500">Condition Number κ:</span>
                    <span className={cn('font-bold', 'text-slate-800')}>
                      {quboValidation.condition_number ? quboValidation.condition_number.toFixed(2) : "N/A"}
                    </span>
                  </div>
                  <div className={cn('flex', 'justify-between', 'py-1', 'border-b', 'border-slate-100')}>
                    <span className="text-slate-500">Min Eigenvalue λ_min:</span>
                    <span className={cn('font-bold', 'text-slate-800')}>{quboValidation.min_eigenvalue}</span>
                  </div>
                  <div className={cn('flex', 'justify-between', 'py-1', 'border-b', 'border-slate-100')}>
                    <span className="text-slate-500">Max Eigenvalue λ_max:</span>
                    <span className={cn('font-bold', 'text-slate-800')}>{quboValidation.max_eigenvalue}</span>
                  </div>
                  <div className={cn('flex', 'justify-between', 'py-1')}>
                    <span className="text-slate-500">Dynamic Range:</span>
                    <span className={cn('font-bold', 'text-slate-800')}>{quboValidation.dynamic_range_db} dB</span>
                  </div>
                </div>
              )}
            </div>

            {/* Ising Model Mapping */}
            {isingData && (
              <div className={cn('rounded-2xl', 'border', 'border-slate-200/80', 'bg-white', 'p-5', 'shadow-xs')}>
                <h4 className={cn('font-display', 'text-xs', 'font-bold', 'text-slate-900', 'mb-2', 'flex', 'items-center', 'gap-1.5')}>
                  <Zap className={cn('h-3.5', 'w-3.5', 'text-indigo-600')} />
                  Ising Mapping H(z)
                </h4>
                <p className={cn('text-[10px]', 'text-slate-500', 'mb-2')}>
                  Mapped via z_i = 1 - 2 x_i. Total Pauli terms: {isingData.pauli_terms.length}
                </p>
                <div className={cn('space-y-1', 'font-mono', 'text-[10px]', 'max-h-32', 'overflow-y-auto', 'bg-slate-50', 'p-2', 'rounded-lg', 'border', 'border-slate-100')}>
                  {isingData.pauli_terms.slice(0, 8).map((term, tIdx) => (
                    <div key={tIdx} className={cn('flex', 'justify-between', 'text-slate-700')}>
                      <span className={cn('text-indigo-600', 'font-semibold')}>{term.pauli}</span>
                      <span>{term.coefficient.toFixed(3)}</span>
                    </div>
                  ))}
                  {isingData.pauli_terms.length > 8 && (
                    <div className={cn('text-slate-400', 'text-center', 'pt-1', 'italic')}>
                      + {isingData.pauli_terms.length - 8} additional Pauli terms
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── 3. PARAMETERIZED QAOA SIMULATION CONTROLS & HISTOGRAM ─────── */}
      <div className={cn('rounded-2xl', 'border', 'border-slate-200/80', 'bg-white', 'p-6', 'shadow-xs', 'space-y-6')}>
        <div className={cn('flex', 'flex-col', 'md:flex-row', 'md:items-center', 'justify-between', 'gap-4', 'pb-4', 'border-b', 'border-slate-100')}>
          <div>
            <h3 className={cn('font-display', 'text-sm', 'font-bold', 'text-slate-900', 'flex', 'items-center', 'gap-2')}>
              <Atom className={cn('h-4', 'w-4', 'text-blue-600')} />
              Configurable QAOA Quantum Simulation Engine
            </h3>
            <p className={cn('text-xs', 'text-slate-500')}>
              Parametric variational quantum circuit U(C, γ) U(B, β) optimized via classical feedback loop
            </p>
          </div>

          <div className={cn('flex', 'items-center', 'gap-2')}>
            <button
              onClick={handleRunMILP}
              disabled={isRunningClassical || !problemData}
              className={cn('flex', 'items-center', 'gap-1.5', 'rounded-xl', 'border', 'border-slate-300', 'bg-white', 'px-3', 'py-2', 'text-xs', 'font-semibold', 'text-slate-700', 'shadow-2xs', 'hover:bg-slate-50', 'disabled:opacity-50')}
            >
              <Cpu className={cn('h-3.5', 'w-3.5', 'text-slate-600')} />
              {isRunningClassical ? "Solving MILP..." : "Run HiGHS MILP"}
            </button>

            <button
              onClick={handleRunQAOA}
              disabled={isRunningQAOA || !problemData}
              className={cn('flex', 'items-center', 'gap-1.5', 'rounded-xl', 'bg-blue-600', 'px-4', 'py-2', 'text-xs', 'font-semibold', 'text-white', 'shadow-sm', 'hover:bg-blue-700', 'disabled:opacity-50')}
            >
              <Play className={cn('h-3.5', 'w-3.5')} />
              {isRunningQAOA ? "Simulating QAOA..." : "Execute QAOA"}
            </button>
          </div>
        </div>

        {/* Hyperparameter Controls */}
        <div className={cn('grid', 'grid-cols-2', 'sm:grid-cols-5', 'gap-4')}>
          <div className="space-y-1">
            <label className={cn('text-[11px]', 'font-medium', 'text-slate-600')}>Circuit Depth (p):</label>
            <select
              value={depthP}
              onChange={(e) => setDepthP(parseInt(e.target.value))}
              className={cn('w-full', 'rounded-lg', 'border', 'border-slate-200', 'bg-white', 'p-1.5', 'text-xs', 'font-semibold')}
            >
              <option value={1}>p = 1 (Fast)</option>
              <option value={2}>p = 2 (Higher Fidelity)</option>
              <option value={3}>p = 3 (Deep)</option>
            </select>
          </div>

          <div className="space-y-1">
            <label className={cn('text-[11px]', 'font-medium', 'text-slate-600')}>Optimizer:</label>
            <select
              value={optimizerName}
              onChange={(e) => setOptimizerName(e.target.value)}
              className={cn('w-full', 'rounded-lg', 'border', 'border-slate-200', 'bg-white', 'p-1.5', 'text-xs', 'font-semibold')}
            >
              <option value="COBYLA">COBYLA (Simplex)</option>
              <option value="NELDER-MEAD">Nelder-Mead</option>
              <option value="SLSQP">SLSQP</option>
            </select>
          </div>

          <div className="space-y-1">
            <label className={cn('text-[11px]', 'font-medium', 'text-slate-600')}>Parameter Strategy:</label>
            <select
              value={strategy}
              onChange={(e) => setStrategy(e.target.value)}
              className={cn('w-full', 'rounded-lg', 'border', 'border-slate-200', 'bg-white', 'p-1.5', 'text-xs', 'font-semibold')}
            >
              <option value="linear_ramp">Linear Ramp (Adiabatic)</option>
              <option value="random">Random Initialization</option>
              <option value="fourier">Fourier Heuristic</option>
            </select>
          </div>

          <div className="space-y-1">
            <label className={cn('text-[11px]', 'font-medium', 'text-slate-600')}>Measurement Shots:</label>
            <select
              value={shots}
              onChange={(e) => setShots(parseInt(e.target.value))}
              className={cn('w-full', 'rounded-lg', 'border', 'border-slate-200', 'bg-white', 'p-1.5', 'text-xs', 'font-semibold')}
            >
              <option value={1024}>1,024 shots</option>
              <option value={2048}>2,048 shots</option>
              <option value={4096}>4,096 shots</option>
            </select>
          </div>

          <div className="space-y-1">
            <label className={cn('text-[11px]', 'font-medium', 'text-slate-600')}>Max Iterations:</label>
            <input
              type="number"
              min={10}
              max={80}
              value={maxiter}
              onChange={(e) => setMaxiter(parseInt(e.target.value) || 30)}
              className={cn('w-full', 'rounded-lg', 'border', 'border-slate-200', 'bg-white', 'p-1.5', 'text-xs', 'font-mono', 'font-semibold')}
            />
          </div>
        </div>

        {/* Results Presentation (QAOA + MILP Comparison) */}
        {qaoaResult && (
          <div className={cn('space-y-6', 'pt-2')}>
            {/* KPI Cards */}
            <div className={cn('grid', 'grid-cols-2', 'md:grid-cols-4', 'gap-4')}>
              <div className={cn('rounded-xl', 'border', 'border-slate-200', 'bg-slate-50/60', 'p-3.5', 'space-y-1')}>
                <div className={cn('text-[10px]', 'font-medium', 'text-slate-500', 'uppercase', 'tracking-wider')}>
                  Best Sampled Bitstring
                </div>
                <div className={cn('font-mono', 'text-base', 'font-bold', 'text-blue-600')}>
                  |{qaoaResult.best_sampled_bitstring || qaoaResult.optimal_bitstring}⟩
                </div>
                <div className={cn('text-[10px]', 'text-slate-500')}>
                  Most frequent: |{qaoaResult.most_frequent_bitstring || qaoaResult.optimal_bitstring}⟩
                </div>
              </div>

              <div className={cn('rounded-xl', 'border', 'border-slate-200', 'bg-slate-50/60', 'p-3.5', 'space-y-1')}>
                <div className={cn('text-[10px]', 'font-medium', 'text-slate-500', 'uppercase', 'tracking-wider')}>
                  Best Sampled Energy
                </div>
                <div className={cn('font-mono', 'text-base', 'font-bold', 'text-slate-900')}>
                  {qaoaResult.best_sampled_energy.toFixed(4)}
                </div>
                <div className={cn('text-[10px]', 'text-slate-500')}>
                  Expected ⟨H⟩: {qaoaResult.expected_energy.toFixed(4)}
                </div>
              </div>

              <div className={cn('rounded-xl', 'border', 'border-slate-200', 'bg-slate-50/60', 'p-3.5', 'space-y-1')}>
                <div className={cn('text-[10px]', 'font-medium', 'text-slate-500', 'uppercase', 'tracking-wider')}>
                  Ground State Prob P(GS)
                </div>
                <div className={cn('font-mono', 'text-base', 'font-bold', 'text-emerald-600')}>
                  {(qaoaResult.ground_state_probability * 100).toFixed(2)}%
                </div>
                <div className={cn('text-[10px]', 'text-slate-500')}>
                  Over {qaoaResult.shots.toLocaleString()} measurement shots
                </div>
              </div>

              <div className={cn('rounded-xl', 'border', 'border-slate-200', 'bg-slate-50/60', 'p-3.5', 'space-y-1')}>
                <div className={cn('text-[10px]', 'font-medium', 'text-slate-500', 'uppercase', 'tracking-wider')}>
                  Shift-Invariant Approx Ratio
                </div>
                <div className={cn('font-mono', 'text-base', 'font-bold', 'text-indigo-600')}>
                  α = {qaoaResult.approximation_ratio ? qaoaResult.approximation_ratio.toFixed(4) : "1.0000"}
                </div>
                <div className={cn('text-[10px]', 'text-slate-500')}>
                  Time: {qaoaResult.solve_time_ms.toFixed(0)} ms ({qaoaResult.iterations} steps)
                </div>
              </div>
            </div>

            {/* Convergence Trajectory Chart & Measurement Distribution */}
            <div className={cn('grid', 'grid-cols-1', 'lg:grid-cols-2', 'gap-6')}>
              {/* Convergence Line Chart */}
              <div className={cn('rounded-xl', 'border', 'border-slate-200', 'p-4', 'bg-white')}>
                <h4 className={cn('font-display', 'text-xs', 'font-bold', 'text-slate-900', 'mb-2', 'flex', 'items-center', 'gap-1.5')}>
                  <TrendingDown className={cn('h-3.5', 'w-3.5', 'text-blue-600')} />
                  QAOA Classical Optimization Convergence
                </h4>
                <div className={cn('h-56', 'w-full')}>
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={qaoaResult.trajectory}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                      <XAxis dataKey="iteration" tick={{ fontSize: 10 }} label={{ value: "Iteration", position: "insideBottom", offset: -5, fontSize: 10 }} />
                      <YAxis tick={{ fontSize: 10 }} label={{ value: "Energy E(γ, β)", angle: -90, position: "insideLeft", fontSize: 10 }} />
                      <Tooltip
                        contentStyle={{ backgroundColor: "#ffffff", borderRadius: "8px", border: "1px solid #e2e8f0", fontSize: "11px" }}
                      />
                      <Line type="monotone" dataKey="energy" stroke="#2563eb" strokeWidth={2} dot={{ r: 2 }} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Measurement Distribution Bar Chart */}
              <div className={cn('rounded-xl', 'border', 'border-slate-200', 'p-4', 'bg-white')}>
                <h4 className={cn('font-display', 'text-xs', 'font-bold', 'text-slate-900', 'mb-2', 'flex', 'items-center', 'gap-1.5')}>
                  <BarChart3 className={cn('h-3.5', 'w-3.5', 'text-indigo-600')} />
                  Top Measurement Bitstrings (Qiskit Aer)
                </h4>
                <div className={cn('h-56', 'w-full')}>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={qaoaResult.top_measurements.slice(0, 8)}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                      <XAxis dataKey="bitstring" tick={{ fontSize: 9 }} />
                      <YAxis tick={{ fontSize: 10 }} unit="%" tickFormatter={(v) => (v * 100).toFixed(0)} />
                      <Tooltip
                        formatter={(val: any) => [`${(Number(val) * 100).toFixed(1)}%`, "Probability"]}
                        contentStyle={{ backgroundColor: "#ffffff", borderRadius: "8px", border: "1px solid #e2e8f0", fontSize: "11px" }}
                      />
                      <Bar dataKey="probability" radius={[4, 4, 0, 0]}>
                        {qaoaResult.top_measurements.slice(0, 8).map((entry, index) => (
                          <Cell
                            key={`cell-${index}`}
                            fill={entry.bitstring === qaoaResult.optimal_bitstring ? "#2563eb" : "#94a3b8"}
                          />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* MILP Result Callout if run standalone */}
        {classicalResult && (
          <div className={cn('rounded-xl', 'border', 'border-emerald-200', 'bg-emerald-50/50', 'p-4', 'flex', 'items-center', 'justify-between')}>
            <div className={cn('flex', 'items-center', 'gap-3')}>
              <div className={cn('rounded-lg', 'bg-emerald-600', 'p-2', 'text-white')}>
                <ShieldCheck className={cn('h-4', 'w-4')} />
              </div>
              <div>
                <div className={cn('text-xs', 'font-bold', 'text-emerald-950')}>
                  Exact Classical Baseline: SciPy HiGHS MILP
                </div>
                <div className={cn('text-[11px]', 'text-emerald-800', 'font-mono')}>
                  Optimal bitstring: |{classicalResult.optimal_bitstring}⟩ — Provable Global Minimum: {classicalResult.objective_value.toFixed(4)}
                </div>
              </div>
            </div>
            <div className={cn('text-right', 'text-xs', 'font-mono', 'text-emerald-900')}>
              Time: {classicalResult.solve_time_ms.toFixed(1)} ms
            </div>
          </div>
        )}
      </div>

      {/* ── 4. HEAD-TO-HEAD 5-WAY COMPARATIVE BENCHMARK ───────────────── */}
      <div className={cn('rounded-2xl', 'border', 'border-slate-200/80', 'bg-white', 'p-6', 'shadow-xs', 'space-y-5')}>
        <div className={cn('flex', 'flex-col', 'sm:flex-row', 'sm:items-center', 'justify-between', 'gap-4', 'pb-4', 'border-b', 'border-slate-100')}>
          <div>
            <h3 className={cn('font-display', 'text-sm', 'font-bold', 'text-slate-900', 'flex', 'items-center', 'gap-2')}>
              <Scale className={cn('h-4', 'w-4', 'text-purple-600')} />
              Rigorous 5-Way Quantum vs Classical Benchmark Matrix
            </h3>
            <p className={cn('text-xs', 'text-slate-500')}>
              Evaluates SciPy HiGHS MILP, Brute-Force (2^n), Greedy, Simulated Annealing, and QAOA on identical formulation
            </p>
          </div>

          <button
            onClick={handleRunBenchmark}
            disabled={isRunningBenchmark || !problemData}
            className={cn('flex', 'items-center', 'gap-1.5', 'rounded-xl', 'bg-purple-600', 'px-4', 'py-2', 'text-xs', 'font-semibold', 'text-white', 'shadow-sm', 'hover:bg-purple-700', 'disabled:opacity-50')}
          >
            <BarChart3 className={cn('h-3.5', 'w-3.5')} />
            {isRunningBenchmark ? "Benchmarking Solvers..." : "Run Head-to-Head Benchmark"}
          </button>
        </div>

        {benchmarkResult && (
          <div className="space-y-4">
            <div className={cn('overflow-x-auto', 'border', 'border-slate-200', 'rounded-xl')}>
              <table className={cn('w-full', 'text-left', 'text-xs', 'border-collapse')}>
                <thead>
                  <tr className={cn('bg-slate-50', 'border-b', 'border-slate-200', 'text-slate-600', 'font-medium')}>
                    <th className="p-3">Solver</th>
                    <th className="p-3">Type</th>
                    <th className="p-3">Best Bitstring |x⟩</th>
                    <th className="p-3">Evaluated Energy E(x)</th>
                    <th className="p-3">Abs Gap (ΔE)</th>
                    <th className="p-3">Optimality Gap</th>
                    <th className="p-3">Shift-Inv Approx (α)</th>
                    <th className="p-3">Solve Time</th>
                    <th className="p-3">Iterations</th>
                  </tr>
                </thead>
                <tbody className={cn('divide-y', 'divide-slate-100', 'font-mono', 'text-[11px]')}>
                  {benchmarkResult.solvers.map((s, idx) => {
                    const isOptimal = Math.abs(s.energy - benchmarkResult.exact_ground_energy) < 1e-4;
                    const displayedBitstring = s.best_bitstring || s.optimal_bitstring;
                    const evalEnergy = s.bitstring_evaluated_energy !== undefined ? s.bitstring_evaluated_energy : s.energy;
                    const absGap = s.absolute_optimality_gap !== undefined ? s.absolute_optimality_gap : Math.max(0, s.energy - benchmarkResult.exact_ground_energy);
                    return (
                      <tr
                        key={idx}
                        className={cn(
                          "transition-colors",
                          isOptimal ? "bg-emerald-50/30" : "hover:bg-slate-50/50"
                        )}
                      >
                        <td className={cn('p-3', 'font-bold', 'text-slate-900', 'font-sans', 'flex', 'items-center', 'gap-1.5')}>
                          {s.is_quantum ? (
                            <Atom className={cn('h-3.5', 'w-3.5', 'text-blue-600', 'shrink-0')} />
                          ) : (
                            <Cpu className={cn('h-3.5', 'w-3.5', 'text-slate-600', 'shrink-0')} />
                          )}
                          <span>{s.solver_name}</span>
                        </td>
                        <td className={cn('p-3', 'font-sans', 'text-slate-600')}>
                          {s.is_quantum ? "Quantum Sim" : "Classical"}
                        </td>
                        <td className={cn('p-3', 'font-bold', 'text-blue-700')}>|{displayedBitstring}⟩</td>
                        <td className={cn('p-3', 'font-bold', 'text-slate-900')}>{evalEnergy.toFixed(4)}</td>
                        <td className={cn('p-3', 'text-slate-700')}>+{absGap.toFixed(4)}</td>
                        <td className="p-3">
                          <span
                            className={cn(
                              "rounded px-1.5 py-0.5 text-[10px] font-bold",
                              s.optimality_gap_pct < 0.01
                                ? "bg-emerald-100 text-emerald-800"
                                : s.optimality_gap_pct < 10.0
                                ? "bg-amber-100 text-amber-800"
                                : "bg-red-100 text-red-800"
                            )}
                          >
                            {s.optimality_gap_pct.toFixed(2)}%
                          </span>
                        </td>
                        <td className={cn('p-3', 'font-semibold', 'text-slate-700')}>
                          {s.approximation_ratio.toFixed(4)}
                        </td>
                        <td className={cn('p-3', 'text-slate-600')}>{s.solve_time_ms.toFixed(1)} ms</td>
                        <td className={cn('p-3', 'text-slate-500')}>{s.iterations}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>

            <div className={cn('flex', 'items-center', 'gap-2', 'text-[11px]', 'text-slate-500', 'bg-slate-50', 'px-3', 'py-1.5', 'rounded-lg', 'border', 'border-slate-200/60')}>
              <ShieldCheck className={cn('h-3.5', 'w-3.5', 'text-emerald-600', 'shrink-0')} />
              <span>
                Mathematical Verification: Every displayed bitstring has been independently re-evaluated via direct matrix multiplication E(x) = x^T Q x + c₀.
              </span>
            </div>

            {/* Scientific Summary Findings */}
            <div className={cn('rounded-xl', 'bg-slate-50', 'p-4', 'border', 'border-slate-200/60', 'space-y-1.5', 'text-xs')}>
              <div className={cn('font-bold', 'text-slate-800', 'flex', 'items-center', 'gap-1.5')}>
                <Info className={cn('h-3.5', 'w-3.5', 'text-blue-600')} />
                Benchmark Findings & Scientific Consensus:
              </div>
              <ul className={cn('list-disc', 'list-inside', 'space-y-1', 'text-slate-600', 'text-[11px]')}>
                {benchmarkResult.summary_findings.map((f, i) => (
                  <li key={i}>{f}</li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </div>

      {/* ── 5. FACILITY LOCATION 4-WAY BENCHMARK RESULTS ───────────────── */}
      {facilityResult && (
        <div className={cn('rounded-2xl', 'border', 'border-blue-200', 'bg-white', 'p-6', 'shadow-xs', 'space-y-6')}>
          <div className={cn('flex', 'flex-col', 'md:flex-row', 'md:items-center', 'justify-between', 'gap-3', 'pb-4', 'border-b', 'border-slate-100')}>
            <div>
              <div className={cn('flex', 'items-center', 'gap-2')}>
                <span className={cn('rounded-full', 'bg-blue-100', 'px-2.5', 'py-0.5', 'text-[10px]', 'font-bold', 'text-blue-700')}>
                  {facilityResult.formulation === "full_p_median" ? "Full Joint P-Median Model" : "Spatial Surrogate Model"}
                </span>
                <span className={cn('rounded-full', 'bg-indigo-100', 'px-2.5', 'py-0.5', 'text-[10px]', 'font-bold', 'text-indigo-700', 'font-mono')}>
                  N = {facilityResult.num_variables || (facilityResult.num_candidates + facilityResult.num_candidates * facilityResult.num_demands)} Qubits
                </span>
                <span className={cn('text-xs', 'font-mono', 'text-slate-500')}>ID: {facilityResult.optimization_id}</span>
              </div>
              <h3 className={cn('font-display', 'text-sm', 'font-bold', 'text-slate-900', 'mt-1')}>
                {facilityResult.problem_name}
              </h3>
            </div>
            <div className={cn('flex', 'items-center', 'gap-2')}>
              <span className={cn('rounded-lg', 'bg-emerald-50', 'border', 'border-emerald-200', 'px-2.5', 'py-1', 'text-xs', 'font-bold', 'text-emerald-700')}>
                Best Solver: {facilityResult.best_solver}
              </span>
            </div>
          </div>

          {/* Objective Breakdown & Mathematical Validation Cards */}
          <div className={cn('grid', 'grid-cols-2', 'md:grid-cols-4', 'gap-3')}>
            <div className={cn('rounded-xl', 'border', 'border-slate-200', 'bg-slate-50/60', 'p-3', 'space-y-1')}>
              <div className={cn('text-[10px]', 'font-medium', 'text-slate-500', 'uppercase')}>Fixed Opening Cost (Σ f_i y_i)</div>
              <div className={cn('font-mono', 'text-base', 'font-bold', 'text-slate-900')}>
                ₹{facilityResult.best_solution.total_opening_cost.toFixed(2)} Cr
              </div>
              <div className={cn('text-[10px]', 'text-slate-500')}>For {facilityResult.best_solution.selected_facility_ids.length} opened hubs</div>
            </div>

            <div className={cn('rounded-xl', 'border', 'border-slate-200', 'bg-slate-50/60', 'p-3', 'space-y-1')}>
              <div className={cn('text-[10px]', 'font-medium', 'text-slate-500', 'uppercase')}>Transport Cost (Σ d_j c_ij x_ij)</div>
              <div className={cn('font-mono', 'text-base', 'font-bold', 'text-blue-600')}>
                ₹{(facilityResult.best_solution.total_transport_cost ?? facilityResult.best_solution.total_demand_weighted_distance_km).toFixed(2)} Cr
              </div>
              <div className={cn('text-[10px]', 'text-slate-500')}>{facilityResult.num_demands} demand points served</div>
            </div>

            <div className={cn('rounded-xl', 'border', 'border-slate-200', 'bg-slate-50/60', 'p-3', 'space-y-1')}>
              <div className={cn('text-[10px]', 'font-medium', 'text-slate-500', 'uppercase')}>Total Objective Cost</div>
              <div className={cn('font-mono', 'text-base', 'font-bold', 'text-emerald-600')}>
                ₹{facilityResult.best_solution.total_cost.toFixed(2)} Cr
              </div>
              <div className={cn('text-[10px]', 'text-slate-500')}>Global Minimized Energy</div>
            </div>

            <div className={cn('rounded-xl', 'border', 'border-slate-200', 'bg-slate-50/60', 'p-3', 'space-y-1')}>
              <div className={cn('text-[10px]', 'font-medium', 'text-slate-500', 'uppercase')}>QUBO Energy & Feasibility</div>
              <div className={cn('font-mono', 'text-base', 'font-bold', facilityResult.best_solution.is_feasible ? 'text-emerald-700' : 'text-red-700')}>
                {facilityResult.best_solution.is_feasible ? "FEASIBLE" : "INFEASIBLE"}
              </div>
              <div className={cn('text-[10px]', 'text-slate-500', 'font-mono')}>
                E = {facilityResult.best_solution.objective_value.toFixed(2)}
              </div>
            </div>
          </div>

          {/* Mathematical Constraint Audit Badges */}
          <div className={cn('rounded-xl', 'bg-slate-50', 'p-3.5', 'border', 'border-slate-200/80', 'space-y-2')}>
            <div className={cn('font-bold', 'text-slate-800', 'text-xs', 'flex', 'items-center', 'gap-1.5')}>
              <ShieldCheck className={cn('h-3.5', 'w-3.5', 'text-emerald-600')} />
              P-Median Mathematical Constraint Validation:
            </div>
            <div className={cn('grid', 'grid-cols-1', 'sm:grid-cols-4', 'gap-2', 'text-xs')}>
              <div className={cn('rounded-lg', 'bg-white', 'p-2', 'border', 'border-slate-200')}>
                <span className="text-slate-500">1. Cardinality (Σ y_i = {facilityResult.k_facilities}):</span>{" "}
                <span className={cn('font-bold', facilityResult.best_solution.cardinality_violation === 0 ? 'text-emerald-600' : 'text-red-600')}>
                  {facilityResult.best_solution.cardinality_violation === 0 ? "PASSED" : `VIOLATION (${facilityResult.best_solution.cardinality_violation})`}
                </span>
              </div>
              <div className={cn('rounded-lg', 'bg-white', 'p-2', 'border', 'border-slate-200')}>
                <span className="text-slate-500">2. Exclusivity (Σ x_ij = 1):</span>{" "}
                <span className={cn('font-bold', (facilityResult.best_solution.unassigned_demands_count || 0) === 0 ? 'text-emerald-600' : 'text-red-600')}>
                  {(facilityResult.best_solution.unassigned_demands_count || 0) === 0 ? "PASSED" : `UNASSIGNED (${facilityResult.best_solution.unassigned_demands_count})`}
                </span>
              </div>
              <div className={cn('rounded-lg', 'bg-white', 'p-2', 'border', 'border-slate-200')}>
                <span className="text-slate-500">3. Linking (x_ij ≤ y_i):</span>{" "}
                <span className={cn('font-bold', (facilityResult.best_solution.closed_facility_assignments_count || 0) === 0 ? 'text-emerald-600' : 'text-red-600')}>
                  {(facilityResult.best_solution.closed_facility_assignments_count || 0) === 0 ? "PASSED" : `BREACH (${facilityResult.best_solution.closed_facility_assignments_count})`}
                </span>
              </div>
              <div className={cn('rounded-lg', 'bg-white', 'p-2', 'border', 'border-slate-200')}>
                <span className="text-slate-500">4. Capacity (Load ≤ C_i):</span>{" "}
                <span className={cn('font-bold', (facilityResult.best_solution.capacity_violation || 0) === 0 ? 'text-emerald-600' : 'text-red-600')}>
                  {(facilityResult.best_solution.capacity_violation || 0) === 0 ? "PASSED" : `OVERFLOW (${facilityResult.best_solution.capacity_violation})`}
                </span>
              </div>
            </div>
          </div>

          {/* Solvers Comparison Table */}
          <div className="space-y-2">
            <h4 className={cn('font-display', 'text-xs', 'font-bold', 'text-slate-800')}>Multi-Solver Benchmark (Identical P-Median QUBO):</h4>
            <div className={cn('overflow-x-auto', 'border', 'border-slate-200', 'rounded-xl')}>
              <table className={cn('w-full', 'text-left', 'text-xs', 'border-collapse')}>
                <thead>
                  <tr className={cn('bg-slate-50', 'border-b', 'border-slate-200', 'text-slate-600', 'font-medium')}>
                    <th className="p-3">Solver</th>
                    <th className="p-3">Type</th>
                    <th className="p-3">Optimal Bitstring</th>
                    <th className="p-3">Selected Hubs</th>
                    <th className="p-3">Total Cost</th>
                    <th className="p-3">Transport Cost</th>
                    <th className="p-3">Feasible</th>
                    <th className="p-3">Runtime</th>
                  </tr>
                </thead>
                <tbody className={cn('divide-y', 'divide-slate-100', 'font-mono', 'text-[11px]')}>
                  {facilityResult.solvers_evaluated.map((s, idx) => (
                    <tr key={idx} className={s.is_feasible ? "bg-emerald-50/20" : "bg-red-50/10"}>
                      <td className={cn('p-3', 'font-sans', 'font-bold', 'text-slate-900')}>{s.solver}</td>
                      <td className={cn('p-3', 'font-sans', 'text-slate-600')}>{s.solver_type}</td>
                      <td className={cn('p-3', 'text-blue-700', 'font-bold')}>|{s.optimal_bitstring}⟩</td>
                      <td className={cn('p-3', 'font-sans', 'text-slate-800')}>{s.selected_facility_names.join(", ")}</td>
                      <td className={cn('p-3', 'font-bold', 'text-slate-900')}>₹{s.total_cost.toFixed(2)} Cr</td>
                      <td className="p-3">₹{(s.total_transport_cost ?? s.total_demand_weighted_distance_km).toFixed(2)} Cr</td>
                      <td className="p-3">
                        <span className={cn('rounded', 'px-1.5', 'py-0.5', 'text-[10px]', 'font-bold', s.is_feasible ? 'bg-emerald-100 text-emerald-800' : 'bg-red-100 text-red-800')}>
                          {s.is_feasible ? "FEASIBLE" : `VIOLATION`}
                        </span>
                      </td>
                      <td className="p-3 text-slate-600">{s.runtime_ms.toFixed(1)} ms</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Actual Demand Allocations Table */}
          {facilityResult.demand_allocations && facilityResult.demand_allocations.length > 0 && (
            <div className="space-y-2">
              <h4 className={cn('font-display', 'text-xs', 'font-bold', 'text-slate-800')}>Actual Demand Assignments (from x_ij Decisions):</h4>
              <div className={cn('overflow-x-auto', 'border', 'border-slate-200', 'rounded-xl')}>
                <table className={cn('w-full', 'text-left', 'text-xs', 'border-collapse')}>
                  <thead>
                    <tr className={cn('bg-slate-50', 'border-b', 'border-slate-200', 'text-slate-600', 'font-medium')}>
                      <th className="p-2.5">Demand Center</th>
                      <th className="p-2.5">Weight (Units)</th>
                      <th className="p-2.5">Assigned Facility Hub</th>
                      <th className="p-2.5">Distance (km)</th>
                      <th className="p-2.5">Transport Cost</th>
                      <th className="p-2.5">Assignment Status</th>
                    </tr>
                  </thead>
                  <tbody className={cn('divide-y', 'divide-slate-100', 'text-[11px]')}>
                    {facilityResult.demand_allocations.map((alloc, aIdx) => (
                      <tr key={aIdx} className="hover:bg-slate-50">
                        <td className="p-2.5 font-bold text-slate-900">{alloc.demand_name}</td>
                        <td className="p-2.5 font-mono">{alloc.demand_weight ?? "-"}</td>
                        <td className="p-2.5 text-blue-700 font-semibold">{alloc.assigned_facility_name}</td>
                        <td className="p-2.5 font-mono">{alloc.distance_km.toFixed(2)} km</td>
                        <td className="p-2.5 font-mono">₹{(alloc.transport_cost ?? alloc.demand_cost ?? 0).toFixed(2)} Cr</td>
                        <td className="p-2.5">
                          <span className={cn('rounded', 'px-2', 'py-0.5', 'text-[10px]', 'font-bold', alloc.status === 'UNASSIGNED' ? 'bg-red-100 text-red-700' : 'bg-emerald-100 text-emerald-700')}>
                            {alloc.status || "ASSIGNED"}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Facility Utilization Table */}
          {facilityResult.facility_utilizations && facilityResult.facility_utilizations.length > 0 && (
            <div className="space-y-2">
              <h4 className={cn('font-display', 'text-xs', 'font-bold', 'text-slate-800')}>Facility Load & Capacity Utilization:</h4>
              <div className={cn('grid', 'grid-cols-1', 'sm:grid-cols-2', 'md:grid-cols-4', 'gap-3')}>
                {facilityResult.facility_utilizations.map((u, uIdx) => (
                  <div key={uIdx} className={cn('rounded-xl', 'border', u.is_open ? (u.capacity_breached ? 'border-red-300 bg-red-50/40' : 'border-emerald-200 bg-emerald-50/40') : 'border-slate-200 bg-slate-50/40', 'p-3', 'text-xs')}>
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-slate-900">{u.facility_name}</span>
                      <span className={cn('rounded px-1.5 py-0.5 text-[9px] font-bold uppercase', u.is_open ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-200 text-slate-600')}>
                        {u.is_open ? "OPEN" : "CLOSED"}
                      </span>
                    </div>
                    <div className="mt-2 space-y-1 text-[11px] font-mono">
                      <div className="flex justify-between text-slate-600">
                        <span>Load / Cap:</span>
                        <span className="font-bold">{u.total_demand_load} / {u.capacity ?? "∞"}</span>
                      </div>
                      <div className="flex justify-between text-slate-600">
                        <span>Utilization:</span>
                        <span className={cn('font-bold', u.capacity_breached ? 'text-red-600' : 'text-emerald-700')}>
                          {u.utilization_pct != null ? `${u.utilization_pct}%` : "N/A"}
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className={cn('text-[10px]', 'text-slate-500', 'bg-slate-50', 'p-2.5', 'rounded-lg', 'border', 'border-slate-200/60')}>
            {facilityResult.simulation_disclaimer}
          </div>
        </div>
      )}

      {/* ── 6. RESOURCE ALLOCATION 4-WAY BENCHMARK RESULTS ─────────────── */}
      {resourceResult && (
        <div className={cn('rounded-2xl', 'border', 'border-indigo-200', 'bg-white', 'p-6', 'shadow-xs', 'space-y-5')}>
          <div className={cn('flex', 'flex-col', 'md:flex-row', 'md:items-center', 'justify-between', 'gap-3', 'pb-4', 'border-b', 'border-slate-100')}>
            <div>
              <div className={cn('flex', 'items-center', 'gap-2')}>
                <span className={cn('rounded-full', 'bg-indigo-100', 'px-2.5', 'py-0.5', 'text-[10px]', 'font-bold', 'text-indigo-700')}>
                  Resource Scheduling Benchmark
                </span>
                <span className={cn('text-xs', 'font-mono', 'text-slate-500')}>ID: {resourceResult.optimization_id}</span>
              </div>
              <h3 className={cn('font-display', 'text-sm', 'font-bold', 'text-slate-900', 'mt-1')}>
                {resourceResult.problem_name}
              </h3>
            </div>
            <div className={cn('flex', 'items-center', 'gap-2')}>
              <span className={cn('rounded-lg', 'bg-emerald-50', 'border', 'border-emerald-200', 'px-2.5', 'py-1', 'text-xs', 'font-bold', 'text-emerald-700')}>
                Best Solver: {resourceResult.best_solver}
              </span>
            </div>
          </div>

          {/* Solvers Comparison Table */}
          <div className={cn('overflow-x-auto', 'border', 'border-slate-200', 'rounded-xl')}>
            <table className={cn('w-full', 'text-left', 'text-xs', 'border-collapse')}>
              <thead>
                <tr className={cn('bg-slate-50', 'border-b', 'border-slate-200', 'text-slate-600', 'font-medium')}>
                  <th className="p-3">Solver</th>
                  <th className="p-3">Type</th>
                  <th className="p-3">Optimal Bitstring</th>
                  <th className="p-3">Tasks Assigned</th>
                  <th className="p-3">Total Cost</th>
                  <th className="p-3">Feasible</th>
                  <th className="p-3">Overallocated</th>
                  <th className="p-3">Runtime</th>
                </tr>
              </thead>
              <tbody className={cn('divide-y', 'divide-slate-100', 'font-mono', 'text-[11px]')}>
                {resourceResult.solvers_evaluated.map((s, idx) => (
                  <tr key={idx} className={s.is_feasible ? "bg-emerald-50/20" : "bg-red-50/10"}>
                    <td className={cn('p-3', 'font-sans', 'font-bold', 'text-slate-900')}>{s.solver}</td>
                    <td className={cn('p-3', 'font-sans', 'text-slate-600')}>{s.solver_type}</td>
                    <td className={cn('p-3', 'text-indigo-700', 'font-bold')}>|{s.optimal_bitstring}⟩</td>
                    <td className="p-3">{s.assigned_tasks_count} / {resourceResult.num_tasks}</td>
                    <td className={cn('p-3', 'font-bold', 'text-slate-900')}>₹{s.total_cost.toLocaleString()}</td>
                    <td className="p-3">
                      <span className={cn('rounded', 'px-1.5', 'py-0.5', 'text-[10px]', 'font-bold', s.is_feasible ? 'bg-emerald-100 text-emerald-800' : 'bg-red-100 text-red-800')}>
                        {s.is_feasible ? "FEASIBLE" : "INFEASIBLE"}
                      </span>
                    </td>
                    <td className="p-3">{s.overallocated_resources_count} units</td>
                    <td className="p-3 text-slate-600">{s.runtime_ms.toFixed(1)} ms</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Task Assignments */}
          <div className="space-y-2">
            <h4 className={cn('font-display', 'text-xs', 'font-bold', 'text-slate-800')}>Optimal Equipment Allocations:</h4>
            <div className={cn('grid', 'grid-cols-1', 'sm:grid-cols-3', 'gap-3')}>
              {resourceResult.task_assignments.map((task) => (
                <div key={task.task_id} className={cn('rounded-xl', 'border', 'border-indigo-100', 'bg-indigo-50/40', 'p-3', 'text-xs')}>
                  <div className={cn('font-bold', 'text-indigo-950')}>{task.task_name}</div>
                  <div className={cn('text-indigo-700', 'text-[11px]', 'mt-1')}>
                    Assigned: <span className="font-semibold">{task.assigned_resource_name}</span>
                  </div>
                  <div className={cn('text-slate-600', 'text-[10px]', 'mt-0.5')}>
                    Duration: {task.duration_hours}h • Rate: ₹{task.hourly_rate}/h
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className={cn('text-[10px]', 'text-slate-500', 'bg-slate-50', 'p-2.5', 'rounded-lg', 'border', 'border-slate-200/60')}>
            {resourceResult.simulation_disclaimer}
          </div>
        </div>
      )}

      {/* ── 7. PERSISTED OPTIMIZATION EXPERIMENTS LEDGER ──────────────── */}
      {persistedExperiments.length > 0 && (
        <div className={cn('rounded-2xl', 'border', 'border-slate-200/80', 'bg-white', 'p-6', 'shadow-xs', 'space-y-4')}>
          <div className={cn('flex', 'items-center', 'justify-between', 'pb-3', 'border-b', 'border-slate-100')}>
            <div>
              <h3 className={cn('font-display', 'text-sm', 'font-bold', 'text-slate-900', 'flex', 'items-center', 'gap-2')}>
                <ShieldCheck className={cn('h-4', 'w-4', 'text-emerald-600')} />
                Immutable Experiment Ledger & Provenance (SQLite WAL)
              </h3>
              <p className={cn('text-xs', 'text-slate-500')}>
                Historical quantum and classical optimization runs with SHA-256 reproducibility fingerprints
              </p>
            </div>
          </div>

          <div className={cn('overflow-x-auto', 'border', 'border-slate-200', 'rounded-xl')}>
            <table className={cn('w-full', 'text-left', 'text-xs', 'border-collapse')}>
              <thead>
                <tr className={cn('bg-slate-50', 'border-b', 'border-slate-200', 'text-slate-600', 'font-medium')}>
                  <th className="p-3">Experiment ID</th>
                  <th className="p-3">Scenario</th>
                  <th className="p-3">Type</th>
                  <th className="p-3">Best Solver</th>
                  <th className="p-3">Objective</th>
                  <th className="p-3">Fingerprint</th>
                  <th className="p-3">Timestamp</th>
                  <th className="p-3">Export</th>
                </tr>
              </thead>
              <tbody className={cn('divide-y', 'divide-slate-100', 'font-mono', 'text-[11px]')}>
                {persistedExperiments.slice(0, 8).map((exp, idx) => (
                  <tr key={idx} className="hover:bg-slate-50/50">
                    <td className={cn('p-3', 'font-bold', 'text-slate-800')}>{exp.experiment_id}</td>
                    <td className={cn('p-3', 'font-sans', 'text-slate-700')}>{exp.problem_name}</td>
                    <td className={cn('p-3', 'font-sans', 'text-slate-500')}>{exp.experiment_type}</td>
                    <td className={cn('p-3', 'font-sans', 'text-emerald-700', 'font-semibold')}>{exp.best_solver}</td>
                    <td className={cn('p-3', 'font-bold', 'text-slate-900')}>{exp.best_objective}</td>
                    <td className={cn('p-3', 'text-slate-400')}>{exp.reproducibility_hash ? exp.reproducibility_hash.slice(0, 10) + "..." : "N/A"}</td>
                    <td className={cn('p-3', 'text-slate-500')}>{exp.created_at}</td>
                    <td className="p-3">
                      <div className="flex items-center gap-2">
                        <a
                          href={`http://localhost:8000/api/quantum/optimization/experiments/${exp.experiment_id}/export/json`}
                          target="_blank"
                          rel="noreferrer"
                          className={cn('rounded', 'bg-slate-100', 'hover:bg-slate-200', 'px-2', 'py-0.5', 'text-[10px]', 'text-slate-700', 'font-sans', 'font-medium')}
                        >
                          JSON
                        </a>
                        <a
                          href={`http://localhost:8000/api/quantum/optimization/experiments/${exp.experiment_id}/export/csv`}
                          target="_blank"
                          rel="noreferrer"
                          className={cn('rounded', 'bg-slate-100', 'hover:bg-slate-200', 'px-2', 'py-0.5', 'text-[10px]', 'text-slate-700', 'font-sans', 'font-medium')}
                        >
                          CSV
                        </a>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

