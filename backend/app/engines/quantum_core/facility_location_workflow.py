"""
Facility Location Optimization Workflow.

Solves the Complete Joint P-Median and Capacitated Facility Location problem:
- Decision Variables:
  * y_i in {0, 1}: whether candidate facility i is opened (i = 0..M-1)
  * x_ij in {0, 1}: whether demand point j is assigned to facility i (j = 0..D-1)
  Total binary variables N = M + M * D (<= 20 qubits for exact quantum simulation)
- Exact Mathematical Constraints:
  1. Demand Satisfaction: sum_i x_ij = 1 for all j (each demand assigned exactly once)
  2. Linking: x_ij <= y_i for all i, j (demand can only be assigned to opened facility)
  3. Cardinality: sum_i y_i = k (exactly k facilities opened)
  4. Capacity: sum_j d_j x_ij <= C_i y_i for all i (when capacity is enabled)
- Also supports the spatial surrogate heuristic for instances exceeding 20 variables.
- Executes 4-way solver benchmark:
  1. QAOA on Qiskit Aer (Classical CPU Simulation)
  2. Exact Brute Force (Ground Truth for N <= 20)
  3. SciPy HiGHS MILP (Exact Branch-and-Bound)
  4. Simulated Annealing (Metropolis-Hastings)
- Persists execution into SQLite and experiment registry
- Strictly discloses classical CPU simulation
"""

from __future__ import annotations

import hashlib
import json
import math
import time
import uuid
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
from pydantic import BaseModel, Field, model_validator

from backend.app.core.database import (
    atomic_transaction,
    ensure_quantum_optimization_tables,
    execute_read_one,
    execute_read_all,
)
from backend.app.engines.optimization.qubo.qubo_model import QUBOModel
from backend.app.engines.optimization.classical.brute_force_solver import BruteForceSolver
from backend.app.engines.optimization.classical.milp_solver import HiGHSMILPSolver
from backend.app.engines.optimization.classical.simulated_annealing import SimulatedAnnealingSolver
from backend.app.engines.quantum_core.schemas import SolverType, SolverSolutionSchema
from backend.app.engines.quantum_core.classical_engine import ClassicalSolverEngine
from backend.app.engines.quantum_core.qaoa_engine import QAOAExecutionEngine
from backend.app.engines.quantum_core.experiment_registry import QuantumExperimentRegistry, QuantumExperimentRecord


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Computes great-circle distance in kilometers using the Haversine formula."""
    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.asin(math.sqrt(max(0.0, min(1.0, a))))


class FacilityLocationCandidateInput(BaseModel):
    id: str = Field(..., min_length=1, description="Unique candidate facility identifier")
    name: str = Field(..., min_length=1, description="Facility label/name")
    lat: float = Field(..., ge=-90.0, le=90.0, description="Latitude in decimal degrees")
    lng: float = Field(..., ge=-180.0, le=180.0, description="Longitude in decimal degrees")
    opening_cost: float = Field(..., ge=0.0, description="Fixed facility setup/opening cost")
    capacity: Optional[float] = Field(default=None, ge=0.0, description="Optional facility capacity limit")


class FacilityLocationDemandInput(BaseModel):
    id: str = Field(..., min_length=1, description="Unique demand point identifier")
    name: str = Field(..., min_length=1, description="Demand center label/name")
    lat: float = Field(..., ge=-90.0, le=90.0, description="Latitude in decimal degrees")
    lng: float = Field(..., ge=-180.0, le=180.0, description="Longitude in decimal degrees")
    demand: float = Field(..., gt=0.0, description="Demand quantity/weight (> 0)")


class FacilityLocationOptimizationRequest(BaseModel):
    problem_name: Optional[str] = Field(default="Regional Infrastructure Facility Location", description="Scenario title")
    formulation: Optional[str] = Field(
        default="full_p_median",
        description="Optimization formulation: 'full_p_median' (joint y_i & x_ij model) or 'spatial_surrogate' (M-variable heuristic)",
    )
    candidate_facilities: List[FacilityLocationCandidateInput] = Field(..., description="List of candidate facility locations")
    demand_points: List[FacilityLocationDemandInput] = Field(..., description="List of customer/population demand points")
    max_facilities_to_open: int = Field(default=2, ge=1, description="Number of facilities to select (k)")
    assignment_cost_multiplier: float = Field(default=1.0, gt=0.0, description="Cost per unit demand per km")
    redundancy_radius_km: float = Field(default=3.0, ge=0.0, description="Proximity penalty threshold in km")
    capacity_enabled: bool = Field(default=True, description="Whether to enforce facility capacity constraints")
    solvers: Optional[List[str]] = Field(
        default_factory=lambda: ["qaoa", "exact_brute_force", "highs_milp", "simulated_annealing"],
        description="Solvers to evaluate",
    )
    qaoa_depth_p: int = Field(default=1, ge=1, le=5, description="QAOA ansatz depth p")
    shots: int = Field(default=2048, ge=100, le=10000, description="Projective measurement shots for QAOA")
    seed: int = Field(default=42, description="Random seed for reproducible execution")

    @model_validator(mode="after")
    def validate_problem_constraints(self) -> FacilityLocationOptimizationRequest:
        if not self.candidate_facilities:
            raise ValueError("candidate_facilities cannot be empty")
        if not self.demand_points:
            raise ValueError("demand_points cannot be empty")

        # Check unique IDs
        c_ids = [c.id for c in self.candidate_facilities]
        if len(c_ids) != len(set(c_ids)):
            raise ValueError(f"Duplicate candidate facility IDs detected: {c_ids}")

        d_ids = [d.id for d in self.demand_points]
        if len(d_ids) != len(set(d_ids)):
            raise ValueError(f"Duplicate demand point IDs detected: {d_ids}")

        if self.max_facilities_to_open > len(self.candidate_facilities):
            raise ValueError(
                f"max_facilities_to_open ({self.max_facilities_to_open}) cannot exceed "
                f"the number of candidate facilities ({len(self.candidate_facilities)})"
            )

        formulation_mode = (self.formulation or "full_p_median").lower()
        m = len(self.candidate_facilities)
        d = len(self.demand_points)

        if formulation_mode == "full_p_median":
            n_vars = m + m * d
            if n_vars > 20:
                raise ValueError(
                    f"Full P-Median formulation requires M + M*D = {m} + {m}*{d} = {n_vars} binary variables (qubits), "
                    f"which exceeds the exact quantum simulation limit of 20 qubits on standard CPU. "
                    f"To solve this problem, reduce candidate facilities or demand points so that M + M*D <= 20, "
                    f"or specify formulation='spatial_surrogate' for large-scale spatial clustering."
                )
        else:
            if m > 18:
                raise ValueError(
                    f"Candidate facilities count ({m}) exceeds the simulation limit of 18 qubits on standard CPU."
                )

        return self


class FacilityLocationSolverResult(BaseModel):
    solver: str
    solver_type: str
    optimal_bitstring: str
    selected_facility_ids: List[str]
    selected_facility_names: List[str]
    total_opening_cost: float
    total_demand_weighted_distance_km: float
    total_transport_cost: float = 0.0
    total_cost: float
    objective_value: float
    is_feasible: bool
    cardinality_violation: int
    unassigned_demands_count: int = 0
    closed_facility_assignments_count: int = 0
    capacity_violation: int = 0
    runtime_ms: float
    approximation_ratio: Optional[float] = None
    demand_assignments: Optional[List[Dict[str, Any]]] = None
    facility_utilizations: Optional[List[Dict[str, Any]]] = None
    hardware_disclaimer: str = "Classical CPU Simulation"


class FacilityLocationOptimizationResponse(BaseModel):
    optimization_id: str
    problem_name: str
    formulation: str = "full_p_median"
    num_candidates: int
    num_demands: int
    num_variables: int
    k_facilities: int
    reproducibility_hash: str
    solvers_evaluated: List[FacilityLocationSolverResult]
    best_solver: str
    best_solution: FacilityLocationSolverResult
    selected_facilities: List[Dict[str, Any]]
    demand_allocations: List[Dict[str, Any]]
    facility_utilizations: List[Dict[str, Any]] = []
    objective_breakdown: Dict[str, Any] = {}
    simulation_disclaimer: str
    created_at: str
    execution_duration_sec: float


class QuantumFacilityLocationOptimizer:
    """
    Coordinates Full P-Median and Spatial Coverage QUBO compilation,
    multi-solver execution, independent validation, and persistence.
    """

    @classmethod
    def execute(cls, req: FacilityLocationOptimizationRequest) -> FacilityLocationOptimizationResponse:
        t0 = time.perf_counter()
        optimization_id = f"fac_opt_{uuid.uuid4().hex[:10]}"
        now_ts = time.time()
        now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now_ts))

        candidates = req.candidate_facilities
        demands = req.demand_points
        m = len(candidates)
        d = len(demands)
        k = req.max_facilities_to_open
        mult = req.assignment_cost_multiplier
        formulation = (req.formulation or "full_p_median").lower()

        # ── 1. Dispatch Formulation ───────────────────────────────────────────
        if formulation == "full_p_median":
            qubo, P_card, P_assign, P_link, P_cap, cost_matrix = cls._build_full_p_median_qubo(
                candidates=candidates,
                demands=demands,
                k=k,
                mult=mult,
                capacity_enabled=req.capacity_enabled,
            )
            evaluator = cls._evaluate_full_p_median_bitstring
        else:
            qubo, P_card, cost_matrix = cls._build_surrogate_qubo(
                candidates=candidates,
                demands=demands,
                k=k,
                mult=mult,
                R=req.redundancy_radius_km,
            )
            evaluator = cls._evaluate_surrogate_bitstring

        # ── 2. Establish Ground Truth Reference (Exact Brute Force / HiGHS) ───
        bf_solver = BruteForceSolver(max_variables=20)
        bf_res = bf_solver.solve(qubo)
        ground_energy = float(bf_res.minimum_energy)

        # ── 3. Execute Requested Solvers on Identical QUBO Model ──────────────
        results: List[FacilityLocationSolverResult] = []
        solvers_requested = [s.lower() for s in (req.solvers or ["qaoa", "exact_brute_force", "highs_milp", "simulated_annealing"])]

        # A) Exact Brute Force
        if "exact_brute_force" in solvers_requested or "brute_force" in solvers_requested:
            res_bf = evaluator(
                solver_label="Exact Classical Brute Force (Ground Truth)",
                solver_type="CLASSICAL_EXACT",
                bitstring=bf_res.optimal_bitstring,
                candidates=candidates,
                demands=demands,
                k=k,
                mult=mult,
                qubo=qubo,
                runtime_ms=bf_res.solve_time_ms,
                ground_energy=ground_energy,
            )
            results.append(res_bf)

        # B) SciPy HiGHS MILP
        if "highs_milp" in solvers_requested or "milp" in solvers_requested:
            milp_solver = HiGHSMILPSolver()
            milp_sol = milp_solver.solve_qubo(qubo)
            res_milp = evaluator(
                solver_label="SciPy HiGHS MILP (Branch-and-Bound)",
                solver_type="CLASSICAL_MILP",
                bitstring=milp_sol.optimal_bitstring,
                candidates=candidates,
                demands=demands,
                k=k,
                mult=mult,
                qubo=qubo,
                runtime_ms=milp_sol.solve_time_ms,
                ground_energy=ground_energy,
            )
            results.append(res_milp)

        # C) Simulated Annealing
        if "simulated_annealing" in solvers_requested or "annealing" in solvers_requested:
            sa_solver = SimulatedAnnealingSolver(steps=5000, seed=req.seed)
            sa_sol = sa_solver.solve(qubo)
            res_sa = evaluator(
                solver_label="Simulated Annealing (Metropolis-Hastings)",
                solver_type="CLASSICAL_HEURISTIC",
                bitstring=sa_sol.optimal_bitstring,
                candidates=candidates,
                demands=demands,
                k=k,
                mult=mult,
                qubo=qubo,
                runtime_ms=sa_sol.solve_time_ms,
                ground_energy=ground_energy,
            )
            results.append(res_sa)

        # D) QAOA (Qiskit AerSimulator CPU)
        if "qaoa" in solvers_requested:
            qaoa_eng = QAOAExecutionEngine(
                depth_p=req.qaoa_depth_p,
                shots=req.shots,
                maxiter=35,
                seed=req.seed,
                use_statevector=(qubo.num_variables <= 20),
            )
            qaoa_sol = qaoa_eng.solve(qubo, known_ground_energy=ground_energy)
            res_qaoa = evaluator(
                solver_label=f"QAOA (Depth p={req.qaoa_depth_p}, AerSimulator CPU)",
                solver_type="QUANTUM_SIMULATION",
                bitstring=qaoa_sol.optimal_bitstring,
                candidates=candidates,
                demands=demands,
                k=k,
                mult=mult,
                qubo=qubo,
                runtime_ms=qaoa_sol.runtime_ms,
                ground_energy=ground_energy,
            )
            results.append(res_qaoa)

        # ── 4. Pick Best Solution (Feasible with Lowest Total Cost) ────────────
        feasible_results = [r for r in results if r.is_feasible]
        best_sol = min(feasible_results, key=lambda r: r.total_cost) if feasible_results else min(results, key=lambda r: r.objective_value)

        # ── 5. Selected Facilities, Demand Allocations & Utilizations ──────────
        selected_cand_objs = [c for c in candidates if c.id in best_sol.selected_facility_ids]
        selected_facilities = [
            {
                "id": c.id,
                "name": c.name,
                "lat": c.lat,
                "lng": c.lng,
                "opening_cost": c.opening_cost,
                "capacity": c.capacity,
                "status": "OPEN",
            }
            for c in selected_cand_objs
        ]

        demand_allocations = best_sol.demand_assignments or []
        facility_utilizations = best_sol.facility_utilizations or []

        objective_breakdown = {
            "total_opening_cost": best_sol.total_opening_cost,
            "total_transport_cost": best_sol.total_transport_cost,
            "total_cost": best_sol.total_cost,
            "objective_energy": best_sol.objective_value,
            "qubo_variables": qubo.num_variables,
            "formulation": formulation,
        }

        # ── 6. Deterministic Reproducibility Fingerprint ──────────────────────
        fingerprint_dict = {
            "formulation": formulation,
            "m": m,
            "d": d,
            "k": k,
            "num_variables": qubo.num_variables,
            "candidates": [c.id for c in candidates],
            "demands": [demands_item.id for demands_item in demands],
            "p": req.qaoa_depth_p,
            "seed": req.seed,
            "best_bitstring": best_sol.optimal_bitstring,
        }
        rep_hash = hashlib.sha256(json.dumps(fingerprint_dict, sort_keys=True).encode("utf-8")).hexdigest()

        # ── 7. Persist to SQLite and Experiment Registry ──────────────────────
        ensure_quantum_optimization_tables()
        try:
            with atomic_transaction() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO quantum_facility_location_experiments (
                        experiment_id, problem_name, num_candidates, num_demands, k_facilities,
                        best_solver, best_objective, is_feasible, reproducibility_hash,
                        parameters_json, results_json, created_at, timestamp
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        optimization_id,
                        req.problem_name or "Facility Location",
                        m,
                        d,
                        k,
                        best_sol.total_cost,
                        1 if best_sol.is_feasible else 0,
                        rep_hash,
                        json.dumps(req.model_dump(), default=str),
                        json.dumps([r.model_dump() for r in results], default=str),
                        now_iso,
                        now_ts,
                    ),
                )
        except Exception:
            pass  # Non-fatal persistence failure

        # In-memory registry record
        record = QuantumExperimentRecord(
            experiment_id=optimization_id,
            problem_name=req.problem_name or "Facility Location",
            experiment_type="FACILITY_LOCATION_OPTIMIZATION",
            reproducibility_hash=rep_hash,
            solvers_evaluated=[r.solver for r in results],
            best_solver=best_sol.solver,
            best_objective=round(best_sol.total_cost, 4),
            is_feasible=best_sol.is_feasible,
            runtime_total_ms=round((time.perf_counter() - t0) * 1000.0, 2),
            parameters=fingerprint_dict,
            results={"best_bitstring": best_sol.optimal_bitstring, "total_cost": best_sol.total_cost},
            created_at=now_iso,
            timestamp=now_ts,
        )
        QuantumExperimentRegistry._EXPERIMENTS[optimization_id] = record

        return FacilityLocationOptimizationResponse(
            optimization_id=optimization_id,
            problem_name=req.problem_name or "Facility Location",
            formulation=formulation,
            num_candidates=m,
            num_demands=d,
            num_variables=qubo.num_variables,
            k_facilities=k,
            reproducibility_hash=rep_hash,
            solvers_evaluated=results,
            best_solver=best_sol.solver,
            best_solution=best_sol,
            selected_facilities=selected_facilities,
            demand_allocations=demand_allocations,
            facility_utilizations=facility_utilizations,
            objective_breakdown=objective_breakdown,
            simulation_disclaimer="All quantum calculations executed via local classical CPU simulation with Qiskit Aer (Classical CPU Simulation). No physical quantum processor accessed.",
            created_at=now_iso,
            execution_duration_sec=round(time.perf_counter() - t0, 3),
        )

    # ═══════════════════════════════════════════════════════════════════════════
    # FULL P-MEDIAN QUBO COMPILER
    # ═══════════════════════════════════════════════════════════════════════════
    @classmethod
    def _build_full_p_median_qubo(
        cls,
        candidates: List[FacilityLocationCandidateInput],
        demands: List[FacilityLocationDemandInput],
        k: int,
        mult: float,
        capacity_enabled: bool = True,
    ) -> Tuple[QUBOModel, float, float, float, float, np.ndarray]:
        m = len(candidates)
        d = len(demands)
        n_vars = m + m * d

        def idx_y(i: int) -> int:
            return i

        def idx_x(i: int, j: int) -> int:
            return m + i * d + j

        # Compute fixed opening costs f_i and transport costs c_ij = d_j * dist(j, i) * mult
        f = [c.opening_cost for c in candidates]
        c_mat = np.zeros((m, d), dtype=float)
        for i in range(m):
            for j in range(d):
                dist = haversine_km(demands[j].lat, demands[j].lng, candidates[i].lat, candidates[i].lng)
                c_mat[i, j] = demands[j].demand * dist * mult

        f_max = max(f) if f else 10.0
        c_max = float(np.max(c_mat)) if m > 0 and d > 0 else 10.0
        tot_cost_bound = f_max + float(np.sum(np.max(c_mat, axis=0)))
        P = max(100.0, 2.5 * tot_cost_bound + 100.0)

        P_card = P
        P_assign = P
        P_link = P
        P_cap = P

        Q = np.zeros((n_vars, n_vars), dtype=float)
        offset = 0.0

        # 1. Base Objective:
        # sum_i f_i y_i
        for i in range(m):
            Q[idx_y(i), idx_y(i)] += f[i]

        # sum_i sum_j d_j c_ij x_ij
        for i in range(m):
            for j in range(d):
                Q[idx_x(i, j), idx_x(i, j)] += c_mat[i, j]

        # 2. Facility Cardinality Constraint: P_card * (sum_i y_i - k)^2
        # = P_card * [ sum_i (1 - 2k) y_i + 2 sum_{i < i'} y_i y_i' + k^2 ]
        for i in range(m):
            Q[idx_y(i), idx_y(i)] += P_card * (1.0 - 2.0 * k)
        for i in range(m):
            for i_prime in range(i + 1, m):
                Q[idx_y(i), idx_y(i_prime)] += 2.0 * P_card
        offset += P_card * (k ** 2)

        # 3. Demand Assignment Constraint: P_assign * sum_j (sum_i x_ij - 1)^2
        # = P_assign * sum_j [ -sum_i x_ij + 2 sum_{i < i'} x_ij x_i'j + 1 ]
        for j in range(d):
            for i in range(m):
                Q[idx_x(i, j), idx_x(i, j)] += -P_assign
            for i in range(m):
                for i_prime in range(i + 1, m):
                    u = idx_x(i, j)
                    v = idx_x(i_prime, j)
                    if u > v:
                        u, v = v, u
                    Q[u, v] += 2.0 * P_assign
            offset += P_assign

        # 4. Linking Constraint: P_link * sum_{i, j} (x_ij - y_i x_ij)
        # Note: idx_y(i) < idx_x(i, j) always holds because i < m <= m + i*d + j
        for i in range(m):
            for j in range(d):
                u = idx_y(i)
                v = idx_x(i, j)
                Q[v, v] += P_link
                Q[u, v] += -P_link

        # 5. Capacity Constraints (when enabled):
        if capacity_enabled:
            for i in range(m):
                cap = candidates[i].capacity
                if cap is not None and cap > 0.0:
                    for j in range(d):
                        if demands[j].demand > cap:
                            Q[idx_x(i, j), idx_x(i, j)] += P_cap
                        for j_prime in range(j + 1, d):
                            if demands[j].demand + demands[j_prime].demand > cap:
                                u = idx_x(i, j)
                                v = idx_x(i, j_prime)
                                if u > v:
                                    u, v = v, u
                                Q[u, v] += P_cap

        var_names = [f"open_{c.id}" for c in candidates] + [
            f"assign_{c.id}_{dem.id}" for c in candidates for dem in demands
        ]

        qubo = QUBOModel(
            matrix=Q,
            offset=offset,
            variable_names=var_names,
            problem_name=f"Full Joint P-Median (N={n_vars}, M={m}, D={d}, k={k})",
            metadata={
                "formulation": "full_p_median",
                "n_candidates": m,
                "n_demands": d,
                "k_facilities": k,
                "penalty": P,
                "num_variables": n_vars,
            },
        )
        return qubo, P_card, P_assign, P_link, P_cap, c_mat

    # ═══════════════════════════════════════════════════════════════════════════
    # SPATIAL SURROGATE QUBO COMPILER (M Variables)
    # ═══════════════════════════════════════════════════════════════════════════
    @classmethod
    def _build_surrogate_qubo(
        cls,
        candidates: List[FacilityLocationCandidateInput],
        demands: List[FacilityLocationDemandInput],
        k: int,
        mult: float,
        R: float,
    ) -> Tuple[QUBOModel, float, np.ndarray]:
        m = len(candidates)
        site_costs = np.zeros(m, dtype=float)
        for i, cand in enumerate(candidates):
            demand_dist = sum(
                d.demand * haversine_km(d.lat, d.lng, cand.lat, cand.lng)
                for d in demands
            )
            site_costs[i] = cand.opening_cost + demand_dist * mult

        max_cost_span = float(max(site_costs) - min(site_costs)) if m > 1 else 10.0
        P_card = max(100.0, 2.5 * max_cost_span + 20.0)

        Q = np.zeros((m, m), dtype=float)
        for i in range(m):
            Q[i, i] = site_costs[i] + P_card * (1.0 - 2.0 * k)

        for i in range(m):
            for j in range(i + 1, m):
                coupling = 2.0 * P_card
                d_ij = haversine_km(candidates[i].lat, candidates[i].lng, candidates[j].lat, candidates[j].lng)
                if R > 0.0 and d_ij < R:
                    coupling += 30.0 * (1.0 - d_ij / max(R, 1e-4))
                Q[i, j] = coupling

        offset = P_card * (k ** 2)
        qubo = QUBOModel(
            matrix=Q,
            offset=offset,
            variable_names=[f"facility_{c.id}" for c in candidates],
            problem_name=f"Spatial Surrogate Facility Location (Select {k} of {m})",
            metadata={"formulation": "spatial_surrogate", "n_candidates": m, "n_demands": len(demands), "k": k},
        )
        return qubo, P_card, site_costs

    # ═══════════════════════════════════════════════════════════════════════════
    # FULL P-MEDIAN BITSTRING EVALUATION & INDEPENDENT VALIDATION
    # ═══════════════════════════════════════════════════════════════════════════
    @classmethod
    def _evaluate_full_p_median_bitstring(
        cls,
        solver_label: str,
        solver_type: str,
        bitstring: str,
        candidates: List[FacilityLocationCandidateInput],
        demands: List[FacilityLocationDemandInput],
        k: int,
        mult: float,
        qubo: QUBOModel,
        runtime_ms: float,
        ground_energy: float,
    ) -> FacilityLocationSolverResult:
        m = len(candidates)
        d = len(demands)
        n_vars = m + m * d
        clean_bstr = bitstring.replace(" ", "")[:n_vars]
        v = np.array([int(b) for b in clean_bstr], dtype=int)

        # 1. Extract Decision Variables
        y = v[:m]
        x = v[m:].reshape((m, d))

        selected_indices = [i for i in range(m) if y[i] == 1]
        selected_candidates = [candidates[i] for i in selected_indices]
        selected_ids = [c.id for c in selected_candidates]
        selected_names = [c.name for c in selected_candidates]

        # 2. Evaluate Objective Costs Directly
        open_cost = sum(c.opening_cost for c in selected_candidates)

        transport_cost = 0.0
        demand_assignments = []
        for j, dem in enumerate(demands):
            assigned_cands = [i for i in range(m) if x[i, j] == 1]
            if len(assigned_cands) == 1:
                assigned_idx = assigned_cands[0]
                cand = candidates[assigned_idx]
                dist = haversine_km(dem.lat, dem.lng, cand.lat, cand.lng)
                cost = dem.demand * dist * mult
                transport_cost += cost
                status = "ASSIGNED" if y[assigned_idx] == 1 else "ASSIGNED_TO_CLOSED_FACILITY"
                demand_assignments.append({
                    "demand_id": dem.id,
                    "demand_name": dem.name,
                    "demand_weight": dem.demand,
                    "assigned_facility_id": cand.id,
                    "assigned_facility_name": cand.name,
                    "distance_km": round(dist, 2),
                    "transport_cost": round(cost, 2),
                    "status": status,
                })
            elif len(assigned_cands) == 0:
                # Fallback assignment to closest opened candidate for UI representation
                nearest = min(selected_candidates, key=lambda c: haversine_km(dem.lat, dem.lng, c.lat, c.lng)) if selected_candidates else candidates[0]
                dist = haversine_km(dem.lat, dem.lng, nearest.lat, nearest.lng)
                demand_assignments.append({
                    "demand_id": dem.id,
                    "demand_name": dem.name,
                    "demand_weight": dem.demand,
                    "assigned_facility_id": nearest.id,
                    "assigned_facility_name": nearest.name,
                    "distance_km": round(dist, 2),
                    "transport_cost": 0.0,
                    "status": "UNASSIGNED",
                })
            else:
                assigned_idx = assigned_cands[0]
                cand = candidates[assigned_idx]
                dist = haversine_km(dem.lat, dem.lng, cand.lat, cand.lng)
                demand_assignments.append({
                    "demand_id": dem.id,
                    "demand_name": dem.name,
                    "demand_weight": dem.demand,
                    "assigned_facility_id": cand.id,
                    "assigned_facility_name": cand.name,
                    "distance_km": round(dist, 2),
                    "transport_cost": round(dem.demand * dist * mult, 2),
                    "status": "MULTIPLE_ASSIGNMENTS",
                })

        # 3. Facility Utilization Breakdown
        facility_utilizations = []
        capacity_violation = 0
        for i, cand in enumerate(candidates):
            assigned_demand_weights = [demands[j].demand for j in range(d) if x[i, j] == 1]
            total_load = sum(assigned_demand_weights)
            cap = cand.capacity
            is_breached = False
            if cap is not None and cap > 0.0 and total_load > cap:
                capacity_violation += 1
                is_breached = True

            util_pct = round((total_load / cap * 100.0), 2) if cap and cap > 0.0 else None
            facility_utilizations.append({
                "facility_id": cand.id,
                "facility_name": cand.name,
                "is_open": bool(y[i] == 1),
                "total_demand_load": round(total_load, 2),
                "capacity": cap,
                "utilization_pct": util_pct,
                "capacity_breached": is_breached,
                "assigned_demands_count": len(assigned_demand_weights),
            })

        # 4. Strict Constraint Validation
        card_violation = abs(len(selected_indices) - k)
        unassigned_demands_count = sum(1 for j in range(d) if sum(x[:, j]) != 1)
        closed_facility_assignments_count = sum(1 for i in range(m) for j in range(d) if x[i, j] == 1 and y[i] == 0)

        is_feasible = (
            card_violation == 0
            and unassigned_demands_count == 0
            and closed_facility_assignments_count == 0
            and capacity_violation == 0
        )

        total_cost = open_cost + transport_cost
        energy = qubo.evaluate_energy(clean_bstr)

        approx_ratio = None
        if abs(ground_energy) > 1e-6:
            approx_ratio = round(min(1.0, ground_energy / energy if energy != 0 else 0.0), 4) if energy < 0 else round(min(1.0, abs(energy / ground_energy)), 4)

        return FacilityLocationSolverResult(
            solver=solver_label,
            solver_type=solver_type,
            optimal_bitstring=clean_bstr,
            selected_facility_ids=selected_ids,
            selected_facility_names=selected_names,
            total_opening_cost=round(open_cost, 2),
            total_demand_weighted_distance_km=round(transport_cost / mult if mult > 0 else 0.0, 2),
            total_transport_cost=round(transport_cost, 2),
            total_cost=round(total_cost, 2),
            objective_value=round(energy, 4),
            is_feasible=is_feasible,
            cardinality_violation=card_violation,
            unassigned_demands_count=unassigned_demands_count,
            closed_facility_assignments_count=closed_facility_assignments_count,
            capacity_violation=capacity_violation,
            runtime_ms=round(runtime_ms, 2),
            approximation_ratio=approx_ratio,
            demand_assignments=demand_assignments,
            facility_utilizations=facility_utilizations,
            hardware_disclaimer="Classical CPU Simulation (Qiskit Aer)" if "QUANTUM" in solver_type else "Classical Native Algorithm",
        )

    # ═══════════════════════════════════════════════════════════════════════════
    # SPATIAL SURROGATE BITSTRING EVALUATION
    # ═══════════════════════════════════════════════════════════════════════════
    @classmethod
    def _evaluate_surrogate_bitstring(
        cls,
        solver_label: str,
        solver_type: str,
        bitstring: str,
        candidates: List[FacilityLocationCandidateInput],
        demands: List[FacilityLocationDemandInput],
        k: int,
        mult: float,
        qubo: QUBOModel,
        runtime_ms: float,
        ground_energy: float,
    ) -> FacilityLocationSolverResult:
        m = len(candidates)
        clean_bstr = bitstring.replace(" ", "")[:m]
        selected_indices = [i for i, b in enumerate(clean_bstr) if b == "1"]
        selected_candidates = [candidates[i] for i in selected_indices if i < len(candidates)]

        open_cost = sum(c.opening_cost for c in selected_candidates)

        demand_assignments = []
        if selected_candidates:
            demand_dist = 0.0
            for d in demands:
                nearest = min(selected_candidates, key=lambda c: haversine_km(d.lat, d.lng, c.lat, c.lng))
                dist = haversine_km(d.lat, d.lng, nearest.lat, nearest.lng)
                cost = d.demand * dist * mult
                demand_dist += d.demand * dist
                demand_assignments.append({
                    "demand_id": d.id,
                    "demand_name": d.name,
                    "demand_weight": d.demand,
                    "assigned_facility_id": nearest.id,
                    "assigned_facility_name": nearest.name,
                    "distance_km": round(dist, 2),
                    "transport_cost": round(cost, 2),
                    "status": "ASSIGNED",
                })
        else:
            demand_dist = 9999.0

        total_cost = open_cost + demand_dist * mult
        energy = qubo.evaluate_energy(clean_bstr)

        card_violation = abs(len(selected_indices) - k)

        capacity_violation = 0
        facility_utilizations = []
        if selected_candidates and any(c.capacity is not None for c in selected_candidates):
            facility_load: Dict[str, float] = {c.id: 0.0 for c in selected_candidates}
            for d in demands:
                nearest = min(selected_candidates, key=lambda c: haversine_km(d.lat, d.lng, c.lat, c.lng))
                facility_load[nearest.id] += d.demand
            for c in selected_candidates:
                breached = False
                if c.capacity is not None and facility_load[c.id] > c.capacity:
                    capacity_violation += 1
                    breached = True
                util_pct = round((facility_load[c.id] / c.capacity * 100.0), 2) if c.capacity and c.capacity > 0.0 else None
                facility_utilizations.append({
                    "facility_id": c.id,
                    "facility_name": c.name,
                    "is_open": True,
                    "total_demand_load": round(facility_load[c.id], 2),
                    "capacity": c.capacity,
                    "utilization_pct": util_pct,
                    "capacity_breached": breached,
                })

        is_feasible = (card_violation == 0) and (capacity_violation == 0)

        approx_ratio = None
        if abs(ground_energy) > 1e-6:
            approx_ratio = round(min(1.0, ground_energy / energy if energy != 0 else 0.0), 4) if energy < 0 else round(min(1.0, abs(energy / ground_energy)), 4)

        return FacilityLocationSolverResult(
            solver=solver_label,
            solver_type=solver_type,
            optimal_bitstring=clean_bstr,
            selected_facility_ids=[c.id for c in selected_candidates],
            selected_facility_names=[c.name for c in selected_candidates],
            total_opening_cost=round(open_cost, 2),
            total_demand_weighted_distance_km=round(demand_dist, 2),
            total_transport_cost=round(demand_dist * mult, 2),
            total_cost=round(total_cost, 2),
            objective_value=round(energy, 4),
            is_feasible=is_feasible,
            cardinality_violation=card_violation,
            unassigned_demands_count=0,
            closed_facility_assignments_count=0,
            capacity_violation=capacity_violation,
            runtime_ms=round(runtime_ms, 2),
            approximation_ratio=approx_ratio,
            demand_assignments=demand_assignments,
            facility_utilizations=facility_utilizations,
            hardware_disclaimer="Classical CPU Simulation (Qiskit Aer)" if "QUANTUM" in solver_type else "Classical Native Algorithm",
        )
